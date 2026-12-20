/* REFRESH CRM · Analiz: dönem KPI'ları, teslim süresi (polarArea), ciro ve akademik takvim, ürün karması */
(function () {
  "use strict";
  var CRM = window.CRM;
  var charts = [];
  var range = null;      // { from, to, preset }

  // Renkler: doğrulayıcıdan geçen 4'lü kategori dizisi (kpi-tanimlari.md). Turuncu ve sarı 3:1'in altında:
  // bu yüzden her grafikte yüzde etiketi ve tablo görünümü var.
  var CAT = { tekstil: "#3A62B4", kagit_baski: "#F47230", hediyelik: "#0F9E8A", hizmet: "#F2A600" };
  var DARK_TEXT = { kagit_baski: true, hizmet: true };
  // Teslim süresi: aynı gün dilimleri mavi (kısa → uzun açıktan koyuya), sonraki günler turuncu
  var DELIVERY = ["#84B9F3", "#519CED", "#2370CD", "#0F4A96", "#F47230", "#B94A12"];
  var NAVY = "#1A2B4C", INK = "#191919", MUTED = "#666666", GRID = "rgba(14, 14, 16, 0.08)";

  // Akademik takvim bantları (her yıl tekrar eder). Finaller ve mezuniyet seed'in satış çarpanlarıyla aynı;
  // vizeler yalnızca takvim bilgisi olarak gösterilir. Sınav ve etkinlik aynı dilime düşerse yalnızca sınav çizilir.
  var BANDS = [
    { kind: "sinav", from: [1, 2], to: [1, 20], label: "Güz finalleri" },
    { kind: "sinav", from: [4, 10], to: [4, 23], label: "Bahar vizeleri" },
    { kind: "etkinlik", from: [5, 1], to: [5, 31], label: "Bahar şenlikleri" },
    { kind: "sinav", from: [6, 1], to: [6, 14], label: "Bahar finalleri" },
    { kind: "etkinlik", from: [6, 15], to: [7, 5], label: "Mezuniyet" },
    { kind: "etkinlik", from: [9, 15], to: [11, 9], label: "Yeni dönem ve kulüp etkinlikleri" },
    { kind: "sinav", from: [11, 10], to: [11, 23], label: "Güz vizeleri" },
    { kind: "etkinlik", from: [11, 24], to: [11, 30], label: "Yeni dönem ve kulüp etkinlikleri" }
  ];
  // [s, e] aralığına (dahil) değen bantlar, kesişen gün aralığıyla; yıl geçişindeki dilimler için iki yıla da bakılır
  function bandsIn(s, e) {
    var out = [];
    for (var y = s.getFullYear(); y <= e.getFullYear(); y++) {
      BANDS.forEach(function (b) {
        var bs = new Date(y, b.from[0] - 1, b.from[1]), be = new Date(y, b.to[0] - 1, b.to[1]);
        if (bs <= e && be >= s) out.push({ band: b, from: bs < s ? s : bs, to: be > e ? e : be });
      });
    }
    var exam = out.some(function (o) { return o.band.kind === "sinav"; });
    return exam ? out.filter(function (o) { return o.band.kind === "sinav"; }) : out;
  }
  var BAND_FILL = { sinav: "rgba(14, 14, 16, 0.07)", etkinlik: "rgba(15, 158, 138, 0.12)" };

  function iso(d) { return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"); }
  function parse(s) { var p = s.split("-"); return new Date(+p[0], p[1] - 1, +p[2]); }
  function presetRange(p) {
    var to = new Date(), from = new Date();
    if (p === "30") from.setDate(to.getDate() - 29);
    else if (p === "90") from.setDate(to.getDate() - 89);
    else if (p === "yil") from = new Date(to.getFullYear(), 0, 1);
    else from.setDate(to.getDate() - 364);     // son 12 ay = son 365 gün (veri kalitesi kontrolüyle aynı pencere)
    return { from: iso(from), to: iso(to), preset: p };
  }
  function tl(kurus) { return CRM.money(kurus); }
  // Kısaltmalar Türkçe: "200 bin ₺", "1,2 mn ₺" (Intl'in "B" kısaltması kullanılmaz)
  function compactTl(v) {
    var f = function (n) { return new Intl.NumberFormat("tr-TR", { maximumFractionDigits: 1 }).format(n); };
    if (Math.abs(v) >= 1e6) return f(v / 1e6) + " mn ₺";
    if (Math.abs(v) >= 1e3) return f(v / 1e3) + " bin ₺";
    return f(v) + " ₺";
  }
  var MON = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"];
  function shortDate(s, withYear) { var d = parse(s); return d.getDate() + " " + MON[d.getMonth()] + (withYear ? " " + d.getFullYear() : ""); }
  function periodText(from, to) {
    var y = from.slice(0, 4) !== to.slice(0, 4);
    return shortDate(from, y) + " – " + shortDate(to, y);
  }
  var narrow = function () { return window.innerWidth < 600; };
  function pct(n, d) { return d ? Math.round(100 * n / d) : 0; }
  // Net satış kuruşsuz: ₺1.280.838
  function tlWhole(kurus) {
    return new Intl.NumberFormat("tr-TR", { style: "currency", currency: "TRY", maximumFractionDigits: 0 }).format(Math.round((kurus || 0) / 100));
  }

  function destroyCharts() { charts.forEach(function (c) { c.destroy(); }); charts = []; }

  // ---------- İskelet ----------
  function shell() {
    var presets = [["30", "Son 30 gün"], ["90", "Son 3 ay"], ["12", "Son 12 ay"], ["yil", "Bu yıl"]];
    return '<div class="analytics-view">' +
      '<form class="filter-row" aria-label="Tarih aralığı">' +
      '<div class="segmented" role="group" aria-label="Hazır aralıklar">' + presets.map(function (p) {
        return '<button type="button" data-preset="' + p[0] + '" aria-pressed="' + (range.preset === p[0]) + '">' + p[1] + "</button>";
      }).join("") + "</div>" +
      '<div class="field"><label for="a-from">Başlangıç</label><input class="input" id="a-from" name="from" type="date" value="' + range.from + '" max="' + iso(new Date()) + '"></div>' +
      '<div class="field"><label for="a-to">Bitiş</label><input class="input" id="a-to" name="to" type="date" value="' + range.to + '" max="' + iso(new Date()) + '"></div>' +
      "</form>" +
      '<div id="a-body"></div></div>';
  }

  // ---------- KPI'lar ----------
  function change(cur, prev, isRate, vs) {
    if (cur == null || prev == null || (!isRate && !prev)) return '<p class="kpi__hint">Önceki dönemde veri yok</p>';
    var diff = isRate ? cur - prev : 100 * (cur - prev) / prev;
    var sign = diff > 0 ? "▲" : diff < 0 ? "▼" : "■";
    // Yüzde değişim Türkçe biçimde (+%95,4 / −%3,2); puan değişimi olduğu gibi (+6,5 puan)
    var txt = isRate ? (diff > 0 ? "+" : "") + diff.toFixed(1).replace(".", ",") + " puan"
      : (diff > 0 ? "+" : diff < 0 ? "−" : "") + "%" + Math.abs(diff).toFixed(1).replace(".", ",");
    return '<p class="kpi__hint">' + sign + " " + txt + " " + (vs || "önceki döneme göre") + "</p>";
  }
  function kpiCards(d) {
    var k = d.kpis, p = d.previous;
    var vs = p.last_year ? "geçen yıla göre" : "önceki döneme göre";
    var card = function (label, value, ch, hint) {
      return '<article class="panel kpi"><p class="kpi__label">' + label + '</p><p class="kpi__value">' + value + "</p>" + ch +
        (hint ? '<p class="kpi__hint">' + hint + "</p>" : "") + "</article>";
    };
    return '<section class="kpis kpis--fit" aria-label="Dönem göstergeleri">' +
      card("Net satış", tlWhole(k.net_kurus), change(k.net_kurus, p.net_kurus, false, vs)) +
      card("Teslim edilen sipariş", CRM.number(k.orders), change(k.orders, p.orders, false, vs)) +
      card("Ortalama sipariş", k.aov_kurus == null ? "—" : tl(k.aov_kurus), change(k.aov_kurus, p.aov_kurus, false, vs)) +
      card("Yeni müşteri", CRM.number(k.new_customers), change(k.new_customers, p.new_customers, false, vs), "İlk siparişi bu dönemde") +
      card("Tekrar satın alma", k.repeat_rate == null ? "—" : "%" + String(k.repeat_rate).replace(".", ","), change(k.repeat_rate, p.repeat_rate, true, vs), "Dönemde 2+ sipariş verenler") +
      "</section>" +
      '<p class="view__intro">Karşılaştırma dönemi' + (p.last_year ? " (geçen yılın aynı tarihleri)" : "") + ": " + CRM.date(p.start) + " – " + CRM.date(p.end) + ". İptaller ve ücretsiz yeniden basımlar satışa girmez.</p>";
  }

  // ---------- Grafik kartları ----------
  function table(head, rows) {
    return '<details class="table-view"><summary>Tablo olarak göster</summary><div class="table-wrap"><table class="table"><thead><tr>' +
      head.map(function (h, i) { return '<th scope="col"' + (i ? ' class="num"' : "") + ">" + h + "</th>"; }).join("") + "</tr></thead><tbody>" +
      rows.map(function (r) { return "<tr>" + r.map(function (c, i) { return i ? '<td class="num">' + c + "</td>" : '<th scope="row">' + c + "</th>"; }).join("") + "</tr>"; }).join("") +
      "</tbody></table></div></details>";
  }
  function insight(text, action, link) {
    return '<p class="insight">' + text + "</p>" + (action ? '<p class="insight insight--action"><strong>Aksiyon:</strong> ' + action +
      (link && CRM.screens.indexOf(link[0]) > -1 ? ' <a href="#' + link[1] + '">' + link[2] + " →</a>" : "") + "</p>" : "");
  }

  function deliveryCard(v, d) {
    var rate = v.same_day_rate;
    var text = v.total ? CRM.number(v.before16 - v.missed) + " sipariş aynı gün, " + CRM.number(v.missed) +
      " sipariş ertesi gün ya da daha geç teslim edildi." : "Bu aralıkta 16:00'dan önce gelip teslim edilen sipariş yok.";
    var action = !v.total ? "" : v.missed ? "Aynı gün sözünün tutulmadığı " + CRM.number(v.missed) +
      " sipariş var. Üretim panosunda 16:00'ya yakın gelen işleri önce onayla ve teslim saatini müşteriye baştan söyle." :
      "Aynı gün sözü bu aralıkta tamamen tutulmuş.";
    return '<section class="panel chart-card" aria-labelledby="c1-t"><div class="chart-card__head"><h2 id="c1-t">Teslim süresi</h2>' +
      '<p class="hero-number"><span>' + (rate == null ? "—" : "%" + String(rate).replace(".", ",")) + "</span> aynı gün teslim" +
      '<small>Seçili dönem: ' + periodText(d.start, d.end) + "</small></p></div>" +
      '<p class="chart-card__sub">16:00\'dan önce gelip teslim edilen ' + CRM.number(v.total) + " siparişin teslim süresi. Dilim alanı sipariş sayısıyla orantılı.</p>" +
      '<div class="chart-box chart-box--square"><canvas id="c-delivery" role="img" aria-label="Teslim süresi dağılımı, saat kadranı"></canvas></div>' +
      insight(text, action, ["bugun", "bugun", "Bugün ekranı"]) +
      (v.after16 ? '<p class="chart-note">16:00 sonrası gelen ' + CRM.number(v.after16) + " sipariş ertesi gün teslim kuralına tabi; bu grafiğe ve orana dahil değil.</p>" : "") +
      table(["Dilim", "Sipariş", "Pay"], v.labels.map(function (l, i) { return [l, CRM.number(v.counts[i]), "%" + pct(v.counts[i], v.total)]; })) +
      "</section>";
  }

  // Eksik dilimin yeri: "ilk hafta", "son ay", "ilk ve son hafta"
  function partialText(r) {
    var n = r.buckets.length, first = r.buckets[0].partial, last = n > 1 && r.buckets[n - 1].partial;
    return (first && last ? "ilk ve son " : first ? "ilk " : "son ") + r.granularity;
  }

  function revenueCard(r) {
    var b = r.buckets.filter(function (x) { return x.orders && !x.partial; });     // eksik dönemler en yüksek/düşük sayılmaz
    var partial = r.buckets.filter(function (x) { return x.partial; });
    var text = "Bu aralıkta satış yok.", action = "";
    if (b.length) {
      var max = b.reduce(function (a, x) { return x.net_kurus > a.net_kurus ? x : a; });
      var min = b.reduce(function (a, x) { return x.net_kurus < a.net_kurus ? x : a; });
      text = "En yüksek " + r.granularity + ": " + max.label + " (" + tl(max.net_kurus) + "). En düşük: " + min.label + " (" + tl(min.net_kurus) + ").";
      action = "Etkinlik dönemlerinden 2–3 hafta önce kulüp ve öğrenci kampanyasını başlat; sınav dönemlerinde hediye ve esnaf işlerine ağırlık ver.";
    }
    return '<section class="panel chart-card chart-card--wide" aria-labelledby="c2-t"><div class="chart-card__head"><h2 id="c2-t">Ciro ve akademik takvim</h2></div>' +
      '<p class="chart-card__sub">' + (r.granularity === "ay" ? "Aylık" : "Haftalık") + " net satış (teslim edilen siparişler, sipariş tarihine göre)</p>" +
      '<ul class="band-legend" aria-label="Arka plan bantları"><li><span class="swatch swatch--sinav"></span>Sınav dönemi</li><li><span class="swatch swatch--etkinlik"></span>Etkinlik dönemi (şenlik, mezuniyet, kulüpler)</li></ul>' +
      '<div class="chart-box"><canvas id="c-revenue" role="img" aria-label="Net satış çizgisi, akademik takvim bantlarıyla"></canvas></div>' +
      (partial.length ? '<p class="chart-note"><span class="dash-sample" aria-hidden="true"></span>Kesikli çizgi: ' + partialText(r) +
        " tam seçilmediği için eksik; en yüksek ve en düşük " + r.granularity + " hesabına girmez.</p>" : "") +
      insight(text, action, ["kampanyalar", "kampanyalar/yeni", "Kampanya oluştur"]) +
      table([r.granularity === "ay" ? "Ay" : "Hafta", "Net satış", "Sipariş"], r.buckets.map(function (x) { return [x.label + (x.partial ? " (eksik dönem)" : ""), tl(x.net_kurus), CRM.number(x.orders)]; })) +
      "</section>";
  }

  function mixCard(m) {
    var rows = m.rows.filter(function (r) { return r.total_kurus > 0; });
    var cats = Object.keys(m.categories);
    var text = rows.length ? rows.map(function (r) {
      var top = cats.reduce(function (a, c) { return r.by_category[c] > r.by_category[a] ? c : a; });
      return m.types[r.type] + ": " + m.categories[top].toLocaleLowerCase("tr-TR") + " %" + pct(r.by_category[top], r.total_kurus);
    }).join(" · ") : "Bu aralıkta satış yok.";
    return '<section class="panel chart-card chart-card--wide" aria-labelledby="c3-t"><div class="chart-card__head"><h2 id="c3-t">Ürün karması</h2></div>' +
      '<p class="chart-card__sub">Müşteri tipine göre net satışın kategori payları · her tipin en büyük kalemi</p>' +
      '<ul class="html-legend" aria-label="Kategoriler">' + cats.map(function (c) {
        return '<li><span class="swatch" style="background:' + CAT[c] + '"></span>' + CRM.esc(m.categories[c]) + "</li>";
      }).join("") + "</ul>" +
      '<div class="chart-box chart-box--short"><canvas id="c-mix" role="img" aria-label="Müşteri tipine göre kategori payları"></canvas></div>' +
      insight(text, rows.length ? "Kampanya hazırlarken her tipe en çok aldığı kategoriyi öner; payı düşük kategoriyi o tipe ayrı bir denemeyle tanıt." : "",
        ["kampanyalar", "kampanyalar/yeni", "Kampanya oluştur"]) +
      table(["Müşteri tipi"].concat(cats.map(function (c) { return m.categories[c]; })).concat(["Toplam"]),
        m.rows.map(function (r) {
          return [m.types[r.type]].concat(cats.map(function (c) { return tl(r.by_category[c]) + " (%" + pct(r.by_category[c], r.total_kurus) + ")"; })).concat([tl(r.total_kurus)]);
        })) +
      "</section>";
  }

  // ---------- Chart.js ----------
  function baseDefaults() {
    var font = getComputedStyle(document.body).fontFamily;
    Chart.defaults.font.family = font;
    Chart.defaults.font.size = 13;
    Chart.defaults.color = MUTED;
    Chart.defaults.plugins.tooltip.backgroundColor = INK;
    Chart.defaults.plugins.tooltip.padding = 10;
    Chart.defaults.plugins.tooltip.cornerRadius = 6;
    Chart.defaults.plugins.legend.labels.color = INK;
    Chart.defaults.plugins.legend.labels.boxWidth = 12;
    Chart.defaults.plugins.legend.labels.boxHeight = 12;
    Chart.defaults.maintainAspectRatio = false;
  }

  function drawDelivery(v) {
    charts.push(new Chart(document.getElementById("c-delivery"), {
      type: "polarArea",
      // polarArea yarıçapı değerle doğrusal büyür, küçük dilimler görünmez olur. Yarıçap = √sayı:
      // böylece dilim alanı sipariş sayısıyla orantılı; tooltip gerçek sayıyı gösterir.
      data: { labels: v.labels, datasets: [{ data: v.counts.map(Math.sqrt), backgroundColor: DELIVERY, borderColor: "#fff", borderWidth: 2, hoverBorderColor: "#fff" }] },
      options: {
        scales: { r: { ticks: { display: false }, grid: { color: GRID }, angleLines: { display: false } } },
        plugins: {
          legend: { position: window.innerWidth < 700 ? "bottom" : "right", labels: { boxWidth: 12, padding: 10 } },
          tooltip: { callbacks: { label: function (c) { var n = v.counts[c.dataIndex]; return " " + CRM.number(n) + " sipariş (%" + pct(n, v.total) + ")"; } } }
        }
      }
    }));
  }

  var bandsPlugin = {
    id: "academicBands",
    beforeDatasetsDraw: function (chart, _args, opts) {
      var buckets = opts.buckets, x = chart.scales.x, area = chart.chartArea, ctx = chart.ctx;
      if (!buckets || !buckets.length) return;
      var step = buckets.length > 1 ? x.getPixelForValue(1) - x.getPixelForValue(0) : area.right - area.left;
      // Bir tarihin x konumu: içinde bulunduğu dilimin sol kenarı + gün oranı
      function pos(d) {
        for (var i = 0; i < buckets.length; i++) {
          var s = parse(buckets[i].start), e = parse(buckets[i].end);
          if (d >= s && d <= e) {
            var span = (e - s) / 864e5 + 1;
            return x.getPixelForValue(i) - step / 2 + step * ((d - s) / 864e5) / span;
          }
        }
        return null;
      }
      var first = parse(buckets[0].start), last = parse(buckets[buckets.length - 1].end);
      // Kenar dilimlerinde bant grafiğin iç alanına kadar uzar (x ekseninde offset boşluğu var)
      // Dilim dilim çizilir: bir dilime sınav dönemi değiyorsa o dilimde etkinlik gölgesi çizilmez (üst üste binme yok)
      ctx.save();
      buckets.forEach(function (bk) {
        bandsIn(parse(bk.start), parse(bk.end)).forEach(function (o) {
          // e: bandın bittiği günün ertesi (hariç); konumu o günün sol kenarı = bitiş gününün sağ kenarı
          var s = o.from, e = new Date(o.to.getFullYear(), o.to.getMonth(), o.to.getDate() + 1);
          var x1 = s <= first ? area.left : pos(s), x2 = e > last ? area.right : pos(e);
          if (x1 == null) return;
          if (x2 == null) x2 = x.getPixelForValue(buckets.indexOf(bk)) + step / 2;   // dilimin sağ kenarı
          ctx.fillStyle = BAND_FILL[o.band.kind];
          ctx.fillRect(Math.max(x1, area.left), area.top, Math.min(x2, area.right) - Math.max(x1, area.left), area.bottom - area.top);
        });
      });
      ctx.restore();
    }
  };

  function drawRevenue(r) {
    charts.push(new Chart(document.getElementById("c-revenue"), {
      type: "line",
      data: {
        labels: r.buckets.map(function (b) { return b.label; }),
        datasets: [{ label: "Net satış", data: r.buckets.map(function (b) { return b.net_kurus / 100; }), borderColor: NAVY, backgroundColor: NAVY,
          borderWidth: 2, pointRadius: 4, pointHoverRadius: 6, tension: 0.25,
          pointBackgroundColor: r.buckets.map(function (b) { return b.partial ? "#fff" : NAVY; }),
          pointBorderColor: r.buckets.map(function (b) { return b.partial ? NAVY : "#fff"; }),
          pointBorderWidth: 2,
          // Eksik döneme giden ya da ondan çıkan parça kesikli
          segment: { borderDash: function (ctx) { return r.buckets[ctx.p0DataIndex].partial || r.buckets[ctx.p1DataIndex].partial ? [6, 5] : undefined; } } }]
      },
      plugins: [bandsPlugin],
      options: {
        interaction: { mode: "index", intersect: false },
        scales: {
          x: { offset: true, grid: { display: false }, ticks: { color: MUTED, maxRotation: 0, autoSkipPadding: 12 } },
          y: { beginAtZero: true, grid: { color: GRID }, border: { display: false }, ticks: { color: MUTED, callback: compactTl, maxTicksLimit: narrow() ? 5 : 8 } }
        },
        plugins: {
          legend: { display: false },
          academicBands: { buckets: r.buckets },
          tooltip: {
            callbacks: {
              title: function (items) { var b = r.buckets[items[0].dataIndex]; return CRM.date(b.start) + " – " + CRM.date(b.end); },
              label: function (c) {
                var b = r.buckets[c.dataIndex];
                return " " + tl(Math.round(c.raw * 100)) + " · " + CRM.number(b.orders) + " sipariş" + (b.partial ? " · eksik dönem" : "");
              },
              afterLabel: function (c) {
                var b = r.buckets[c.dataIndex], names = [];
                bandsIn(parse(b.start), parse(b.end)).forEach(function (o) { if (names.indexOf(o.band.label) < 0) names.push(o.band.label); });
                return names.length ? " " + names.join(", ") : "";
              }
            }
          }
        }
      }
    }));
  }

  var segmentLabels = {
    id: "segmentLabels",
    afterDatasetsDraw: function (chart) {
      var ctx = chart.ctx;
      ctx.save();
      ctx.font = "600 12px " + Chart.defaults.font.family;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      chart.data.datasets.forEach(function (ds, i) {
        if (chart.getDatasetMeta(i).hidden) return;
        chart.getDatasetMeta(i).data.forEach(function (bar, j) {
          var v = ds.data[j];
          if (v < 8 || bar.width < 30) return;          // dar dilime etiket yok (tooltip ve tablo var)
          ctx.fillStyle = DARK_TEXT[ds.key] ? INK : "#fff";
          ctx.fillText("%" + Math.round(v), bar.x - bar.width / 2, bar.y);
        });
      });
      // Dar ekranda müşteri tipi adları y ekseni yerine çubuğun üstünde
      if (narrow()) {
        ctx.textAlign = "left";
        ctx.textBaseline = "bottom";
        ctx.fillStyle = INK;
        ctx.font = "600 13px " + Chart.defaults.font.family;
        chart.getDatasetMeta(0).data.forEach(function (bar, j) {
          ctx.fillText(chart.data.labels[j], chart.chartArea.left, bar.y - bar.height / 2 - 4);
        });
      }
      ctx.restore();
    }
  };

  function drawMix(m) {
    var rows = m.rows;
    charts.push(new Chart(document.getElementById("c-mix"), {
      type: "bar",
      data: {
        labels: rows.map(function (r) { return m.types[r.type]; }),
        datasets: Object.keys(m.categories).map(function (c) {
          return { key: c, label: m.categories[c], backgroundColor: CAT[c], borderColor: "#fff", borderWidth: { left: 0, right: 2, top: 0, bottom: 0 },
            borderSkipped: false, barPercentage: narrow() ? 0.6 : 0.7, categoryPercentage: narrow() ? 0.75 : 0.9,
            data: rows.map(function (r) { return r.total_kurus ? 100 * r.by_category[c] / r.total_kurus : 0; }) };
        })
      },
      plugins: [segmentLabels],
      options: {
        indexAxis: "y",
        layout: { padding: { top: narrow() ? 18 : 0 } },
        scales: {
          x: { stacked: true, max: 100, grid: { color: GRID }, border: { display: false }, ticks: { color: MUTED, callback: function (v) { return "%" + v; } } },
          y: { stacked: true, grid: { display: false }, ticks: { display: !narrow(), color: INK, font: { weight: "600" } } }
        },
        plugins: {
          legend: { display: false },     // HTML lejant: dar ekranda satıra sarılır, hiçbir kategori kesilmez
          tooltip: { callbacks: { label: function (c) { var r = rows[c.dataIndex]; return " " + c.dataset.label + ": %" + Math.round(c.raw) + " (" + tl(r.by_category[c.dataset.key]) + ")"; } } }
        }
      }
    }));
  }

  // ---------- Yükleme ----------
  function load() {
    var body = document.getElementById("a-body");
    if (!body) return;
    destroyCharts();
    CRM.loading(body);
    CRM.api("/api/admin/analytics?from=" + range.from + "&to=" + range.to + (range.preset === "yil" ? "&compare=gecen_yil" : "")).then(function (d) {
      if (typeof Chart === "undefined") throw new Error("Grafik kütüphanesi yüklenemedi.");
      draw(body, d);
    }).catch(function (err) { CRM.error(body, err, load); });
  }

  var lastData = null, lastNarrow = null;
  function draw(body, d) {
      lastData = d;
      lastNarrow = narrow();
      destroyCharts();
      body.innerHTML = kpiCards(d) + '<div class="chart-grid">' + deliveryCard(d.delivery, d) + revenueCard(d.revenue) + mixCard(d.mix) + "</div>";
      baseDefaults();
      if (d.delivery.total) drawDelivery(d.delivery);
      drawRevenue(d.revenue);
      drawMix(d.mix);
  }
  // Dar / geniş ekran sınırı geçilince (telefon döndürme) grafikler yeni düzene göre yeniden çizilir
  var resizeTimer;
  window.addEventListener("resize", function () {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(function () {
      var body = document.getElementById("a-body");
      if (body && lastData && narrow() !== lastNarrow) draw(body, lastData);
    }, 200);
  });

  CRM.register("analiz", function (el) {
    range = range || presetRange("12");
    destroyCharts();
    el.innerHTML = shell();
    load();
    if (el.dataset.analyticsBound) return;
    el.dataset.analyticsBound = "1";
    el.addEventListener("click", function (e) {
      var b = e.target.closest(".analytics-view [data-preset]");
      if (!b) return;
      range = presetRange(b.dataset.preset);
      el.querySelector("#a-from").value = range.from;
      el.querySelector("#a-to").value = range.to;
      el.querySelectorAll("[data-preset]").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
      load();
    });
    el.addEventListener("change", function (e) {
      var f = e.target.closest(".analytics-view .filter-row input");
      if (!f || !f.value) return;
      var from = el.querySelector("#a-from").value, to = el.querySelector("#a-to").value;
      if (!from || !to) return;
      if (from > to) { CRM.toast("Başlangıç, bitişten sonra olamaz."); return; }
      range = { from: from, to: to, preset: "" };
      el.querySelectorAll("[data-preset]").forEach(function (x) { x.setAttribute("aria-pressed", "false"); });
      load();
    });
  });
  // Başka ekrana geçince grafikler bellekte kalmasın
  window.addEventListener("hashchange", function () { if (location.hash.indexOf("#analiz") !== 0) destroyCharts(); });
})();
