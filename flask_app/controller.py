# CONTROLLER: validaciones y reglas del negocio de CounterVault.
# Recibe los datos que llegan desde route.py, decide si son válidos, llama a
# model.py para leer o guardar, y prepara los datos que muestran las plantillas.

import re
from datetime import datetime, timedelta
from math import isfinite

import model
from appConfig import RENOVAR_SUBASTAS_VENCIDAS

# Los mismos valores que la tabla estado_arma: (estado, abreviatura, float mínimo, float máximo).
ESTADOS = [
    ("Factory New", "FN", 0.0, 0.07),
    ("Minimal Wear", "MW", 0.07, 0.15),
    ("Field-Tested", "FT", 0.15, 0.38),
    ("Well-Worn", "WW", 0.38, 0.45),
    ("Battle-Scarred", "BS", 0.45, 1.0),
]

# Los mismos valores que los enum de la tabla armas.
TIPOS_ARMA = ["Rifles", "Knives", "Gloves", "Submachine Guns", "Pistols",
              "Agents", "Shotguns", "Machine Guns"]
RAREZAS = ["Contraband", "Covert", "Classified", "Restricted", "Mil-Spec",
           "Industrial-Grade", "Consumer-Grade"]


# ===========================================================================
# Formato de los datos que se muestran en las páginas
# ===========================================================================

def formatear_precio(valor):
    """Escribe el precio como en el HTML original: $12.500 o $45,50."""
    texto = ""

    if valor == int(valor):
        texto = "{:,.0f}".format(valor)
    else:
        texto = "{:,.2f}".format(valor)

    # Formato argentino: punto para los miles y coma para los decimales.
    texto = texto.replace(",", "#").replace(".", ",").replace("#", ".")
    return "$" + texto


def formatear_saldo(valor):
    """Escribe el saldo como en el menú Perfil original: $135.53."""
    texto = "$" + "{:.2f}".format(valor)
    return texto


def formatear_numero_simple(valor):
    """46.0 -> '46'; 46.5 -> '46.50' (como el placeholder 'Oferta mínima: $46')."""
    texto = "{:.2f}".format(valor)

    if valor == int(valor):
        texto = str(int(valor))

    return texto


def formatear_tiempo(segundos):
    """Segundos -> 'hh:mm:ss', el mismo formato que countdowns.js."""
    horas = segundos // 3600
    minutos = (segundos % 3600) // 60
    resto = segundos % 60
    texto = "{:02d}:{:02d}:{:02d}".format(horas, minutos, resto)
    return texto


def abreviatura_estado(estado):
    abreviatura = ""

    for nombre, sigla, minimo, maximo in ESTADOS:
        if nombre == estado:
            abreviatura = sigla

    return abreviatura


def preparar_tarjeta(fila):
    """Agrega a una fila de model.py los textos que usan las plantillas."""
    tarjeta = dict(fila)
    mejor_oferta = fila["mejorOferta"]

    if mejor_oferta is None:
        precio_actual = float(fila["precioMinimo"])
        oferta_minima = float(fila["precioMinimo"])
    else:
        precio_actual = float(mejor_oferta)
        oferta_minima = float(mejor_oferta) + 1

    segundos = int((fila["tiempo"] - datetime.now()).total_seconds())

    if segundos < 0:
        segundos = 0

    tarjeta["abreviatura"] = abreviatura_estado(fila["estado"])
    tarjeta["titulo"] = fila["nombre"] + " (" + tarjeta["abreviatura"] + ")"
    tarjeta["precio_actual"] = precio_actual
    tarjeta["precio_texto"] = formatear_precio(precio_actual)
    tarjeta["oferta_minima"] = oferta_minima
    tarjeta["oferta_minima_texto"] = formatear_numero_simple(oferta_minima)
    tarjeta["segundos"] = segundos
    tarjeta["tiempo_texto"] = formatear_tiempo(segundos)
    tarjeta["float_texto"] = "{:.6f}".format(float(fila["floatValor"])).rstrip("0").rstrip(".")
    return tarjeta


