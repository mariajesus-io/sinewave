from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from tienda.models import Categoria, Marca, Producto
from api.errors import Conflicto
from api.models import EstadoTraspaso, SolicitudTraspaso, TraspasoExterno
from api.permissions import EsPersonalInterno
from api.serializers import ExternoSerializer, LogoutSerializer, ProductoSerializer, SolicitudEntradaSerializer, SolicitudSerializer
from api.services.traspasos import decidir_traspaso
from api.services.soundshop import SoundShopClient


class VistaInterna(APIView):
    permission_classes = [EsPersonalInterno]


class MeView(VistaInterna):
    def get(self, request):
        return Response({'id': request.user.pk, 'username': request.user.username, 'rol': 'personal',
                         'sucursal': settings.SUCURSAL_NOMBRE})


class LogoutView(VistaInterna):
    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            token = RefreshToken(serializer.validated_data['refresh'])
            if str(token.get('user_id')) != str(request.user.pk):
                return Response({'detail': 'El refresh token pertenece a otra cuenta.'}, status=403)
            token.blacklist()
        except TokenError:
            return Response({'detail': 'Refresh token inválido o revocado.'}, status=400)
        return Response(status=204)


class ProductoViewSet(viewsets.ModelViewSet):
    permission_classes = [EsPersonalInterno]
    serializer_class = ProductoSerializer

    def get_queryset(self):
        queryset = Producto.objects.select_related('categoria', 'marca').order_by('pk')
        q = self.request.query_params.get('q', '').strip()
        if q:
            queryset = queryset.filter(Q(nombre__icontains=q) | Q(codigo_sku__icontains=q))
        return queryset

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        # Serializa las modificaciones de stock frente a checkout y despachos.
        self.queryset = Producto.objects.select_for_update()
        return super().update(request, *args, **kwargs)

    def get_object(self):
        if getattr(self, 'queryset', None) is not None:
            return get_object_or_404(self.queryset, pk=self.kwargs['pk'])
        return super().get_object()


class OpcionesView(VistaInterna):
    def get(self, request):
        return Response({'categorias': list(Categoria.objects.order_by('nombre').values('id', 'nombre')),
                         'marcas': list(Marca.objects.order_by('nombre').values('id', 'nombre'))})


class EntrantesViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [EsPersonalInterno]
    queryset = SolicitudTraspaso.objects.select_related('socio', 'producto').all()
    serializer_class = SolicitudSerializer

    @action(detail=True, methods=['post'])
    def despachar(self, request, pk=None):
        return Response(SolicitudSerializer(decidir_traspaso(pk, 'despachar')).data)

    @action(detail=True, methods=['post'])
    def rechazar(self, request, pk=None):
        return Response(SolicitudSerializer(decidir_traspaso(pk, 'rechazar')).data)


class CatalogoSoundShopView(VistaInterna):
    def get(self, request):
        params = {k: request.query_params[k] for k in ['codigo', 'q'] if k in request.query_params}
        return Response(SoundShopClient().disponibilidad(**params))


class SalientesViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [EsPersonalInterno]
    serializer_class = ExternoSerializer
    queryset = TraspasoExterno.objects.select_related('producto').all()

    def create(self, request):
        serializer = SolicitudEntradaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        producto = get_object_or_404(Producto, codigo_sku=data['codigo'], activo=True)
        remoto = SoundShopClient().solicitar(data)
        solicitud = TraspasoExterno.objects.create(solicitud_id=remoto['id'], producto=producto,
                                                   cantidad=data['cantidad'], observacion=data['observacion'])
        return Response(ExternoSerializer(solicitud).data, status=201)

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def actualizar(self, request, pk=None):
        solicitud = get_object_or_404(TraspasoExterno.objects.select_for_update(), pk=pk)
        remoto = SoundShopClient().estado(solicitud.solicitud_id)
        if not solicitud.recibida_local:
            solicitud.estado = remoto['estado']
            solicitud.save(update_fields=['estado', 'actualizada'])
        return Response(ExternoSerializer(solicitud).data)

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def recibir(self, request, pk=None):
        solicitud = get_object_or_404(TraspasoExterno.objects.select_for_update(), pk=pk)
        if solicitud.recibida_local:
            return Response(ExternoSerializer(solicitud).data)
        client = SoundShopClient()
        remoto = client.estado(solicitud.solicitud_id)
        if remoto['estado'] not in [EstadoTraspaso.DESPACHADA, EstadoTraspaso.RECIBIDA]:
            raise Conflicto({'detail': 'SoundShop aún no despacha esta solicitud.', 'estado': remoto['estado']})
        producto = Producto.objects.select_for_update().get(pk=solicitud.producto_id)
        if producto.stock + solicitud.cantidad > 2147483647:
            raise Conflicto('El stock resultante supera el máximo permitido.')
        # Si la respuesta se pierde, se puede repetir: el proveedor confirma de forma idempotente.
        client.confirmar(solicitud.solicitud_id, f'Recepción confirmada en {settings.SUCURSAL_NOMBRE}.')
        producto.stock += solicitud.cantidad
        producto.save(update_fields=['stock'])
        solicitud.recibida_local = True
        solicitud.estado = EstadoTraspaso.RECIBIDA
        solicitud.save(update_fields=['recibida_local', 'estado', 'actualizada'])
        return Response(ExternoSerializer(solicitud).data, status=201)
