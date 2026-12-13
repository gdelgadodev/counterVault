// Inventario: envía con fetch() las ofertas de "Subastas Promovidas" y las
// cancelaciones de "Mis Subastas". Flask responde JSON.
//
// Los archivos originales siguen funcionando igual:
// - botonInventarioOferta.js valida la oferta y cierra el modal (realizarOferta).
// - botonCancelarSubasta.js cierra la confirmación al tocar "Sí".
// Este archivo agrega un segundo evento a esos mismos botones que, después
// de lo anterior, avisa a Flask.

async function enviarOfertaInventario(evento) {
    const boton = evento.currentTarget;
    const tarjeta = boton.closest(".armaOfertar");
    const contenedorModal = boton.closest(".modal-container");
    const input = contenedorModal.querySelector(".oferta-input");
    const formControl = input.parentElement;
    const small = formControl.querySelector("small");
    const datosFormulario = new FormData();
    let respuesta;
    let datos;

    // realizarOferta() deja la clase "exito" solo si la oferta es válida.
    if (formControl.className !== "form-control exito") {
        return;
    }

    datosFormulario.append("oferta", input.value.trim());

    try {
        respuesta = await fetch("/subastas/" + tarjeta.dataset.id + "/ofertar", {
            method: "POST",
            body: datosFormulario,
        });
        datos = await respuesta.json();

        if (datos["precio_texto"] !== undefined) {
            actualizarTarjeta(tarjeta, datos);
        }

        actualizarSaldoEncabezado(datos);

        if (datos["exito"]) {
            input.value = "";
            formControl.className = "form-control";
        } else {
            // Flask rechazó la oferta: se vuelve a abrir el modal con el motivo.
            contenedorModal.classList.add("show");
            setErrorFor(formControl, small, datos["mensaje"]);
        }
    } catch (error) {
        contenedorModal.classList.add("show");
        setErrorFor(formControl, small, "No se pudo conectar con el servidor.");
        console.log(error);
    }
}


async function cancelarSubastaConFetch(evento) {
    const tarjeta = evento.currentTarget.closest(".armaOfertar");
    let respuesta;
    let datos;

    try {
        respuesta = await fetch("/subastas/" + tarjeta.dataset.id + "/cancelar", {
            method: "POST",
        });
        datos = await respuesta.json();

        if (datos["exito"]) {
            tarjeta.remove();
        } else {
            alert(datos["mensaje"]);
        }
    } catch (error) {
        alert("No se pudo conectar con el servidor.");
        console.log(error);
    }
}


function agregarEventos(elementos, nombreEvento, funcion) {
    for (let indice = 0; indice < elementos.length; indice += 1) {
        elementos[indice].addEventListener(nombreEvento, funcion);
    }
}


// Cuando filtros_fetch.js reemplaza las tarjetas, las nuevas no tienen los
// eventos que los archivos originales agregaron al cargar la página.
// Se agregan usando las MISMAS funciones de esos archivos y, después, las de acá.
function prepararTarjetas(contenedor) {
    agregarEventos(contenedor.querySelectorAll(".open"), "click", abrirModal);
    agregarEventos(contenedor.querySelectorAll(".close-oferta"), "click", cerrarModal);
    agregarEventos(contenedor.querySelectorAll(".btn-cancelar-oferta"), "click", cerrarModal);
    agregarEventos(contenedor.querySelectorAll(".btn-ofertar"), "click", realizarOferta);
    agregarEventos(contenedor.querySelectorAll(".modal-container"), "click", cerrarAlHacerClickAfuera);
    agregarEventos(contenedor.querySelectorAll(".cancel"), "click", muestraConfirmModal);
    agregarEventos(contenedor.querySelectorAll(".confirm"), "click", ocultaConfirmModal);
    agregarEventos(contenedor.querySelectorAll(".cancel-modal"), "click", ocultaConfirmModalSinLog);
    agregarEventos(contenedor.querySelectorAll(".confirmation-modal"), "click", cierraConfirmModalFuera);
    agregarEventosFetch(contenedor);
}


function agregarEventosFetch(contenedor) {
    agregarEventos(contenedor.querySelectorAll(".btn-ofertar"), "click", enviarOfertaInventario);
    agregarEventos(contenedor.querySelectorAll(".confirm"), "click", cancelarSubastaConFetch);
}


// Las tarjetas que vienen con la página ya tienen los eventos originales:
// solo se agregan los de fetch().
agregarEventosFetch(document);
