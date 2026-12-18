/* REFRESH Asistan: sağ alttaki buton ve sohbet penceresi.
   Sohbet sunucuda saklanmaz; yalnızca bu sekmede (sessionStorage) tutulur, sekme kapanınca silinir.
   Bekleyen sipariş özetinin yalnızca kimliği saklanır; özet sayfa açılınca sunucudan geri istenir. */
(function () {
  "use strict";

  var API = "/api/assistant/customer";
  var TIMEOUT_MS = 30000;
  var TIMEOUT_TEXT = "Asistan şu an yanıt veremiyor, lütfen tekrar dene ya da bize ulaş.";
  var GREETING = "Merhaba, ben REFRESH Asistan. Ürünler, fiyatlar, çalışma saatleri ya da sipariş için yazabilirsin.";
  var STORE = "refresh-assistant";
  var EXPIRED = "Özetin süresi doldu, asistandan yeniden isteyebilirsin.";
  var LABELS = [["product", "Ürün"], ["quantity", "Adet"], ["unit_price", "Birim fiyat"], ["total", "Toplam"],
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
  var fab = el("button", { type: "button", class: "btn btn--primary ast-fab", "aria-label": "REFRESH Asistan'ı aç",
    "aria-expanded": "false", "aria-controls": "ast-panel" }, "REFRESH Asistan");
  var panel = el("section", { id: "ast-panel", class: "ast-panel", role: "dialog", "aria-labelledby": "ast-title", hidden: "" });
  var head = el("div", { class: "ast-head on-dark" });
  head.appendChild(el("h2", { id: "ast-title" }, "REFRESH Asistan"));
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
  var note = el("p", { class: "ast-note" },
    "Yazdıkların yanıt üretmek için Google Gemini'ye iletilir. Sohbet kaydedilmez. ");
  note.appendChild(el("a", { href: "iletisim.html" }, "Bize ulaş"));
  [head, log, form, note].forEach(function (n) { panel.appendChild(n); });
  document.body.appendChild(fab);
  document.body.appendChild(panel);

  // Yalnızca bilinen site sayfalarına bağlantı; geri kalan her şey düz metin
  function addText(node, text) {
    var re = /\/?(index|urunler|galeri|hakkimizda|siparis|iletisim|kvkk)\.html/g, last = 0, m;
    text = text.replace(/\*\*/g, "");
    while ((m = re.exec(text))) {
      node.appendChild(document.createTextNode(text.slice(last, m.index)));
      node.appendChild(el("a", { href: m[1] + ".html" }, m[0]));
      last = re.lastIndex;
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
      if (j.pending_order) orderCard(j.pending_order);
    }).catch(function () {
      typing.remove();
      bubble("error", TIMEOUT_TEXT);   // zaman aşımı ya da ağ hatası
    }).finally(function () {
      setBusy(false);
      input.focus();
    });
  });

  // ---------- Sipariş özeti: KVKK kutucuğu işaretlenmeden Onayla pasif ----------
  var cardCount = 0;
  function orderCard(order) {
    log.querySelectorAll('.ast-order[data-state="open"]').forEach(function (c) { c.setAttribute("data-state", "old"); });
    state.pendingId = order.id;
    save();
    var id = "ast-kvkk-" + (++cardCount);
    var card = el("div", { class: "ast-order", "data-state": "open" });
    card.appendChild(el("h3", {}, "Sipariş özeti"));
    var dl = el("dl");
    LABELS.forEach(function (l) {
      if (!order[l[0]] && order[l[0]] !== 0) return;
      dl.appendChild(el("dt", {}, l[1]));
      dl.appendChild(el("dd", {}, String(order[l[0]])));
    });
    card.appendChild(dl);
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
      msg.className = "ast-order-msg";
      msg.textContent = "Kaydediliyor…";
      post(API + "/confirm", { pending_id: order.id, kvkk: true }).then(function (j) {
        if (j.ok) {
          card.setAttribute("data-state", "done");
          msg.className = "ast-order-msg msg-success";
          msg.textContent = j.message;
          state.messages = [];   // kişisel bilgiler sekmede tutulmasın
          state.pendingId = null;
          save();
        } else {
          msg.className = "ast-order-msg msg-error";
          var errs = j.errors ? Object.keys(j.errors).map(function (k) { return j.errors[k]; }).join(" ") : "";
          msg.textContent = errs || j.error || TIMEOUT_TEXT;
          ok.disabled = !box.checked;
          if (j.errors && j.errors.pending_id) { state.pendingId = null; save(); card.setAttribute("data-state", "old"); }
        }
      }).catch(function () {
        msg.className = "ast-order-msg msg-error";
        msg.textContent = TIMEOUT_TEXT;
        ok.disabled = !box.checked;
      });
    });
  }

  // Sayfa değişince bekleyen özet kartını geri getir
  function restorePending() {
    if (!state.pendingId) return;
    post(API + "/pending", { pending_id: state.pendingId }).then(function (j) {
      if (j.ok && j.pending_order) { orderCard(j.pending_order); return; }
      state.pendingId = null;
      save();
      bubble("bot", EXPIRED);
    }).catch(function () { /* ağ hatası: kimlik kalsın, sonraki sayfada yeniden denenir */ });
  }

  render();
  restorePending();
  if (state.open) { panel.hidden = false; fab.hidden = true; fab.setAttribute("aria-expanded", "true"); }
})();
