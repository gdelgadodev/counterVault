document.querySelectorAll("[data-open-bid]").forEach(function (button) {
    button.addEventListener("click", function () {
        var dialog = document.getElementById(button.dataset.openBid);
        if (dialog) {
            dialog.showModal();
            var input = dialog.querySelector('input[name="amount"]');
            if (input) {
                input.focus();
            }
        }
    });
});

document.querySelectorAll("[data-close-bid]").forEach(function (button) {
    button.addEventListener("click", function () {
        button.closest("dialog").close();
    });
});

document.querySelectorAll("[data-cancel-bid]").forEach(function (button) {
    button.addEventListener("click", function () {
        var dialog = button.closest("dialog");
        dialog.querySelector("form").reset();
        dialog.close();
    });
});

document.querySelectorAll(".bid-dialog").forEach(function (dialog) {
    dialog.addEventListener("click", function (event) {
        if (event.target === dialog) {
            dialog.close();
        }
    });
});
