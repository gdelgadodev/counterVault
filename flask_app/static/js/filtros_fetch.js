// Filtros del sidebar con fetch(). Al elegir una opción de Estado, Tipos de
// Arma o Rareza, o al soltar un slider, se piden a Flask las subastas que
// cumplen los filtros. Flask responde HTML parcial (las tarjetas armadas con
// Jinja) y acá solo se inserta en la página.
// filtros.js (original) sigue mostrando el valor de los sliders y abriendo el sidebar.

const filtrosElegidos = {
    estado: "",
    tipo: "",
    arma: "",
    rareza: "",
};
const listasFiltro = document.querySelectorAll("#sidebar ul.select");
const sliderPrecioFiltro = document.querySelector("#price_slider");
const sliderFloatFiltro = document.querySelector("#float_slider");


// En el inventario hay dos secciones; en el dashboard, una sola lista.
function contenedorDeTarjetas() {
    let contenedor = document.querySelector(".showroom .container");

    if (document.querySelector(".showroom-section") !== null) {
        contenedor = document.querySelector(".showroom");
    }

    return contenedor;
}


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
        // Las tarjetas nuevas necesitan sus eventos (abrir modal, ofertar...).
        prepararTarjetas(contenedor);
    } catch (error) {
        console.log(error);
    }
}


// Guarda la opción elegida según la lista (0 = Estado, 1 = Tipos de Arma, 2 = Rareza).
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


function elegirOpcionFiltro(evento) {
    const enlace = evento.currentTarget;
    const lista = enlace.closest("ul.select");
    const enlaceTitulo = lista.querySelector("li > a");
    let numeroLista = 0;

    // Los enlaces tienen href="": sin esto la página se recargaría.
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

    // "change" ocurre al soltar el slider (filtros.js ya usa "input" para el número).
    sliderPrecioFiltro.addEventListener("change", consultarFiltros);
    sliderFloatFiltro.addEventListener("change", consultarFiltros);
}


iniciarFiltros();
