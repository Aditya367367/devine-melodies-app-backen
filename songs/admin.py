from django.contrib import admin
from .models import Song, SongArtist

class SongArtistInline(admin.TabularInline):
    model = SongArtist
    extra = 1
    autocomplete_fields = ('artist',)
    fields = ('artist', 'role_name', 'is_primary', 'order')

@admin.register(Song)
class SongAdmin(admin.ModelAdmin):
    list_display = ('title', 'primary_artist', 'artist_display', 'album', 'genre', 'duration', 'is_trending', 'is_featured', 'is_active', 'order')
    list_filter = ('is_trending', 'is_featured', 'is_active', 'primary_artist', 'genre', 'language', 'label')
    list_editable = ('is_trending', 'is_featured', 'is_active', 'order')
    search_fields = ('title', 'artist_display', 'primary_artist__name', 'album__title', 'isrc')
    prepopulated_fields = {'slug': ('title',)}
    autocomplete_fields = ('album', 'primary_artist')
    inlines = [SongArtistInline]

    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'primary_artist', 'artist_display', 'album', 'track_number', 'genre', 'language', 'label')
        }),
        ('Song Description (Displayed on Mobile Song Page)', {
            'fields': ('description',),
            'description': 'Admin can enter or modify the song description shown in the mobile app.'
        }),
        ('Audio & Media', {
            'fields': ('cover_art', 'audio_file', 'audio_url', 'duration', 'duration_seconds')
        }),
        ('Display & Curation Flags', {
            'fields': ('is_trending', 'is_featured', 'is_active', 'order'),
            'description': 'Toggle is_trending to display this song in the App Trending section.'
        }),
        ('Acoustic & Production Metadata', {
            'fields': ('isrc',),
            # Commented out: 'bpm', 'base_frequency', 'accent_color', 'producer_credits'
        }),
        ('Lyrics & Studio Notes', {
            'fields': ('backstory', 'lyrics'),
            'classes': ('collapse',)
        }),
    )
