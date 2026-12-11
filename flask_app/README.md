# CounterVault con Flask, Jinja y fetch

Esta carpeta es el sitio CounterVault funcionando con **Flask + Jinja + MySQL +
fetch()**. El HTML, el CSS y las imágenes son los del sitio original; los
cambios están explicados uno por uno en [CAMBIOS.md](CAMBIOS.md).

La aplicación está separada por responsabilidades (modelo / controlador / rutas):

```text
flask_app/
├── run.py             arranca la app:  python run.py
├── route.py           RUTAS: reciben el pedido, llaman al controller y devuelven
│                      la plantilla, la redirección, el HTML parcial o el JSON
├── controller.py      CONTROLADOR: validaciones y reglas (ofertar, crear subasta,
│                      depósito, filtros) y el formato de precios y tiempos
├── model.py           MODELO: todas las consultas SQL (SELECT / INSERT / UPDATE)
├── appConfig.py       configuración: conexión a MySQL y valores ajustables
├── _mysql_db.py       selectDB / insertDB / updateDB / deleteDB (de la cátedra)
├── request_utils.py   getRequest() (de la cátedra)
├── file_utils.py      uploadFile() (de la cátedra)
├── __init__.py
├── probar_conexion.py prueba la conexión a MySQL
├── sql/countervault_flask.sql
├── static/
│   ├── *.css, images/, Javascripts/   copias EXACTAS de los originales
│   ├── js/                            JavaScript nuevo (fetch)
│   └── uploads/                       imágenes que suben los usuarios
└── templates/         los HTML originales pasados a Jinja
```

El recorrido de un pedido siempre es el mismo:
`navegador → route.py → controller.py → model.py → MySQL`, y la respuesta vuelve
por el mismo camino hasta la plantilla Jinja (o el JSON para fetch).

## Cómo ejecutarlo

**Forma rápida en Windows con XAMPP:** iniciar MySQL en el panel de XAMPP,
hacer doble clic en `instalar.bat` (carga la base e instala las dependencias)
y después en `iniciar.bat` (arranca la app y abre el navegador).

### Paso a paso

1. Iniciar MySQL / MariaDB (por ejemplo, desde XAMPP).
2. Importar `sql/countervault_flask.sql` en phpMyAdmin (pestaña **Importar**).
   Crea la base **`countervault_flask`**; la base `countervault` original no se toca.
3. Revisar los datos de conexión en `appConfig.py` (por defecto: `root` sin contraseña).
4. Instalar las dependencias y ejecutar, con la terminal en esta carpeta:

   ```bash
   pip install -r requirements.txt
   python run.py
   ```

5. Abrir `http://127.0.0.1:5000/`.

Si el login dice "No se pudo conectar con la base de datos", ejecutar
`python probar_conexion.py`: muestra el error exacto y qué revisar.

Usuarios de prueba (los mismos de `DB/consultas_countervault.sql`):

| Correo | Contraseña |
|---|---|
| juanperez@example.com | password123 |
| mariagomez@example.com | password456 |
| carlosrodriguez@example.com | password789 |

También se puede crear una cuenta nueva desde **Regístrate ahora**: entra con
saldo $0.00 y se carga desde **Perfil → Depositar fondos**.

## Dónde se usa fetch() (AJAX)

| Pantalla | Qué hace | Archivo JS | Ruta Flask | Respuesta |
|---|---|---|---|---|
| Subastas e Inventario | Filtros del sidebar sin recargar | `js/filtros_fetch.js` | `GET /subastas/filtrar` | HTML parcial (Jinja) |
| Subastas e Inventario | Precio en vivo cada 10 s | `js/precios_en_vivo.js` | `GET /subastas/precios` | JSON |
| Subastas | Ofertar desde el modal | `js/ofertas_fetch.js` | `POST /subastas/<id>/ofertar` | JSON |
| Inventario | Ofertar en Subastas Promovidas | `js/inventario_fetch.js` | `POST /subastas/<id>/ofertar` | JSON |
| Inventario | Cancelar una subasta propia | `js/inventario_fetch.js` | `POST /subastas/<id>/cancelar` | JSON |
| Registro | Avisar si el usuario o el correo ya existen | `js/registro_fetch.js` | `GET /usuarios/disponible` | JSON |
| Crear Subasta | Enviar datos + imagen | `js/crear_subasta_fetch.js` | `POST /subastas/crear` | JSON |
| Ofertar (página) | Enviar la oferta | `js/ofertar_pagina.js` | `POST /subastas/<id>/ofertar` | JSON |

Como en los ejemplos de la cátedra: funciones con `function nombre() {}`,
`async` / `await`, `try` / `catch`, sin funciones flecha, clases ni librerías.
Y como dice el README de `05_integrador_turnos_fetch`, JavaScript valida para
ayudar, pero **Flask vuelve a validar todo** antes de tocar la base.
