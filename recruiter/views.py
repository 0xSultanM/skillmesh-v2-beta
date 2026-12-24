from functools import wraps

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.core.cache import cache
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST

from passport.models import Passport
from passport.views import _ensure_screening_id

from .models import ContactRequest, RecruiterProfile, Shortlist

LOGIN_ATTEMPTS = 8
LOGIN_WINDOW = 15 * 60


def _profile(user):
    try:
        return user.recruiter_profile
    except (RecruiterProfile.DoesNotExist, AttributeError):
        return None


def recruiter_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(f"{reverse('recruiter-login')}?next={request.path}")
        profile = _profile(request.user)
        if not profile or not profile.is_active:
            logout(request)
            messages.error(request, "This account does not have active recruiter access.")
            return redirect("recruiter-login")
        request.recruiter = profile
        return view(request, *args, **kwargs)

    return wrapper


def _throttle_key(request):
    return f"recruiter-login:{request.META.get('REMOTE_ADDR', 'unknown')}"


@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.user.is_authenticated:
        profile = _profile(request.user)
        if profile and profile.is_active:
            return redirect("recruiter-dashboard")

    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST":
        key = _throttle_key(request)
        if cache.get(key, 0) >= LOGIN_ATTEMPTS:
            form.add_error(None, "Too many attempts. Try again in 15 minutes.")
        elif form.is_valid():
            user = form.get_user()
            profile = _profile(user)
            if not profile or not profile.is_active:
                form.add_error(None, "This account does not have active recruiter access.")
            else:
                cache.delete(key)
                login(request, user)
                nxt = request.POST.get("next") or request.GET.get("next") or ""
                if nxt.startswith("/recruiter/"):
                    return redirect(nxt)
                return redirect("recruiter-dashboard")
        else:
            cache.set(key, cache.get(key, 0) + 1, LOGIN_WINDOW)

    return render(request, "recruiter/login.html", {
        "form": form,
        "next": request.POST.get("next") or request.GET.get("next") or "",
    })


@require_POST
def logout_view(request):
    logout(request)
    return redirect("recruiter-login")


def _skills(passport):
    return [
        {
            "name": s.get("name") or s.get("slug") or "Skill",
            "slug": s.get("slug") or "",
            "level": s.get("level") or 0,
            "verified_at": s.get("verified_at") or "",
        }
        for s in (passport.skills or [])
    ]


def _candidate(passport):
    progress = passport.progress or {}
    return {
        "screening_id": passport.screening_id,
        "short": (passport.screening_id or "")[:6].upper(),
        "skills": _skills(passport),
        "count": len(passport.skills or []),
        "headline": passport.headline,
        "target_role": progress.get("target_role") or "",
        "progress": progress,
        "updated_at": passport.updated_at,
    }


def _visible_passports():
    return Passport.objects.filter(revoked=False, discoverable=True)


@recruiter_required
def dashboard(request):
    skill = str(request.GET.get("skill") or "").strip()[:60]
    passports = list(_visible_passports())
    for p in passports:
        _ensure_screening_id(p)
    if skill:
        passports = [p for p in passports if any(s.get("slug") == skill for s in (p.skills or []))]

    shortlisted = set(
        Shortlist.objects.filter(recruiter=request.user).values_list("passport_id", flat=True)
    )
    pending = set(
        ContactRequest.objects.filter(recruiter=request.user, status="pending")
        .values_list("passport_id", flat=True)
    )
    candidates = []
    for p in passports:
        row = _candidate(p)
        row["shortlisted"] = p.id in shortlisted
        row["requested"] = p.id in pending
        candidates.append(row)
    candidates.sort(key=lambda c: (-c["count"], -c["updated_at"].timestamp()))

    counts: dict[str, dict] = {}
    for p in _visible_passports():
        for s in p.skills or []:
            slug = s.get("slug")
            if not slug:
                continue
            row = counts.setdefault(slug, {"slug": slug, "name": s.get("name") or slug, "n": 0})
            row["n"] += 1
    top_skills = sorted(counts.values(), key=lambda r: (-r["n"], r["name"].lower()))[:10]

    return render(request, "recruiter/dashboard.html", {
        "candidates": candidates,
        "top_skills": top_skills,
        "active_skill": skill,
        "shortlist_count": Shortlist.objects.filter(recruiter=request.user).count(),
        "pending_count": len(pending),
    })


@recruiter_required
def candidate(request, screening_id: str):
    passport = get_object_or_404(_visible_passports(), screening_id=screening_id)
    shortlisted = Shortlist.objects.filter(recruiter=request.user, passport=passport).exists()
    requests = ContactRequest.objects.filter(recruiter=request.user, passport=passport)
    pending = requests.filter(status="pending").first()
    return render(request, "recruiter/candidate.html", {
        "candidate": _candidate(passport),
        "shortlisted": shortlisted,
        "requests": requests,
        "pending": pending,
    })


@recruiter_required
@require_POST
def toggle_shortlist(request, screening_id: str):
    passport = get_object_or_404(_visible_passports(), screening_id=screening_id)
    item, created = Shortlist.objects.get_or_create(recruiter=request.user, passport=passport)
    if not created:
        item.delete()
        messages.success(request, "Removed from your shortlist.")
    else:
        messages.success(request, "Added to your shortlist.")
    return redirect("recruiter-candidate", screening_id=screening_id)


@recruiter_required
@require_POST
def request_contact(request, screening_id: str):
    passport = get_object_or_404(_visible_passports(), screening_id=screening_id)
    message = str(request.POST.get("message") or "").strip()[:600]
    if len(message) < 10:
        messages.error(request, "Write a short message (at least 10 characters).")
        return redirect("recruiter-candidate", screening_id=screening_id)
    if ContactRequest.objects.filter(recruiter=request.user, passport=passport, status="pending").exists():
        messages.error(request, "You already have a pending request with this candidate.")
        return redirect("recruiter-candidate", screening_id=screening_id)
    ContactRequest.objects.create(recruiter=request.user, passport=passport, message=message)
    messages.success(request, "Contact request sent. The candidate decides whether to share details.")
    return redirect("recruiter-candidate", screening_id=screening_id)


@recruiter_required
def requests_view(request):
    items = (
        ContactRequest.objects.filter(recruiter=request.user)
        .select_related("passport")
        .order_by("-created_at")
    )
    return render(request, "recruiter/requests.html", {
        "requests": items,
        "pending_count": items.filter(status="pending").count(),
    })
