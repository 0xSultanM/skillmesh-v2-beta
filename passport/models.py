"""Public proof-of-skill passports.

A passport is a capability URL: anyone holding the link can view it, and the
owner token (the same pseudonymous token used for quizzes) is the only way to
update or revoke it.

Privacy by construction:
* only *passed assessments* are published - never resume text;
* no email, IP, or account is stored;
* a display name is optional, and the page asks search engines not to index it.
"""
import secrets

from django.db import models


def new_public_id() -> str:
    return secrets.token_urlsafe(16)


class Passport(models.Model):
    public_id = models.CharField(max_length=32, unique=True, default=new_public_id, editable=False)
    owner_hash = models.CharField(max_length=64, unique=True)  # sha256 of the client token
    display_name = models.CharField(max_length=80, blank=True)
    headline = models.CharField(max_length=120, blank=True)
    skills = models.JSONField(default=list)  # [{slug, name, level, verified_at}]
    progress = models.JSONField(default=dict, blank=True)  # goal proof snapshot (opt-in)
    revoked = models.BooleanField(default=False)
    # Blind screening: opt-in only, and the board never receives the name.
    discoverable = models.BooleanField(default=False)
    screening_id = models.CharField(max_length=32, unique=True, null=True, blank=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"passport:{self.public_id[:8]}"
