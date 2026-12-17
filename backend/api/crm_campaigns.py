"""CRM kampanyalar: liste, alıcı listesi, segment hedefli yeni kampanya.

Gerçek e-posta / SMS gönderilmez; kampanya oluşturulduğu gün başlar ve alıcı listesi
campaign_events'e o günün tarihiyle "gonderildi" olarak yazılır. Listeye yalnızca o kanala izin vermiş aktif müşteriler girer (KVKK).
"""
from datetime import date, timedelta

from flask import jsonify, request

from backend.api.admin import bp, screen
from backend.db import get_connection
from backend.services import validation as v
from backend.services.segments import SEGMENTS, customer_metrics

CHANNELS = {"eposta": "E-posta", "sms": "SMS", "instagram": "Instagram"}
NEW_CHANNELS = ("eposta", "sms")          # kişiye giden kanallar; Instagram reklamı alıcı listesi tutmaz
TARGETS = {"tum_musteriler": "Tüm müşteriler",
           **{k: v for k, v in SEGMENTS.items() if k != "yok"}}
# Eski (seed) kampanyalar müşteri tipini hedefler
TYPE_TARGETS = {"ogrenci": "Öğrenciler", "kulup": "Kulüpler", "esnaf": "Esnaf", "bireysel": "Diğer (bireysel)"}


def target_label(key):
    return TARGETS.get(key) or TYPE_TARGETS.get(key) or key


def audience(conn, target, channel):
    """Hedefteki aktif müşteriler ve bunlardan kanal izni olanlar."""
    members = [m for m in customer_metrics(conn)
               if m["status"] == "aktif" and (target == "tum_musteriler" or m["segment"] == target)]
    allowed = {r[0] for r in conn.execute(
        "SELECT customer_id FROM consents WHERE channel = ? AND permission_status = 'verildi'", (channel,))}
    return members, [m for m in members if m["customer_id"] in allowed]


@bp.get("/campaigns")
@screen("kampanyalar")
def list_campaigns():
    conn = get_connection()
    try:
        rows = conn.execute("""
            SELECT k.*,
                   COUNT(DISTINCT CASE WHEN e.event_type = 'gonderildi' THEN e.customer_id END) AS sent,
                   COUNT(DISTINCT CASE WHEN e.event_type = 'acildi' THEN e.customer_id END) AS opened,
                   COUNT(DISTINCT CASE WHEN e.event_type = 'siparise_dondu' THEN e.customer_id END) AS converted
              FROM campaigns k LEFT JOIN campaign_events e USING (campaign_id)
             GROUP BY k.campaign_id ORDER BY k.start_date DESC, k.campaign_id DESC""").fetchall()
    finally:
        conn.close()
    campaigns = [{**dict(r), "target_label": target_label(r["target_segment"]),
                  "channel_label": CHANNELS[r["channel"]]} for r in rows]
    return jsonify(ok=True, campaigns=campaigns, targets=TARGETS,
                   channels={k: CHANNELS[k] for k in NEW_CHANNELS})


@bp.get("/campaigns/preview")
@screen("kampanyalar")
def preview_campaign():
    target, channel = request.args.get("target"), request.args.get("channel")
    if target not in TARGETS or channel not in NEW_CHANNELS:
        return jsonify(ok=False, error="Hedef ve kanal seç."), 400
    conn = get_connection()
    try:
        members, allowed = audience(conn, target, channel)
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
        rows = conn.execute("""
            SELECT c.customer_id, c.display_name, c.customer_type, c.is_synthetic,
                   MIN(e.event_date) AS sent_date,
                   MAX(e.event_type = 'acildi') AS opened, MAX(e.event_type = 'siparise_dondu') AS converted
              FROM campaign_events e JOIN customers c USING (customer_id)
             WHERE e.campaign_id = ? GROUP BY c.customer_id ORDER BY converted DESC, opened DESC, c.display_name""",
                            (kid,)).fetchall()
    finally:
        conn.close()
    return jsonify(ok=True, campaign={**dict(k), "target_label": target_label(k["target_segment"]),
                                      "channel_label": CHANNELS[k["channel"]]},
                   recipients=[dict(r) for r in rows])


@bp.post("/campaigns")
@screen("kampanyalar")
def create_campaign():
    data = request.get_json(silent=True) or {}
    errors, today = {}, date.today()
    name = v.text(data, "campaign_name")
    if not 3 <= len(name) <= 80:
        errors["campaign_name"] = "Kampanya adı 3 ile 80 karakter arasında olmalı."
    target, channel = v.text(data, "target_segment"), v.text(data, "channel")
    if target not in TARGETS:
        errors["target_segment"] = "Hedef segmenti seç."
    if channel not in NEW_CHANNELS:
        errors["channel"] = "Kanalı seç."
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
        _, allowed = audience(conn, target, channel)
        if not allowed:
            return jsonify(ok=False, error="Bu hedefte kanala izin vermiş aktif müşteri yok.",
                           errors={"target_segment": "Bu segmentte izinli müşteri yok."}), 400
        with conn:
            kid = conn.execute(
                """INSERT INTO campaigns (campaign_name, target_segment, start_date, end_date, channel, budget_kurus)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (name, target, start.isoformat(), end.isoformat(), channel, int(budget) * 100)).lastrowid
            conn.executemany(
                "INSERT INTO campaign_events (campaign_id, customer_id, event_date, event_type)"
                " VALUES (?, ?, ?, 'gonderildi')",
                [(kid, m["customer_id"], today.isoformat()) for m in allowed])
    finally:
        conn.close()
    return jsonify(ok=True, campaign_id=kid, recipients=len(allowed)), 201
