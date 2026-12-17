"""Site formlarının uç noktaları: sipariş/randevu, Bize Ulaşın, bülten.

Her kayıt ortak veritabanına yazılır, CRM aynı tabloları okur.
"""
from flask import Blueprint, jsonify, request

from backend.db import get_connection
from backend.services import validation as v
from backend.services.mailer import notify_studio

bp = Blueprint("forms", __name__, url_prefix="/api")

CONTACT_TOPICS = {          # formdaki değer (= tickets.category) → konu başlığı
    "soru": "Soru",
    "teklif": "Teklif / toplu sipariş",
    "sikayet": "Şikâyet",
    "baski_hatasi": "Baskı hatası",
}
CUSTOMER_TYPES = ("ogrenci", "kulup", "esnaf", "bireysel")  # bireysel = "Kişisel / diğer"
DESIGN_SESSION_ID = 10       # Yapay zekâ tasarım seansı (baskı değil, 16:00 kuralı yok)


def _form_data():
    return request.get_json(silent=True) or {}


def _bad_request(errors):
    return jsonify(ok=False, error="Formda düzeltilmesi gereken alanlar var.", errors=errors), 400


def _is_spam(data):
    """Honeypot: ekranda görünmeyen 'website' alanını yalnızca botlar doldurur."""
    return bool(v.text(data, "website"))


def _find_or_create_customer(conn, name, email, phone=None, customer_type="bireysel"):
    row = conn.execute("SELECT customer_id, phone FROM customers WHERE email = ?", (email,)).fetchone()
    if row:
        if phone and not row["phone"]:
            conn.execute("UPDATE customers SET phone = ? WHERE customer_id = ?", (phone, row["customer_id"]))
        return row["customer_id"]
    cur = conn.execute(
        """INSERT INTO customers (customer_type, acquisition_channel, display_name, email, phone)
           VALUES (?, 'web', ?, ?, ?)""",
        (customer_type, name, email, phone),
    )
    return cur.lastrowid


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

    errors = {}
    name, email = v.text(data, "name"), v.text(data, "email").lower()
    note = v.text(data, "note")
    v.check_name(name, errors)
    phone = v.check_phone(v.text(data, "phone"), errors)
    v.check_email(email, errors)
    v.check_kvkk(data, errors)
    customer_type = v.text(data, "customer_type")
    if customer_type not in CUSTOMER_TYPES:
        errors["customer_type"] = "Siparişin kimin için olduğunu seç."
    if len(note) > 1000:
        errors["note"] = "Fikir notu en fazla 1000 karakter olabilir."

    try:
        quantity = int(data.get("quantity"))
    except (TypeError, ValueError):
        quantity = 0
    if not 1 <= quantity <= 500:
        errors["quantity"] = "Adet 1 ile 500 arasında olmalı."

    conn = get_connection()
    try:
        try:
            product_id = int(data.get("product_id"))
        except (TypeError, ValueError):
            product_id = 0
        product = conn.execute(
            "SELECT product_id, product_name, current_price_kurus, min_quantity FROM products "
            "WHERE product_id = ? AND active = 1",
            (product_id,),
        ).fetchone()
        if not product:
            errors["product_id"] = "Listeden bir ürün seç."
        elif "quantity" not in errors and quantity < product["min_quantity"]:
            errors["quantity"] = f"{product['product_name']} için en az {product['min_quantity']} adet gerekir."

        day, slot = v.text(data, "date"), v.text(data, "time")
        v.check_date_time(
            day, slot, errors,
            same_day_cutoff=(product_id != DESIGN_SESSION_ID),
        )
        if errors:
            return _bad_request(errors)

        with conn:
            customer_id = _find_or_create_customer(conn, name, email, phone, customer_type)
            order_id = conn.execute(
                """INSERT INTO orders (customer_id, due_date, appointment_time, sales_channel, design_note)
                   VALUES (?, ?, ?, 'web_form', ?)""",
                (customer_id, day, slot, note or None),
            ).lastrowid
            conn.execute(
                """INSERT INTO order_items (order_id, product_id, quantity, unit_price_at_sale_kurus)
                   VALUES (?, ?, ?, ?)""",
                (order_id, product_id, quantity, product["current_price_kurus"]),
            )
            if v.checked(data, "marketing"):
                _give_email_consent(conn, customer_id)
    finally:
        conn.close()

    order_no = f"R-{order_id:06d}"
    total_tl = quantity * product["current_price_kurus"] // 100
    notify_studio(
        f"Yeni sipariş {order_no}: {product['product_name']} x{quantity}",
        f"Sipariş no: {order_no}\nAd: {name}\nTelefon: {phone}\nE-posta: {email}\n"
        f"Ürün: {product['product_name']} x{quantity} (tahmini {total_tl} TL)\n"
        f"Tarih / saat: {day} {slot}\nFikir notu: {note or '-'}\n",
        reply_to=email,
    )
    return jsonify(
        ok=True,
        order_no=order_no,
        message=f"Talebin alındı. Sipariş no: {order_no}. Onay için seni telefonla arayacağız.",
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
            row = conn.execute("SELECT customer_id FROM customers WHERE email = ?", (email,)).fetchone()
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
        f"Yeni mesaj {ticket_no}: {CONTACT_TOPICS[topic]}",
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
            customer_id = _find_or_create_customer(conn, email, email)
            _give_email_consent(conn, customer_id)
    finally:
        conn.close()

    return jsonify(ok=True, message="Bültene kaydın alındı. İstediğin zaman bize yazıp iznini geri alabilirsin."), 201
