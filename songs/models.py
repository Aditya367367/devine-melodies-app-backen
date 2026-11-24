import os
import mutagen
from django.db import models
from django.utils.text import slugify
from storage.utils import MediaCleanupMixin

def get_audio_duration_info(file_path):
    """Extract duration in MM:SS and seconds from audio file using mutagen"""
    try:
        if os.path.exists(file_path):
            audio = mutagen.File(file_path)
            if audio is not None and audio.info:
                duration_seconds = int(audio.info.length)
                minutes = duration_seconds // 60
                seconds = duration_seconds % 60
                return f"{minutes:02d}:{seconds:02d}", duration_seconds
    except Exception as e:
        print(f"Error reading audio duration: {e}")
    return None, None

class Song(MediaCleanupMixin, models.Model):
    media_cleanup_fields = ('cover_art', 'audio_file')

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=250, unique=True, blank=True)
    album = models.ForeignKey(
        'albums.Album',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='songs'
    )
    track_number = models.PositiveIntegerField(default=1)
    artist_display = models.CharField(max_length=200, help_text="e.g. 'Aria Vox · Satyam'")

    genre = models.CharField(max_length=100, default="Sufi Fusion")
    language = models.CharField(max_length=50, default="Hindi")
    duration = models.CharField(max_length=20, default="05:00", help_text="MM:SS")
    duration_seconds = models.PositiveIntegerField(default=300)

    cover_art = models.ImageField(upload_to='songs/covers/', blank=True, null=True)
    audio_file = models.FileField(upload_to='songs/audio/', blank=True, null=True)
    audio_url = models.URLField(blank=True, help_text="Direct streaming CDN or audio URL")

    isrc = models.CharField(max_length=50, blank=True, default="ISRC-IN-D01-26-00142")
    label = models.CharField(max_length=100, default="DivineMelodies")
    bpm = models.PositiveIntegerField(default=78)
    base_frequency = models.FloatField(default=220.0, help_text="Hz (e.g. 220, 432)")
    accent_color = models.CharField(max_length=30, default="#22D3EE")

    # User requirement: trending section should only have true or false
    is_trending = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Set to True to show this track in the App Trending section"
    )
    is_featured = models.BooleanField(default=False, db_index=True)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    backstory = models.TextField(blank=True, help_text="Studio background narrative / recording notes")
    producer_credits = models.CharField(max_length=250, blank=True)
    lyrics = models.JSONField(
        default=list,
        blank=True,
        help_text="List of lyric line objects: [{'timeSec': 12, 'text': '...', 'isChorus': true}]"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', '-created_at']
        verbose_name = "Song"
        verbose_name_plural = "Songs"

    def __str__(self):
        return f"{self.title} - {self.artist_display}"

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1
            while Song.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug

        old_instance = Song.objects.filter(pk=self.pk).first() if self.pk else None

        # Auto-extract duration from audio file if uploaded
        if self.audio_file:
            try:
                if hasattr(self.audio_file, 'path') and os.path.exists(self.audio_file.path):
                    dur_str, dur_sec = get_audio_duration_info(self.audio_file.path)
                    if dur_str and dur_sec:
                        self.duration = dur_str
                        self.duration_seconds = dur_sec
            except Exception:
                pass

        super().save(*args, **kwargs)
        if old_instance:
            self._cleanup_replaced_media(old_instance)

    def delete(self, *args, **kwargs):
        self._cleanup_current_media()
        super().delete(*args, **kwargs)

class SongArtist(models.Model):
    """Junction model connecting Song and Artist with role specifications"""
    song = models.ForeignKey(Song, on_delete=models.CASCADE, related_name='song_artists')
    artist = models.ForeignKey('artists.Artist', on_delete=models.CASCADE, related_name='song_associations')
    roles = models.ManyToManyField('artists.ArtistRole', blank=True, related_name='song_artist_roles')
    role_name = models.CharField(max_length=100, default="Singer", help_text="e.g. Singer, Composer, Producer")
    is_primary = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'artist__name']
        unique_together = ['song', 'artist']
        verbose_name = "Song Artist"
        verbose_name_plural = "Song Artists"

    def __str__(self):
        return f"{self.artist.name} ({self.role_name}) on {self.song.title}"
