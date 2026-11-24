import os
import uuid
from django.conf import settings
from django.core.files.storage import default_storage

def delete_storage_path(file_path):
    """Delete a file from the active storage backend."""
    if not file_path:
        return False
    try:
        if default_storage.exists(file_path):
            default_storage.delete(file_path)
            return True
    except Exception:
        pass
    return False

class MediaCleanupMixin:
    """
    Mixin that deletes replaced media files and removes current files on delete.
    Set `media_cleanup_fields` to the file/image field names.
    """
    media_cleanup_fields = ()

    def _cleanup_replaced_media(self, old_instance):
        for field_name in self.media_cleanup_fields:
            old_field = getattr(old_instance, field_name, None) if old_instance else None
            new_field = getattr(self, field_name, None)
            old_name = getattr(old_field, 'name', None)
            new_name = getattr(new_field, 'name', None)

            if old_name and old_name != new_name:
                delete_storage_path(old_name)

    def _cleanup_current_media(self):
        for field_name in self.media_cleanup_fields:
            file_field = getattr(self, field_name, None)
            file_name = getattr(file_field, 'name', None)
            if file_name:
                delete_storage_path(file_name)
