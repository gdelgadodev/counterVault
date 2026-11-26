import os
import re
import sqlite3
import tempfile
import unittest
from io import BytesIO

from PIL import Image

from app import create_app


class CounterVaultFlaskTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        database = os.path.join(self.temp_dir.name, "test.sqlite3")
        uploads = os.path.join(self.temp_dir.name, "uploads")
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-key",
                "DATABASE": database,
                "UPLOAD_FOLDER": uploads,
                "MAX_CONTENT_LENGTH": 6 * 1024 * 1024,
                "MAX_IMAGE_SIZE": 5 * 1024 * 1024,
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

    def auction_form(self, csrf_token, **overrides):
        image = BytesIO()
        Image.new("RGB", (1, 1), color="purple").save(image, format="PNG")
        image.seek(0)
        data = {
            "_csrf_token": csrf_token,
            "skin_name": "Dragon Lore",
            "weapon_type": "Rifles",
            "weapon": "AWP",
            "rarity": "Covert",
            "float_value": "0.07321",
            "price": "120.50",
            "duration_hours": "24",
            "photo": (image, "dragon-lore.png"),
        }
        data.update(overrides)
        return data

    def bid(self, auction_id, amount, return_to="dashboard"):
        return self.client.post(
            f"/subastas/{auction_id}/pujar",
            data={
                "_csrf_token": self.csrf_token(),
                "amount": amount,
                "return_to": return_to,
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
            data=self.auction_form(create_token),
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
        self.assertIn(b"Dragon Lore", inventory.data)
        edit_page = self.client.get(f"/subastas/{auction_id}/editar")
        self.assertEqual(edit_page.status_code, 200)
        edit_token = re.search(
            rb'name="_csrf_token" value="([^"]+)"',
            edit_page.data,
        ).group(1).decode()
        updated = self.client.post(
            f"/subastas/{auction_id}/editar",
            data=self.auction_form(
                edit_token,
                skin_name="Dragon Lore Updated",
                weapon_type="Other",
                weapon="Custom weapon",
                rarity="Special",
                float_value="0.5",
                price="150",
                duration_hours="72",
                photo=(BytesIO(b""), ""),
            ),
        )
        self.assertEqual(updated.status_code, 302)
        self.assertIn(b"Dragon Lore Updated", self.client.get("/inventory.html").data)

        cancel_token = self.csrf_token()
        cancelled = self.client.post(
            f"/subastas/{auction_id}/cancelar",
            data={"_csrf_token": cancel_token},
        )
        self.assertEqual(cancelled.status_code, 302)
        inventory_after_cancel = self.client.get("/inventory.html")
        self.assertIn(b'class="skin-card cancelled"', inventory_after_cancel.data)
        self.assertIn(b'class="status cancelled"', inventory_after_cancel.data)
        self.assertIn("Cancelada".encode(), inventory_after_cancel.data)
        public_auctions = self.client.get("/dashboard.html")
        self.assertNotIn(b"Dragon Lore Updated", public_auctions.data)

    def test_inventory_shows_only_auctions_user_has_bid_on(self):
        self.register()
        self.client.post(
            "/crear_subasta.html",
            data=self.auction_form(self.csrf_token()),
        )
        with self.app.app_context():
            database = sqlite3.connect(self.app.config["DATABASE"])
            custom_auction_id = database.execute(
                "SELECT id FROM auctions WHERE seller_id = ? ORDER BY id DESC LIMIT 1",
                (1,),
            ).fetchone()[0]
            database.close()

        inventory = self.client.get("/inventory.html").get_data(as_text=True)
        promoted_section, my_section = inventory.split("<h2>Mis Subastas</h2>", maxsplit=1)
        self.assertIn("Subastas Promovidas", promoted_section)
        self.assertNotIn("AWP Asiimov", promoted_section)
        self.assertNotIn("Dragon Lore", promoted_section)
        self.assertIn("Dragon Lore", my_section)

        self.client.get("/logout")
        self.register(username="other_user", email="other@example.com")
        other_inventory = self.client.get("/inventory.html").get_data(as_text=True)
        other_promoted, other_mine = other_inventory.split("<h2>Mis Subastas</h2>", maxsplit=1)
        self.assertNotIn("AWP Asiimov", other_promoted)
        self.assertNotIn("Dragon Lore", other_promoted)

        self.assertEqual(self.bid(custom_auction_id, "121.50", return_to="inventory").status_code, 302)
        other_inventory = self.client.get("/inventory.html").get_data(as_text=True)
        other_promoted, other_mine = other_inventory.split("<h2>Mis Subastas</h2>", maxsplit=1)
        self.assertIn("Dragon Lore", other_promoted)
        self.assertNotIn("AWP Asiimov", other_promoted)
        self.assertIn("Ver en subastas", other_promoted)
        self.assertNotIn("Dragon Lore", other_mine)

    def test_promoted_and_dashboard_auctions_have_bid_dialogs(self):
        self.register()
        dashboard = self.client.get("/dashboard.html").get_data(as_text=True)
        self.assertIn('data-open-bid="bid-1"', dashboard)
        self.assertIn("Pujar", dashboard)
        self.assertIn("Precio actual / puja más alta", dashboard)
        self.assertIn("Tu oferta (mínimo: $46.00)", dashboard)
        self.assertIn("bid_dialogs.js", dashboard)

        self.assertEqual(self.bid(1, "46", return_to="inventory").status_code, 302)
        inventory = self.client.get("/inventory.html").get_data(as_text=True)
        self.assertIn("Subastas Promovidas", inventory)
        self.assertIn('data-open-bid="bid-1"', inventory)
        self.assertIn('name="return_to" value="inventory"', inventory)
        self.assertIn("Aumentar puja", inventory)

    def test_bids_persist_and_highest_bidder_can_raise_offer(self):
        self.register()
        response = self.bid(1, "46.00", return_to="inventory")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/inventory.html")

        inventory = self.client.get("/inventory.html").get_data(as_text=True)
        self.assertIn("Tu oferta es la más alta por ahora.", inventory)
        self.assertIn("Aumentar puja", inventory)
        self.assertIn("$46.00", inventory)

        dashboard = self.client.get("/dashboard.html").get_data(as_text=True)
        self.assertIn("$46.00", dashboard)
        self.assertIn("mínimo: $47.00", dashboard)
        raised = self.bid(1, "50")
        self.assertEqual(raised.status_code, 302)
        self.assertIn("$50.00", self.client.get("/dashboard.html").get_data(as_text=True))

    def test_bid_must_exceed_current_highest_and_cannot_be_on_own_auction(self):
        self.register()
        self.assertEqual(self.bid(1, "46").status_code, 302)

        self.client.get("/logout")
        self.register(username="other_user", email="other@example.com")
        too_low = self.bid(1, "46.99")
        self.assertEqual(too_low.status_code, 302)
        dashboard = self.client.get("/dashboard.html").get_data(as_text=True)
        self.assertIn("La oferta mínima ahora es $47.00.", dashboard)
        self.assertIn("$46.00", dashboard)

        accepted = self.bid(1, "47")
        self.assertEqual(accepted.status_code, 302)
        self.assertIn("$47.00", self.client.get("/dashboard.html").get_data(as_text=True))

        self.client.get("/logout")
        self.client.post(
            "/login.html",
            data={
                "_csrf_token": self.csrf_token(),
                "email": "demo@example.com",
                "password": "secure-pass-123",
            },
        )
        inventory = self.client.get("/inventory.html").get_data(as_text=True)
        self.assertIn("Tu puja: $46.00", inventory)
        self.assertIn("(te superaron)", inventory)
        self.assertIn("Aumentar puja", inventory)

        self.client.get("/logout")
        self.client.post(
            "/login.html",
            data={
                "_csrf_token": self.csrf_token(),
                "email": "other@example.com",
                "password": "secure-pass-123",
            },
        )
        self.client.post(
            "/crear_subasta.html",
            data=self.auction_form(self.csrf_token(), skin_name="My Auction"),
        )
        with self.app.app_context():
            database = sqlite3.connect(self.app.config["DATABASE"])
            own_auction_id = database.execute(
                "SELECT id FROM auctions WHERE seller_id = ? ORDER BY id DESC LIMIT 1",
                (2,),
            ).fetchone()[0]
            database.close()
        self.assertEqual(self.bid(own_auction_id, "121").status_code, 302)
        self.assertIn(
            "No podés pujar en tu propia subasta.",
            self.client.get("/dashboard.html").get_data(as_text=True),
        )

    def test_bid_rejects_invalid_amount_and_csrf(self):
        self.register()
        response = self.client.post(
            "/subastas/1/pujar",
            data={"_csrf_token": self.csrf_token(), "amount": "NaN"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn("Ingresá una oferta válida", self.client.get("/dashboard.html").get_data(as_text=True))
        invalid_csrf = self.client.post(
            "/subastas/1/pujar",
            data={"_csrf_token": "invalid", "amount": "46"},
        )
        self.assertEqual(invalid_csrf.status_code, 400)

    def test_cannot_edit_or_cancel_another_users_auction(self):
        self.register()
        self.client.post(
            "/crear_subasta.html",
            data=self.auction_form(self.csrf_token()),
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

    def test_create_custom_auction_saves_metadata_and_uploaded_image(self):
        self.register()
        response = self.client.post(
            "/crear_subasta.html",
            data=self.auction_form(self.csrf_token()),
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 302)
        with self.app.app_context():
            database = sqlite3.connect(self.app.config["DATABASE"])
            skin = database.execute(
                """
                SELECT s.name, s.weapon_type, s.weapon, s.rarity, s.float_value, s.image_path
                FROM skins s JOIN auctions a ON a.skin_id = s.id
                WHERE a.seller_id = ?
                """,
                (1,),
            ).fetchone()
            database.close()
        self.assertEqual(skin[:5], ("Dragon Lore", "Rifles", "AWP", "Covert", 0.07321))
        self.assertTrue(skin[5].startswith("uploads/"))

        image = self.client.get(f"/{skin[5]}")
        self.assertEqual(image.status_code, 200)
        self.assertEqual(image.data[:8], b"\x89PNG\r\n\x1a\n")
        image.close()
        listing = self.client.get("/dashboard.html?weapon=AWP")
        self.assertIn(b"Dragon Lore", listing.data)
        self.assertIn(b"0.07321", listing.data)

    def test_rejects_non_image_upload_without_creating_auction(self):
        self.register()
        response = self.client.post(
            "/crear_subasta.html",
            data=self.auction_form(
                self.csrf_token(),
                photo=(BytesIO(b"not an image"), "not-image.png"),
            ),
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("no parece ser una imagen válida", response.get_data(as_text=True))
        with self.app.app_context():
            database = sqlite3.connect(self.app.config["DATABASE"])
            custom_auctions = database.execute(
                "SELECT COUNT(*) FROM auctions WHERE seller_id = ?", (1,)
            ).fetchone()[0]
            database.close()
        self.assertEqual(custom_auctions, 0)

    def test_create_auction_rejects_float_outside_valid_range(self):
        self.register()
        response = self.client.post(
            "/crear_subasta.html",
            data=self.auction_form(
                self.csrf_token(),
                float_value="1.1",
                photo=(BytesIO(b""), ""),
            ),
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("float debe estar entre 0 y 1", response.get_data(as_text=True))
        with self.app.app_context():
            database = sqlite3.connect(self.app.config["DATABASE"])
            count = database.execute(
                "SELECT COUNT(*) FROM auctions WHERE seller_id = ?", (1,)
            ).fetchone()[0]
            database.close()
        self.assertEqual(count, 0)

    def test_create_auction_rejects_image_over_configured_limit(self):
        self.register()
        self.app.config["MAX_IMAGE_SIZE"] = 8
        response = self.client.post(
            "/crear_subasta.html",
            data=self.auction_form(
                self.csrf_token(),
                photo=(BytesIO(b"x" * 9), "large.png"),
            ),
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("no puede superar los 5 MB", response.get_data(as_text=True))
        with self.app.app_context():
            database = sqlite3.connect(self.app.config["DATABASE"])
            count = database.execute(
                "SELECT COUNT(*) FROM auctions WHERE seller_id = ?", (1,)
            ).fetchone()[0]
            database.close()
        self.assertEqual(count, 0)


if __name__ == "__main__":
    unittest.main()
