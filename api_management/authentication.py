from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from django.conf import settings
from django.contrib.auth.models import User
from .models import APIKey

class APIKeyAuthentication(BaseAuthentication):
    """
    Validates X-API-Key request header or ?api_key= query parameter.
    Allows access via:
      1) System master key defined in settings.API_SECRET_KEY
      2) Database-backed active APIKey records
    """
    def authenticate(self, request):
        api_key = request.headers.get('X-API-Key') or request.GET.get('api_key')

        if not api_key:
            return None  # Pass through to next authentication class or permission check

        # Master API Key check
        master_key = getattr(settings, 'API_SECRET_KEY', None)
        if master_key and api_key == master_key:
            system_user, _ = User.objects.get_or_create(
                username='system_api',
                defaults={'email': 'api@divinemelodies.com', 'is_staff': True}
            )
            return (system_user, None)

        try:
            key_obj = APIKey.objects.get(key=api_key)
            if not key_obj.is_valid():
                raise AuthenticationFailed('API key is inactive or has expired.')

            key_obj.update_last_used()

            api_user, _ = User.objects.get_or_create(
                username=f"apikey_{key_obj.id}",
                defaults={'email': f"apikey_{key_obj.id}@divinemelodies.com"}
            )
            return (api_user, key_obj)
        except APIKey.DoesNotExist:
            raise AuthenticationFailed('Invalid API key provided.')

    def authenticate_header(self, request):
        return 'X-API-Key'
