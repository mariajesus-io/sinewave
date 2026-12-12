from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from tienda.models import Producto
from api.errors import Conflicto
from api.models import EstadoTraspaso, SolicitudTraspaso
from api.permissions import EsSocioIntegracion
from api.serializers import DisponibilidadSerializer, RecepcionSerializer, SolicitudEntradaSerializer, SolicitudSerializer


class VistaExterna(APIView):
    permission_classes = [EsSocioIntegracion]


class DisponibilidadView(VistaExterna):
    def get(self, request):
        productos = Producto.objects.select_related('marca', 'categoria').filter(activo=True, categoria__activa=True).order_by('codigo_sku')
        codigo = request.query_params.get('codigo')
        if codigo is not None:
            producto = get_object_or_404(productos, codigo_sku=codigo)
            return Response({'sucursal': settings.SUCURSAL_NOMBRE, **DisponibilidadSerializer(producto).data})
        q = request.query_params.get('q', '').strip()
        if q:
            productos = productos.filter(Q(nombre__icontains=q) | Q(codigo_sku__icontains=q) | Q(marca__nombre__icontains=q))
        return Response({'sucursal': settings.SUCURSAL_NOMBRE, 'productos': DisponibilidadSerializer(productos, many=True).data})


class SolicitarTraspasoView(VistaExterna):
    @transaction.atomic
    def post(self, request):
        serializer = SolicitudEntradaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        producto = get_object_or_404(Producto.objects.select_for_update(), codigo_sku=data['codigo'], activo=True, categoria__activa=True)
        if data['cantidad'] > producto.stock:
            return Response({'detail': 'La cantidad supera el stock disponible.', 'codigo': producto.codigo_sku,
                             'stock': producto.stock}, status=409)
        solicitud = SolicitudTraspaso.objects.create(socio=request.user.integracion, producto=producto,
                                                    cantidad=data['cantidad'], observacion=data['observacion'])
        return Response(SolicitudSerializer(solicitud).data, status=201)


class EstadoSolicitudView(VistaExterna):
    def get(self, request, pk):
        solicitud = get_object_or_404(SolicitudTraspaso.objects.select_related('producto', 'socio'),
                                      pk=pk, socio=request.user.integracion)
        return Response(SolicitudSerializer(solicitud).data)


class ConfirmarRecepcionView(VistaExterna):
    @transaction.atomic
    def post(self, request):
        serializer = RecepcionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        solicitud = get_object_or_404(SolicitudTraspaso.objects.select_for_update(), pk=data['solicitud_id'], socio=request.user.integracion)
        if solicitud.estado == EstadoTraspaso.RECIBIDA:
            return Response(SolicitudSerializer(solicitud).data)
        if solicitud.estado != EstadoTraspaso.DESPACHADA:
            raise Conflicto({'detail': 'La solicitud todavía no está despachada.', 'estado': solicitud.estado})
        solicitud.estado = EstadoTraspaso.RECIBIDA
        solicitud.observacion_recepcion = data['observacion']
        solicitud.save(update_fields=['estado', 'observacion_recepcion', 'actualizada'])
        return Response(SolicitudSerializer(solicitud).data, status=201)
