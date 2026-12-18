"""Yönetici asistanı: CRM'in toplu özeti ve segment kampanya taslağı.

Gizlilik: Gemini'ye yalnızca back-end'in hesapladığı toplu değerler gider (KPI, durum sayıları,
segment sayıları ve ortalamaları). Müşteri adı, telefonu, e-postası, notu ya da tek tek kayıt gitmez.
Rakamları model hesaplamaz; yanıttaki her sayı bu özetle karşılaştırılır.
"""
import re
from datetime import date, datetime, timedelta
from pathlib import Path

from google.genai import types

from backend.api.admin import _today_kpis
from backend.api.crm_analytics import period_kpis
from backend.api.crm_campaigns import TARGETS, audience
from backend.db import get_connection
from backend.services.segments import SEGMENTS, customer_metrics
from refresh_ai import llm
from refresh_ai.customer import DAYS, KNOWLEDGE, product_list
from refresh_ai.drafts import DraftStore

AI_DIR = Path(__file__).resolve().parents[2]
PROMPT = AI_DIR / "prompts" / "yonetici-sistem-istemi.md"
STATUS_LABELS = {"beklemede": "Beklemede", "onaylandi": "Onaylandı", "hazir": "Hazır",
                 "teslim_edildi": "Teslim edildi", "iptal": "İptal"}
NOT_FOUND = "Kampanya taslağı bulunamadı ya da süresi doldu. Asistandan yeniden isteyebilirsin."
_drafts = DraftStore()

TOOL = types.FunctionDeclaration(
    name="kampanya_taslagi_hazirla",
    description="Seçilen segment için kampanya metnini kontrol eder ve yöneticinin onayına sunar. Kaydetmez; "
                "kayıt, yönetici pencerede 'Taslak olarak kaydet' butonuna basınca yapılır.",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "segment": {"type": "string", "enum": list(TARGETS)},
            "kampanya_adi": {"type": "string", "description": "3–80 karakter"},
            "sms_metni": {"type": "string", "description": "En fazla 160 karakter"},
            "eposta_konu": {"type": "string", "description": "En fazla 80 karakter"},
            "eposta_metni": {"type": "string", "description": "En fazla 1200 karakter"},
        },
        "required": ["segment", "kampanya_adi", "sms_metni", "eposta_konu", "eposta_metni"],
    },
)


# ---------- Biçimlendirme: sayılar modele hazır metin olarak gider ----------
def _tl(kurus):
    return "—" if kurus is None else f"{round(kurus / 100):,}".replace(",", ".") + " TL"


def _num(x):
    return "—" if x is None else (f"{x:,}".replace(",", "X").replace(".", ",").replace("X", "."))


def _pct(x):
    return "—" if x is None else "%" + _num(x)


def _change(now, before):
    if not before or now is None:
        return "karşılaştırılamaz"
    ch = round(100 * (now - before) / before, 1)
    return "değişmedi" if ch == 0 else f"{_pct(abs(ch))} {'artış' if ch > 0 else 'düşüş'}"


