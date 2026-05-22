
var botonesOpen = document.getElementsByClassName('open');
var botonesCerrar = document.getElementsByClassName('close-oferta');
var botonesCancelar = document.getElementsByClassName('btn-cancelar-oferta');
var botonesOfertar = document.getElementsByClassName('btn-ofertar');

// Función para abrir el modal
function abrirModal() {
    // busco el modal-container más cercano
    var padre = this.parentElement;
    var modal = null;
    
    // subo hasta encontrar el modal-container
    while (padre && !modal) {
        modal = padre.getElementsByClassName('modal-container')[0];
        padre = padre.parentElement;
    }
    
    if (modal) {
        modal.classList.add('show');
    }
}

// Agregar evento click a todos los botones open
for (var i = 0; i < botonesOpen.length; i++) {
    botonesOpen[i].addEventListener('click', abrirModal);
}

// Función para cerrar el modal
function cerrarModal() {
    // busco para arriba hasta encontrar modal-container
    var elemento = this;
    while (elemento && !elemento.classList.contains('modal-container')) {
        elemento = elemento.parentElement;
    }
    
    if (elemento) {
        elemento.classList.remove('show');
    }
}

// Agregar evento click a todos los botones close
for (var i = 0; i < botonesCerrar.length; i++) {
    botonesCerrar[i].addEventListener('click', cerrarModal);
}

// Agregar evento click a los botones cancelar
for (var i = 0; i < botonesCancelar.length; i++) {
    botonesCancelar[i].addEventListener('click', cerrarModal);
}

// Función para ofertar
function realizarOferta() {
    // busca el input de oferta más cercano
    var padre = this.parentElement;
    var input = null;
    var encontrado = false
    
    // busco hacia arriba hasta encontrar el input
    while (padre && !encontrado) {
        input = padre.getElementsByClassName('oferta-input')[0]
        encontrado = input
        padre = padre.parentElement
    }
    
    var isValid = true
    
    if (input) {
        var ofertaValor = input.value.trim();
        var minimo = input.getAttribute('min')
        var formControl = input.parentElement
        var small = formControl.querySelector('small')
        
        if (ofertaValor === '') {
            setErrorFor(formControl, small, 'El monto no puede estar vacío');
            isValid = false;
        } else if (!/^\d+(\.\d{1,2})?$/.test(ofertaValor)) {
            setErrorFor(formControl, small, 'Solo se permiten números');
            isValid = false;
        } else if (parseFloat(ofertaValor) < parseFloat(minimo)) {
            setErrorFor(formControl, small, 'El monto mínimo es $' + minimo);
            isValid = false;
        } else {
            setSuccessFor(formControl, small);
        }
        
        if (isValid) {
            cerrarModal.call(this);
            
        }
    }
}

function setErrorFor(formControl, small, message) {
    small.innerText = message;
    formControl.className = 'form-control error';
}

function setSuccessFor(formControl, small) {
    small.innerText = '';
    formControl.className = 'form-control exito';
}

// Agregar evento click a todos los botones ofertar
for (var i = 0; i < botonesOfertar.length; i++) {
    botonesOfertar[i].addEventListener('click', realizarOferta);
}

// Función para cerrar modal al hacer clic fuera de él
function cerrarAlHacerClickAfuera(e) {
    if (e.target === this) {
        this.classList.remove('show');
    }
}

// Agregar evento click fuera del modal
var modalContainers = document.getElementsByClassName('modal-container');
for (var i = 0; i < modalContainers.length; i++) {
    modalContainers[i].addEventListener('click', cerrarAlHacerClickAfuera);
}
