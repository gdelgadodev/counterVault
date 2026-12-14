const filtrosElegidos = {
    estado: "",
    tipo: "",
    arma: "",
    rareza: "",
};

const listasFiltro = document.querySelectorAll("#sidebar ul.select");
const sliderPrecioFiltro = document.querySelector("#price_slider");
const sliderFloatFiltro = document.querySelector("#float_slider");

//se fija si esta parado en inventario o subastas
function contenedorDeTarjetas() {
    let contenedor = document.querySelector(".showroom .container");

    if (document.querySelector(".showroom-section") !== null) {
        contenedor = document.querySelector(".showroom");
    }

    return contenedor;
}

//te arma una url con los filtros aplicados "traducidos" para que la pagina los entienda
function armarUrlFiltros() {
    let vista = "dashboard";
    let url;

    if (document.querySelector(".showroom-section") !== null) {
        vista = "inventario";
    }

    url = "/subastas/filtrar?vista=" + vista;
    url = url + "&estado=" + encodeURIComponent(filtrosElegidos.estado);
    url = url + "&tipo=" + encodeURIComponent(filtrosElegidos.tipo);
    url = url + "&arma=" + encodeURIComponent(filtrosElegidos.arma);
    url = url + "&rareza=" + encodeURIComponent(filtrosElegidos.rareza);
    url = url + "&precio_max=" + sliderPrecioFiltro.value;
    url = url + "&float_max=" + sliderFloatFiltro.value;
    return url;
}

//espera a que se arme la url, se pasa a html y usa las tarjetas que cumplan con los filtros
async function consultarFiltros() {
    const contenedor = contenedorDeTarjetas();
    let respuesta;
    let html;

    try {
        respuesta = await fetch(armarUrlFiltros());

        if (!respuesta.ok) {
            throw new Error("No se pudieron filtrar las subastas.");
        }

        html = await respuesta.text();
        contenedor.innerHTML = html;
        prepararTarjetas(contenedor);
    } catch (error) {
        console.log(error);
    }
}

//selecciono los filtros y se dejan marcados
function guardarOpcion(numeroLista, enlace) {
    const texto = enlace.textContent.trim();
    const itemEnlace = enlace.parentElement;
    let textoVisible = texto;

    if (numeroLista === 0) {
        filtrosElegidos.estado = texto;

        if (texto === "All tiers") {
            filtrosElegidos.estado = "";
        }
    } else if (numeroLista === 1) {
        if (itemEnlace.querySelector("ul") !== null) {
            // Se eligió una categoría completa (Rifles, Knives...).
            filtrosElegidos.tipo = texto;
            filtrosElegidos.arma = "";
        } else {
            // Se eligió un arma: la categoría es el primer enlace del <li> padre.
            filtrosElegidos.tipo = itemEnlace.parentElement.parentElement.querySelector("a").textContent.trim();
            filtrosElegidos.arma = texto;

            if (texto.startsWith("All ")) {
                filtrosElegidos.arma = "";
                textoVisible = filtrosElegidos.tipo;
            }
        }
    } else {
        filtrosElegidos.rareza = texto;

        if (texto === "Todas las rarezas") {
            filtrosElegidos.rareza = "";
        }
    }

    if (texto === "All tiers" || texto === "Todas las rarezas") {
        textoVisible = "Seleccione...";
    }

    return textoVisible;
}

//cuando elijo uno, hace que la pag no se actualice y guarda la opcion con lo elegido
function elegirOpcionFiltro(evento) {
    const enlace = evento.currentTarget;
    const lista = enlace.closest("ul.select");
    const enlaceTitulo = lista.querySelector("li > a");
    let numeroLista = 0;

    evento.preventDefault();

    for (let indice = 0; indice < listasFiltro.length; indice += 1) {
        if (listasFiltro[indice] === lista) {
            numeroLista = indice;
        }
    }

    if (enlace !== enlaceTitulo) {
        // El "Seleccione..." pasa a mostrar la opción elegida.
        enlaceTitulo.textContent = guardarOpcion(numeroLista, enlace);
        consultarFiltros();
    }
}

function iniciarFiltros() {
    const enlaces = document.querySelectorAll("#sidebar ul.select a");

    for (let indice = 0; indice < enlaces.length; indice += 1) {
        enlaces[indice].addEventListener("click", elegirOpcionFiltro);
    }

    sliderPrecioFiltro.addEventListener("change", consultarFiltros);
    sliderFloatFiltro.addEventListener("change", consultarFiltros);
}


iniciarFiltros();
