from rest_framework import permissions


class IsStaffOrReadOnly(permissions.BasePermission):
    """
    Allow anyone to read (GET), but only staff users can create, edit, or delete.
    """

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_authenticated and request.user.is_staff)
