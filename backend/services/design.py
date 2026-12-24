"""Tasarım talebi: sabit listeler, alan doğrulama, özet ve kayıt. Yapay zekâ kullanmaz.

Önizlemeyi website/js/design-preview.js çizer; buradaki simge, stil, konum ve şablon anahtarları orada da vardır.
"""
from backend.services import validation as v
from backend.services.orders import DESIGN_SESSION_ID

COLORS = {      # önizleme renkleri; stoktaki ürün renkleri değildir
    "beyaz": ("Beyaz", "#FFFFFF"), "siyah": ("Siyah", "#17181C"), "gri": ("Gri", "#9AA1AC"),
    "lacivert": ("Lacivert", "#1A2B4C"), "mavi": ("Mavi", "#2F6FDE"), "kirmizi": ("Kırmızı", "#C8322B"),
    "turuncu": ("Turuncu", "#FF6B2C"), "sari": ("Sarı", "#F6C945"), "yesil": ("Yeşil", "#2E8B57"),
    "mor": ("Mor", "#6B46A8"), "pembe": ("Pembe", "#F29BB8"), "bej": ("Bej", "#E6D7BE"),
}
SYMBOLS = {"yok": "Simge yok", "yildiz": "Yıldız", "kalp": "Kalp", "dalga": "Dalga", "cicek": "Çiçek",
           "simsek": "Şimşek", "dag": "Dağ", "kahve": "Kahve", "gunes": "Güneş", "ay": "Ay", "yaprak": "Yaprak",
           "nota": "Nota", "kitap": "Kitap", "pati": "Pati"}
STYLES = {"sade": "Sade", "kalin": "Kalın", "el_yazisi": "El yazısı", "retro": "Retro", "spor": "Spor"}
KINDS = {1: "tisort", 3: "tisort", 2: "hoodie", 4: "kupa", 5: "kanvas", 6: "poster", 7: "poster", 8: "sticker"}
_WEAR = {"gogus": "Göğüs ortası", "sol_gogus": "Sol göğüs", "sirt": "Sırt"}
_FLAT = {"orta": "Orta", "ust": "Üst", "alt": "Alt"}
POSITIONS = {"tisort": _WEAR, "hoodie": _WEAR, "kupa": {"orta": "Orta", "sol": "Sol", "sag": "Sağ"},
             "poster": _FLAT, "kanvas": _FLAT, "sticker": _FLAT}      # ilk konum varsayılan
FIELDS = ("product_id", "product_color", "print_text", "text_color", "symbol", "symbol_color", "position", "style", "note")
TEXT_MAX, NOTE_MAX = 40, 500
COPYRIGHT_CHECK = "Telif kontrolü stüdyoda yapılır."


def _price(kurus):
    lira, rest = divmod(kurus, 100)
    return f"{lira:,}".replace(",", ".") + (f",{rest:02d}" if rest else "") + " TL"


def products(conn, keep=None):
    """Şablonu olan aktif ürünler, katalog adı ve fiyatıyla. keep: artık satılmasa da listede kalacak ürün."""
    rows = conn.execute("""SELECT product_id, product_name, current_price_kurus, min_quantity FROM products
                            WHERE active = 1 OR product_id = ? ORDER BY product_id""", (keep,)).fetchall()
    return [{"id": r["product_id"], "name": r["product_name"], "price": _price(r["current_price_kurus"]),
             "min": r["min_quantity"], "kind": KINDS[r["product_id"]]} for r in rows if r["product_id"] in KINDS]


def options(conn, keep=None):
    """Düzenleme alanlarının ve önizlemenin listeleri (sıra korunsun diye sözlük değil liste)."""
    items = lambda d: [{"key": k, "label": label} for k, label in d.items()]
    return {"products": products(conn, keep), "symbols": items(SYMBOLS), "styles": items(STYLES),
            "positions": {kind: items(p) for kind, p in POSITIONS.items()},
            "colors": [{"key": k, "label": label, "hex": code} for k, (label, code) in COLORS.items()],
            "text_max": TEXT_MAX, "note_max": NOTE_MAX}


def studio_session(conn):
    """Tasarım seansının katalogdaki adı ve fiyatı; satışta değilse None."""
    r = conn.execute("SELECT product_id, product_name, current_price_kurus FROM products"
                     " WHERE product_id = ? AND active = 1", (DESIGN_SESSION_ID,)).fetchone()
    return {"id": r["product_id"], "name": r["product_name"], "price": _price(r["current_price_kurus"])} if r else None


