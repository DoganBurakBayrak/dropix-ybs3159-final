/* Dropix Asistan · "Tasarımını anlat" bölümü. assistant.js açar.
   Fikir modele bir kez (soru sorulursa iki kez) gider; önizlemedeki değişiklikler yalnızca tarayıcıda çizilir.
   Fikir ve tasarım alanları bu sekmede (sessionStorage) tutulur; ad ve e-posta tutulmaz. */
(function () {
  "use strict";
  var STORE = "dropix-design";
  var ORIGINAL = "Bu, özgün bir tasarım önerisi.";
  var DISCLAIMER = "Temsilidir; son tasarım stüdyoda hazırlanır, renk seçenekleri stüdyoda netleşir.";

  // Masaüstünden gelen alanlar: base64url içinde JSON. Bozuksa null; içeriği sunucu doğrular
  function decode(text) {
    try {
      var raw = atob(text.replace(/-/g, "+").replace(/_/g, "/"));
      return JSON.parse(new TextDecoder().decode(Uint8Array.from(raw, function (c) { return c.charCodeAt(0); })));
    } catch (e) { return null; }
  }

  window.DropixDesignForm = function (view, ast, incoming) {
    var el = ast.el, D = window.DropixDesign, ids = 0;
    var state = load();

    function load() {
      try {
        var s = JSON.parse(sessionStorage.getItem(STORE));
        if (s && Array.isArray(s.messages)) return s;
      } catch (e) { /* bozuk kayıt: sıfırdan başla */ }
      return { messages: [], design: null, undrawable: [] };
    }
    function save() {
      try { sessionStorage.setItem(STORE, JSON.stringify(state)); } catch (e) { /* yer yoksa geç */ }
    }
    function reset() { state = { messages: [], design: null, undrawable: [] }; save(); }

    function add(parent, tag, attrs, text) { var n = el(tag, attrs, text); parent.appendChild(n); return n; }
    function button(parent, text, primary, onClick) {
      var b = add(parent, "button", { type: "button", class: "btn" + (primary ? " btn--primary" : "") }, text);
      b.addEventListener("click", onClick);
      return b;
    }
    function field(parent, label, control) {
      control.id = "ast-d-" + (++ids);
      var wrap = add(parent, "div", { class: "ast-field" });
      add(wrap, "label", { for: control.id }, label);
      wrap.appendChild(control);
      return control;
    }
    function status(parent) { return add(parent, "p", { class: "ast-order-msg", role: "status" }); }
    function show(node, ok, text) { node.className = "ast-order-msg " + (ok ? "" : "ast-err"); node.textContent = text; }
    function clear() { view.textContent = ""; view.scrollTop = 0; }

    // Stüdyoda birlikte tasarım: sipariş formu seans seçili açılır, fikir forma taşınmaz
    function sessionBox(parent, session) {
      if (!session) return;
      var box = add(parent, "div", { class: "ast-session" });
      add(box, "a", { class: "btn", href: "siparis.html?urun=" + session.id }, "Stüdyoda birlikte tasarlayalım");
      add(box, "p", { class: "ast-note ast-note--inline" }, session.name + " · " + session.price +
        ". Seansta da telifli karakter ve logo basılmaz. Fikrin forma yazılmaz, seansta anlatırsın.");
    }

    // ---------- 1. Fikir ----------
    function ideaView(message) {
      clear();
      var answering = state.messages.length === 2;
      if (answering) add(view, "p", { class: "ast-msg ast-msg--user" }, state.messages[0].text);
      add(view, "p", { class: "ast-msg ast-msg--bot" }, message || (answering ? state.messages[1].text :
        "Aklındaki tasarımı yaz: hangi ürün, üstünde ne olsun, hangi renkler?"));
      var form = add(view, "form", { class: "ast-idea" });
      var text = field(form, answering ? "Yanıtın" : "Fikrin", el("textarea", { class: "ast-input", rows: "4", maxlength: "1000",
        placeholder: answering ? "" : "Ör. Lacivert kupa, üstünde beyaz bir dalga ve \"Günaydın\" yazısı" }));
      if (!answering && state.messages[0]) text.value = state.messages[0].text;
      add(form, "p", { class: "ast-note ast-note--inline" }, "Ad, telefon ya da e-posta yazma; gönderirken ayrı bir formda soracağız.");
      var go = add(form, "button", { type: "submit", class: "btn btn--primary" }, answering ? "Yanıtla" : "Önizlemeyi hazırla");
      if (answering) button(form, "Baştan anlat", false, function () { state.messages = state.messages.slice(0, 1); save(); ideaView(); });
      var msg = status(form);
      form.addEventListener("submit", function (e) {
        e.preventDefault();
        var value = text.value.trim();
        if (!value || go.disabled) return;
        var messages = (answering ? state.messages : []).concat([{ role: "user", text: value }]);
        ask(messages, null, go, msg);
      });
      text.focus();
    }

    function ask(messages, originalId, go, msg) {
      go.disabled = true;
      show(msg, true, "Hazırlanıyor…");
      var body = { messages: messages };
      if (originalId) body.original_id = originalId;
      ast.post(ast.api, body).then(function (j) {
        if (!j.ok) { show(msg, false, ast.errorText(j)); go.disabled = j.status === 409; return; }
        if (j.step === "sorular") {
          state.messages = [messages[0], { role: "assistant", text: j.message }];
          save();
          ideaView();
        } else if (j.step === "telif") {
          state.messages = messages;
          save();
          copyrightView(j);
        } else {
          state.messages = messages;
          state.undrawable = j.undrawable || [];
          state.original = !!j.original;     // telifli istekten sonraki özgün öneri
          state.starter = !!j.starter;       // yazısız ve simgesiz başlangıç önizlemesi
          ready(j, j.message);
        }
      }).catch(function () { show(msg, false, ast.timeout); go.disabled = false; });
    }

    // ---------- 2. Telifli istek: iki seçenek; fikir ekranda kalır ----------
    function copyrightView(j) {
      clear();
      state.messages.forEach(function (m) { if (m.role === "user") add(view, "p", { class: "ast-msg ast-msg--user" }, m.text); });
      add(view, "p", { class: "ast-msg ast-msg--warn", role: "status" }, j.message);
      var msg;
      if (j.original_id) {
        var go = button(view, "Özgün bir tasarım yap", true, function () { ask(state.messages, j.original_id, go, msg); });
        msg = status(view);
        go.focus();
      }
      sessionBox(view, j.session);
      button(view, "Fikrimi değiştir", false, function () { state.messages = state.messages.slice(0, 1); save(); ideaView(); });
    }

    // ---------- 3. Önizleme ve düzenleme ----------
    function ready(j, message) {
      state.design = { id: j.design.id, fields: j.design.fields };
      save();
      previewView(j.options, j.session, message);
    }
    function previewView(options, session, message) {
      clear();
      var f = state.design.fields;
      if (state.original && message.indexOf(ORIGINAL) !== 0) message = ORIGINAL + " " + message;
      add(view, "p", { class: "ast-msg ast-msg--bot", role: "status" }, message);
      var grid = add(view, "div", { class: "ast-design-grid" });
      var left = add(grid, "div", { class: "ast-preview" }), right = add(grid, "div", { class: "ast-edit" });
      var picture = add(left, "div", { class: "ast-picture" });
      add(left, "p", { class: "ast-note ast-note--inline" }, DISCLAIMER);
      var price = add(left, "p", { class: "ast-price" });
      var warning = add(left, "div", { class: "ast-contrast", role: "status" });

      function select(label, key, items, empty) {
        var s = field(right, label, el("select", { class: "ast-select" }));
        fill(s, items, empty);
        s.value = String(f[key]);
        s.addEventListener("change", function () {
          f[key] = key === "product_id" ? Number(s.value) : s.value;
          if (key === "product_id") {
            var list = options.positions[product().kind];
            if (!list.some(function (p) { return p.key === f.position; })) f.position = list[0].key;
            fill(position, list);
            position.value = f.position;
          }
          update();
        });
        return s;
      }
      function fill(s, items, empty) {
        s.textContent = "";
        if (empty) add(s, "option", { value: "" }, empty);
        items.forEach(function (o) { add(s, "option", { value: String(o.key || o.id) }, o.label || o.name); });
      }
      function product() { return options.products.filter(function (p) { return p.id === f.product_id; })[0] || options.products[0]; }
      function typed(label, key, control) {
        var c = field(right, label, control);
        c.value = f[key];
        c.addEventListener("input", function () { f[key] = c.value; update(); });
      }

      select("Ürün", "product_id", options.products);
      select("Önizleme rengi", "product_color", options.colors);
      typed("Yazı", "print_text", el("input", { type: "text", class: "ast-input", maxlength: String(options.text_max), autocomplete: "off" }));
      var textColor = select("Yazı rengi", "text_color", options.colors);
      select("Stil", "style", options.styles);
      select("Simge", "symbol", options.symbols);
      var symbolColor = select("Simge rengi", "symbol_color", options.colors, "Yazı rengiyle aynı");
      var position = select("Konum", "position", options.positions[product().kind]);
      typed("Stüdyoya not", "note", el("textarea", { class: "ast-input", rows: "3", maxlength: String(options.note_max) }));

      function update() {
        save();
        picture.replaceChildren(D.render(f, options));
        var p = product();
        price.textContent = "Fiyat: " + p.price + (p.min > 1 ? " · en az " + p.min + " adet" : "");
        warning.textContent = "";
        D.colorWarnings(f, options).forEach(function (w) {
          add(warning, "p", {}, w.label + " rengi zeminde zor okunur; " + w.suggestion.label.toLocaleLowerCase("tr") + " daha okunur.");
          button(warning, w.label + ": " + w.suggestion.label + " yap", false, function () {
            f[w.field] = w.suggestion.key;
            var control = w.field === "text_color" ? textColor : symbolColor;
            control.value = w.suggestion.key;
            update();
            control.focus();
          });
        });
      }
      update();
      if (state.undrawable.length || state.starter) sessionBox(left, session);

      var actions = add(view, "div", { class: "ast-actions" });
      var msg;
      button(actions, "Stüdyoya gönder", true, function () {
        if (!f.print_text.trim() && f.symbol === "yok" && !f.note.trim()) {
          show(msg, false, "Göndermek için bir yazı, simge ya da stüdyoya not ekle.");
          return;
        }
        sendView(options, session);
      });
      button(actions, "Baştan anlat", false, function () { reset(); ideaView(); });
      msg = status(view);
    }

    // ---------- 4. Gönderme: iletişim bilgileri ve KVKK onayı (modele gitmez) ----------
    function sendView(options, session) {
      clear();
      add(view, "p", { class: "ast-msg ast-msg--bot" }, "Stüdyonun sana dönebilmesi için bilgilerini yaz. Bunlar yapay zekâya gönderilmez.");
      var form = add(view, "form", { class: "ast-idea", novalidate: "" });
      var name = field(form, "Ad", el("input", { type: "text", class: "ast-input", maxlength: "80", autocomplete: "name", required: "" }));
      var email = field(form, "E-posta", el("input", { type: "email", class: "ast-input", maxlength: "120", autocomplete: "email", required: "" }));
      var check = add(form, "div", { class: "ast-check" });
      var box = add(check, "input", { type: "checkbox", id: "ast-d-kvkk" });
      var label = add(check, "label", { for: "ast-d-kvkk" });
      add(label, "a", { href: "kvkk.html", target: "_blank", rel: "noopener" }, "KVKK aydınlatma metnini");
      label.appendChild(document.createTextNode(" okudum, bilgilerimin bu tasarım talebi için kullanılmasını onaylıyorum."));
      add(form, "p", { class: "ast-note ast-note--inline" }, "Telifli karakter, logo ve görselleri izinsiz basmıyoruz; stüdyo talebini bu açıdan da kontrol eder.");
      var go = add(form, "button", { type: "submit", class: "btn btn--primary", disabled: "" }, "Talebi gönder");
      button(form, "Önizlemeye dön", false, function () { previewView(options, session, "Alanları değiştirdikçe önizleme güncellenir."); });
      var msg = status(form);
      box.addEventListener("change", function () { go.disabled = !box.checked; });
      form.addEventListener("submit", function (e) {
        e.preventDefault();
        if (!box.checked || go.disabled) return;
        go.disabled = true;
        show(msg, true, "Gönderiliyor…");
        send(name.value, email.value, true).then(function (j) {
          if (!j.ok) { show(msg, false, ast.errorText(j)); go.disabled = !box.checked; return; }
          reset();
          clear();
          add(view, "p", { class: "ast-msg ast-msg--bot", role: "status" }, j.message);
          button(view, "Yeni tasarım anlat", false, function () { ideaView(); }).focus();
        }).catch(function () { show(msg, false, ast.timeout); go.disabled = !box.checked; });
      });
      name.focus();
    }
    // Taslağın süresi dolmuşsa alanlardan yeni taslak açılır ve talep bir kez daha gönderilir
    function send(name, email, retry) {
      return ast.post(ast.api + "/submit", { design_id: state.design.id, fields: state.design.fields, name: name, email: email, kvkk: true })
        .then(function (j) {
          if (j.ok || !retry || !j.errors || !j.errors.design_id) return j;
          return open(state.design.fields).then(function (o) {
            if (!o.ok) return o;
            state.design.id = o.design.id;
            save();
            return send(name, email, false);
          });
        });
    }
    function open(fields) { return ast.post(ast.api + "/open", { fields: fields }); }

    // ---------- Açılış ----------
    function openFields(fields, message) {
      open(fields).then(function (j) {
        if (j.ok) ready(j, message); else ideaView(j.error);
      }).catch(function () { ideaView(ast.timeout); });
    }
    if (incoming) {
      reset();
      var fields = decode(incoming);
      if (fields) openFields(fields, "Masaüstünde hazırladığın tasarım. Alanları değiştirdikçe önizleme güncellenir.");
      else ideaView("Tasarım bilgisi açılamadı. Fikrini yeniden anlatabilirsin.");
    } else if (state.design) {
      ast.post(ast.api + "/pending", { design_id: state.design.id }).then(function (j) {
        var text = "Tasarımın burada. Alanları değiştirdikçe önizleme güncellenir.";
        if (j.ok) { previewView(j.options, j.session, text); return; }
        openFields(state.design.fields, text);
      }).catch(function () { ideaView(ast.timeout); });
    } else ideaView();
  };
})();
