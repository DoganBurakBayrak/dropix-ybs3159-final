"""CRM kampanyalar: liste, alıcı listesi, segment hedefli yeni kampanya, stüdyoya test maili.

Tek kanal e-postadır. Kampanyayı kaydetmek müşterilere mail göndermez: kampanya oluşturulduğu gün başlar ve alıcı
listesi campaign_events'e o günün tarihiyle "gonderildi" olarak yazılır. Listeye yalnızca e-posta izni olan aktif
müşteriler girer (KVKK). Gerçekten giden tek mail, stüdyonun kendi adresine gönderilen test mailidir.
"""
import threading
import time
from datetime import date, timedelta

from flask import jsonify, request

from backend.api.admin import bp, screen
from backend.db import get_connection
from backend.services import mailer, validation as v
from backend.services.segments import SEGMENTS, customer_metrics

TEXT_LIMITS = {"email_subject": (3, 80), "email_text": (50, 1200)}
# Test maili: iki gönderim arasında en az 60 saniye, saatte en fazla 5 (bütün hesaplar için ortak)
TEST_GAP, TEST_WINDOW, TEST_MAX = 60, 3600, 5
_test_times, _test_lock = [], threading.Lock()
TARGETS = {"tum_musteriler": "Tüm müşteriler",
           **{k: v for k, v in SEGMENTS.items() if k != "yok"}}
# Eski (seed) kampanyalar müşteri tipini hedefler
TYPE_TARGETS = {"ogrenci": "Öğrenciler", "kulup": "Kulüpler", "esnaf": "Esnaf", "bireysel": "Diğer (bireysel)"}

# Kampanya başına alıcı, açılma ve siparişe dönüş (check_data.py 26a bunu bağımsız bir sorguyla karşılaştırır).
# Siparişe dönüş: kampanyayı açıp kampanya döneminde sipariş veren alıcılar ('acildi' ve 'siparise_dondu' olayı).
CAMPAIGN_METRICS_SQL = """
    SELECT k.*,
           COALESCE(SUM(r.sent), 0) AS sent,
           COALESCE(SUM(r.opened), 0) AS opened,
           COALESCE(SUM(r.ordered AND r.opened), 0) AS converted
      FROM campaigns k
      LEFT JOIN (SELECT campaign_id, customer_id,
                        MAX(event_type = 'gonderildi') AS sent, MAX(event_type = 'acildi') AS opened,
                        MAX(event_type = 'siparise_dondu') AS ordered
                   FROM campaign_events GROUP BY campaign_id, customer_id) r USING (campaign_id)
     GROUP BY k.campaign_id"""


def target_label(key):
    return TARGETS.get(key) or TYPE_TARGETS.get(key) or key


def other_channel(data):
    """İstekte e-posta dışında bir kanal (ör. SMS) istenmiş mi?"""
    return data.get("channel") not in (None, "", "eposta")


def check_email_text(fields):
    """Konu ve metin uzunluğu; konu tek satır olmalı."""
    errors = {}
    for key, (lo, hi) in TEXT_LIMITS.items():
        size = len(fields.get(key) or "")
        if not lo <= size <= hi:
            errors[key] = f"{lo} ile {hi} karakter arasında olmalı (şu an {size})."
    if any(not ch.isprintable() for ch in fields.get("email_subject") or ""):
        errors["email_subject"] = "Konu tek satır olmalı."
    return errors


def audience(conn, target):
    """Hedefteki aktif müşteriler ve bunlardan e-posta izni olanlar."""
    members = [m for m in customer_metrics(conn)
               if m["status"] == "aktif" and (target == "tum_musteriler" or m["segment"] == target)]
    allowed = {r[0] for r in conn.execute("SELECT customer_id FROM consents WHERE permission_status = 'verildi'")}
    return members, [m for m in members if m["customer_id"] in allowed]


@bp.get("/campaigns")
@screen("kampanyalar")
def list_campaigns():
    conn = get_connection()
    try:
        rows = conn.execute(CAMPAIGN_METRICS_SQL + " ORDER BY k.start_date DESC, k.campaign_id DESC").fetchall()
    finally:
        conn.close()
    campaigns = [{**dict(r), "target_label": target_label(r["target_segment"])} for r in rows]
    return jsonify(ok=True, campaigns=campaigns, targets=TARGETS)


@bp.get("/campaigns/preview")
@screen("kampanyalar")
def preview_campaign():
    target = request.args.get("target")
    if target not in TARGETS or other_channel(request.args):
        return jsonify(ok=False, error="Hedef segmenti seç."), 400
    conn = get_connection()
    try:
        members, allowed = audience(conn, target)
    finally:
        conn.close()
    return jsonify(ok=True, members=len(members), allowed=len(allowed))


@bp.get("/campaigns/<int:kid>")
@screen("kampanyalar")
def campaign_detail(kid):
    conn = get_connection()
    try:
        k = conn.execute("SELECT * FROM campaigns WHERE campaign_id = ?", (kid,)).fetchone()
        if not k:
            return jsonify(ok=False, error="Kampanya bulunamadı."), 404
        # Siparişe dönüş listedekiyle aynı: kampanyayı açıp kampanya döneminde sipariş veren
        rows = conn.execute("""
            SELECT c.customer_id, c.display_name, c.customer_type, c.is_synthetic,
                   MIN(e.event_date) AS sent_date,
                   MAX(e.event_type = 'acildi') AS opened,
                   MAX(e.event_type = 'siparise_dondu') AND MAX(e.event_type = 'acildi') AS converted
              FROM campaign_events e JOIN customers c USING (customer_id)
             WHERE e.campaign_id = ? GROUP BY c.customer_id ORDER BY converted DESC, opened DESC, c.display_name""",
                            (kid,)).fetchall()
    finally:
        conn.close()
    return jsonify(ok=True, campaign={**dict(k), "target_label": target_label(k["target_segment"])},
                   recipients=[dict(r) for r in rows])


