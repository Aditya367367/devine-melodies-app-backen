from rest_framework.throttling import UserRateThrottle


class ClientUserRateThrottle(UserRateThrottle):
    """
    Per-user throttle that also separates callers by IP.

    Every mobile install shares the same public API key (and therefore the same
    Django user), so a plain UserRateThrottle would put every user in one bucket
    and one heavy client could rate-limit everybody. Keying on user + IP keeps
    buckets per device/network.
    """

    def get_cache_key(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return None  # AnonRateThrottle handles anonymous traffic
        ident = f"{request.user.pk}:{self.get_ident(request)}"
        return self.cache_format % {'scope': self.scope, 'ident': ident}