def crm_snapshot(conn, today=None):
    """CRM'in toplu özeti (metin). Kişisel veri içermez."""
    today = today or date.today()
    week_start = today - timedelta(days=today.weekday())
    prev_start, prev_end = week_start - timedelta(days=7), today - timedelta(days=7)
    this, prev = period_kpis(conn, week_start, today), period_kpis(conn, prev_start, prev_end)
    daily = _today_kpis(conn, today)
    week_status = dict(conn.execute(
        "SELECT order_status, COUNT(*) FROM orders WHERE date(order_date) BETWEEN ? AND ? GROUP BY order_status",
        (week_start.isoformat(), today.isoformat())).fetchall())
    open_status = dict(conn.execute(
        "SELECT order_status, COUNT(*) FROM orders WHERE order_status IN ('beklemede','onaylandi','hazir') "
        "GROUP BY order_status").fetchall())

    lines = [
        f"Tarih: {today:%d.%m.%Y} ({DAYS[today.weekday()]})",
        f"\n## Bu hafta ({week_start:%d.%m.%Y} – {today:%d.%m.%Y}) ve geçen haftanın aynı günleri "
        f"({prev_start:%d.%m.%Y} – {prev_end:%d.%m.%Y})",
        "Tanım: geçerli sipariş = teslim edilmiş sipariş, sipariş tarihine göre (CRM Analiz ekranıyla aynı).",
        f"- Net ciro: {_tl(this['net_kurus'])} (geçen hafta {_tl(prev['net_kurus'])}, değişim {_change(this['net_kurus'], prev['net_kurus'])})",
        f"- Geçerli sipariş: {this['orders']} (geçen hafta {prev['orders']}, değişim {_change(this['orders'], prev['orders'])})",
        f"- Ortalama sepet: {_tl(this['aov_kurus'])} (geçen hafta {_tl(prev['aov_kurus'])})",
        f"- Yeni müşteri (ilk teslim edilen siparişi bu hafta): {this['new_customers']} (geçen hafta {prev['new_customers']})",
        f"- Tekrar eden müşteri oranı: {_pct(this['repeat_rate'])} (geçen hafta {_pct(prev['repeat_rate'])})",
        "- Bu hafta verilen siparişlerin durumu: "
        + (", ".join(f"{STATUS_LABELS[k]} {week_status[k]}" for k in STATUS_LABELS if k in week_status) or "sipariş yok"),
        "\n## Bugün ve açık işler (CRM Bugün ekranıyla aynı)",
        f"- Bugün gelen sipariş (iptal hariç): {daily['today_orders']}",
        f"- Bugün teslim edilen ciro: {_tl(daily['today_revenue_kurus'])}",
        "- Açık siparişler: " + (", ".join(f"{STATUS_LABELS[k]} {open_status[k]}" for k in STATUS_LABELS if k in open_status)
                                 or "yok") + f" (toplam {daily['pending']})",
        f"- Teslim tarihi bugün ya da geçmiş açık sipariş: {daily['pending_due']}",
        f"- Son 30 günde 16:00 öncesi siparişlerde aynı gün teslim oranı: {_pct(daily['same_day_rate'])} "
        f"({daily['same_day_base']} sipariş üzerinden)",
        f"- Açık mesaj (açık + işlemde): {daily['open_tickets']}",
    ]

    metrics = customer_metrics(conn, today)
    allowed = {ch: {r[0] for r in conn.execute(
        "SELECT customer_id FROM consents WHERE channel = ? AND permission_status = 'verildi'", (ch,))}
        for ch in ("eposta", "sms")}
    total = len(metrics)
    lines += [f"\n## Segmentler (RFM, toplam {total} müşteri; CRM Segmentler ekranıyla aynı)"]
    for key, label in SEGMENTS.items():
        group = [m for m in metrics if m["segment"] == key]
        if not group:
            continue
        active = [m for m in group if m["status"] == "aktif"]
        rec = [m["recency_days"] for m in group if m["recency_days"] is not None]
        lines.append(
            f"- {label} [{key}]: {len(group)} müşteri ({_pct(round(100 * len(group) / total, 1))}), "
            f"ortalama harcama {_tl(round(sum(m['monetary_kurus'] for m in group) / len(group)))}"
            + (f", son siparişten bu yana ortalama {_num(round(sum(rec) / len(rec), 1))} gün" if rec else "")
            + f"; e-posta izinli aktif {sum(m['customer_id'] in allowed['eposta'] for m in active)}, "
              f"SMS izinli aktif {sum(m['customer_id'] in allowed['sms'] for m in active)}")
    return "\n".join(lines)


def system_prompt(conn, role_label, screens, now=None):
    now = now or datetime.now()
    can_profile = "musteriler" in screens
    return (
        PROMPT.read_text(encoding="utf-8")
        + f"\n\n# KULLANICI\nRol: {role_label}. Müşteri profillerini görebilir mi: {'evet' if can_profile else 'hayır'}.\n"
        + "\n# CRM ÖZETİ (back-end hesapladı; sayıları aynen kullan)\n" + crm_snapshot(conn, now.date()) + "\n"
        + "\n# ÜRÜN LİSTESİ (veritabanı, fiyata göre sıralı)\n" + product_list() + "\n"
        + "\n# BİLGİ DOSYASI (kampanya metinleri yalnızca bunlara dayanır)\n" + KNOWLEDGE.read_text(encoding="utf-8")
    )


# ---------- Sayı doğrulama ----------
_NUM = re.compile(r"(?<![\d:])\d+(?:[.,]\d+)*(?![\d:])")


def _canon(tok):
    if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", tok):
        tok = tok.replace(".", "")
    tok = tok.replace(",", ".")
    try:
        return f"{float(tok):g}"
    except ValueError:
        return tok


def unverified_numbers(text, source):
    """Yanıtta geçip kaynakta olmayan sayılar. 0–10 arası küçük sayılar (madde no, "1–2 öneri") serbest."""
    known = {_canon(t) for t in _NUM.findall(source)}
    out = []
    for t in _NUM.findall(text):
        c = _canon(t)
        if c not in known and not (c.isdigit() and int(c) <= 10) and t not in out:
            out.append(t)
    return out


