from rest_framework import viewsets, filters
from rest_framework.permissions import AllowAny
from django.db.models import Count, Q
from django.utils.text import slugify
from rest_framework.response import Response
from rest_framework.views import APIView
from config.pagination import CustomPageNumberPagination
from .models import Genre, Song
from .serializers import GenreSerializer, SongSerializer, SongDetailSerializer


LANGUAGE_CODES = {
    'hindi': 'hi',
    'punjabi': 'pa',
    'sanskrit': 'sa',
    'english': 'en',
    'marathi': 'mr',
    'bhojpuri': 'bho',
    'instrumental': 'inst',
}


class LanguageListView(APIView):
    """Return the distinct languages represented by active songs."""
    permission_classes = [AllowAny]
    pagination_class = CustomPageNumberPagination

    def get(self, request):
        search = request.query_params.get('search', '').strip()
        queryset = Song.objects.filter(is_active=True).exclude(language='')
        if search:
            queryset = queryset.filter(language__icontains=search)

        rows = queryset.values('language').annotate(song_count=Count('id')).order_by('language')
        languages = [
            {
                'id': index,
                'name': row['language'],
                'slug': slugify(row['language']),
                'code': LANGUAGE_CODES.get(row['language'].lower(), slugify(row['language'])),
                'song_count': row['song_count'],
                'order': index,
            }
            for index, row in enumerate(rows, start=1)
        ]

        paginator = self.pagination_class()
        page = paginator.paginate_queryset(languages, request)
        if page is not None:
            return paginator.get_paginated_response(page)
        return Response(languages)

class GenreViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Paginated, rate-limited Genres API.
    Returns genres available in backend for category pills & filtering.
    """
    queryset = Genre.objects.filter(is_active=True).annotate(
        active_song_count=Count('songs', filter=Q(songs__is_active=True))
    )
    serializer_class = GenreSerializer
    pagination_class = CustomPageNumberPagination
    permission_classes = [AllowAny]
    lookup_field = 'slug'
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['order', 'name']
    ordering = ['order', 'name']

class SongViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Paginated Songs API.
    Query parameters:
      - ?trending=true/false   (Fetch songs marked for Trending section)
      - ?featured=true/false   (Fetch featured spotlight songs)
      - ?album=<slug_or_id>    (Filter by specific album)
      - ?artist=<slug_or_id>   (Filter by primary or collaborating artist)
      - ?genre=<genre>         (Filter by genre slug or name)
      - ?language=<language>   (Filter by language e.g. Hindi, Punjabi, Sanskrit)
      - ?search=<keyword>      (Search title, artist_display, album, genre, isrc, lyrics)
    """
    queryset = (
        Song.objects.filter(is_active=True)
        .select_related('album', 'primary_artist', 'genre')
        .prefetch_related('song_artists__artist')
    )
    pagination_class = CustomPageNumberPagination
    permission_classes = [AllowAny]
    lookup_field = 'slug'
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = [
        'title',
        'artist_display',
        'primary_artist__name',
        'album__title',
        'genre__name',
        'isrc',
        'description',
        'language',
    ]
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

        # Genre filter (by slug or name)
        genre = self.request.query_params.get('genre')
        if genre and genre.lower() != 'all':
            qs = qs.filter(Q(genre__slug=genre) | Q(genre__name__iexact=genre))

        # Language filter (Hindi, Punjabi, Sanskrit, English, etc.)
        language = self.request.query_params.get('language')
        if language and language.lower() != 'all':
            qs = qs.filter(language__iexact=language)

        # Album filter
        album_param = self.request.query_params.get('album')
        if album_param and album_param.lower() != 'all':
            if album_param.isdigit():
                qs = qs.filter(album_id=album_param)
            else:
                qs = qs.filter(album__slug=album_param)

        # Artist filter (matches primary artist or any credited artist)
        artist_param = self.request.query_params.get('artist')
        if artist_param and artist_param.lower() != 'all':
            if artist_param.isdigit():
                qs = qs.filter(
                    Q(primary_artist_id=artist_param) |
                    Q(song_artists__artist_id=artist_param)
                )
            else:
                qs = qs.filter(
                    Q(primary_artist__slug=artist_param) |
                    Q(song_artists__artist__slug=artist_param)
                )

        return qs.distinct()
