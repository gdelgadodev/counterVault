// Panel de Filtros en pantallas angostas (870 px o menos).
//
// En ese ancho, dashboard.css / inventory.css ponen el panel flotando
// (position: fixed) en top: 50px y por encima de todo, así que tapaba el
// encabezado y el propio botón "☰ Filtros", y no se podía cerrar.
//
// Este archivo NO modifica ningún .css. Cuando el panel está abierto y en modo
// flotante, lo ubica justo debajo del botón "☰ Filtros" y le ajusta el alto.
// También lo cierra al tocar fuera del panel. En pantallas anchas el panel no
// es flotante y este archivo no hace nada.
// Usa las funciones de Javascripts/filtros.js (ocultarSidebar).

const botonFiltrosMovil = document.querySelector(".btn-toggle-sidebar");
const panelFiltrosMovil = document.getElementById("sidebar");


function panelEsFlotante() {
    return window.getComputedStyle(panelFiltrosMovil).position === "fixed";
}


function ubicarPanelFiltros() {
    let borde;

    if (panelFiltrosMovil.classList.contains("abierto") && panelEsFlotante()) {
        // Borde inferior del botón "☰ Filtros" en la pantalla.
        borde = Math.max(0, Math.round(botonFiltrosMovil.getBoundingClientRect().bottom));
        panelFiltrosMovil.style.top = borde + "px";
        panelFiltrosMovil.style.maxHeight = "calc(100vh - " + borde + "px)";

        // En 600 px o menos el CSS usa height (alto fijo) además de max-height.
        if (window.innerWidth <= 600) {
            panelFiltrosMovil.style.height = "calc(100vh - " + borde + "px)";
        } else {
            panelFiltrosMovil.style.height = "";
        }
    } else {
        // Panel cerrado o pantalla ancha: vuelve a lo que dice el CSS.
        panelFiltrosMovil.style.top = "";
        panelFiltrosMovil.style.maxHeight = "";
        panelFiltrosMovil.style.height = "";
    }
}


function cerrarFiltrosAlTocarAfuera(evento) {
    const tocoElPanel = panelFiltrosMovil.contains(evento.target);
    const tocoElBoton = botonFiltrosMovil.contains(evento.target);

    if (panelFiltrosMovil.classList.contains("abierto") && panelEsFlotante() && !tocoElPanel && !tocoElBoton) {
        ocultarSidebar();
        ubicarPanelFiltros();
    }
}


function iniciarSidebarMovil() {
    // filtros.js ya abre y cierra el panel con este botón; después de eso se ubica.
    botonFiltrosMovil.addEventListener("click", ubicarPanelFiltros);
    window.addEventListener("scroll", ubicarPanelFiltros);
    window.addEventListener("resize", ubicarPanelFiltros);
    document.addEventListener("click", cerrarFiltrosAlTocarAfuera);
}


iniciarSidebarMovil();
