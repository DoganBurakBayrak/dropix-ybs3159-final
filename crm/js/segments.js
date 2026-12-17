/* REFRESH CRM · Segmentler: RFM tabanlı segment kartları ve aylık kohort (tekrar gelme) tablosu */
(function () {
  "use strict";
  var CRM = window.CRM;
  var showAll = false;

  // Kohort ısı haritası: tek renk (turkuaz) 5 basamak, açıktan koyuya. Hücrede değer yazılı, renk tek başına
  // bilgi taşımaz. Basamaklar yazı karşıtlığı ≥ 4,5:1 olacak şekilde seçildi (ilk üçünde koyu, son ikisinde beyaz yazı).
  var STEPS = ["#E3F3EF", "#B4E0D6", "#7CC7B8", "#267F74", "#0B5E57"];
  function heat(pct, max) {
    var i = max ? Math.min(4, Math.floor(5 * pct / max)) : 0;
    return { bg: STEPS[i], fg: i >= 3 ? "#fff" : "#191919" };
  }
  function num(v) { return v == null ? "—" : String(v).replace(".", ","); }
  function pctText(v) { return v == null ? "—" : "%" + num(v); }

  // ---------- Segment kartları ----------
  function cardHtml(s) {
    var canCampaign = CRM.screens.indexOf("kampanyalar") > -1 && s.key !== "yok" && s.count > 0;
    var canList = CRM.screens.indexOf("musteriler") > -1 && s.count > 0;
    var rfm = s.avg_r == null ? "" :
      '<p class="seg-card__rfm" aria-label="Ortalama RFM puanları"><span>R ' + num(s.avg_r) + "</span><span>F " + num(s.avg_f) + "</span><span>M " + num(s.avg_m) + "</span></p>";
    return '<article class="panel seg-card' + (s.churn ? " seg-card--churn" : "") + '">' +
      '<div class="seg-card__head"><h3>' + CRM.esc(s.label) + '</h3><p class="seg-card__count"><strong>' + CRM.number(s.count) + "</strong> müşteri · %" + num(s.share) + "</p></div>" +
      '<p class="seg-card__rule">' + CRM.esc(s.rule) + "</p>" +
      '<dl class="dl seg-card__stats">' +
      "<dt>Ort. harcama</dt><dd>" + (s.avg_monetary_kurus == null ? "—" : CRM.money(s.avg_monetary_kurus)) + "</dd>" +
      "<dt>Ort. son sipariş</dt><dd>" + (s.avg_recency_days == null ? "—" : Math.round(s.avg_recency_days) + " gün önce") + "</dd>" +
      "</dl>" + rfm +
      '<p class="insight insight--action"><strong>Öneri:</strong> ' + CRM.esc(s.action) + "</p>" +
      '<div class="seg-card__actions">' +
      (canCampaign ? '<a class="btn btn--primary btn--small" href="#kampanyalar/yeni/' + s.key + '">Kampanya başlat</a>' : "") +
      (canList ? '<a class="btn btn--small" href="#musteriler/segment/' + s.key + '">Müşterileri gör</a>' : "") +
      "</div></article>";
  }

  // ---------- Kohort tablosu ----------
  function cohortHtml(d) {
    var max = 0;
    d.cohorts.forEach(function (r) { r.cells.forEach(function (c) { if (c && !c.partial && c.pct > max) max = c.pct; }); });
    var head = '<tr><th scope="col">İlk sipariş ayı</th><th scope="col" class="num">Müşteri</th>';
    for (var k = 1; k <= d.months; k++) head += '<th scope="col" class="num">Ay ' + k + "</th>";
    head += "</tr>";
    var body = d.cohorts.map(function (r) {
      return '<tr><th scope="row">' + r.label + '</th><td class="num">' + r.size + "</td>" + r.cells.map(function (c, i) {
        if (!c) return '<td class="cohort-empty" aria-label="henüz yok"></td>';
        var h = heat(c.pct, max);
        return '<td class="num cohort-cell' + (c.partial ? " cohort-cell--partial" : "") + '" style="background:' + h.bg + ";color:" + h.fg + '" title="' +
          r.label + " kohortu, Ay " + (i + 1) + ": " + c.count + " / " + r.size + " müşteri" + (c.partial ? " (eksik dönem: bu ay sürüyor)" : "") + '">' +
          num(c.pct) + (c.partial ? "*" : "") + "</td>";
      }).join("") + "</tr>";
    }).join("");
    var avg = '<tr class="cohort-avg"><th scope="row">Ortalama</th><td></td>' + d.average.map(function (v) { return '<td class="num">' + pctText(v) + "</td>"; }).join("") + "</tr>";
    var m1 = d.average[0], m3 = d.average[2];
    return '<section class="panel cohort" aria-labelledby="kohort-baslik">' +
      '<div class="chart-card__head"><h2 id="kohort-baslik">Kohort: tekrar gelme</h2>' +
      '<button class="btn btn--small" type="button" data-cohort-all>' + (d.show_all ? "Son 12 kohortu göster" : "Tümünü göster (" + d.available + ")") + "</button></div>" +
      '<p class="chart-card__sub">Satır: ilk siparişin verildiği ay. Hücre: o kohorttan, ilk siparişten k ay sonra en az bir siparişi teslim edilen müşterilerin yüzdesi (Ay 0 her zaman %100). Koyu renk yüksek oran.</p>' +
      '<div class="table-wrap"><table class="table cohort-table"><caption class="visually-hidden">Aylık kohort tablosu</caption><thead>' + head + "</thead><tbody>" + body + avg + "</tbody></table></div>" +
      '<p class="chart-note cohort-scale">Renk: en yüksek orana göre beş basamak ' + STEPS.map(function (c) { return '<span class="swatch" style="background:' + c + '"></span>'; }).join("") + ' (en açık: düşük, en koyu: en yüksek %' + num(max) + ').</p>' +
      '<p class="chart-note">* İçinde bulunulan ay sürüyor (eksik dönem); ortalamaya ve renk ölçeğine girmez. Boş hücre: o ay henüz gelmedi.</p>' +
      (m1 != null ? '<p class="insight">Müşterilerin ortalama %' + num(m1) + "'i ilk siparişinden bir ay sonra yeniden sipariş veriyor" +
        (m3 != null ? "; üçüncü ayda bu oran %" + num(m3) + "." : ".") + "</p>" +
        '<p class="insight insight--action"><strong>Aksiyon:</strong> İlk siparişten 3–4 hafta sonra kısa bir hatırlatma ve tamamlayıcı ürün önerisi gönder; Yeni Gelenler segmenti bunun için hazır.' +
        (CRM.screens.indexOf("kampanyalar") > -1 ? ' <a href="#kampanyalar/yeni/yeni">Kampanya oluştur →</a>' : "") + "</p>" : "") +
      "</section>";
  }

  function loadCohorts() {
    var box = document.getElementById("kohort");
    if (!box) return;
    CRM.loading(box);
    CRM.api("/api/admin/cohorts" + (showAll ? "?all=1" : "")).then(function (d) {
      box.innerHTML = d.cohorts.length ? cohortHtml(d) : '<p class="state">Kohort oluşturacak teslim edilmiş sipariş yok.</p>';
    }).catch(function (err) { CRM.error(box, err, loadCohorts); });
  }

  function render(el) {
    CRM.loading(el);
    CRM.api("/api/admin/segments").then(function (d) {
      el.innerHTML = '<div class="segments-view">' +
        '<p class="view__intro">' + CRM.number(d.total) + " müşteri, kurallar sırayla denenerek tek bir segmente yerleşir (sıra kartların sırasıyla aynı). " +
        "Kaybedilmeye yakın üç segmentin (turuncu kenarlı) toplamı: %" + num(d.churn_share) + ". RFM puanları 1–5 arası; tanımlar kpi-tanimlari.md'de.</p>" +
        '<div class="seg-grid">' + d.segments.map(cardHtml).join("") + "</div>" +
        '<div id="kohort"></div></div>';
      loadCohorts();
    }).catch(function (err) { CRM.error(el, err, function () { render(el); }); });
  }

  CRM.register("segmentler", function (el) {
    render(el);
    if (el.dataset.segmentsBound) return;
    el.dataset.segmentsBound = "1";
    el.addEventListener("click", function (e) {
      if (!e.target.closest(".segments-view [data-cohort-all]")) return;
      showAll = !showAll;
      loadCohorts();
    });
  });
})();
