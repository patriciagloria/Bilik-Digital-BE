from rest_framework.throttling import SimpleRateThrottle
from django.core.exceptions import ImproperlyConfigured

class AdminActionThrottle(SimpleRateThrottle):
    """Throttle admin-only actions at the rate defined by 'admin_actions' scope."""
    scope = 'admin_actions'

    def get_cache_key(self, request, view):
        user = request.user
        # Only throttle authenticated admins
        if not (user and user.is_authenticated and getattr(user.role, 'role_name', None) == 'admin'):
            return None
        # Use user ID as the unique ident
        return self.cache_format % {
            'scope': self.scope,
            'ident': user.pk
        }

    def get_rate(self):
        return '2/minute'
