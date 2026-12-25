from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAdminOrReadOnly(BasePermission):
    """
    Чтение (GET, HEAD, OPTIONS) разрешено всем.
    Запись (POST, PUT, PATCH, DELETE) — только администраторам (is_staff).
    """

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_authenticated and request.user.is_staff)
