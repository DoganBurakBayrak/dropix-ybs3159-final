"""Müşteri asistanı: bilgi + ürün listesiyle yanıt, sipariş taslağı, kullanıcı onayıyla kayıt.

Model siparişi kaydedemez. Model yalnızca taslak hazırlar; kayıt, kullanıcının pencerede
KVKK kutucuğunu işaretleyip Onayla'ya basmasıyla gelen ayrı istekte yapılır (confirm_order).
"""
from datetime import date, datetime
from pathlib import Path

from google.genai import types

from backend.db import get_connection
from backend.services.orders import notify_new_order, order_no, save_order, validate_order
from refresh_ai import dates, llm
from refresh_ai.drafts import DraftStore

AI_DIR = Path(__file__).resolve().parents[2]
KNOWLEDGE = AI_DIR / "knowledge" / "refresh-bilgi.md"
PROMPT = AI_DIR / "prompts" / "musteri-sistem-istemi.md"
DAYS = ("Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar")

_drafts = DraftStore()     # bekleyen sipariş taslakları: 30 dakika, yalnızca bellekte, oturuma bağlı
NOT_FOUND = "Sipariş özeti bulunamadı ya da süresi doldu. Asistandan özeti yeniden isteyebilirsin."
CATEGORIES = {"tekstil": "Tekstil", "hediyelik": "Hediyelik", "kagit_baski": "Kâğıt baskı", "hizmet": "Hizmet"}

TOOL = types.FunctionDeclaration(
    name="siparis_taslagi_hazirla",
    description="Müşterinin verdiği bilgileri kontrol eder, toplam tutarı veritabanı fiyatıyla hesaplar ve "
                "onay bekleyen bir sipariş taslağı oluşturur. Siparişi kaydetmez.",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "urun_id": {"type": "integer", "description": "ÜRÜN LİSTESİ'ndeki ürün numarası"},
            "adet": {"type": "integer"},
            "tarih": {"type": "string", "description": "Müşterinin söylediği tarih, kendi ifadesiyle "
                      "(ör. 'yarın', 'cuma', 'haftaya pazartesi', '22 Aralık'). Kendin çevirme."},
            "saat": {"type": "string", "description": "SS:DD, ör. 14:30"},
            "musteri_tipi": {"type": "string", "enum": ["ogrenci", "kulup", "esnaf", "bireysel"]},
            "fikir_notu": {"type": "string"},
            "ad": {"type": "string"},
            "telefon": {"type": "string"},
            "eposta": {"type": "string"},
        },
        "required": ["urun_id", "adet", "tarih", "saat", "musteri_tipi", "ad", "telefon", "eposta"],
    },
)


def _tl(kurus):
    return f"{kurus // 100:,}".replace(",", ".") + " TL"


def product_list():
    """Aktif ürünler ve güncel fiyatlar, her istekte veritabanından.

    Sıralamayı veritabanı yapar (ucuzdan pahalıya); model fiyat karşılaştırması yapmak zorunda kalmaz.
    """
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT product_id, product_name, category, current_price_kurus, min_quantity FROM products "
            "WHERE active = 1 ORDER BY current_price_kurus, product_id"
        ).fetchall()
    finally:
        conn.close()
    return "\n".join(
        f"{i}. [{r['product_id']}] {r['product_name']}: {_tl(r['current_price_kurus'])} adet başı"
        f" · kategori: {CATEGORIES.get(r['category'], r['category'])}"
        + (f" · en az {r['min_quantity']} adet" if r["min_quantity"] > 1 else "")
        for i, r in enumerate(rows, 1)
    )


def system_prompt(now=None):
    now = now or datetime.now()
    return (
        PROMPT.read_text(encoding="utf-8")
        + f"\n\n# BUGÜN\n{dates.readable(now.date())}, saat {now:%H:%M}\n"
        + "\n# ÜRÜN LİSTESİ (veritabanı, fiyata göre ucuzdan pahalıya sıralı)\n" + product_list() + "\n"
        + "\n# BİLGİ DOSYASI\n" + KNOWLEDGE.read_text(encoding="utf-8")
    )


