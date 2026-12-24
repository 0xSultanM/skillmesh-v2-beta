import hashlib

from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from analyzer.models import QuizAttempt
from analyzer.ratelimit import rate_limit

from .models import Passport, new_public_id

VERIFIED_FLOOR = 70  # Option A: a pass guarantees "verified at 70+"
MIN_TOKEN_LEN = 16


def _token_hash(token: str) -> str:
    return hashlib.sha256(str(token).encode("utf-8")).hexdigest()


def _verified_skills(owner_hash: str) -> list[dict]:
    """Skills with at least one passed attempt, one row per skill."""
    rows = (QuizAttempt.objects.filter(token_hash=owner_hash, passed=True)
            .select_related("skill").order_by("-created_at"))
    seen: dict[str, dict] = {}
    for a in rows:
        slug = a.skill.slug
        if slug in seen:
            continue
        seen[slug] = {
            "slug": slug,
            "name": a.skill.name,
            "level": VERIFIED_FLOOR,
            "verified_at": a.created_at.date().isoformat(),
        }
    return sorted(seen.values(), key=lambda s: s["name"].lower())


def _ensure_screening_id(passport: Passport) -> None:
    if not passport.screening_id:
        passport.screening_id = new_public_id()
        passport.save(update_fields=["screening_id"])


def _clean_progress(raw) -> dict:
    """Validate the published progress snapshot. Empty means 'not published'."""
    if not isinstance(raw, dict):
        return {}
    target = str(raw.get("target_role") or "").strip()[:120]
    def _num(key, hi):
        try:
            return max(0, min(hi, int(raw.get(key) or 0)))
        except (TypeError, ValueError):
            return 0
    hours_done = _num("hours_done", 10000)
    hours_total = _num("hours_total", 10000)
    hours_done = min(hours_done, hours_total or hours_done)
    streak = _num("streak_days", 3650)
    milestones = []
    for m in (raw.get("milestones") or [])[:12]:
        if isinstance(m, dict):
            label = str(m.get("label") or "").strip()[:120]
            done = bool(m.get("done"))
        else:
            label = str(m or "").strip()[:120]
            done = False
        if label:
            milestones.append({"label": label, "done": done})
    if not target and not hours_total and not milestones:
        return {}
    return {
        "target_role": target,
        "hours_done": hours_done,
        "hours_total": hours_total,
        "streak_days": streak,
        "milestones": milestones,
    }


def _payload(passport: Passport) -> dict:
    return {
        "public_id": passport.public_id,
        "display_name": passport.display_name,
        "headline": passport.headline,
        "skills": passport.skills,
        "progress": passport.progress or {},
        "discoverable": passport.discoverable,
        "updated_at": passport.updated_at.isoformat(),
        "url": f"/p/{passport.public_id}/",
    }


@require_POST
@rate_limit("passport_create", per_minute=10)
def create_or_update(request):
    """Create or refresh the owner's passport from their passed assessments.

    The client never supplies skills: they are read from graded QuizAttempt
    rows for the presented token, so a forged payload cannot mint credentials.
    """
    import json

    try:
        data = json.loads(request.body or b"{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": {"code": "bad_request", "message": "Invalid JSON body."}}, status=400)

    token = str(data.get("token") or "")
    if len(token) < MIN_TOKEN_LEN:
        return JsonResponse({"error": {"code": "bad_request", "message": "A client token is required."}}, status=422)

    owner_hash = _token_hash(token)
    skills = _verified_skills(owner_hash)
    if not skills:
        return JsonResponse({
            "error": {
                "code": "no_verified_skills",
                "message": "Pass at least one skill assessment before creating a proof link.",
            }
        }, status=422)

    display_name = str(data.get("display_name") or "")[:80].strip()
    headline = str(data.get("headline") or "")[:120].strip()
    progress = _clean_progress(data.get("progress"))

    passport, _ = Passport.objects.update_or_create(
        owner_hash=owner_hash,
        defaults={
            "display_name": display_name,
            "headline": headline,
            "skills": skills,
            "progress": progress,
            "revoked": False,
        },
    )
    _ensure_screening_id(passport)
    return JsonResponse(_payload(passport))


@require_GET
@rate_limit("passport_lookup", per_minute=60)
def lookup(request):
    token = str(request.GET.get("token") or "")
    if len(token) < MIN_TOKEN_LEN:
        return JsonResponse({"error": {"code": "bad_request", "message": "A client token is required."}}, status=422)
    passport = Passport.objects.filter(owner_hash=_token_hash(token), revoked=False).first()
    if not passport:
        return JsonResponse({"passport": None})
    return JsonResponse({"passport": _payload(passport)})


@require_GET
@rate_limit("passport_read", per_minute=120)
def detail(request, public_id: str):
    passport = Passport.objects.filter(public_id=public_id, revoked=False).first()
    if not passport:
        return JsonResponse({"error": {"code": "not_found", "message": "This proof link is not available."}}, status=404)
    return JsonResponse(_payload(passport))


