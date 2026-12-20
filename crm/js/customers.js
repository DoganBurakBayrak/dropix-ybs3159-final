/* REFRESH CRM · Müşteriler: liste (arama, filtre, sıralama, sayfalama), 360° profil, ekleme / düzenleme, not */
(function () {
  "use strict";
  var CRM = window.CRM;
  var meta = null;   // tipler, kanallar, segmentler, not türleri (sunucudan bir kez)
  var state = { q: "", type: "", segment: "", source: "", status: "", from: "", to: "", sort: "created", dir: "desc", page: 1 };
  var searchTimer;

  function loadMeta() {
    return meta ? Promise.resolve(meta) : CRM.api("/api/admin/customers/meta").then(function (m) { meta = m; return m; });
  }
  function options(map, selected, empty) {
    return (empty ? '<option value="">' + empty + "</option>" : "") + Object.keys(map).map(function (k) {
      return '<option value="' + k + '"' + (k === selected ? " selected" : "") + ">" + CRM.esc(map[k]) + "</option>";
    }).join("");
  }
  function daysAgo(iso) {
    if (!iso) return "—";
    var d = Math.round((new Date().setHours(0, 0, 0, 0) - new Date(iso.slice(0, 10) + "T00:00:00")) / 86400000);
    return d === 0 ? "bugün" : d + " gün önce";
  }

  // ---------- Liste ----------
  function listShell() {
    return '<div class="customers-view">' +
      '<div class="section-head"><p class="view__intro" style="margin:0">Müşterileri ara, süz ve profillerine git.</p>' +
      '<button class="btn btn--primary" type="button" data-new>Yeni müşteri</button></div>' +
      '<form class="toolbar" role="search" aria-label="Müşteri arama ve filtreler">' +
      '<div class="field field--wide"><label for="m-q">Ara</label><input class="input" id="m-q" name="q" type="search" placeholder="Ad, e-posta, telefon ya da müşteri no" value="' + CRM.esc(state.q) + '"></div>' +
      '<div class="field"><label for="m-seg">Segment</label><select class="select" id="m-seg" name="segment">' + options(meta.segments, state.segment, "Tümü") + "</select></div>" +
      '<div class="field"><label for="m-tip">Müşteri tipi</label><select class="select" id="m-tip" name="type">' + options(meta.types, state.type, "Tümü") + "</select></div>" +
      '<div class="field"><label for="m-kaynak">Kayıt türü</label><select class="select" id="m-kaynak" name="source">' + options({ real: "Gerçek", synthetic: "Sentetik" }, state.source, "Tümü") + "</select></div>" +
      '<div class="field"><label for="m-durum">Durum</label><select class="select" id="m-durum" name="status">' + options({ aktif: "Aktif", pasif: "Pasif" }, state.status, "Tümü") + "</select></div>" +
      '<div class="field"><label for="m-from">Kayıt: başlangıç</label><input class="input" id="m-from" name="from" type="date" value="' + state.from + '"></div>' +
      '<div class="field"><label for="m-to">Kayıt: bitiş</label><input class="input" id="m-to" name="to" type="date" value="' + state.to + '"></div>' +
      '<button class="btn" type="button" data-clear>Filtreleri temizle</button>' +
      '</form><div id="m-results"></div></div>';
  }

  function sortHeader(key, label, cls) {
    var sort = state.sort === key ? (state.dir === "asc" ? "ascending" : "descending") : "none";
    return '<th scope="col"' + (cls ? ' class="' + cls + '"' : "") + ' aria-sort="' + sort + '"><button class="th-sort" type="button" data-sort="' + key + '">' + label + "</button></th>";
  }

  function loadList() {
    var box = document.getElementById("m-results");
    if (!box) return;
    CRM.loading(box);
    var qs = Object.keys(state).filter(function (k) { return state[k] !== ""; })
      .map(function (k) { return k + "=" + encodeURIComponent(state[k]); }).join("&");
    CRM.api("/api/admin/customers?" + qs).then(function (d) {
      if (!d.customers.length) {
        box.innerHTML = '<p class="state">Bu filtrelere uyan müşteri yok.</p>';
        return;
      }
      var first = (d.page - 1) * d.page_size + 1, last = first + d.customers.length - 1;
      box.innerHTML = '<div class="table-wrap"><table class="table"><caption class="visually-hidden">Müşteri listesi</caption><thead><tr>' +
        sortHeader("name", "Müşteri") + '<th scope="col">Tip</th><th scope="col">Segment</th>' +
        sortHeader("created", "Kayıt") + sortHeader("orders", "Sipariş", "num") + sortHeader("spend", "Harcama", "num") +
        sortHeader("last", "Son sipariş") + "</tr></thead><tbody>" +
        d.customers.map(function (c) {
          return "<tr><td><a href=\"#musteriler/" + c.customer_id + '">' + CRM.esc(c.display_name) + "</a> " + CRM.sourceBadge(c.is_synthetic) +
            (c.status === "pasif" ? ' <span class="badge badge--muted">Pasif</span>' : "") +
            (c.email ? '<br><span class="feed__meta">' + CRM.esc(c.email) + "</span>" : "") + "</td>" +
            "<td>" + CRM.esc(meta.types[c.customer_type]) + '</td><td><span class="badge badge--seg">' + CRM.esc(c.segment_label) + "</span></td>" +
            "<td>" + CRM.date(c.created_at) + '</td><td class="num">' + c.frequency + '</td><td class="num">' + CRM.money(c.monetary_kurus) +
            "</td><td>" + (c.last_order ? CRM.date(c.last_order) : "—") + "</td></tr>";
        }).join("") + "</tbody></table></div>" +
        '<div class="pager"><span>' + CRM.number(first) + "–" + CRM.number(last) + " / " + CRM.number(d.total) + " müşteri</span><span>" +
        '<button class="btn btn--small" type="button" data-page="-1"' + (d.page === 1 ? " disabled" : "") + ">‹ Önceki</button> " +
        '<button class="btn btn--small" type="button" data-page="1"' + (last >= d.total ? " disabled" : "") + ">Sonraki ›</button></span></div>";
    }).catch(function (err) { CRM.error(box, err, loadList); });
  }

  // ---------- Ekleme / düzenleme diyaloğu ----------
  function customerDialog(customer) {
    var c = customer || { display_name: "", customer_type: "bireysel", acquisition_channel: "magaza", status: "aktif", email: "", phone: "" };
    var synthetic = customer && customer.is_synthetic;
    var dlg = document.createElement("dialog");
    dlg.className = "dialog";
    dlg.setAttribute("aria-labelledby", "md-title");
    dlg.innerHTML = '<form novalidate><h2 id="md-title">' + (customer ? "Müşteriyi düzenle" : "Yeni müşteri") + "</h2>" +
      field("display_name", "Ad soyad", '<input class="input" id="md-display_name" name="display_name" maxlength="80" value="' + CRM.esc(c.display_name) + '">') +
      field("customer_type", "Müşteri tipi", '<select class="select" id="md-customer_type" name="customer_type">' + options(meta.types, c.customer_type) + "</select>") +
      field("acquisition_channel", "Kazanım kanalı", '<select class="select" id="md-acquisition_channel" name="acquisition_channel">' + options(meta.channels, c.acquisition_channel) + "</select>") +
      field("status", "Durum", '<select class="select" id="md-status" name="status">' + options({ aktif: "Aktif", pasif: "Pasif" }, c.status) + "</select>") +
      (synthetic ? '<p class="field__hint">Sentetik kayıtlarda e-posta ve telefon tutulmaz.</p>' :
        field("email", "E-posta (isteğe bağlı)", '<input class="input" id="md-email" name="email" type="email" maxlength="120" value="' + CRM.esc(c.email || "") + '">') +
        field("phone", "Telefon (isteğe bağlı)", '<input class="input" id="md-phone" name="phone" type="tel" placeholder="05xx xxx xx xx" value="' + CRM.esc(c.phone || "") + '">')) +
      '<p class="field-error" data-form-error role="alert"></p>' +
      '<div class="dialog__actions"><button class="btn" type="button" value="cancel">Vazgeç</button><button class="btn btn--primary" type="submit">Kaydet</button></div></form>';
    document.body.appendChild(dlg);
    var form = dlg.querySelector("form");
    dlg.querySelector('[value="cancel"]').addEventListener("click", function () { dlg.close(); });
    dlg.addEventListener("close", function () { dlg.remove(); });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var data = {};
      Array.prototype.forEach.call(form.elements, function (f) { if (f.name) data[f.name] = f.value.trim(); });
      form.querySelectorAll("[aria-invalid]").forEach(function (f) { f.removeAttribute("aria-invalid"); });
      form.querySelectorAll(".field-error").forEach(function (p) { p.textContent = ""; });
      if (!data.display_name) return showErrors(form, { display_name: "Adı yazmalısın." });
      var btn = form.querySelector("[type=submit]");
      btn.disabled = true;
      CRM.api(customer ? "/api/admin/customers/" + customer.customer_id : "/api/admin/customers",
        { method: customer ? "PATCH" : "POST", body: data })
        .then(function (res) {
          dlg.close();
          CRM.toast(customer ? "Müşteri güncellendi." : "Müşteri eklendi.");
          if (customer) render(document.getElementById("view"), [String(customer.customer_id)]);
          else location.hash = "#musteriler/" + res.customer_id;
        })
        .catch(function (err) { showErrors(form, err.errors || {}, err.message); btn.disabled = false; });
    });
    dlg.showModal();
  }
  function field(name, label, control) {
    return '<div class="field"><label for="md-' + name + '">' + label + "</label>" + control +
      '<p class="field-error" id="md-' + name + '-hata"></p></div>';
  }
  function showErrors(form, errors, message) {
    var first = null;
    Object.keys(errors).forEach(function (k) {
      var input = form.elements[k], p = form.querySelector("#md-" + k + "-hata");
      if (input && p) {
        input.setAttribute("aria-invalid", "true");
        input.setAttribute("aria-describedby", p.id);
        p.textContent = errors[k];
        first = first || input;
      }
    });
    if (!first) form.querySelector("[data-form-error]").textContent = message || "Kaydedilemedi.";
    else first.focus();
  }

  // ---------- 360° profil ----------
  function profile(el, id) {
    CRM.loading(el);
    CRM.api("/api/admin/customers/" + id).then(function (d) {
      var c = d.customer;
      var aov = c.frequency ? c.monetary_kurus / c.frequency : null;
      var consent = function (ch) {
        var s = d.consents.filter(function (x) { return x.channel === ch; })[0];
        return s ? (s.permission_status === "verildi" ? "Verildi" : "Geri alındı") + " · " + CRM.date(s.updated_at) : "İzin yok";
      };
      el.innerHTML = '<div class="profile-view" data-id="' + c.customer_id + '">' +
        '<a class="back" href="#musteriler">← Müşteriler</a>' +
        '<div class="profile-head"><h2>' + CRM.esc(c.display_name) + "</h2>" + CRM.sourceBadge(c.is_synthetic) +
        '<span class="badge badge--seg">' + CRM.esc(c.segment_label) + "</span>" +
        '<span class="badge badge--muted">' + CRM.esc(meta.types[c.customer_type]) + "</span>" +
        (c.status === "pasif" ? '<span class="badge badge--muted">Pasif</span>' : "") +
        '<button class="btn" type="button" data-edit>Düzenle</button></div>' +
        '<section class="kpis" aria-label="Müşteri özeti">' +
        card("Toplam harcama", CRM.money(c.monetary_kurus), "Teslim edilen siparişler") +
        card("Sipariş", c.frequency, "Teslim edilen (F)") +
        card("Ortalama sipariş", aov == null ? "—" : CRM.money(aov), "") +
        card("Son sipariş", daysAgo(c.last_order), c.last_order ? CRM.date(c.last_order) + " (R)" : "") +
        "</section>" +
        '<div class="profile-grid">' +
        '<section class="panel"><h3>Bilgiler</h3><dl class="dl">' +
        "<dt>Müşteri no</dt><dd>" + c.customer_id + "</dd>" +
        "<dt>E-posta</dt><dd>" + CRM.esc(c.email || "—") + "</dd><dt>Telefon</dt><dd>" + CRM.esc(c.phone || "—") + "</dd>" +
        "<dt>Kazanım</dt><dd>" + CRM.esc(meta.channels[c.acquisition_channel]) + "</dd><dt>Kayıt</dt><dd>" + CRM.date(c.created_at) + "</dd>" +
        "<dt>E-posta izni</dt><dd>" + consent("eposta") + "</dd><dt>SMS izni</dt><dd>" + consent("sms") + "</dd>" +
        "</dl></section>" +
        rfmPanel(c) +
        '<section class="panel"><h3>Notlar ve temaslar</h3>' + notesList(d.notes) +
        '<form class="note-form" data-note novalidate><label for="n-text">Not ekle</label>' +
        '<select class="select" name="interaction_type" aria-label="Not türü">' + options(meta.note_types, "not") + "</select>" +
        '<textarea class="input" id="n-text" name="notes" maxlength="1000" required></textarea>' +
        '<p class="field-error" role="alert"></p><button class="btn btn--small" type="submit">Notu kaydet</button></form></section>' +
        "</div>" +
        '<section class="panel" style="margin-top:var(--space-4)"><h3>Siparişler (' + d.orders.length + ")</h3>" + ordersTable(d.orders, d.today) + "</section>" +
        '<div class="profile-grid">' +
        '<section class="panel"><h3>Mesajlar ve talepler (' + d.tickets.length + ")</h3>" + ticketList(d.tickets) + "</section>" +
        '<section class="panel"><h3>Kampanyalar</h3>' + campaignList(d.campaigns) + "</section></div></div>";
      el._customer = c;
    }).catch(function (err) { CRM.error(el, err, function () { profile(el, id); }); });
  }
  // RFM puanları: 1–5, tüm müşteriler içinde beşte birlik dilime göre (kpi-tanimlari.md)
  function rfmPanel(c) {
    if (c.r_score == null) return '<section class="panel"><h3>RFM puanları</h3><p class="state state--small">Teslim edilmiş siparişi olmadığı için puan yok.</p></section>';
    var row = function (letter, name, score, text) {
      return '<li><span class="rfm-score" aria-label="' + name + " puanı " + score + ' / 5">' + letter + " " + score + '</span><span><strong>' + name + "</strong> · " + text + "</span></li>";
    };
    return '<section class="panel"><h3>RFM puanları</h3><ul class="rfm-list">' +
      row("R", "Yakınlık", c.r_score, "son sipariş " + daysAgo(c.last_order) + "; yakın tarih yüksek puan") +
      row("F", "Sıklık", c.f_score, c.frequency + " teslim edilen sipariş") +
      row("M", "Harcama", c.m_score, "toplam " + CRM.money(c.monetary_kurus)) +
      '</ul><p class="field__hint">Her puan 1–5 arası: müşteri, siparişi olan tüm müşteriler içinde hangi beşte birlik dilimdeyse o puanı alır. ' +
      "R, F ve M'nin üçü de en az 4 ise Şampiyonlar segmentine girer (Uykuda, Soğuyan ve Kaybolmak Üzere kuralları önce gelir).</p></section>";
  }
  function card(label, value, hint) {
    return '<article class="panel kpi"><p class="kpi__label">' + label + '</p><p class="kpi__value">' + value + "</p>" +
      (hint ? '<p class="kpi__hint">' + hint + "</p>" : "") + "</article>";
  }
  function notesList(notes) {
    if (!notes.length) return '<p class="state state--small">Henüz not yok.</p>';
    return '<ul class="feed">' + notes.map(function (n) {
      return '<li><span class="feed__meta">' + CRM.date(n.interaction_date) + " " + CRM.time(n.interaction_date) + " · " +
        CRM.esc(meta.note_types[n.interaction_type] || n.interaction_type) + " · " + CRM.label("channel", n.channel) +
        "</span><p>" + CRM.esc(n.notes) + "</p></li>";
    }).join("") + "</ul>";
  }
  function ordersTable(orders, today) {
    if (!orders.length) return '<p class="state state--small">Bu müşterinin siparişi yok.</p>';
    return '<div class="table-wrap"><table class="table"><thead><tr><th scope="col">No</th><th scope="col">Tarih</th><th scope="col">Ürünler</th>' +
      '<th scope="col">Kanal</th><th scope="col">Durum</th><th scope="col" class="num">Tutar</th></tr></thead><tbody>' +
      orders.map(function (o) {
        return "<tr><td>" + CRM.orderNo(o.order_id) + "</td><td>" + CRM.date(o.order_date) + "</td><td>" + CRM.esc(o.items) +
          (o.design_note ? '<br><span class="feed__meta">“' + CRM.esc(o.design_note) + "”</span>" : "") + "</td><td>" +
          CRM.label("channel", o.sales_channel) + "</td><td>" + CRM.label("order", o.order_status) +
          (o.delivered_at ? '<br><span class="feed__meta">' + CRM.date(o.delivered_at) + " " + CRM.time(o.delivered_at) + "</span>" : "") +
          (CRM.due(o, today) ? "<br>" + CRM.dueLabel(CRM.due(o, today)) : "") +
          '</td><td class="num">' + (o.order_status === "iptal" ? "<s>" + CRM.money(o.total_kurus) + "</s>" : CRM.money(o.total_kurus)) + "</td></tr>";
      }).join("") + "</tbody></table></div>";
  }
  function ticketList(tickets) {
    if (!tickets.length) return '<p class="state state--small">Mesaj ya da talep yok.</p>';
    return '<ul class="feed">' + tickets.map(function (t) {
      return '<li><span class="feed__meta">' + CRM.date(t.created_at) + " · " + CRM.label("category", t.category) + " · " +
        CRM.label("ticket", t.status) + (t.assigned_to ? " · " + CRM.esc(t.assigned_to) : "") + "</span><p><strong>" +
        CRM.esc(t.subject) + "</strong> " + CRM.esc(t.message) + "</p></li>";
    }).join("") + "</ul>";
  }
  function campaignList(items) {
    if (!items.length) return '<p class="state state--small">Bu müşteriye kampanya gönderilmedi.</p>';
    return '<ul class="feed">' + items.map(function (k) {
      return '<li><strong>' + CRM.esc(k.campaign_name) + '</strong><p class="feed__meta">' + CRM.date(k.sent) + " · " +
        CRM.label("channel", k.channel) + " · " + (k.converted ? "siparişe döndü" : k.opened ? "açıldı" : "gönderildi") + "</p></li>";
    }).join("") + "</ul>";
  }

  // ---------- Ekran ----------
  function render(el, params) {
    loadMeta().then(function () {
      if (params[0] === "segment") {      // Segmentler ekranından: #musteriler/segment/<anahtar>
        state = { q: "", type: "", segment: meta.segments[params[1]] ? params[1] : "", source: "", status: "", from: "", to: "", sort: "spend", dir: "desc", page: 1 };
        el.innerHTML = listShell();
        return loadList();
      }
      if (params[0]) return profile(el, params[0]);
      el.innerHTML = listShell();
      loadList();
    }).catch(function (err) { CRM.error(el, err, function () { render(el, params); }); });
  }

  CRM.register("musteriler", function (el, params) {
    render(el, params);
    if (el.dataset.customersBound) return;
    el.dataset.customersBound = "1";

    el.addEventListener("input", function (e) {
      if (e.target.id !== "m-q") return;
      clearTimeout(searchTimer);
      searchTimer = setTimeout(function () { state.q = e.target.value.trim(); state.page = 1; loadList(); }, 300);
    });
    el.addEventListener("change", function (e) {
      var f = e.target.closest(".customers-view .toolbar [name]");
      if (!f || f.name === "q") return;
      state[f.name] = f.value; state.page = 1; loadList();
    });
    el.addEventListener("submit", function (e) {
      if (e.target.closest(".customers-view .toolbar")) { e.preventDefault(); return; }
      var form = e.target.closest(".profile-view [data-note]");
      if (!form) return;
      e.preventDefault();
      var err = form.querySelector(".field-error");
      var text = form.notes.value.trim();
      if (text.length < 3) { err.textContent = "Not en az 3 karakter olmalı."; form.notes.focus(); return; }
      var id = form.closest(".profile-view").dataset.id;
      CRM.api("/api/admin/customers/" + id + "/notes", { method: "POST", body: { notes: text, interaction_type: form.interaction_type.value } })
        .then(function () { CRM.toast("Not kaydedildi."); profile(el, id); })
        .catch(function (e2) { err.textContent = e2.message; });
    });
    el.addEventListener("click", function (e) {
      if (!e.target.closest(".customers-view, .profile-view")) return;
      var t;
      if ((t = e.target.closest("[data-sort]"))) {
        state.dir = state.sort === t.dataset.sort && state.dir === "desc" ? "asc" : "desc";
        state.sort = t.dataset.sort; state.page = 1; loadList();
      } else if ((t = e.target.closest("[data-page]"))) {
        state.page += Number(t.dataset.page); loadList();
      } else if (e.target.closest("[data-clear]")) {
        state = { q: "", type: "", segment: "", source: "", status: "", from: "", to: "", sort: "created", dir: "desc", page: 1 };
        render(el, []);
      } else if (e.target.closest("[data-new]")) {
        customerDialog(null);
      } else if (e.target.closest("[data-edit]")) {
        customerDialog(el._customer);
      }
    });
  });
})();
