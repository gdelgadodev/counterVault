var botonesCancelar = document.getElementsByClassName('cancel');
var botonesConfirmar = document.getElementsByClassName('confirm');
var botonesCancelarModal = document.getElementsByClassName('cancel-modal');

function muestraConfirmModal() {
    // busco el confirmation-modal mas cercano
    var padre = this.parentElement;
    var confirmModal = null;
    
    //subo hasta encontrar el confirmation-modal
    while (padre && !confirmModal) {
        confirmModal = padre.getElementsByClassName('confirmation-modal')[0];
        padre = padre.parentElement;
    }
    
    if (confirmModal) {
        confirmModal.classList.add('show');
    }
}

for (var i = 0; i < botonesCancelar.length; i++) {
    botonesCancelar[i].addEventListener('click', muestraConfirmModal);
}

function ocultaConfirmModal() {
    // busco para arriba hasta encontrar confirmation-modal
    var elemento = this;
    while (elemento && !elemento.classList.contains('confirmation-modal')) {
        elemento = elemento.parentElement;
    }
    
    if (elemento) {
        elemento.classList.remove('show');
    }

    console.log('Subasta cancelada');
}

for (var i = 0; i < botonesConfirmar.length; i++) {
    botonesConfirmar[i].addEventListener('click', ocultaConfirmModal);
}

//Click en cancelar
function ocultaConfirmModalSinLog() {
    // busco para arriba hasta encontrar confirmation-modal
    var elemento = this;
    while (elemento && !elemento.classList.contains('confirmation-modal')) {
        elemento = elemento.parentElement;
    }
    
    if (elemento) {
        elemento.classList.remove('show');
    }
}

for (var i = 0; i < botonesCancelarModal.length; i++) {
    botonesCancelarModal[i].addEventListener('click', ocultaConfirmModalSinLog);
}

function cierraConfirmModalFuera(e) {
    if (e.target === this) {
        this.classList.remove('show');
    }
}

var confirmModales = document.getElementsByClassName('confirmation-modal');
for (var i = 0; i < confirmModales.length; i++) {
    confirmModales[i].addEventListener('click', cierraConfirmModalFuera);
}