@require_POST
@rate_limit("passport_revoke", per_minute=10)
def revoke(request, public_id: str):
    import json

    try:
        data = json.loads(request.body or b"{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": {"code": "bad_request", "message": "Invalid JSON body."}}, status=400)
    token = str(data.get("token") or "")
    if len(token) < MIN_TOKEN_LEN:
        return JsonResponse({"error": {"code": "bad_request", "message": "A client token is required."}}, status=422)

    passport = Passport.objects.filter(public_id=public_id).first()
    if not passport:
        return JsonResponse({"error": {"code": "not_found", "message": "Passport not found."}}, status=404)
    if passport.owner_hash != _token_hash(token):
        return JsonResponse({"error": {"code": "forbidden", "message": "That token does not own this passport."}}, status=403)
    passport.revoked = True
    passport.save(update_fields=["revoked", "updated_at"])
    return JsonResponse({"revoked": True})


@require_POST
@rate_limit("passport_discoverable", per_minute=20)
def set_discoverable(request):
    """Opt in/out of the blind screening board. The owner token is required."""
    import json

    try:
        data = json.loads(request.body or b"{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": {"code": "bad_request", "message": "Invalid JSON body."}}, status=400)
    token = str(data.get("token") or "")
    if len(token) < MIN_TOKEN_LEN:
        return JsonResponse({"error": {"code": "bad_request", "message": "A client token is required."}}, status=422)

    passport = Passport.objects.filter(owner_hash=_token_hash(token)).first()
    if not passport:
        return JsonResponse({"error": {"code": "not_found", "message": "Create a proof link first."}}, status=404)
    _ensure_screening_id(passport)
    passport.discoverable = bool(data.get("discoverable"))
    passport.save(update_fields=["discoverable", "updated_at"])
    return JsonResponse({"discoverable": passport.discoverable})


