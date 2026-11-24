from django.contrib import admin
from .models import HomeScreenConfig

@admin.register(HomeScreenConfig)
class HomeScreenConfigAdmin(admin.ModelAdmin):
    list_display = ('title', 'featured_song', 'is_active', 'updated_at')
    list_filter = ('is_active',)
    search_fields = ('title', 'subtitle')
    autocomplete_fields = ('featured_song',)
    fieldsets = (
        ('Header Content', {
            'fields': ('title', 'subtitle', 'hero_image', 'is_active')
        }),
        ('Featured Top Song', {
            'fields': ('featured_song',),
            'description': 'Select which song is featured prominently at the top of the Home Screen (e.g. Sacred Resonance).'
        }),
        ('Call-to-Action Buttons', {
            'fields': ('primary_button_text', 'secondary_button_text', 'secondary_route')
        }),
    )
