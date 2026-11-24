from rest_framework import viewsets, filters
from rest_framework.permissions import AllowAny
from config.pagination import CustomPageNumberPagination
from .models import Album
from .serializers import AlbumSerializer, AlbumDetailSerializer

class AlbumViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Paginated Albums API.
    Query parameters:
      - ?featured=true/false
      - ?artist=<slug_or_id>
      - ?genre=<genre>
      - ?search=<keyword>
    """
    queryset = Album.objects.filter(is_active=True).select_related('primary_artist')
    pagination_class = CustomPageNumberPagination
    permission_classes = [AllowAny]
    lookup_field = 'slug'
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'primary_artist__name', 'genre', 'label']
    ordering_fields = ['order', 'release_year', 'created_at', 'title']
    ordering = ['order', '-release_year']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return AlbumDetailSerializer
        return AlbumSerializer

    def get_queryset(self):
        qs = super().get_queryset()

        featured = self.request.query_params.get('featured')
        if featured is not None:
            qs = qs.filter(is_featured=featured.lower() in ('true', '1', 'yes'))

        genre = self.request.query_params.get('genre')
        if genre:
            qs = qs.filter(genre__iexact=genre)

        artist_param = self.request.query_params.get('artist')
        if artist_param:
            if artist_param.isdigit():
                qs = qs.filter(primary_artist_id=artist_param)
            else:
                qs = qs.filter(primary_artist__slug=artist_param)

        return qs