# ---------- Kampanya taslağı ----------
def _check_campaign(args):
    errors = {}
    seg = str(args.get("segment") or "")
    name = str(args.get("kampanya_adi") or "").strip()
    sms = str(args.get("sms_metni") or "").strip()
    subject = str(args.get("eposta_konu") or "").strip()
    body = str(args.get("eposta_metni") or "").strip()
    if seg not in TARGETS:
        errors["segment"] = "Listeden bir segment seç."
    if not 3 <= len(name) <= 80:
        errors["kampanya_adi"] = "Kampanya adı 3 ile 80 karakter arasında olmalı."
    if not 20 <= len(sms) <= 160:
        errors["sms_metni"] = f"SMS 20 ile 160 karakter arasında olmalı (şu an {len(sms)})."
    if not 3 <= len(subject) <= 80:
        errors["eposta_konu"] = "E-posta konusu 3 ile 80 karakter arasında olmalı."
    if not 50 <= len(body) <= 1200:
        errors["eposta_metni"] = "E-posta metni 50 ile 1200 karakter arasında olmalı."
    if "%" in sms + body + subject:
        errors["indirim"] = "İndirim oranı yazma; yönetici isterse kendisi ekler."
    return errors, {"segment": seg, "name": name, "sms": sms, "subject": subject, "body": body}


def reply(messages, owner, role_label, screens):
    """Yönetici mesajına yanıt: {'reply', 'warning', 'pending_campaign'}."""
    history = llm.trim_history(messages)
    if not history or history[-1]["role"] != "user":
        raise ValueError("Mesaj boş.")
    conn = get_connection()
    try:
        system = system_prompt(conn, role_label, screens)
    finally:
        conn.close()
    drafts = []

    def handler(name, args):
        if name != TOOL.name:
            return {"durum": "hata", "mesaj": "Bilinmeyen araç."}
        errors, camp = _check_campaign(args)
        if errors:
            return {"durum": "hata", "hatalar": errors}
        drafts.append(camp)
        return {"durum": "hazir", "not": "Kaydedilmedi. Yönetici 'Taslak olarak kaydet' butonuna basınca kaydedilir."}

    text = llm.chat(system, history, [TOOL], handler)
    source = system + "\n" + "\n".join(m["text"] for m in history if m["role"] == "user")
    check = text
    pending = None
    if drafts:
        camp = drafts[-1]
        check += "\n" + camp["sms"] + "\n" + camp["subject"] + "\n" + camp["body"]
        conn = get_connection()
        try:
            members, by_mail = audience(conn, camp["segment"], "eposta")
            _, by_sms = audience(conn, camp["segment"], "sms")
        finally:
            conn.close()
        pending = {"id": _drafts.put(camp, owner), "segment": camp["segment"],
                   "segment_label": TARGETS[camp["segment"]], "name": camp["name"], "sms": camp["sms"],
                   "subject": camp["subject"], "body": camp["body"],
                   "audience": {"members": len(members), "eposta": len(by_mail), "sms": len(by_sms)}}
    odd = unverified_numbers(check, source)
    warning = (f"Bu yanıtta CRM özetinde olmayan sayı var ({', '.join(odd)}). Rakamları ilgili ekrandan kontrol et."
               if odd else None)
    return {"reply": text, "warning": warning, "pending_campaign": pending}


def save_campaign_draft(pending_id, channel, owner):
    """'Taslak olarak kaydet' butonu. Kampanyalar tablosuna status='taslak' yazar; alıcı listesi oluşturmaz."""
    if channel not in ("eposta", "sms"):
        return False, {"channel": "Kanalı seç (e-posta ya da SMS)."}
    camp = _drafts.get(pending_id, owner, take=True)
    if not camp:
        return False, {"pending_id": NOT_FOUND}
    today = date.today().isoformat()
    conn = get_connection()
    try:
        with conn:
            kid = conn.execute(
                """INSERT INTO campaigns (campaign_name, target_segment, start_date, end_date, channel, budget_kurus,
                                          status, sms_text, email_subject, email_text)
                   VALUES (?, ?, ?, ?, ?, 0, 'taslak', ?, ?, ?)""",
                (camp["name"], camp["segment"], today, today, channel, camp["sms"], camp["subject"], camp["body"]),
            ).lastrowid
    finally:
        conn.close()
    return True, {"campaign_id": kid}
