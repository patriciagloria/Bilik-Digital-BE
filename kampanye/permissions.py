from rest_framework import permissions

class IsKandidat(permissions.BasePermission):
    """
    Hanya kandidat (berdasarkan model CustomUser.role) yang bisa POST.
    """
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and hasattr(request.user, "role")
            and request.user.role.role_name == "kandidat"
        )
