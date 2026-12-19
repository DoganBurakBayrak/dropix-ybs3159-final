"""Yönetici asistanı: CRM'in toplu özeti (sohbet) ve segment için kampanya metni (ayrı bölüm).

Gizlilik: Gemini'ye yalnızca back-end'in hesapladığı toplu değerler gider (KPI, durum sayıları,
segment sayıları ve ortalamaları). Müşteri adı, telefonu, e-postası, notu ya da tek tek kayıt gitmez.
Rakamları model hesaplamaz; yanıttaki her sayı bu özetle karşılaştırılır.
"""
import re
from datetime import date, datetime, timedelta
from pathlib import Path

from backend.api.admin import _today_kpis
from backend.api.crm_analytics import period_kpis
from backend.api.crm_campaigns import TARGETS, audience
from backend.db import get_connection
from backend.services.segments import RULES, SEGMENTS, customer_metrics
from refresh_ai import llm
from refresh_ai.customer import DAYS, KNOWLEDGE, product_list

AI_DIR = Path(__file__).resolve().parents[2]
PROMPT = AI_DIR / "prompts" / "yonetici-sistem-istemi.md"
CAMPAIGN_PROMPT = AI_DIR / "prompts" / "kampanya-metni-istemi.md"
STATUS_LABELS = {"beklemede": "Beklemede", "onaylandi": "Onaylandı", "hazir": "Hazır",
                 "teslim_edildi": "Teslim edildi", "iptal": "İptal"}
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


def returning_rate(conn, start, end):
    """Geri dönen müşteri oranı (kpi-tanimlari.md): dönemde geçerli siparişi olan müşterilerden,
    dönem başından önce de geçerli siparişi olanların yüzdesi. Alıcı yoksa None."""
    s, e = start.isoformat(), end.isoformat()
    buyers, back = conn.execute("""
        SELECT COUNT(*), COALESCE(SUM(EXISTS (
                   SELECT 1 FROM orders p WHERE p.customer_id = b.customer_id
                      AND p.order_status = 'teslim_edildi' AND date(p.order_date) < ?)), 0)
          FROM (SELECT DISTINCT customer_id FROM orders
                 WHERE order_status = 'teslim_edildi' AND date(order_date) BETWEEN ? AND ?) b""",
                                (s, s, e)).fetchone()
    return round(100 * back / buyers, 1) if buyers else None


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
        f"- Geri dönen müşteri oranı (bu hafta sipariş verenlerden daha önce de sipariş vermiş olanlar): "
        f"{_pct(returning_rate(conn, week_start, today))} (geçen hafta {_pct(returning_rate(conn, prev_start, prev_end))})",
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


# ---------- Sohbet ----------
def reply(messages, role_label, screens):
    """Yönetici sohbeti: {'reply', 'warning'}. Sohbette araç yok; kampanya metni ayrı bölümden yazılır."""
    history = llm.trim_history(messages)
    if not history or history[-1]["role"] != "user":
        raise ValueError("Mesaj boş.")
    conn = get_connection()
    try:
        system = system_prompt(conn, role_label, screens)
    finally:
        conn.close()
    text = llm.chat(system, history)
    source = system + "\n" + "\n".join(m["text"] for m in history if m["role"] == "user")
    odd = unverified_numbers(text, source)
    warning = (f"Bu yanıtta CRM özetinde olmayan sayı var ({', '.join(odd)}). Rakamları ilgili ekrandan kontrol et."
               if odd else None)
    return {"reply": text, "warning": warning}


# ---------- Kampanya metni (ayrı bölüm) ----------
CHANNELS = {"sms": "SMS", "eposta": "E-posta", "ikisi": "SMS + e-posta"}
LIMITS = {"name": (3, 80), "sms": (20, 160), "email_subject": (3, 80), "email_text": (50, 1200)}
# Bilgi dosyasında ve ürün listesinde olmayan vaatler: metinde geçerse kaydedilmez
PROMISES = ("indirim", "ücretsiz", "bedava", "ikram", "kahve", "çay ", "çekiliş", "yarışma", "kupon", "promosyon",
            "kampanya kodu", "hediye çeki", "kargo", "puan kazan", "son gün", "sınırlı süre", "fırsat", "tadım",
            "workshop", "parti")
SCHEMA = {
    "type": "object",
    "properties": {
        "sms": {"type": "string", "description": "En fazla 160 karakter; SMS istenmediyse boş"},
        "email_konu": {"type": "string", "description": "En fazla 60 karakter; e-posta istenmediyse boş"},
        "email_metin": {"type": "string", "description": "3–5 cümle; e-posta istenmediyse boş"},
    },
    "required": ["sms", "email_konu", "email_metin"],
}


def campaign_targets():
    return [{"key": k, "label": v} for k, v in TARGETS.items()]