def _request_body(request):
    import json

    try:
        return json.loads(request.body or b"{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None


def _owner_passport(data):
    token = str(data.get("token") or "")
    if len(token) < MIN_TOKEN_LEN:
        return None
    return Passport.objects.filter(owner_hash=_token_hash(token)).first()


@require_POST
@rate_limit("passport_requests", per_minute=60)
def list_contact_requests(request):
    """Recruiter contact requests for the owner's passport. Company and message only."""
    from recruiter.models import ContactRequest

    data = _request_body(request)
    if data is None:
        return JsonResponse({"error": {"code": "bad_request", "message": "Invalid JSON body."}}, status=400)
    passport = _owner_passport(data)
    if not passport:
        return JsonResponse({"error": {"code": "not_found", "message": "Create a proof link first."}}, status=404)

    rows = []
    for r in ContactRequest.objects.filter(passport=passport).select_related("recruiter")[:20]:
        profile = getattr(r.recruiter, "recruiter_profile", None)
        rows.append({
            "id": r.id,
            "company": profile.company if profile else "Recruiter",
            "message": r.message,
            "status": r.status,
            "created_at": r.created_at.isoformat(),
        })
    return JsonResponse({"requests": rows})


@require_POST
@rate_limit("passport_request_respond", per_minute=60)
def respond_contact_request(request):
    """Accept or decline a request. Contact details are stored only on accept."""
    from recruiter.models import ContactRequest

    data = _request_body(request)
    if data is None:
        return JsonResponse({"error": {"code": "bad_request", "message": "Invalid JSON body."}}, status=400)
    passport = _owner_passport(data)
    if not passport:
        return JsonResponse({"error": {"code": "not_found", "message": "Create a proof link first."}}, status=404)

    req = ContactRequest.objects.filter(
        id=data.get("id"), passport=passport, status="pending"
    ).first()
    if not req:
        return JsonResponse({"error": {"code": "not_found", "message": "That request is no longer open."}}, status=404)

    action = str(data.get("action") or "")
    if action == "accept":
        contact = str(data.get("contact") or "").strip()[:200]
        if len(contact) < 5:
            return JsonResponse({
                "error": {"code": "contact_required", "message": "Add an email or profile link so the recruiter can reach you."}
            }, status=422)
        req.status = "accepted"
        req.candidate_contact = contact
    elif action == "decline":
        req.status = "declined"
        req.candidate_contact = ""
    else:
        return JsonResponse({"error": {"code": "bad_request", "message": "Choose accept or decline."}}, status=400)

    req.responded_at = timezone.now()
    req.save(update_fields=["status", "candidate_contact", "responded_at"])
    return JsonResponse({"status": req.status})


def _screening_rows(skill: str | None):
    """Discoverable passports, identity-free, ranked by verified skill count."""
    entries = []
    for p in Passport.objects.filter(revoked=False, discoverable=True):
        _ensure_screening_id(p)
        skills = p.skills or []
        if skill and not any(s.get("slug") == skill for s in skills):
            continue
        if skill:  # matched skill first, for readability
            skills = [s for s in skills if s.get("slug") == skill] + \
                     [s for s in skills if s.get("slug") != skill]
        entries.append({
            "id": p.screening_id,
            "skills": [{"name": s.get("name"), "slug": s.get("slug"), "level": s.get("level")} for s in skills],
            "count": len(p.skills or []),
            "headline": p.headline,
            "updated_at": p.updated_at.date().isoformat(),
        })
    entries.sort(key=lambda e: -e["count"])
    return entries


def screening_page(request):
    skill = str(request.GET.get("skill") or "").strip()[:60] or None
    entries = _screening_rows(skill)
    # Top skills across the board, for the filter chips.
    counts: dict[str, dict] = {}
    for p in Passport.objects.filter(revoked=False, discoverable=True):
        for s in p.skills or []:
            slug = s.get("slug")
            if not slug:
                continue
            row = counts.setdefault(slug, {"slug": slug, "name": s.get("name") or slug, "n": 0})
            row["n"] += 1
    top = sorted(counts.values(), key=lambda r: (-r["n"], r["name"].lower()))[:10]
    return render(request, "passport/screening.html", {
        "entries": entries,
        "top_skills": top,
        "active_skill": skill,
    })


@require_GET
@rate_limit("screening", per_minute=60)
def screening_api(request):
    skill = str(request.GET.get("skill") or "").strip()[:60] or None
    entries = _screening_rows(skill)
    return JsonResponse({"entries": entries, "count": len(entries)})

def _font(size: int, bold: bool = False):
    """A usable font on Windows dev and Linux serverless alike."""
    from PIL import ImageFont
    candidates = []
    if bold:
        candidates += [
            "C:/Windows/Fonts/segoeuib.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
    candidates += [
        "C:/Windows/Fonts/segoeui.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Pillow < 10.1
        return ImageFont.load_default()


def passport_og(request, public_id: str):
    """A 1200x630 share card so proof links preview well when posted."""
    from io import BytesIO

    from PIL import Image, ImageDraw

    passport = Passport.objects.filter(public_id=public_id, revoked=False).first()
    if not passport:
        return JsonResponse({"error": {"code": "not_found", "message": "This proof link is not available."}}, status=404)

    paper, ink, teal, brass, brass_soft = "#f0f4f3", "#1a2e2e", "#0d7377", "#755614", "#f4ebdc"
    muted, border, surface = "#57716f", "#d0ddd9", "#ffffff"

    img = Image.new("RGB", (1200, 630), paper)
    d = ImageDraw.Draw(img)
    # brand
    d.text((64, 48), "SkillMesh", font=_font(30, bold=True), fill=ink)
    d.text((222, 56), "AI", font=_font(18), fill=muted)
    # brass stamp, top right
    stamp = "VERIFIED"
    f_stamp = _font(20, bold=True)
    tw = d.textlength(stamp, font=f_stamp)
    d.rounded_rectangle([1200 - 64 - tw - 36, 44, 1200 - 64, 88], radius=6, outline=brass, width=2, fill=brass_soft)
    d.text((1200 - 64 - tw - 18, 53), stamp, font=f_stamp, fill=brass)
    # card
    d.rounded_rectangle([64, 130, 1136, 520], radius=18, fill=surface, outline=border, width=2)
    # identity
    title = passport.display_name or "Verified skills"
    head = passport.headline or "Skills verified by server-graded assessments"
    d.text((104, 168), title[:38], font=_font(46, bold=True), fill=ink)
    d.text((104, 232), head[:64], font=_font(22), fill=muted)
    # chips (up to 4 skills)
    x, y = 104, 300
    for s in (passport.skills or [])[:4]:
        label = f"{s.get('name', '')} · {s.get('level', 70)}+"
        f = _font(20, bold=True)
        w = d.textlength(label, font=f)
        if x + w + 40 > 1096:
            break
        d.rounded_rectangle([x, y, x + w + 36, y + 42], radius=21, fill="#f5f8f7", outline=border, width=1)
        d.text((x + 18, y + 9), label, font=f, fill=ink)
        x += w + 52
    # footer
    d.text((104, 448), "Answers graded on the server · levels are floors", font=_font(18), fill=muted)
    d.text((104, 480), "Each row passed a timed assessment (70%+)", font=_font(18), fill=muted)
    d.text((64, 566), "skillmesh-v2-beta.vercel.app", font=_font(18), fill=muted)
    d.text((1136 - d.textlength("Proof of skill", font=_font(18)), 566), "Proof of skill", font=_font(18), fill=teal)

    buf = BytesIO()
    img.save(buf, format="PNG", optimize=True)
    response = HttpResponse(buf.getvalue(), content_type="image/png")
    response["Cache-Control"] = "public, max-age=3600, stale-while-revalidate=86400"
    return response


def public_passport(request, public_id: str):
    passport = Passport.objects.filter(public_id=public_id, revoked=False).first()
    if not passport:
        return render(request, "passport/gone.html", status=404)
    return render(request, "passport/public.html", {"passport": passport})
