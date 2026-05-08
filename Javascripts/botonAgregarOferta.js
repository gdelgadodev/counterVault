const open = document.getElementById('open');
const modal_container = document.getElementById("modal-container");
console.log(modal_container); //
const close = document.getElementById('close');

open.addEventListener('click', () => {
    console.log("capture click");
    console.log(modal_container.classList);
    modal_container.classList.add('show');
});

//close.addEventListener('click', () => {
  //  modal_container.classList.remove('show');
//});