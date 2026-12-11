"""Prueba rápida de la conexión a MySQL / MariaDB.

Ejecutar en esta carpeta:  python probar_conexion.py
Muestra si se puede conectar con los datos de appConfig.py y si la base
countervault_flask tiene los usuarios de prueba.
"""
import mysql.connector

from appConfig import CONFIG_DB


def probar():
    conexion = None

    print("Conectando a", CONFIG_DB["host"], "con el usuario", CONFIG_DB["user"],
          "a la base", CONFIG_DB["database"], "...")

    try:
        conexion = mysql.connector.connect(
            host=CONFIG_DB["host"],
            user=CONFIG_DB["user"],
            password=CONFIG_DB["password"],
            database=CONFIG_DB["database"],
            charset="utf8mb4",
            collation="utf8mb4_general_ci",
        )
        cursor = conexion.cursor()
        cursor.execute("SELECT VERSION()")
        print("OK: conectado. Versión del servidor:", cursor.fetchone()[0])
        cursor.execute("SELECT mail, `contraseña` FROM usuario ORDER BY id LIMIT 3")
        usuarios = cursor.fetchall()
        print("Usuarios encontrados en la base:")

        for mail, clave in usuarios:
            print("  ", mail, "/", clave)

        cursor.close()
    except mysql.connector.Error as error:
        print("ERROR:", error)
        print()
        print("Qué revisar:")
        print(" - Que MySQL esté iniciado en XAMPP (botón Start de MySQL).")
        print(" - Que se haya importado sql/countervault_flask.sql en phpMyAdmin.")
        print(" - Que usuario y contraseña de appConfig.py sean los de su MySQL.")
    finally:
        if conexion is not None and conexion.is_connected():
            conexion.close()


probar()
