# CAMBIOS — CounterVault con Flask, Jinja y fetch

Este documento explica **cada cambio** hecho para pasar el sitio a Flask,
qué hace y por qué. Todo lo nuevo está dentro de la carpeta `flask_app/`.

## 0. Lo que NO se tocó

- **Ningún archivo original del repo cambió**: los HTML, CSS, JS, imágenes y
  los `.sql` de `DB/` de la raíz están igual. La carpeta `flask_demo/` tampoco
  se tocó (no se usa: cambiaba el CSS y la disposición).
- **El CSS es el mismo**: `flask_app/static/*.css` son copias exactas byte por
  byte de los originales, igual que `static/images/` y `static/Javascripts/`.
- **La disposición es la misma.** Comparé capturas del sitio original y del de
  Flask, con el mismo tamaño de pantalla:
  - login, registro, recuperar contraseña, crear subasta, depositar fondos y
    pago exitoso dan **0 píxeles de diferencia**;
  - en Subastas, Inventario y Ofertar solo cambia el contenido de las tarjetas
    (otras skins, precios y tiempos reales): la grilla, el sidebar, el
    encabezado y los botones quedan en el mismo lugar.
- No se agregó ningún elemento visible nuevo, ninguna clase CSS nueva ni ningún
  `style`. Los mensajes de error del servidor se muestran en los `<small>` que
  ya tenían los formularios, con las clases `error` / `exito` que ya existían.

## 1. Archivos nuevos

| Archivo | Qué hace |
|---|---|
| `run.py` | Punto de entrada: `python run.py` importa la app de `route.py` y la arranca. |
| `route.py` | **Rutas** de Flask. Verifica la sesión, lee los datos con `getRequest()`, llama al controller y decide qué devolver: plantilla, redirección, HTML parcial o JSON. No tiene SQL ni validaciones. |
| `controller.py` | **Controlador**: validaciones y reglas del negocio (login, registro, depósito, filtros, ofertar, cancelar, crear subasta) y el formato de precios y tiempos que usan las plantillas. No tiene SQL: le pide todo a `model.py`. |
| `model.py` | **Modelo**: todas las consultas SQL (usuarios, saldo, subastas, ofertas, armas). No valida ni arma HTML: solo lee y escribe en la base. |
| `appConfig.py` | Conexión a MySQL (`CONFIG_DB`), clave de sesión, tamaño máximo de imagen (10 MB, lo que dice la pantalla), extensiones permitidas y cada cuánto se actualizan los precios. |
| `__init__.py` | Marca la carpeta como paquete y resume qué hace cada archivo. |
| `_mysql_db.py`, `request_utils.py`, `file_utils.py` | Copiados de `08B_turnos_integrado` de la cátedra. Único cambio: en `_conectar()` de `_mysql_db.py` se agregó `charset="utf8mb4"` y `collation="utf8mb4_general_ci"` (ver sección 4.1). |
| `probar_conexion.py` | Prueba la conexión con los datos de `appConfig.py` y lista los usuarios de prueba. |
| `instalar.bat` / `iniciar.bat` | Windows + XAMPP: cargar la base e instalar dependencias / arrancar la app (`run.py`) y abrir el navegador. |
| `sql/countervault_flask.sql` | Crea la base `countervault_flask` (ver sección 4). |
| `templates/*.html` | Los 9 HTML originales pasados a Jinja (ver sección 2). |
| `templates/_encabezado.html` | El `<header>` que se repetía igual en 6 páginas, ahora en un solo archivo (`{% include %}`), con el saldo real. |
| `templates/_encabezado_publico.html` | El `<header>` de login / registro / recuperar (solo el logo). |
| `templates/_tarjetas_dashboard.html` | Una tarjeta del dashboard con su modal, repetida con `{% for %}`. Es el mismo HTML que las 8 tarjetas escritas a mano. |
| `templates/_tarjeta_promovida.html`, `_tarjeta_mi_subasta.html`, `_showroom_inventario.html` | Lo mismo para las dos secciones del inventario. |
| `static/js/*.js` | JavaScript nuevo con `fetch()` (sección 3). |
| `README.md` | Cómo instalar y ejecutar. |

