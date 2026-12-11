var items = document.querySelectorAll('.armaOfertar');
var contadores = [];

function getRandomTime() {
    return Math.floor(Math.random() * 82800) + 3600;
}

function agregarCero(numero) {
    var num = numero;
    if (numero < 10) {
         num='0' + numero;
    }
    return String(num);
}

function formatTime(s) {
    var h = Math.floor(s / 3600);
    var m = Math.floor((s % 3600) / 60);
    var sec = s % 60;
    return agregarCero(h) + ':' + agregarCero(m) + ':' + agregarCero(sec);
}

function crearContador(elemento) {
    var p = elemento.querySelector('.PrecioTiempoArma p');
    
    var contador = {
        tiempo: getRandomTime(),
        elemento: p,
        precio: p.textContent.split(' ')[0]
        //textContent: "precio timer", .split(' '): [precio, timer], [0]: precio 
    };
    contadores.push(contador);
    return contador;
}

function actualizarContador(contador) {
    contador.tiempo = contador.tiempo - 1;
    if (contador.tiempo < 0) {
        contador.tiempo = getRandomTime();
    }
    contador.elemento.textContent = contador.precio + ' ' + formatTime(contador.tiempo);
}

function actualizarTodos() {
    var i = 0;
    while (i < contadores.length) {
        actualizarContador(contadores[i]);
        i = i + 1;
    }
}

function inicializar() {
    var i = 0;
    while (i < items.length) {
        crearContador(items[i]);
        i = i + 1;
    }

    //cada 1seg actualiza los contadores
    setInterval(actualizarTodos, 1000);
}

document.addEventListener('DOMContentLoaded', inicializar);

