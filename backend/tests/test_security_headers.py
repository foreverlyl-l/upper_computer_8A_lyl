import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.config import settings
from app.main import app


class SecurityHeadersTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app, base_url='http://localhost')

    def tearDown(self):
        self.client.close()

    def test_headers_on_success_and_auth_denial(self):
        for path, status in [('/api/health', 200), ('/api/devices', 401)]:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, status)
                self.assertEqual(response.headers['X-Content-Type-Options'], 'nosniff')
                self.assertEqual(response.headers['X-Frame-Options'], 'DENY')
                self.assertEqual(response.headers['Referrer-Policy'], 'same-origin')
                self.assertEqual(response.headers['Cache-Control'], 'no-store')

    def test_headers_can_be_disabled(self):
        with patch.object(settings, 'security_headers_enabled', False):
            response = self.client.get('/api/devices')
        self.assertEqual(response.status_code, 401)
        self.assertNotIn('X-Frame-Options', response.headers)


if __name__ == '__main__':
    unittest.main()
