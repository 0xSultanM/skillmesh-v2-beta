"""Private, invite-only recruiter workspace.

Privacy rules this app must keep:
* recruiters never receive a candidate's display name, proof link, resume, or
  contact details until the candidate accepts a contact request;
* the workspace is generated from opt-in, non-revoked passports only;
* shortlists are private to the recruiter who made them.
"""
from django.conf import settings
from django.db import models


class RecruiterProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="recruiter_profile"
    )
    company = models.CharField(max_length=120)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["company", "user__username"]

    def __str__(self) -> str:
        return f"{self.company} · {self.user.get_username()}"


class Shortlist(models.Model):
    recruiter = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="recruiter_shortlist"
    )
    passport = models.ForeignKey(
        "passport.Passport", on_delete=models.CASCADE, related_name="shortlisted_by"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["recruiter", "passport"], name="uniq_shortlist")
        ]
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"shortlist:{self.passport_id}"


class ContactRequest(models.Model):
    STATUS = [
        ("pending", "Pending"),
        ("accepted", "Accepted"),
        ("declined", "Declined"),
    ]
    recruiter = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="contact_requests"
    )
    passport = models.ForeignKey(
        "passport.Passport", on_delete=models.CASCADE, related_name="contact_requests"
    )
    message = models.CharField(max_length=600)
    status = models.CharField(max_length=12, choices=STATUS, default="pending")
    # Only set when the candidate accepts. Never collected before consent.
    candidate_contact = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    responded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["passport", "status"]),
            models.Index(fields=["recruiter", "status"]),
        ]

    def __str__(self) -> str:
        return f"contact:{self.passport_id}:{self.status}"
