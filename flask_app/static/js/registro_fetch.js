const campoUsuarioRegistro = document.querySelector("#register_username");
const campoMailRegistro = document.querySelector("#register_email");

async function consultarDisponibilidad(campo, tipoDato, mensajeOcupado) {
    const valor = campo.value.trim();
    let respuesta;
    let datos;

    if (valor === "") {
        return;
    }

    try {
        respuesta = await fetch("/usuarios/disponible?campo=" + tipoDato + "&valor=" + encodeURIComponent(valor));

        if (!respuesta.ok) {
            throw new Error("No se pudo consultar la disponibilidad.");
        }

        datos = await respuesta.json();

        if (datos["disponible"] === false) {
            setErrorFor(campo, mensajeOcupado);
        } else {
            setSuccessFor(campo);
        }
    } catch (error) {
        console.log(error);
    }
}


function consultarUsuario() {
    consultarDisponibilidad(campoUsuarioRegistro, "usuario", "Ese nombre de usuario ya está registrado");
}


function consultarMail() {
    consultarDisponibilidad(campoMailRegistro, "mail", "Ese correo electrónico ya está registrado");
}


function iniciarRegistro() {
    campoUsuarioRegistro.addEventListener("change", consultarUsuario);
    campoMailRegistro.addEventListener("change", consultarMail);
}


iniciarRegistro();
