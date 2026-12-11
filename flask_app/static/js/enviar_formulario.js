// En los formularios originales (login, registro, depósito) el botón es un
// enlace <a> con onclick="return validateForm()": si los datos estaban bien,
// el navegador seguía el enlace sin enviar nada.
// Con Flask necesitamos enviar el formulario (POST). Esta función usa la MISMA
// validación original (validateForm) y, si da bien, envía el formulario.

function enviarSiEsValido() {
    const formulario = document.querySelector("#form");

    if (validateForm()) {
        formulario.submit();
    }

    // false evita que el enlace <a> cambie de página por su cuenta.
    return false;
}
