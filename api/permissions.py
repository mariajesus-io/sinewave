from rest_framework.permissions import BasePermission


class EsPersonalInterno(BasePermission):
    message = 'Se requiere una cuenta interna con acceso al panel.'

    def has_permission(self, request, view):
        user = request.user
        return bool(user.is_authenticated and user.is_active and user.is_staff and not hasattr(user, 'integracion'))


class EsSocioIntegracion(BasePermission):
    message = 'Esta cuenta no tiene permiso de integración.'

    def has_permission(self, request, view):
        socio = getattr(request.user, 'integracion', None)
        return bool(request.user.is_authenticated and socio and socio.activo and not request.user.is_staff)
