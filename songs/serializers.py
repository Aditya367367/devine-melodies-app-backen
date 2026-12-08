from rest_framework import serializers
from .models import Genre, Song, SongArtist

class GenreSerializer(serializers.ModelSerializer):
    song_count = serializers.SerializerMethodField()

    class Meta:
        model = Genre
        fields = ['id', 'name', 'slug', 'description', 'song_count', 'order']

    def get_song_count(self, obj):
        if hasattr(obj, 'active_song_count'):
            return obj.active_song_count
        return obj.songs.filter(is_active=True).count()

class SongArtistSerializer(serializers.ModelSerializer):
    artist_id = serializers.ReadOnlyField(source='artist.id')
    name = serializers.ReadOnlyField(source='artist.name')
    slug = serializers.ReadOnlyField(source='artist.slug')
    avatar_url = serializers.SerializerMethodField()

    class Meta:
        model = SongArtist
        fields = ['artist_id', 'name', 'slug', 'role_name', 'is_primary', 'order', 'avatar_url']

    def get_avatar_url(self, obj):
        request = self.context.get('request')
        if obj.artist.avatar and hasattr(obj.artist.avatar, 'url'):
            return request.build_absolute_uri(obj.artist.avatar.url) if request else obj.artist.avatar.url
        return None

class SongSerializer(serializers.ModelSerializer):
    cover_art_url = serializers.SerializerMethodField()
    resolved_audio_url = serializers.SerializerMethodField()
    genre = serializers.SerializerMethodField()
    genre_id = serializers.ReadOnlyField(source='genre.id')
    genre_slug = serializers.ReadOnlyField(source='genre.slug')
    album_id = serializers.ReadOnlyField(source='album.id')
    album_slug = serializers.ReadOnlyField(source='album.slug')
    album_title = serializers.ReadOnlyField(source='album.title')
    primary_artist_id = serializers.ReadOnlyField(source='primary_artist.id')
    primary_artist_name = serializers.ReadOnlyField(source='primary_artist.name')
    artists = SongArtistSerializer(source='song_artists', many=True, read_only=True)

    class Meta:
        model = Song
        fields = [
            'id',
            'title',
            'slug',
            'album_id',
            'album_slug',
            'album_title',
            'track_number',
            'primary_artist_id',
            'primary_artist_name',
            'artist_display',
            'description',
            'artists',
            'genre',
            'genre_id',
            'genre_slug',
            'language',
            'duration',
            'duration_seconds',
            'cover_art',
            'cover_art_url',
            'audio_file',
            'audio_url',
            'resolved_audio_url',
            'isrc',
            'label',
            'bpm',
            'base_frequency',
            'accent_color',
            'is_trending',
            'is_featured',
            'is_active',
            'order',
            'backstory',
            'created_at',
        ]

    def get_genre(self, obj):
        if obj.genre:
            return obj.genre.name
        return "Sufi Fusion"

    def get_cover_art_url(self, obj):
        request = self.context.get('request')
        if obj.cover_art and hasattr(obj.cover_art, 'url'):
            return request.build_absolute_uri(obj.cover_art.url) if request else obj.cover_art.url
        # Fallback to album cover if song doesn't have custom cover
        if obj.album and obj.album.cover_art and hasattr(obj.album.cover_art, 'url'):
            return request.build_absolute_uri(obj.album.cover_art.url) if request else obj.album.cover_art.url
        return None

    def get_resolved_audio_url(self, obj):
        request = self.context.get('request')
        if obj.audio_file and hasattr(obj.audio_file, 'url'):
            return request.build_absolute_uri(obj.audio_file.url) if request else obj.audio_file.url
        return obj.audio_url or None

class SongDetailSerializer(SongSerializer):
    class Meta(SongSerializer.Meta):
        fields = SongSerializer.Meta.fields + [
            'backstory',
            'producer_credits',
            'lyrics',
            'updated_at',
        ]
