from django.contrib import admin
from .models import AppBranding

@admin.register(AppBranding)
class AppBrandingAdmin(admin.ModelAdmin):
    list_display = ('site_name', 'tagline', 'is_active', 'updated_at')
    list_filter = ('is_active',)
    search_fields = ('site_name', 'tagline', 'contact_email')
    fieldsets = (
        ('General Identity', {
            'fields': ('site_name', 'tagline', 'site_description', 'is_active')
        }),
        ('Logos & Assets', {
            'fields': ('logo', 'favicon')
        }),
        ('Contact Information', {
            'fields': ('contact_email', 'contact_phone', 'contact_address')
        }),
        ('Social Links', {
            'fields': ('spotify_url', 'apple_music_url', 'youtube_url', 'instagram_url')
        }),
    )