Los archivos que empiezan con `_` son fragmentos (igual que en la cátedra):
se incluyen en las páginas y además Flask los devuelve solos cuando `fetch()`
pide resultados filtrados.

### Cómo se reparte el trabajo

El recorrido es `navegador → route.py → controller.py → model.py → MySQL`. Por
ejemplo, al ofertar:

1. `route.py` (`ofertar_subasta`) recibe el POST de fetch y verifica la sesión.
2. `controller.py` (`ofertar`) revisa que sea un número, que la subasta siga
   activa, que no sea propia, que supere el mínimo y que alcance el saldo.
3. `model.py` (`consultar_saldo`, `insertar_oferta`) hace las consultas.
4. `route.py` devuelve el JSON que usa `ofertas_fetch.js`.

## 2. Cambios en cada página (HTML original → plantilla Jinja)

En **todas** las páginas:

- Rutas a CSS, JS e imágenes: `href="dashboard.css"` →
  `href="{{ url_for('static', filename='dashboard.css') }}"`. Hace falta porque
  Flask sirve esos archivos desde `static/`.
- Enlaces entre páginas: `href="inventory.html"` → `href="{{ url_for('inventario') }}"`, etc.
- El `<header>` pasa a `{% include "_encabezado.html" %}` (mismo HTML).
- En el menú **Perfil**: "Log out" cierra la sesión de verdad (`/logout`) y
  "Saldo: $135.53" muestra el saldo real del usuario.

Además, página por página:

| Página | Cambio | Para qué |
|---|---|---|
| `login.html` | `<form>` pasa a `method="post"` hacia `/login`; los inputs reciben `name="email"` y `name="password"`. | Para que Flask reciba los datos. |
| | El botón "Iniciar Sesión" llama a `enviarSiEsValido()` en vez de `validateForm()`. | Usa la **misma** validación original y, si da bien, envía el formulario (antes solo seguía el enlace). |
| | Si el correo o la contraseña están mal, el mensaje aparece en el `<small>` del campo contraseña. | Error del servidor sin agregar elementos nuevos. |
| `register.html` | `method="post"`, `name` en los 4 inputs, mismo cambio del botón. | Ídem. |
| | Cada campo muestra en su `<small>` el error que devuelva Flask (por ejemplo, "Ese correo electrónico ya está registrado"). | Ídem. |
| `recover_password.html` | Solo enlaces. "Cambiar Contraseña" vuelve al login. | Ver Pendientes. |
| `dashboard.html` | Las 8 tarjetas escritas a mano → `{% include "_tarjetas_dashboard.html" %}` con las subastas de la base. | Contenido dinámico con Jinja. |
| | El botón "Continuar" del modal llama a `ofertarConFetch(this)` en vez de `validateOferta(this)`. | Envía la oferta a Flask (antes solo saltaba a inventory.html). |
| | Slider de Precio: `max` = el precio más alto de las subastas (antes 100) y arranca al máximo. Slider de Float: arranca en 1. | Antes arrancaban en la mitad (51 y 0.5); como ahora filtran de verdad, empiezan mostrando todas las subastas. |
| | `countdowns.js` → `js/contadores.js`. | `countdowns.js` inventaba tiempos al azar. |
| `dashboard.html` e `inventory.html` | Se carga `js/sidebar_movil.js`. | Que el panel de Filtros en celular/tablet se despliegue debajo de "☰ Filtros" (ver sección 3). |
| `inventory.html` | Las dos secciones → `{% include "_showroom_inventario.html" %}`. | Contenido dinámico. |
| | Mismos cambios de sliders y contador. | |
| `crear_subasta.html` | El input de Tiempo recibe `name="tiempo"`. El botón llama a `crearSubastaConFetch()`. | Enviar con fetch. |
| | `validation_crear_subasta.js` → `js/crear_subasta_fetch.js`. | El original busca `pattern_crear_subasta`, un campo que **no existe** en el HTML: `validateForm()` se cortaba con un error y el enlace pasaba igual al dashboard. El nuevo usa las mismas reglas para precio, float y tiempo, sin "pattern". |
| `deposito_dinero.html` | `method="post"`, mismo cambio del botón, errores del servidor en cada `<small>`. | Registrar el depósito. |
| `ofertar.html` | Imagen, "Tiempo Restante" y "minimum price" con los datos reales. El botón "Ofertar" envía con fetch. | Ver ruta `/subastas/<id>`. |
| `pago_exitoso.html` | Solo enlaces. | |

