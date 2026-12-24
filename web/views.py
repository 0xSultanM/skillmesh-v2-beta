from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.csrf import ensure_csrf_cookie

from .models import WaitlistSignup


# --- marketing pages --------------------------------------------------------

def home(request):
    return render(request, "web/site/home.html", {"active": "home"})


def product(request):
    return render(request, "web/site/product.html", {"active": "product"})


def pricing(request):
    return render(request, "web/site/pricing.html", {"active": "pricing"})


def about(request):
    return render(request, "web/site/about.html", {"active": "about"})


def terms(request):
    return render(request, "web/site/terms.html", {"active": "terms"})


def verification(request):
    """Pilot waitlist: store one email per signup, nothing else."""
    if request.method == "POST":
        email = (request.POST.get("email") or "").strip().lower()
        try:
            validate_email(email)
        except ValidationError:
            messages.error(request, "That email address does not look right. Check it and try again.")
            return render(request, "web/site/verification.html",
                          {"active": "verification", "email": email}, status=400)
        _, created = WaitlistSignup.objects.get_or_create(
            email=email, defaults={"source": "verification"})
        if created:
            messages.success(request, "You're on the list. We'll write once, when the pilot opens.")
        else:
            messages.success(request, "You're already on the list — nothing else to do.")
        return HttpResponseRedirect(reverse("verification"))
    return render(request, "web/site/verification.html", {"active": "verification"})


# --- application pages ------------------------------------------------------

@ensure_csrf_cookie
def index(request):
    return render(request, "web/index.html")


@ensure_csrf_cookie
def roadmap(request):
    """Expanded learning roadmap between the fit report and TutMesh."""
    return render(request, "web/roadmap.html")


def result(request):
    """Analysis result page - shows fit summary only."""
    return render(request, "web/result.html")


@ensure_csrf_cookie
def tutmesh(request):
    """Browser-only roadmap tracker. Roadmaps and progress live in localStorage."""
    return render(request, "web/tutmesh.html")


@ensure_csrf_cookie
def history(request):
    """Browser-only history of saved analyses."""
    return render(request, "web/history.html")


@ensure_csrf_cookie
def quiz(request, slug):
    """Skill verification page; the quiz itself is graded by the analyzer API."""
    from taxonomy.normalizer import get_index

    info = get_index().skills.get(slug)
    return render(request, "web/quiz.html", {
        "skill_slug": slug,
        "skill_name": info.name if info else slug.replace("-", " ").title(),
    })


@ensure_csrf_cookie
def passport_page(request):
    """Create/update the proof link. Only passed assessments are published."""
    return render(request, "web/site/passport.html", {"active": "passport"})


def method(request):
    """Public explanation of the score and evidence model."""
    return render(request, "web/site/method.html", {"active": ""})


def privacy(request):
    return render(request, "web/privacy.html")
