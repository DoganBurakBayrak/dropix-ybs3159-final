/* REFRESH Asistan penceresi: sitede müşteri modu, CRM'de yönetici modu (window.REFRESH_ASSISTANT = { mode: "admin" }).
   Sohbet sunucuda saklanmaz; yalnızca bu sekmede (sessionStorage) tutulur, sekme kapanınca silinir.
   Bekleyen sipariş özetinin yalnızca kimliği saklanır; özet sayfa açılınca sunucudan geri istenir. */
(function () {
  "use strict";

  var ADMIN = (window.REFRESH_ASSISTANT || {}).mode === "admin";
  var API = ADMIN ? "/api/assistant/admin" : "/api/assistant/customer";
  var STORE = ADMIN ? "refresh-assistant-admin" : "refresh-assistant";
  var TITLE = ADMIN ? "REFRESH Asistan · Yönetici" : "REFRESH Asistan";
  var GREETING = ADMIN
    ? "Merhaba. \"Bu hafta nasıl geçti?\" diye sorabilir ya da bir segment için kampanya metni isteyebilirsin."
    : "Merhaba, ben REFRESH Asistan. Ürünler, fiyatlar, çalışma saatleri ya da sipariş için yazabilirsin.";
  var NOTE = ADMIN
    ? "Google Gemini'ye yalnızca toplu CRM değerleri gider; müşteri adı, telefonu ve e-postası gönderilmez. Sohbet kaydedilmez."
    : "Yazdıkların yanıt üretmek için Google Gemini'ye iletilir. Sohbet kaydedilmez. ";
  // Yanıtlarda bağlantıya çevrilen yerler: sitede sayfa adları, CRM'de ekran adresleri
  var LINKS = ADMIN ? /#(bugun|analiz|musteriler|segmentler|mesajlar|kampanyalar)(\/\d+)?/g
                    : /\/?(index|urunler|galeri|hakkimizda|siparis|iletisim|kvkk)\.html/g;
  var TIMEOUT_MS = 30000;
  var TIMEOUT_TEXT = "Asistan şu an yanıt veremiyor, lütfen tekrar dene ya da bize ulaş.";
  var EXPIRED = "Özetin süresi doldu, asistandan yeniden isteyebilirsin.";
  var ORDER_LABELS = [["product", "Ürün"], ["quantity", "Adet"], ["unit_price", "Birim fiyat"], ["total", "Toplam"],
    ["date", "Tarih"], ["time", "Saat"], ["note", "Fikir notu"], ["name", "Ad"], ["phone", "Telefon"], ["email", "E-posta"]];

  var state = load();
  var busy = false;

  function load() {
    try {
      var s = JSON.parse(sessionStorage.getItem(STORE));
      if (s && Array.isArray(s.messages)) return s;
    } catch (e) { /* bozuk kayıt: sıfırdan başla */ }
    return { messages: [], open: false, pendingId: null };
  }
  function save() {
    try {
      sessionStorage.setItem(STORE, JSON.stringify({ messages: state.messages, open: state.open, pendingId: state.pendingId || null }));
    } catch (e) { /* yer yoksa geç */ }
  }

  function el(tag, attrs, text) {
    var n = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) { n.setAttribute(k, attrs[k]); });
    if (text != null) n.textContent = text;
    return n;
  }

  // ---------- Arayüz ----------
  // CRM'de sağ alttaki mevcut "Asistan" butonu kullanılır
  var fab = ADMIN ? document.getElementById("assistant") : el("button", { type: "button", class: "btn btn--primary ast-fab" }, "REFRESH Asistan");
  if (!fab) return;
  fab.setAttribute("aria-label", ADMIN ? "Yönetici asistanını aç" : "REFRESH Asistan'ı aç");
  fab.setAttribute("aria-expanded", "false");
  fab.setAttribute("aria-controls", "ast-panel");
  var panel = el("section", { id: "ast-panel", class: "ast-panel", role: "dialog", "aria-labelledby": "ast-title", hidden: "" });
  var head = el("div", { class: "ast-head" });
  head.appendChild(el("h2", { id: "ast-title" }, TITLE));
  var clearBtn = el("button", { type: "button", class: "ast-clear" }, "Sohbeti temizle");
  var closeBtn = el("button", { type: "button", class: "ast-close", "aria-label": "Asistanı kapat" }, "×");
  head.appendChild(clearBtn);
  head.appendChild(closeBtn);
  var log = el("div", { class: "ast-log", role: "log", "aria-live": "polite" });
  var form = el("form", { class: "ast-form" });
  var input = el("input", { type: "text", maxlength: "1000", autocomplete: "off", "aria-label": "Mesajın",
    placeholder: "Bir şey sor…" });
  var send = el("button", { type: "submit", class: "btn btn--primary" }, "Gönder");
  form.appendChild(input);
  form.appendChild(send);
  var note = el("p", { class: "ast-note" }, NOTE);
  if (!ADMIN) note.appendChild(el("a", { href: "iletisim.html" }, "Bize ulaş"));
  [head, log, form, note].forEach(function (n) { panel.appendChild(n); });
  if (!ADMIN) document.body.appendChild(fab);
  document.body.appendChild(panel);

  // Yalnızca bilinen yerlere bağlantı; geri kalan her şey düz metin
  function addText(node, text) {
    var last = 0, m;
    text = text.replace(/\*\*/g, "");
    LINKS.lastIndex = 0;
    while ((m = LINKS.exec(text))) {
      node.appendChild(document.createTextNode(text.slice(last, m.index)));
      node.appendChild(el("a", { href: ADMIN ? m[0] : m[1] + ".html" }, m[0]));
      last = LINKS.lastIndex;
    }
    node.appendChild(document.createTextNode(text.slice(last)));
  }

  function bubble(role, text) {
    var p = el("p", { class: "ast-msg ast-msg--" + role });
    addText(p, text);
    log.appendChild(p);
    log.scrollTop = log.scrollHeight;
    return p;
  }

  function render() {
    log.textContent = "";
    bubble("bot", GREETING);
    state.messages.forEach(function (m) { bubble(m.role === "user" ? "user" : "bot", m.text); });
  }

  function setOpen(open) {
    state.open = open;
    save();
    panel.hidden = !open;
    fab.hidden = open;
    fab.setAttribute("aria-expanded", String(open));
    if (open) { log.scrollTop = log.scrollHeight; input.focus(); } else { fab.focus(); }
  }

  fab.addEventListener("click", function () { setOpen(true); });
  closeBtn.addEventListener("click", function () { setOpen(false); });
  clearBtn.addEventListener("click", function () {
    state.messages = [];
    state.pendingId = null;   // bekleyen taslağın kimliği de sekmeden silinir
    save();
    render();
    input.focus();
  });
  panel.addEventListener("keydown", function (e) { if (e.key === "Escape") setOpen(false); });

  // ---------- Sunucu çağrısı (30 sn sınırı) ----------
  function post(url, body) {
    var ctrl = new AbortController();
    var timer = setTimeout(function () { ctrl.abort(); }, TIMEOUT_MS);
    return fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal: ctrl.signal
    }).then(function (r) {
      if (ADMIN && r.status === 401) { location.href = "/admin/login"; }
      return r.json().catch(function () { return {}; }).then(function (j) { j.status = r.status; return j; });
    }).finally(function () { clearTimeout(timer); });
  }

  function setBusy(b) {
    busy = b;
    send.disabled = b;
    input.setAttribute("aria-busy", String(b));
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var text = input.value.trim();
    if (!text || busy) return;
    input.value = "";
    state.messages.push({ role: "user", text: text });
    save();
    bubble("user", text);
    var typing = bubble("bot", "yazıyor…");
    typing.classList.add("ast-typing");
    setBusy(true);

    post(API, { messages: state.messages.slice(-10) }).then(function (j) {
      typing.remove();
      if (!j.ok) { bubble("error", j.error || TIMEOUT_TEXT); return; }
      state.messages.push({ role: "assistant", text: j.reply });
      save();
      bubble("bot", j.reply);
      if (j.warning) bubble("warn", j.warning);
      if (j.pending_order) orderCard(j.pending_order);
      if (j.pending_campaign) campaignCard(j.pending_campaign);
    }).catch(function () {
      typing.remove();
      bubble("error", TIMEOUT_TEXT);   // zaman aşımı ya da ağ hatası
    }).finally(function () {
      setBusy(false);
      input.focus();
    });
  });

  // ---------- Onay kartları (kaydı model değil, kullanıcı butonla yapar) ----------
  var cardCount = 0;
  function newCard(title, rows) {
    log.querySelectorAll('.ast-order[data-state="open"]').forEach(function (c) { c.setAttribute("data-state", "old"); });
    var card = el("div", { class: "ast-order", "data-state": "open" });
    card.appendChild(el("h3", {}, title));
    var dl = el("dl");
    rows.forEach(function (r) {
      if (r[1] === undefined || r[1] === null || r[1] === "") return;
      dl.appendChild(el("dt", {}, r[0]));
      dl.appendChild(el("dd", {}, String(r[1])));
    });
    card.appendChild(dl);
    return card;
  }
  function showResult(msg, ok, text) {
    msg.className = "ast-order-msg " + (ok ? "ast-ok" : "ast-err");
    msg.textContent = text;
  }
  function errorText(j) {
    var errs = j.errors ? Object.keys(j.errors).map(function (k) { return j.errors[k]; }).join(" ") : "";
    return errs || j.error || TIMEOUT_TEXT;
  }

  // Müşteri: sipariş özeti; KVKK kutucuğu işaretlenmeden Onayla pasif
  function orderCard(order) {
    state.pendingId = order.id;
    save();
    var card = newCard("Sipariş özeti", ORDER_LABELS.map(function (l) { return [l[1], order[l[0]]]; }));
    var id = "ast-kvkk-" + (++cardCount);
    var check = el("div", { class: "ast-check" });
    var box = el("input", { type: "checkbox", id: id });
    var label = el("label", { for: id });
    label.appendChild(el("a", { href: "kvkk.html", target: "_blank", rel: "noopener" }, "KVKK aydınlatma metnini"));
    label.appendChild(document.createTextNode(" okudum, bilgilerimin bu sipariş için kullanılmasını onaylıyorum."));
    check.appendChild(box);
    check.appendChild(label);
    var ok = el("button", { type: "button", class: "btn btn--primary", disabled: "" }, "Onayla");
    var msg = el("p", { class: "ast-order-msg", role: "status" });
    [check, ok, msg].forEach(function (n) { card.appendChild(n); });
    log.appendChild(card);
    log.scrollTop = log.scrollHeight;

    box.addEventListener("change", function () { ok.disabled = !box.checked; });
    ok.addEventListener("click", function () {
      if (!box.checked) return;
      ok.disabled = true;
      showResult(msg, true, "Kaydediliyor…");
      post(API + "/confirm", { pending_id: order.id, kvkk: true }).then(function (j) {
        if (j.ok) {
          card.setAttribute("data-state", "done");
          showResult(msg, true, j.message);
          state.messages = [];   // kişisel bilgiler sekmede tutulmasın
          state.pendingId = null;
          save();
        } else {
          showResult(msg, false, errorText(j));
          ok.disabled = !box.checked;
          if (j.errors && j.errors.pending_id) { state.pendingId = null; save(); card.setAttribute("data-state", "old"); }
        }
      }).catch(function () { showResult(msg, false, TIMEOUT_TEXT); ok.disabled = !box.checked; });
    });
  }

  // Yönetici: kampanya taslağı; kanal seçilip "Taslak olarak kaydet" ile Kampanyalar'a yazılır
  function campaignCard(c) {
    var a = c.audience || {};
    var card = newCard("Kampanya taslağı", [
      ["Segment", c.segment_label], ["Kampanya adı", c.name],
      ["Hedef kitle", a.members + " aktif müşteri · e-posta izinli " + a.eposta + " · SMS izinli " + a.sms],
      ["SMS (" + c.sms.length + " karakter)", c.sms], ["E-posta konusu", c.subject], ["E-posta metni", c.body]
    ]);
    var id = "ast-channel-" + (++cardCount);
    var row = el("div", { class: "ast-check" });
    row.appendChild(el("label", { for: id }, "Kanal"));
    var select = el("select", { id: id, class: "ast-select" });
    select.appendChild(el("option", { value: "eposta" }, "E-posta"));
    select.appendChild(el("option", { value: "sms" }, "SMS"));
    row.appendChild(select);
    var ok = el("button", { type: "button", class: "btn btn--primary" }, "Taslak olarak kaydet");
    var msg = el("p", { class: "ast-order-msg", role: "status" });
    [row, ok, msg].forEach(function (n) { card.appendChild(n); });
    log.appendChild(card);
    log.scrollTop = log.scrollHeight;

    ok.addEventListener("click", function () {
      ok.disabled = true;
      showResult(msg, true, "Kaydediliyor…");
      post(API + "/campaign", { pending_id: c.id, channel: select.value }).then(function (j) {
        if (j.ok) {
          card.setAttribute("data-state", "done");
          showResult(msg, true, j.message + " ");
          msg.appendChild(el("a", { href: "#kampanyalar/" + j.campaign_id }, "Kampanyalar ekranında aç"));
        } else {
          showResult(msg, false, errorText(j));
          ok.disabled = false;
          if (j.errors && j.errors.pending_id) card.setAttribute("data-state", "old");
        }
      }).catch(function () { showResult(msg, false, TIMEOUT_TEXT); ok.disabled = false; });
    });
  }

  // Sayfa değişince bekleyen sipariş özeti kartını geri getir (yalnızca sitede)
  function restorePending() {
    if (ADMIN || !state.pendingId) return;
    post(API + "/pending", { pending_id: state.pendingId }).then(function (j) {
      if (j.ok && j.pending_order) { orderCard(j.pending_order); return; }
      state.pendingId = null;
      save();
      bubble("bot", EXPIRED);
    }).catch(function () { /* ağ hatası: kimlik kalsın, sonraki sayfada yeniden denenir */ });
  }

  render();
  restorePending();
  state.open = !!state.open;
  panel.hidden = !state.open;
  fab.hidden = state.open;     // CRM'de buton gizli gelir; rol uygunsa burada görünür
  fab.setAttribute("aria-expanded", String(state.open));
})();
