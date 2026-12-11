var price_slider = document.getElementById("price_slider");
var price_output = document.getElementById("price_value");

price_output.innerHTML = price_slider.value;

function updatePriceOutput(){
	price_output.innerHTML = this.value
}

price_slider.oninput = updatePriceOutput;

var float_slider = document.getElementById("float_slider");
var float_output = document.getElementById("float_value");

float_output.innerHTML = float_slider.value;

function updateFloatOutput(){
	float_output.innerHTML = this.value
}

float_slider.oninput = updateFloatOutput;


//para togglear el sidebar de filtros
const btnToggle = document.querySelector('.btn-toggle-sidebar');
const sidebar = document.getElementById('sidebar');
var sidebarAbierto = false;

function toggleSidebar(){
	if(sidebarAbierto){
		ocultarSidebar();
	}else{
		mostrarSidebar();
	}
}

function mostrarSidebar(){
	sidebar.classList.add('abierto');
	sidebarAbierto = true;
}

function ocultarSidebar(){
	sidebar.classList.remove('abierto');
	sidebarAbierto = false;
}

btnToggle.addEventListener('click', toggleSidebar);

