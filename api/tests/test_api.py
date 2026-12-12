from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken

from tienda.models import Categoria, Producto
from api.models import SocioIntegracion, SolicitudTraspaso, TraspasoExterno
from api.services.soundshop import ErrorSoundShop


class ApiTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.staff = User.objects.create_user('operador_api', password='ClaveInterna123!', is_staff=True)
        cls.normal = User.objects.create_user('cliente_api', password='ClaveCliente123!')
        cls.partner = User.objects.create_user('soundshop_test', password='ClaveExterna123!')
        cls.other = User.objects.create_user('otra_sucursal', password='ClaveExterna456!')
        cls.socio = SocioIntegracion.objects.create(cuenta=cls.partner, nombre='SoundShop CL')
        cls.otro = SocioIntegracion.objects.create(cuenta=cls.other, nombre='Otra sucursal')
        cls.category = Categoria.objects.get(slug='guitarras')
        cls.product = Producto.objects.create(codigo_sku='TEST-API', nombre='Guitarra API', precio=89990, stock=8, categoria=cls.category)

    def setUp(self):
        self.client = APIClient()

    def token(self, user):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {AccessToken.for_user(user)}')

    def new_request(self, socio=None, estado='pendiente', cantidad=2):
        return SolicitudTraspaso.objects.create(socio=socio or self.socio, producto=self.product, cantidad=cantidad, estado=estado)

    def test_jwt_login_me_refresh_rotation_and_logout(self):
        result = self.client.post('/api/v0/auth/login/', {'username': 'operador_api', 'password': 'ClaveInterna123!'}, format='json')
        self.assertEqual(result.status_code, 200)
        first_refresh = result.data['refresh']
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + result.data['access'])
        self.assertEqual(self.client.get('/api/v0/auth/me/').data['username'], 'operador_api')
        renewed = self.client.post('/api/v0/auth/refresh/', {'refresh': first_refresh}, format='json')
        self.assertEqual(renewed.status_code, 200)
        self.assertEqual(self.client.post('/api/v0/auth/refresh/', {'refresh': first_refresh}, format='json').status_code, 401)
        self.assertEqual(self.client.post('/api/v0/auth/logout/', {'refresh': renewed.data['refresh']}, format='json').status_code, 204)
        self.assertEqual(self.client.post('/api/v0/auth/refresh/', {'refresh': renewed.data['refresh']}, format='json').status_code, 401)

    def test_missing_bad_expired_tokens_and_bad_password(self):
        for path in ['/api/v0/productos/', '/api/v1/productos/disponibilidad/']:
            self.client.credentials()
            self.assertEqual(self.client.get(path).status_code, 401)
            self.client.credentials(HTTP_AUTHORIZATION='Bearer invalid')
            self.assertEqual(self.client.get(path).status_code, 401)
        expired = AccessToken.for_user(self.staff)
        expired.set_exp(lifetime=timedelta(seconds=-10))
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {expired}')
        self.assertEqual(self.client.get('/api/v0/productos/').status_code, 401)
        self.client.credentials()
        self.assertEqual(self.client.post('/api/v0/auth/login/', {'username': 'operador_api', 'password': 'incorrecta'}, format='json').status_code, 401)

    def test_roles_are_separated_in_login_api_and_web(self):
        for user in [self.staff, self.normal]:
            self.token(user)
            self.assertEqual(self.client.get('/api/v1/productos/disponibilidad/').status_code, 403)
        self.token(self.partner)
        self.assertEqual(self.client.get('/api/v0/productos/').status_code, 403)
        self.client.credentials()
        self.assertEqual(self.client.post('/api/v0/auth/login/', {'username': 'soundshop_test', 'password': 'ClaveExterna123!'}, format='json').status_code, 403)
        self.assertEqual(self.client.post('/api/v1/auth/token/', {'username': 'operador_api', 'password': 'ClaveInterna123!'}, format='json').status_code, 403)
        self.assertEqual(self.client.post('/api/v1/auth/token/', {'username': 'soundshop_test', 'password': 'ClaveExterna123!'}, format='json').status_code, 200)
        response = self.client.post('/login/', {'username': 'soundshop_test', 'password': 'ClaveExterna123!'})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)
        self.token(self.normal)
        self.assertEqual(self.client.delete(f'/api/v0/productos/{self.product.pk}/').status_code, 403)

    def test_disabled_partner_is_denied_even_with_valid_token(self):
        self.token(self.partner)
        self.socio.activo = False
        self.socio.save()
        self.assertEqual(self.client.get('/api/v1/productos/disponibilidad/').status_code, 403)

    def test_product_crud_persists_and_uses_expected_status_codes(self):
        self.token(self.staff)
        data = {'sku': 'API-NUEVO', 'nombre': 'Producto prueba', 'precio': 12000, 'stock': 5, 'categoria': self.category.pk}
        created = self.client.post('/api/v0/productos/', data, format='json')
        self.assertEqual(created.status_code, 201, created.data)
        path = f"/api/v0/productos/{created.data['id']}/"
        self.assertEqual(self.client.get(path).data['sku'], 'API-NUEVO')
        self.assertTrue(any(p['sku'] == 'API-NUEVO' for p in self.client.get('/api/v0/productos/').data))
        self.assertEqual(self.client.put(path, {**data, 'nombre': 'Editado'}, format='json').status_code, 200)
        self.assertEqual(self.client.patch(path, {'stock': 9}, format='json').status_code, 200)
        self.assertEqual(Producto.objects.get(pk=created.data['id']).stock, 9)
        self.assertEqual(self.client.delete(path).status_code, 204)
        self.assertEqual(self.client.get(path).status_code, 404)

    def test_product_validation_and_protected_delete(self):
        self.token(self.staff)
        path = f'/api/v0/productos/{self.product.pk}/'
        for data in [{'stock': -1}, {'stock': True}, {'stock': 1.5}, {'stock': 2147483648}, {'precio': -100}]:
            self.assertEqual(self.client.patch(path, data, format='json').status_code, 400)
        duplicate = {'sku': self.product.codigo_sku, 'nombre': 'Duplicado', 'precio': 100, 'stock': 1, 'categoria': self.category.pk}
        self.assertEqual(self.client.post('/api/v0/productos/', duplicate, format='json').status_code, 400)
        self.new_request()
        self.assertEqual(self.client.delete(path).status_code, 409)

    def test_disponibilidad_contract_filters_and_inactive_products(self):
        self.token(self.partner)
        response = self.client.get('/api/v1/productos/disponibilidad/?codigo=TEST-API')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['stock'], 8)
        self.assertEqual(response.data['precio'], 89990)
        self.assertEqual(response.data['codigo'], 'TEST-API')
        self.assertTrue(response.data['disponible'])
        response = self.client.get('/api/v1/productos/disponibilidad/?q=Guitarra API')
        self.assertEqual(len(response.data['productos']), 1)
        self.product.activo = False
        self.product.save()
        self.assertEqual(self.client.get('/api/v1/productos/disponibilidad/?codigo=TEST-API').status_code, 404)
        self.assertEqual(self.client.get('/api/v1/productos/disponibilidad/?q=Guitarra API').data['productos'], [])

    def test_provider_full_flow_dispatch_and_receive_are_idempotent(self):
        self.token(self.partner)
        created = self.client.post('/api/v1/solicitudes-traspaso/', {'codigo': 'TEST-API', 'cantidad': 2, 'observacion': 'Reposición'}, format='json')
        self.assertEqual(created.status_code, 201, created.data)
        pk = created.data['id']
        self.assertEqual(created.data['sucursal_solicitante'], 'SoundShop CL')
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 8)
        self.assertEqual(self.client.post('/api/v1/confirmaciones-recepcion/', {'solicitud_id': pk}, format='json').status_code, 409)
        self.token(self.staff)
        for _ in range(2):
            self.assertEqual(self.client.post(f'/api/v0/traspasos/entrantes/{pk}/despachar/', {}, format='json').status_code, 200)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 6)
        self.token(self.partner)
        for expected in [201, 200]:
            received = self.client.post('/api/v1/confirmaciones-recepcion/', {'solicitud_id': pk, 'observacion': 'Recibido'}, format='json')
            self.assertEqual(received.status_code, expected)
            self.assertEqual(received.data['estado'], 'recibida')
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 6)

    def test_provider_validation_stock_and_ownership(self):
        self.token(self.partner)
        for cantidad in [0, -1, True, 1.3, '2']:
            self.assertEqual(self.client.post('/api/v1/solicitudes-traspaso/', {'codigo': 'TEST-API', 'cantidad': cantidad}, format='json').status_code, 400)
        self.assertEqual(self.client.post('/api/v1/solicitudes-traspaso/', {}, format='json').status_code, 400)
        self.assertEqual(self.client.post('/api/v1/solicitudes-traspaso/', {'codigo': 'NO-EXISTE', 'cantidad': 1}, format='json').status_code, 404)
        conflict = self.client.post('/api/v1/solicitudes-traspaso/', {'codigo': 'TEST-API', 'cantidad': 9}, format='json')
        self.assertEqual(conflict.status_code, 409)
        self.assertEqual(conflict.data['stock'], 8)
        other = self.new_request(socio=self.otro)
        self.assertEqual(self.client.get(f'/api/v1/solicitudes-traspaso/{other.pk}/').status_code, 404)
        self.assertEqual(self.client.post('/api/v1/confirmaciones-recepcion/', {'solicitud_id': other.pk}, format='json').status_code, 404)
        for value in [None, True, 0, '1', 1.1]:
            self.assertEqual(self.client.post('/api/v1/confirmaciones-recepcion/', {'solicitud_id': value}, format='json').status_code, 400)

    def test_dispatch_checks_stock_again_and_rejection_preserves_it(self):
        a = self.new_request(cantidad=6)
        b = self.new_request(cantidad=6)
        self.token(self.staff)
        self.assertEqual(self.client.post(f'/api/v0/traspasos/entrantes/{a.pk}/despachar/', {}, format='json').status_code, 200)
        self.assertEqual(self.client.post(f'/api/v0/traspasos/entrantes/{b.pk}/despachar/', {}, format='json').status_code, 409)
        self.assertEqual(self.client.post(f'/api/v0/traspasos/entrantes/{b.pk}/rechazar/', {}, format='json').status_code, 200)
        self.assertEqual(self.client.post(f'/api/v0/traspasos/entrantes/{b.pk}/despachar/', {}, format='json').status_code, 409)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 2)

    @patch('api.views.v0.SoundShopClient')
    def test_consumer_create_poll_receive_once_persists_stock(self, Client):
        self.token(self.staff)
        remote = Client.return_value
        remote.solicitar.return_value = {'id': 45, 'estado': 'pendiente'}
        response = self.client.post('/api/v0/traspasos/salientes/', {'codigo': 'TEST-API', 'cantidad': 2}, format='json')
        self.assertEqual(response.status_code, 201)
        pk = response.data['id']
        self.assertEqual(TraspasoExterno.objects.get(pk=pk).solicitud_id, 45)
        remote.estado.return_value = {'estado': 'despachada'}
        self.assertEqual(self.client.post(f'/api/v0/traspasos/salientes/{pk}/actualizar/', {}, format='json').data['estado'], 'despachada')
        remote.confirmar.return_value = {'estado': 'recibida'}
        for status in [201, 200]:
            self.assertEqual(self.client.post(f'/api/v0/traspasos/salientes/{pk}/recibir/', {}, format='json').status_code, status)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 10)
        remote.confirmar.assert_called_once()

    @patch('api.views.v0.SoundShopClient')
    def test_consumer_remote_error_does_not_change_local_stock(self, Client):
        self.token(self.staff)
        traspaso = TraspasoExterno.objects.create(solicitud_id=123, producto=self.product, cantidad=2)
        remote = Client.return_value
        remote.estado.return_value = {'estado': 'pendiente'}
        path = f'/api/v0/traspasos/salientes/{traspaso.pk}/recibir/'
        self.assertEqual(self.client.post(path, {}, format='json').status_code, 409)
        remote.estado.return_value = {'estado': 'despachada'}
        remote.confirmar.side_effect = ErrorSoundShop('Sin conexión')
        self.assertEqual(self.client.post(path, {}, format='json').status_code, 502)
        self.product.refresh_from_db(); traspaso.refresh_from_db()
        self.assertEqual(self.product.stock, 8)
        self.assertFalse(traspaso.recibida_local)

    def test_logout_rejects_malformed_refresh_with_400(self):
        self.token(self.staff)
        for data in [{}, {'refresh': None}, {'refresh': []}, {'refresh': 'invalid'}]:
            self.assertEqual(self.client.post('/api/v0/auth/logout/', data, format='json').status_code, 400)

    def test_denied_login_does_not_issue_refresh_tokens(self):
        from rest_framework_simplejwt.token_blacklist.models import OutstandingToken
        antes = OutstandingToken.objects.count()
        response = self.client.post('/api/v0/auth/login/', {
            'username': 'soundshop_test', 'password': 'ClaveExterna123!',
        }, format='json')
        self.assertEqual(response.status_code, 403)
        self.assertEqual(OutstandingToken.objects.count(), antes)

    def test_refresh_also_enforces_api_version_permissions(self):
        from rest_framework_simplejwt.tokens import RefreshToken
        refresh = str(RefreshToken.for_user(self.partner))
        self.assertEqual(self.client.post('/api/v0/auth/refresh/', {'refresh': refresh}, format='json').status_code, 403)
        self.assertEqual(self.client.post('/api/v1/auth/token/refresh/', {'refresh': refresh}, format='json').status_code, 200)

    @patch('api.views.v0.SoundShopClient')
    def test_receive_rejects_stock_overflow_before_confirming_remotely(self, Client):
        self.token(self.staff)
        self.product.stock = 2147483647
        self.product.save()
        solicitud = TraspasoExterno.objects.create(solicitud_id=900, producto=self.product, cantidad=1)
        Client.return_value.estado.return_value = {'estado': 'despachada'}
        result = self.client.post(f'/api/v0/traspasos/salientes/{solicitud.pk}/recibir/', {}, format='json')
        self.assertEqual(result.status_code, 409)
        Client.return_value.confirmar.assert_not_called()
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 2147483647)

    def test_inactive_product_not_in_storefront(self):
        self.product.activo = False
        self.product.destacado = True
        self.product.save()
        self.assertNotContains(self.client.get('/categoria/guitarras/'), 'Guitarra API')
