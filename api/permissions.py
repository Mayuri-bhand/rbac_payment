from rest_framework import permissions


class RolePermission(permissions.BasePermission):
    """Allow access only to users with allowed roles.

    Views should set `allowed_roles = ['admin','manager']` attribute.
    """

    def has_permission(self, request, view):
        allowed = getattr(view, 'allowed_roles', None)
        if allowed is None:
            return True
        user = request.user
        if not user or not user.is_authenticated:
            return False
        return user.role in allowed
