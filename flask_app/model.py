from appConfig import CONFIG_DB
from _mysql_db import insertDB, selectDB, updateDB

SQL_TARJETAS = """
    SELECT subasta.id, subasta.precioMinimo, subasta.tiempo, subasta.usuario_id,
           subasta.estado AS estadoSubasta,
           armas.nombre, armas.tipoArma, armas.rareza, armas.rutaImagen,
           armas.arma, armas.floatValor, estado_arma.estado,
           (SELECT MAX(oferta.valor) FROM oferta
            WHERE oferta.subasta_id = subasta.id) AS mejorOferta
    FROM subasta
    INNER JOIN armas ON subasta.arma_id = armas.id
    INNER JOIN estado_arma ON armas.estado_id = estado_arma.id
"""

SQL_PRECIO_ACTUAL = """COALESCE((SELECT MAX(oferta.valor) FROM oferta
    WHERE oferta.subasta_id = subasta.id), subasta.precioMinimo)"""

# Usuarios
def buscar_usuario_por_mail(mail):
    sql = """
        SELECT id, mail, `contraseña` AS clave, nombreDeUsuario
        FROM usuario
        WHERE mail = %s
    """
    usuarios = selectDB(CONFIG_DB, sql, (mail,), dictionary=True)
    usuario = None
    consulta_ok = usuarios is not None

    if usuarios:
        usuario = usuarios[0]

    return usuario, consulta_ok


def existe_usuario(campo, valor):
    existe = None
    sql = ""

    if campo == "usuario":
        sql = "SELECT id FROM usuario WHERE nombreDeUsuario = %s"
    elif campo == "mail":
        sql = "SELECT id FROM usuario WHERE mail = %s"

    if sql != "":
        usuarios = selectDB(CONFIG_DB, sql, (valor,), dictionary=True)

        if usuarios is not None:
            existe = len(usuarios) > 0

    return existe


def insertar_usuario(mail, clave, nombre):
    sql = """
        INSERT INTO usuario (mail, `contraseña`, nombreDeUsuario)
        VALUES (%s, %s, %s)
    """
    filas_insertadas = insertDB(CONFIG_DB, sql, (mail, clave, nombre))
    return filas_insertadas


# ---------------------------------------------------------------------------
# Saldo
# ---------------------------------------------------------------------------

def consultar_saldo(usuario_id):
    sql = """
        SELECT
            COALESCE(SUM(CASE WHEN tipo = 'Ingreso' THEN valor ELSE 0 END), 0)
          - COALESCE(SUM(CASE WHEN tipo = 'Gastos' THEN valor ELSE 0 END), 0)
          - (SELECT COALESCE(SUM(oferta.valor), 0)
             FROM oferta
             INNER JOIN subasta ON oferta.subasta_id = subasta.id
             WHERE oferta.usuario_id = %s
               AND subasta.estado = 'Activa'
               AND oferta.id = (SELECT mejor.id FROM oferta AS mejor
                                WHERE mejor.subasta_id = oferta.subasta_id
                                ORDER BY mejor.valor DESC, mejor.id DESC
                                LIMIT 1)) AS saldo
        FROM transaccion_saldo
        WHERE usuario_id = %s
    """
    filas = selectDB(CONFIG_DB, sql, (usuario_id, usuario_id), dictionary=True)
    saldo = None

    if filas:
        saldo = float(filas[0]["saldo"])

    return saldo


def insertar_deposito(usuario_id, monto):
    sql = """
        INSERT INTO transaccion_saldo (tipo, valor, usuario_id)
        VALUES ('Ingreso', %s, %s)
    """
    filas_insertadas = insertDB(CONFIG_DB, sql, (monto, usuario_id))
    return filas_insertadas

# Subastas: listados con filtros

def agregar_condiciones_filtros(filtros, condiciones, valores):
    if "estado" in filtros:
        condiciones.append("estado_arma.estado = %s")
        valores.append(filtros["estado"])

    if "tipo" in filtros:
        condiciones.append("armas.tipoArma = %s")
        valores.append(filtros["tipo"])

    if "arma" in filtros:
        condiciones.append("armas.arma = %s")
        valores.append(filtros["arma"])

    if "rareza" in filtros:
        condiciones.append("armas.rareza = %s")
        valores.append(filtros["rareza"])

    if "precio_max" in filtros:
        condiciones.append(SQL_PRECIO_ACTUAL + " <= %s")
        valores.append(filtros["precio_max"])

    if "float_max" in filtros:
        condiciones.append("armas.floatValor <= %s")
        valores.append(filtros["float_max"])


def seleccionar_subastas(condiciones, valores, filtros):
    agregar_condiciones_filtros(filtros, condiciones, valores)
    sql = SQL_TARJETAS + " WHERE " + " AND ".join(condiciones) + " ORDER BY subasta.tiempo"
    filas = selectDB(CONFIG_DB, sql, tuple(valores), dictionary=True)
    return filas


