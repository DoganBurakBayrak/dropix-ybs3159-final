"""Müşteri asistanı: bilgi + ürün listesiyle yanıt, sipariş taslağı, kullanıcı onayıyla kayıt.

Model siparişi kaydedemez. Model yalnızca taslak hazırlar; kayıt, kullanıcının pencerede
KVKK kutucuğunu işaretleyip Onayla'ya basmasıyla gelen ayrı istekte yapılır (confirm_order).
"""
import secrets
import threading
import time
from datetime import datetime
from pathlib import Path

from google.genai import types

from backend.db import get_connection
from backend.services.orders import notify_new_order, order_no, save_order, validate_order
from refresh_ai import llm

AI_DIR = Path(__file__).resolve().parents[2]
KNOWLEDGE = AI_DIR / "knowledge" / "refresh-bilgi.md"
PROMPT = AI_DIR / "prompts" / "musteri-sistem-istemi.md"
DAYS = ("Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar")

PENDING_TTL = 30 * 60      # bekleyen taslak 30 dakika geçerli
PENDING_MAX = 200
_pending = {}              # taslak kimliği → (bitiş zamanı, sahip oturum, temiz sipariş); yalnızca bellekte
NOT_FOUND = "Sipariş özeti bulunamadı ya da süresi doldu. Asistandan özeti yeniden isteyebilirsin."
CATEGORIES = {"tekstil": "Tekstil", "hediyelik": "Hediyelik", "kagit_baski": "Kâğıt baskı", "hizmet": "Hizmet"}
_lock = threading.Lock()

TOOL = types.FunctionDeclaration(
    name="siparis_taslagi_hazirla",
    description="Müşterinin verdiği bilgileri kontrol eder, toplam tutarı veritabanı fiyatıyla hesaplar ve "
                "onay bekleyen bir sipariş taslağı oluşturur. Siparişi kaydetmez.",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "urun_id": {"type": "integer", "description": "ÜRÜN LİSTESİ'ndeki ürün numarası"},
            "adet": {"type": "integer"},
            "tarih": {"type": "string", "description": "YYYY-AA-GG"},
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
        + f"\n\n# BUGÜN\n{now:%Y-%m-%d} {DAYS[now.weekday()]}, saat {now:%H:%M}\n"
        + "\n# ÜRÜN LİSTESİ (veritabanı, fiyata göre ucuzdan pahalıya sıralı)\n" + product_list() + "\n"
        + "\n# BİLGİ DOSYASI\n" + KNOWLEDGE.read_text(encoding="utf-8")
    )


def _store(order, owner):
    """Taslağı, onu oluşturan tarayıcı oturumuna bağlı olarak saklar. Kimlik tahmin edilemez (128 bit)."""
    now = time.time()
    with _lock:
        for k in [k for k, item in _pending.items() if item[0] < now]:
            del _pending[k]
        while len(_pending) >= PENDING_MAX:
            _pending.pop(next(iter(_pending)))
        pid = secrets.token_urlsafe(16)
        _pending[pid] = (now + PENDING_TTL, owner, order)
    return pid


def _get(pid, owner, take=False):
    """Taslak yalnızca sahibi olan oturuma döner. Yoksa, süresi dolduysa ya da başka oturumsa None
    (üç durum dışarıdan ayırt edilemez). take=True ise yalnızca sahibi için tüketilir."""
    if not isinstance(pid, str) or not isinstance(owner, str) or not owner:
        return None
    with _lock:
        item = _pending.get(pid)
        if not item or not secrets.compare_digest(item[1], owner):
            return None
        if take:
            del _pending[pid]
    return item[2] if item[0] >= time.time() else None


def peek_pending(pid, owner):
    """Bekleyen taslak bu oturumun ve hâlâ geçerliyse özetini döndürür (tüketilmez); yoksa None."""
    order = _get(pid, owner)
    return {"id": pid, **summary(order)} if order else None


def _form_fields(args):
    """Araç argümanlarını site formunun alan adlarına çevirir."""
    return {
        "product_id": args.get("urun_id"), "quantity": args.get("adet"),
        "date": str(args.get("tarih") or ""), "time": str(args.get("saat") or ""),
        "customer_type": str(args.get("musteri_tipi") or ""), "note": str(args.get("fikir_notu") or ""),
        "name": str(args.get("ad") or ""), "phone": str(args.get("telefon") or ""),
        "email": str(args.get("eposta") or ""),
    }


def summary(order):
    return {
        "product": order["product_name"], "quantity": order["quantity"],
        "unit_price": _tl(order["unit_price_kurus"]), "total": _tl(order["total_kurus"]),
        "date": order["date"], "time": order["time"], "note": order["note"],
        "name": order["name"], "phone": order["phone"], "email": order["email"],
    }


def reply(messages, owner):
    """Kullanıcı mesajlarına yanıt. {'reply': metin, 'pending_order': taslak ya da None} döndürür."""
    history = llm.trim_history(messages)
    if not history or history[-1]["role"] != "user":
        raise ValueError("Mesaj boş.")
    drafts = []

    def handler(name, args):
        if name != TOOL.name:
            return {"durum": "hata", "mesaj": "Bilinmeyen araç."}
        conn = get_connection()
        try:
            errors, order = validate_order(conn, _form_fields(args), require_kvkk=False)
        finally:
            conn.close()
        if errors:
            return {"durum": "hata", "hatalar": errors}
        drafts.append(order)
        return {"durum": "hazir", "ozet": summary(order),
                "not": "Kayıt yapılmadı. Müşteri KVKK kutucuğunu işaretleyip Onayla'ya basınca kaydedilir."}

    text = llm.chat(system_prompt(), history, [TOOL], handler)
    pending = None
    if drafts:
        order = drafts[-1]
        pending = {"id": _store(order, owner), **summary(order)}
    return {"reply": text, "pending_order": pending}


def confirm_order(pending_id, kvkk, owner):
    """Kullanıcının Onayla isteği. (ok, sonuç) döndürür; sonuç hata ya da sipariş numarasıdır."""
    if not kvkk:
        return False, {"kvkk": "Devam etmek için KVKK aydınlatma metnini onaylamalısın."}
    order = _get(pending_id, owner, take=True)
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
