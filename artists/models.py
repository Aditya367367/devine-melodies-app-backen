from django.db import models
from django.utils.text import slugify
from storage.utils import MediaCleanupMixin

class ArtistRole(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'name']
        verbose_name = "Artist Role"
        verbose_name_plural = "Artist Roles"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

class Artist(MediaCleanupMixin, models.Model):
    media_cleanup_fields = ('avatar', 'banner_art')

    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=250, unique=True, blank=True)
    role_display = models.CharField(max_length=150, blank=True, help_text="e.g. 'Devotional Vocalist & Composer'")
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='artists/avatars/', blank=True, null=True)
    banner_art = models.ImageField(upload_to='artists/banners/', blank=True, null=True)

    location = models.CharField(max_length=150, default="Mumbai, India")
    followers_count = models.CharField(max_length=50, default="120K", help_text="e.g. '120K' or '45,000'")
    is_verified = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    roles = models.ManyToManyField(ArtistRole, blank=True, related_name='artists')

    # Socials
    spotify = models.URLField(blank=True)
    apple_music = models.URLField(blank=True)
    youtube = models.URLField(blank=True)
    instagram = models.URLField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'name']
        verbose_name = "Artist"
        verbose_name_plural = "Artists"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1
            while Artist.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug

        old_instance = Artist.objects.filter(pk=self.pk).first() if self.pk else None
        super().save(*args, **kwargs)
        if old_instance:
            self._cleanup_replaced_media(old_instance)

    def delete(self, *args, **kwargs):
        self._cleanup_current_media()
        super().delete(*args, **kwargs)
