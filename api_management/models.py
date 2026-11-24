import secrets
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

def generate_api_key():
    return secrets.token_urlsafe(32)

class APIKey(models.Model):
    name = models.CharField(max_length=150, help_text="Client identifier e.g. 'Android App', 'Web Client'")
    key = models.CharField(max_length=64, unique=True, default=generate_api_key, db_index=True)
    is_active = models.BooleanField(default=True)
    rate_limit = models.CharField(max_length=50, blank=True, default="1000/hour", help_text="e.g. 500/hour or 100/minute")
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True, help_text="Leave blank for indefinite validity")
    last_used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "API Key"
        verbose_name_plural = "API Keys"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.key[:8]}...)"

    def is_valid(self):
        if not self.is_active:
            return False
        if self.expires_at and self.expires_at < timezone.now():
            return False
        return True

    def update_last_used(self):
        self.last_used_at = timezone.now()
        self.save(update_fields=['last_used_at'])
