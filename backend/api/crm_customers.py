"""CRM müşteri uç noktaları: liste (arama, filtre, sıralama), 360° profil, ekleme, düzenleme, not."""
import sqlite3
from datetime import date

from flask import jsonify, request

from backend.api.admin import bp, screen
from backend.api.crm_messages import EMAIL_MATCH
from backend.db import get_connection
from backend.services import validation as v
from backend.services.segments import LINE_TOTAL, SEGMENTS, customer_metrics

TYPES = {"ogrenci": "Öğrenci", "kulup": "Kulüp", "esnaf": "Esnaf", "bireysel": "Diğer"}
CHANNELS = {"instagram": "Instagram", "kampus": "Kampüs", "tavsiye": "Tavsiye", "web": "Web", "magaza": "Mağaza"}
NOTE_TYPES = {"not": "Not", "bilgi": "Bilgi", "takip": "Takip", "sikayet": "Şikâyet"}
SORTABLE = {"name": "display_name", "created": "created_at", "orders": "frequency",
            "spend": "monetary_kurus", "last": "last_order"}
PAGE_SIZE = 25


@bp.get("/customers/meta")
@screen("musteriler")
def customers_meta():
    return jsonify(ok=True, types=TYPES, channels=CHANNELS, segments=SEGMENTS, note_types=NOTE_TYPES)


@bp.get("/customers")
@screen("musteriler")
def list_customers():
    a = request.args
    conn = get_connection()
    try:
        rows = customer_metrics(conn)
    finally:
        conn.close()

    q = a.get("q", "").strip().lower()
    if q:
        rows = [r for r in rows if q in r["display_name"].lower() or q in (r["email"] or "")
                or q in (r["phone"] or "").replace(" ", "") or q == str(r["customer_id"])]
    if a.get("type") in TYPES:
        rows = [r for r in rows if r["customer_type"] == a["type"]]
    if a.get("segment") in SEGMENTS:
        rows = [r for r in rows if r["segment"] == a["segment"]]
    if a.get("source") in ("real", "synthetic"):
        rows = [r for r in rows if r["is_synthetic"] == (a["source"] == "synthetic")]
    if a.get("status") in ("aktif", "pasif"):
        rows = [r for r in rows if r["status"] == a["status"]]
    if a.get("from"):
        rows = [r for r in rows if r["created_at"][:10] >= a["from"]]
    if a.get("to"):
        rows = [r for r in rows if r["created_at"][:10] <= a["to"]]

    key = SORTABLE.get(a.get("sort"), "created_at")
    filled = [r for r in rows if r[key] is not None]     # boş değerler (ör. hiç siparişi yok) hep sonda
    filled.sort(key=lambda r: r[key].lower() if isinstance(r[key], str) else r[key], reverse=a.get("dir") != "asc")
    rows = filled + [r for r in rows if r[key] is None]

    total = len(rows)
    page = int(a["page"]) if a.get("page", "").isdigit() and int(a["page"]) > 0 else 1
    start = (page - 1) * PAGE_SIZE
    fields = ("customer_id", "display_name", "email", "customer_type", "status", "created_at", "is_synthetic",
              "frequency", "monetary_kurus", "last_order", "segment", "segment_label")
    return jsonify(ok=True, total=total, page=page, page_size=PAGE_SIZE,
                   customers=[{k: r[k] for k in fields} for r in rows[start:start + PAGE_SIZE]])


@bp.get("/customers/<int:cid>")
@screen("musteriler")
def customer_profile(cid):
    conn = get_connection()
    try:
        m = customer_metrics(conn, customer_id=cid)
        if not m:
            return jsonify(ok=False, error="Müşteri bulunamadı."), 404
        orders = conn.execute(f"""
            SELECT o.order_id, o.order_date, o.due_date, o.order_status, o.sales_channel, o.design_note,
                   o.delivered_at, o.is_synthetic,
                   (SELECT group_concat(p.product_name || ' × ' || i.quantity, ', ')
                      FROM order_items i JOIN products p USING (product_id) WHERE i.order_id = o.order_id) AS items,
                   (SELECT COALESCE(SUM({LINE_TOTAL}), 0) FROM order_items i WHERE i.order_id = o.order_id) AS total_kurus
              FROM orders o WHERE o.customer_id = ? ORDER BY o.order_date DESC""", (cid,)).fetchall()
        # Bağlı mesajlar ve e-postası bu müşteriyle eşleşen bağlanmamış mesajlar (Mesajlar ekranıyla aynı kural)
        tickets = conn.execute(f"""
            SELECT ticket_id, created_at, subject, message, category, status, assigned_to, source
              FROM tickets t WHERE t.customer_id = ? OR (t.customer_id IS NULL AND {EMAIL_MATCH} = ?)
             ORDER BY created_at DESC""", (cid, cid)).fetchall()
        notes = conn.execute("""
            SELECT interaction_id, interaction_date, channel, interaction_type, notes
              FROM interactions WHERE customer_id = ? ORDER BY interaction_date DESC, interaction_id DESC""",
                             (cid,)).fetchall()
        consents = conn.execute("""
            SELECT channel, permission_status, source, updated_at FROM consents WHERE customer_id = ?""",
                                (cid,)).fetchall()
        campaigns = conn.execute("""
            SELECT k.campaign_name, k.channel, MIN(e.event_date) AS sent,
                   MAX(e.event_type = 'acildi') AS opened,
                   MAX(e.event_type = 'siparise_dondu') AND (k.channel <> 'eposta' OR MAX(e.event_type = 'acildi')) AS converted
              FROM campaign_events e JOIN campaigns k USING (campaign_id)
             WHERE e.customer_id = ? GROUP BY k.campaign_id ORDER BY sent DESC""", (cid,)).fetchall()
    finally:
        conn.close()
    return jsonify(ok=True, customer=m[0], today=date.today().isoformat(), orders=[dict(r) for r in orders], tickets=[dict(r) for r in tickets],
                   notes=[dict(r) for r in notes], consents=[dict(r) for r in consents],
                   campaigns=[dict(r) for r in campaigns])


