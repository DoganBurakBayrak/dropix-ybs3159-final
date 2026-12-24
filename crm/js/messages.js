/* Dropix CRM · Mesajlar: iletişim formu, mağaza ve asistan talepleri; sorumlu, öncelik, durum
   #mesajlar · #mesajlar/<id> (ayrıntı, yanıt geçmişi ve e-postayla yanıt) */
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

  function badges(t) {
    return CRM.sourceBadge(t.is_synthetic) +
      '<span class="badge badge--muted">' + CRM.esc(meta.categories[t.category]) + "</span>" +
      (t.answered ? '<span class="badge badge--seg">Yanıtlandı</span>' : "") +
      (t.priority === "yuksek" ? '<span class="badge badge--urgent">Yüksek öncelik</span>' : "");
  }
  function metaLine(t) {
    var who = t.customer_id ?
      (CRM.screens.indexOf("musteriler") > -1 ? '<a href="#musteriler/' + t.customer_id + '">' + CRM.esc(t.customer_name) + "</a>" : CRM.esc(t.customer_name)) +
        (t.sender_name && t.sender_name !== t.customer_name ? " (gönderen: " + CRM.esc(t.sender_name) + ")" : "") :
      CRM.esc(t.sender_name || "Adsız") + ' <span class="badge badge--muted">müşteri kaydı yok</span>';
    return '<p class="feed__meta">' + ticketNo(t.ticket_id) + " · " + who + (t.sender_email ? " · " + CRM.esc(t.sender_email) : "") +
      " · " + CRM.esc(meta.sources[t.source]) + " · " + CRM.date(t.created_at) + " " + CRM.time(t.created_at) +
      (t.related_order_id ? " · Sipariş " + CRM.orderNo(t.related_order_id) : "") +
      (t.resolved_at ? " · Çözüldü: " + CRM.date(t.resolved_at) + " " + CRM.time(t.resolved_at) : "") + "</p>";
  }
  function controls(t) {
    return '<div class="msg__actions">' +
      '<label>Sorumlu <select class="select" data-field="assigned_to">' + options(teamMap(), t.assigned_to || "", "Atanmadı") + "</select></label>" +
      '<label>Öncelik <select class="select" data-field="priority">' + options(meta.priorities, t.priority) + "</select></label>" +
      '<label>Durum <select class="select" data-field="status">' + options(meta.statuses, t.status) + "</select></label></div>";
  }
  function urgent(t) { return t.priority === "yuksek" && t.status !== "cozuldu" ? " msg--urgent" : ""; }

  // Listede mesajın yalnızca ilk iki satırı görünür; tamamı ve yanıt ayrıntı ekranında
  function item(t) {
    return '<li class="panel msg' + urgent(t) + '" data-ticket="' + t.ticket_id + '">' +
      '<div class="msg__head"><a class="msg__link" href="#mesajlar/' + t.ticket_id + '">' + CRM.esc(t.subject) + "</a>" + badges(t) + "</div>" +
      metaLine(t) + '<p class="msg__text msg__text--short">' + CRM.esc(t.message) + "</p>" + controls(t) + "</li>";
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

  // ---------- Ayrıntı ----------
  var RESULTS = { gonderildi: "Gönderildi", gonderilemedi: "Gönderilemedi", gonderiliyor: "Sonuç belirsiz" };

  function detail(el, id) {
    CRM.loading(el);
    CRM.api("/api/admin/tickets/" + id).then(function (d) {
      if (location.hash !== "#mesajlar/" + id) return;      // yanıt gelene kadar başka ekrana geçilmiş
      meta = d.meta;
      el.innerHTML = '<div class="messages-view"><a class="back" href="#mesajlar">← Mesajlar</a>' +
        '<section class="panel msg" id="msg-detail"></section>' +
        '<section class="panel msg-reply"><h3>Yanıt</h3><div id="msg-reply"></div><p id="msg-reply-result" role="status"></p></section>' +
        '<section class="panel msg-reply"><h3>Yanıt geçmişi</h3><div id="msg-replies"></div></section></div>';
      render(d);
      replyBox(d);
    }).catch(function (err) { CRM.error(el, err, function () { detail(el, id); }); });
  }
  function render(d) {
    var box = document.getElementById("msg-detail"), t = d.ticket;
    if (!box) return;
    box.className = "panel msg" + urgent(t);
    box.dataset.ticket = t.ticket_id;
    box.innerHTML = '<div class="msg__head"><h2>' + CRM.esc(t.subject) + "</h2>" + badges(t) + "</div>" + metaLine(t) +
      (d.design ? '<div class="msg-design"><div data-preview></div><div><dl class="dl">' + d.design.summary.map(function (r) {
        return "<dt>" + CRM.esc(r[0]) + '</dt><dd class="msg__text">' + CRM.esc(r[1]) + "</dd>";
      }).join("") + '</dl><p class="msg-design__check">' + CRM.esc(d.design.check) + '</p><p class="field__hint">Önizleme temsilidir.</p>' +
        '<button class="btn btn--small" type="button" data-sheet>İş föyü (PDF)</button></div></div>'
        : '<p class="msg__text">' + CRM.esc(t.message) + "</p>") + controls(t);
    if (d.design) box.querySelector("[data-preview]").appendChild(window.DropixDesign.render(d.design.fields, d.design.options));
    document.getElementById("msg-replies").innerHTML = d.replies.length ? '<ul class="feed">' + d.replies.map(function (r) {
      return '<li><span class="feed__meta">' + CRM.date(r.created_at) + " " + CRM.time(r.created_at) + " · " + CRM.esc(r.role_label) +
        "</span> <span class=\"badge " + (r.result === "gonderildi" ? "badge--seg" : "badge--urgent") + '">' + RESULTS[r.result] + "</span>" +
        "<p><strong>" + CRM.esc(r.subject) + '</strong></p><p class="msg__text">' + CRM.esc(r.body) + "</p></li>";
    }).join("") + "</ul>" : '<p class="state state--small">Henüz yanıt yok.</p>';
  }
  // Föy, talep sunucudan yeniden okunarak açılır: rolün yetkisi o anda da denetlenir
  function openSheet(btn, id) {
    btn.disabled = true;
    CRM.api("/api/admin/tickets/" + id).then(function (d) {
      return window.DropixJobSheet.print(d, ticketNo(d.ticket.ticket_id));
    }).catch(function (err) { CRM.toast(err.message); }).finally(function () { btn.disabled = false; });
  }
  // Mesajı ve geçmişi yeniler; yazılmakta olan yanıta dokunmaz
  function refresh(id) {
    CRM.api("/api/admin/tickets/" + id).then(function (d) {
      if (location.hash === "#mesajlar/" + id) render(d);
    }).catch(function (err) { CRM.toast(err.message); });
  }

  // ---------- Yanıt ----------
  function replyBox(d) {
    var box = document.getElementById("msg-reply");
    box.innerHTML = '<button class="btn btn--primary" type="button"' + (d.reply_blocked ? " disabled" : "") + ">Yanıtla</button>" +
      (d.reply_blocked ? '<p class="field__hint">' + CRM.esc(d.reply_blocked) + "</p>" : "");
    box.querySelector("button").addEventListener("click", function () { replyForm(box, d); });
  }
  function replyForm(box, d) {
    var id = d.ticket.ticket_id;
    document.getElementById("msg-reply-result").textContent = "";
    box.innerHTML = '<form class="reply-form" novalidate>' +
      '<div class="field"><label for="yf-kalip">Hazır kalıp</label><select class="select" id="yf-kalip"><option value="">Kalıp seç</option>' +
      d.templates.map(function (t) { return '<option value="' + t.key + '">' + CRM.esc(t.label) + "</option>"; }).join("") + "</select></div>" +
      '<p class="field__hint" id="yf-not"></p>' +
      '<div class="field"><label for="yf-konu">Konu</label><p class="field__hint">' + CRM.esc(d.subject_prefix) + "…</p>" +
      '<input class="input" id="yf-konu" name="subject" maxlength="80"><p class="field-error" id="yf-konu-hata"></p></div>' +
      '<div class="field"><label for="yf-metin">Metin</label>' +
      '<textarea class="input" id="yf-metin" name="body" rows="12" maxlength="3000"></textarea><p class="field-error" id="yf-metin-hata"></p></div>' +
      '<p class="field-error" id="yf-hata" role="alert"></p>' +
      '<div class="dialog__actions"><button class="btn" type="button" data-cancel>Vazgeç</button>' +
      '<button class="btn btn--primary" type="submit">Önizle</button></div></form>';
    var f = box.querySelector("form"), pick = f.querySelector("#yf-kalip"), filled = "", lastPick = "";
    pick.addEventListener("change", function () {
      var t = d.templates.filter(function (x) { return x.key === pick.value; })[0];
      if (f.body.value.trim() && f.body.value !== filled && !window.confirm("Yazdığın metin silinip kalıp yazılsın mı?")) {
        pick.value = lastPick;
        return;
      }
      lastPick = pick.value;
      f.subject.value = t ? t.subject : "";
      f.body.value = filled = t ? t.body : "";
      f.querySelector("#yf-not").textContent = t ? t.hint : "";
    });
    f.querySelector("[data-cancel]").addEventListener("click", function () { replyBox(d); });
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      var btn = f.querySelector("[type=submit]");
      errors(f, {}, "");
      btn.disabled = true;
      CRM.api("/api/admin/tickets/" + id + "/reply/preview", { method: "POST", body: { subject: f.subject.value, body: f.body.value } })
        .then(function (p) { if (f.isConnected) confirmDialog(id, p, f, d); })
        .catch(function (err) { errors(f, err.errors || {}, err.message); })
        .finally(function () { btn.disabled = false; });
    });
    pick.focus();
  }
  function errors(f, map, message) {
    var first = null;
    [["subject", "yf-konu"], ["body", "yf-metin"]].forEach(function (p) {
      var input = f.elements[p[0]];
      f.querySelector("#" + p[1] + "-hata").textContent = map[p[0]] || "";
      if (map[p[0]]) {
        input.setAttribute("aria-invalid", "true");
        input.setAttribute("aria-describedby", p[1] + "-hata");
        first = first || input;
      } else input.removeAttribute("aria-invalid");
    });
    f.querySelector("#yf-hata").textContent = first ? "" : message;
    if (first) first.focus();
  }
  function confirmDialog(id, p, f, d) {
    var dlg = document.createElement("dialog");
    dlg.className = "dialog campaign-texts";
    dlg.setAttribute("aria-labelledby", "yd-title");
    dlg.innerHTML = '<h2 id="yd-title">Yanıt gönderilsin mi?</h2>' +
      "<h4>Alıcı</h4><p>" + CRM.esc(p.to) + "</p><h4>Konu</h4><p>" + CRM.esc(p.subject) + "</p>" +
      '<h4>Metin</h4><p class="campaign-texts__body">' + CRM.esc(p.body) + "</p>" +
      '<div class="dialog__actions"><button class="btn" type="button" data-cancel>Vazgeç</button>' +
      '<button class="btn btn--primary" type="button" data-send>Gönder</button></div>';
    document.body.appendChild(dlg);
    dlg.addEventListener("close", function () { dlg.remove(); });
    dlg.querySelector("[data-cancel]").addEventListener("click", function () { dlg.close(); });
    dlg.querySelector("[data-send]").addEventListener("click", function () {
      var result = document.getElementById("msg-reply-result"), btn = f.querySelector("[type=submit]");
      dlg.close();
      btn.disabled = true;
      result.className = "";
      result.textContent = "Gönderiliyor…";
      CRM.api("/api/admin/tickets/" + id + "/reply", { method: "POST", body: { code: p.code } }).then(function (res) {
        result.textContent = res.message;
        if (f.isConnected) replyBox(d);
      }).catch(function (err) {
        result.className = "field-error";
        result.textContent = err.message;      // yazılan metin formda kalır, yeniden göndermek için yeni onay gerekir
      }).finally(function () { btn.disabled = false; refresh(id); });
    });
    dlg.showModal();
  }

  CRM.register("mesajlar", function (el, params) {
    if (params[0]) detail(el, params[0]);
    else { el.innerHTML = shell(); load(); }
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
          reload(li);   // durum değiştiyse mesaj sekmesinden çıkar, sayılar güncellenir
        })
        .catch(function (err) { CRM.toast(err.message); reload(li); });
    });
    function reload(box) { if (box.id === "msg-detail") refresh(box.dataset.ticket); else load(); }
    el.addEventListener("click", function (e) {
      if (!e.target.closest(".messages-view")) return;
      var t;
      if ((t = e.target.closest("[data-view]"))) { state.view = t.dataset.view; state.page = 1; load(); }
      else if ((t = e.target.closest("[data-page]"))) { state.page += Number(t.dataset.page); load(); }
      else if ((t = e.target.closest("[data-sheet]"))) openSheet(t, t.closest("[data-ticket]").dataset.ticket);
    });
  });
})();
