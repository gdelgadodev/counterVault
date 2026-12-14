function actualizarTarjeta(tarjeta, datos) {
    const inputDashboard = tarjeta.querySelector(".modal input[type='text']");
    const inputInventario = tarjeta.querySelector(".oferta-input");
    const precioModal = tarjeta.querySelector(".precio-mostrar");

    tarjeta.dataset.precio = datos["precio_texto"];

    if (datos["segundos"] !== undefined) {
        tarjeta.dataset.segundos = datos["segundos"];
    }

    //modal dashboard
    if (inputDashboard !== null) {
        inputDashboard.placeholder = "Oferta mínima: $" + datos["oferta_minima_texto"];
        inputDashboard.dataset.minimo = datos["oferta_minima"];
    }

    //modal inventario
    if (inputInventario !== null) {
        inputInventario.min = datos["oferta_minima_texto"];
        inputInventario.placeholder = "$" + datos["oferta_minima_texto"];
        inputInventario.closest(".oferta-item").querySelector("label").textContent = "Tu Oferta (mínimo: $" + datos["oferta_minima_texto"] + "):";
    }

    if (precioModal !== null) {
        precioModal.textContent = datos["precio_texto"];
    }
}

function actualizarSaldoEncabezado(datos) {
    const enlaceSaldo = document.getElementById("saldo_encabezado");

    if (enlaceSaldo !== null && datos["saldo_texto"] !== undefined) {
        enlaceSaldo.textContent = "Saldo: " + datos["saldo_texto"];
    }
}

async function consultarPrecios() {
    const tarjetas = document.querySelectorAll(".armaOfertar[data-id]");
    const ids = [];
    let respuesta;
    let datos;

    for (let indice = 0; indice < tarjetas.length; indice += 1) {
        ids.push(tarjetas[indice].dataset.id);
    }

    if (ids.length === 0) {
        return;
    }

    try {
        respuesta = await fetch("/subastas/precios?ids=" + ids.join(","));

        if (!respuesta.ok) {
            throw new Error("No se pudieron consultar los precios.");
        }

        datos = await respuesta.json();

        for (let indice = 0; indice < datos["precios"].length; indice += 1) {
            const precio = datos["precios"][indice];
            const tarjeta = document.querySelector(".armaOfertar[data-id='" + precio["id"] + "']");

            if (tarjeta !== null && precio["activa"]) {
                actualizarTarjeta(tarjeta, precio);
            } else if (tarjeta !== null) {
                tarjeta.remove();
            }
        }
    } catch (error) {
        console.log(error);
    }
}


setInterval(consultarPrecios, INTERVALO_PRECIOS);
