from rest_framework import serializers
from .models import AppBranding

class AppBrandingSerializer(serializers.ModelSerializer):
    logo_url = serializers.SerializerMethodField()
    favicon_url = serializers.SerializerMethodField()

    class Meta:
        model = AppBranding
        fields = [
            'id',
            'site_name',
            'tagline',
            'site_description',
            'logo',
            'logo_url',
            'favicon',
            'favicon_url',
            'contact_email',
            'contact_phone',
            'contact_address',
            'spotify_url',
            'apple_music_url',
            'youtube_url',
            'instagram_url',
            'is_active',
            'updated_at',
        ]

    def get_logo_url(self, obj):
        request = self.context.get('request')
        if obj.logo and hasattr(obj.logo, 'url'):
            return request.build_absolute_uri(obj.logo.url) if request else obj.logo.url
        return None

    def get_favicon_url(self, obj):
        request = self.context.get('request')
        if obj.favicon and hasattr(obj.favicon, 'url'):
            return request.build_absolute_uri(obj.favicon.url) if request else obj.favicon.url
        return None
