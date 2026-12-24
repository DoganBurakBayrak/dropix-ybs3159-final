/* Dropix Asistan penceresi: sitede müşteri modu, CRM'de yönetici modu (window.DROPIX_ASSISTANT = { mode: "admin" }).
   Sohbet sunucuda saklanmaz; yalnızca bu sekmede (sessionStorage) tutulur, sekme kapanınca silinir.
   Bekleyen sipariş özetinin yalnızca kimliği saklanır; özet sayfa açılınca sunucudan geri istenir. */
(function () {
  "use strict";

  var ADMIN = (window.DROPIX_ASSISTANT || {}).mode === "admin";
  var API = ADMIN ? "/api/assistant/admin" : "/api/assistant/customer";
  var STORE = ADMIN ? "dropix-assistant-admin" : "dropix-assistant";
  var TITLE = ADMIN ? "Dropix Asistan · Yönetici" : "Dropix Asistan";
  var GREETING = ADMIN
    ? "Merhaba. \"Bu hafta nasıl geçti?\" diye sorabilir ya da bir segment için kampanya metni isteyebilirsin."
    : "Merhaba, ben Dropix Asistan. Ürünler, fiyatlar, çalışma saatleri ya da sipariş için yazabilirsin.";
  var NOTE = ADMIN
    ? "Google Gemini'ye yalnızca toplu CRM değerleri gider; müşteri adı, telefonu ve e-postası gönderilmez. Sohbet kaydedilmez."
    : "Yazdıkların yanıt üretmek için Google Gemini'ye iletilir. Sohbet kaydedilmez. ";
  // Yanıtlarda bağlantıya çevrilen yerler: sitede sayfa adları, CRM'de ekran adresleri
  var LINKS = ADMIN ? /#(bugun|analiz|musteriler|segmentler|mesajlar|kampanyalar)(\/\d+)?/g
                    : /\/?(index|urunler|galeri|hakkimizda|siparis|iletisim|kvkk)\.html/g;
  // Masaüstü uygulamasından gelen tasarım alanları (#tasarim=...): okunur okunmaz adres çubuğundan silinir
  var incoming = !ADMIN && location.hash.indexOf("#tasarim=") === 0 ? location.hash.slice(9) : null;
  if (incoming !== null) history.replaceState(null, "", location.pathname + location.search);
  var TIMEOUT_MS = 30000;
  var TIMEOUT_TEXT = "Asistan şu an yanıt veremiyor, lütfen tekrar dene ya da bize ulaş.";
  var EXPIRED = "Özetin süresi doldu, asistandan yeniden isteyebilirsin.";
  var ORDER_LABELS = [["product", "Ürün"], ["quantity", "Adet"], ["unit_price", "Birim fiyat"], ["total", "Toplam"],
    ["date", "Tarih"], ["time", "Saat"], ["note", "Fikir notu"], ["name", "Ad"], ["phone", "Telefon"], ["email", "E-posta"]];

  var state = load();
  var busy = false;
  var opener = null;   // asistanı açan sayfa düğmesi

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
  var fab = ADMIN ? document.getElementById("assistant") : el("button", { type: "button", class: "btn btn--primary ast-fab" }, "Dropix Asistan");
  if (!fab) return;
  fab.setAttribute("aria-label", ADMIN ? "Yönetici asistanını aç" : "Dropix Asistan'ı aç");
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
  // Sohbetten ayrı ikinci bölüm: yöneticide "Kampanya metni yaz", sitede "Tasarımını anlat"
  var tabs = el("div", { class: "ast-tabs", role: "group", "aria-label": "Bölüm" });
  var chatTab = el("button", { type: "button", "aria-pressed": "true" }, "Sohbet");
  var secondTab = el("button", { type: "button", "aria-pressed": "false" }, ADMIN ? "Kampanya metni yaz" : "Tasarımını anlat");
  tabs.appendChild(chatTab);
  tabs.appendChild(secondTab);
  var second = el("div", { class: "ast-log " + (ADMIN ? "ast-camp" : "ast-design"), hidden: "" });
  chatTab.addEventListener("click", function () { showTab(false); });
  secondTab.addEventListener("click", function () { showTab(true); });
  function showTab(on) {
    tabs.children[0].setAttribute("aria-pressed", String(!on));
    tabs.children[1].setAttribute("aria-pressed", String(on));
    log.hidden = form.hidden = clearBtn.hidden = on;
    second.hidden = !on;
    panel.classList.toggle("ast-panel--design", on && !ADMIN);
    if (!on) input.focus();
    else if (ADMIN) campaignForm();
    else designForm(null);
  }
  // Tasarım bölümünün betikleri ilk açılışta yüklenir
  function designForm(fields) {
    if (second.dataset.ready) return;
    second.dataset.ready = "1";
    var left = 2;
    ["js/design-preview.js", "js/design.js"].forEach(function (src) {
      var s = el("script", { src: src });
      s.addEventListener("load", function () {
        if (--left === 0) window.DropixDesignForm(second, { post: post, el: el, api: API + "/design", errorText: errorText, timeout: TIMEOUT_TEXT }, fields);
      });
      s.addEventListener("error", function () { second.textContent = TIMEOUT_TEXT; delete second.dataset.ready; });
      document.head.appendChild(s);
    });
  }
  [head, tabs, log, second, form, note].forEach(function (n) { if (n) panel.appendChild(n); });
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
    if (open) { log.scrollTop = log.scrollHeight; input.focus(); } else { (opener || fab).focus(); opener = null; }
  }

  fab.addEventListener("click", function () { setOpen(true); });
  // Sayfadaki "Asistana sor" düğmeleri: JavaScript yoksa gizli kalır, kapanınca odak düğmeye döner
  document.querySelectorAll("[data-assistant-open]").forEach(function (button) {
    button.hidden = false;
    button.addEventListener("click", function () { opener = button; setOpen(true); });
  });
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

  // ---------- Yönetici: Kampanya metni yaz (model yalnızca metin önerir; kaydı kullanıcı butonla yapar) ----------
  function field(label, control) {
    var id = "ast-f-" + (++cardCount);
    control.id = id;
    var wrap = el("div", { class: "ast-field" });
    wrap.appendChild(el("label", { for: id }, label));
    wrap.appendChild(control);
    return wrap;
  }
  function campaignForm() {
    if (second.dataset.ready) { return; }
    second.dataset.ready = "1";
    var segment = el("select", { class: "ast-select" });
    var go = el("button", { type: "button", class: "btn btn--primary" }, "Metni yaz");
    var status = el("p", { class: "ast-order-msg", role: "status" });
    var result = el("div");
    second.appendChild(field("Segment", segment));
    second.appendChild(go);
    second.appendChild(status);
    second.appendChild(result);
    segment.focus();

    post(API + "/campaign-options", {}).then(function (j) {
      if (!j.ok) { showResult(status, false, j.error || TIMEOUT_TEXT); return; }
      j.targets.forEach(function (t) { segment.appendChild(el("option", { value: t.key }, t.label)); });
    }).catch(function () { showResult(status, false, TIMEOUT_TEXT); });

    go.addEventListener("click", function () {
      if (!segment.value) return;
      go.disabled = true;
      result.textContent = "";
      showResult(status, true, "yazıyor…");
      post(API + "/campaign-text", { segment: segment.value }).then(function (j) {
        if (!j.ok) { showResult(status, false, j.error || TIMEOUT_TEXT); return; }
        status.textContent = "";
        preview(result, j.campaign);
      }).catch(function () { showResult(status, false, TIMEOUT_TEXT); })
        .finally(function () { go.disabled = false; });
    });
  }
  function preview(box, c) {
    var a = c.audience || {};
    box.appendChild(el("p", { class: "ast-note ast-note--inline" },
      c.segment_label + ": " + a.members + " aktif müşteri · e-posta izinli " + a.eposta +
      ". Metni düzenleyebilirsin; kaydedince Kampanyalar'a taslak olarak düşer, müşterilere mail gitmez."));
    var name = el("input", { type: "text", class: "ast-input", maxlength: "80" }); name.value = c.name;
    box.appendChild(field("Kampanya adı", name));
    var subject = el("input", { type: "text", class: "ast-input", maxlength: "80" }); subject.value = c.email_subject;
    var body = el("textarea", { class: "ast-input", rows: "6", maxlength: "1200" }); body.value = c.email_text;
    box.appendChild(field("E-posta konusu", subject));
    box.appendChild(field("E-posta metni", body));
    var issues = el("p", { class: "ast-msg ast-msg--warn", hidden: "" });
    function showIssues(errs) {
      var list = Object.keys(errs || {}).map(function (k) { return errs[k]; });
      issues.hidden = !list.length;
      issues.textContent = list.length ? "Kontrol: " + list.join(" ") : "";
    }
    showIssues(c.issues);
    box.appendChild(issues);
    var save = el("button", { type: "button", class: "btn btn--primary" }, "Taslak olarak kaydet");
    var msg = el("p", { class: "ast-order-msg", role: "status" });
    box.appendChild(save);
    box.appendChild(msg);
    save.addEventListener("click", function () {
      save.disabled = true;
      showResult(msg, true, "Kaydediliyor…");
      post(API + "/campaign", {
        segment: c.segment, name: name.value.trim(),
        email_subject: subject.value.trim(), email_text: body.value.trim()
      }).then(function (j) {
        if (j.ok) {
          showIssues(null);
          showResult(msg, true, j.message + " ");
          msg.appendChild(el("a", { href: "#kampanyalar/" + j.campaign_id }, "Kampanyalar ekranında aç"));
        } else {
          save.disabled = false;
          showIssues(j.errors);
          showResult(msg, false, j.error || TIMEOUT_TEXT);
        }
      }).catch(function () { save.disabled = false; showResult(msg, false, TIMEOUT_TEXT); });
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
  if (incoming !== null) {
    state.open = true;
    designForm(incoming);
    showTab(true);
  }
  state.open = !!state.open;
  panel.hidden = !state.open;
  fab.hidden = state.open;     // CRM'de buton gizli gelir; rol uygunsa burada görünür
  fab.setAttribute("aria-expanded", String(state.open));
})();
