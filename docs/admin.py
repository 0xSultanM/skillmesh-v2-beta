from django.contrib import admin

from .models import DocsVisibilityConfig, DocsSection, DocsSectionVersion, TeamMember


@admin.register(DocsVisibilityConfig)
class DocsVisibilityConfigAdmin(admin.ModelAdmin):
    list_display = ("is_public", "override_enabled", "start_datetime", "end_datetime", "updated_at")
    fieldsets = (
        ("Access Control", {
            "fields": ("is_public", "override_enabled"),
        }),
        ("Schedule", {
            "fields": ("start_datetime", "end_datetime", "duration_hours"),
        }),
        ("Restrictions", {
            "fields": ("restricted_to_emails", "access_token"),
        }),
    )


@admin.register(DocsSection)
class DocsSectionAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "order", "published", "live_data_source", "updated_at")
    list_filter = ("category", "published", "live_data_source")
    search_fields = ("title", "slug", "content")
    prepopulated_fields = {"slug": ("title",)}
    list_editable = ("order", "published")


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ("full_name", "role", "email", "order", "active")
    list_filter = ("active",)
    search_fields = ("full_name", "role", "email")
    list_editable = ("order", "active")
