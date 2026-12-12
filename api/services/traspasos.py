from django.db import transaction
from django.shortcuts import get_object_or_404

from tienda.models import Producto
from api.errors import Conflicto
from api.models import EstadoTraspaso, SolicitudTraspaso


@transaction.atomic
def decidir_traspaso(pk, accion):
    solicitud = get_object_or_404(SolicitudTraspaso.objects.select_for_update(), pk=pk)
    destino = EstadoTraspaso.DESPACHADA if accion == 'despachar' else EstadoTraspaso.RECHAZADA
    if solicitud.estado == destino:
        return solicitud
    if solicitud.estado != EstadoTraspaso.PENDIENTE:
        raise Conflicto({'detail': 'Solo puedes decidir solicitudes pendientes.', 'estado': solicitud.estado})
    if accion == 'despachar':
        producto = Producto.objects.select_for_update().get(pk=solicitud.producto_id)
        if not producto.activo or producto.stock < solicitud.cantidad:
            raise Conflicto({'detail': 'Stock insuficiente o producto desactivado.',
                             'codigo': producto.codigo_sku, 'stock': producto.stock})
        producto.stock -= solicitud.cantidad
        producto.save(update_fields=['stock'])
    solicitud.estado = destino
    solicitud.save(update_fields=['estado', 'actualizada'])
    return solicitud
