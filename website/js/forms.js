/* REFRESH · Form gönderimi ve tarayıcı tarafı kontrol.
   Her <form data-endpoint="/api/..."> için çalışır. Asıl kontrol sunucuda da yapılır. */
(function () {
  "use strict";

  var MESSAGES = {
    required: "Bu alanı doldurmalısın.",
    email: "Geçerli bir e-posta adresi yaz (ör. ad@ornek.test).",
    network: "Bağlantı kurulamadı. İnternetini kontrol edip tekrar dene."
  };

  function pad(n) { return String(n).padStart(2, "0"); }
  function isoDate(d) { return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate()); }

  function errorEl(form, field) {
    var wrap = field.closest(".field, .check");
    var id = form.id + "-" + field.name + "-hata";
    var el = document.getElementById(id);
    if (!el) {
      el = document.createElement("p");
      el.className = "field-error";
      el.id = id;
      wrap.appendChild(el);
      var described = field.getAttribute("aria-describedby");
      field.setAttribute("aria-describedby", described ? described + " " + id : id);
    }
    return el;
  }

  function setError(form, field, message) {
    errorEl(form, field).textContent = message || "";
    if (message) field.setAttribute("aria-invalid", "true");
    else field.removeAttribute("aria-invalid");
  }

  // Alan bazında kontrol; hata metni döner ya da ""
  function check(field) {
    var value = field.type === "checkbox" ? field.checked : field.value.trim();
    if (field.required && !value) return field.dataset.required || MESSAGES.required;
    if (!value) return "";
    if (field.type === "email" && !/^[^@\s]+@[^@\s]+\.[a-zA-Z]{2,}$/.test(value)) return MESSAGES.email;
    if (field.dataset.pattern && !new RegExp(field.dataset.pattern).test(value.replace(/[\s()-]/g, ""))) {
      return field.dataset.patternMsg;
    }
    if (field.minLength > 0 && value.length < field.minLength) return field.dataset.lengthMsg;
    if (field.type === "number") {
      var n = Number(value);
      var option = field.form.querySelector("[name=product_id] option:checked");
      var min = option && option.dataset.min ? Number(option.dataset.min) : Number(field.min);
      if (!Number.isInteger(n) || n < Number(field.min) || n > Number(field.max)) return field.dataset.rangeMsg;
      if (n < min) return option.textContent.split(" · ")[0] + " için en az " + min + " adet gerekir.";
    }
    if (field.type === "date") {
      var day = new Date(value + "T00:00:00");
      if (isNaN(day)) return MESSAGES.required;
      if (value < field.min) return "Geçmiş bir tarih seçilemez.";
      if (value > field.max) return "En fazla 60 gün sonrası için randevu alınabilir.";
      if (day.getDay() === 0) return "Pazar günü kapalıyız, başka bir gün seç.";
    }
    return "";
  }

  function validate(form) {
    var first = null;
    form.querySelectorAll("input[name], select[name], textarea[name]").forEach(function (field) {
      if (field.closest(".hp")) return;
      var msg = check(field);
      setError(form, field, msg);
      if (msg && !first) first = field;
    });
    return first;
  }

  function collect(form) {
    var data = {};
    form.querySelectorAll("input[name], select[name], textarea[name]").forEach(function (field) {
      data[field.name] = field.type === "checkbox" ? field.checked : field.value.trim();
    });
    return data;
  }

  function showStatus(form, message, ok) {
    var status = form.querySelector(".form-status");
    status.className = "form-status " + (ok ? "form-status--ok" : "form-status--error");
    status.textContent = message;
  }

  function onSubmit(event) {
    var form = event.target;
    event.preventDefault();
    showStatus(form, "", true);

    var firstInvalid = validate(form);
    if (firstInvalid) {
      firstInvalid.focus();
      return;
    }

    var button = form.querySelector("button[type=submit]");
    button.disabled = true;
    button.setAttribute("aria-busy", "true");

    fetch(form.dataset.endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(collect(form))
    })
      .then(function (res) {
        return res.json().catch(function () { return { ok: false, error: "Sunucudan beklenmeyen bir yanıt geldi." }; });
      })
      .then(function (body) {
        if (body.ok) {
          form.reset();
          showStatus(form, body.message, true);
          updateProductHint(form);
          form.querySelector(".form-status").focus();
          return;
        }
        var focused = false;
        Object.keys(body.errors || {}).forEach(function (name) {
          var field = form.elements[name];
          if (!field) return;
          setError(form, field, body.errors[name]);
          if (!focused) { field.focus(); focused = true; }
        });
        showStatus(form, body.error || "Bir sorun oluştu, tekrar dene.", false);
      })
      .catch(function () { showStatus(form, MESSAGES.network, false); })
      .finally(function () {
        button.disabled = false;
        button.removeAttribute("aria-busy");
      });
  }

  // Seçilen ürünün fiyatını ve en az adedini gösterir
  function updateProductHint(form) {
    var select = form.querySelector("[name=product_id]");
    var hint = form.querySelector("#urun-bilgi");
    if (!select || !hint) return;
    var option = select.options[select.selectedIndex];
    if (!option || !option.value) { hint.textContent = ""; return; }
    var text = "Birim fiyat: " + option.dataset.price + " TL";
    if (Number(option.dataset.min) > 1) text += " · en az " + option.dataset.min + " adet";
    hint.textContent = text;
  }

  document.querySelectorAll("form[data-endpoint]").forEach(function (form) {
    form.addEventListener("submit", onSubmit);
    // Hata, alan düzeltilince kalkar
    form.addEventListener("change", function (e) {
      if (e.target.getAttribute("aria-invalid") === "true") setError(form, e.target, check(e.target));
      if (e.target.name === "product_id") updateProductHint(form);
    });

    var date = form.querySelector("input[type=date]");
    if (date) {
      var today = new Date();
      var last = new Date();
      last.setDate(today.getDate() + 60);
      date.min = isoDate(today);
      date.max = isoDate(last);
    }

    // Ürünler sayfasından gelindiyse (siparis.html?urun=4) ürün seçili gelir
    var product = form.querySelector("[name=product_id]");
    var wanted = new URLSearchParams(location.search).get("urun");
    if (product && wanted && product.querySelector('option[value="' + CSS.escape(wanted) + '"]')) {
      product.value = wanted;
      updateProductHint(form);
    }
  });
})();
