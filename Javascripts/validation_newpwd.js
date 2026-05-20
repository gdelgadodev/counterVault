/*Obtenemos las referencias de los elementos del formulario*/
const password = document.getElementById('recover_newpwd');
const password2 = document.getElementById('recover_confirmpwd');

/*Función principal que valida los campos de cambio de contraseña*/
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

/*Función que muestra el estado de error en un campo*/
function setErrorFor(input, message) {
    const formControl = input.parentElement;
    const small = formControl.querySelector('small');
    /*Agrega mensaje de error*/
    small.innerText = message;
    /*Agrega la clase error para mostrar los estilos de error*/
    formControl.className = 'form-control error';
}

/*Función que muestra el estado de éxito en un campo*/
function setSuccessFor(input) {
    const formControl = input.parentElement;
    /*Agrega la clase exito para mostrar los estilos de éxito*/
    formControl.className = 'form-control exito';
}
