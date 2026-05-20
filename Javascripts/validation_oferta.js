const oferta = document.getElementById('ofertaUsuario')

function validateOferta(button) {

    const modalId = button.getAttribute('data-modal');
    const modal = document.getElementById(modalId);

    const input = modal.querySelector('input[type="text"]');
    const formControl = modal.querySelector('.form-control');
    const small = modal.querySelector('.form-control small');

    const ofertaValor = input.value.trim();
    const placeholderText = input.getAttribute('placeholder') || '';
    const matchMin = placeholderText.match(/\$([0-9]+(\.[0-9]+)?)/); //signo pesos, parte entera(uno o mas digitos), parte decimal(uno o mas digitos)
    const minPrice = matchMin ? parseFloat(matchMin[1]) : 0;
 
    var isValid = true;
 
    if (ofertaValor === '') {
        setErrorFor(formControl, small,'El monto no puede estar vacío');
        isValid = false;
    } else if (!/^\d+(\.\d{1,2})?$/.test(ofertaValor)) {
        setErrorFor(formControl, small,'Solo se permiten números');
        isValid = false;
    } else if (parseFloat(ofertaValor) < minPrice) {
        setErrorFor(formControl, small,`El monto mínimo es $${minPrice}`);
        isValid = false;
    } else {
        setSuccessFor(formControl,small);
    }

    if(isValid){
        window.location.href = 'inventory.html'
    }
 
    return isValid;
}

function setErrorFor(formControl,small, message) {
    small.innerText = message;
    formControl.className = 'form-control error';
}
 
function setSuccessFor(formControl,small) {
    small.innerText = '';
    formControl.className = 'form-control exito';
}