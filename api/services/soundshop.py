"""Cliente del contrato SoundShop CL. Nunca recibe una URL desde el navegador."""
import math

import requests
from django.conf import settings
from rest_framework.exceptions import APIException

from api.models import EstadoTraspaso


class ErrorSoundShop(APIException):
    status_code = 502
    default_detail = 'No fue posible completar la operación con SoundShop CL.'


class SoundShopClient:
    def __init__(self, session=None):
        self.session = session or requests.Session()
        self.base = settings.SOUNDSHOP_URL
        self.access = None
        if not self.base or not settings.SOUNDSHOP_USERNAME or not settings.SOUNDSHOP_PASSWORD:
            raise ErrorSoundShop('Configura SOUNDSHOP_URL, SOUNDSHOP_USERNAME y SOUNDSHOP_PASSWORD en el servidor.')

    def _request(self, method, path, **kwargs):
        try:
            return self.session.request(method, self.base + path, timeout=settings.SOUNDSHOP_TIMEOUT,
                                        allow_redirects=False, **kwargs)
        except requests.RequestException as exc:
            raise ErrorSoundShop('SoundShop no responde. Comprueba la red antes de volver a intentar.') from exc

    def _json(self, response):
        try:
            data = response.json()
        except ValueError as exc:
            raise ErrorSoundShop('SoundShop devolvió una respuesta que no es JSON.') from exc
        if not isinstance(data, dict):
            raise ErrorSoundShop('SoundShop devolvió un formato inesperado.')
        return data

    def _login(self):
        response = self._request('POST', '/auth/token/', json={
            'username': settings.SOUNDSHOP_USERNAME, 'password': settings.SOUNDSHOP_PASSWORD,
        })
        if response.status_code != 200:
            raise ErrorSoundShop({'detail': 'SoundShop rechazó las credenciales de integración.', 'codigo_remoto': response.status_code})
        data = self._json(response)
        if not isinstance(data.get('access'), str) or not data['access']:
            raise ErrorSoundShop('SoundShop no entregó un access token válido.')
        self.access = data['access']

    def call(self, method, path, *, params=None, data=None, expected=(200,)):
        if not self.access:
            self._login()
        for intento in range(2):
            response = self._request(method, path, params=params, json=data,
                                     headers={'Authorization': f'Bearer {self.access}'})
            if response.status_code == 401 and intento == 0:
                self._login()
                continue
            if response.status_code not in expected:
                messages = {401: 'SoundShop rechazó el token después de renovarlo.',
                            403: 'La cuenta no tiene permiso de integración en SoundShop.',
                            404: 'El producto o solicitud no existe en SoundShop.',
                            409: 'SoundShop informó un conflicto de stock o de estado.',
                            400: 'SoundShop rechazó los datos de la solicitud.'}
                raise ErrorSoundShop({'detail': messages.get(response.status_code, 'SoundShop no pudo completar la operación.'),
                                      'codigo_remoto': response.status_code})
            return self._json(response)

    def disponibilidad(self, **params):
        data = self.call('GET', '/productos/disponibilidad/', params=params)
        productos = [data] if 'codigo' in params else data.get('productos')
        if not isinstance(productos, list):
            raise ErrorSoundShop('El catálogo externo no contiene una lista de productos.')
        for p in productos:
            if not isinstance(p, dict) or not isinstance(p.get('codigo'), str) or not isinstance(p.get('nombre'), str):
                raise ErrorSoundShop('El catálogo externo contiene un producto inválido.')
            stock, precio = p.get('stock'), p.get('precio')
            if type(stock) is not int or stock < 0:
                raise ErrorSoundShop('El catálogo externo contiene stock inválido.')
            if isinstance(precio, bool) or not isinstance(precio, (int, float)) or not math.isfinite(precio) or precio < 0:
                raise ErrorSoundShop('El catálogo externo contiene precios inválidos.')
        return data

    def solicitar(self, data):
        result = self.call('POST', '/solicitudes-traspaso/', data=data, expected=(201,))
        if type(result.get('id')) is not int or result['id'] < 1 or result.get('estado') != EstadoTraspaso.PENDIENTE:
            raise ErrorSoundShop('La solicitud externa no contiene un identificador o estado válido.')
        return result

    def estado(self, pk):
        result = self.call('GET', f'/solicitudes-traspaso/{pk}/')
        if result.get('estado') not in EstadoTraspaso.values:
            raise ErrorSoundShop('SoundShop devolvió un estado desconocido.')
        return result

    def confirmar(self, pk, observacion):
        return self.call('POST', '/confirmaciones-recepcion/',
                         data={'solicitud_id': pk, 'observacion': observacion}, expected=(200, 201))
