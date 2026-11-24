from django.contrib import admin
from .models import Song, SongArtist

class SongArtistInline(admin.TabularInline):
    model = SongArtist
    extra = 1
    autocomplete_fields = ('artist',)

@admin.register(Song)
class SongAdmin(admin.ModelAdmin):
    list_display = ('title', 'artist_display', 'album', 'genre', 'duration', 'is_trending', 'is_featured', 'is_active', 'order')
    list_filter = ('is_trending', 'is_featured', 'is_active', 'genre', 'language', 'label')
    list_editable = ('is_trending', 'is_featured', 'is_active', 'order')
    search_fields = ('title', 'artist_display', 'album__title', 'isrc')
    prepopulated_fields = {'slug': ('title',)}
    autocomplete_fields = ('album',)
    inlines = [SongArtistInline]

    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'album', 'track_number', 'artist_display', 'genre', 'language', 'label')
        }),
        ('Audio & Media', {
            'fields': ('cover_art', 'audio_file', 'audio_url', 'duration', 'duration_seconds')
        }),
        ('Display & Curation Flags', {
            'fields': ('is_trending', 'is_featured', 'is_active', 'order'),
            'description': 'Toggle is_trending to display this song in the App Trending section.'
        }),
        ('Acoustic & Production Metadata', {
            'fields': ('isrc', 'bpm', 'base_frequency', 'accent_color', 'producer_credits')
        }),
        ('Lyrics & Studio Notes', {
            'fields': ('backstory', 'lyrics'),
            'classes': ('collapse',)
        }),
    )
