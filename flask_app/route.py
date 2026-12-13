# ROUTE: las rutas de Flask de CounterVault.
# Cada ruta: verifica la sesión, toma los datos con getRequest(), llama al
# controller y decide qué devolver (plantilla, redirección, HTML parcial o JSON).

import os

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

import controller
from appConfig import (
    CARPETA_UPLOADS,
    CLAVE_SECRETA,
    EXTENSIONES_IMAGEN,
    INTERVALO_PRECIOS_MS,
    MAX_TAMANIO_ARCHIVO,
)
from file_utils import uploadFile
from request_utils import getRequest

app = Flask(__name__)
app.config["SECRET_KEY"] = CLAVE_SECRETA
app.config["MAX_CONTENT_LENGTH"] = MAX_TAMANIO_ARCHIVO

RUTA_UPLOADS = os.path.join(app.root_path, "static", CARPETA_UPLOADS)


def usuario_conectado():
    conectado = False

    if "usuario_id" in session:
        conectado = True

    return conectado


def guardar_sesion(usuario):
    session["usuario_id"] = usuario["id"]
    session["nombre"] = usuario["nombreDeUsuario"]


@app.context_processor
def datos_encabezado():
    """Variables disponibles en todas las plantillas (el saldo del menú Perfil)."""
    texto = "$0.00"

    if usuario_conectado():
        texto = controller.saldo_texto(session["usuario_id"])

    datos = {"saldo_texto": texto, "intervalo_precios": INTERVALO_PRECIOS_MS}
    return datos


@app.errorhandler(413)
def archivo_demasiado_grande(error):
    # Solo se suben archivos desde Crear Subasta, que envía con fetch() y espera JSON.
    mensaje = "La imagen supera el máximo de 10 MB."
    respuesta = jsonify({"exito": False, "mensaje": mensaje, "errores": {"foto": mensaje}}), 413
    return respuesta


# ---------------------------------------------------------------------------
# Sesión: login, registro, recuperar contraseña y logout
# ---------------------------------------------------------------------------

@app.route("/")
def inicio():
    respuesta = redirect(url_for("login"))

    if usuario_conectado():
        respuesta = redirect(url_for("dashboard"))

    return respuesta


@app.route("/login", methods=["GET", "POST"])
def login():
    datos = {}
    error = ""
    respuesta = None

    if request.method == "POST":
        datos = getRequest()
        usuario, error = controller.iniciar_sesion(datos)

        if usuario is not None:
            guardar_sesion(usuario)
            respuesta = redirect(url_for("dashboard"))

    if respuesta is None:
        respuesta = render_template("login.html", datos=datos, error=error)

    return respuesta


@app.route("/registro", methods=["GET", "POST"])
def registro():
    datos = {}
    errores = {}
    respuesta = None

    if request.method == "POST":
        datos = getRequest()
        usuario, errores = controller.registrar_usuario(datos)

        if usuario is not None:
            guardar_sesion(usuario)
            respuesta = redirect(url_for("dashboard"))

    if respuesta is None:
        respuesta = render_template("register.html", datos=datos, errores=errores)

    return respuesta


@app.route("/usuarios/disponible")
def usuario_disponible():
    """fetch() desde register.html: ¿el usuario o mail ya existe? Responde JSON."""
    datos = getRequest()
    disponible = controller.dato_disponible(datos.get("campo", ""), datos.get("valor", "").strip())
    estado_http = 200

    if disponible is None:
        estado_http = 400

    respuesta = jsonify({"disponible": disponible}), estado_http
    return respuesta


@app.route("/recuperar_password")
def recuperar_password():
    respuesta = render_template("recover_password.html")
    return respuesta


@app.route("/logout")
def logout():
    session.clear()
    respuesta = redirect(url_for("login"))
    return respuesta


# ---------------------------------------------------------------------------
# Páginas con subastas
# ---------------------------------------------------------------------------

@app.route("/dashboard")
def dashboard():
    respuesta = None

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    else:
        subastas = controller.subastas_dashboard(session["usuario_id"], {})

        if subastas is None:
            respuesta = "No se pudieron consultar las subastas.", 500
        else:
            respuesta = render_template("dashboard.html", subastas=subastas,
                                        precio_maximo=controller.precio_maximo_slider())

    return respuesta


@app.route("/inventario")
def inventario():
    respuesta = None

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    else:
        promovidas = controller.subastas_promovidas(session["usuario_id"], {})
        mis_subastas = controller.mis_subastas(session["usuario_id"], {})

        if promovidas is None or mis_subastas is None:
            respuesta = "No se pudieron consultar las subastas.", 500
        else:
            respuesta = render_template("inventory.html", promovidas=promovidas,
                                        mis_subastas=mis_subastas,
                                        precio_maximo=controller.precio_maximo_slider())

    return respuesta


@app.route("/subastas/filtrar")
def filtrar_subastas():
    """fetch() desde el sidebar de Filtros. Responde HTML parcial (Jinja)."""
    datos = getRequest()
    filtros = controller.obtener_filtros(datos)
    respuesta = None

    if not usuario_conectado():
        respuesta = "<p>La sesión finalizó. Iniciá sesión nuevamente.</p>", 401
    elif datos.get("vista", "") == "inventario":
        promovidas = controller.subastas_promovidas(session["usuario_id"], filtros)
        mis_subastas = controller.mis_subastas(session["usuario_id"], filtros)

        if promovidas is None or mis_subastas is None:
            respuesta = "<p>No se pudieron consultar las subastas.</p>", 500
        else:
            respuesta = render_template("_showroom_inventario.html", promovidas=promovidas,
                                        mis_subastas=mis_subastas)
    else:
        subastas = controller.subastas_dashboard(session["usuario_id"], filtros)

        if subastas is None:
            respuesta = "<p>No se pudieron consultar las subastas.</p>", 500
        else:
            respuesta = render_template("_tarjetas_dashboard.html", subastas=subastas)

    return respuesta


