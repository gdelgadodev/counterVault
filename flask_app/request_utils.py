from flask import request


def getRequest():
    datos = {}

    if request.method == "GET":
        origen = request.args
    else:
        origen = request.form

    for campo in origen.keys():
        valores = origen.getlist(campo)
        if len(valores) == 1:
            datos[campo] = valores[0]
        else:
            datos[campo] = valores

    return datos
