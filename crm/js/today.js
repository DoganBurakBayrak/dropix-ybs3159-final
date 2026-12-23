/* Dropix CRM · Bugün ekranı: 6 KPI kartı, 16:00 kesim sayacı ve üretim panosu */
(function () {
  "use strict";
  var CRM = window.CRM;
  var source = "all";          // panoda gösterilen kayıtlar: all | real | synthetic
  var timer = null;

  var COLUMNS = [
    { status: "beklemede", title: "Beklemede" },
    { status: "onaylandi", title: "Onaylandı" },
    { status: "hazir", title: "Hazır" },
    { status: "teslim_edildi", title: "Teslim Edildi (bugün)" }
  ];

  // 16:00 kesimine kalan süre (stüdyonun saatine göre, tarayıcı saati)
  function cutoffText() {
    var now = new Date();
    if (now.getDay() === 0) return { text: "Bugün Pazar, stüdyo kapalı.", late: true };
    var cut = new Date(now);
    cut.setHours(16, 0, 0, 0);
    var mins = Math.ceil((cut - now) / 60000);
    if (mins <= 0) return { text: "16:00 kesimi geçti: yeni siparişler ertesi iş günü hazır olur.", late: true };
    var h = Math.floor(mins / 60), m = mins % 60;
    return { text: "16:00 kesimine " + (h ? h + " sa " : "") + m + " dk kaldı: bu saate kadar gelen sipariş bugün teslim.", late: mins <= 60 };
  }

  function kpiCard(label, value, hint) {
    return '<article class="panel kpi"><p class="kpi__label">' + label + '</p><p class="kpi__value">' + value +
      "</p>" + (hint ? '<p class="kpi__hint">' + hint + "</p>" : "") + "</article>";
  }

  function kpis(k) {
    return '<section class="kpis kpis--fit kpis--six" aria-label="Günün göstergeleri">' +
      kpiCard("Bugünkü sipariş", CRM.number(k.today_orders), "İptaller hariç") +
      kpiCard("Bugünkü ciro", CRM.money(k.today_revenue_kurus), "Bugün teslim edilenler") +
      kpiCard("Bekleyen iş", CRM.number(k.pending), CRM.number(k.pending_today) + " bugün, " + CRM.number(k.pending_overdue) + " gecikmiş") +
      kpiCard("Aynı gün teslim oranı", k.same_day_rate == null ? "—" : "%" + String(k.same_day_rate).replace(".", ","),
        "Son 30 gün, 16:00 öncesi gelen " + CRM.number(k.same_day_base) + " sipariş") +
      kpiCard("Yeni müşteri", CRM.number(k.new_customers_week), "Bu hafta (Pazartesiden beri)") +
      kpiCard("Açık mesaj", CRM.number(k.open_tickets), "Açık + işlemde") +
      "</section>";
  }

  function orderCard(o, today) {
    var due = CRM.due(o, today);
    var options = COLUMNS.map(function (c) {
      return '<option value="' + c.status + '"' + (c.status === o.order_status ? " selected" : "") + ">" +
        c.title.replace(" (bugün)", "") + "</option>";
    }).join("");
    var when = o.order_status === "teslim_edildi"
      ? "Teslim: " + CRM.time(o.delivered_at)
      : "Teslim günü: " + CRM.date(o.due_date) + (o.appointment_time ? " · randevu " + o.appointment_time : "");
    return '<li class="order' + (due ? (due.late ? " order--late" : " order--due") : "") + '">' +
      '<div class="order__head"><span class="order__no">' + CRM.orderNo(o.order_id) + "</span>" + CRM.sourceBadge(o.is_synthetic) + "</div>" +
      '<p><a href="#musteriler/' + o.customer_id + '">' + CRM.esc(o.display_name) + "</a></p>" +
      "<p>" + CRM.esc(o.items) + " · <strong>" + CRM.money(o.total_kurus) + "</strong></p>" +
      '<p class="order__meta">' + when + (due ? " · " + CRM.dueLabel(due) : "") + "</p>" +
      (o.design_note ? '<p class="order__meta">“' + CRM.esc(o.design_note) + "”</p>" : "") +
      '<div class="order__actions">' +
      '<label class="visually-hidden" for="durum-' + o.order_id + '">' + CRM.orderNo(o.order_id) + " durumu</label>" +
      '<select class="select" id="durum-' + o.order_id + '" data-order="' + o.order_id + '">' + options + "</select>" +
      '<button class="btn btn--small btn--danger" type="button" data-cancel="' + o.order_id + '">İptal</button>' +
      "</div></li>";
  }

  function board(data) {
    return COLUMNS.map(function (c) {
      var items = data.board.filter(function (o) { return o.order_status === c.status; });
      var list = items.length
        ? "<ul>" + items.map(function (o) { return orderCard(o, data.today); }).join("") + "</ul>"
        : '<p class="state state--small">Bu sütunda sipariş yok.</p>';
      return '<section class="column" aria-label="' + c.title + '"><h3><span>' + c.title + "</span><span>" +
        items.length + "</span></h3>" + list + "</section>";
    }).join("");
  }

  function render(el) {
    clearInterval(timer);
    CRM.loading(el);
    CRM.api("/api/admin/today?source=" + source).then(function (data) {
      var cut = cutoffText();
      el.innerHTML =
        '<p class="view__intro">' + CRM.date(data.today) + " · Günün özeti ve üretimdeki siparişler.</p>" +
        kpis(data.kpis) +
        '<div class="section-head"><h2>Üretim panosu</h2>' +
        '<p class="cutoff' + (cut.late ? " cutoff--late" : "") + '" id="kesim">' + cut.text + "</p>" +
        '<div class="segmented" role="group" aria-label="Kayıt türü">' +
        ["all:Tümü", "real:Gerçek", "synthetic:Sentetik"].map(function (s) {
          var p = s.split(":");
          return '<button type="button" data-source="' + p[0] + '" aria-pressed="' + (source === p[0]) + '">' + p[1] + "</button>";
        }).join("") + "</div></div>" +
        '<div class="board">' + board(data) + "</div>";
      timer = setInterval(function () {
        var k = document.getElementById("kesim");
        if (!k) return clearInterval(timer);
        var c = cutoffText();
        k.textContent = c.text;
        k.classList.toggle("cutoff--late", c.late);
      }, 30000);
    }).catch(function (err) { CRM.error(el, err, function () { render(el); }); });
  }

  function setStatus(el, id, status, control) {
    control.disabled = true;
    CRM.api("/api/admin/orders/" + id + "/status", { method: "PATCH", body: { status: status } })
      .then(function () {
        CRM.toast(CRM.orderNo(id) + " · durum güncellendi.");
        render(el);
      })
      .catch(function (err) { CRM.toast(err.message); control.disabled = false; });
  }

  CRM.register("bugun", function (el) {
    render(el);
    if (el.dataset.todayBound) return;
    el.dataset.todayBound = "1";
    // Dinleyiciler yalnızca bu ekranın panosuna tepki verir
    el.addEventListener("change", function (e) {
      var sel = e.target.closest(".board select[data-order]");
      if (sel) setStatus(el, sel.dataset.order, sel.value, sel);
    });
    el.addEventListener("click", function (e) {
      var cancel = e.target.closest(".board [data-cancel]");
      if (cancel && confirm(CRM.orderNo(cancel.dataset.cancel) + " iptal edilsin mi? Bu işlem geri alınamaz.")) {
        setStatus(el, cancel.dataset.cancel, "iptal", cancel);
      }
      var filter = e.target.closest(".section-head [data-source]");
      if (filter) { source = filter.dataset.source; render(el); }
    });
  });
})();
