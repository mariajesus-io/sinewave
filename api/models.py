from django.conf import settings
from django.db import models

from tienda.models import Producto


class SocioIntegracion(models.Model):
    cuenta = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='integracion')
    nombre = models.CharField(max_length=120)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


class EstadoTraspaso(models.TextChoices):
    PENDIENTE = 'pendiente', 'Pendiente'
    DESPACHADA = 'despachada', 'Despachada'
    RECHAZADA = 'rechazada', 'Rechazada'
    RECIBIDA = 'recibida', 'Recibida'


class SolicitudTraspaso(models.Model):
    """Productos que otra sucursal nos solicita. El stock sale al despachar."""
    socio = models.ForeignKey(SocioIntegracion, on_delete=models.PROTECT, related_name='solicitudes')
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name='traspasos_salientes')
    cantidad = models.PositiveIntegerField()
    estado = models.CharField(max_length=15, choices=EstadoTraspaso.choices, default=EstadoTraspaso.PENDIENTE)
    observacion = models.CharField(max_length=500, blank=True)
    observacion_recepcion = models.CharField(max_length=500, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)
    actualizada = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-fecha', '-pk']
        constraints = [models.CheckConstraint(condition=models.Q(cantidad__gte=1), name='traspaso_cantidad_positiva')]


class TraspasoExterno(models.Model):
    """Solicitud a SoundShop. El stock entra una sola vez tras su confirmación."""
    proveedor = models.CharField(max_length=40, default='soundshop')
    solicitud_id = models.PositiveBigIntegerField()
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name='traspasos_entrantes')
    cantidad = models.PositiveIntegerField()
    estado = models.CharField(max_length=15, choices=EstadoTraspaso.choices, default=EstadoTraspaso.PENDIENTE)
    observacion = models.CharField(max_length=500, blank=True)
    recibida_local = models.BooleanField(default=False)
    fecha = models.DateTimeField(auto_now_add=True)
    actualizada = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-fecha', '-pk']
        constraints = [
            models.UniqueConstraint(fields=['proveedor', 'solicitud_id'], name='traspaso_remoto_unico'),
            models.CheckConstraint(condition=models.Q(cantidad__gte=1), name='externo_cantidad_positiva'),
        ]
