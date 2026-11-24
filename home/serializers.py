from rest_framework import serializers
from .models import HomeScreenConfig
from songs.serializers import SongSerializer

class HomeScreenConfigSerializer(serializers.ModelSerializer):
    hero_image_url = serializers.SerializerMethodField()
    featured_song_detail = SongSerializer(source='featured_song', read_only=True)

    class Meta:
        model = HomeScreenConfig
        fields = [
            'id',
            'title',
            'subtitle',
            'hero_image',
            'hero_image_url',
            'featured_song',
            'featured_song_detail',
            'primary_button_text',
            'secondary_button_text',
            'secondary_route',
            'is_active',
            'updated_at',
        ]

    def get_hero_image_url(self, obj):
        request = self.context.get('request')
        if obj.hero_image and hasattr(obj.hero_image, 'url'):
            return request.build_absolute_uri(obj.hero_image.url) if request else obj.hero_image.url
        return None
