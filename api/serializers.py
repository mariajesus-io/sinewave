from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from tienda.models import Producto
from .models import SolicitudTraspaso, TraspasoExterno


class EnteroEstricto(serializers.IntegerField):
    def to_internal_value(self, data):
        if isinstance(data, bool) or not isinstance(data, int):
            self.fail('invalid')
        return super().to_internal_value(data)


class ProductoSerializer(serializers.ModelSerializer):
    sku = serializers.CharField(source='codigo_sku', max_length=30, validators=[UniqueValidator(queryset=Producto.objects.all())])
    precio = serializers.DecimalField(max_digits=10, decimal_places=0, min_value=0, coerce_to_string=False)
    stock = EnteroEstricto(min_value=0, max_value=2147483647)
    categoria_nombre = serializers.CharField(source='categoria.nombre', read_only=True)
    marca_nombre = serializers.CharField(source='marca.nombre', read_only=True, default='')

    class Meta:
        model = Producto
        fields = ['id', 'sku', 'nombre', 'descripcion', 'precio', 'stock', 'categoria', 'categoria_nombre',
                  'marca', 'marca_nombre', 'imagen', 'destacado', 'activo', 'es_caja_sorpresa']


class SolicitudEntradaSerializer(serializers.Serializer):
    codigo = serializers.CharField(max_length=30)
    cantidad = EnteroEstricto(min_value=1, max_value=2147483647)
    observacion = serializers.CharField(max_length=500, required=False, allow_blank=True, default='')


class RecepcionSerializer(serializers.Serializer):
    solicitud_id = EnteroEstricto(min_value=1)
    observacion = serializers.CharField(max_length=500, required=False, allow_blank=True, default='')


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()


class SolicitudSerializer(serializers.ModelSerializer):
    codigo = serializers.CharField(source='producto.codigo_sku', read_only=True)
    producto = serializers.CharField(source='producto.nombre', read_only=True)
    sucursal_solicitante = serializers.CharField(source='socio.nombre', read_only=True)
    estado_texto = serializers.CharField(source='get_estado_display', read_only=True)

    class Meta:
        model = SolicitudTraspaso
        fields = ['id', 'codigo', 'producto', 'cantidad', 'estado', 'estado_texto', 'sucursal_solicitante',
                  'observacion', 'fecha', 'actualizada']
        read_only_fields = fields


class ExternoSerializer(serializers.ModelSerializer):
    codigo = serializers.CharField(source='producto.codigo_sku', read_only=True)
    producto = serializers.CharField(source='producto.nombre', read_only=True)

    class Meta:
        model = TraspasoExterno
        fields = ['id', 'solicitud_id', 'codigo', 'producto', 'cantidad', 'estado', 'observacion',
                  'recibida_local', 'fecha', 'actualizada']
        read_only_fields = fields


class DisponibilidadSerializer(serializers.ModelSerializer):
    codigo = serializers.CharField(source='codigo_sku')
    marca = serializers.CharField(source='marca.nombre', default='')
    categoria = serializers.CharField(source='categoria.nombre')
    precio = serializers.DecimalField(max_digits=10, decimal_places=0, coerce_to_string=False)
    disponible = serializers.SerializerMethodField()

    def get_disponible(self, obj):
        return obj.stock > 0

    class Meta:
        model = Producto
        fields = ['codigo', 'nombre', 'marca', 'categoria', 'precio', 'stock', 'disponible']
