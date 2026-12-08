import secrets

from django.conf import settings
from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from .models import APIKey

# Only touch last_used_at at most this often to avoid a DB write per request.
LAST_USED_WRITE_INTERVAL_SECONDS = 60


class APIKeyAuthentication(BaseAuthentication):
    """
    Validates the X-API-Key request header.

    Keys are accepted from the header only: query-string keys leak into
    server/proxy logs, browser history and Referer headers.

    Allows access via:
      1) System master key defined in settings.API_SECRET_KEY
      2) Database-backed active APIKey records

    API-key users are never staff: a key embedded in a mobile app is public.
    """

    def authenticate(self, request):
        api_key = request.headers.get('X-API-Key')

        if not api_key:
            return None  # Pass through to next authentication class or permission check

        master_key = getattr(settings, 'API_SECRET_KEY', None)
        if master_key and secrets.compare_digest(api_key.encode(), master_key.encode()):
            system_user, created = User.objects.get_or_create(
                username='system_api',
                defaults={'email': 'api@localhost', 'is_staff': False},
            )
            if created:
                system_user.set_unusable_password()
                system_user.save(update_fields=['password'])
            elif system_user.is_staff or system_user.is_superuser:
                # Demote accounts created by older versions of this code.
                system_user.is_staff = False
                system_user.is_superuser = False
                system_user.save(update_fields=['is_staff', 'is_superuser'])
            return (system_user, None)

        key_obj = APIKey.objects.filter(key=api_key).first()
        if key_obj is None:
            raise AuthenticationFailed('Invalid API key provided.')
        if not key_obj.is_valid():
            raise AuthenticationFailed('API key is inactive or has expired.')

        now = timezone.now()
        if not key_obj.last_used_at or (now - key_obj.last_used_at).total_seconds() > LAST_USED_WRITE_INTERVAL_SECONDS:
            key_obj.update_last_used()

        api_user, created = User.objects.get_or_create(
            username=f"apikey_{key_obj.id}",
            defaults={'email': f"apikey_{key_obj.id}@localhost"},
        )
        if created:
            api_user.set_unusable_password()
            api_user.save(update_fields=['password'])
        return (api_user, key_obj)

    def authenticate_header(self, request):
        return 'X-API-Key'
