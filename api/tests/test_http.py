"""Verifica el contrato por HTTP real contra un proveedor local, en la base de pruebas."""
from django.contrib.auth import get_user_model
from django.test import LiveServerTestCase, override_settings
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken

from api.models import SocioIntegracion, SolicitudTraspaso, TraspasoExterno
from api.services.soundshop import SoundShopClient
from tienda.models import Categoria, Producto


@override_settings(SOUNDSHOP_USERNAME='socio_http', SOUNDSHOP_PASSWORD='SoloPruebaHTTP123!')
class ContratoHTTPTests(LiveServerTestCase):
    def test_consumer_uses_real_http_and_persists_full_transfer_flow(self):
        staff = get_user_model().objects.create_user('personal_http', password='SoloPrueba123!', is_staff=True)
        partner = get_user_model().objects.create_user('socio_http', password='SoloPruebaHTTP123!')
        SocioIntegracion.objects.create(cuenta=partner, nombre='Proveedor HTTP local')
        categoria, _ = Categoria.objects.get_or_create(slug='http', defaults={'nombre': 'Prueba HTTP'})
        producto = Producto.objects.create(codigo_sku='HTTP-001', nombre='Producto HTTP', precio=15990,
                                           stock=7, categoria=categoria)
        interno = APIClient()
        interno.credentials(HTTP_AUTHORIZATION=f'Bearer {AccessToken.for_user(staff)}')

        with override_settings(SOUNDSHOP_URL=f'{self.live_server_url}/api/v1'):
            catalogo = SoundShopClient().disponibilidad(codigo='HTTP-001')
            self.assertEqual(catalogo['stock'], 7)
            creada = interno.post('/api/v0/traspasos/salientes/',
                                   {'codigo': 'HTTP-001', 'cantidad': 2}, format='json')
            self.assertEqual(creada.status_code, 201, creada.data)
            salida = TraspasoExterno.objects.get(pk=creada.data['id'])
            entrada = SolicitudTraspaso.objects.get(pk=salida.solicitud_id)
            self.assertEqual(entrada.cantidad, 2)

            despacho = interno.post(f'/api/v0/traspasos/entrantes/{entrada.pk}/despachar/', {}, format='json')
            self.assertEqual(despacho.status_code, 200)
            producto.refresh_from_db()
            self.assertEqual(producto.stock, 5)

            estado = interno.post(f'/api/v0/traspasos/salientes/{salida.pk}/actualizar/', {}, format='json')
            self.assertEqual(estado.data['estado'], 'despachada')
            for esperado in [201, 200]:
                recepcion = interno.post(f'/api/v0/traspasos/salientes/{salida.pk}/recibir/', {}, format='json')
                self.assertEqual(recepcion.status_code, esperado, recepcion.data)
            producto.refresh_from_db()
            entrada.refresh_from_db()
            self.assertEqual(producto.stock, 7)
            self.assertEqual(entrada.estado, 'recibida')
            self.assertTrue(TraspasoExterno.objects.get(pk=salida.pk).recibida_local)
