from django.urls import path

from .auth import LoginExternoView, RefreshExternoView
from .views.v1 import ConfirmarRecepcionView, DisponibilidadView, EstadoSolicitudView, SolicitarTraspasoView

urlpatterns = [
    path('auth/token/', LoginExternoView.as_view()),
    path('auth/token/refresh/', RefreshExternoView.as_view()),
    path('productos/disponibilidad/', DisponibilidadView.as_view()),
    path('solicitudes-traspaso/', SolicitarTraspasoView.as_view()),
    path('solicitudes-traspaso/<int:pk>/', EstadoSolicitudView.as_view()),
    path('confirmaciones-recepcion/', ConfirmarRecepcionView.as_view()),
]
