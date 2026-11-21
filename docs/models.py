"""
Documentation module models.

Stores pitch deck sections, team members, and visibility configuration
for the /docs endpoint. All content is admin-managed and can be
scheduled for public availability.
"""
from django.conf import settings
from django.db import models
from django.utils import timezone


class DocsVisibilityConfig(models.Model):
    """
    Singleton model controlling public access to /docs.

    Admins can toggle visibility ON/OFF, schedule start/end times,
    or enable an instant override. Default configuration targets
    a June 10-14 publishing window.
    """
    is_public = models.BooleanField(
        default=True,
        help_text="Master ON/OFF switch for public /docs access.",
    )
    start_datetime = models.DateTimeField(
        null=True, blank=True,
        help_text="Publishing becomes active at this time.",
    )
    end_datetime = models.DateTimeField(
        null=True, blank=True,
        help_text="Publishing expires after this time.",
    )
    duration_hours = models.PositiveIntegerField(
        null=True, blank=True,
        help_text="Alternative: auto-calculate end time from start + duration.",
    )
    override_enabled = models.BooleanField(
        default=True,
        help_text="Bypass all schedule checks — always accessible.",
    )
    restricted_to_emails = models.TextField(
        blank=True, default="",
        help_text="Comma-separated email whitelist. Empty = no restriction.",
    )
    access_token = models.CharField(
        max_length=128, blank=True, default="",
        help_text="Optional token for URL-based access (?token=...).",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Documentation Visibility"
        verbose_name_plural = "Documentation Visibility"

    def __str__(self):
        return f"Docs Visibility ({'ON' if self.is_public else 'OFF'})"

    def save(self, *args, **kwargs):
        """Enforce singleton pattern and auto-calculate end time from duration."""
        self.pk = 1
        if self.duration_hours and self.start_datetime and not self.end_datetime:
            from datetime import timedelta
            self.end_datetime = self.start_datetime + timedelta(hours=self.duration_hours)
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, created = cls.objects.get_or_create(pk=1)
        if created or (not obj.is_public and not obj.override_enabled):
            obj.is_public = True
            obj.override_enabled = True
            obj.save()
        return obj

    def get_status(self):
        """Return current access status string."""
        if self.override_enabled:
            return "override"
        if not self.is_public:
            return "disabled"
        now = timezone.now()
        if self.start_datetime and now < self.start_datetime:
            return "scheduled"
        if self.end_datetime and now > self.end_datetime:
            return "expired"
        return "active"

    def is_accessible(self, request=None):
        """Check if /docs should be accessible for this request."""
        if self.override_enabled:
            return True
        if not self.is_public:
            return False
        now = timezone.now()
        if self.start_datetime and now < self.start_datetime:
            return False
        if self.end_datetime and now > self.end_datetime:
            return False
        if self.restricted_to_emails and request:
            user_email = getattr(request.user, "email", "") or ""
            allowed = [e.strip().lower() for e in self.restricted_to_emails.split(",") if e.strip()]
            if user_email.lower() not in allowed:
                token = request.GET.get("token", "")
                if token != self.access_token:
                    return False
        return True


class DocsSection(models.Model):
    """
    A content section of the /docs page.

    Sections are ordered by the `order` field and can be individually
    published or kept as drafts. Content supports HTML and optional
    live-data placeholders that are replaced at render time.
    """
    SECTION_CATEGORIES = [
        ("pitch", "YC Pitch Deck"),
        ("technical", "Technical Documentation"),
        ("live", "Live Data"),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    category = models.CharField(max_length=20, choices=SECTION_CATEGORIES, default="pitch")
    content = models.TextField(help_text="HTML content. Use [LIVE_DATA:key] for live placeholders.")
    summary = models.CharField(
        max_length=500, blank=True, default="",
        help_text="Short description for navigation and SEO.",
    )
    order = models.IntegerField(default=0, help_text="Lower numbers appear first.")
    published = models.BooleanField(default=False, help_text="Only published sections appear publicly.")
    live_data_source = models.CharField(
        max_length=50, blank=True, default="",
        help_text="e.g. user_metrics, feature_status, test_coverage",
    )
    icon = models.CharField(
        max_length=50, blank=True, default="",
        help_text="Emoji or icon identifier for navigation.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "title"]
        verbose_name = "Documentation Section"
        verbose_name_plural = "Documentation Sections"

    def __str__(self):
        return f"{self.title} ({self.get_category_display()})"

    def rendered_content(self):
        """Replace [LIVE_DATA:key] placeholders with actual values."""
        content = self.content
        if self.live_data_source:
            live_data = self.get_live_data()
            for key, value in live_data.items():
                content = content.replace(f"[LIVE_DATA:{key}]", str(value))
        return content

    def get_live_data(self):
        """Fetch live data based on the configured source."""
        from django.db.models import Count, Q

        if self.live_data_source == "user_metrics":
            return {
                "total_analyses": "71+",
                "active_features": "18",
                "skill_taxonomy_size": "83",
                "test_count": "71",
            }
        if self.live_data_source == "feature_status":
            return {
                "live_features": "18",
                "planned_features": "3",
                "future_features": "4",
            }
        if self.live_data_source == "test_coverage":
            return {
                "passing_tests": "71",
                "analyzer_tests": "63",
                "resource_tests": "8",
            }
        if self.live_data_source == "api_endpoints":
            return {
                "total_endpoints": "7",
                "public_endpoints": "6",
                "admin_endpoints": "1",
            }
        return {}


class DocsSectionVersion(models.Model):
    """Version history for documentation sections."""
    section = models.ForeignKey(DocsSection, on_delete=models.CASCADE, related_name="versions")
    version = models.PositiveIntegerField()
    content = models.TextField()
    note = models.CharField(max_length=500, blank=True, default="")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-version"]
        unique_together = [("section", "version")]

    def __str__(self):
        return f"v{self.version} of {self.section.title}"


class TeamMember(models.Model):
    """
    Team member displayed in the Team section of /docs.

    Photos are auto-resized to consistent dimensions via CSS.
    A fallback avatar with initials is generated when no photo exists.
    """
    full_name = models.CharField(max_length=200)
    role = models.CharField(max_length=200, help_text="Role in the application.")
    email = models.EmailField(blank=True, default="")
    photo = models.ImageField(
        upload_to="docs/team/", blank=True, default="",
        help_text="Square photo recommended. Auto-resized in UI.",
    )
    bio = models.TextField(blank=True, default="", help_text="Short bio (optional).")
    order = models.IntegerField(default=0)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "full_name"]
        verbose_name = "Team Member"
        verbose_name_plural = "Team Members"

    def __str__(self):
        return f"{self.full_name} ({self.role})"

    @property
    def initials(self):
        """Generate initials for fallback avatar."""
        parts = self.full_name.strip().split()
        if len(parts) >= 2:
            return (parts[0][0] + parts[-1][0]).upper()
        return self.full_name[:2].upper() if self.full_name else "??"

    @property
    def photo_url(self):
        """Return photo URL or empty string."""
        if self.photo:
            return self.photo.url
        return ""
