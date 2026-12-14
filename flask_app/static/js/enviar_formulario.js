function enviarSiEsValido() {
    const formulario = document.querySelector("#form");

    if (validateForm()) {
        formulario.submit();
    }

    return false;
}
