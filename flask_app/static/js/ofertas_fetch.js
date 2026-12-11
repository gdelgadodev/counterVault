// Dashboard: el botón "Continuar" del modal envía la oferta a Flask con fetch().
// Antes (validation_oferta.js) solo validaba y saltaba a inventory.html.
// Usa las mismas reglas de validación y las funciones setErrorFor() /
// setSuccessFor() de validation_oferta.js. Flask responde JSON.

function validarOfertaDashboard(input, formControl, small) {
    const ofertaValor = input.value.trim();
    const minimo = parseFloat(input.dataset.minimo);
    let esValida = false;

    if (ofertaValor === "") {
        setErrorFor(formControl, small, "El monto no puede estar vacío");
    } else if (!/^\d+(\.\d{1,2})?$/.test(ofertaValor)) {
        setErrorFor(formControl, small, "Solo se permiten números");
    } else if (parseFloat(ofertaValor) < minimo) {
        setErrorFor(formControl, small, "El monto mínimo es $" + input.dataset.minimo);
    } else {
        esValida = true;
    }

    return esValida;
}


async function enviarOferta(boton, modal, input, formControl, small) {
    const datosFormulario = new FormData();
    const tarjeta = boton.closest(".armaOfertar");
    let respuesta;
    let datos;

    datosFormulario.append("oferta", input.value.trim());
    boton.disabled = true;

    try {
        respuesta = await fetch("/subastas/" + boton.dataset.id + "/ofertar", {
            method: "POST",
            body: datosFormulario,
        });
        datos = await respuesta.json();

        if (datos["precio_texto"] !== undefined) {
            actualizarTarjeta(tarjeta, datos);
        }

        if (datos["exito"]) {
            setSuccessFor(formControl, small);
            small.innerText = datos["mensaje"];
            input.value = "";
            // Se cierra el modal, igual que botonAgregarOferta.js con "Cerrar".
            modal.closest(".modal-container").classList.remove("show");
        } else {
            setErrorFor(formControl, small, datos["mensaje"]);
        }
    } catch (error) {
        setErrorFor(formControl, small, "No se pudo conectar con el servidor.");
        console.log(error);
    }

    boton.disabled = false;
}


// Se llama desde onclick="return ofertarConFetch(this)".
function ofertarConFetch(boton) {
    const modal = document.getElementById(boton.dataset.modal);
    const input = modal.querySelector("input[type='text']");
    const formControl = modal.querySelector(".form-control");
    const small = modal.querySelector(".form-control small");

    if (validarOfertaDashboard(input, formControl, small)) {
        enviarOferta(boton, modal, input, formControl, small);
    }

    return false;
}


// Cuando filtros_fetch.js reemplaza las tarjetas, las nuevas no tienen los
// eventos que botonAgregarOferta.js agregó al cargar la página.
// Esta función se los agrega usando las MISMAS funciones de ese archivo.
function prepararTarjetas(contenedor) {
    const botonesAbrir = contenedor.querySelectorAll(".open");
    const botonesCerrarModal = contenedor.querySelectorAll(".close");
    const fondosModal = contenedor.querySelectorAll(".modal-container");

    for (let indice = 0; indice < botonesAbrir.length; indice += 1) {
        botonesAbrir[indice].addEventListener("click", encontrarBoton_show);
    }

    for (let indice = 0; indice < botonesCerrarModal.length; indice += 1) {
        botonesCerrarModal[indice].addEventListener("click", encontrarBoton_cerrar);
    }

    for (let indice = 0; indice < fondosModal.length; indice += 1) {
        fondosModal[indice].addEventListener("click", cierraModal);
    }
}
