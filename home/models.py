from django.db import models
from storage.utils import MediaCleanupMixin

class HomeScreenConfig(MediaCleanupMixin, models.Model):
    """
    Controls the Home Screen Top Section:
    - Banner / Top Section image
    - Headline and subtitle
    - Featured top song (e.g. Sacred Resonance)
    - Action buttons
    """
    media_cleanup_fields = ('hero_image',)

    title = models.CharField(max_length=250, default="Music Production, Studio & Distribution for Independent Artists")
    subtitle = models.TextField(default="Featured releases & studio spotlight recorded live in Mumbai Studio A")
    hero_image = models.ImageField(upload_to='home/hero/', blank=True, null=True, help_text="Home screen top banner image")

    featured_song = models.ForeignKey(
        'songs.Song',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='home_featured_spots',
        help_text="Select which song appears prominently on the Home Screen top hero section"
    )

    primary_button_text = models.CharField(max_length=50, default="Stream Master")
    secondary_button_text = models.CharField(max_length=50, default="View Album")
    secondary_route = models.CharField(max_length=100, default="album-detail")

    is_active = models.BooleanField(default=True, help_text="Only active config will be returned to the app")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Home Screen Top Section Config"
        verbose_name_plural = "Home Screen Top Section Configs"
        ordering = ['-is_active', '-updated_at']

    def __str__(self):
        song_title = self.featured_song.title if self.featured_song else "No Song"
        return f"Home Top Section [{song_title}] {'(Active)' if self.is_active else ''}"

    def save(self, *args, **kwargs):
        if self.is_active:
            HomeScreenConfig.objects.exclude(pk=self.pk).update(is_active=False)
        old_instance = HomeScreenConfig.objects.filter(pk=self.pk).first() if self.pk else None
        super().save(*args, **kwargs)
        if old_instance:
            self._cleanup_replaced_media(old_instance)

    def delete(self, *args, **kwargs):
        self._cleanup_current_media()
        super().delete(*args, **kwargs)
