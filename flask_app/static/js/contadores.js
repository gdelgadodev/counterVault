// Reemplaza a Javascripts/countdowns.js en las páginas de Flask.
// countdowns.js inventaba un tiempo al azar; acá cada tarjeta trae de Flask
// los segundos que le quedan (data-segundos) y el precio actual (data-precio).
// precios_en_vivo.js actualiza esos dos datos cada pocos segundos.

function agregarCeroContador(numero) {
    let texto = String(numero);

    if (numero < 10) {
        texto = "0" + numero;
    }

    return texto;
}


function formatearTiempo(segundos) {
    const horas = Math.floor(segundos / 3600);
    const minutos = Math.floor((segundos % 3600) / 60);
    const resto = segundos % 60;
    const texto = agregarCeroContador(horas) + ":" + agregarCeroContador(minutos) + ":" + agregarCeroContador(resto);
    return texto;
}


function actualizarContador(tarjeta) {
    const parrafo = tarjeta.querySelector(".PrecioTiempoArma p");
    let segundos = parseInt(tarjeta.dataset.segundos, 10);

    if (segundos > 0) {
        segundos = segundos - 1;
    }

    tarjeta.dataset.segundos = segundos;
    parrafo.textContent = tarjeta.dataset.precio + " " + formatearTiempo(segundos);
}


function actualizarTodosLosContadores() {
    // Se buscan las tarjetas en cada vuelta porque los filtros pueden cambiarlas.
    const tarjetas = document.querySelectorAll(".armaOfertar[data-segundos]");

    for (let indice = 0; indice < tarjetas.length; indice += 1) {
        actualizarContador(tarjetas[indice]);
    }
}


setInterval(actualizarTodosLosContadores, 1000);
