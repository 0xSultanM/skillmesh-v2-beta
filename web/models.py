from django.db import models


class WaitlistSignup(models.Model):
    """Email opt-in for product pilots. Single purpose; removed on request."""

    email = models.EmailField(unique=True)
    source = models.CharField(max_length=40, default="verification")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.source} @ {self.created_at:%Y-%m-%d}"
