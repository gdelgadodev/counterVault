/*Obtenemos las referencias de los elementos del formulario*/
const payment_option = document.getElementById('payment_option');
const numTarj = document.getElementById('cc_number');
const cc_exp_date = document.getElementById('cc_exp_date');
const cc_sec_code = document.getElementById('cc_sec_code');
const cc_titular = document.getElementById('cc_holder');
const cc_country = document.getElementById('cc_country');
const cc_postalcode = document.getElementById('cc_postalcode');

/*Función principal que valida todos los campos del formulario*/
function validateForm() {
    const payment_optionValor = payment_option.value.trim();
    const numTarjValor = numTarj.value.trim();
    const cc_exp_dateValor = cc_exp_date.value.trim();
    const cc_sec_codeValor = cc_sec_code.value.trim();
    const cc_titularValor = cc_titular.value.trim();
    const cc_countryValor = cc_country.value.trim();
    const cc_postalcodeValor = cc_postalcode.value.trim();

    var isValid = true;

    /*Validar forma de pago*/
    if(payment_optionValor === '0' || payment_optionValor === '') {
        setErrorFor(payment_option, 'Debes seleccionar una forma de pago');
        isValid = false;
    } else {
        setSuccessFor(payment_option);
    }

    /*Validar número de tarjeta (debe tener 16 dígitos)*/
    if(numTarjValor === '') {
        setErrorFor(numTarj, 'El número de tarjeta no puede estar vacío');
        isValid = false;
    } else if (!/^\d{16}$/.test(numTarjValor.replace(/\s/g, ''))) {
        setErrorFor(numTarj, 'El número de tarjeta debe tener 16 dígitos');
        isValid = false;
    } else {
        setSuccessFor(numTarj);
    }

    /*Validar fecha de caducidad (formato mm/aa)*/
    if(cc_exp_dateValor === '') {
        setErrorFor(cc_exp_date, 'La fecha de caducidad no puede estar vacía');
        isValid = false;
    } else if (!/^\d{2}\/\d{2}$/.test(cc_exp_dateValor)) {
        setErrorFor(cc_exp_date, 'Formato inválido (mm/aa)');
        isValid = false;
    } else {
        setSuccessFor(cc_exp_date);
    }

    /*Validar código de seguridad (3 o 4 dígitos)*/
    if(cc_sec_codeValor === '') {
        setErrorFor(cc_sec_code, 'El código de seguridad no puede estar vacío');
        isValid = false;
    } else if (!/^\d{3,4}$/.test(cc_sec_codeValor)) {
        setErrorFor(cc_sec_code, 'El código debe tener 3 o 4 dígitos');
        isValid = false;
    } else {
        setSuccessFor(cc_sec_code);
    }

    /*Validar titular de la tarjeta*/
    if(cc_titularValor === '') {
        setErrorFor(cc_titular, 'El titular de la tarjeta no puede estar vacío');
        isValid = false;
    } else {
        setSuccessFor(cc_titular);
    }

    /*Validar país*/
    if(cc_countryValor === '') {
        setErrorFor(cc_country, 'El país no puede estar vacío');
        isValid = false;
    } else {
        setSuccessFor(cc_country);
    }

    /*Validar código postal*/
    if(cc_postalcodeValor === '') {
        setErrorFor(cc_postalcode, 'El código postal no puede estar vacío');
        isValid = false;
    } else {
        setSuccessFor(cc_postalcode);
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