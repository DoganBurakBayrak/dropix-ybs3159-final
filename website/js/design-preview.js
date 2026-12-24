/* Dropix · Temsili tasarım önizlemesi: doğrulanmış alanlardan SVG çizer (site ve CRM birlikte kullanır).
   Bütün çizimler projeye özgüdür. Müşterinin yazısı yalnızca metin düğümü olarak eklenir; HTML ya da SVG olarak yorumlanmaz. */
(function () {
  "use strict";
  var NS = "http://www.w3.org/2000/svg";

  // ---------- Simgeler: 100 × 100 alan, tek renk (f: dolgu yolu, s: çizgi yolu ve kalınlığı, e: elips) ----------
  function at(a, r, side) {      // merkezden a açısında r uzaklık, side kadar yana
    return (50 + r * Math.cos(a) - side * Math.sin(a)).toFixed(2) + " " + (50 + r * Math.sin(a) + side * Math.cos(a)).toFixed(2);
  }
  function petals() {
    var out = [["e", 50, 50, 9, 9]];
    for (var i = 0; i < 6; i++) {
      var a = Math.PI * (i / 3 - 0.5);
      out.push(["f", "M" + at(a, 14, 0) + " C" + at(a, 24, 17) + " " + at(a, 46, 17) + " " + at(a, 47, 0) +
        " C" + at(a, 46, -17) + " " + at(a, 24, -17) + " " + at(a, 14, 0) + " Z"]);
    }
    return out;
  }
  function rays() {
    var out = [["e", 50, 50, 21, 21]];
    for (var i = 0; i < 8; i++) {
      var a = Math.PI * i / 4, c = Math.cos(a), s = Math.sin(a);
      out.push(["s", "M" + (50 + 30 * c) + " " + (50 + 30 * s) + " L" + (50 + 43 * c) + " " + (50 + 43 * s), 8]);
    }
    return out;
  }
  var SYMBOLS = {
    yildiz: [["f", "M50 5 L63.5 35.5 L96.6 39 L71.9 61.2 L78.8 93.8 L50 77 L21.2 93.8 L28.1 61.2 L3.4 39 L36.5 35.5 Z"]],
    kalp: [["f", "M50 89 C20 66 7 50 7 33 C7 19 17 10 29 10 C39 10 46 16 50 25 C54 16 61 10 71 10 C83 10 93 19 93 33 C93 50 80 66 50 89 Z"]],
    dalga: [["s", "M6 32 Q17 12 28 32 T50 32 T72 32 T94 32", 9], ["s", "M6 56 Q17 36 28 56 T50 56 T72 56 T94 56", 9], ["s", "M6 80 Q17 60 28 80 T50 80 T72 80 T94 80", 9]],
    cicek: petals(),
    simsek: [["f", "M60 4 L18 56 L45 56 L36 96 L82 40 L54 40 Z"]],
    dag: [["f", "M3 87 L38 22 L56 55 L66 38 L97 87 Z M30.5 46 L38 53 L44 45 L49 52 L45.5 44 L38 31 Z"]],
    kahve: [["f", "M14 42 L72 42 L72 60 C72 76 62 84 48 84 L38 84 C24 84 14 76 14 60 Z"], ["s", "M72 48 L78 48 C92 48 92 68 78 68 L70 68", 7],
      ["s", "M32 33 Q25 26 32 19 T32 6", 6], ["s", "M54 33 Q47 26 54 19 T54 6", 6], ["s", "M10 94 L78 94", 6]],
    gunes: rays(),
    ay: [["f", "M60 7 A44 44 0 1 0 93 62 A36 36 0 0 1 60 7 Z"]],
    yaprak: [["f", "M17 81 C2 42 36 10 91 9 C95 62 58 97 17 81 Z M8 95 L68 31 L71 34 L13 98 Z"]],
    nota: [["s", "M38 76 L38 24 L84 12 L84 66", 8], ["s", "M38 38 L84 26", 8], ["e", 27, 78, 14, 11], ["e", 73, 68, 14, 11]],
    kitap: [["f", "M47 26 C36 16 20 15 6 19 L6 79 C20 75 36 76 47 86 Z"], ["f", "M53 26 C64 16 80 15 94 19 L94 79 C80 75 64 76 53 86 Z"]],
    pati: [["f", "M50 48 C66 48 81 66 77 79 C73 90 60 85 50 85 C40 85 27 90 23 79 C19 66 34 48 50 48 Z"],
      ["e", 17, 46, 9, 12], ["e", 37, 26, 10, 14], ["e", 63, 26, 10, 14], ["e", 83, 46, 9, 12]]
  };

  // ---------- Yazı stilleri: yalnızca sistem fontları; w: genişlik payı (font farkına karşı geniş tutulur) ----------
  var STYLES = {
    sade: { family: "'Segoe UI', system-ui, Arial, sans-serif", weight: "600", w: 1 },
    kalin: { family: "'Arial Black', 'Segoe UI Black', Arial, sans-serif", weight: "900", w: 1.25 },
    el_yazisi: { family: "'Segoe Script', 'Bradley Hand', cursive", weight: "700", w: 1.2 },
    retro: { family: "Georgia, 'Times New Roman', serif", weight: "700", w: 1.1 },
    spor: { family: "Bahnschrift, 'DIN Alternate', Impact, sans-serif", weight: "700", w: 1, italic: true }
  };

  // ---------- Ürün şablonları: 400 × 400 alan. c: ürün rengi, line: ayrıntı çizgisi ----------
  // Parçalar: [yol, dolgu, çizgi kalınlığı, kesikli mi, dolgu saydamlığı]
  var SHIRT = " L62 98 Q50 104 44 118 L20 178 L74 201 L93 160 L93 352 Q93 362 103 362 L297 362 Q307 362 307 352 L307 160 L326 201 L380 178 L356 118 Q350 104 338 98 L260 62 ";
  function tisort(back) {
    var neck = back ? 80 : 108;
    return [
      ["M140 62" + SHIRT + "Q200 " + neck + " 140 62 Z", "c", 3],
      back ? ["M140 62 Q200 80 260 62", "", 2] : ["M140 62 Q200 108 260 62 Q200 78 140 62 Z", "dark", 2],
      ["M131 66 Q200 " + (neck + 20) + " 269 66", "", 2],
      ["M93 160 Q89 118 106 78", "", 2], ["M307 160 Q311 118 294 78", "", 2],
      ["M27 167 L80 190", "", 2, true], ["M373 167 L320 190", "", 2, true], ["M95 349 L305 349", "", 2, true],
      ["M112 334 Q124 290 113 240", "", 2], ["M288 334 Q276 296 286 256", "", 2]
    ];
  }
  function hoodie(back) {
    var body = [
      ["M138 92 L74 118 Q56 126 50 146 L20 300 Q18 312 30 315 L62 322 Q73 324 75 313 L97 212 L97 366 L303 366 L303 212 L325 313 Q327 324 338 322 L370 315 Q382 312 380 300 L350 146 Q344 126 326 118 L262 92 Z", "c", 3],
      ["M97 212 Q92 160 110 105", "", 2], ["M303 212 Q308 160 290 105", "", 2],
      ["M23 290 L79 302", "", 2], ["M377 290 L321 302", "", 2],
      ["M97 344 L303 344", "", 2]
    ];
    for (var x = 113; x < 300; x += 16) body.push(["M" + x + " 347 L" + x + " 363", "", 1.5]);
    if (back) {
      return body.concat([["M136 98 Q124 26 200 22 Q276 26 264 98 Q240 138 200 146 Q160 138 136 98 Z", "c", 3], ["M200 24 L200 144", "", 2, true]]);
    }
    return body.concat([
      ["M136 98 Q124 26 200 22 Q276 26 264 98 Q240 134 200 142 Q160 134 136 98 Z", "c", 3],
      ["M158 92 Q154 48 200 46 Q246 48 242 92 Q224 116 200 122 Q176 116 158 92 Z", "dark", 2],
      ["M184 134 L181 168", "", 4], ["M216 134 L219 168", "", 4],
      ["M142 276 L258 276 L284 336 L116 336 Z", "", 2.5], ["M149 283 L126 331", "", 2, true], ["M251 283 L274 331", "", 2, true]
    ]);
  }
  function kupa() {
    return [
      ["M70 340 A112 12 0 1 0 294 340 A112 12 0 1 0 70 340 Z", "shadow", 0],
      ["M262 136 L300 136 Q356 140 356 200 Q356 264 300 274 L262 280 L262 250 L294 245 Q326 238 326 200 Q326 168 296 166 L262 166 Z", "c", 3],
      ["M88 92 L88 302 Q90 334 124 338 L236 338 Q270 334 272 302 L272 92 Z", "c", 3],
      ["M88 92 A92 21 0 1 0 272 92 A92 21 0 1 0 88 92 Z", "c", 3],
      ["M98 93 A82 14 0 1 0 262 93 A82 14 0 1 0 98 93 Z", "dark", 2],
      ["M102 312 Q180 334 258 312", "", 2], ["M100 130 L100 290", "", 3]
    ];
  }
  function poster() {
    return [
      ["M96 48 L316 48 L316 360 L96 360 Z", "shadow", 0],
      ["M88 40 L308 40 L308 316 L274 350 L88 350 Z", "c", 3],
      ["M308 316 L274 350 Q280 326 274 318 Q292 322 308 316 Z", "fold", 2],
      ["M98 50 L298 50 L298 312 L268 340 L98 340 Z", "", 1.5],
      ["M120 30 L120 52 L136 52 L136 30 Z", "clip", 2], ["M260 30 L260 52 L276 52 L276 30 Z", "clip", 2]
    ];
  }
  function kanvas() {
    var out = [
      ["M150 56 L200 18 L250 56", "", 2], ["M196 18 A4 4 0 1 0 204 18 A4 4 0 1 0 196 18 Z", "clip", 2],
      ["M302 54 L324 70 L324 352 L302 336 Z", "c", 3], ["M302 54 L324 70 L324 352 L302 336 Z", "side", 0],
      ["M92 336 L302 336 L324 352 L114 352 Z", "c", 3], ["M92 336 L302 336 L324 352 L114 352 Z", "side", 0],
      ["M92 54 L302 54 L302 336 L92 336 Z", "c", 3]
    ];
    for (var y = 84; y < 340; y += 28) out.push(["M311 " + y + " L315 " + (y + 3), "", 2.5]);
    for (var i = 0; i < 5; i++) out.push(["M" + (92 + 8 * i) + " 62 L" + (92 + 8 * i) + " 328", "", 0.6], ["M" + (302 - 8 * i) + " 62 L" + (302 - 8 * i) + " 328", "", 0.6]);
    return out;
  }
  function sticker() {
    return [
      ["M46 92 L126 62 L156 142 L76 172 Z", "paper", 2], ["M282 40 L354 66 L328 138 L256 112 Z", "paper", 2],
      ["M345 216 A140 140 0 1 0 218 343 Z", "shadow", 0],
      ["M339.5 208.2 A140 140 0 1 0 212.2 335.5 Z", "paper", 2.5],
      ["M322.6 225.2 A126 126 0 1 0 229.2 318.6 Z", "c", 2],
      ["M339.5 208.2 A140 140 0 0 0 212.2 335.5 Z", "fold", 2.5]
    ];
  }
  // Baskı alanları: [x, y, genişlik, yükseklik]; yazı ve simge bu alanın dışına çıkmaz
  var FLAT_POSTER = { ust: [112, 66, 172, 100], orta: [112, 126, 172, 140], alt: [112, 214, 172, 96] };
  var FLAT_CANVAS = { ust: [128, 70, 138, 100], orta: [128, 122, 138, 146], alt: [128, 222, 138, 100] };
  var KINDS = {
    tisort: { draw: tisort, areas: { gogus: [130, 134, 140, 150], sol_gogus: [208, 136, 72, 62], sirt: [122, 112, 156, 190] } },
    hoodie: { draw: hoodie, areas: { gogus: [128, 176, 144, 92], sol_gogus: [222, 160, 66, 56], sirt: [122, 156, 156, 172] } },
    kupa: { draw: kupa, areas: { orta: [112, 136, 142, 150], sol: [106, 140, 78, 144], sag: [180, 140, 78, 144] } },
    poster: { draw: poster, areas: FLAT_POSTER },
    kanvas: { draw: kanvas, areas: FLAT_CANVAS },
    sticker: { draw: sticker, areas: { orta: [116, 130, 154, 96], ust: [140, 92, 120, 78], alt: [118, 200, 106, 74] } }
  };

  // ---------- Renk ----------
  function luminance(hex) {
    var p = [1, 3, 5].map(function (i) {
      var c = parseInt(hex.slice(i, i + 2), 16) / 255;
      return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
    });
    return 0.2126 * p[0] + 0.7152 * p[1] + 0.0722 * p[2];
  }
  function contrast(a, b) {
    var x = luminance(a), y = luminance(b);
    return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05);
  }
  function find(list, key) { return list.filter(function (o) { return o.key === key; })[0]; }
  function hex(options, key) { return (find(options.colors, key) || { hex: "#FFFFFF" }).hex; }

  /* Zeminden ayırt edilmesi zor renkler: [{field, label, suggestion}], yalnızca çizilen öğeler için */
  var MIN_CONTRAST = 2;
  function colorWarnings(fields, options) {
    var ground = hex(options, fields.product_color), out = [];
    var best = contrast(hex(options, "siyah"), ground) >= contrast(hex(options, "beyaz"), ground) ? "siyah" : "beyaz";
    function check(field, label, key) {
      if (contrast(hex(options, key), ground) < MIN_CONTRAST) out.push({ field: field, label: label, suggestion: find(options.colors, best) });
    }
    if (fields.print_text) check("text_color", "Yazı", fields.text_color);
    if (fields.symbol !== "yok") check("symbol_color", "Simge", fields.symbol_color || fields.text_color);
    return out;
  }

  // ---------- Yazıyı sığdırma: tahmini genişlikle satırlara böler, gerekirse küçültür ----------
  function charWidth(c) {
    if (/[ıiIİlj.,:;'!|]/.test(c)) return 0.42;
    if (/[mwMW@%&—]/.test(c)) return 1.05;
    if (c.charCodeAt(0) > 0x2fff) return 1.3;
    if (c === " ") return 0.35;
    return c !== c.toLowerCase() || /[0-9#$€₺+=<>]/.test(c) ? 0.8 : 0.66;
  }
  function measure(text, size, style) {
    return Array.from(text).reduce(function (sum, c) { return sum + charWidth(c); }, 0) * size * STYLES[style].w;
  }
  function wrap(text, size, width, style, split) {
    var lines = [], line = "";
    text.split(" ").forEach(function (word) {
      var joined = line ? line + " " + word : word;
      if (measure(joined, size, style) <= width) { line = joined; return; }
      if (line) lines.push(line);
      line = "";
      Array.from(word).forEach(function (c) {      // tek başına sığmayan kelime
        if (split && line && measure(line + c, size, style) > width) { lines.push(line); line = ""; }
        line += c;
      });
    });
    if (line) lines.push(line);
    return lines;
  }
  function fitText(text, width, height, style) {
    var LINE = 1.22, size, lines, pass;
    function fits() {
      return lines.length * size * LINE <= height && lines.every(function (l) { return measure(l, size, style) <= width; });
    }
    for (pass = 0; pass < 2; pass++) {             // önce kelimeleri bölmeden, olmazsa bölerek
      for (size = Math.min(44, height / LINE); size >= (pass ? 3 : 9); size -= 0.5) {
        lines = wrap(text, size, width, style, pass === 1);
        if (fits()) return { size: size, lines: lines, step: size * LINE };
      }
    }
    return { size: 3, lines: lines, step: 3 * LINE };
  }

  /* Yazı ve simgenin baskı alanındaki yeri */
  function layout(fields, kind) {
    var a = (KINDS[kind].areas[fields.position] || KINDS[kind].areas[Object.keys(KINDS[kind].areas)[0]]);
    var hasSymbol = !!SYMBOLS[fields.symbol], x = a[0], y = a[1], w = a[2], h = a[3];
    var size = !hasSymbol ? 0 : fields.print_text ? Math.min(w, h * 0.5) : Math.min(w, h) * 0.86;
    var gap = size && fields.print_text ? h * 0.06 : 0;
    var text = fields.print_text ? fitText(fields.print_text, w, h - size - gap, fields.style) : null;
    var used = size + gap + (text ? text.lines.length * text.step : 0), top = y + (h - used) / 2;
    return { area: a, symbol: size ? { x: x + (w - size) / 2, y: top, size: size } : null,
      text: text && { size: text.size, lines: text.lines, step: text.step, x: x + w / 2, y: top + size + gap } };
  }

  // ---------- Çizim ----------
  var count = 0;
  function render(fields, options, doc) {
    doc = doc || document;
    var product = options.products.filter(function (p) { return p.id === fields.product_id; })[0] || options.products[0];
    var kind = KINDS[product.kind], ground = hex(options, fields.product_color), dark = luminance(ground) < 0.12;
    var line = dark ? "#FFFFFF" : "#0E0E10", clip = "dropix-alan-" + (++count);
    var style = STYLES[fields.style] || STYLES.sade, place = layout(fields, product.kind);
    var FILL = { c: [ground, 1], dark: [dark ? "#FFFFFF" : "#0E0E10", dark ? 0.16 : 0.2], side: ["#0E0E10", 0.2], shadow: ["#0E0E10", 0.12],
      fold: ["#D5D9E0", 1], clip: ["#4B5563", 1], paper: ["#FFFFFF", 1] };
    function el(tag, attrs, parent) {
      var n = doc.createElementNS(NS, tag);
      Object.keys(attrs).forEach(function (k) { n.setAttribute(k, String(attrs[k])); });
      if (parent) parent.appendChild(n);
      return n;
    }
    var svg = el("svg", { viewBox: "0 0 400 400", role: "img", "class": "design-svg" });
    el("title", {}, svg).textContent = "Temsili önizleme: " + product.name + (fields.print_text ? ", yazı: " + fields.print_text : "");
    el("rect", { x: 0, y: 0, width: 400, height: 400, rx: 16, fill: "#E3E7EE" }, svg);
    kind.draw(fields.position === "sirt").forEach(function (p) {
      var solid = p[1] === "c" || p[1] === "paper" || p[1] === "fold" || p[1] === "clip";
      var attrs = { d: p[0], fill: p[1] ? FILL[p[1]][0] : "none", "fill-opacity": p[1] ? FILL[p[1]][1] : 1,
        stroke: solid ? "#0E0E10" : line, "stroke-width": p[2], "stroke-opacity": p[2] ? (solid ? 0.75 : 0.42) : 0,
        "stroke-linejoin": "round", "stroke-linecap": "round" };
      if (p[3]) attrs["stroke-dasharray"] = "5 5";
      el("path", attrs, svg);
    });
    var a = place.area;
    el("rect", { x: a[0], y: a[1], width: a[2], height: a[3] }, el("clipPath", { id: clip }, svg));
    var print = el("g", { "clip-path": "url(#" + clip + ")" }, svg);
    if (place.symbol) {
      var s = place.symbol, color = hex(options, fields.symbol_color || fields.text_color);
      var g = el("g", { transform: "translate(" + s.x + " " + s.y + ") scale(" + s.size / 100 + ")" }, print);
      SYMBOLS[fields.symbol].forEach(function (q) {
        if (q[0] === "f") el("path", { d: q[1], fill: color, "fill-rule": "evenodd" }, g);
        else if (q[0] === "s") el("path", { d: q[1], fill: "none", stroke: color, "stroke-width": q[2], "stroke-linecap": "round", "stroke-linejoin": "round" }, g);
        else el("ellipse", { cx: q[1], cy: q[2], rx: q[3], ry: q[4], fill: color }, g);
      });
    }
    if (place.text) {
      place.text.lines.forEach(function (words, i) {
        var t = el("text", { x: place.text.x, y: place.text.y + place.text.step * i + place.text.size * 0.95, "text-anchor": "middle",
          "font-family": style.family, "font-weight": style.weight, "font-style": style.italic ? "italic" : "normal",
          "font-size": place.text.size, fill: hex(options, fields.text_color) }, print);
        t.textContent = words;
      });
    }
    if (fields.position === "sirt") {
      el("text", { x: 200, y: 390, "text-anchor": "middle", "font-family": STYLES.sade.family, "font-size": 15, fill: "#0E0E10" }, svg).textContent = "Sırt görünümü";
    }
    return svg;
  }

  var api = { render: render, layout: layout, measure: measure, wrap: wrap, colorWarnings: colorWarnings, SYMBOLS: SYMBOLS, STYLES: STYLES, KINDS: KINDS };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else window.DropixDesign = api;
})();
