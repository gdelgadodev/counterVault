const precio = document.getElementById('precio_crear_subasta');
const float = document.getElementById('float_crear_subasta');
const pattern = document.getElementById('pattern_crear_subasta');
const tiempo = document.getElementById('TiempoSubasta');

function validateForm() {
    const precioValor = precio.value.trim();
    const floatValor = float.value.trim();
    const patternValor = pattern.value.trim();

    var isValid = true;

    if(precioValor === '' || isNaN(precioValor) || parseFloat(precioValor) <= 0) {
        setErrorFor(precio, 'El precio no puede estar vacío; debe ser un número y mayor que 0');
        isValid = false;
    }
    else {
        setSuccessFor(precio);
    }

    if(floatValor === '' || isNaN(floatValor) || parseFloat(floatValor) < 0 || parseFloat(floatValor) >= 1) {
        setErrorFor(float, 'El float no puede estar vacío; debe ser un número mayor que 0 y menor que 1');
        isValid = false;
    }
    else {
        setSuccessFor(float);
    }

    if(patternValor === '' || isNaN(patternValor) || parseFloat(patternValor) <= 0 || parseFloat(patternValor) >= 1000) {
        setErrorFor(pattern, 'El pattern no puede estar vacío y debe ser un numero mayor que 0 y menor que 1000');
        isValid = false;
    }
    else {
        setSuccessFor(pattern);
    }

    const tiempoValor = tiempo.value.trim();
    if(tiempoValor === '' || !esHoraValida(tiempoValor)) {
        setErrorFor(tiempo, 'El tiempo debe estar en formato hh:mm:ss');
        isValid = false;
    }
    else {
        setSuccessFor(tiempo);
    }

    return isValid;
}

function setErrorFor(input, message) {
    const formControl = input.parentElement;
    const small = formControl.querySelector('small');
    small.innerText = message;
    formControl.className = 'form-control error';
}

function setSuccessFor(input) {
    const formControl = input.parentElement;
    formControl.className = 'form-control exito';
}

/*Función para validar formato de hora hh:mm:ss*/
function esHoraValida(hora) {
    return /^([0-1]?[0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]$/.test(hora);
}