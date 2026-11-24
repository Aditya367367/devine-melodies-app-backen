from django.contrib import admin
from .models import Album
from songs.models import Song

class SongInline(admin.TabularInline):
    model = Song
    fields = ('track_number', 'title', 'artist_display', 'genre', 'duration', 'is_trending', 'is_featured', 'is_active')
    extra = 0
    show_change_link = True
    ordering = ('track_number',)

@admin.register(Album)
class AlbumAdmin(admin.ModelAdmin):
    list_display = ('title', 'primary_artist', 'release_year', 'genre', 'song_count_display', 'is_featured', 'is_active', 'order')
    list_filter = ('is_featured', 'is_active', 'genre', 'release_year')
    list_editable = ('is_featured', 'is_active', 'order')
    search_fields = ('title', 'primary_artist__name', 'genre', 'label')
    prepopulated_fields = {'slug': ('title',)}
    autocomplete_fields = ('primary_artist',)
    inlines = [SongInline]

    def song_count_display(self, obj):
        return obj.songs.count()
    song_count_display.short_description = "Songs in Album"
