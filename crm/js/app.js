/* REFRESH CRM · ortak yardımcılar, menü ve ekran yönlendirme (#bugun, #musteriler ...) */
(function () {
  "use strict";

  var views = {};
  var TITLES = {
    bugun: "Bugün", analiz: "Analiz", musteriler: "Müşteriler",
    segmentler: "Segmentler", mesajlar: "Mesajlar", kampanyalar: "Kampanyalar"
  };
  var viewEl = document.getElementById("view");
  var toastEl = document.getElementById("toast");
  var toastTimer;

  var CRM = window.CRM = {
    // Ekranlar kendini buraya kaydeder: CRM.register("bugun", function (el, params) {...})
    register: function (name, render) { views[name] = render; },

    // API çağrısı: oturum düşmüşse giriş sayfasına döner
    api: function (url, options) {
      options = options || {};
      if (options.body && typeof options.body !== "string") {
        options.body = JSON.stringify(options.body);
        options.headers = { "Content-Type": "application/json" };
      }
      return fetch(url, options).then(function (res) {
        if (res.status === 401) { location.href = "/admin/login"; throw new Error("Oturum kapandı."); }
        return res.json().catch(function () { return { ok: false }; }).then(function (body) {
          if (!res.ok || !body.ok) throw new Error(body.error || "Sunucuda bir hata oluştu.");
          return body;
        });
      });
    },

    esc: function (value) {
      return String(value == null ? "" : value).replace(/[&<>"']/g, function (c) {
        return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
      });
    },
    money: function (kurus) {
      return new Intl.NumberFormat("tr-TR", { style: "currency", currency: "TRY" }).format((kurus || 0) / 100);
    },
    number: function (n) { return new Intl.NumberFormat("tr-TR").format(n || 0); },
    date: function (iso) {
      if (!iso) return "—";
      var p = iso.slice(0, 10).split("-");
      return p[2] + "." + p[1] + "." + p[0];
    },
    time: function (iso) { return iso ? iso.slice(11, 16) : ""; },
    orderNo: function (id) { return "R-" + String(id).padStart(6, "0"); },
    sourceBadge: function (isSynthetic) {
      return isSynthetic
        ? '<span class="badge badge--synthetic">Sentetik</span>'
        : '<span class="badge badge--real">Gerçek</span>';
    },
    loading: function (el) { el.innerHTML = '<p class="state">Yükleniyor…</p>'; },
    error: function (el, err, retry) {
      el.innerHTML = '<div class="state state--error"><p>' + CRM.esc(err.message) +
        '</p><button class="btn btn--small" type="button">Tekrar dene</button></div>';
      el.querySelector("button").addEventListener("click", retry);
    },
    toast: function (message) {
      toastEl.textContent = message;
      clearTimeout(toastTimer);
      toastTimer = setTimeout(function () { toastEl.textContent = ""; }, 3500);
    }
  };

  // ---------- Yönlendirme ----------
  function route() {
    var parts = (location.hash.slice(1) || "bugun").split("/");
    var name = TITLES[parts[0]] ? parts[0] : "bugun";
    document.getElementById("view-title").textContent = TITLES[name];
    document.title = TITLES[name] + " · REFRESH CRM";
    document.querySelectorAll(".nav a").forEach(function (a) {
      if (a.getAttribute("href") === "#" + name) a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    });
    closeMenu();
    if (views[name]) {
      views[name](viewEl, parts.slice(1));
    } else {
      viewEl.innerHTML = '<p class="state">Bu ekran sonraki aşamada eklenecek.</p>';
    }
    viewEl.focus({ preventScroll: true });
  }

  // ---------- Mobil menü ----------
  var menu = document.getElementById("crm-menu");
  var toggle = document.querySelector(".menu-toggle");
  function closeMenu() {
    menu.classList.remove("is-open");
    toggle.setAttribute("aria-expanded", "false");
  }
  toggle.addEventListener("click", function () {
    var open = menu.classList.toggle("is-open");
    toggle.setAttribute("aria-expanded", String(open));
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeMenu(); });

  // ---------- Oturum ----------
  document.getElementById("logout").addEventListener("click", function () {
    CRM.api("/api/admin/logout", { method: "POST", body: {} })
      .finally(function () { location.href = "/admin/login"; });
  });
  CRM.api("/api/admin/me").then(function (me) {
    document.getElementById("user-email").textContent = me.email + " · " + me.role;
  }).catch(function () {});

  document.getElementById("assistant").addEventListener("click", function () {
    CRM.toast("REFRESH Asistan yakında burada olacak.");
  });

  window.addEventListener("hashchange", route);
  // Ekran betikleri (defer) yüklendikten sonra ilk ekranı çiz
  document.addEventListener("DOMContentLoaded", route);
})();
