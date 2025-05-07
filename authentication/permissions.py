from rest_framework import permissions

class IsAdmin(permissions.BasePermission):
    """ Allow access only to Admin users. """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role.role_name == 'admin'

class IsKandidat(permissions.BasePermission):
    """ Allow access only to Kandidat users. """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role.role_name == 'kandidat'

class IsVoter(permissions.BasePermission):
    """ Allow access only to Voter users. """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role.role_name == 'voter'

class IsAdminOrReadOnly(permissions.BasePermission):
    """ Allow read-only access to all but restrict write access to Admins. """
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.is_authenticated and request.user.role.role_name == 'admin'
