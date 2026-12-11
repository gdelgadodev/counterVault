"""CounterVault con Flask.

Estructura (cada archivo tiene una sola responsabilidad):
    run.py        arranca la aplicación
    route.py      rutas de Flask: reciben el pedido y devuelven la respuesta
    controller.py validaciones y reglas del negocio (lo que se decide)
    model.py      consultas SQL a la base (lo que se guarda y se lee)
    appConfig.py  configuración: conexión a MySQL y valores ajustables
    _mysql_db.py  funciones genéricas de MySQL (de la cátedra)
"""