Con JavaScript también cambian algunos **textos** (no el estilo):

- En los menús desplegables (filtros y Crear Subasta), "Seleccione..." pasa a
  mostrar la opción elegida. Con "All tiers" o "Todas las rarezas" vuelve a
  "Seleccione...".
- En Crear Subasta, al elegir la imagen, el texto "Arrastrá una imagen..." pasa
  a "Imagen elegida: nombre.png".

## 3. JavaScript

### Los originales siguen funcionando

`botonAgregarOferta.js`, `botonInventarioOferta.js`, `botonCancelarSubasta.js`,
`filtros.js`, `validation_login.js`, `validation_register.js`,
`validate_pago.js`, `validation_newpwd.js` y `validation_oferta.js` se cargan
igual que antes y **no se modificaron**. Los archivos nuevos reutilizan sus
funciones (`validateForm`, `setErrorFor`, `realizarOferta`, `abrirModal`, etc.).

En las páginas de Flask **ya no se cargan** dos originales:

- `countdowns.js` (lo reemplaza `contadores.js`);
- `validation_crear_subasta.js` (lo reemplaza `crear_subasta_fetch.js`, por el error de "pattern").

### Archivos nuevos (`static/js/`)

| Archivo | Qué hace |
|---|---|
| `enviar_formulario.js` | `enviarSiEsValido()`: ejecuta la `validateForm()` original y, si da bien, envía el `<form>` por POST. Lo usan login, registro y depósito. |
| `registro_fetch.js` | Al salir de los campos Usuario o Correo, pregunta a Flask con fetch si ya están registrados (JSON) y marca el campo con `setErrorFor` / `setSuccessFor`. |
| `filtros_fetch.js` | Al elegir Estado, Tipo de arma o Rareza, o al soltar un slider, pide a Flask las tarjetas filtradas (**HTML parcial**, como en la cátedra) y las inserta sin recargar. Después vuelve a conectar los botones de las tarjetas nuevas. |
| `precios_en_vivo.js` | Cada 10 segundos (`INTERVALO_PRECIOS_MS` en `appConfig.py`) pide los precios de las tarjetas en pantalla (JSON) y actualiza el precio, la oferta mínima y el tiempo. Si una subasta terminó o la cancelaron, saca la tarjeta. |
| `contadores.js` | Cuenta regresiva real con los segundos que manda Flask (mismo formato hh:mm:ss). |
| `ofertas_fetch.js` | Dashboard: valida la oferta (mismas reglas de `validation_oferta.js`), la envía con fetch y muestra el resultado en el `<small>` del modal. Si sale bien, cierra el modal y actualiza el precio. |
| `inventario_fetch.js` | Inventario: después de que `realizarOferta()` (original) valida y cierra el modal, envía la oferta. Si Flask la rechaza (por ejemplo, saldo insuficiente), reabre el modal con el motivo. También envía la cancelación cuando se toca "Sí". |
| `crear_subasta_fetch.js` | Valida y envía Crear Subasta con `FormData` (necesario para la imagen). Los errores de los campos con `<small>` aparecen ahí; los de los menús y la imagen, con `alert()`, porque esos no tienen `<small>`. |
| `ofertar_pagina.js` | Contador y envío de la página `ofertar.html`. |
| `sidebar_movil.js` | Arregla el panel de Filtros en pantallas de 870 px o menos **sin tocar el CSS**. El CSS original lo ponía flotando en `top: 50px` y por encima de todo, así que tapaba el encabezado y el botón "☰ Filtros" y no se podía cerrar. Ahora, al abrirlo, el script lo ubica justo debajo del botón (también al hacer scroll) y lo cierra al tocar afuera. En pantallas anchas no hace nada. |