def preparar_tarjetas(filas):
    """None si falló la consulta; si no, la lista de tarjetas."""
    tarjetas = None

    if filas is not None:
        tarjetas = []

        for fila in filas:
            tarjetas.append(preparar_tarjeta(fila))

    return tarjetas


# ===========================================================================
# Usuarios: login, registro y saldo
# ===========================================================================

def validar_email(email):
    email_valido = False

    if "@" in email and "." in email:
        email_valido = True

    return email_valido


def iniciar_sesion(datos):
    """Retorna (usuario, error). usuario es None si no se pudo entrar."""
    usuario, consulta_ok = model.buscar_usuario_por_mail(datos.get("email", "").strip())
    error = ""

    if not consulta_ok:
        # El detalle del error queda en la terminal donde corre python run.py.
        error = "No se pudo conectar con la base de datos (ver la terminal)"
    elif usuario is None or usuario["clave"] != datos.get("password", ""):
        usuario = None
        error = "Correo o contraseña incorrectos"

    return usuario, error


def dato_disponible(campo, valor):
    """True si el usuario o mail está libre, False si ya existe, None si no se pudo saber."""
    existe = model.existe_usuario(campo, valor)
    disponible = None

    if existe is not None:
        disponible = not existe

    return disponible


def validar_registro(datos):
    """Vuelve a validar en Python lo mismo que validation_register.js.

    Retorna un diccionario {campo: mensaje} con los errores encontrados.
    """
    errores = {}
    usuario = datos.get("usuario", "").strip()
    mail = datos.get("mail", "").strip()
    clave = datos.get("clave", "")
    clave2 = datos.get("clave2", "")

    if usuario == "":
        errores["usuario"] = "El nombre de usuario no puede estar vacío"
    elif " " in usuario:
        errores["usuario"] = "El nombre de usuario no puede contener espacios ni caracteres especiales"
    elif dato_disponible("usuario", usuario) is False:
        errores["usuario"] = "Ese nombre de usuario ya está registrado"

    if mail == "":
        errores["mail"] = "El correo electrónico no puede estar vacío"
    elif not validar_email(mail):
        errores["mail"] = "El correo electrónico no es válido"
    elif dato_disponible("mail", mail) is False:
        errores["mail"] = "Ese correo electrónico ya está registrado"

    if clave.strip() == "":
        errores["clave"] = "La contraseña no puede estar vacía"
    elif len(clave) < 8:
        errores["clave"] = "La contraseña debe tener al menos 8 caracteres"

    if clave2.strip() == "":
        errores["clave2"] = "La contraseña no puede estar vacía"
    elif clave != clave2:
        errores["clave2"] = "Las contraseñas no coinciden"

    return errores


def registrar_usuario(datos):
    """Retorna (usuario, errores). usuario es el registro recién creado o None."""
    errores = validar_registro(datos)
    usuario = None

    if not errores:
        filas = model.insertar_usuario(datos["mail"].strip(), datos["clave"], datos["usuario"].strip())

        if filas is None:
            errores["mail"] = "No se pudo registrar el usuario. Verifique usuario y correo."
        else:
            usuario, consulta_ok = model.buscar_usuario_por_mail(datos["mail"].strip())

    return usuario, errores


def saldo_texto(usuario_id):
    """Texto del saldo para el menú Perfil ($0.00 si no se pudo consultar)."""
    saldo = model.consultar_saldo(usuario_id)
    texto = "$0.00"

    if saldo is not None:
        texto = formatear_saldo(saldo)

    return texto


