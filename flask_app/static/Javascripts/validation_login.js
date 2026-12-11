const email = document.getElementById('login_email');
const password = document.getElementById('login_password');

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

/*validar formato de email*/
function esMail(email) {
    return /^(([^<>()\[\]\\.,;:\s@"]+(\.[^<>()\[\]\\.,;:\s@"]+)*)|(".+"))@((\[[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}])|(([a-zA-Z\-0-9]+\.)+[a-zA-Z]{2,}))$/.test(email);
}
