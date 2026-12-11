// Registro: mientras la persona completa el formulario, fetch() le pregunta a
// Flask si el nombre de usuario o el correo ya están registrados.
// Flask responde JSON: {"disponible": true} o {"disponible": false}.
// setErrorFor() y setSuccessFor() son las funciones de validation_register.js.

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
        // Si falla la consulta no se muestra nada: Flask vuelve a validar al enviar.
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
    // "change" ocurre cuando la persona termina de escribir y sale del campo.
    campoUsuarioRegistro.addEventListener("change", consultarUsuario);
    campoMailRegistro.addEventListener("change", consultarMail);
}


iniciarRegistro();
