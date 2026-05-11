const form = document.getElementById('form');
const username = document.getElementById('register_username');
const email = document.getElementById('register_email');
const password = document.getElementById('register_password');
const password2 = document.getElementById('register_password_confirm');

form.addEventListener('submit', e => {
    e.preventDefault();
    checkInputs();
});

function checkInputs() {
    const usernameValor = username.value.trim();
    const emailValor = email.value.trim();
    const passwordValor = password.value.trim();
    const password2Valor = password2.value.trim();

    if(usernameValor === '') {
        //mostrar error
        //agregar clase error
        setErrorFor(username, 'El nombre de usuario no puede estar vacío');
    } else {
        //agregar clase exito
        setSuccessFor(username);
    }

    if(emailValor === '') {
        setErrorFor(email, 'El correo electrónico no puede estar vacío');
    } else if (!esMail(emailValor)) {
        setErrorFor(email, 'El correo electrónico no es válido');
    } else {
        setSuccessFor(email);
    }
    if(passwordValor === '') {
        setErrorFor(password, 'La contraseña no puede estar vacía');
    }else{
        setSuccessFor(password);
    }
    if(password2Valor === '') {
        setErrorFor(password2, 'La contraseña no puede estar vacía');
    }else if (passwordValor !== password2Valor) {
        setErrorFor(password2, 'Las contraseñas no coinciden');
    
    }else{
        setSuccessFor(password2);
    }
    
}

function setErrorFor(input, message) {
    const formControl = input.parentElement; //.form-control
    const small = formControl.querySelector('small');
    //añadir mensaje de error
    small.innerText = message;
    //añadir clase error
    formControl.className = 'form-control error';
}

function setSuccessFor(input) {
    const formControl = input.parentElement;
    formControl.className = 'form-control exito';
}

function esMail(email){
    return /^(([^<>()\[\]\\.,;:\s@"]+(\.[^<>()\[\]\\.,;:\s@"]+)*)|(".+"))@((\[[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}])|(([a-zA-Z\-0-9]+\.)+[a-zA-Z]{2,}))$/.test(email);
}

function validateForm(){
    res = true;
    var x=document.forms["registerForm"]["register_username"].value;
    if (x == null || x == "") {
        alert("El nombre de usuario no puede estar vacío"); //Los alert molestan, es mejor cambiarlo con un mensaje en HTML
        res = false;
    }
    else{
        alert("Se va a enviar la informacion");
    }
    return res;
}