def depositar(usuario_id, datos):
    """Revisa el formulario de deposito_dinero.html y registra el Ingreso.

    Retorna {campo: mensaje}; vacío si salió bien. Los datos de la tarjeta
    solo se validan: no se guardan en ningún lado (ver CAMBIOS.md).
    """
    errores = {}
    monto = 0
    campos_obligatorios = ["po", "cc", "fechaVencimiento", "cod_seguridad",
                           "tarj_titular", "tarj_pais", "tarj_codpostal"]

    for campo in campos_obligatorios:
        if datos.get(campo, "").strip() in ("", "0"):
            errores[campo] = "Este campo es obligatorio"

    monto = leer_numero(datos.get("tarj_monto", ""))

    if monto is None:
        errores["tarj_monto"] = "Ingresá un monto válido"
    elif monto <= 0:
        errores["tarj_monto"] = "El monto debe ser mayor que 0"
    elif monto > 1000000:
        errores["tarj_monto"] = "El monto no puede superar $1.000.000"

    if not errores and model.insertar_deposito(usuario_id, monto) is None:
        errores["tarj_monto"] = "No se pudo registrar el depósito."

    return errores


# ===========================================================================
# Subastas: filtros y listados
# ===========================================================================

def normalizar_estado(texto):
    """'Factory New (FN)' -> 'Factory New'. Retorna '' si no es un estado válido."""
    estado = ""
    texto_limpio = texto.split("(")[0].strip()

    for nombre, sigla, minimo, maximo in ESTADOS:
        if nombre == texto_limpio:
            estado = nombre

    return estado


def normalizar_rareza(texto):
    """'Consumer Grade' (texto del menú) -> 'Consumer-Grade' (valor de la base)."""
    rareza = ""
    texto_limpio = texto.strip().replace(" ", "-")

    if texto_limpio in RAREZAS:
        rareza = texto_limpio

    return rareza


def leer_numero(texto):
    """Texto -> número. None si no es un número válido."""
    numero = None

    try:
        numero = float(texto)

        if not isfinite(numero):
            numero = None
    except ValueError:
        numero = None

    return numero


def obtener_filtros(datos):
    """Toma los datos de getRequest() y deja solo filtros válidos."""
    filtros = {}
    tipo = datos.get("tipo", "").strip()
    arma = datos.get("arma", "").strip()
    estado = normalizar_estado(datos.get("estado", ""))
    rareza = normalizar_rareza(datos.get("rareza", ""))
    precio_max = leer_numero(datos.get("precio_max", ""))
    float_max = leer_numero(datos.get("float_max", ""))

    if estado != "":
        filtros["estado"] = estado

    if tipo in TIPOS_ARMA:
        filtros["tipo"] = tipo

    if arma != "" and len(arma) <= 100:
        filtros["arma"] = arma

    if rareza != "":
        filtros["rareza"] = rareza

    if precio_max is not None and precio_max >= 0:
        filtros["precio_max"] = precio_max

    if float_max is not None and 0 <= float_max <= 1:
        filtros["float_max"] = float_max

    return filtros


def renovar_subastas_vencidas():
    """Modo demostración (RENOVAR_SUBASTAS_VENCIDAS en appConfig.py).

    Las subastas de ejemplo tienen una fecha de fin contada desde que se cargó
    la base, y con los días se van venciendo. Con esta opción, cada subasta
    activa que ya venció recibe una fecha de fin nueva (entre 2 y 7 días, según
    su id, para que no terminen todas a la vez). Las canceladas no se tocan.
    """
    if RENOVAR_SUBASTAS_VENCIDAS:
        vencidas = model.seleccionar_subastas_vencidas()

        if vencidas:
            for fila in vencidas:
                dias = 2 + fila["id"] % 6
                horas = (fila["id"] * 7) % 24
                fecha_fin = datetime.now().replace(microsecond=0) + timedelta(days=dias, hours=horas)
                model.actualizar_fin_subasta(fila["id"], fecha_fin)


def subastas_dashboard(usuario_id, filtros):
    renovar_subastas_vencidas()
    tarjetas = preparar_tarjetas(model.subastas_dashboard(usuario_id, filtros))
    return tarjetas


