from django.db import models


class SupportTicket(models.Model):
    class Category(models.TextChoices):
        GENERAL = 'general', 'General question'
        PLAYBACK = 'playback', 'Playback / audio issue'
        ACCOUNT = 'account', 'Account & privacy'
        LICENSING = 'licensing', 'Licensing & distribution'
        STUDIO = 'studio', 'Studio booking'
        BUG = 'bug', 'Report a bug'

    class Status(models.TextChoices):
        OPEN = 'open', 'Open'
        IN_PROGRESS = 'in_progress', 'In progress'
        RESOLVED = 'resolved', 'Resolved'

    name = models.CharField(max_length=100)
    email = models.EmailField(max_length=254)
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.GENERAL)
    subject = models.CharField(max_length=150)
    message = models.TextField(max_length=5000)
    app_version = models.CharField(max_length=40, blank=True)
    platform = models.CharField(max_length=20, blank=True)

    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN, db_index=True)
    email_sent = models.BooleanField(default=False, help_text="Whether the notification reached the support inbox")
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Support Ticket'
        verbose_name_plural = 'Support Tickets'

    def __str__(self):
        return f"#{self.pk} {self.subject} ({self.email})"

    @property
    def reference(self):
        return f"DM-{self.pk:06d}" if self.pk else ''
