# Counter Vault con Flask (demo)

Esta copia conserva las imágenes y estilos del sitio y los sirve desde Flask. Incluye registro, inicio/cierre de sesión, filtros reales sobre un catálogo de demo y gestión de subastas propias con SQLite; las contraseñas se guardan como hashes.

## Ejecutar en Windows

```powershell
cd flask_demo
py -3.15 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Abrí `http://127.0.0.1:5000` en el navegador. Creá una cuenta desde **Regístrate ahora**; las páginas de subastas requieren iniciar sesión.

## Alcance de esta demo

- El registro y el login sí guardan y verifican usuarios en `countervault_demo.sqlite3`.
- El dashboard permite filtrar las subastas activas por tipo de arma, arma, desgaste/float, rareza y rango de precios.
- En **Mis subastas** se ven las publicaciones propias; **Crear subasta** permite ingresar el nombre de la skin, tipo de arma, arma, rareza, float, precio, duración y una foto propia. La imagen se guarda localmente (PNG/JPG/GIF/WEBP, hasta 5 MB). Las publicaciones propias se pueden editar y cancelar.
- El inventario separa **Subastas Promovidas** (subastas activas de otros vendedores en las que ya ofertaste) de **Mis Subastas**; las canceladas siguen solo en la sección propia y atenuadas.
- Los archivos se validan como imágenes reales, se guardan con un nombre generado por el servidor y solo se sirven a usuarios con sesión iniciada.
- Los formularios de escritura requieren sesión, token CSRF y validación del servidor. Una cuenta no puede editar ni cancelar subastas de otra cuenta.
- El catálogo y las subastas iniciales son datos de demostración. No se conectan con Steam ni prueban la propiedad real de las skins.
- Las pujas se guardan en SQLite; se debe ofertar al menos $1 por encima del precio actual/puja más alta. No hay dinero ni pagos reales involucrados.
- Desde **Subastas** o **Subastas Promovidas** se abre un modal para pujar; si ya tenés la oferta más alta, el botón permite aumentarla. El precio visible refleja la puja más alta.
- Los depósitos, los pagos y la recuperación de contraseña siguen siendo pantallas de muestra; no realizan operaciones reales.
- No ingreses datos reales de tarjetas. No se guarda ni procesa información de pago.
- La base SQL original no se incluye: contiene ejemplos de contraseñas y datos de tarjetas en texto plano.
- La clave secreta predeterminada es solo para desarrollo local. Antes de desplegar habría que establecer `FLASK_SECRET_KEY` y completar protecciones y funcionalidades que no están implementadas en esta demo.
