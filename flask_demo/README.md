# Counter Vault con Flask (demo)

Esta copia conserva las pantallas, estilos, JavaScript e imágenes del sitio y las sirve desde Flask. Incluye registro, inicio/cierre de sesión y almacenamiento local de usuarios en SQLite; las contraseñas se guardan como hashes.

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
- El catálogo, los filtros, el inventario, las ofertas, los depósitos y la recuperación de contraseña siguen siendo pantallas de muestra; no realizan operaciones reales.
- No ingreses datos reales de tarjetas. No se guarda ni procesa información de pago.
- La base SQL original no se incluye: contiene ejemplos de contraseñas y datos de tarjetas en texto plano.
- La clave secreta predeterminada es solo para desarrollo local. Antes de desplegar habría que establecer `FLASK_SECRET_KEY` y completar protecciones y funcionalidades que no están implementadas en esta demo.