## 4. Base de datos (`sql/countervault_flask.sql`)

El script crea una base **nueva**, `countervault_flask`, con las mismas tablas
y columnas que `DB/countervault.sql`. Así la base `countervault` que ya tienen
no se toca. Ajustes:

1. **Claves foráneas de `usuario` dadas vuelta.** En el original, `usuario.id`
   apuntaba a `subasta.usuario_id`, `oferta.usuario_id`, `datos_pago.usuario_id`
   y `transaccion_saldo.usuario_id`. Con eso **no se puede registrar ningún
   usuario nuevo**: MariaDB exige que ya exista una subasta de ese usuario.
   Ahora es al revés: cada tabla apunta a `usuario.id`.
2. **Dos columnas nuevas en `armas`:**
   - `arma`: el modelo (AWP, AK-47, KARAMBIT…), que usan el filtro "Tipos de
     Arma" y Crear Subasta;
   - `floatValor`: el float de la skin, que muestran los modales y usa el slider de Float.
3. **`mail` y `nombreDeUsuario` son UNIQUE**, para que no haya dos cuentas iguales.
4. **Fechas relativas.** Las subastas de ejemplo terminan "dentro de N días"
   (`NOW() + INTERVAL`), porque las fechas originales (junio/julio 2026) ya pasaron.
5. **Datos de ejemplo.** Son los mismos usuarios, armas, países y
   transacciones del script original, con estos cambios:
   - las 6 imágenes de `images/` que no tenían subasta ahora tienen una;
   - las ofertas de ejemplo son de otro usuario (en el original cada usuario
     ofertaba en su propia subasta, algo que la app no permite);
   - se suma un ingreso de $20.000 a cada usuario, porque con los saldos
     originales varios quedaban en negativo y no podían ofertar;
   - los nombres de las armas usan el formato de las tarjetas ("AWP - Asiimov").
6. **`datos_pago` queda vacía.** La tabla existe, pero la app no guarda
   tarjetas. Ver Pendientes.

### 4.1 Conexión con MariaDB (XAMPP)

`mysql-connector-python` (desde la versión 8.0.30) se conecta pidiendo la
collation `utf8mb4_0900_ai_ci`, que existe en MySQL pero **no en MariaDB**, que
es lo que trae XAMPP. MariaDB rechaza la conexión ("Unknown collation") y la app
no puede leer nada. Por eso `_conectar()` ahora pide `utf8mb4_general_ci`, que
existe en los dos y es la misma collation que usan las tablas.

Además, el login distingue los dos casos: si la base no responde, muestra
"No se pudo conectar con la base de datos (ver la terminal)" en lugar de
"Correo o contraseña incorrectos". El detalle del error se imprime en la
terminal donde corre `python run.py`.

## 5. Reglas de funcionamiento (decisiones tomadas)

- **Subastas (dashboard)** muestra las subastas activas de **otros** usuarios.
  Las propias están en **Inventario → Mis Subastas**, porque no se puede
  ofertar en una subasta propia.
- **Subastas Promovidas** son las subastas activas de otros usuarios en las que
  ya ofertaste.
