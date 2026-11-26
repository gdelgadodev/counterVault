import os
import re
import secrets
import sqlite3
import uuid
import warnings
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
from functools import wraps
from math import isfinite
from io import BytesIO
from pathlib import Path

from flask import Flask, abort, flash, g, redirect, render_template, request, send_from_directory, session, url_for
from PIL import Image, UnidentifiedImageError
from werkzeug.security import check_password_hash, generate_password_hash


ROOT = Path(__file__).resolve().parent
PRIVATE_PAGES = {
    "ofertar.html",
    "deposito_dinero.html",
    "pago_exitoso.html",
}
WEAR_LEVELS = {
    "Factory New": (0.0, 0.07),
    "Minimal Wear": (0.07, 0.15),
    "Field-Tested": (0.15, 0.38),
    "Well-Worn": (0.38, 0.45),
    "Battle-Scarred": (0.45, 1.0),
}
WEAPON_TYPES = (
    "Rifles",
    "Knives",
    "Gloves",
    "Submachine Guns",
    "Pistols",
    "Agents",
    "Shotguns",
    "Machine Guns",
    "Other",
)
RARITIES = (
    "Consumer-Grade",
    "Industrial-Grade",
    "Mil-Spec",
    "Restricted",
    "Classified",
    "Covert",
    "Contraband",
    "Other",
)
IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
SKINS = (
    ("AWP Asiimov", "Rifles", "AWP", "Covert", "images/Skins CS2/Rifles/AWP/awpasiimov.png", 0.22),
    ("AK-47 Fire Serpent", "Rifles", "AK-47", "Covert", "images/Skins CS2/Rifles/AK-47/AK47 fire serpent.png", 0.31),
    ("M4A4 Howl", "Rifles", "M4A4", "Contraband", "images/Skins CS2/Rifles/M4A4/M4A4 howl.png", 0.04),
    ("Butterfly Knife Marble Fade", "Knives", "Butterfly Knife", "Covert", "images/Skins CS2/Knives/BUTTERFLY/BUTTERFLY marble fade.png", 0.03),
    ("USP-S Kill Confirmed", "Pistols", "USP-S", "Covert", "images/Skins CS2/Pistols/USP-S/USP kill confirmed.png", 0.18),
    ("M9 Bayonet Gamma Doppler", "Knives", "M9 Bayonet", "Covert", "images/Skins CS2/Knives/M9 BAYONET/M9 gamma doppler.png", 0.06),
    ("M4A1-S Knight", "Rifles", "M4A1-S", "Classified", "images/Skins CS2/Rifles/M4A1-S/M4A1-S knight.png", 0.02),
    ("MAC-10 Stalker", "Submachine Guns", "MAC-10", "Covert", "images/Skins CS2/Submachine Guns/MAC-10/MAC 10 stalker.png", 0.11),
    ("Bayonet Fade", "Knives", "Bayonet", "Covert", "images/Skins CS2/Knives/BAYONET/Bayonet Fade.png", 0.01),
    ("Daggers Gamma Doppler Emerald", "Knives", "Shadow Daggers", "Covert", "images/Skins CS2/Knives/DAGGERS/DAGGERS gamma doppler emerald.png", 0.08),
    ("Karambit Lore", "Knives", "Karambit", "Covert", "images/Skins CS2/Knives/KARAMBIT/Karambit Lore.png", 0.25),
    ("CZ75-Auto Chalice", "Pistols", "CZ75-Auto", "Classified", "images/Skins CS2/Pistols/CZ75-AUTO/CZ75 AUTO chalice.png", 0.07),
    ("Galil AR Eco", "Rifles", "Galil AR", "Classified", "images/Skins CS2/Rifles/GALIL-AR/Galil eco.png", 0.16),
    ("SG 553 Integrale", "Rifles", "SG 553", "Covert", "images/Skins CS2/Rifles/SG/SG integrale.png", 0.39),
)


