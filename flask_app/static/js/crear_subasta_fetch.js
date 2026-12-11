// Crear Subasta: reemplaza a Javascripts/validation_crear_subasta.js.
// El original buscaba un campo "pattern" (pattern_crear_subasta) que no existe
// en crear_subasta.html, así que validateForm() se cortaba con un error.
// Acá se usan las mismas reglas para precio, float y tiempo, se agregan los
// menús desplegables y la imagen, y el formulario se envía con fetch() + FormData
// (hace falta FormData para mandar la imagen). Flask responde JSON.

const precio = document.getElementById("precio_crear_subasta");
const float = document.getElementById("float_crear_subasta");
const nombreArma = document.getElementById("nom_arma");
const tiempo = document.getElementById("TiempoSubasta");
const archivoImagen = document.getElementById("uploadSkinPic");

const seleccionSubasta = {
    tipo_arma: "",
    arma: "",
    estado: "",
    rareza: "",
};


function setErrorFor(input, message) {
    const formControl = input.parentElement;
    const small = formControl.querySelector("small");
    small.innerText = message;
    formControl.className = "form-control error";
}


function setSuccessFor(input) {
    const formControl = input.parentElement;
    formControl.className = "form-control exito";
}


/*Función para validar formato de hora hh:mm:ss*/
function esHoraValida(hora) {
    return /^([0-1]?[0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]$/.test(hora);
}


// Validación de los campos con <small> (mismas reglas que el archivo original).
function validarCampos() {
    const precioValor = precio.value.trim();
    const floatValor = float.value.trim();
    const tiempoValor = tiempo.value.trim();
    let isValid = true;

    if (precioValor === "" || isNaN(precioValor) || parseFloat(precioValor) <= 0) {
        setErrorFor(precio, "El precio no puede estar vacío; debe ser un número y mayor que 0");
        isValid = false;
    } else {
        setSuccessFor(precio);
    }

    if (floatValor === "" || isNaN(floatValor) || parseFloat(floatValor) < 0 || parseFloat(floatValor) >= 1) {
        setErrorFor(float, "El float no puede estar vacío; debe ser un número mayor que 0 y menor que 1");
        isValid = false;
    } else {
        setSuccessFor(float);
    }

    if (nombreArma.value.trim() === "") {
        setErrorFor(nombreArma, "El nombre del arma no puede estar vacío");
        isValid = false;
    } else {
        setSuccessFor(nombreArma);
    }

    if (tiempoValor === "" || !esHoraValida(tiempoValor) || tiempoValor.replace(/[0:]/g, "") === "") {
        setErrorFor(tiempo, "El tiempo debe estar en formato hh:mm:ss");
        isValid = false;
    } else {
        setSuccessFor(tiempo);
    }

    return isValid;
}


// Los menús desplegables y la imagen no tienen <small>: sus errores se avisan con alert().
function validarSelecciones() {
    const mensajes = [];

    if (seleccionSubasta.tipo_arma === "" || seleccionSubasta.arma === "") {
        mensajes.push("Elegí un tipo de arma y un arma.");
    }

    if (seleccionSubasta.estado === "") {
        mensajes.push("Elegí el estado del arma.");
    }

    if (seleccionSubasta.rareza === "") {
        mensajes.push("Elegí el tipo de skin.");
    }

    if (archivoImagen.files.length === 0) {
        mensajes.push("Elegí una imagen de la skin.");
    }

    if (mensajes.length > 0) {
        alert(mensajes.join("\n"));
    }

    return mensajes.length === 0;
}


// Muestra los errores que devolvió Flask, cada uno en su campo.
function mostrarErroresServidor(errores) {
    const camposConSmall = {
        precio: precio,
        float: float,
        nom_arma: nombreArma,
        tiempo: tiempo,
    };
    const otros = [];

    for (const campo in errores) {
        if (camposConSmall[campo] !== undefined) {
            setErrorFor(camposConSmall[campo], errores[campo]);
        } else {
            otros.push(errores[campo]);
        }
    }

    if (otros.length > 0) {
        alert(otros.join("\n"));
    }
}


async function enviarSubasta() {
    const datosFormulario = new FormData();
    let respuesta;
    let datos;

    datosFormulario.append("tipo_arma", seleccionSubasta.tipo_arma);
    datosFormulario.append("arma", seleccionSubasta.arma);
    datosFormulario.append("estado", seleccionSubasta.estado);
    datosFormulario.append("rareza", seleccionSubasta.rareza);
    datosFormulario.append("precio", precio.value.trim());
    datosFormulario.append("float", float.value.trim());
    datosFormulario.append("nom_arma", nombreArma.value.trim());
    datosFormulario.append("tiempo", tiempo.value.trim());
    datosFormulario.append("subirFotoSkin", archivoImagen.files[0]);

    try {
        respuesta = await fetch("/subastas/crear", {
            method: "POST",
            body: datosFormulario,
        });
        datos = await respuesta.json();

        if (datos["exito"]) {
            window.location.href = datos["destino"];
        } else {
            mostrarErroresServidor(datos["errores"]);

            if (datos["mensaje"] !== "") {
                alert(datos["mensaje"]);
            }
        }
    } catch (error) {
        alert("No se pudo conectar con el servidor.");
        console.log(error);
    }
}


// Se llama desde onclick="return crearSubastaConFetch()" del botón "Crear Subasta".
function crearSubastaConFetch() {
    const camposValidos = validarCampos();

    if (camposValidos && validarSelecciones()) {
        enviarSubasta();
    }

    // false evita que el enlace <a> cambie de página por su cuenta.
    return false;
}


// Guarda lo elegido en un menú desplegable y lo muestra en lugar de "Seleccione...".
function elegirOpcionSubasta(evento) {
    const enlace = evento.currentTarget;
    const lista = enlace.closest("ul.select");
    const enlaceTitulo = lista.querySelector("li > a");
    const itemEnlace = enlace.parentElement;
    const texto = enlace.textContent.trim();
    const nombreLista = lista.getAttribute("name");

    evento.preventDefault();

    if (enlace === enlaceTitulo) {
        return;
    }

    if (nombreLista === "select-gun") {
        if (itemEnlace.querySelector("ul") !== null) {
            // Es una categoría: falta elegir el arma.
            seleccionSubasta.tipo_arma = texto;
            seleccionSubasta.arma = "";
        } else {
            seleccionSubasta.tipo_arma = itemEnlace.parentElement.parentElement.querySelector("a").textContent.trim();
            seleccionSubasta.arma = texto;
        }
    } else if (nombreLista === "select-weapon-state") {
        seleccionSubasta.estado = texto;
    } else {
        seleccionSubasta.rareza = texto;
    }

    enlaceTitulo.textContent = texto;
}


function mostrarImagenElegida() {
    const textoZona = document.querySelector(".upload-zone p");

    if (archivoImagen.files.length > 0) {
        textoZona.textContent = "Imagen elegida: " + archivoImagen.files[0].name;
    }
}


function iniciarCrearSubasta() {
    const enlaces = document.querySelectorAll("#weapon-metadata ul.select a");

    for (let indice = 0; indice < enlaces.length; indice += 1) {
        enlaces[indice].addEventListener("click", elegirOpcionSubasta);
    }

    archivoImagen.addEventListener("change", mostrarImagenElegida);
}


iniciarCrearSubasta();
