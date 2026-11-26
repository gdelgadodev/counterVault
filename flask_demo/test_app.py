import os
import re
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

    def csrf_token(self):
        response = self.client.get("/login.html")
        token = re.search(
            rb'name="_csrf_token" value="([^"]+)"',
            response.data,
        ).group(1).decode()
        response.close()
        return token

    def register(self, username="demo_user", email="demo@example.com"):
        return self.client.post(
            "/register.html",
            data={
                "_csrf_token": self.csrf_token(),
                "username": username,
                "email": email,
                "password": "secure-pass-123",
                "password_confirm": "secure-pass-123",
            },
        )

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
        response = self.register()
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
            data={
                "_csrf_token": self.csrf_token(),
                "email": "demo@example.com",
                "password": "secure-pass-123",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.get("/inventory.html").status_code, 200)

    def test_invalid_registration_is_rejected(self):
        response = self.client.post(
            "/register.html",
            data={
                "_csrf_token": self.csrf_token(),
                "username": "demo",
                "email": "demo@example.com",
                "password": "short",
                "password_confirm": "different",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("al menos 8 caracteres", response.get_data(as_text=True))

    def test_dashboard_filters_by_weapon_type_float_and_price(self):
        self.register()
        response = self.client.get(
            "/dashboard.html?weapon_type=Rifles&float_min=0.1&float_max=0.3&price_min=40&price_max=50"
        )
        self.assertEqual(response.status_code, 200)
        body = response.get_data(as_text=True)
        self.assertIn("AWP Asiimov", body)
        self.assertNotIn("AK-47 Fire Serpent", body)
        self.assertNotIn("M4A4 Howl", body)

        wear_response = self.client.get("/dashboard.html?wear=Factory+New&weapon_type=Rifles")
        wear_body = wear_response.get_data(as_text=True)
        self.assertIn("M4A4 Howl", wear_body)
        self.assertNotIn("AWP Asiimov", wear_body)

        invalid_range = self.client.get("/dashboard.html?float_min=0.9&float_max=0.1")
        self.assertIn("float mínimo no puede superar al máximo", invalid_range.get_data(as_text=True))

    def test_create_edit_and_cancel_auction_for_owner(self):
        self.register()
        create_token = self.csrf_token()
        response = self.client.post(
            "/crear_subasta.html",
            data={
                "_csrf_token": create_token,
                "skin_id": "1",
                "price": "120.50",
                "duration_hours": "24",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/inventory.html")

        with self.app.app_context():
            database = sqlite3.connect(self.app.config["DATABASE"])
            auction_id = database.execute(
                "SELECT id FROM auctions WHERE seller_id = ? ORDER BY id DESC LIMIT 1",
                (1,),
            ).fetchone()[0]
            database.close()

        inventory = self.client.get("/inventory.html")
        self.assertIn(b"AWP Asiimov", inventory.data)
        edit_page = self.client.get(f"/subastas/{auction_id}/editar")
        self.assertEqual(edit_page.status_code, 200)
        edit_token = re.search(
            rb'name="_csrf_token" value="([^"]+)"',
            edit_page.data,
        ).group(1).decode()
        updated = self.client.post(
            f"/subastas/{auction_id}/editar",
            data={
                "_csrf_token": edit_token,
                "skin_id": "2",
                "price": "150",
                "duration_hours": "72",
            },
        )
        self.assertEqual(updated.status_code, 302)
        self.assertIn(b"AK-47 Fire Serpent", self.client.get("/inventory.html").data)

        cancel_token = self.csrf_token()
        cancelled = self.client.post(
            f"/subastas/{auction_id}/cancelar",
            data={"_csrf_token": cancel_token},
        )
        self.assertEqual(cancelled.status_code, 302)
        self.assertIn(b"Cancelada", self.client.get("/inventory.html").data)

    def test_cannot_edit_or_cancel_another_users_auction(self):
        self.register()
        self.client.post(
            "/crear_subasta.html",
            data={
                "_csrf_token": self.csrf_token(),
                "skin_id": "1",
                "price": "20",
                "duration_hours": "24",
            },
        )
        with self.app.app_context():
            database = sqlite3.connect(self.app.config["DATABASE"])
            auction_id = database.execute(
                "SELECT id FROM auctions WHERE seller_id = ? ORDER BY id DESC LIMIT 1",
                (1,),
            ).fetchone()[0]
            database.close()
        self.client.get("/logout")
        self.client.post(
            "/register.html",
            data={
                "_csrf_token": self.csrf_token(),
                "username": "other_user",
                "email": "other@example.com",
                "password": "secure-pass-456",
                "password_confirm": "secure-pass-456",
            },
        )
        self.assertEqual(self.client.get(f"/subastas/{auction_id}/editar").status_code, 404)
        cancelled = self.client.post(
            f"/subastas/{auction_id}/cancelar",
            data={"_csrf_token": self.csrf_token()},
        )
        self.assertEqual(cancelled.status_code, 404)


if __name__ == "__main__":
    unittest.main()
