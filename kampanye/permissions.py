from rest_framework import permissions

class IsKandidat(permissions.BasePermission):
    """
    Hanya kandidat yang bisa melakukan POST (mengunggah kampanye).
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.groups.filter(name="Kandidat").exists()