def peek_pending(pid, owner):
    """Bekleyen taslak bu oturumun ve hâlâ geçerliyse özetini döndürür (tüketilmez); yoksa None."""
    order = _drafts.get(pid, owner)
    return {"id": pid, **summary(order)} if order else None


UNCLEAR_DATE = ("Tarih anlaşılamadı. Müşteriye hangi gün istediğini doğal bir dille yeniden sor "
                "(ör. 'yarın mı, cuma mı?'); belirli bir yazım biçimi isteme.")


def _form_fields(args, day):
    """Araç argümanlarını site formunun alan adlarına çevirir. day: back-end'in çevirdiği tarih."""
    return {
        "product_id": args.get("urun_id"), "quantity": args.get("adet"),
        "date": day.isoformat() if day else "", "time": str(args.get("saat") or ""),
        "customer_type": str(args.get("musteri_tipi") or ""), "note": str(args.get("fikir_notu") or ""),
        "name": str(args.get("ad") or ""), "phone": str(args.get("telefon") or ""),
        "email": str(args.get("eposta") or ""),
    }


def summary(order):
    return {
        "product": order["product_name"], "quantity": order["quantity"],
        "unit_price": _tl(order["unit_price_kurus"]), "total": _tl(order["total_kurus"]),
        "date": _readable(order["date"]), "time": order["time"], "note": order["note"],
        "name": order["name"], "phone": order["phone"], "email": order["email"],
    }


def _readable(iso):
    try:
        return dates.readable(date.fromisoformat(iso))
    except (TypeError, ValueError):
        return iso


def reply(messages, owner):
    """Kullanıcı mesajlarına yanıt. {'reply': metin, 'pending_order': taslak ya da None} döndürür."""
    history = llm.trim_history(messages)
    if not history or history[-1]["role"] != "user":
        raise ValueError("Mesaj boş.")
    drafts = []

    def handler(name, args):
        if name != TOOL.name:
            return {"durum": "hata", "mesaj": "Bilinmeyen araç."}
        day = dates.parse_date(args.get("tarih"), date.today())
        if day is None:
            return {"durum": "hata", "hatalar": {"date": UNCLEAR_DATE}}
        conn = get_connection()
        try:
            errors, order = validate_order(conn, _form_fields(args, day), require_kvkk=False)
        finally:
            conn.close()
        if errors:
            # Anlaşılan tarih de gider: model "22 Aralık Pazar'a denk geliyor" diyebilsin
            return {"durum": "hata", "hatalar": errors, "anlasilan_tarih": dates.readable(day)}
        drafts.append(order)
        return {"durum": "hazir", "ozet": summary(order),
                "not": "Kayıt yapılmadı. Müşteri KVKK kutucuğunu işaretleyip Onayla'ya basınca kaydedilir."}

    text = llm.chat(system_prompt(), history, [TOOL], handler)
    pending = None
    if drafts:
        order = drafts[-1]
        pending = {"id": _drafts.put(order, owner), **summary(order)}
    return {"reply": text, "pending_order": pending}


def confirm_order(pending_id, kvkk, owner):
    """Kullanıcının Onayla isteği. (ok, sonuç) döndürür; sonuç hata ya da sipariş numarasıdır."""
    if not kvkk:
        return False, {"kvkk": "Devam etmek için KVKK aydınlatma metnini onaylamalısın."}
    order = _drafts.get(pending_id, owner, take=True)
    if not order:
        return False, {"pending_id": NOT_FOUND}
    data = {
        "product_id": order["product_id"], "quantity": order["quantity"], "date": order["date"],
        "time": order["time"], "customer_type": order["customer_type"], "note": order["note"],
        "name": order["name"], "phone": order["phone"], "email": order["email"], "kvkk": True,
    }
    conn = get_connection()
    try:
        errors, order = validate_order(conn, data)    # site formuyla aynı kontroller, onay anında yeniden
        if errors:
            return False, errors
        with conn:
            _, order_id = save_order(conn, order, "asistan")
    finally:
        conn.close()
    no = order_no(order_id)
    notify_new_order(no, order, "REFRESH Asistan")
    return True, {"order_no": no, "total": _tl(order["total_kurus"])}
