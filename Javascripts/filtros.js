var price_slider = document.getElementById("price_slider");
var price_output = document.getElementById("price_value");

price_output.innerHTML = price_slider.value;
price_slider.oninput = function(){
	price_output.innerHTML = this.value
}

var float_slider = document.getElementById("float_slider");
var float_output = document.getElementById("float_value");

float_output.innerHTML = float_slider.value;
float_slider.oninput = function(){
	float_output.innerHTML = this.value
}