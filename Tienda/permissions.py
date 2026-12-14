from rest_framework.exceptions import MethodNotAllowed
from rest_framework.permissions import BasePermission, SAFE_METHODS


class LecturaOPersonal(BasePermission):
    """Permite lectura pública y modifica los recursos solo a administradores."""

    def has_permission(self, request, view):
        metodos_permitidos = {
            metodo.upper() for metodo in getattr(view, "http_method_names", ())
        }

        if request.method not in metodos_permitidos:
            raise MethodNotAllowed(request.method)

        if request.method in SAFE_METHODS:
            return True

        return bool(request.user and request.user.is_staff)
