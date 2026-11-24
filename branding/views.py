from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from .models import AppBranding
from .serializers import AppBrandingSerializer

class AppBrandingView(APIView):
    """
    Public endpoint providing current active branding information (logo, tagline, site name, socials).
    """
    permission_classes = [AllowAny]

    def get(self, request):
        branding = AppBranding.objects.filter(is_active=True).first()
        if not branding:
            branding = AppBranding.objects.first()
        if not branding:
            return Response({
                'site_name': 'Divine Melodies',
                'tagline': 'Music Production, Studio & Distribution',
                'logo_url': None,
                'favicon_url': None,
            })
        serializer = AppBrandingSerializer(branding, context={'request': request})
        return Response(serializer.data)
