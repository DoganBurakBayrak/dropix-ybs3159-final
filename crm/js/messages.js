/* REFRESH CRM · Mesajlar: iletişim formu, mağaza ve asistan talepleri; sorumlu, öncelik, durum */
(function () {
  "use strict";
  var CRM = window.CRM;
  var state = { view: "acik", category: "", source: "", q: "", page: 1 };
  var meta = null, searchTimer;

  function options(map, selected, empty) {
    return (empty != null ? '<option value="">' + empty + "</option>" : "") + Object.keys(map).map(function (k) {
      return '<option value="' + k + '"' + (k === selected ? " selected" : "") + ">" + CRM.esc(map[k]) + "</option>";
    }).join("");
  }
  function teamMap() {
    var m = {};
    meta.team.forEach(function (t) { m[t] = t; });
    return m;
  }

  function shell() {
    return '<div class="messages-view">' +
      '<div class="section-head"><div class="segmented" role="group" aria-label="Mesaj durumu" id="msg-tabs"></div></div>' +
      '<form class="toolbar" role="search" aria-label="Mesaj arama ve filtreler">' +
      '<div class="field field--wide"><label for="msg-q">Ara</label><input class="input" id="msg-q" name="q" type="search" placeholder="Konu, mesaj, gönderen ya da T-000012" value="' + CRM.esc(state.q) + '"></div>' +
      '<div class="field"><label for="msg-cat">Kategori</label><select class="select" id="msg-cat" name="category"></select></div>' +
      '<div class="field"><label for="msg-src">Kaynak</label><select class="select" id="msg-src" name="source"></select></div>' +
      '</form><div id="msg-results"></div></div>';
  }

  function ticketNo(id) { return "T-" + String(id).padStart(6, "0"); }

  function item(t) {
    var who = t.customer_id ?
      (CRM.screens.indexOf("musteriler") > -1 ? '<a href="#musteriler/' + t.customer_id + '">' + CRM.esc(t.customer_name) + "</a>" : CRM.esc(t.customer_name)) :
      CRM.esc(t.sender_name || "Adsız") + ' <span class="badge badge--muted">müşteri kaydı yok</span>';
    return '<li class="panel msg' + (t.priority === "yuksek" && t.status !== "cozuldu" ? " msg--urgent" : "") + '" data-ticket="' + t.ticket_id + '">' +
      '<div class="msg__head"><strong>' + CRM.esc(t.subject) + "</strong>" + CRM.sourceBadge(t.is_synthetic) +
      '<span class="badge badge--muted">' + CRM.esc(meta.categories[t.category]) + "</span>" +
      (t.priority === "yuksek" ? '<span class="badge badge--urgent">Yüksek öncelik</span>' : "") + "</div>" +
      '<p class="feed__meta">' + ticketNo(t.ticket_id) + " · " + who + (t.sender_email ? " · " + CRM.esc(t.sender_email) : "") +
      " · " + CRM.esc(meta.sources[t.source]) + " · " + CRM.date(t.created_at) + " " + CRM.time(t.created_at) +
      (t.related_order_id ? " · Sipariş " + CRM.orderNo(t.related_order_id) : "") +
      (t.resolved_at ? " · Çözüldü: " + CRM.date(t.resolved_at) + " " + CRM.time(t.resolved_at) : "") + "</p>" +
      '<p class="msg__text">' + CRM.esc(t.message) + "</p>" +
      '<div class="msg__actions">' +
      '<label>Sorumlu <select class="select" data-field="assigned_to">' + options(teamMap(), t.assigned_to || "", "Atanmadı") + "</select></label>" +
      '<label>Öncelik <select class="select" data-field="priority">' + options(meta.priorities, t.priority) + "</select></label>" +
      '<label>Durum <select class="select" data-field="status">' + options(meta.statuses, t.status) + "</select></label>" +
      "</div></li>";
  }

  function load() {
    var box = document.getElementById("msg-results");
    if (!box) return;
    CRM.loading(box);
    var qs = Object.keys(state).filter(function (k) { return state[k] !== ""; })
      .map(function (k) { return k + "=" + encodeURIComponent(state[k]); }).join("&");
    CRM.api("/api/admin/tickets?" + qs).then(function (d) {
      meta = d.meta;
      document.getElementById("msg-tabs").innerHTML = [["acik", "Açık ve işlemde", d.counts.acik], ["cozuldu", "Çözüldü", d.counts.cozuldu], ["tumu", "Tümü", d.counts.tumu]]
        .map(function (p) { return '<button type="button" data-view="' + p[0] + '" aria-pressed="' + (state.view === p[0]) + '">' + p[1] + " (" + p[2] + ")</button>"; }).join("");
      var cat = document.getElementById("msg-cat"), src = document.getElementById("msg-src");
      if (!cat.options.length) {
        cat.innerHTML = options(meta.categories, state.category, "Tümü");
        src.innerHTML = options(meta.sources, state.source, "Tümü");
      }
      if (!d.tickets.length) {
        box.innerHTML = '<p class="state">' + (state.view === "acik" && !state.q && !state.category && !state.source ? "Bekleyen mesaj yok." : "Bu filtrelere uyan mesaj yok.") + "</p>";
        return;
      }
      var first = (d.page - 1) * d.page_size + 1, last = first + d.tickets.length - 1;
      box.innerHTML = '<ul class="msg-list">' + d.tickets.map(item).join("") + "</ul>" +
        '<div class="pager"><span>' + first + "–" + last + " / " + d.total + " mesaj</span><span>" +
        '<button class="btn btn--small" type="button" data-page="-1"' + (d.page === 1 ? " disabled" : "") + ">‹ Önceki</button> " +
        '<button class="btn btn--small" type="button" data-page="1"' + (last >= d.total ? " disabled" : "") + ">Sonraki ›</button></span></div>";
    }).catch(function (err) { CRM.error(box, err, load); });
  }

  CRM.register("mesajlar", function (el) {
    el.innerHTML = shell();
    load();
    if (el.dataset.messagesBound) return;
    el.dataset.messagesBound = "1";

    el.addEventListener("input", function (e) {
      if (e.target.id !== "msg-q") return;
      clearTimeout(searchTimer);
      searchTimer = setTimeout(function () { state.q = e.target.value.trim(); state.page = 1; load(); }, 300);
    });
    el.addEventListener("submit", function (e) {
      if (e.target.closest(".messages-view")) e.preventDefault();
    });
    el.addEventListener("change", function (e) {
      if (!e.target.closest(".messages-view")) return;
      var f = e.target.closest(".toolbar [name]");
      if (f && f.name !== "q") { state[f.name] = f.value; state.page = 1; load(); return; }
      var sel = e.target.closest("[data-field]");
      if (!sel) return;
      var li = sel.closest("[data-ticket]"), body = {};
      body[sel.dataset.field] = sel.value;
      sel.disabled = true;
      CRM.api("/api/admin/tickets/" + li.dataset.ticket, { method: "PATCH", body: body })
        .then(function () {
          CRM.toast(ticketNo(li.dataset.ticket) + " güncellendi.");
          load();   // durum değiştiyse mesaj sekmesinden çıkar, sayılar güncellenir
        })
        .catch(function (err) { CRM.toast(err.message); load(); });
    });
    el.addEventListener("click", function (e) {
      if (!e.target.closest(".messages-view")) return;
      var t;
      if ((t = e.target.closest("[data-view]"))) { state.view = t.dataset.view; state.page = 1; load(); }
      else if ((t = e.target.closest("[data-page]"))) { state.page += Number(t.dataset.page); load(); }
    });
  });
})();
