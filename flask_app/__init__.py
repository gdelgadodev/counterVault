"""CounterVault con Flask.

Estructura:
    run.py        arranca la aplicación
    route.py      rutas de Flask: reciben el pedido y devuelven la respuesta
    controller.py validaciones y reglas del negocio (lo que se decide)
    model.py      consultas SQL a la base (lo que se guarda y se lee)
    appConfig.py  configuración: conexion a MySQL
    _mysql_db.py  funciones genéricas de MySQL
"""
