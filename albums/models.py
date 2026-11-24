from django.db import models
from django.utils.text import slugify
from storage.utils import MediaCleanupMixin

class Album(MediaCleanupMixin, models.Model):
    media_cleanup_fields = ('cover_art',)

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=250, unique=True, blank=True)
    primary_artist = models.ForeignKey(
        'artists.Artist',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='albums'
    )
    cover_art = models.ImageField(upload_to='albums/covers/', blank=True, null=True)
    release_year = models.PositiveIntegerField(default=2026)
    release_date = models.DateField(null=True, blank=True)
    genre = models.CharField(max_length=100, default="Sufi Fusion")
    label = models.CharField(max_length=150, default="DivineMelodies")
    description = models.TextField(blank=True)

    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', '-release_year', 'title']
        verbose_name = "Album"
        verbose_name_plural = "Albums"

    def __str__(self):
        artist_name = self.primary_artist.name if self.primary_artist else "Various Artists"
        return f"{self.title} - {artist_name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1
            while Album.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug

        old_instance = Album.objects.filter(pk=self.pk).first() if self.pk else None
        super().save(*args, **kwargs)
        if old_instance:
            self._cleanup_replaced_media(old_instance)

    def delete(self, *args, **kwargs):
        self._cleanup_current_media()
        super().delete(*args, **kwargs)

    @property
    def song_count(self):
        return self.songs.filter(is_active=True).count()
