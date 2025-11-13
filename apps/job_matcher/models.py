from django.db import models
from django.contrib.auth.models import User
import uuid


class Job(models.Model):
    # Unique external identifier from Adzuna/Jooble APIs
    external_id = models.CharField(
        max_length=255,
        unique=True,
        null=True,
        blank=True,
        help_text="External job ID from API (Adzuna, Jooble, etc.)"
    )

    title = models.CharField(max_length=200)
    company = models.CharField(max_length=200)
    location = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    requirements = models.TextField(blank=True)
    apply_link = models.URLField(blank=True, null=True)
    posted_date = models.DateTimeField()
    salary = models.CharField(max_length=100, blank=True, null=True)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # In case API doesn’t provide an external_id
    def save(self, *args, **kwargs):
        if not self.external_id:
            self.external_id = f"local-{uuid.uuid4().hex[:12]}"
        super().save(*args, **kwargs)

    class Meta:
        indexes = [
            models.Index(fields=["external_id"]),
            models.Index(fields=["title", "company"]),
        ]
        verbose_name = "Job"
        verbose_name_plural = "Jobs"
        ordering = ["-posted_date"]

    def __str__(self):
        return f"{self.title} at {self.company} ({self.location or 'N/A'})"


class JobMatch(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    match_score = models.FloatField()
    matching_skills = models.JSONField(default=list)
    missing_skills = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "job")
        ordering = ["-match_score", "-created_at"]
        verbose_name = "Job Match"
        verbose_name_plural = "Job Matches"

    def __str__(self):
        return f"{self.user.username} → {self.job.title} ({self.match_score:.2f})"
