async function enviarOfertaInventario(evento) {
    const boton = evento.currentTarget;
    const tarjeta = boton.closest(".armaOfertar");
    const contenedorModal = boton.closest(".modal-container");
    const input = contenedorModal.querySelector(".oferta-input");
    const formControl = input.parentElement;
    const small = formControl.querySelector("small");
    const datosFormulario = new FormData(); //los datos del arma con la imagen
    let respuesta;
    let datos;

    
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

agregarEventosFetch(document);
