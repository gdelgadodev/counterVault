import os
import re
import sqlite3
from functools import wraps
from pathlib import Path

from flask import Flask, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash


ROOT = Path(__file__).resolve().parent
PRIVATE_PAGES = {
    "dashboard.html",
    "inventory.html",
    "crear_subasta.html",
    "ofertar.html",
    "deposito_dinero.html",
    "pago_exitoso.html",
}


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
        database.commit()

    @app.teardown_appcontext
    def close_db(_error=None):
        database = g.pop("db", None)
        if database is not None:
            database.close()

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
        "dashboard.html",
        "inventory.html",
        "crear_subasta.html",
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