@bp.post("/campaigns")
@screen("kampanyalar")
def create_campaign():
    data = request.get_json(silent=True) or {}
    errors, today = {}, date.today()
    name = v.text(data, "campaign_name")
    if not 3 <= len(name) <= 80:
        errors["campaign_name"] = "Kampanya adı 3 ile 80 karakter arasında olmalı."
    target = v.text(data, "target_segment")
    if target not in TARGETS:
        errors["target_segment"] = "Hedef segmenti seç."
    if other_channel(data):
        errors["channel"] = "Kampanyalar yalnızca e-posta ile hazırlanır."
    texts = {k: v.text(data, k) for k in TEXT_LIMITS}
    errors.update(check_email_text(texts))
    start = today      # kampanya oluşturulduğu gün başlar; alıcı listesi o gün yazılır (kontrol 9 ve 20)
    try:
        end = date.fromisoformat(v.text(data, "end_date"))
        if not start <= end <= start + timedelta(days=60):
            errors["end_date"] = "Bitiş bugün ile 60 gün sonrası arasında olmalı."
    except ValueError:
        errors["end_date"] = "Bitiş tarihini seç."
    budget = v.text(data, "budget_tl") or "0"
    if not budget.isdigit() or int(budget) > 1_000_000:
        errors["budget_tl"] = "Bütçeyi 0 ile 1.000.000 TL arasında tam sayı yaz."
    if errors:
        return jsonify(ok=False, error="Formda düzeltilmesi gereken alanlar var.", errors=errors), 400

    conn = get_connection()
    try:
        _, allowed = audience(conn, target)
        if not allowed:
            return jsonify(ok=False, error="Bu hedefte e-posta izni olan aktif müşteri yok.",
                           errors={"target_segment": "Bu segmentte izinli müşteri yok."}), 400
        with conn:
            kid = conn.execute(
                """INSERT INTO campaigns (campaign_name, target_segment, start_date, end_date, budget_kurus,
                                          email_subject, email_text) VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (name, target, start.isoformat(), end.isoformat(), int(budget) * 100,
                 texts["email_subject"], texts["email_text"])).lastrowid
            conn.executemany(
                "INSERT INTO campaign_events (campaign_id, customer_id, event_date, event_type)"
                " VALUES (?, ?, ?, 'gonderildi')",
                [(kid, m["customer_id"], today.isoformat()) for m in allowed])
    finally:
        conn.close()
    return jsonify(ok=True, campaign_id=kid, recipients=len(allowed)), 201


# ---------- Test maili ----------
def _test_wait():
    """Sınır aşıldıysa beklenecek saniye; değilse denemeyi yazar ve 0 döndürür."""
    with _test_lock:
        now = time.time()
        _test_times[:] = [t for t in _test_times if now - t < TEST_WINDOW]
        if len(_test_times) >= TEST_MAX:
            return int(TEST_WINDOW - (now - _test_times[0])) + 1
        if _test_times and now - _test_times[-1] < TEST_GAP:
            return int(TEST_GAP - (now - _test_times[-1])) + 1
        _test_times.append(now)
        return 0


@bp.post("/campaigns/<int:kid>/test-mail")
@screen("kampanyalar")
def send_test_mail(kid):
    """Kampanyanın konusunu ve metnini yalnızca stüdyo adresine gönderir; hiçbir şey kaydetmez."""
    if request.get_json(silent=True) != {} or request.args:
        return jsonify(ok=False, error="Test maili yalnızca stüdyo adresine gider; istekte ek bilgi kabul edilmez."), 400
    conn = get_connection()
    try:
        k = conn.execute("SELECT email_subject, email_text FROM campaigns WHERE campaign_id = ?", (kid,)).fetchone()
    finally:
        conn.close()
    if not k:
        return jsonify(ok=False, error="Kampanya bulunamadı."), 404
    subject, text = (k["email_subject"] or "").strip(), (k["email_text"] or "").strip()
    if not subject or not text:
        return jsonify(ok=False, error="Bu kampanyanın konusu ya da metni boş; test maili gönderilemez."), 400
    if not mailer.mail_enabled():
        return jsonify(ok=False, error="Mail ayarları yapılmamış; test maili gönderilemez."), 503
    wait = _test_wait()
    if wait:
        left = f"{wait} saniye" if wait <= 90 else f"{wait // 60 + 1} dakika"
        return jsonify(ok=False, error=f"Çok sık denedin. {left} sonra tekrar gönderebilirsin."), 429
    if not mailer.send_campaign_test(subject, text):
        return jsonify(ok=False, error="Test maili gönderilemedi. Mail ayarlarını ve interneti kontrol et."), 502
    return jsonify(ok=True, message="Test maili stüdyo adresine gönderildi. Gelen kutunu kontrol et.")
