

function enviarSiEsValido() {
    const formulario = document.querySelector("#form");

    if (validateForm()) {
        formulario.submit();
    }

    // false evita que el enlace <a> cambie de página
    return false;
}
