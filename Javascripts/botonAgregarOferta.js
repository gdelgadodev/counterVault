var botonesOpen = document.getElementsByClassName('open');
var botonesCerrar = document.getElementsByClassName('close');

for (var i = 0; i < botonesOpen.length; i++) {
    botonesOpen[i].addEventListener('click', function() {
        // Buscar el modal-container más cercano
        var padre = this.parentElement;
        var modal = null;
        
        // Subir hasta encontrar el modal-container
        while (padre && !modal) {
            modal = padre.getElementsByClassName('modal-container')[0];
            if (modal) break;
            padre = padre.parentElement;
        }
        
        if (modal) {
            modal.classList.add('show');
        }
    });
}

for (var i = 0; i < botonesCerrar.length; i++) {
    botonesCerrar[i].addEventListener('click', function() {
        // Buscar hacia arriba hasta encontrar modal-container
        var elemento = this;
        while (elemento && !elemento.classList.contains('modal-container')) {
            elemento = elemento.parentElement;
        }
        
        if (elemento) {
            elemento.classList.remove('show');
        }
    });
}

// Click fuera del modal
var modales = document.getElementsByClassName('modal-container');
for (var i = 0; i < modales.length; i++) {
    modales[i].addEventListener('click', function(e) {
        if (e.target === this) {
            this.classList.remove('show');
        }
    });
}