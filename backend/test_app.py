import unittest
from unittest.mock import Mock, patch

import requests

import constants
from app import app

FAKE_KEY = 'FAKE-SECRET-KEY'


class GifsEndpointTest(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()
        patcher = patch.object(constants, 'GIPHY_TOKEN', FAKE_KEY)
        patcher.start()
        self.addCleanup(patcher.stop)

    def assert_key_not_exposed(self, **get_behaviour):
        with patch('requests.get', **get_behaviour), self.assertLogs(app.logger) as logs:
            response = self.client.get('/gifs?query=cat&limit=5')
        self.assertEqual(response.status_code, 500)
        self.assertNotIn(FAKE_KEY, response.text)
        self.assertNotIn(FAKE_KEY, '\n'.join(logs.output))

    def test_connection_error_does_not_expose_key(self):
        error = requests.ConnectionError(f'Max retries exceeded with url: /?api_key={FAKE_KEY}')
        self.assert_key_not_exposed(side_effect=error)

    def test_giphy_error_body_does_not_expose_key(self):
        self.assert_key_not_exposed(return_value=Mock(status_code=401, text=f'bad key {FAKE_KEY}'))

    def test_limit_out_of_range_is_rejected(self):
        for limit in ('0', '-1', '51', 'abc'):
            with self.subTest(limit=limit), patch('requests.get') as get:
                response = self.client.get(f'/gifs?query=cat&limit={limit}')
                self.assertEqual(response.status_code, 400)
                get.assert_not_called()

    def test_success(self):
        gif = {
            'title': 'Cat', 'rating': 'g', 'username': 'me',
            'images': {'original': {'url': 'https://example.com/cat.gif'}},
        }
        giphy_response = Mock(status_code=200, json=lambda: {'data': [gif]})
        with patch('requests.get', return_value=giphy_response) as get:
            response = self.client.get('/gifs?query=cat&limit=50')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data'][0]['name'], 'Cat')
        self.assertIsNotNone(get.call_args.kwargs['timeout'])


if __name__ == '__main__':
    unittest.main()
