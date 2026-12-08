from rest_framework import serializers
from .models import Artist, ArtistRole

class ArtistRoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ArtistRole
        fields = ['id', 'name', 'slug']

class ArtistSerializer(serializers.ModelSerializer):
    avatar_url = serializers.SerializerMethodField()
    banner_url = serializers.SerializerMethodField()
    roles = ArtistRoleSerializer(many=True, read_only=True)
    song_count = serializers.SerializerMethodField()
    album_count = serializers.SerializerMethodField()

    class Meta:
        model = Artist
        fields = [
            'id',
            'name',
            'slug',
            'role_display',
            'bio',
            'avatar',
            'avatar_url',
            'banner_art',
            'banner_url',
            'location',
            'followers_count',
            'is_verified',
            'is_featured',
            'is_active',
            'order',
            'roles',
            'song_count',
            'album_count',
            'spotify',
            'apple_music',
            'youtube',
            'instagram',
        ]

    def get_avatar_url(self, obj):
        request = self.context.get('request')
        if obj.avatar and hasattr(obj.avatar, 'url'):
            return request.build_absolute_uri(obj.avatar.url) if request else obj.avatar.url
        return None

    def get_banner_url(self, obj):
        request = self.context.get('request')
        if obj.banner_art and hasattr(obj.banner_art, 'url'):
            return request.build_absolute_uri(obj.banner_art.url) if request else obj.banner_art.url
        return None

    def get_song_count(self, obj):
        if hasattr(obj, 'active_song_count'):
            return obj.active_song_count
        return obj.song_associations.filter(song__is_active=True).count()

    def get_album_count(self, obj):
        if hasattr(obj, 'active_album_count'):
            return obj.active_album_count
        return obj.albums.filter(is_active=True).count()
