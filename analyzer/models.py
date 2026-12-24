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


class QuizQuestion(models.Model):
    """One vetted question in a skill's assessment bank.

    Banks are versioned so a bad batch can be retired without deleting rows.
    """

    skill = models.ForeignKey("taxonomy.Skill", on_delete=models.CASCADE, related_name="quiz_questions")
    version = models.PositiveIntegerField(default=1)
    prompt = models.CharField(max_length=400)
    choices = models.JSONField()          # list of exactly 4 strings
    correct_index = models.PositiveSmallIntegerField()
    explanation = models.CharField(max_length=400, blank=True)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["skill", "active", "version"])]

    def __str__(self) -> str:
        return f"{self.skill_id}#{self.pk}"


class QuizAttempt(models.Model):
    """A pseudonymous grading record (sha256 of a client-generated token)."""

    skill = models.ForeignKey("taxonomy.Skill", on_delete=models.CASCADE, related_name="quiz_attempts")
    token_hash = models.CharField(max_length=64, db_index=True)
    score = models.PositiveSmallIntegerField()   # percent
    passed = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["skill", "token_hash", "created_at"])]

    def __str__(self) -> str:
        return f"{self.skill_id}:{'pass' if self.passed else 'fail'}:{self.score}"
