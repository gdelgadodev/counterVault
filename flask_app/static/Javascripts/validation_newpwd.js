/*Obtenemos las referencias de los elementos del formulario*/
const password = document.getElementById('recover_newpwd');
const password2 = document.getElementById('recover_confirmpwd');

/*valido los campos de cambio de contraseña*/
function validateForm() {
    const passwordValor = password.value.trim();
    const password2Valor = password2.value.trim();

    var isValid = true;

    /*Validar primera contraseña*/
    if(passwordValor === '') {
        setErrorFor(password, 'La contraseña no puede estar vacía');
        isValid = false;
    } else {
        setSuccessFor(password);
    }
    
    /*Validar confirmación de contraseña*/
    if(password2Valor === '') {
        setErrorFor(password2, 'La contraseña no puede estar vacía');
        isValid = false;
    } else if (passwordValor !== password2Valor) {
        setErrorFor(password2, 'Las contraseñas no coinciden');
        isValid = false;
    } else {
        setSuccessFor(password2);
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
