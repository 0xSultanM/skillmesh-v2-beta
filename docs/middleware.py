"""
Access control middleware for the /docs endpoint.

Checks DocsVisibilityConfig before allowing access to public docs pages.
Admin routes and API endpoints for staff are exempt.
"""
from django.shortcuts import render
from django.http import HttpResponseForbidden

from .models import DocsVisibilityConfig


class DocsAccessMiddleware:
    """
    Middleware that enforces visibility rules on /docs routes.

    Skips admin routes (/docs/admin/) and API routes that require
    staff authentication (those are protected separately).
    """

    EXEMPT_PREFIXES = ["/docs/admin", "/docs/api/"]

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.path.startswith("/docs"):
            return self.get_response(request)

        for prefix in self.EXEMPT_PREFIXES:
            if request.path.startswith(prefix):
                return self.get_response(request)

        config = DocsVisibilityConfig.load()
        status = config.get_status()

        if status == "disabled":
            return render(request, "docs/unavailable.html", {
                "message": "Documentation is currently unavailable.",
                "status": "disabled",
            }, status=403)

        if status == "scheduled" and config.start_datetime:
            return render(request, "docs/scheduled.html", {
                "start_datetime": config.start_datetime,
                "status": "scheduled",
            }, status=403)

        if status == "expired":
            return render(request, "docs/expired.html", {
                "status": "expired",
            }, status=403)

        if status == "active" and config.restricted_to_emails:
            user_email = getattr(request.user, "email", "") or ""
            allowed = [e.strip().lower() for e in config.restricted_to_emails.split(",") if e.strip()]
            token = request.GET.get("token", "")
            if user_email.lower() not in allowed and token != config.access_token:
                return render(request, "docs/unavailable.html", {
                    "message": "Access restricted. Please contact the administrator.",
                    "status": "restricted",
                }, status=403)

        return self.get_response(request)
