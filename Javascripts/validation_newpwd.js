
const password = document.getElementById('recover_newpwd');
const password2 = document.getElementById('recover_confirmpwd');
const usernameRegex = /^[^\s]+$/; //Constante que contiene expresion regular que evita espacios

function validateForm() {
    const passwordValor = password.value.trim();
    const password2Valor = password2.value.trim();

    var isValid = true;

    if(passwordValor === '') {
        setErrorFor(password, 'La contraseña no puede estar vacía');
        isValid = false;
    } else {
        setSuccessFor(password);
    }
    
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
    //Agrega mensaje de error
    small.innerText = message;
    //agrega la clase error
    formControl.className = 'form-control error';
}

function setSuccessFor(input) {
    const formControl = input.parentElement;
    formControl.className = 'form-control exito';
}
