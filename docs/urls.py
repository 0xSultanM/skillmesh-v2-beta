from django.urls import path

from . import views

app_name = "docs"

urlpatterns = [
    # Public routes
    path("", views.docs_public, name="docs_public"),
    path("api/sections/", views.docs_api_sections, name="docs_api_sections"),
    path("api/team/", views.docs_api_team, name="docs_api_team"),
    path("api/visibility/", views.docs_api_visibility, name="docs_api_visibility"),
    path("api/stats/", views.docs_api_stats, name="docs_api_stats"),

    # Admin routes (protected by @staff_member_required in views)
    path("admin/", views.docs_admin_panel, name="docs_admin_panel"),
    path("admin/sections/", views.docs_admin_sections, name="docs_admin_sections"),
    path("admin/team/", views.docs_admin_team, name="docs_admin_team"),
    path("admin/visibility/", views.docs_admin_visibility, name="docs_admin_visibility"),
]