def subastas_promovidas(usuario_id, filtros):
    renovar_subastas_vencidas()
    tarjetas = preparar_tarjetas(model.subastas_promovidas(usuario_id, filtros))
    return tarjetas


def mis_subastas(usuario_id, filtros):
    renovar_subastas_vencidas()
    tarjetas = preparar_tarjetas(model.mis_subastas(usuario_id, filtros))
    return tarjetas


def obtener_subasta(subasta_id):
    renovar_subastas_vencidas()
    fila = model.seleccionar_subasta(subasta_id)
    tarjeta = None

    if fila is not None:
        tarjeta = preparar_tarjeta(fila)

    return tarjeta


def precio_maximo_slider():
    """Máximo del slider de Precio: el precio más alto de las subastas activas."""
    maximo = model.precio_maximo_activo()
    resultado = 100

    if maximo is not None:
        resultado = int(maximo) + 1

    return resultado


def precios_actuales(texto_ids):
    """Datos para precios_en_vivo.js. None si falló la consulta."""
    ids = []
    precios = []

    for texto in texto_ids.split(","):
        if texto.strip().isdigit():
            ids.append(int(texto))

    if ids:
        renovar_subastas_vencidas()
        tarjetas = preparar_tarjetas(model.seleccionar_subastas_por_ids(ids))

        if tarjetas is None:
            precios = None
        else:
            for tarjeta in tarjetas:
                precios.append({
                    "id": tarjeta["id"],
                    "precio_texto": tarjeta["precio_texto"],
                    "oferta_minima": tarjeta["oferta_minima"],
                    "oferta_minima_texto": tarjeta["oferta_minima_texto"],
                    "segundos": tarjeta["segundos"],
                    "activa": tarjeta["segundos"] > 0 and tarjeta["estadoSubasta"] == "Activa",
                })

    return precios


# ===========================================================================
# Subastas: ofertar y cancelar
# ===========================================================================

def ofertar(usuario_id, subasta_id, texto_oferta):
    """Retorna (exito, mensaje)."""
    exito = False
    mensaje = ""
    subasta = obtener_subasta(subasta_id)
    oferta = None

    if re.fullmatch(r"\d+(\.\d{1,2})?", texto_oferta.strip()):
        oferta = float(texto_oferta)

    if subasta is None:
        mensaje = "La subasta no existe."
    elif subasta["segundos"] <= 0 or subasta["estadoSubasta"] != "Activa":
        mensaje = "La subasta ya terminó."
    elif subasta["usuario_id"] == usuario_id:
        mensaje = "No podés ofertar en tu propia subasta."
    elif texto_oferta.strip() == "":
        mensaje = "El monto no puede estar vacío"
    elif oferta is None:
        mensaje = "Solo se permiten números"
    elif oferta < subasta["oferta_minima"]:
        mensaje = "El monto mínimo es $" + subasta["oferta_minima_texto"]
    else:
        saldo = model.consultar_saldo(usuario_id)
        mejor = model.buscar_mejor_oferta(subasta_id)

        # Si la oferta más alta ya es tuya, esa plata está reservada en esta
        # misma subasta: al subirla se libera, así que cuenta como disponible.
        if saldo is not None and mejor is not None and mejor["usuario_id"] == usuario_id:
            saldo = saldo + float(mejor["valor"])

        if saldo is None:
            mensaje = "No se pudo consultar tu saldo."
        elif saldo < oferta:
            mensaje = "Saldo insuficiente (" + formatear_saldo(saldo) + ")"
        elif model.insertar_oferta(usuario_id, subasta_id, oferta) is None:
            mensaje = "No se pudo registrar la oferta."
        else:
            exito = True
            mensaje = "¡Oferta registrada!"

    return exito, mensaje


