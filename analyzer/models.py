"""
Server-side state for the analyzer is deliberately minimal.

The only thing stored is the extraction cache: a hash of PII-redacted input
text mapped to the *normalized, de-identified* result (skill slugs, counts,
seniority). Raw documents are never stored and resume evidence quotes are
stripped before caching. See analyzer/extraction.py.
"""
from django.db import models


class AnalyzedDocument(models.Model):
    class Kind(models.TextChoices):
        JOB = "job", "Job extraction"
        PROFILE = "profile", "Profile extraction"

    kind = models.CharField(max_length=10, choices=Kind.choices)
    # sha256 hex of the redacted input text. Not reversible, not personal.
    fingerprint = models.CharField(max_length=64, db_index=True)
    payload = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["kind", "fingerprint"], name="analyzer_doc_kind_fp_uniq"),
        ]

    def __str__(self) -> str:
        return f"{self.kind}:{self.fingerprint[:12]}"
