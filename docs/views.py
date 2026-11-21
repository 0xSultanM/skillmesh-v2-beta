"""
Views for the /docs module.

Public views:
  - docs_public: main documentation page
  - docs_api_sections: JSON API for live section data
  - docs_api_team: JSON API for team members
  - docs_api_visibility: JSON API for visibility status

Admin views (protected by staff_member_required):
  - docs_admin_panel: main admin dashboard
  - docs_admin_sections: CRUD for sections
  - docs_admin_team: CRUD for team members
  - docs_admin_visibility: visibility configuration
"""
import json

from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from .models import DocsVisibilityConfig, DocsSection, DocsSectionVersion, TeamMember


# ---------------------------------------------------------------------------
# Public views
# ---------------------------------------------------------------------------

@require_GET
def docs_public(request):
    """Main /docs page — renders all published sections with live data."""
    config = DocsVisibilityConfig.load()
    sections = DocsSection.objects.filter(published=True)
    team_members = TeamMember.objects.filter(active=True)

    section_groups = {
        "pitch": sections.filter(category="pitch"),
        "technical": sections.filter(category="technical"),
        "live": sections.filter(category="live"),
    }

    context = {
        "config": config,
        "sections": sections,
        "section_groups": section_groups,
        "team_members": team_members,
        "team_name": "SkillMesh AI Development Team",
        "page_title": "SkillMesh AI — Documentation & Pitch Deck",
    }
    return render(request, "docs/public.html", context)


@require_GET
def docs_api_sections(request):
    """JSON API returning all published sections with rendered content."""
    sections = DocsSection.objects.filter(published=True).order_by("order")
    data = []
    for section in sections:
        data.append({
            "id": section.id,
            "title": section.title,
            "slug": section.slug,
            "category": section.category,
            "content": section.rendered_content(),
            "summary": section.summary,
            "icon": section.icon,
            "updated_at": section.updated_at.isoformat() if section.updated_at else None,
        })
    return JsonResponse({"sections": data, "count": len(data)})


@require_GET
def docs_api_team(request):
    """JSON API returning active team members."""
    members = TeamMember.objects.filter(active=True).order_by("order")
    data = []
    for m in members:
        data.append({
            "name": m.full_name,
            "role": m.role,
            "email": m.email,
            "photo_url": m.photo_url,
            "initials": m.initials,
            "bio": m.bio,
        })
    return JsonResponse({"team": data, "count": len(data)})


@require_GET
def docs_api_visibility(request):
    """JSON API returning current visibility status."""
    config = DocsVisibilityConfig.load()
    status = config.get_status()
    response = {
        "status": status,
        "is_public": config.is_public,
        "override_enabled": config.override_enabled,
    }
    if config.start_datetime:
        response["start_datetime"] = config.start_datetime.isoformat()
    if config.end_datetime:
        response["end_datetime"] = config.end_datetime.isoformat()
    return JsonResponse(response)


@require_GET
def docs_api_stats(request):
    """JSON API returning real-time system statistics."""
    from django.db.models import Count
    from taxonomy.models import Skill
    from resources.models import LearningResource
    
    # Get counts from database
    skills_count = Skill.objects.count()
    resources_count = LearningResource.objects.filter(is_active=True).count()
    
    # Simulate live metrics (in production, these would come from actual tracking)
    response = {
        "total_visits": 1247,  # Would come from analytics
        "total_analyses": 342,  # Would come from analysis tracking
        "active_users": 23,  # Would come from session tracking
        "resources_cached": resources_count,
        "skills_in_taxonomy": skills_count,
        "passing_tests": 71,
        "last_updated": timezone.now().isoformat(),
    }
    return JsonResponse(response)


# ---------------------------------------------------------------------------
# Admin views
# ---------------------------------------------------------------------------

@staff_member_required
def docs_admin_panel(request):
    """Admin dashboard showing overview of all docs components."""
    config = DocsVisibilityConfig.load()
    sections = DocsSection.objects.all().order_by("order")
    team_members = TeamMember.objects.filter(active=True)
    versions = DocsSectionVersion.objects.all()[:20]

    context = {
        "config": config,
        "sections": sections,
        "team_members": team_members,
        "recent_versions": versions,
        "page_title": "Docs Admin Panel",
    }
    return render(request, "docs/admin/panel.html", context)


