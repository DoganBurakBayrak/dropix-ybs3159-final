/* REFRESH · Galeri: görsele tıklayınca büyütülmüş görünüm; önceki/sonraki, ok tuşları, Esc ile kapanır. */
(function () {
  "use strict";
  var dialog = document.getElementById("galeri-buyuk");
  if (!dialog || typeof dialog.showModal !== "function") return;
  var buttons = Array.prototype.slice.call(document.querySelectorAll(".gallery__item button"));
  var img = dialog.querySelector("img");
  var caption = dialog.querySelector("figcaption");
  var current = 0;

  function show(index) {
    current = (index + buttons.length) % buttons.length;
    var item = buttons[current];
    var thumb = item.querySelector("img");
    img.src = thumb.getAttribute("src");
    img.alt = thumb.alt;
    caption.textContent = item.closest("figure").querySelector("figcaption").textContent +
      " (" + (current + 1) + " / " + buttons.length + ")";
  }

  buttons.forEach(function (button, i) {
    button.addEventListener("click", function () {
      show(i);
      dialog.showModal();
    });
  });

  dialog.querySelectorAll("[data-step]").forEach(function (button) {
    button.addEventListener("click", function () { show(current + Number(button.dataset.step)); });
  });
  dialog.addEventListener("keydown", function (e) {
    if (e.key === "ArrowLeft") show(current - 1);
    if (e.key === "ArrowRight") show(current + 1);
  });
  dialog.querySelector(".dialog__close").addEventListener("click", function () { dialog.close(); });
  dialog.addEventListener("click", function (e) {
    var r = dialog.getBoundingClientRect();
    var outside = e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
    if (e.target === dialog && outside) dialog.close();
  });
  // Kapanınca odak en son gösterilen görsele döner
  dialog.addEventListener("close", function () { buttons[current].focus(); });
})();
