import os
import sqlite3
import tempfile
import unittest

from app import create_app


class CounterVaultFlaskTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        database = os.path.join(self.temp_dir.name, "test.sqlite3")
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-key",
                "DATABASE": database,
            }
        )
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_public_pages_and_static_assets_render(self):
        for path in ("/", "/login.html", "/register.html", "/recover_password.html"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)

        stylesheet = self.client.get("/login.css")
        self.assertEqual(stylesheet.status_code, 200)
        stylesheet.close()

        image = self.client.get("/images/tick.png")
        self.assertEqual(image.status_code, 200)
        image.close()

    def test_private_pages_redirect_until_login(self):
        response = self.client.get("/dashboard.html")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/login.html")

    def test_registration_hashes_password_and_authenticates(self):
        response = self.client.post(
            "/register.html",
            data={
                "username": "demo_user",
                "email": "demo@example.com",
                "password": "secure-pass-123",
                "password_confirm": "secure-pass-123",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/dashboard.html")
        self.assertEqual(self.client.get("/dashboard.html").status_code, 200)

        with self.app.app_context():
            database = sqlite3.connect(self.app.config["DATABASE"])
            password_hash = database.execute(
                "SELECT password_hash FROM users WHERE email = ?",
                ("demo@example.com",),
            ).fetchone()[0]
            database.close()
        self.assertNotEqual(password_hash, "secure-pass-123")

        self.client.get("/logout")
        response = self.client.post(
            "/login.html",
            data={"email": "demo@example.com", "password": "secure-pass-123"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.get("/inventory.html").status_code, 200)

    def test_invalid_registration_is_rejected(self):
        response = self.client.post(
            "/register.html",
            data={
                "username": "demo",
                "email": "demo@example.com",
                "password": "short",
                "password_confirm": "different",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("al menos 8 caracteres", response.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
