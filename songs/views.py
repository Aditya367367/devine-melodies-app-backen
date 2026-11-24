from rest_framework import viewsets, filters
from rest_framework.permissions import AllowAny
from django.db.models import Q
from config.pagination import CustomPageNumberPagination
from .models import Song
from .serializers import SongSerializer, SongDetailSerializer

class SongViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Paginated Songs API.
    Query parameters:
      - ?trending=true/false   (Fetch songs marked for Trending section)
      - ?featured=true/false   (Fetch featured spotlight songs)
      - ?album=<slug_or_id>    (Songs in a specific album)
      - ?artist=<slug_or_id>   (Songs linked to a specific artist)
      - ?genre=<genre>         (Filter by genre)
      - ?search=<keyword>      (Search title, artist_display, album, isrc)
    """
    queryset = Song.objects.filter(is_active=True).select_related('album').prefetch_related('song_artists__artist')
    pagination_class = CustomPageNumberPagination
    permission_classes = [AllowAny]
    lookup_field = 'slug'
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'artist_display', 'album__title', 'isrc', 'genre']
    ordering_fields = ['order', 'created_at', 'duration_seconds', 'title']
    ordering = ['order', '-created_at']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return SongDetailSerializer
        return SongSerializer

    def get_queryset(self):
        qs = super().get_queryset()

        # Trending filter (user requirement: true/false)
        trending = self.request.query_params.get('trending')
        if trending is not None:
            qs = qs.filter(is_trending=trending.lower() in ('true', '1', 'yes'))

        # Featured filter
        featured = self.request.query_params.get('featured')
        if featured is not None:
            qs = qs.filter(is_featured=featured.lower() in ('true', '1', 'yes'))

        # Genre filter
        genre = self.request.query_params.get('genre')
        if genre:
            qs = qs.filter(genre__iexact=genre)

        # Album filter
        album_param = self.request.query_params.get('album')
        if album_param:
            if album_param.isdigit():
                qs = qs.filter(album_id=album_param)
            else:
                qs = qs.filter(album__slug=album_param)

        # Artist filter
        artist_param = self.request.query_params.get('artist')
        if artist_param:
            if artist_param.isdigit():
                qs = qs.filter(song_artists__artist_id=artist_param)
            else:
                qs = qs.filter(song_artists__artist__slug=artist_param)

        return qs.distinct()