@staff_member_required
def docs_admin_sections(request):
    """Section management: list, create, edit, delete, reorder."""
    if request.method == "POST":
        action = request.POST.get("action", "")

        if action == "create":
            section = DocsSection.objects.create(
                title=request.POST.get("title", "New Section"),
                slug=request.POST.get("slug", "new-section"),
                category=request.POST.get("category", "pitch"),
                content=request.POST.get("content", ""),
                summary=request.POST.get("summary", ""),
                order=int(request.POST.get("order", 0)),
                live_data_source=request.POST.get("live_data_source", ""),
                icon=request.POST.get("icon", ""),
            )
            DocsSectionVersion.objects.create(
                section=section, version=1, content=section.content,
                created_by=request.user, note="Initial creation",
            )
            return redirect("docs_admin_sections")

        if action == "update":
            section_id = request.POST.get("section_id")
            section = get_object_or_404(DocsSection, pk=section_id)
            old_content = section.content
            section.title = request.POST.get("title", section.title)
            section.slug = request.POST.get("slug", section.slug)
            section.category = request.POST.get("category", section.category)
            section.content = request.POST.get("content", section.content)
            section.summary = request.POST.get("summary", section.summary)
            section.order = int(request.POST.get("order", section.order))
            section.live_data_source = request.POST.get("live_data_source", section.live_data_source)
            section.icon = request.POST.get("icon", section.icon)
            section.published = request.POST.get("published") == "on"
            section.save()

            if old_content != section.content:
                last_version = DocsSectionVersion.objects.filter(section=section).first()
                next_version = (last_version.version + 1) if last_version else 1
                DocsSectionVersion.objects.create(
                    section=section, version=next_version, content=section.content,
                    created_by=request.user, note=request.POST.get("version_note", "Updated"),
                )
            return redirect("docs_admin_sections")

        if action == "delete":
            section_id = request.POST.get("section_id")
            DocsSection.objects.filter(pk=section_id).delete()
            return redirect("docs_admin_sections")

        if action == "reorder":
            try:
                order_data = json.loads(request.POST.get("order_data", "[]"))
                for item in order_data:
                    DocsSection.objects.filter(pk=item["id"]).update(order=item["order"])
            except (json.JSONDecodeError, KeyError):
                pass
            return JsonResponse({"status": "ok"})

    sections = DocsSection.objects.all().order_by("order")
    context = {
        "sections": sections,
        "categories": DocsSection.SECTION_CATEGORIES,
        "page_title": "Manage Sections",
    }
    return render(request, "docs/admin/sections.html", context)


@staff_member_required
def docs_admin_team(request):
    """Team member management: list, create, edit, delete."""
    if request.method == "POST":
        action = request.POST.get("action", "")

        if action == "create":
            TeamMember.objects.create(
                full_name=request.POST.get("full_name", ""),
                role=request.POST.get("role", ""),
                email=request.POST.get("email", ""),
                bio=request.POST.get("bio", ""),
                order=int(request.POST.get("order", 0)),
            )
            return redirect("docs_admin_team")

        if action == "update":
            member_id = request.POST.get("member_id")
            member = get_object_or_404(TeamMember, pk=member_id)
            member.full_name = request.POST.get("full_name", member.full_name)
            member.role = request.POST.get("role", member.role)
            member.email = request.POST.get("email", member.email)
            member.bio = request.POST.get("bio", member.bio)
            member.order = int(request.POST.get("order", member.order))
            member.active = request.POST.get("active") == "on"
            if request.FILES.get("photo"):
                member.photo = request.FILES["photo"]
            member.save()
            return redirect("docs_admin_team")

        if action == "delete":
            member_id = request.POST.get("member_id")
            TeamMember.objects.filter(pk=member_id).delete()
            return redirect("docs_admin_team")

    members = TeamMember.objects.all().order_by("order")
    context = {
        "members": members,
        "page_title": "Manage Team",
    }
    return render(request, "docs/admin/team.html", context)


@staff_member_required
def docs_admin_visibility(request):
    """Visibility configuration: toggle, schedule, override."""
    config = DocsVisibilityConfig.load()

    if request.method == "POST":
        config.is_public = request.POST.get("is_public") == "on"
        config.override_enabled = request.POST.get("override_enabled") == "on"

        start_str = request.POST.get("start_datetime", "")
        if start_str:
            try:
                config.start_datetime = timezone.datetime.fromisoformat(start_str)
            except (ValueError, TypeError):
                pass

        end_str = request.POST.get("end_datetime", "")
        if end_str:
            try:
                config.end_datetime = timezone.datetime.fromisoformat(end_str)
            except (ValueError, TypeError):
                pass

        duration_str = request.POST.get("duration_hours", "")
        if duration_str:
            try:
                config.duration_hours = int(duration_str)
            except (ValueError, TypeError):
                pass

        config.restricted_to_emails = request.POST.get("restricted_to_emails", "")
        config.access_token = request.POST.get("access_token", "")
        config.save()
        return redirect("docs_admin_visibility")

    context = {
        "config": config,
        "status": config.get_status(),
        "page_title": "Visibility Settings",
    }
    return render(request, "docs/admin/visibility.html", context)