def cancelar_subasta(usuario_id, subasta_id):
    """Retorna (exito, mensaje)."""
    exito = False
    mensaje = "No se pudo cancelar la subasta."

    if model.cancelar_subasta(usuario_id, subasta_id) == 1:
        exito = True
        mensaje = "Subasta cancelada."

    return exito, mensaje


# ===========================================================================
# Subastas: crear
# ===========================================================================

def segundos_de_tiempo(texto):
    """'hh:mm:ss' -> segundos. Retorna None si el formato no es válido."""
    segundos = None

    if re.fullmatch(r"([0-1]?[0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]", texto):
        partes = texto.split(":")
        segundos = int(partes[0]) * 3600 + int(partes[1]) * 60 + int(partes[2])

    return segundos


def validar_subasta(datos):
    """Vuelve a validar en Python el formulario de crear_subasta.html.

    Retorna {campo: mensaje}. Los nombres de campo coinciden con los que
    usa crear_subasta_fetch.js para mostrar cada error.
    """
    errores = {}
    tipo = datos.get("tipo_arma", "").strip()
    arma = datos.get("arma", "").strip()
    estado = normalizar_estado(datos.get("estado", ""))
    rareza = normalizar_rareza(datos.get("rareza", ""))
    precio = leer_numero(datos.get("precio", ""))
    valor_float = leer_numero(datos.get("float", ""))
    nombre = datos.get("nom_arma", "").strip()
    segundos = segundos_de_tiempo(datos.get("tiempo", "").strip())

    if tipo not in TIPOS_ARMA or arma == "" or arma.startswith("All "):
        errores["tipo_arma"] = "Elegí un tipo de arma y un arma"

    if estado == "":
        errores["estado"] = "Elegí el estado del arma"

    if rareza == "":
        errores["rareza"] = "Elegí el tipo de skin"

    if precio is None or precio <= 0 or precio > 1000000000:
        errores["precio"] = "El precio no puede estar vacío; debe ser un número y mayor que 0"

    if valor_float is None or valor_float < 0 or valor_float >= 1:
        errores["float"] = "El float no puede estar vacío; debe ser un número mayor que 0 y menor que 1"
    elif estado != "":
        for nombre_estado, sigla, minimo, maximo in ESTADOS:
            if nombre_estado == estado and not (minimo <= valor_float <= maximo):
                errores["float"] = "Para " + estado + " el float va de " + str(minimo) + " a " + str(maximo)

    if nombre == "" or len(nombre) > 300:
        errores["nom_arma"] = "El nombre del arma no puede estar vacío"

    if segundos is None or segundos == 0:
        errores["tiempo"] = "El tiempo debe estar en formato hh:mm:ss"

    return errores


def crear_subasta(usuario_id, datos):
    """Guarda el arma y la subasta. datos["subirFotoSkin"] ya tiene el nombre
    del archivo guardado por uploadFile(). Retorna (exito, mensaje)."""
    exito = False
    mensaje = ""
    ruta_imagen = "uploads/" + datos["subirFotoSkin"]
    segundos = segundos_de_tiempo(datos["tiempo"].strip())
    fin = datetime.now() + timedelta(seconds=segundos)

    filas = model.insertar_arma(
        datos["nom_arma"].strip(),
        datos["tipo_arma"].strip(),
        normalizar_rareza(datos["rareza"]),
        ruta_imagen,
        datos["arma"].strip(),
        float(datos["float"]),
        normalizar_estado(datos["estado"]),
    )
    arma_id = None

    if filas:
        arma_id = model.buscar_id_arma_por_imagen(ruta_imagen)

    if arma_id is None:
        mensaje = "No se pudo guardar el arma."
    elif model.insertar_subasta(arma_id, float(datos["precio"]),
                                fin.strftime("%Y-%m-%d %H:%M:%S"), usuario_id) is None:
        mensaje = "No se pudo guardar la subasta."
    else:
        exito = True
        mensaje = "Subasta creada."

    return exito, mensaje
