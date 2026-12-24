from django.contrib import admin

from .models import ContactRequest, RecruiterProfile, Shortlist


@admin.register(RecruiterProfile)
class RecruiterProfileAdmin(admin.ModelAdmin):
    list_display = ("company", "user", "is_active", "created_at")
    list_filter = ("is_active", "company")
    search_fields = ("company", "user__username", "user__email")
    autocomplete_fields = ("user",)


@admin.register(Shortlist)
class ShortlistAdmin(admin.ModelAdmin):
    list_display = ("recruiter", "passport", "created_at")
    search_fields = ("recruiter__username", "passport__screening_id")


@admin.register(ContactRequest)
class ContactRequestAdmin(admin.ModelAdmin):
    list_display = ("recruiter", "passport", "status", "created_at", "responded_at")
    list_filter = ("status",)
    search_fields = ("recruiter__username", "passport__screening_id", "message")
    readonly_fields = ("created_at", "responded_at")