def subastas_dashboard(usuario_id, filtros):
    condiciones = [
        "subasta.estado = 'Activa'",
        "subasta.tiempo > NOW()",
        "(subasta.usuario_id IS NULL OR subasta.usuario_id <> %s)",
    ]
    filas = seleccionar_subastas(condiciones, [usuario_id], filtros)
    return filas


def subastas_promovidas(usuario_id, filtros):
    condiciones = [
        "subasta.estado = 'Activa'",
        "subasta.tiempo > NOW()",
        "(subasta.usuario_id IS NULL OR subasta.usuario_id <> %s)",
        "EXISTS (SELECT 1 FROM oferta WHERE oferta.subasta_id = subasta.id AND oferta.usuario_id = %s)",
    ]
    filas = seleccionar_subastas(condiciones, [usuario_id, usuario_id], filtros)
    return filas


def mis_subastas(usuario_id, filtros):
    condiciones = [
        "subasta.estado = 'Activa'",
        "subasta.tiempo > NOW()",
        "subasta.usuario_id = %s",
    ]
    filas = seleccionar_subastas(condiciones, [usuario_id], filtros)
    return filas


def seleccionar_subasta(subasta_id):
    filas = selectDB(CONFIG_DB, SQL_TARJETAS + " WHERE subasta.id = %s", (subasta_id,), dictionary=True)
    fila = None

    if filas:
        fila = filas[0]

    return fila


def seleccionar_subastas_por_ids(ids):
    marcadores = ", ".join(["%s"] * len(ids))
    sql = SQL_TARJETAS + " WHERE subasta.id IN (" + marcadores + ")"
    filas = selectDB(CONFIG_DB, sql, tuple(ids), dictionary=True)
    return filas


def precio_maximo_activo():
    sql = "SELECT MAX(" + SQL_PRECIO_ACTUAL + ") AS maximo FROM subasta WHERE subasta.estado = 'Activa'"
    filas = selectDB(CONFIG_DB, sql, dictionary=True)
    maximo = None

    if filas and filas[0]["maximo"] is not None:
        maximo = float(filas[0]["maximo"])

    return maximo


# Subastas: ofertar, cancelar y crear
def insertar_oferta(usuario_id, subasta_id, valor):
    sql = "INSERT INTO oferta (usuario_id, subasta_id, valor) VALUES (%s, %s, %s)"
    filas_insertadas = insertDB(CONFIG_DB, sql, (usuario_id, subasta_id, valor))
    return filas_insertadas


def buscar_mejor_oferta(subasta_id):
    sql = """
        SELECT usuario_id, valor FROM oferta
        WHERE subasta_id = %s
        ORDER BY valor DESC, id DESC
        LIMIT 1
    """
    filas = selectDB(CONFIG_DB, sql, (subasta_id,), dictionary=True)
    mejor = None

    if filas:
        mejor = filas[0]

    return mejor


def cancelar_subasta(usuario_id, subasta_id):
    sql = """
        UPDATE subasta SET estado = 'Cancelada'
        WHERE id = %s AND usuario_id = %s AND estado = 'Activa'
    """
    filas_actualizadas = updateDB(CONFIG_DB, sql, (subasta_id, usuario_id))
    return filas_actualizadas


def seleccionar_subastas_vencidas():
    sql = "SELECT id FROM subasta WHERE estado = 'Activa' AND tiempo <= NOW()"
    filas = selectDB(CONFIG_DB, sql, None, dictionary=True)
    return filas


def actualizar_fin_subasta(subasta_id, fecha_fin):
    sql = "UPDATE subasta SET tiempo = %s WHERE id = %s"
    filas_actualizadas = updateDB(CONFIG_DB, sql, (fecha_fin, subasta_id))
    return filas_actualizadas


def insertar_arma(nombre, tipo, rareza, ruta_imagen, arma, valor_float, estado):
    sql = """
        INSERT INTO armas (estado_id, nombre, tipoArma, rareza, rutaImagen, arma, floatValor)
        SELECT id, %s, %s, %s, %s, %s, %s FROM estado_arma WHERE estado = %s
    """
    valores = (nombre, tipo, rareza, ruta_imagen, arma, valor_float, estado)
    filas_insertadas = insertDB(CONFIG_DB, sql, valores)
    return filas_insertadas


def buscar_id_arma_por_imagen(ruta_imagen):
    filas = selectDB(CONFIG_DB, "SELECT id FROM armas WHERE rutaImagen = %s",
                     (ruta_imagen,), dictionary=True)
    arma_id = None

    if filas:
        arma_id = filas[0]["id"]

    return arma_id


def insertar_subasta(arma_id, precio, fin, usuario_id):
    sql = """
        INSERT INTO subasta (arma_id, precioMinimo, tiempo, estado, usuario_id)
        VALUES (%s, %s, %s, 'Activa', %s)
    """
    filas_insertadas = insertDB(CONFIG_DB, sql, (arma_id, precio, fin, usuario_id))
    return filas_insertadas
