from django.db.models import Count, Q
from rest_framework import viewsets, filters
from rest_framework.permissions import AllowAny
from config.pagination import CustomPageNumberPagination
from .models import Artist, ArtistRole
from .serializers import ArtistSerializer, ArtistRoleSerializer

class ArtistViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Paginated artist endpoint.
    Filters:
      - ?featured=true
      - ?search=keyword
    """
    queryset = Artist.objects.filter(is_active=True).prefetch_related('roles').annotate(
        active_song_count=Count('song_associations', filter=Q(song_associations__song__is_active=True), distinct=True),
        active_album_count=Count('albums', filter=Q(albums__is_active=True), distinct=True),
    )
    serializer_class = ArtistSerializer
    pagination_class = CustomPageNumberPagination
    permission_classes = [AllowAny]
    lookup_field = 'slug'
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'role_display', 'bio', 'location']

    def get_queryset(self):
        qs = super().get_queryset()
        featured = self.request.query_params.get('featured')
        if featured is not None:
            qs = qs.filter(is_featured=featured.lower() == 'true')
        return qs
