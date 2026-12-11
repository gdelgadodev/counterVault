// Página ofertar.html: cuenta regresiva real y envío de la oferta con fetch().
// Flask responde JSON; si la oferta se registra, se pasa al inventario.

const tiempoRestante = document.querySelector("[data-segundos]");
const inputOferta = document.querySelector("#offer_price");


function dosCifras(numero) {
    let texto = String(numero);

    if (numero < 10) {
        texto = "0" + numero;
    }

    return texto;
}


function actualizarTiempoRestante() {
    let segundos = parseInt(tiempoRestante.dataset.segundos, 10);

    if (segundos > 0) {
        segundos = segundos - 1;
    }

    tiempoRestante.dataset.segundos = segundos;
    tiempoRestante.textContent = "Tiempo Restante: " + dosCifras(Math.floor(segundos / 3600)) + ":"
        + dosCifras(Math.floor((segundos % 3600) / 60)) + ":" + dosCifras(segundos % 60);
}


async function enviarOfertaPagina(enlace) {
    const datosFormulario = new FormData();
    let respuesta;
    let datos;

    datosFormulario.append("oferta", inputOferta.value.trim());

    try {
        respuesta = await fetch("/subastas/" + enlace.dataset.id + "/ofertar", {
            method: "POST",
            body: datosFormulario,
        });
        datos = await respuesta.json();

        if (datos["exito"]) {
            window.location.href = enlace.href;
        } else {
            alert(datos["mensaje"]);
        }
    } catch (error) {
        alert("No se pudo conectar con el servidor.");
        console.log(error);
    }
}


// Se llama desde onclick="return ofertarDesdePagina(this)".
function ofertarDesdePagina(enlace) {
    if (inputOferta.value.trim() === "") {
        alert("El monto no puede estar vacío");
    } else {
        enviarOfertaPagina(enlace);
    }

    return false;
}


setInterval(actualizarTiempoRestante, 1000);
