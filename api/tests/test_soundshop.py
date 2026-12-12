from unittest.mock import Mock

import requests
from django.test import TestCase, override_settings

from api.services.soundshop import ErrorSoundShop, SoundShopClient


@override_settings(SOUNDSHOP_URL='http://soundshop.test/api/v1', SOUNDSHOP_USERNAME='sinewave', SOUNDSHOP_PASSWORD='clave-test')
class SoundShopClientTests(TestCase):
    def response(self, status, data):
        response = Mock(status_code=status)
        response.json.return_value = data
        return response

    def test_401_renews_token_once_then_retries_with_bearer(self):
        session = Mock()
        session.request.side_effect = [self.response(200, {'access': 'primero'}), self.response(401, {}), self.response(200, {'access': 'segundo'}), self.response(200, {'productos': []})]
        self.assertEqual(SoundShopClient(session).disponibilidad(), {'productos': []})
        self.assertEqual(session.request.call_count, 4)
        self.assertEqual(session.request.call_args.kwargs['headers']['Authorization'], 'Bearer segundo')
        self.assertEqual(session.request.call_args.kwargs['timeout'], 8)

    def test_repeated_401_stops_and_403_is_not_retried(self):
        for code, count in [(401, 4), (403, 2)]:
            session = Mock()
            session.request.side_effect = [self.response(200, {'access': 'a'}), self.response(code, {}), self.response(200, {'access': 'b'}), self.response(401, {})]
            with self.assertRaises(ErrorSoundShop):
                SoundShopClient(session).disponibilidad()
            self.assertEqual(session.request.call_count, count)

    def test_network_error_and_invalid_json_are_handled(self):
        session = Mock()
        session.request.side_effect = requests.Timeout()
        with self.assertRaises(ErrorSoundShop):
            SoundShopClient(session).disponibilidad()
        session = Mock()
        bad = self.response(200, {})
        bad.json.side_effect = ValueError()
        session.request.return_value = bad
        with self.assertRaises(ErrorSoundShop):
            SoundShopClient(session).disponibilidad()

    def test_external_payload_is_validated(self):
        for precio, stock in [(1, -1), (1, 1.5), (1, True), (float('nan'), 1), (float('inf'), 1)]:
            session = Mock()
            session.request.side_effect = [self.response(200, {'access': 'a'}), self.response(200, {'productos': [{'codigo': 'A', 'nombre': 'Algo', 'precio': precio, 'stock': stock}]})]
            with self.assertRaises(ErrorSoundShop):
                SoundShopClient(session).disponibilidad()
