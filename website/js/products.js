/* REFRESH · Ürün detayı: karttaki "Detay" düğmesi tek bir <dialog> içinde ürünün ayrıntısını açar. */
(function () {
  "use strict";
  var dialog = document.getElementById("urun-detay");
  if (!dialog || typeof dialog.showModal !== "function") return;
  var title = dialog.querySelector("#urun-detay-baslik");
  var body = dialog.querySelector(".dialog__body");
  var order = dialog.querySelector(".dialog__order");
  var opener = null;

  document.querySelectorAll("[data-product]").forEach(function (button) {
    button.addEventListener("click", function () {
      var card = button.closest(".product");
      title.textContent = card.querySelector("h3").textContent;
      body.replaceChildren(card.querySelector("template").content.cloneNode(true));
      order.href = "siparis.html?urun=" + button.dataset.product;
      opener = button;
      dialog.showModal();
    });
  });

  dialog.querySelector(".dialog__close").addEventListener("click", function () { dialog.close(); });
  // Arka plana tıklayınca kapanır
  dialog.addEventListener("click", function (e) {
    var r = dialog.getBoundingClientRect();
    var outside = e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
    if (e.target === dialog && outside) dialog.close();
  });
  dialog.addEventListener("close", function () { if (opener) opener.focus(); });
})();
