/* Dropix CRM · Kampanyalar: liste, alıcı listesi, segment hedefli yeni kampanya, test maili
   #kampanyalar · #kampanyalar/<id> · #kampanyalar/yeni · #kampanyalar/yeni/<segment> (segment kartından)
   #kampanyalar/yeni/taslak/<id> (asistan taslağıyla dolu form) */
(function () {
  "use strict";
  var CRM = window.CRM;
  var targets = null;   // hedef segmentler (sunucudan)
  var recency = null;   // "uzun süredir uğramadın" türü ifadeler ve uydukları segmentler (sunucudan)
  var NO_MAIL = "Kampanyayı kaydetmek müşterilere mail göndermez.";

  function options(map, selected) {
    return Object.keys(map).map(function (k) {
      return '<option value="' + k + '"' + (k === selected ? " selected" : "") + ">" + CRM.esc(map[k]) + "</option>";
    }).join("");
  }
  function pct(a, b) { return b ? "%" + Math.round(100 * a / b) : "—"; }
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
      targets = d.targets;
      recency = d.recency;
      el.innerHTML = '<div class="campaigns-view">' +
        '<div class="section-head"><p class="view__intro" style="margin:0">Açılma: kampanyayı açan alıcıların oranı. Siparişe dönüş: kampanyayı açıp kampanya döneminde sipariş verenlerin oranı. ' + NO_MAIL + "</p>" +
        '<a class="btn btn--primary" href="#kampanyalar/yeni">Yeni kampanya</a></div>' +
        (d.campaigns.length ? '<div class="table-wrap"><table class="table"><caption class="visually-hidden">Kampanyalar</caption><thead><tr>' +
          '<th scope="col">Kampanya</th><th scope="col">Hedef</th><th scope="col">Dönem</th>' +
          '<th scope="col" class="num">Alıcı</th><th scope="col" class="num">Açılma</th><th scope="col" class="num">Siparişe dönüş</th><th scope="col" class="num">Bütçe</th></tr></thead><tbody>' +
          d.campaigns.map(function (k) {
            return '<tr><td><a href="#kampanyalar/' + k.campaign_id + '">' + CRM.esc(k.campaign_name) + "</a> " + CRM.sourceBadge(k.is_synthetic) +
              '<br><span class="feed__meta">' + campaignState(k) + "</span></td><td>" + CRM.esc(k.target_label) +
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
      var opened = r.filter(function (x) { return x.opened; }).length, conv = r.filter(function (x) { return x.converted; }).length;
      var canOpen = CRM.screens.indexOf("musteriler") > -1;
      el.innerHTML = '<div class="campaigns-view"><a class="back" href="#kampanyalar">← Kampanyalar</a>' +
        '<div class="profile-head"><h2>' + CRM.esc(k.campaign_name) + "</h2>" + CRM.sourceBadge(k.is_synthetic) +
        '<span class="badge badge--seg">' + CRM.esc(k.target_label) + '</span></div>' +
        '<section class="kpis" aria-label="Kampanya özeti">' +
        card("Alıcı", r.length, CRM.date(k.start_date) + " – " + CRM.date(k.end_date) + " · " + campaignState(k)) +
        card("Açılma", pct(opened, r.length), opened + " kişi") +
        card("Siparişe dönüş", pct(conv, r.length), conv + " kişi") +
        card("Bütçe", CRM.money(k.budget_kurus), "") + "</section>" + texts(k) +
        '<section class="panel" style="margin-top:var(--space-4)"><h3>Alıcılar</h3>' +
        '<p class="field__hint">Liste, kampanya oluşturulduğu anda e-posta izni olan aktif müşterilerden hazırlanır. Müşterilere mail gönderilmez.</p>' +
        (r.length ? '<div class="table-wrap" style="margin-top:var(--space-3)"><table class="table"><thead><tr><th scope="col">Müşteri</th><th scope="col">Listeye eklendi</th><th scope="col">Sonuç</th></tr></thead><tbody>' +
          r.map(function (x) {
            var name = canOpen ? '<a href="#musteriler/' + x.customer_id + '">' + CRM.esc(x.display_name) + "</a>" : CRM.esc(x.display_name);
            return "<tr><td>" + name + " " + CRM.sourceBadge(x.is_synthetic) + "</td><td>" + CRM.date(x.sent_date) + "</td><td>" +
              (x.converted ? "Siparişe döndü" : x.opened ? "Açtı" : "Gönderildi") + "</td></tr>";
          }).join("") + "</tbody></table></div>" : '<p class="state state--small">Alıcı yok.</p>') + "</section></div>";
      var send = el.querySelector("[data-test-mail]");
      if (send) send.addEventListener("click", function () { testDialog(k, send, el.querySelector("[data-test-result]")); });
    }).catch(function (err) { CRM.error(el, err, function () { detail(el, id); }); });
  }
  // Kampanya maili ve stüdyoya test gönderimi
  function texts(k) {
    var ready = (k.email_subject || "").trim() && (k.email_text || "").trim();
    return '<section class="panel campaign-texts" style="margin-top:var(--space-4)"><h3>Kampanya maili</h3>' +
      '<p class="field__hint">' + (k.status === "taslak" ? "Taslak: Dropix Asistan hazırladı, alıcı listesi oluşturulmadı. " : "") + NO_MAIL + "</p>" +
      (k.email_subject ? "<h4>" + CRM.esc(k.email_subject) + "</h4>" : "") +
      (k.email_text ? '<p class="campaign-texts__body">' + CRM.esc(k.email_text) + "</p>" : "") +
      (ready ? '<div class="campaign-texts__test"><button class="btn" type="button" data-test-mail>Kendime test maili gönder</button>' +
        '<p data-test-result role="status"></p></div>'
        : '<p class="campaign-texts__test">Bu kampanyanın konusu ya da metni boş; test maili gönderilemez.</p>') +
      (k.status === "taslak" ? '<div class="campaign-texts__test"><a class="btn btn--primary" href="#kampanyalar/yeni/taslak/' + k.campaign_id +
        '">Kampanyaya dönüştür</a><p class="field__hint">Form taslakla dolu açılır; kampanya sen kaydedince oluşur.</p></div>' : "") + "</section>";
  }
  function testDialog(k, send, result) {
    var dlg = document.createElement("dialog");
    dlg.className = "dialog campaign-texts";
    dlg.setAttribute("aria-labelledby", "tm-title");
    dlg.innerHTML = '<h2 id="tm-title">Test maili gönderilsin mi?</h2>' +
      '<p class="field__hint">Yalnızca stüdyonun kendi adresine gider, müşterilere gönderilmez.</p>' +
      "<h4>[Test] " + CRM.esc(k.email_subject) + '</h4><p class="campaign-texts__body">' + CRM.esc(k.email_text) + "</p>" +
      '<div class="dialog__actions"><button class="btn" type="button" data-cancel>Vazgeç</button>' +
      '<button class="btn btn--primary" type="button" data-send>Gönder</button></div>';
    document.body.appendChild(dlg);
    dlg.addEventListener("close", function () { dlg.remove(); });
    dlg.querySelector("[data-cancel]").addEventListener("click", function () { dlg.close(); });
    dlg.querySelector("[data-send]").addEventListener("click", function () {
      dlg.close();
      send.disabled = true;
      result.className = "";
      result.textContent = "Gönderiliyor…";
      CRM.api("/api/admin/campaigns/" + k.campaign_id + "/test-mail", { method: "POST", body: {} }).then(function (res) {
        result.textContent = res.message;
      }).catch(function (err) {
        result.className = "field-error";
        result.textContent = err.message;
      }).finally(function () { send.disabled = false; });
    });
    dlg.showModal();
  }
  function card(label, value, hint) {
    return '<article class="panel kpi"><p class="kpi__label">' + label + '</p><p class="kpi__value">' + value + "</p>" +
      (hint ? '<p class="kpi__hint">' + hint + "</p>" : "") + "</article>";
  }

  // ---------- Yeni kampanya ----------
  function form(el, segment, draftId) {
    var ready = targets ? Promise.resolve() : CRM.api("/api/admin/campaigns").then(function (d) { targets = d.targets; recency = d.recency; });
    ready.then(function () {
      return draftId ? CRM.api("/api/admin/campaigns/" + draftId) : null;
    }).then(function (d) {
      var draft = d && d.campaign;
      if (draft && draft.status !== "taslak") {
        el.innerHTML = '<p class="state">Bu taslak daha önce kampanyaya dönüştürülmüş. <a href="#kampanyalar/' + draft.campaign_id + '">Kampanyayı aç</a></p>';
        return;
      }
      if (draft) segment = draft.target_segment;
      var today = new Date(), end = new Date(), max = new Date();
      end.setDate(today.getDate() + 14);
      max.setDate(today.getDate() + 60);
      var target = targets[segment] ? segment : "tum_musteriler";
      el.innerHTML = '<div class="campaigns-view"><a class="back" href="#kampanyalar">← Kampanyalar</a>' +
        '<section class="panel campaign-form"><h2>Yeni kampanya</h2>' +
        (draft ? '<p class="field__hint">Asistan taslağıyla dolduruldu. Kampanya, formu kaydedince oluşur; taslak kampanyaya dönüşür.</p>' : "") +
        '<form id="kampanya-formu" novalidate' + (draft ? ' data-draft="' + draft.campaign_id + '"' : "") + ">" +
        field("campaign_name", "Kampanya adı", '<input class="input" id="kf-campaign_name" name="campaign_name" maxlength="80" placeholder="Ör. Kış dönemi kulüp tişörtü">') +
        field("target_segment", "Hedef segment", '<select class="select" id="kf-target_segment" name="target_segment">' + options(targets, target) + "</select>") +
        '<p class="audience" id="kf-audience" aria-live="polite"></p>' +
        field("email_subject", "E-posta konusu", '<input class="input" id="kf-email_subject" name="email_subject" maxlength="80">') +
        field("email_text", "E-posta metni (50–1200 karakter)", '<textarea class="input" id="kf-email_text" name="email_text" rows="8" maxlength="1200"></textarea>') +
        '<p class="audience" id="kf-uyari" role="status" hidden></p>' +
        field("end_date", "Bitiş tarihi (kampanya bugün başlar)", '<input class="input" id="kf-end_date" name="end_date" type="date" min="' + iso(today) + '" max="' + iso(max) + '" value="' + iso(end) + '">') +
        field("budget_tl", "Bütçe (TL)", '<input class="input" id="kf-budget_tl" name="budget_tl" inputmode="numeric" value="0">') +
        '<p class="field-error" data-form-error role="alert"></p>' +
        '<p class="field__hint">' + NO_MAIL + " Kaydettikten sonra kendine test maili gönderebilirsin.</p>" +
        '<div class="dialog__actions"><a class="btn" href="#kampanyalar">Vazgeç</a><button class="btn btn--primary" type="submit">Kampanyayı oluştur</button></div>' +
        "</form></section></div>";
      if (draft) {
        var f = document.getElementById("kampanya-formu");
        ["campaign_name", "email_subject", "email_text"].forEach(function (k) { f.elements[k].value = draft[k] || ""; });
      }
      audience();
      recencyWarning();
    }).catch(function (err) { CRM.error(el, err, function () { form(el, segment, draftId); }); });
  }
  function field(name, label, control) {
    return '<div class="field"><label for="kf-' + name + '">' + label + "</label>" + control + '<p class="field-error" id="kf-' + name + '-hata"></p></div>';
  }
  function audience() {
    var f = document.getElementById("kampanya-formu"), out = document.getElementById("kf-audience");
    if (!f) return;
    out.textContent = "Hedef kitle hesaplanıyor…";
    CRM.api("/api/admin/campaigns/preview?target=" + f.target_segment.value).then(function (d) {
      out.innerHTML = "Bu hedefte <strong>" + d.members + "</strong> aktif müşteri var; <strong>" + d.allowed +
        "</strong> kişinin e-posta izni var ve listeye girecek.";
    }).catch(function (err) { out.textContent = err.message; });
  }
  // Yalnızca uyarır, kaydetmeyi engellemez
  function recencyWarning() {
    var f = document.getElementById("kampanya-formu"), out = document.getElementById("kf-uyari");
    if (!f) return;
    var text = (f.email_subject.value + " " + f.email_text.value).toLocaleLowerCase("tr");
    var found = recency.targets.indexOf(f.target_segment.value) > -1 ? [] :
      recency.phrases.filter(function (p) { return text.indexOf(p) > -1; });
    out.hidden = !found.length;
    out.textContent = found.length ? "Metindeki “" + found.join("”, “") + "” ifadesi bu hedefe uymayabilir: listede yakın zamanda sipariş verenler de var. Yine de kaydedebilirsin." : "";
  }
  function submit(f) {
    var data = {};
    Array.prototype.forEach.call(f.elements, function (x) { if (x.name) data[x.name] = x.value.trim(); });
    f.querySelectorAll("[aria-invalid]").forEach(function (x) { x.removeAttribute("aria-invalid"); });
    f.querySelectorAll(".field-error").forEach(function (p) { p.textContent = ""; });
    var errors = {};
    if (data.campaign_name.length < 3) errors.campaign_name = "Kampanya adı en az 3 karakter olmalı.";
    if (data.email_subject.length < 3) errors.email_subject = "Konu en az 3 karakter olmalı.";
    if (data.email_text.length < 50) errors.email_text = "Metin en az 50 karakter olmalı.";
    if (!data.end_date) errors.end_date = "Bitiş tarihini seç.";
    if (!/^\d+$/.test(data.budget_tl || "0")) errors.budget_tl = "Bütçeyi tam sayı olarak yaz.";
    if (Object.keys(errors).length) return showErrors(f, errors);
    if (f.dataset.draft) data.draft_id = Number(f.dataset.draft);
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
    if (params[0] === "yeni") form(el, params[1], params[1] === "taslak" ? params[2] : null);
    else if (params[0]) detail(el, params[0]);
    else list(el);
    if (el.dataset.campaignsBound) return;
    el.dataset.campaignsBound = "1";
    el.addEventListener("change", function (e) {
      if (e.target.closest("#kampanya-formu") && e.target.name === "target_segment") { audience(); recencyWarning(); }
    });
    el.addEventListener("input", function (e) {
      if (e.target.closest("#kampanya-formu") && /^email_/.test(e.target.name)) recencyWarning();
    });
    el.addEventListener("submit", function (e) {
      var f = e.target.closest("#kampanya-formu");
      if (!f) return;
      e.preventDefault();
      submit(f);
    });
  });
})();
