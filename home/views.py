from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from .models import HomeScreenConfig
from .serializers import HomeScreenConfigSerializer

class HomeConfigView(APIView):
    """
    Returns the active home screen top section configuration:
    hero banner image, headline, and the featured top song.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        config = HomeScreenConfig.objects.filter(is_active=True).select_related('featured_song', 'featured_song__album').first()
        if not config:
            config = HomeScreenConfig.objects.first()

        if not config:
            return Response({
                'title': 'Divine Melodies Studio',
                'subtitle': 'Featured releases & studio spotlight',
                'hero_image_url': None,
                'featured_song': None,
                'featured_song_detail': None,
                'primary_button_text': 'Stream Master',
                'secondary_button_text': 'View LP',
                'secondary_route': 'albums'
            })

        serializer = HomeScreenConfigSerializer(config, context={'request': request})
        return Response(serializer.data)
