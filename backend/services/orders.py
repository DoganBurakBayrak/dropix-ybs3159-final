"""Sipariş talebi: doğrulama ve kayıt. Site formu ve Dropix Asistan aynı kuralları kullanır."""
from backend.services import mailer, validation as v

CUSTOMER_TYPES = ("ogrenci", "kulup", "esnaf", "bireysel")  # bireysel = ekranda "Diğer"
DESIGN_SESSION_ID = 10       # Yapay zekâ tasarım seansı (baskı değil, 16:00 kuralı yok)


def validate_order(conn, data, require_kvkk=True):
    """Alanları kontrol eder. (hatalar, temiz_veri) döndürür; hata yoksa temiz_veri doludur."""
    errors = {}
    name, email = v.text(data, "name"), v.text(data, "email").lower()
    note = v.text(data, "note")
    v.check_name(name, errors)
    phone = v.check_phone(v.text(data, "phone"), errors)
    v.check_email(email, errors)
    if require_kvkk:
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
    v.check_date_time(day, slot, errors, same_day_cutoff=(product_id != DESIGN_SESSION_ID))
    if errors:
        return errors, None

    return {}, {
        "name": name, "email": email, "phone": phone, "customer_type": customer_type,
        "note": note, "quantity": quantity, "date": day, "time": slot,
        "product_id": product["product_id"], "product_name": product["product_name"],
        "unit_price_kurus": product["current_price_kurus"],
        "total_kurus": quantity * product["current_price_kurus"],
    }


def customer_id_by_email(conn, email):
    """Aynı e-postalı müşteri: büyük/küçük harf ve boşluk farkı gözetilmez, birden fazlaysa en eskisi; yoksa None."""
    row = conn.execute("""SELECT customer_id FROM customers WHERE lower(trim(email)) = ?
                           ORDER BY created_at, customer_id LIMIT 1""", (email,)).fetchone()
    return row["customer_id"] if row else None


def find_or_create_customer(conn, name, email, phone=None, customer_type="bireysel"):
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


def save_order(conn, order, channel):
    """Doğrulanmış siparişi 'beklemede' olarak yazar; çağıran işlemi (with conn) yönetir. order_id döndürür."""
    customer_id = find_or_create_customer(conn, order["name"], order["email"], order["phone"], order["customer_type"])
    order_id = conn.execute(
        """INSERT INTO orders (customer_id, due_date, appointment_time, sales_channel, design_note)
           VALUES (?, ?, ?, ?, ?)""",
        (customer_id, order["date"], order["time"], channel, order["note"] or None),
    ).lastrowid
    conn.execute(
        """INSERT INTO order_items (order_id, product_id, quantity, unit_price_at_sale_kurus)
           VALUES (?, ?, ?, ?)""",
        (order_id, order["product_id"], order["quantity"], order["unit_price_kurus"]),
    )
    return customer_id, order_id


def order_no(order_id):
    return f"D-{order_id:06d}"


def notify_new_order(no, order, channel_label="Site formu"):
    """Stüdyoya e-posta (yalnızca .env'de mail bilgisi varsa gönderilir)."""
    o = order
    mailer.notify_studio(
        f"Dropix · Yeni sipariş {no}: {o['product_name']} x{o['quantity']}",
        f"Sipariş no: {no}\nKaynak: {channel_label}\nAd: {o['name']}\nTelefon: {o['phone']}\nE-posta: {o['email']}\n"
        f"Ürün: {o['product_name']} x{o['quantity']} (tahmini {o['total_kurus'] // 100} TL)\n"
        f"Tarih / saat: {o['date']} {o['time']}\nFikir notu: {o['note'] or '-'}\n",
        reply_to=o["email"],
    )
