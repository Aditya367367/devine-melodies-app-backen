from rest_framework import serializers
from .models import Album
from artists.serializers import ArtistSerializer

class AlbumTrackSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField()
    slug = serializers.CharField()
    track_number = serializers.IntegerField()
    artist_display = serializers.CharField()
    duration = serializers.CharField()
    duration_seconds = serializers.IntegerField()
    cover_art_url = serializers.SerializerMethodField()
    resolved_audio_url = serializers.SerializerMethodField()
    is_trending = serializers.BooleanField()

    def get_cover_art_url(self, obj):
        request = self.context.get('request')
        if obj.cover_art and hasattr(obj.cover_art, 'url'):
            return request.build_absolute_uri(obj.cover_art.url) if request else obj.cover_art.url
        if obj.album and obj.album.cover_art and hasattr(obj.album.cover_art, 'url'):
            return request.build_absolute_uri(obj.album.cover_art.url) if request else obj.album.cover_art.url
        return None

    def get_resolved_audio_url(self, obj):
        request = self.context.get('request')
        if obj.audio_file and hasattr(obj.audio_file, 'url'):
            return request.build_absolute_uri(obj.audio_file.url) if request else obj.audio_file.url
        return obj.audio_url or None

class AlbumSerializer(serializers.ModelSerializer):
    cover_art_url = serializers.SerializerMethodField()
    primary_artist_name = serializers.ReadOnlyField(source='primary_artist.name')
    primary_artist_slug = serializers.ReadOnlyField(source='primary_artist.slug')
    song_count = serializers.ReadOnlyField()

    class Meta:
        model = Album
        fields = [
            'id',
            'title',
            'slug',
            'primary_artist',
            'primary_artist_name',
            'primary_artist_slug',
            'cover_art',
            'cover_art_url',
            'release_year',
            'release_date',
            'genre',
            'label',
            'description',
            'song_count',
            'is_featured',
            'is_active',
            'order',
            'created_at',
        ]

    def get_cover_art_url(self, obj):
        request = self.context.get('request')
        if obj.cover_art and hasattr(obj.cover_art, 'url'):
            return request.build_absolute_uri(obj.cover_art.url) if request else obj.cover_art.url
        return None

class AlbumDetailSerializer(AlbumSerializer):
    songs = serializers.SerializerMethodField()

    class Meta(AlbumSerializer.Meta):
        fields = AlbumSerializer.Meta.fields + ['songs', 'updated_at']

    def get_songs(self, obj):
        active_songs = obj.songs.filter(is_active=True).order_by('track_number', 'order')
        return AlbumTrackSerializer(active_songs, many=True, context=self.context).data
