"""Site formlarının uç noktaları: sipariş/randevu, Bize Ulaşın, bülten.

Her kayıt ortak veritabanına yazılır, CRM aynı tabloları okur.
"""
from flask import Blueprint, jsonify, request

from backend.db import get_connection
from backend.services import validation as v
from backend.services.mailer import notify_studio
from backend.services.orders import find_or_create_customer, notify_new_order, order_no, save_order, validate_order

bp = Blueprint("forms", __name__, url_prefix="/api")

CONTACT_TOPICS = {          # formdaki değer (= tickets.category) → konu başlığı
    "soru": "Soru",
    "teklif": "Teklif / toplu sipariş",
    "sikayet": "Şikâyet",
    "baski_hatasi": "Baskı hatası",
}


def _form_data():
    return request.get_json(silent=True) or {}


def _bad_request(errors):
    return jsonify(ok=False, error="Formda düzeltilmesi gereken alanlar var.", errors=errors), 400


def _is_spam(data):
    """Honeypot: ekranda görünmeyen 'website' alanını yalnızca botlar doldurur."""
    return bool(v.text(data, "website"))


def _give_email_consent(conn, customer_id):
    conn.execute(
        """INSERT INTO consents (customer_id, channel, permission_status, source)
           VALUES (?, 'eposta', 'verildi', 'web')
           ON CONFLICT (customer_id, channel) DO UPDATE
           SET permission_status = 'verildi', source = 'web', updated_at = datetime('now', 'localtime')""",
        (customer_id,),
    )


# ---------- Sipariş / tasarım randevusu ----------
@bp.post("/orders")
def create_order():
    data = _form_data()
    if _is_spam(data):
        return jsonify(ok=True, message="Teşekkürler.")

    conn = get_connection()
    try:
        errors, order = validate_order(conn, data)
        if errors:
            return _bad_request(errors)
        with conn:
            customer_id, order_id = save_order(conn, order, "web_form")
            if v.checked(data, "marketing"):
                _give_email_consent(conn, customer_id)
    finally:
        conn.close()

    no = order_no(order_id)
    notify_new_order(no, order)
    return jsonify(
        ok=True,
        order_no=no,
        message=f"Talebin alındı. Sipariş no: {no}. Onay için seni telefonla arayacağız.",
    ), 201


# ---------- Bize Ulaşın ----------
@bp.post("/contact")
def create_contact():
    data = _form_data()
    if _is_spam(data):
        return jsonify(ok=True, message="Teşekkürler.")

    errors = {}
    name, email = v.text(data, "name"), v.text(data, "email").lower()
    topic, message = v.text(data, "topic"), v.text(data, "message")
    v.check_name(name, errors)
    v.check_email(email, errors)
    v.check_kvkk(data, errors)
    if topic not in CONTACT_TOPICS:
        errors["topic"] = "Bir konu seç."
    if len(message) < 10:
        errors["message"] = "Mesajın en az 10 karakter olmalı."
    elif len(message) > 2000:
        errors["message"] = "Mesajın en fazla 2000 karakter olabilir."
    if errors:
        return _bad_request(errors)

    conn = get_connection()
    try:
        with conn:
            # Büyük/küçük harf ve boşluk farkı gözetilmez; aynı e-postayla birden fazla müşteri varsa en eskisi
            row = conn.execute("""SELECT customer_id FROM customers WHERE lower(trim(email)) = ?
                                   ORDER BY created_at, customer_id LIMIT 1""", (email,)).fetchone()
            ticket_id = conn.execute(
                """INSERT INTO tickets (customer_id, source, sender_name, sender_email, subject, message,
                                        category, priority)
                   VALUES (?, 'iletisim_formu', ?, ?, ?, ?, ?, ?)""",
                (row["customer_id"] if row else None, name, email, CONTACT_TOPICS[topic], message,
                 topic, "yuksek" if topic == "baski_hatasi" else "normal"),
            ).lastrowid
    finally:
        conn.close()

    ticket_no = f"T-{ticket_id:06d}"
    notify_studio(
        f"Dropix · Yeni mesaj {ticket_no}: {CONTACT_TOPICS[topic]}",
        f"Mesaj no: {ticket_no}\nAd: {name}\nE-posta: {email}\nKonu: {CONTACT_TOPICS[topic]}\n\n{message}\n",
        reply_to=email,
    )
    return jsonify(
        ok=True,
        ticket_no=ticket_no,
        message=f"Mesajın bize ulaştı. Mesaj no: {ticket_no}. En geç bir iş günü içinde dönüş yaparız.",
    ), 201


# ---------- Bülten ----------
@bp.post("/newsletter")
def subscribe_newsletter():
    data = _form_data()
    if _is_spam(data):
        return jsonify(ok=True, message="Teşekkürler.")

    errors = {}
    email = v.text(data, "email").lower()
    v.check_email(email, errors)
    if not v.checked(data, "consent"):
        errors["consent"] = "Bülten için e-posta iznini işaretlemelisin."
    v.check_kvkk(data, errors)
    if errors:
        return _bad_request(errors)

    conn = get_connection()
    try:
        with conn:
            customer_id = find_or_create_customer(conn, email, email)
            _give_email_consent(conn, customer_id)
    finally:
        conn.close()

    return jsonify(ok=True, message="Bültene kaydın alındı. İstediğin zaman bize yazıp iznini geri alabilirsin."), 201
