const oferta = document.getElementById('ofertaUsuario')
const formControl = document.getElementsByClassName('modal-container').getElementsByClassName('modal').getElementsByClassName('form-control')


function validateOferta(button) {

    const modal = button.closest('.modal');
    const oferta = modal.querySelector('input[type="text"]');

    const ofertaValor = oferta.value.trim();
    const placeholderText = oferta.getAttribute('placeholder') || '';
    const matchMin = placeholderText.match(/\$([0-9]+(\.[0-9]+)?)/); //
    const minPrice = matchMin ? parseFloat(matchMin[1]) : 0;
 
    var isValid = true;
 
    if (ofertaValor === '') {
        setErrorFor(oferta, 'El monto no puede estar vacío');
        isValid = false;
    } else if (!/^\d+(\.\d{1,2})?$/.test(ofertaValor)) {
        setErrorFor(oferta, 'Solo se permiten números');
        isValid = false;
    } else if (parseFloat(ofertaValor) < minPrice) {
        setErrorFor(oferta, `El monto mínimo es $${minPrice}`);
        isValid = false;
    } else {
        setSuccessFor(oferta);
    }

    if(isValid){
        window.location.href = 'inventory.html'
    }
 
    return isValid;
}

function setErrorFor(input, message) {
    const formControl = formControl.querySelector('input');
    const small = formControl.querySelector('small');
    small.innerText = message;
    formControl.className = 'form-control error';
}
 
function setSuccessFor(input) {
    const formControl = input.parentElement.parentElement;
    formControl.className = 'form-control exito';
}