def segment_block(conn, key, today=None):
    """Yalnızca seçilen segmentin toplu değerleri (kişisel veri yok)."""
    metrics = [m for m in customer_metrics(conn, today) if key == "tum_musteriler" or m["segment"] == key]
    _, by_mail = audience(conn, key, "eposta")
    members, by_sms = audience(conn, key, "sms")
    rec = [m["recency_days"] for m in metrics if m["recency_days"] is not None]
    lines = [f"Segment: {TARGETS[key]}" + (f" ({RULES[key]})" if key in RULES else ""),
             f"- Müşteri sayısı: {len(metrics)}, aktif: {len(members)}"]
    if metrics:
        lines.append(f"- Ortalama harcama: {_tl(round(sum(m['monetary_kurus'] for m in metrics) / len(metrics)))}")
    if rec:
        lines.append(f"- Son siparişten bu yana ortalama: {_num(round(sum(rec) / len(rec), 1))} gün")
    return "\n".join(lines), {"members": len(members), "eposta": len(by_mail), "sms": len(by_sms)}


def check_campaign_text(fields, channel, source):
    """Kayıttan önce kontrol: uzunluklar, indirim oranı, bilinmeyen vaatler, kaynakta olmayan sayı ve fiyatlar."""
    errors = {}
    need = ["name"] + (["sms"] if channel in ("sms", "ikisi") else []) \
        + (["email_subject", "email_text"] if channel in ("eposta", "ikisi") else [])
    for key in need:
        lo, hi = LIMITS[key]
        if not lo <= len(fields.get(key, "")) <= hi:
            errors[key] = f"{lo} ile {hi} karakter arasında olmalı (şu an {len(fields.get(key, ''))})."
    text = " ".join(fields.get(k, "") for k in need[1:])
    low = text.replace("I", "ı").replace("İ", "i").lower() + " "
    found = [w.strip() for w in PROMISES if w in low]
    if "%" in text:
        found.insert(0, "%")
    if found:
        errors["vaat"] = ("Bilgi dosyasında ve ürün listesinde olmayan vaat ya da indirim var: "
                          + ", ".join(found) + ". Metinden çıkar.")
    odd = unverified_numbers(text, source)
    if odd:
        errors["sayi"] = f"Ürün listesinde ve bilgi dosyasında olmayan sayı var: {', '.join(odd)}."
    return errors


def _campaign_source():
    return product_list() + "\n" + KNOWLEDGE.read_text(encoding="utf-8")


def write_campaign(segment, channel):
    """'Metni yaz' butonu: Gemini'den JSON metin ister; kaydetmez. Girdi: segmentin toplu değerleri + bilgi + ürünler."""
    if segment not in TARGETS or channel not in CHANNELS:
        raise ValueError
    conn = get_connection()
    try:
        block, counts = segment_block(conn, segment)
    finally:
        conn.close()
    prompt = (f"Kanal: {CHANNELS[channel]}\n\n# SEGMENT (toplu değerler)\n{block}\n\n"
              f"# ÜRÜN LİSTESİ\n{product_list()}\n\n# BİLGİ DOSYASI (hizmetler)\n{KNOWLEDGE.read_text(encoding='utf-8')}")
    data = llm.generate_json(CAMPAIGN_PROMPT.read_text(encoding="utf-8"), prompt, SCHEMA)
    fields = {
        "name": f"{TARGETS[segment]} · {date.today():%d.%m.%Y}",
        "sms": str(data.get("sms") or "").strip() if channel in ("sms", "ikisi") else "",
        "email_subject": str(data.get("email_konu") or "").strip() if channel in ("eposta", "ikisi") else "",
        "email_text": str(data.get("email_metin") or "").strip() if channel in ("eposta", "ikisi") else "",
    }
    issues = check_campaign_text(fields, channel, _campaign_source())
    return {**fields, "segment": segment, "segment_label": TARGETS[segment], "channel": channel,
            "audience": counts, "issues": issues}


def save_campaign(data):
    """'Taslak olarak kaydet' butonu: kullanıcının (düzenlediği) metni kontrol eder, status='taslak' yazar.
    Alıcı listesi oluşturulmaz. 'ikisi' seçildiyse SMS ve e-posta için iki taslak yazılır."""
    segment, channel = str(data.get("segment") or ""), str(data.get("channel") or "")
    if segment not in TARGETS:
        return False, {"segment": "Listeden bir segment seç."}
    if channel not in CHANNELS:
        return False, {"channel": "Kanal seç."}
    fields = {k: str(data.get(k) or "").strip() for k in LIMITS}
    errors = check_campaign_text(fields, channel, _campaign_source())
    if errors:
        return False, errors
    today = date.today().isoformat()
    rows = ["sms", "eposta"] if channel == "ikisi" else [channel]
    conn = get_connection()
    try:
        with conn:
            ids = [conn.execute(
                """INSERT INTO campaigns (campaign_name, target_segment, start_date, end_date, channel, budget_kurus,
                                          status, sms_text, email_subject, email_text)
                   VALUES (?, ?, ?, ?, ?, 0, 'taslak', ?, ?, ?)""",
                (fields["name"], segment, today, today, ch,
                 fields["sms"] if ch == "sms" else None,
                 fields["email_subject"] if ch == "eposta" else None,
                 fields["email_text"] if ch == "eposta" else None)).lastrowid for ch in rows]
    finally:
        conn.close()
    return True, {"campaign_ids": ids}
