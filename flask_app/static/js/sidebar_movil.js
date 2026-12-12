// Panel de Filtros en pantallas angostas (870 px o menos).
// Usa las funciones de Javascripts/filtros.js (ocultarSidebar).

const botonFiltrosMovil = document.querySelector(".btn-toggle-sidebar");
const panelFiltrosMovil = document.getElementById("sidebar");


function panelEsFlotante() {
    return window.getComputedStyle(panelFiltrosMovil).position === "fixed";
}


function ubicarPanelFiltros() {
    let borde;

    if (panelFiltrosMovil.classList.contains("abierto") && panelEsFlotante()) {
        borde = Math.max(0, Math.round(botonFiltrosMovil.getBoundingClientRect().bottom));
        panelFiltrosMovil.style.top = borde + "px";
        panelFiltrosMovil.style.maxHeight = "calc(100vh - " + borde + "px)";

        if (window.innerWidth <= 600) {
            panelFiltrosMovil.style.height = "calc(100vh - " + borde + "px)";
        } else {
            panelFiltrosMovil.style.height = "";
        }
    } else {
        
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
    botonFiltrosMovil.addEventListener("click", ubicarPanelFiltros);
    window.addEventListener("scroll", ubicarPanelFiltros);
    window.addEventListener("resize", ubicarPanelFiltros);
    document.addEventListener("click", cerrarFiltrosAlTocarAfuera);
}


iniciarSidebarMovil();
