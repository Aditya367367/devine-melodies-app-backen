"""Security header middleware for API responses."""

from django.conf import settings

class SecurityHeadersMiddleware:
    """Add a baseline set of security headers to all responses."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # HTTPS Strict Transport Security
        if getattr(settings, "SECURE_HSTS_SECONDS", 0) and request.is_secure():
            hsts_parts = [f"max-age={settings.SECURE_HSTS_SECONDS}"]
            if getattr(settings, "SECURE_HSTS_INCLUDE_SUBDOMAINS", True):
                hsts_parts.append("includeSubDomains")
            if getattr(settings, "SECURE_HSTS_PRELOAD", False):
                hsts_parts.append("preload")
            response.setdefault("Strict-Transport-Security", "; ".join(hsts_parts))

        # MIME sniffing protection
        response.setdefault("X-Content-Type-Options", "nosniff")

        # Clickjacking protection
        response.setdefault("X-Frame-Options", getattr(settings, "X_FRAME_OPTIONS", "SAMEORIGIN"))

        # Referrer Policy
        response.setdefault("Referrer-Policy", getattr(settings, "REFERRER_POLICY", "strict-origin-when-cross-origin"))

        # Permissions Policy
        response.setdefault("Permissions-Policy", getattr(settings, "PERMISSIONS_POLICY", "geolocation=(), microphone=(), camera=()"))

        # Content Security Policy
        csp_policy = getattr(settings, "CONTENT_SECURITY_POLICY", "")
        if csp_policy:
            response.setdefault("Content-Security-Policy", csp_policy)

        return response