- **Precio de una subasta** = la oferta más alta o, si todavía no hay ofertas,
  el `precioMinimo`. **Oferta mínima** = `precioMinimo` si no hay ofertas, o la
  mejor oferta + $1 (como en el HTML original: $45 → mínimo $46).
- **Para ofertar hay que tener saldo** mayor o igual a la oferta. El saldo
  disponible es la suma de los "Ingreso" menos la de los "Gastos" de
  `transaccion_saldo`, **menos las ofertas reservadas** (ver la sección 8).
- **Una subasta está activa** si su estado es 'Activa' y su `tiempo` (fecha de
  fin) todavía no pasó. Al cancelarla queda en 'Cancelada'.
- **Crear Subasta:** el float tiene que corresponder al estado elegido (por
  ejemplo, Factory New va de 0 a 0.07), el tiempo hh:mm:ss es la duración y la
  imagen puede ser PNG, JPG o GIF de hasta 10 MB. Se guarda en `static/uploads/`
  con un nombre generado (`uploadFile` de la cátedra).
- **Depositar fondos** valida todos los campos y registra un "Ingreso" por el
  monto. **No guarda ningún dato de la tarjeta**, aunque se marque "Guardar
  información de la tarjeta": `nTarjeta` es `int(11)` y no entra un número de
  16 dígitos, y guardar el CVV no se debe hacer nunca.
- **Errores de base de datos:** como en la cátedra, `_mysql_db.py` devuelve
  `None` si falla la consulta y cada ruta responde un mensaje con código 500
  en vez de romperse. Las rutas de fetch responden con códigos 400 / 401 / 500
  y un mensaje que el JavaScript muestra.
- **Si no hay subastas** (o ninguna cumple los filtros), la grilla queda vacía.
  No agregué un mensaje para no sumar elementos al diseño.

## 6. Pendientes y cosas para revisar

- **Contraseñas en texto plano.** Las dejé así para seguir a la cátedra
  (`08_turnos_integrado` dice que `werkzeug.security` es una etapa
  posterior) y a su script, que ya las tenía así. Si lo quieren agregar, son
  dos cambios en `controller.py` y `model.py` (`generate_password_hash` al registrar y
  `check_password_hash` en el login).
- **Recuperar contraseña** no tiene lógica: el formulario no pide el correo y
  no hay envío de mails. Valida como antes y vuelve al login.
- **Cierre de subastas:** cuando una subasta termina, deja de mostrarse. La
  oferta ganadora sigue reservada en el saldo del ganador (no vuelve), pero no
  se le paga al vendedor (no se genera su "Ingreso").
- **Menú "Gloves"**: en el HTML original lista cuchillos (BAYONET, KARAMBIT…),
  así que filtrar por Gloves → KARAMBIT no devuelve nada. Lo dejé como estaba.
- `static/Javascripts/countdowns.js` y `validation_crear_subasta.js` quedaron
  copiados pero no se usan en Flask.

## 7. Cómo lo probé

Sin un MySQL disponible donde trabajé, probé la app con una copia SQLite del
mismo esquema (solo para las pruebas, no se entrega). Probé:

- **Rutas con el cliente de pruebas de Flask (50 casos).** Login correcto e
  incorrecto, registro con errores, usuario o mail repetido, filtros
  combinados, ofertas inválidas, por debajo del mínimo, en una subasta propia
  o sin saldo, precios en vivo, cancelar una subasta propia y una ajena, crear
  una subasta (errores, extensión no permitida, imagen de más de 10 MB),
  depósito, rutas sin sesión y la base de datos caída.
- **En Chromium, haciendo clic en la página real.** Filtros por menú y por
  slider sin recargar, modales que siguen andando después de filtrar, ofertas
  desde el dashboard, desde el inventario y desde `ofertar.html`, precio en
  vivo (otra sesión oferta y la página se actualiza sola), cancelar, crear
  una subasta con imagen y depositar. Sin errores de JavaScript en consola.

