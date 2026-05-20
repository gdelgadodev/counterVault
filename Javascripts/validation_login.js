/*Obtenemos las referencias de los elementos del formulario*/
const email = document.getElementById('login_email');
const password = document.getElementById('login_password');

/*Función principal que valida los campos del formulario de login*/
function validateForm() {
    const emailValor = email.value.trim();
    const passwordValor = password.value.trim();

    var isValid = true;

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

    /*Validar contraseña*/
    if(passwordValor === '') {
        setErrorFor(password, 'La contraseña no puede estar vacía');
        isValid = false;
    } else {
        setSuccessFor(password);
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