def _luminance(key):
    code = COLORS[key][1]
    parts = [int(code[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in parts]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def readable_color(ground):
    """Zeminde en okunur renk: siyah ya da beyaz."""
    def contrast(key):
        a, b = sorted((_luminance(key), _luminance(ground)), reverse=True)
        return (a + 0.05) / (b + 0.05)
    return max(("siyah", "beyaz"), key=contrast)


def validate(conn, data):
    """(hatalar, tasarım). Listede olmayan her değer ve bilinmeyen her alan reddedilir."""
    if not isinstance(data, dict) or set(data) - set(FIELDS):
        return {"design": "Tasarım bilgisinde beklenmeyen alan var."}, None
    errors, d = {}, {k: v.text(data, k) for k in FIELDS if k != "product_id"}
    pid = data.get("product_id")
    product = next((p for p in products(conn) if type(pid) is int and p["id"] == pid), None)
    if not product:
        errors["product_id"] = "Listeden bir ürün seç."
    d["symbol_color"] = d["symbol_color"] or d["text_color"]
    for key, allowed in (("product_color", COLORS), ("text_color", COLORS), ("symbol_color", COLORS),
                         ("symbol", SYMBOLS), ("style", STYLES),
                         ("position", POSITIONS[product["kind"]] if product else ())):
        if d[key] not in allowed and not (key == "position" and not product):
            errors[key] = "Listeden bir seçenek seç."
    d["print_text"] = " ".join(d["print_text"].split())
    d["note"] = d["note"].replace("\r\n", "\n")
    if len(d["print_text"]) > TEXT_MAX:
        errors["print_text"] = f"Yazı en fazla {TEXT_MAX} karakter olabilir."
    elif not d["print_text"].isprintable():
        errors["print_text"] = "Yazıda görünmeyen karakter var."
    if len(d["note"]) > NOTE_MAX:
        errors["note"] = f"Not en fazla {NOTE_MAX} karakter olabilir."
    elif not d["note"].replace("\n", "").isprintable():
        errors["note"] = "Notta görünmeyen karakter var."
    if errors:
        return errors, None
    return {}, {"product_id": pid, **d}


def is_empty(d):
    return not d["print_text"] and d["symbol"] == "yok" and not d["note"]


def summary(conn, d):
    """[(etiket, değer), ...]: CRM, bildirim maili ve masaüstü uygulaması aynı özeti kullanır."""
    p = next(x for x in products(conn, d["product_id"]) if x["id"] == d["product_id"])
    color = lambda key: COLORS[d[key]][0]
    rows = [("Ürün", p["name"]), ("Önizleme rengi", color("product_color")), ("Yazı", d["print_text"] or "Yok")]
    if d["print_text"]:
        rows += [("Yazı rengi", color("text_color")), ("Stil", STYLES[d["style"]])]
    rows.append(("Simge", SYMBOLS[d["symbol"]]))
    if d["symbol"] != "yok":
        rows.append(("Simge rengi", color("symbol_color")))
    rows.append(("Konum", POSITIONS[p["kind"]][d["position"]]))
    if d["note"]:
        rows.append(("Stüdyoya not", d["note"]))
    return rows


def save(conn, d, name, email, customer_id):
    """Mesajı ve tasarım alanlarını birlikte yazar (çağıran işlem içinde). (mesaj no, özet metni) döndürür.

    tickets.category'deki kısıt değişmesin diye mesaj 'teklif' olarak durur; design_requests kaydı olan
    mesaj CRM'de "Tasarım talebi" kategorisinde görünür.
    """
    rows = summary(conn, d)
    text = "\n".join(f"{label}: {value}" for label, value in rows)
    tid = conn.execute(
        """INSERT INTO tickets (customer_id, source, sender_name, sender_email, subject, message, category)
           VALUES (?, 'asistan', ?, ?, ?, ?, 'teklif')""",
        (customer_id, name, email, f"Tasarım talebi: {rows[0][1]}", text)).lastrowid
    conn.execute(f"INSERT INTO design_requests (ticket_id, {', '.join(FIELDS)}) VALUES (?{', ?' * len(FIELDS)})",
                 (tid, *(d[k] for k in FIELDS)))
    return tid, text
