from django.db import models
from storage.utils import MediaCleanupMixin

class AppBranding(MediaCleanupMixin, models.Model):
    """
    App & Website Branding configuration.
    Allows administrators to change logo, favicon, site name, and social links.
    """
    media_cleanup_fields = ('logo', 'favicon')

    site_name = models.CharField(max_length=200, default="Divine Melodies")
    tagline = models.CharField(max_length=500, default="Music Production, Studio & Distribution")
    site_description = models.TextField(blank=True, default="Divine Melodies - Spiritual, Sufi and Devotional Studio Productions")

    logo = models.ImageField(upload_to='branding/logos/', blank=True, null=True, help_text="App & Website Header Logo")
    favicon = models.ImageField(upload_to='branding/favicons/', blank=True, null=True, help_text="App Favicon / App Icon")

    contact_email = models.EmailField(blank=True, default="contact@divinemelodies.com")
    contact_phone = models.CharField(max_length=50, blank=True, default="+91 22 2640 8891")
    contact_address = models.TextField(blank=True, default="Divine Melodies Studio A, Bandra West, Mumbai, Maharashtra 400050")

    spotify_url = models.URLField(blank=True)
    apple_music_url = models.URLField(blank=True)
    youtube_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)

    is_active = models.BooleanField(default=True, help_text="Set as the currently active branding")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "App Branding"
        verbose_name_plural = "App Branding"
        ordering = ['-is_active', '-updated_at']

    def __str__(self):
        return f"{self.site_name} {'(Active)' if self.is_active else ''}"

    def save(self, *args, **kwargs):
        if self.is_active:
            # Set all other branding instances to inactive
            AppBranding.objects.exclude(pk=self.pk).update(is_active=False)
        old_instance = AppBranding.objects.filter(pk=self.pk).first() if self.pk else None
        super().save(*args, **kwargs)
        if old_instance:
            self._cleanup_replaced_media(old_instance)

    def delete(self, *args, **kwargs):
        self._cleanup_current_media()
        super().delete(*args, **kwargs)
