var botonesCancelar = document.getElementsByClassName('cancel');
var botonesConfirmar = document.getElementsByClassName('confirm');
var botonesCancelarConfirm = document.getElementsByClassName('cancel-confirm');

for (var i = 0; i < botonesCancelar.length; i++) {
    botonesCancelar[i].addEventListener('click', function() {
        // Buscar el confirmation-modal más cercano
        var padre = this.parentElement;
        var confirmModal = null;
        
        // Subir hasta encontrar el confirmation-modal
        while (padre && !confirmModal) {
            confirmModal = padre.getElementsByClassName('confirmation-modal')[0];
            if (confirmModal) break;
            padre = padre.parentElement;
        }
        
        if (confirmModal) {
            confirmModal.classList.add('show');
        }
    });
}

for (var i = 0; i < botonesConfirmar.length; i++) {
    botonesConfirmar[i].addEventListener('click', function() {
        // Buscar hacia arriba hasta encontrar confirmation-modal
        var elemento = this;
        while (elemento && !elemento.classList.contains('confirmation-modal')) {
            elemento = elemento.parentElement;
        }
        
        if (elemento) {
            elemento.classList.remove('show');
        }
        // Aquí se puede agregar lógica para eliminar el item
        console.log('Subasta cancelada');
    });
}

for (var i = 0; i < botonesCancelarConfirm.length; i++) {
    botonesCancelarConfirm[i].addEventListener('click', function() {
        // Buscar hacia arriba hasta encontrar confirmation-modal
        var elemento = this;
        while (elemento && !elemento.classList.contains('confirmation-modal')) {
            elemento = elemento.parentElement;
        }
        
        if (elemento) {
            elemento.classList.remove('show');
        }
    });
}

// Click fuera del modal de confirmación
var confirmModales = document.getElementsByClassName('confirmation-modal');
for (var i = 0; i < confirmModales.length; i++) {
    confirmModales[i].addEventListener('click', function(e) {
        if (e.target === this) {
            this.classList.remove('show');
        }
    });
}
