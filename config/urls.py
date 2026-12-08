from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Customize Django Admin branding
admin.site.site_header = "Divine Melodies Studio Administration"
admin.site.site_title = "Divine Melodies Admin Portal"
admin.site.index_title = "Studio Catalog & Branding Management"

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/branding/', include('branding.urls')),
    path('api/home/', include('home.urls')),
    path('api/artists/', include('artists.urls')),
    path('api/albums/', include('albums.urls')),
    path('api/songs/', include('songs.urls')),
    path('api/genres/', include('songs.genre_urls')),
    path('api/languages/', include('songs.language_urls')),
    path('api/support/', include('support.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
