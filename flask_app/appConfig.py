# Configuración de CounterVault: valores que pueden cambiar sin tocar el código.

CONFIG_DB = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "countervault_flask",
}

CLAVE_SECRETA = "clave-solo-para-desarrollo"

# La pantalla "Crear Subasta" dice: JPG, PNG, GIF — hasta 10 MB.
MAX_TAMANIO_ARCHIVO = 10 * 1024 * 1024
CARPETA_UPLOADS = "uploads"
EXTENSIONES_IMAGEN = ["png", "jpg", "jpeg", "gif"]

# Cada cuántos milisegundos la página pide los precios actualizados.
INTERVALO_PRECIOS_MS = 10000
