/* Dropix CRM · İş föyü: tasarım talebini tek sayfalık A4 belge olarak yazdırma penceresinde açar.
   Müşteriden gelen her değer metin düğümü olarak eklenir. Ölçüler milimetredir ve crm.css'teki .job-sheet ile aynıdır. */
(function () {
  "use strict";
  var ROWS = ["Ürün", "Önizleme rengi", "Yazı", "Yazı rengi", "Stil", "Simge", "Simge rengi", "Konum"];
  var CAPTION = "Temsilidir; baskı dosyası değildir. Son tasarım stüdyoda hazırlanır.";
  var PT = 0.3528, LINE = 1.4;
  var NOTE = { width: 178, height: 58, max: 10.5 }, NAME = { width: 100, height: 14, max: 11 };

  /* Metni kutuya sığdırır: {text, size (pt), lines}. Önce punto küçülür; çok satırlı metin yine sığmazsa
     satırlar " / " ile birleştirilir. Hiçbir durumda metin kısaltılmaz. */
  function fit(text, box) {
    var size, lines;
    function count() {
      return text.split("\n").reduce(function (sum, p) {
        return sum + Math.max(1, window.DropixDesign.wrap(p, size * PT, box.width, "sade", true).length);
      }, 0);
    }
    for (var pass = 0; pass < 2; pass++) {
      for (size = box.max; size >= (pass ? 5 : 8); size -= 0.5) {
        lines = count();
        if (lines * size * PT * LINE <= box.height) return { text: text, size: size, lines: lines };
      }
      text = text.split("\n").map(function (p) { return p.trim(); }).filter(Boolean).join(" / ");
    }
    return { text: text, size: 5, lines: lines };
  }

  /* d: /api/admin/tickets/<id> yanıtı, no: T-000123. Gönderenin e-postası ad ve notta geçse de föye yazılmaz. */
  function build(d, no, doc) {
    doc = doc || document;
    var t = d.ticket, values = {};
    d.design.summary.forEach(function (r) { values[r[0]] = r[1]; });
    function el(tag, cls, parent, text) {
      var n = doc.createElement(tag);
      if (cls) n.className = cls;
      if (text != null) n.textContent = text;
      if (parent) parent.appendChild(n);
      return n;
    }
    function clean(text) {
      var mail = (t.sender_email || "").trim().replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      return mail ? text.replace(new RegExp(mail, "gi"), "[e-posta]") : text;
    }
    function fitted(cls, parent, text, box) {
      var f = fit(clean(text), box), n = el("p", cls, parent, f.text);
      n.style.fontSize = f.size + "pt";
    }
    function cell(parent, label, value) {
      var c = el("div", "", parent);
      el("h2", "", c, label);
      if (value != null) el("p", "", c, value);
      return c;
    }

    var sheet = el("section", "job-sheet");
    // Kenar boşluğu 0: tarayıcının adres, tarih ve sayfa bilgisine yer kalmaz. Kural yalnızca föy sayfadayken geçerlidir.
    el("style", "", sheet, "@page { size: A4 portrait; margin: 0; }");
    var head = el("header", "job-sheet__head", sheet), logo = el("img", "", head);
    logo.src = "/assets/brand/logo.svg";
    logo.alt = "Dropix";
    el("h1", "", head, "Tasarım iş föyü");

    var info = el("div", "job-sheet__info", sheet);
    cell(info, "Talep numarası", no);
    cell(info, "Talep tarihi", window.CRM.date(t.created_at));
    fitted("", cell(info, "Müşteri"), t.customer_name || t.sender_name || "Adsız", NAME);

    var main = el("div", "job-sheet__main", sheet), figure = el("figure", "", main);
    figure.appendChild(window.DropixDesign.render(d.design.fields, d.design.options, doc));
    el("figcaption", "", figure, CAPTION);
    var list = el("dl", "", main);
    ROWS.forEach(function (label) {
      el("dt", "", list, label);
      el("dd", "", list, values[label] || "—");
    });

    var note = cell(sheet, "Stüdyoya not");
    note.className = "job-sheet__note";
    fitted("", note, d.design.fields.note || "Not yok.", NOTE);

    var hand = el("div", "job-sheet__hand", sheet);
    cell(hand, "Hazırlayan");
    cell(hand, "Teslim tarihi");
    el("span", "job-sheet__box", cell(hand, "Telif kontrolü yapıldı"));
    return sheet;
  }

  /* Föyü sayfaya ekleyip yazdırma penceresini açar; pencere kapanınca föyü ve sayfa başlığını geri alır */
  function print(d, no) {
    var old = document.querySelector(".job-sheet");
    if (old) old.remove();
    var sheet = build(d, no), title = document.title;
    document.body.appendChild(sheet);
    function open() {
      window.addEventListener("afterprint", function () {
        document.title = title;
        sheet.remove();
      }, { once: true });
      document.title = "Dropix-Tasarim-" + no;      // tarayıcının önerdiği PDF adı
      window.print();
    }
    return sheet.querySelector("img").decode().catch(function () {}).then(open);      // logo yüklenmeden yazdırılmaz
  }

  window.DropixJobSheet = { build: build, fit: fit, print: print, NOTE: NOTE, NAME: NAME, ROWS: ROWS, LINE: LINE, PT: PT };
})();
