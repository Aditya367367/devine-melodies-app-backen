from django.contrib import admin
from .models import Artist, ArtistRole

@admin.register(ArtistRole)
class ArtistRoleAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'order')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Artist)
class ArtistAdmin(admin.ModelAdmin):
    list_display = ('name', 'role_display', 'location', 'is_verified', 'is_featured', 'is_active', 'order')
    list_filter = ('is_verified', 'is_featured', 'is_active', 'roles')
    search_fields = ('name', 'role_display', 'bio', 'location')
    prepopulated_fields = {'slug': ('name',)}
    filter_horizontal = ('roles',)
