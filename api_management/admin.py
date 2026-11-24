from django.contrib import admin
from .models import APIKey

@admin.register(APIKey)
class APIKeyAdmin(admin.ModelAdmin):
    list_display = ('name', 'masked_key', 'is_active', 'rate_limit', 'created_at', 'expires_at', 'last_used_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'key')
    readonly_fields = ('key', 'created_at', 'last_used_at')

    def masked_key(self, obj):
        if obj.key:
            return f"{obj.key[:6]}...{obj.key[-4:]}"
        return "-"
    masked_key.short_description = "Key"