def _validate_customer(data, synthetic=False):
    """Ekleme / düzenleme alanlarını kontrol eder; (temiz değerler, hatalar) döndürür."""
    errors, clean = {}, {}
    clean["display_name"] = v.text(data, "display_name")
    v.check_name(clean["display_name"], errors, key="display_name")
    clean["customer_type"] = v.text(data, "customer_type")
    if clean["customer_type"] not in TYPES:
        errors["customer_type"] = "Müşteri tipini seç."
    clean["acquisition_channel"] = v.text(data, "acquisition_channel")
    if clean["acquisition_channel"] not in CHANNELS:
        errors["acquisition_channel"] = "Kazanım kanalını seç."
    clean["status"] = v.text(data, "status") or "aktif"
    if clean["status"] not in ("aktif", "pasif"):
        errors["status"] = "Durum aktif ya da pasif olmalı."
    if synthetic:      # sentetik kayıtta iletişim bilgisi tutulmaz (veri kalitesi kuralı 18)
        return clean, errors
    email, phone = v.text(data, "email").lower(), v.text(data, "phone")
    clean["email"] = email or None
    if email:
        v.check_email(email, errors)
    clean["phone"] = None
    if phone:
        clean["phone"] = v.normalize_phone(phone)
        if not clean["phone"]:
            errors["phone"] = "Telefonu 05xx xxx xx xx biçiminde yaz."
    return clean, errors


def _bad(errors):
    return jsonify(ok=False, error="Formda düzeltilmesi gereken alanlar var.", errors=errors), 400


@bp.post("/customers")
@screen("musteriler")
def create_customer():
    clean, errors = _validate_customer(request.get_json(silent=True) or {})
    if errors:
        return _bad(errors)
    conn = get_connection()
    try:
        with conn:
            cid = conn.execute(
                """INSERT INTO customers (display_name, customer_type, acquisition_channel, status, email, phone)
                   VALUES (:display_name, :customer_type, :acquisition_channel, :status, :email, :phone)""",
                clean).lastrowid
    except sqlite3.IntegrityError:
        return _bad({"email": "Bu e-posta başka bir müşteride kayıtlı."})
    finally:
        conn.close()
    return jsonify(ok=True, customer_id=cid), 201


@bp.patch("/customers/<int:cid>")
@screen("musteriler")
def update_customer(cid):
    conn = get_connection()
    try:
        row = conn.execute("SELECT is_synthetic FROM customers WHERE customer_id = ?", (cid,)).fetchone()
        if not row:
            return jsonify(ok=False, error="Müşteri bulunamadı."), 404
        clean, errors = _validate_customer(request.get_json(silent=True) or {}, synthetic=bool(row["is_synthetic"]))
        if errors:
            return _bad(errors)
        sets = ", ".join(f"{k} = :{k}" for k in clean)
        with conn:
            conn.execute(f"UPDATE customers SET {sets} WHERE customer_id = :id", {**clean, "id": cid})
    except sqlite3.IntegrityError:
        return _bad({"email": "Bu e-posta başka bir müşteride kayıtlı."})
    finally:
        conn.close()
    return jsonify(ok=True)


@bp.post("/customers/<int:cid>/notes")
@screen("musteriler")
def add_note(cid):
    data = request.get_json(silent=True) or {}
    text, kind = v.text(data, "notes"), v.text(data, "interaction_type")
    errors = {}
    if not 3 <= len(text) <= 1000:
        errors["notes"] = "Not 3 ile 1000 karakter arasında olmalı."
    if kind not in NOTE_TYPES:
        errors["interaction_type"] = "Not türünü seç."
    if errors:
        return _bad(errors)
    conn = get_connection()
    try:
        if not conn.execute("SELECT 1 FROM customers WHERE customer_id = ?", (cid,)).fetchone():
            return jsonify(ok=False, error="Müşteri bulunamadı."), 404
        with conn:
            nid = conn.execute("""INSERT INTO interactions (customer_id, channel, interaction_type, notes)
                                  VALUES (?, 'crm_notu', ?, ?)""", (cid, kind, text)).lastrowid
    finally:
        conn.close()
    return jsonify(ok=True, interaction_id=nid), 201