@app.route("/subastas/precios")
def consultar_precios():
    """fetch() cada pocos segundos (precio en vivo). Responde JSON."""
    datos = getRequest()
    respuesta = None

    if not usuario_conectado():
        respuesta = jsonify({"precios": []}), 401
    else:
        precios = controller.precios_actuales(datos.get("ids", ""))

        if precios is None:
            respuesta = jsonify({"precios": []}), 500
        else:
            respuesta = jsonify({"precios": precios})

    return respuesta


@app.route("/subastas/<int:id>/ofertar", methods=["POST"])
def ofertar_subasta(id):
    """fetch() desde los modales de oferta. Responde JSON."""
    datos = getRequest()
    estado_http = 200
    subasta = None
    saldo_nuevo = ""

    if not usuario_conectado():
        exito = False
        mensaje = "La sesión finalizó. Iniciá sesión nuevamente."
        estado_http = 401
    else:
        exito, mensaje = controller.ofertar(session["usuario_id"], id, datos.get("oferta", ""))
        subasta = controller.obtener_subasta(id)
        saldo_nuevo = controller.saldo_texto(session["usuario_id"])

        if not exito:
            estado_http = 400

    resultado = {"exito": exito, "mensaje": mensaje}

    if saldo_nuevo != "":
        # Saldo después de ofertar, para actualizar el encabezado sin recargar.
        resultado["saldo_texto"] = saldo_nuevo

    if subasta is not None:
        resultado["precio_texto"] = subasta["precio_texto"]
        resultado["oferta_minima"] = subasta["oferta_minima"]
        resultado["oferta_minima_texto"] = subasta["oferta_minima_texto"]

    respuesta = jsonify(resultado), estado_http
    return respuesta


@app.route("/subastas/<int:id>/cancelar", methods=["POST"])
def cancelar(id):
    """fetch() desde el "Sí" de Cancelar Subasta. Responde JSON."""
    estado_http = 200

    if not usuario_conectado():
        exito = False
        mensaje = "La sesión finalizó. Iniciá sesión nuevamente."
        estado_http = 401
    else:
        exito, mensaje = controller.cancelar_subasta(session["usuario_id"], id)

        if not exito:
            estado_http = 400

    respuesta = jsonify({"exito": exito, "mensaje": mensaje}), estado_http
    return respuesta


@app.route("/subastas/<int:id>")
def pagina_ofertar(id):
    """La página ofertar.html original, con los datos de una subasta."""
    respuesta = None

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    else:
        subasta = controller.obtener_subasta(id)

        if subasta is None:
            respuesta = "La subasta no existe.", 404
        else:
            respuesta = render_template("ofertar.html", subasta=subasta)

    return respuesta


@app.route("/crear_subasta")
def pagina_crear_subasta():
    respuesta = render_template("crear_subasta.html")

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))

    return respuesta


@app.route("/subastas/crear", methods=["POST"])
def guardar_subasta():
    """fetch() + FormData desde crear_subasta.html (incluye la imagen). Responde JSON."""
    datos = getRequest()
    errores = {}
    exito = False
    mensaje = ""
    estado_http = 200

    if not usuario_conectado():
        mensaje = "La sesión finalizó. Iniciá sesión nuevamente."
        estado_http = 401
    else:
        errores = controller.validar_subasta(datos)
        archivo = request.files.get("subirFotoSkin")

        if archivo is None or archivo.filename == "":
            errores["foto"] = "Elegí una imagen de la skin"

        if not errores:
            datos = uploadFile(datos, campo="subirFotoSkin", carpeta=RUTA_UPLOADS,
                               extensiones_permitidas=EXTENSIONES_IMAGEN)

            if "error_subirFotoSkin" in datos:
                errores["foto"] = datos["error_subirFotoSkin"]

        if not errores:
            exito, mensaje = controller.crear_subasta(session["usuario_id"], datos)

            if not exito:
                # Si no se pudo guardar, se borra la imagen que ya se había subido.
                os.remove(os.path.join(RUTA_UPLOADS, datos["subirFotoSkin"]))

        if not exito:
            estado_http = 400

    resultado = {"exito": exito, "mensaje": mensaje, "errores": errores,
                 "destino": url_for("dashboard")}
    respuesta = jsonify(resultado), estado_http
    return respuesta


# ---------------------------------------------------------------------------
# Depositar fondos
# ---------------------------------------------------------------------------

@app.route("/deposito", methods=["GET", "POST"])
def deposito():
    datos = {}
    errores = {}
    respuesta = None

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    elif request.method == "POST":
        datos = getRequest()
        errores = controller.depositar(session["usuario_id"], datos)

        if not errores:
            respuesta = redirect(url_for("pago_exitoso"))

    if respuesta is None:
        respuesta = render_template("deposito_dinero.html", datos=datos, errores=errores)

    return respuesta


@app.route("/pago_exitoso")
def pago_exitoso():
    respuesta = render_template("pago_exitoso.html")

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))

    return respuesta
