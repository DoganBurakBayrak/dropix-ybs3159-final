/* REFRESH CRM · Kampanyalar: liste, alıcı listesi, segment hedefli yeni kampanya
   #kampanyalar · #kampanyalar/<id> · #kampanyalar/yeni · #kampanyalar/yeni/<segment> (segment kartından) */
(function () {
  "use strict";
  var CRM = window.CRM;
  var lists = null;   // hedefler ve kanallar (sunucudan)

  function options(map, selected) {
    return Object.keys(map).map(function (k) {
      return '<option value="' + k + '"' + (k === selected ? " selected" : "") + ">" + CRM.esc(map[k]) + "</option>";
    }).join("");
  }
  function pct(a, b) { return b && a != null ? "%" + Math.round(100 * a / b) : "—"; }   // açılma SMS'te ölçülmez: null → —
  function iso(d) { return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"); }
  function campaignState(k) {
    if (k.status === "taslak") return "Taslak";
    var today = iso(new Date());
    return k.end_date < today ? "Bitti" : k.start_date > today ? "Planlandı" : "Sürüyor";
  }

  // ---------- Liste ----------
  function list(el) {
    CRM.loading(el);
    CRM.api("/api/admin/campaigns").then(function (d) {
      lists = { targets: d.targets, channels: d.channels };
      el.innerHTML = '<div class="campaigns-view">' +
        '<div class="section-head"><p class="view__intro" style="margin:0">Siparişe dönüş: kampanya döneminde sipariş veren alıcıların oranı (e-postada yalnızca kampanyayı açanlar); SMS\'te açılma ölçülmez.</p>' +
        '<a class="btn btn--primary" href="#kampanyalar/yeni">Yeni kampanya</a></div>' +
        (d.campaigns.length ? '<div class="table-wrap"><table class="table"><caption class="visually-hidden">Kampanyalar</caption><thead><tr>' +
          '<th scope="col">Kampanya</th><th scope="col">Hedef</th><th scope="col">Kanal</th><th scope="col">Dönem</th>' +
          '<th scope="col" class="num">Alıcı</th><th scope="col" class="num">Açılma</th><th scope="col" class="num">Siparişe dönüş</th><th scope="col" class="num">Bütçe</th></tr></thead><tbody>' +
          d.campaigns.map(function (k) {
            return '<tr><td><a href="#kampanyalar/' + k.campaign_id + '">' + CRM.esc(k.campaign_name) + "</a> " + CRM.sourceBadge(k.is_synthetic) +
              '<br><span class="feed__meta">' + campaignState(k) + "</span></td><td>" + CRM.esc(k.target_label) + "</td><td>" + CRM.esc(k.channel_label) +
              "</td><td>" + (k.status === "taslak" ? "—" : CRM.date(k.start_date) + " – " + CRM.date(k.end_date)) + '</td><td class="num">' + k.sent +
              '</td><td class="num">' + pct(k.opened, k.sent) + '</td><td class="num">' + pct(k.converted, k.sent) +
              '</td><td class="num">' + CRM.money(k.budget_kurus) + "</td></tr>";
          }).join("") + "</tbody></table></div>" : '<p class="state">Henüz kampanya yok.</p>') + "</div>";
    }).catch(function (err) { CRM.error(el, err, function () { list(el); }); });
  }

  // ---------- Detay: alıcı listesi ----------
  function detail(el, id) {
    CRM.loading(el);
    CRM.api("/api/admin/campaigns/" + id).then(function (d) {
      var k = d.campaign, r = d.recipients;
      var isEmail = k.channel === "eposta";
      var opened = r.filter(function (x) { return x.opened; }).length, conv = r.filter(function (x) { return x.converted; }).length;
      var canOpen = CRM.screens.indexOf("musteriler") > -1;
      el.innerHTML = '<div class="campaigns-view"><a class="back" href="#kampanyalar">← Kampanyalar</a>' +
        '<div class="profile-head"><h2>' + CRM.esc(k.campaign_name) + "</h2>" + CRM.sourceBadge(k.is_synthetic) +
        '<span class="badge badge--seg">' + CRM.esc(k.target_label) + '</span><span class="badge badge--muted">' + CRM.esc(k.channel_label) + "</span></div>" +
        '<section class="kpis" aria-label="Kampanya özeti">' +
        card("Alıcı", r.length, CRM.date(k.start_date) + " – " + CRM.date(k.end_date) + " · " + campaignState(k)) +
        card("Açılma", isEmail ? pct(opened, r.length) : "—", isEmail ? opened + " kişi" : "Bu kanalda ölçülmez") +
        card("Siparişe dönüş", pct(conv, r.length), conv + " kişi") +
        card("Bütçe", CRM.money(k.budget_kurus), "") + "</section>" + texts(k) +
        '<section class="panel" style="margin-top:var(--space-4)"><h3>Alıcılar</h3>' +
        '<p class="field__hint">Liste, kampanya oluşturulduğu anda bu kanala izin vermiş aktif müşterilerden hazırlanır. Gerçek e-posta ya da SMS gönderilmez.</p>' +
        (r.length ? '<div class="table-wrap" style="margin-top:var(--space-3)"><table class="table"><thead><tr><th scope="col">Müşteri</th><th scope="col">Listeye eklendi</th><th scope="col">Sonuç</th></tr></thead><tbody>' +
          r.map(function (x) {
            var name = canOpen ? '<a href="#musteriler/' + x.customer_id + '">' + CRM.esc(x.display_name) + "</a>" : CRM.esc(x.display_name);
            return "<tr><td>" + name + " " + CRM.sourceBadge(x.is_synthetic) + "</td><td>" + CRM.date(x.sent_date) + "</td><td>" +
              (x.converted ? "Siparişe döndü" : x.opened ? "Açtı" : "Gönderildi") + "</td></tr>";
          }).join("") + "</tbody></table></div>" : '<p class="state state--small">Alıcı yok.</p>') + "</section></div>";
    }).catch(function (err) { CRM.error(el, err, function () { detail(el, id); }); });
  }
  // Asistanın hazırladığı metinler (taslakta dolu)
  function texts(k) {
    if (!k.sms_text && !k.email_text) return "";
    return '<section class="panel campaign-texts" style="margin-top:var(--space-4)"><h3>Kampanya metni</h3>' +
      (k.status === "taslak" ? '<p class="field__hint">Taslak: REFRESH Asistan hazırladı, alıcı listesi oluşturulmadı. Gerçek e-posta ya da SMS gönderilmez.</p>' : "") +
      (k.sms_text ? "<h4>SMS</h4><p>" + CRM.esc(k.sms_text) + "</p>" : "") +
      (k.email_text ? "<h4>E-posta: " + CRM.esc(k.email_subject || "") + '</h4><p class="campaign-texts__body">' + CRM.esc(k.email_text) + "</p>" : "") +
      "</section>";
  }
  function card(label, value, hint) {
    return '<article class="panel kpi"><p class="kpi__label">' + label + '</p><p class="kpi__value">' + value + "</p>" +
      (hint ? '<p class="kpi__hint">' + hint + "</p>" : "") + "</article>";
  }

  // ---------- Yeni kampanya ----------
  function form(el, segment) {
    var ready = lists ? Promise.resolve() : CRM.api("/api/admin/campaigns").then(function (d) { lists = { targets: d.targets, channels: d.channels }; });
    ready.then(function () {
      var today = new Date(), end = new Date(), max = new Date();
      end.setDate(today.getDate() + 14);
      max.setDate(today.getDate() + 60);
      var target = lists.targets[segment] ? segment : "tum_musteriler";
      el.innerHTML = '<div class="campaigns-view"><a class="back" href="#kampanyalar">← Kampanyalar</a>' +
        '<section class="panel campaign-form"><h2>Yeni kampanya</h2>' +
        '<form id="kampanya-formu" novalidate>' +
        field("campaign_name", "Kampanya adı", '<input class="input" id="kf-campaign_name" name="campaign_name" maxlength="80" placeholder="Ör. Kış dönemi kulüp tişörtü">') +
        field("target_segment", "Hedef segment", '<select class="select" id="kf-target_segment" name="target_segment">' + options(lists.targets, target) + "</select>") +
        field("channel", "Kanal", '<select class="select" id="kf-channel" name="channel">' + options(lists.channels, "eposta") + "</select>") +
        '<p class="audience" id="kf-audience" aria-live="polite"></p>' +
        field("end_date", "Bitiş tarihi (kampanya bugün başlar)", '<input class="input" id="kf-end_date" name="end_date" type="date" min="' + iso(today) + '" max="' + iso(max) + '" value="' + iso(end) + '">') +
        field("budget_tl", "Bütçe (TL)", '<input class="input" id="kf-budget_tl" name="budget_tl" inputmode="numeric" value="0">') +
        '<p class="field-error" data-form-error role="alert"></p>' +
        '<div class="dialog__actions"><a class="btn" href="#kampanyalar">Vazgeç</a><button class="btn btn--primary" type="submit">Kampanyayı oluştur</button></div>' +
        "</form></section></div>";
      audience();
    }).catch(function (err) { CRM.error(el, err, function () { form(el, segment); }); });
  }
  function field(name, label, control) {
    return '<div class="field"><label for="kf-' + name + '">' + label + "</label>" + control + '<p class="field-error" id="kf-' + name + '-hata"></p></div>';
  }
  function audience() {
    var f = document.getElementById("kampanya-formu"), out = document.getElementById("kf-audience");
    if (!f) return;
    out.textContent = "Hedef kitle hesaplanıyor…";
    CRM.api("/api/admin/campaigns/preview?target=" + f.target_segment.value + "&channel=" + f.channel.value).then(function (d) {
      out.innerHTML = "Bu hedefte <strong>" + d.members + "</strong> aktif müşteri var; <strong>" + d.allowed +
        "</strong> kişi " + CRM.esc(lists.channels[f.channel.value]) + " iznine sahip ve listeye girecek.";
    }).catch(function (err) { out.textContent = err.message; });
  }
  function submit(f) {
    var data = {};
    Array.prototype.forEach.call(f.elements, function (x) { if (x.name) data[x.name] = x.value.trim(); });
    f.querySelectorAll("[aria-invalid]").forEach(function (x) { x.removeAttribute("aria-invalid"); });
    f.querySelectorAll(".field-error").forEach(function (p) { p.textContent = ""; });
    var errors = {};
    if (data.campaign_name.length < 3) errors.campaign_name = "Kampanya adı en az 3 karakter olmalı.";
    if (!data.end_date) errors.end_date = "Bitiş tarihini seç.";
    if (!/^\d+$/.test(data.budget_tl || "0")) errors.budget_tl = "Bütçeyi tam sayı olarak yaz.";
    if (Object.keys(errors).length) return showErrors(f, errors);
    var btn = f.querySelector("[type=submit]");
    btn.disabled = true;
    CRM.api("/api/admin/campaigns", { method: "POST", body: data }).then(function (res) {
      CRM.toast("Kampanya oluşturuldu, " + res.recipients + " alıcı listeye eklendi.");
      location.hash = "#kampanyalar/" + res.campaign_id;
    }).catch(function (err) { btn.disabled = false; showErrors(f, err.errors || {}, err.message); });
  }
  function showErrors(f, errors, message) {
    var first = null;
    Object.keys(errors).forEach(function (k) {
      var input = f.elements[k], p = document.getElementById("kf-" + k + "-hata");
      if (input && p) {
        input.setAttribute("aria-invalid", "true");
        input.setAttribute("aria-describedby", p.id);
        p.textContent = errors[k];
        first = first || input;
      }
    });
    if (first) first.focus();
    else f.querySelector("[data-form-error]").textContent = message || "Kaydedilemedi.";
  }

  CRM.register("kampanyalar", function (el, params) {
    if (params[0] === "yeni") form(el, params[1]);
    else if (params[0]) detail(el, params[0]);
    else list(el);
    if (el.dataset.campaignsBound) return;
    el.dataset.campaignsBound = "1";
    el.addEventListener("change", function (e) {
      if (e.target.closest("#kampanya-formu") && (e.target.name === "target_segment" || e.target.name === "channel")) audience();
    });
    el.addEventListener("submit", function (e) {
      var f = e.target.closest("#kampanya-formu");
      if (!f) return;
      e.preventDefault();
      submit(f);
    });
  });
})();
