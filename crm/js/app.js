/* Dropix CRM · ortak yardımcılar, menü ve ekran yönlendirme (#bugun, #musteriler ...) */
(function () {
  "use strict";

  var views = {};
  var screens = [];            // oturumdaki rolün görebildiği ekranlar (sunucudan)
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
          if (!res.ok || !body.ok) {
            var err = new Error(body.error || "Sunucuda bir hata oluştu.");
            err.errors = body.errors;      // alan hataları (formlarda ilgili alanın altında gösterilir)
            throw err;
          }
          return body;
        });
      });
    },

    labels: {
      order: { beklemede: "Beklemede", onaylandi: "Onaylandı", hazir: "Hazır", teslim_edildi: "Teslim edildi", iptal: "İptal" },
      ticket: { acik: "Açık", islemde: "İşlemde", cozuldu: "Çözüldü" },
      category: { soru: "Soru", sikayet: "Şikâyet", baski_hatasi: "Baskı hatası", teklif: "Teklif", tasarim: "Tasarım talebi" },
      channel: { web_form: "Web formu", magaza: "Mağaza", asistan: "Asistan", telefon: "Telefon",
                 iletisim_formu: "İletişim formu", eposta: "E-posta", instagram: "Instagram", crm_notu: "CRM notu" }
    },
    label: function (group, key) { return (CRM.labels[group] || {})[key] || key || "—"; },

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
    orderNo: function (id) { return "D-" + String(id).padStart(6, "0"); },
    // Teslim edilmemiş siparişte teslim gününe göre durum: {late: gün} geçmiş, {today: true} bugün, null ileri / kapalı
    due: function (o, today) {
      if (!o.due_date || !today || o.order_status === "teslim_edildi" || o.order_status === "iptal") return null;
      var d = function (s) { var p = s.slice(0, 10).split("-"); return Date.UTC(+p[0], p[1] - 1, +p[2]); };
      var days = Math.round((d(today) - d(o.due_date)) / 864e5);
      return days > 0 ? { late: days } : days === 0 ? { today: true } : null;
    },
    dueLabel: function (info) {
      return !info ? "" : info.late ? '<strong class="due-late">Gecikti · ' + info.late + " gün</strong>" : '<strong class="due-today">bugün yetişmeli</strong>';
    },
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
    var parts = location.hash.slice(1).split("/");
    var name = parts[0];
    if (!TITLES[name]) {                     // adres boşsa rolün ilk ekranı
      location.replace("#" + (screens[0] || "bugun"));
      return;
    }
    document.getElementById("view-title").textContent = TITLES[name];
    document.title = TITLES[name] + " · Dropix CRM";
    document.querySelectorAll(".nav a").forEach(function (a) {
      if (a.getAttribute("href") === "#" + name) a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    });
    closeMenu();
    if (screens.indexOf(name) === -1) {
      viewEl.innerHTML = '<p class="state">Bu ekrana erişimin yok. Menüdeki ekranları kullanabilirsin.</p>';
    } else if (views[name]) {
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
  // Dar ekranda menü açıkken dışına tıklanınca kapanır
  document.addEventListener("click", function (e) {
    if (menu.classList.contains("is-open") && !e.target.closest("#crm-menu, .menu-toggle")) closeMenu();
  });

  // ---------- Oturum ----------
  document.getElementById("logout").addEventListener("click", function () {
    CRM.api("/api/admin/logout", { method: "POST", body: {} })
      .finally(function () { location.href = "/admin/login"; });
  });
  // Rol olarak görüntüle (yalnızca yönetici): seçim sunucudaki oturuma yazılır, yetkiler de değişir
  function setViewAs(role) {
    CRM.api("/api/admin/view-as", { method: "POST", body: { role: role } })
      .then(function () { location.hash = ""; location.reload(); })
      .catch(function (err) { CRM.toast(err.message); });
  }

  function applySession(me) {
    screens = me.screens;
    CRM.screens = screens;
    CRM.role = me.view_as || me.role;
    document.getElementById("user-email").textContent = me.email + " · " + me.role_label;
    // Menüde yalnızca rolün ekranları
    document.querySelectorAll(".nav a").forEach(function (a) {
      a.parentElement.hidden = screens.indexOf(a.getAttribute("href").slice(1)) === -1;
    });
    document.querySelector(".sidebar__brand").setAttribute("href", "#" + (screens[0] || ""));
    if (me.roles.length) {
      var box = document.getElementById("view-as-box");
      var select = document.getElementById("view-as");
      select.innerHTML = me.roles.map(function (r) {
        return '<option value="' + r.value + '"' + (r.value === (me.view_as || me.role) ? " selected" : "") + ">" +
          CRM.esc(r.label) + "</option>";
      }).join("");
      select.addEventListener("change", function () { setViewAs(select.value); });
      box.hidden = false;
    }
    if (me.view_as) {
      var banner = document.getElementById("role-banner");
      banner.innerHTML = "<strong>" + CRM.esc(me.view_as_label) + "</strong> olarak görüntülüyorsun; menü ve yetkiler bu role göre. " +
        '<button class="btn btn--small" type="button">Yöneticiye dön</button>';
      banner.querySelector("button").addEventListener("click", function () { setViewAs("yonetici"); });
      banner.hidden = false;
    }
  }

  // Yönetici asistanı yalnızca yönetici ve pazarlama rolüne yüklenir (sunucu da diğer rollere 403 döner)
  function loadAssistant() {
    if (["yonetici", "pazarlama"].indexOf(CRM.role) === -1) return;
    window.DROPIX_ASSISTANT = { mode: "admin" };
    var s = document.createElement("script");
    s.src = "/js/assistant.js";
    document.body.appendChild(s);
  }

  // Ekran betikleri (defer) yüklendikten sonra oturumu öğren, ilk ekranı çiz
  document.addEventListener("DOMContentLoaded", function () {
    CRM.api("/api/admin/me").then(function (me) {
      applySession(me);
      loadAssistant();
      window.addEventListener("hashchange", route);
      route();
    }).catch(function (err) { CRM.error(viewEl, err, function () { location.reload(); }); });
  });
})();
