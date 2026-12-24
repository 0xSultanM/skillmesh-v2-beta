"""Template context for deployment-specific chrome."""
from __future__ import annotations

import os

from django.conf import settings


def deployment(request):
    """Expose whether we are running on Vercel.

    Vercel-only endpoints (/_vercel/insights/...) exist only there, so templates
    gate them on this flag and local development stays console-clean.
    """
    on_vercel = bool(os.getenv("VERCEL"))
    return {
        "VERCEL": on_vercel,
        "VERCEL_ANALYTICS": on_vercel and settings.SKILLMESH.get("VERCEL_ANALYTICS", True),
    }
