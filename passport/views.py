import hashlib

from django.http import JsonResponse
from django.shortcuts import render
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


def _payload(passport: Passport) -> dict:
    return {
        "public_id": passport.public_id,
        "display_name": passport.display_name,
        "headline": passport.headline,
        "skills": passport.skills,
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

    passport, _ = Passport.objects.update_or_create(
        owner_hash=owner_hash,
        defaults={
            "display_name": display_name,
            "headline": headline,
            "skills": skills,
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


def _screening_rows(skill: str | None):
    """Discoverable passports, identity-free, ranked by verified skill count."""
    entries = []
    for p in Passport.objects.filter(revoked=False, discoverable=True):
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

def public_passport(request, public_id: str):
    passport = Passport.objects.filter(public_id=public_id, revoked=False).first()
    if not passport:
        return render(request, "passport/gone.html", status=404)
    return render(request, "passport/public.html", {"passport": passport})