def create_app(test_config=None):
    app = Flask(__name__, static_folder="static", static_url_path="")
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("FLASK_SECRET_KEY", "solo-para-demo-local-cambiar"),
        DATABASE=str(ROOT / "countervault_demo.sqlite3"),
        UPLOAD_FOLDER=str(ROOT / "uploads"),
        MAX_CONTENT_LENGTH=6 * 1024 * 1024,
        MAX_IMAGE_SIZE=5 * 1024 * 1024,
    )
    if test_config:
        app.config.update(test_config)

    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
        return g.db

    def init_db():
        database = get_db()
        database.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL
            )
            """
        )
        database.execute(
            """
            CREATE TABLE IF NOT EXISTS skins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                weapon_type TEXT NOT NULL,
                weapon TEXT NOT NULL,
                rarity TEXT NOT NULL,
                image_path TEXT NOT NULL,
                float_value REAL NOT NULL CHECK (float_value >= 0 AND float_value <= 1)
            )
            """
        )
        database.execute(
            """
            CREATE TABLE IF NOT EXISTS auctions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                skin_id INTEGER NOT NULL REFERENCES skins(id),
                seller_id INTEGER REFERENCES users(id),
                price REAL NOT NULL CHECK (price > 0),
                ends_at TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Activa'
                    CHECK (status IN ('Activa', 'Cancelada', 'Finalizada')),
                created_at TEXT NOT NULL
            )
            """
        )
        database.execute(
            """
            CREATE TABLE IF NOT EXISTS bids (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                auction_id INTEGER NOT NULL REFERENCES auctions(id),
                bidder_id INTEGER NOT NULL REFERENCES users(id),
                amount REAL NOT NULL CHECK (amount > 0),
                created_at TEXT NOT NULL
            )
            """
        )
        skin_count = database.execute("SELECT COUNT(*) FROM skins").fetchone()[0]
        if skin_count == 0:
            database.executemany(
                """
                INSERT INTO skins (name, weapon_type, weapon, rarity, image_path, float_value)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                SKINS,
            )
        auction_count = database.execute("SELECT COUNT(*) FROM auctions").fetchone()[0]
        if auction_count == 0:
            sample_prices = (45, 800, 12500, 2390, 130, 190, 100, 20)
            now = datetime.now()
            database.executemany(
                """
                INSERT INTO auctions (skin_id, seller_id, price, ends_at, status, created_at)
                VALUES (?, NULL, ?, ?, 'Activa', ?)
                """,
                [
                    (
                        index,
                        price,
                        (now + timedelta(days=index + 1)).isoformat(timespec="seconds"),
                        now.isoformat(timespec="seconds"),
                    )
                    for index, price in enumerate(sample_prices, start=1)
                ],
            )
        database.commit()

    @app.teardown_appcontext
    def close_db(_error=None):
        database = g.pop("db", None)
        if database is not None:
            database.close()

    @app.context_processor
    def csrf_context():
        def image_url(image_path):
            if image_path.startswith("uploads/"):
                return url_for("uploaded_image", filename=image_path.removeprefix("uploads/"))
            return url_for("static", filename=image_path)

        return {
            "csrf_token": lambda: session.setdefault("_csrf_token", secrets.token_hex(32)),
            "image_url": image_url,
        }

    @app.before_request
    def validate_csrf_token():
        if request.method == "POST":
            submitted = request.form.get("_csrf_token", "")
            expected = session.get("_csrf_token", "")
            if not expected or not secrets.compare_digest(submitted, expected):
                abort(400, description="Token de formulario inválido. Recargá la página e intentá de nuevo.")

    with app.app_context():
        init_db()

    def login_required(view):
        @wraps(view)
        def wrapped_view(**kwargs):
            if "user_id" not in session:
                flash("Iniciá sesión para entrar a esa página.", "error")
                return redirect(url_for("login"))
            return view(**kwargs)

        return wrapped_view

    @app.get("/")
    @app.route("/login.html", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            user = get_db().execute(
                "SELECT id, username, password_hash FROM users WHERE email = ?",
                (email,),
            ).fetchone()
            if user is None or not check_password_hash(user["password_hash"], password):
                flash("Correo o contraseña incorrectos.", "error")
            else:
                session.clear()
                session["user_id"] = user["id"]
                session["username"] = user["username"]
                return redirect(url_for("dashboard"))
        return render_template("login.html")

    @app.route("/register.html", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            password_confirm = request.form.get("password_confirm", "")

            if not re.fullmatch(r"[A-Za-z0-9_.-]{3,30}", username):
                flash("El usuario debe tener 3-30 caracteres (letras, números, punto, guion o _).", "error")
            elif len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
                flash("Ingresá un correo electrónico válido.", "error")
            elif len(password) < 8:
                flash("La contraseña debe tener al menos 8 caracteres.", "error")
            elif password != password_confirm:
                flash("Las contraseñas no coinciden.", "error")
            else:
                try:
                    database = get_db()
                    database.execute(
                        "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                        (username, email, generate_password_hash(password)),
                    )
                    database.commit()
                except sqlite3.IntegrityError:
                    flash("Ese usuario o correo ya está registrado.", "error")
                else:
                    user = database.execute(
                        "SELECT id, username FROM users WHERE email = ?", (email,)
                    ).fetchone()
                    session.clear()
                    session["user_id"] = user["id"]
                    session["username"] = user["username"]
                    return redirect(url_for("dashboard"))
        return render_template("register.html")

    @app.get("/logout")
    def logout():
        session.clear()
        flash("Sesión cerrada.", "success")
        return redirect(url_for("login"))

    @app.get("/uploads/<filename>")
    @login_required
    def uploaded_image(filename):
        image_path = f"uploads/{filename}"
        exists = get_db().execute(
            "SELECT 1 FROM skins WHERE image_path = ?",
            (image_path,),
        ).fetchone()
        if exists is None:
            abort(404)
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    def get_filters():
        filters = {
            "weapon_type": request.args.get("weapon_type", "").strip(),
            "weapon": request.args.get("weapon", "").strip(),
            "wear": request.args.get("wear", "").strip(),
            "rarity": request.args.get("rarity", "").strip(),
            "price_min": request.args.get("price_min", "").strip(),
            "price_max": request.args.get("price_max", "").strip(),
            "float_min": request.args.get("float_min", "").strip(),
            "float_max": request.args.get("float_max", "").strip(),
        }
        conditions = ["a.status = 'Activa'", "a.ends_at > ?"]
        params = [session["user_id"], datetime.now().isoformat(timespec="seconds")]
        categories = {
            row["weapon_type"]
            for row in get_db().execute("SELECT DISTINCT weapon_type FROM skins")
        }
        weapons = {
            row["weapon"]
            for row in get_db().execute("SELECT DISTINCT weapon FROM skins")
        }
        rarities = {
            row["rarity"]
            for row in get_db().execute("SELECT DISTINCT rarity FROM skins")
        }
        if filters["weapon_type"]:
            if filters["weapon_type"] not in categories:
                flash("El tipo de arma seleccionado no es válido.", "error")
                filters["weapon_type"] = ""
            else:
                conditions.append("s.weapon_type = ?")
                params.append(filters["weapon_type"])
        if filters["weapon"]:
            if filters["weapon"] not in weapons:
                flash("El arma seleccionada no es válida.", "error")
                filters["weapon"] = ""
            else:
                conditions.append("s.weapon = ?")
                params.append(filters["weapon"])
        if filters["wear"]:
            wear_range = WEAR_LEVELS.get(filters["wear"])
            if wear_range is None:
                flash("El estado de desgaste seleccionado no es válido.", "error")
                filters["wear"] = ""
            else:
                lower, upper = wear_range
                comparison = "<=" if filters["wear"] == "Battle-Scarred" else "<"
                conditions.append(f"s.float_value >= ? AND s.float_value {comparison} ?")
                params.extend((lower, upper))
        if filters["rarity"]:
            if filters["rarity"] not in rarities:
                flash("La rareza seleccionada no es válida.", "error")
                filters["rarity"] = ""
            else:
                conditions.append("s.rarity = ?")
                params.append(filters["rarity"])

        numeric_filters = {}
        for key, minimum, maximum in (
            ("price_min", 0, 1_000_000_000),
            ("price_max", 0, 1_000_000_000),
            ("float_min", 0, 1),
            ("float_max", 0, 1),
        ):
            if not filters[key]:
                continue
            try:
                value = float(filters[key])
            except ValueError:
                value = float("nan")
            if not isfinite(value) or not minimum <= value <= maximum:
                flash(f"El valor de {key.replace('_', ' ')} no es válido.", "error")
                filters[key] = ""
                continue
            numeric_filters[key] = value
        for lower_key, upper_key, label in (
            ("price_min", "price_max", "precio"),
            ("float_min", "float_max", "float"),
        ):
            if (
                lower_key in numeric_filters
                and upper_key in numeric_filters
                and numeric_filters[lower_key] > numeric_filters[upper_key]
            ):
                filters[lower_key] = ""
                filters[upper_key] = ""
                numeric_filters.pop(lower_key)
                numeric_filters.pop(upper_key)
                flash(f"El {label} mínimo no puede superar al máximo.", "error")
        for key, column in (
            ("price_min", "COALESCE((SELECT MAX(b.amount) FROM bids b WHERE b.auction_id = a.id), a.price)"),
            ("price_max", "COALESCE((SELECT MAX(b.amount) FROM bids b WHERE b.auction_id = a.id), a.price)"),
            ("float_min", "s.float_value"),
            ("float_max", "s.float_value"),
        ):
            if key in numeric_filters:
                operator = ">=" if key.endswith("min") else "<="
                conditions.append(f"{column} {operator} ?")
                params.append(numeric_filters[key])
        sql = """
            SELECT a.id AS auction_id, a.price, a.ends_at, a.seller_id,
                   s.id AS skin_id, s.name, s.weapon_type, s.weapon, s.rarity,
                   s.image_path, s.float_value, u.username AS seller_name,
                   COALESCE(
                       (SELECT MAX(b.amount) FROM bids b WHERE b.auction_id = a.id),
                       a.price
                   ) AS current_price,
                   (
                       SELECT b.bidder_id FROM bids b
                       WHERE b.auction_id = a.id
                       ORDER BY b.amount DESC, b.created_at DESC, b.id DESC LIMIT 1
                   ) AS highest_bidder_id,
                   (
                       SELECT MAX(b.amount) FROM bids b
                       WHERE b.auction_id = a.id AND b.bidder_id = ?
                   ) AS my_bid
            FROM auctions a
            JOIN skins s ON s.id = a.skin_id
            LEFT JOIN users u ON u.id = a.seller_id
            WHERE """ + " AND ".join(conditions) + " ORDER BY a.ends_at"
        auctions = get_db().execute(sql, params).fetchall()
        return auctions, filters

    @app.get("/dashboard.html")
    @login_required
    def dashboard():
        auctions, filters = get_filters()
        options = get_db().execute(
            "SELECT DISTINCT weapon_type, weapon, rarity FROM skins ORDER BY weapon_type, weapon"
        ).fetchall()
        return render_template(
            "dashboard_flask.html",
            auctions=auctions,
            filters=filters,
            weapon_types=sorted({option["weapon_type"] for option in options}),
            weapons=sorted({option["weapon"] for option in options}),
            rarities=sorted({option["rarity"] for option in options}),
            wear_levels=WEAR_LEVELS,
        )

    @app.get("/inventory.html")
    @login_required
    def inventory():
        database = get_db()
        auctions = database.execute(
            """
            SELECT a.id AS auction_id, a.price, a.ends_at, a.status,
                   s.name, s.weapon_type, s.weapon, s.rarity, s.image_path, s.float_value
                   , COALESCE(
                       (SELECT MAX(b.amount) FROM bids b WHERE b.auction_id = a.id),
                       a.price
                   ) AS current_price,
                   (
                       SELECT b.bidder_id FROM bids b
                       WHERE b.auction_id = a.id
                       ORDER BY b.amount DESC, b.created_at DESC, b.id DESC LIMIT 1
                   ) AS highest_bidder_id,
                   (
                       SELECT MAX(b.amount) FROM bids b
                       WHERE b.auction_id = a.id AND b.bidder_id = ?
                   ) AS my_bid
            FROM auctions a
            JOIN skins s ON s.id = a.skin_id
            WHERE a.seller_id = ?
            ORDER BY a.created_at DESC
            """,
            (session["user_id"], session["user_id"]),
        ).fetchall()
        promoted_auctions = database.execute(
            """
            SELECT a.id AS auction_id, a.price, a.ends_at,
                   s.name, s.weapon_type, s.weapon, s.rarity, s.image_path, s.float_value,
                   u.username AS seller_name,
                   COALESCE(
                       (SELECT MAX(b.amount) FROM bids b WHERE b.auction_id = a.id),
                       a.price
                   ) AS current_price,
                   (
                       SELECT b.bidder_id FROM bids b
                       WHERE b.auction_id = a.id
                       ORDER BY b.amount DESC, b.created_at DESC, b.id DESC LIMIT 1
                   ) AS highest_bidder_id,
                   (
                       SELECT MAX(b.amount) FROM bids b
                       WHERE b.auction_id = a.id AND b.bidder_id = ?
                   ) AS my_bid
            FROM auctions a
            JOIN skins s ON s.id = a.skin_id
            LEFT JOIN users u ON u.id = a.seller_id
            WHERE a.status = 'Activa'
              AND a.ends_at > ?
              AND (a.seller_id IS NULL OR a.seller_id != ?)
              AND EXISTS (
                  SELECT 1 FROM bids b
                  WHERE b.auction_id = a.id AND b.bidder_id = ?
              )
            ORDER BY a.created_at DESC, a.id DESC
            """,
            (
                session["user_id"],
                datetime.now().isoformat(timespec="seconds"),
                session["user_id"],
                session["user_id"],
            ),
        ).fetchall()
        return render_template(
            "inventory_flask.html",
            auctions=auctions,
            promoted_auctions=promoted_auctions,
        )

    def parse_auction_form(current_image_path=None):
        name = request.form.get("skin_name", "").strip()
        weapon_type = request.form.get("weapon_type", "").strip()
        weapon = request.form.get("weapon", "").strip()
        rarity = request.form.get("rarity", "").strip()
        try:
            price = float(request.form.get("price", ""))
            float_value = float(request.form.get("float_value", ""))
            duration_hours = int(request.form.get("duration_hours", ""))
        except ValueError:
            raise ValueError("Ingresá un float, precio y duración válidos.") from None
        if not name or len(name) > 120:
            raise ValueError("El nombre de la skin es obligatorio y no puede superar 120 caracteres.")
        if not weapon_type or len(weapon_type) > 60:
            raise ValueError("El tipo de arma es obligatorio y no puede superar 60 caracteres.")
        if not weapon or len(weapon) > 80:
            raise ValueError("El nombre del arma es obligatorio y no puede superar 80 caracteres.")
        if not rarity or len(rarity) > 60:
            raise ValueError("La rareza es obligatoria y no puede superar 60 caracteres.")
        if not isfinite(float_value) or not 0 <= float_value <= 1:
            raise ValueError("El float debe estar entre 0 y 1.")
        if not isfinite(price) or not 0 < price <= 1_000_000_000:
            raise ValueError("El precio debe ser mayor que 0 y no superar 1.000.000.000.")
        if duration_hours not in (1, 6, 12, 24, 72, 168):
            raise ValueError("La duración seleccionada no es válida.")
        photo = request.files.get("photo")
        if photo is None or not photo.filename:
            if current_image_path is None:
                raise ValueError("Elegí una imagen para la skin.")
            image_path = current_image_path
            saved_path = None
        else:
            extension = Path(photo.filename).suffix.lower().lstrip(".")
            if extension not in IMAGE_EXTENSIONS:
                raise ValueError("La imagen debe ser PNG, JPG, GIF o WEBP.")
            content = photo.stream.read(app.config["MAX_IMAGE_SIZE"] + 1)
            if len(content) > app.config["MAX_IMAGE_SIZE"]:
                raise ValueError("La imagen no puede superar los 5 MB.")
            if not valid_image_content(extension, content):
                raise ValueError("El archivo no parece ser una imagen válida del tipo elegido.")
            filename = f"{uuid.uuid4().hex}.{extension}"
            upload_folder = Path(app.config["UPLOAD_FOLDER"])
            upload_folder.mkdir(parents=True, exist_ok=True)
            saved_path = upload_folder / filename
            saved_path.write_bytes(content)
            image_path = f"uploads/{filename}"
        return {
            "name": name,
            "weapon_type": weapon_type,
            "weapon": weapon,
            "rarity": rarity,
            "float_value": float_value,
            "image_path": image_path,
            "saved_path": saved_path,
            "price": price,
            "duration_hours": duration_hours,
        }

    def valid_image_content(extension, content):
        expected_format = {
            "png": "PNG",
            "jpg": "JPEG",
            "jpeg": "JPEG",
            "gif": "GIF",
            "webp": "WEBP",
        }[extension]
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                with Image.open(BytesIO(content)) as image:
                    if image.format != expected_format or image.width * image.height > 20_000_000:
                        return False
                    image.verify()
        except (
            Image.DecompressionBombError,
            Image.DecompressionBombWarning,
            OSError,
            UnidentifiedImageError,
            ValueError,
        ):
            return False
        return True

    def store_skin_and_auction(database, values, auction_id=None):
        now = datetime.now()
        try:
            with database:
                cursor = database.execute(
                    """
                    INSERT INTO skins (name, weapon_type, weapon, rarity, image_path, float_value)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        values["name"],
                        values["weapon_type"],
                        values["weapon"],
                        values["rarity"],
                        values["image_path"],
                        values["float_value"],
                    ),
                )
                skin_id = cursor.lastrowid
                ends_at = (
                    now + timedelta(hours=values["duration_hours"])
                ).isoformat(timespec="seconds")
                if auction_id is None:
                    database.execute(
                        """
                        INSERT INTO auctions (skin_id, seller_id, price, ends_at, status, created_at)
                        VALUES (?, ?, ?, ?, 'Activa', ?)
                        """,
                        (skin_id, session["user_id"], values["price"], ends_at, now.isoformat(timespec="seconds")),
                    )
                else:
                    database.execute(
                        """
                        UPDATE auctions SET skin_id = ?, price = ?, ends_at = ?
                        WHERE id = ? AND seller_id = ? AND status = 'Activa'
                        """,
                        (skin_id, values["price"], ends_at, auction_id, session["user_id"]),
                    )
        except Exception:
            if values["saved_path"] is not None:
                values["saved_path"].unlink(missing_ok=True)
            raise

        if auction_id is not None:
            old_skin_id = values.get("old_skin_id")
            old_skin = database.execute(
                "SELECT image_path FROM skins WHERE id = ?",
                (old_skin_id,),
            ).fetchone()
            references = database.execute(
                "SELECT 1 FROM auctions WHERE skin_id = ?",
                (old_skin_id,),
            ).fetchone()
            if old_skin is not None and references is None:
                database.execute("DELETE FROM skins WHERE id = ?", (old_skin_id,))
                database.commit()
            old_path = values.get("old_image_path")
            if old_path and old_path.startswith("uploads/"):
                still_used = database.execute(
                    "SELECT 1 FROM skins WHERE image_path = ?",
                    (old_path,),
                ).fetchone()
                if still_used is None:
                    (Path(app.config["UPLOAD_FOLDER"]) / old_path.removeprefix("uploads/")).unlink(
                        missing_ok=True
                    )

    @app.route("/crear_subasta.html", methods=["GET", "POST"])
    @login_required
    def crear_subasta():
        database = get_db()
        if request.method == "POST":
            values = None
            try:
                values = parse_auction_form()
            except ValueError as error:
                flash(str(error), "error")
            else:
                store_skin_and_auction(database, values)
                flash("Subasta creada.", "success")
                return redirect(url_for("inventory"))
            return render_template(
                "auction_form.html",
                auction=None,
                form=request.form,
                weapon_types=WEAPON_TYPES,
                rarities=RARITIES,
            )
        return render_template(
            "auction_form.html",
            auction=None,
            form={},
            weapon_types=WEAPON_TYPES,
            rarities=RARITIES,
        )

    @app.post("/subastas/<int:auction_id>/pujar")
    @login_required
    def pujar(auction_id):
        database = get_db()
        try:
            offer = Decimal(request.form.get("amount", "").strip())
            if not offer.is_finite() or offer <= 0 or offer.as_tuple().exponent < -2:
                raise InvalidOperation
        except InvalidOperation:
            flash("Ingresá una oferta válida con hasta dos decimales.", "error")
            return redirect_to_bid_origin()

        try:
            database.execute("BEGIN IMMEDIATE")
            auction = database.execute(
                """
                SELECT a.seller_id, a.price, a.ends_at, a.status,
                       COALESCE(
                           (SELECT MAX(b.amount) FROM bids b WHERE b.auction_id = a.id),
                           a.price
                       ) AS current_price
                FROM auctions a WHERE a.id = ?
                """,
                (auction_id,),
            ).fetchone()
            if auction is None or auction["status"] != "Activa":
                database.rollback()
                abort(404)
            if auction["ends_at"] <= datetime.now().isoformat(timespec="seconds"):
                database.execute(
                    "UPDATE auctions SET status = 'Finalizada' WHERE id = ? AND status = 'Activa'",
                    (auction_id,),
                )
                database.commit()
                flash("Esta subasta ya finalizó.", "error")
                return redirect_to_bid_origin()
            if auction["seller_id"] == session["user_id"]:
                database.rollback()
                flash("No podés pujar en tu propia subasta.", "error")
                return redirect_to_bid_origin()

            minimum = Decimal(str(auction["current_price"])) + Decimal("1.00")
            if offer < minimum:
                database.rollback()
                flash(f"La oferta mínima ahora es ${minimum:.2f}.", "error")
                return redirect_to_bid_origin()
            if offer > Decimal("1000000000"):
                database.rollback()
                flash("La oferta no puede superar $1.000.000.000.", "error")
                return redirect_to_bid_origin()
            database.execute(
                "INSERT INTO bids (auction_id, bidder_id, amount, created_at) VALUES (?, ?, ?, ?)",
                (
                    auction_id,
                    session["user_id"],
                    float(offer),
                    datetime.now().isoformat(timespec="seconds"),
                ),
            )
            database.commit()
        except Exception:
            if database.in_transaction:
                database.rollback()
            raise

        flash(f"Tu oferta de ${offer:.2f} quedó registrada.", "success")
        return redirect_to_bid_origin()

    def redirect_to_bid_origin():
        origin = request.form.get("return_to")
        if origin == "inventory":
            return redirect(url_for("inventory"))
        return redirect(url_for("dashboard"))

    @app.route("/subastas/<int:auction_id>/editar", methods=["GET", "POST"])
    @login_required
    def editar_subasta(auction_id):
        database = get_db()
        auction = database.execute(
            """
            SELECT a.*, s.name AS skin_name, s.weapon_type, s.weapon, s.rarity,
                   s.image_path, s.float_value
            FROM auctions a JOIN skins s ON s.id = a.skin_id
            WHERE a.id = ? AND a.seller_id = ? AND a.status = 'Activa'
            """,
            (auction_id, session["user_id"]),
        ).fetchone()
        if auction is None:
            abort(404)
        if request.method == "POST":
            values = None
            try:
                values = parse_auction_form(auction["image_path"])
            except ValueError as error:
                flash(str(error), "error")
            else:
                values["old_image_path"] = auction["image_path"]
                values["old_skin_id"] = auction["skin_id"]
                store_skin_and_auction(database, values, auction_id)
                flash("Subasta actualizada.", "success")
                return redirect(url_for("inventory"))
            form = request.form
        else:
            form = dict(auction)
        return render_template(
            "auction_form.html",
            auction=auction,
            form=form,
            weapon_types=WEAPON_TYPES,
            rarities=RARITIES,
        )

    @app.post("/subastas/<int:auction_id>/cancelar")
    @login_required
    def cancelar_subasta(auction_id):
        result = get_db().execute(
            "UPDATE auctions SET status = 'Cancelada' WHERE id = ? AND seller_id = ? AND status = 'Activa'",
            (auction_id, session["user_id"]),
        )
        get_db().commit()
        if result.rowcount == 0:
            abort(404)
        flash("Subasta cancelada.", "success")
        return redirect(url_for("inventory"))

    @app.errorhandler(413)
    def request_too_large(_error):
        flash("La imagen no puede superar los 5 MB.", "error")
        return render_template(
            "auction_form.html",
            auction=None,
            form={},
            weapon_types=WEAPON_TYPES,
            rarities=RARITIES,
        ), 413

    def page_endpoint(filename):
        endpoint = filename.removesuffix(".html").replace("-", "_")

        def show_page():
            return render_template(filename)

        show_page.__name__ = endpoint
        app.add_url_rule(
            f"/{filename}",
            endpoint=endpoint,
            view_func=login_required(show_page) if filename in PRIVATE_PAGES else show_page,
        )

    for page in (
        "ofertar.html",
        "deposito_dinero.html",
        "pago_exitoso.html",
        "recover_password.html",
    ):
        page_endpoint(page)

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
