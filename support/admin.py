from django.contrib import admin

from .models import SupportTicket


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ('reference', 'subject', 'name', 'email', 'category', 'status', 'email_sent', 'created_at')
    list_filter = ('status', 'category', 'email_sent', 'created_at')
    search_fields = ('subject', 'name', 'email', 'message')
    list_editable = ('status',)
    readonly_fields = ('name', 'email', 'category', 'subject', 'message', 'app_version',
                       'platform', 'ip_address', 'email_sent', 'created_at', 'updated_at')
    fieldsets = (
        ('Customer', {'fields': ('name', 'email')}),
        ('Request', {'fields': ('category', 'subject', 'message')}),
        ('Handling', {'fields': ('status', 'email_sent')}),
        ('Diagnostics', {'classes': ('collapse',), 'fields': ('app_version', 'platform', 'ip_address', 'created_at', 'updated_at')}),
    )

    def has_add_permission(self, request):
        return False