Lo único que no se pudo probar acá es la conexión a un MySQL real. Al
ejecutarlo en XAMPP, conviene repetir el recorrido de la sección 5.

## 8. Cambio posterior: ofertar descuenta el saldo

**Qué hace:** cuando ofertás, el saldo del encabezado baja por el monto de la
oferta, en el momento y sin recargar. Si otro usuario te supera, o si el dueño
cancela la subasta, la plata vuelve sola a tu saldo.

**Cómo funciona:** la oferta queda **reservada**. No se escriben filas nuevas
en `transaccion_saldo`: el saldo se calcula restando las ofertas del usuario
que hoy son **la más alta** de una subasta que **no fue cancelada**. Así no
hace falta registrar devoluciones, y vale también para las ofertas que ya
estaban en la base. Si subís tu propia oferta, solo queda reservada la nueva.

**Archivos que cambiaron:**

| Archivo | Cambio |
|---|---|
| `model.py` | `consultar_saldo()` resta las ofertas reservadas. Nueva `buscar_mejor_oferta(subasta_id)`. |
| `controller.py` | `ofertar()`: si la oferta más alta ya es tuya, ese monto cuenta como disponible al subirla. |
| `route.py` | `/subastas/<id>/ofertar` también devuelve `saldo_texto` en el JSON. |
| `templates/_encabezado.html` | Se agregó `id="saldo_encabezado"` al enlace del saldo (solo el atributo; no cambia cómo se ve). |
| `static/js/precios_en_vivo.js` | Nueva `actualizarSaldoEncabezado(datos)`: escribe el saldo nuevo en el encabezado. |
| `static/js/ofertas_fetch.js` y `static/js/inventario_fetch.js` | Llaman a `actualizarSaldoEncabezado(datos)` después de ofertar. |

**Probado:** las 50 pruebas anteriores y 11 nuevas (ofertar baja el saldo,
subir tu propia oferta, que otro te supere, saldo insuficiente, cancelar la
subasta). La consulta del saldo también se probó en el MariaDB de XAMPP.

## 9. Cambio posterior: las subastas de ejemplo no se terminan (modo demostración)

**Problema:** las subastas de ejemplo tienen una fecha de fin contada desde
que se carga la base (`NOW() + INTERVAL ...`). Con los días se vencían y la
página se iba quedando sin armas.

**Qué hace ahora:** cada vez que se abre el Dashboard, el Inventario, la página
de una subasta, o se piden los precios en vivo, las subastas que siguen
**'Activa'** pero ya vencieron reciben una **fecha de fin nueva** (entre 2 y 7
días, según su id, para que no terminen todas juntas). Las **canceladas no se
tocan**. Las ofertas y todo lo demás se conservan.

Se activa y desactiva en `appConfig.py`:

```python
RENOVAR_SUBASTAS_VENCIDAS = True   # False: las subastas terminan de verdad
```

**Archivos que cambiaron:**

| Archivo | Cambio |
|---|---|
| `appConfig.py` | Nueva opción `RENOVAR_SUBASTAS_VENCIDAS`. |
| `model.py` | Nuevas `seleccionar_subastas_vencidas()` (SELECT) y `actualizar_fin_subasta()` (UPDATE con `%s`). |
| `controller.py` | Nueva `renovar_subastas_vencidas()`. La llaman `subastas_dashboard`, `subastas_promovidas`, `mis_subastas`, `obtener_subasta` y `precios_actuales` antes de consultar. |
| `sql/countervault_flask.sql` | Las 14 subastas de ejemplo duran entre 15 y 30 días desde que se carga la base (antes, entre 12 horas y 7 días). |

**Probado:** subastas vencidas a mano vuelven a aparecer con fechas distintas,
una cancelada no se renueva, y una que vence con la página abierta sigue
activa en el precio en vivo. Las pruebas anteriores siguen pasando.

