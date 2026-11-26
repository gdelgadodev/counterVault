import os
import re
import secrets
import sqlite3
from datetime import datetime, timedelta
from functools import wraps
from math import isfinite
from pathlib import Path

from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for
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
        return {"csrf_token": lambda: session.setdefault("_csrf_token", secrets.token_hex(32))}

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
        params = [datetime.now().isoformat(timespec="seconds")]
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
            ("price_min", "a.price"),
            ("price_max", "a.price"),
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
                   s.image_path, s.float_value, u.username AS seller_name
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
        auctions = get_db().execute(
            """
            SELECT a.id AS auction_id, a.price, a.ends_at, a.status,
                   s.name, s.weapon_type, s.weapon, s.rarity, s.image_path, s.float_value
            FROM auctions a
            JOIN skins s ON s.id = a.skin_id
            WHERE a.seller_id = ?
            ORDER BY a.created_at DESC
            """,
            (session["user_id"],),
        ).fetchall()
        return render_template("inventory_flask.html", auctions=auctions)

    def parse_auction_form():
        skin_id = request.form.get("skin_id", "").strip()
        try:
            skin_id = int(skin_id)
            price = float(request.form.get("price", ""))
            duration_hours = int(request.form.get("duration_hours", ""))
        except ValueError:
            raise ValueError("Elegí una skin, un precio válido y una duración.") from None
        if not isfinite(price) or not 0 < price <= 1_000_000_000:
            raise ValueError("El precio debe ser mayor que 0 y no superar 1.000.000.000.")
        if duration_hours not in (1, 6, 12, 24, 72, 168):
            raise ValueError("La duración seleccionada no es válida.")
        skin = get_db().execute("SELECT id FROM skins WHERE id = ?", (skin_id,)).fetchone()
        if skin is None:
            raise ValueError("La skin seleccionada no existe en el catálogo de demo.")
        return skin_id, price, duration_hours

    @app.route("/crear_subasta.html", methods=["GET", "POST"])
    @login_required
    def crear_subasta():
        database = get_db()
        if request.method == "POST":
            try:
                skin_id, price, duration_hours = parse_auction_form()
            except ValueError as error:
                flash(str(error), "error")
            else:
                now = datetime.now()
                database.execute(
                    """
                    INSERT INTO auctions (skin_id, seller_id, price, ends_at, status, created_at)
                    VALUES (?, ?, ?, ?, 'Activa', ?)
                    """,
                    (
                        skin_id,
                        session["user_id"],
                        price,
                        (now + timedelta(hours=duration_hours)).isoformat(timespec="seconds"),
                        now.isoformat(timespec="seconds"),
                    ),
                )
                database.commit()
                flash("Subasta creada.", "success")
                return redirect(url_for("inventory"))
        skins = database.execute("SELECT * FROM skins ORDER BY weapon_type, weapon, name").fetchall()
        return render_template("auction_form.html", skins=skins, auction=None)

    @app.route("/subastas/<int:auction_id>/editar", methods=["GET", "POST"])
    @login_required
    def editar_subasta(auction_id):
        database = get_db()
        auction = database.execute(
            """
            SELECT a.*, s.name AS skin_name
            FROM auctions a JOIN skins s ON s.id = a.skin_id
            WHERE a.id = ? AND a.seller_id = ? AND a.status = 'Activa'
            """,
            (auction_id, session["user_id"]),
        ).fetchone()
        if auction is None:
            abort(404)
        if request.method == "POST":
            try:
                skin_id, price, duration_hours = parse_auction_form()
            except ValueError as error:
                flash(str(error), "error")
            else:
                ends_at = (
                    datetime.now() + timedelta(hours=duration_hours)
                ).isoformat(timespec="seconds")
                database.execute(
                    "UPDATE auctions SET skin_id = ?, price = ?, ends_at = ? WHERE id = ? AND seller_id = ?",
                    (skin_id, price, ends_at, auction_id, session["user_id"]),
                )
                database.commit()
                flash("Subasta actualizada.", "success")
                return redirect(url_for("inventory"))
        skins = database.execute("SELECT * FROM skins ORDER BY weapon_type, weapon, name").fetchall()
        return render_template("auction_form.html", skins=skins, auction=auction)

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
