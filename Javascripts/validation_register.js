/*Obtenemos las referencias de los elementos del formulario*/
const username = document.getElementById('register_username');
const email = document.getElementById('register_email');
const password = document.getElementById('register_password');
const password2 = document.getElementById('register_password_confirm');

/*Expresión regular que valida que el usuario no tenga espacios ni caracteres especiales*/
const usernameRegex = /^[^\s]+$/;

/*Función principal que valida todos los campos del formulario de registro*/
function validateForm() {
    const usernameValor = username.value.trim();
    const emailValor = email.value.trim();
    const passwordValor = password.value.trim();
    const password2Valor = password2.value.trim();

    var isValid = true;

    /*Validar nombre de usuario*/
    if(usernameValor === '') {
        setErrorFor(username, 'El nombre de usuario no puede estar vacío');
        isValid = false;
    } else if (!usernameRegex.test(usernameValor)) {
        setErrorFor(username, 'El nombre de usuario no puede contener espacios ni caracteres especiales');
        isValid = false;
    } else {
        setSuccessFor(username);
    }

    /*Validar correo electrónico*/
    if(emailValor === '') {
        setErrorFor(email, 'El correo electrónico no puede estar vacío');
        isValid = false;
    } else if (!esMail(emailValor)) {
        setErrorFor(email, 'El correo electrónico no es válido');
        isValid = false;
    } else {
        setSuccessFor(email);
    }
    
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

/*Función para validar formato de email*/
function esMail(email) {
    return /^(([^<>()\[\]\\.,;:\s@"]+(\.[^<>()\[\]\\.,;:\s@"]+)*)|(".+"))@((\[[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}])|(([a-zA-Z\-0-9]+\.)+[a-zA-Z]{2,}))$/.test(email);
}