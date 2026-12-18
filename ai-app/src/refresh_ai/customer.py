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
_pending = {}              # taslak kimliği → (bitiş zamanı, temiz sipariş verisi); yalnızca bellekte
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
    """Aktif ürünler ve güncel fiyatlar, her istekte veritabanından."""
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT product_id, product_name, current_price_kurus, min_quantity FROM products "
            "WHERE active = 1 ORDER BY product_id"
        ).fetchall()
    finally:
        conn.close()
    return "\n".join(
        f"- [{r['product_id']}] {r['product_name']}: {_tl(r['current_price_kurus'])} (adet başı"
        + (f", en az {r['min_quantity']} adet" if r["min_quantity"] > 1 else "") + ")"
        for r in rows
    )


def system_prompt(now=None):
    now = now or datetime.now()
    return (
        PROMPT.read_text(encoding="utf-8")
        + f"\n\n# BUGÜN\n{now:%Y-%m-%d} {DAYS[now.weekday()]}, saat {now:%H:%M}\n"
        + "\n# ÜRÜN LİSTESİ (veritabanı)\n" + product_list() + "\n"
        + "\n# BİLGİ DOSYASI\n" + KNOWLEDGE.read_text(encoding="utf-8")
    )


def _store(order):
    now = time.time()
    with _lock:
        for k in [k for k, (exp, _) in _pending.items() if exp < now]:
            del _pending[k]
        while len(_pending) >= PENDING_MAX:
            _pending.pop(next(iter(_pending)))
        pid = secrets.token_urlsafe(16)
        _pending[pid] = (now + PENDING_TTL, order)
    return pid


def _take(pid):
    with _lock:
        item = _pending.pop(pid, None) if isinstance(pid, str) else None
    if not item or item[0] < time.time():
        return None
    return item[1]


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


def reply(messages):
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
        pending = {"id": _store(order), **summary(order)}
    return {"reply": text, "pending_order": pending}


def confirm_order(pending_id, kvkk):
    """Kullanıcının Onayla isteği. (ok, sonuç) döndürür; sonuç hata ya da sipariş numarasıdır."""
    if not kvkk:
        return False, {"kvkk": "Devam etmek için KVKK aydınlatma metnini onaylamalısın."}
    order = _take(pending_id)
    if not order:
        return False, {"pending_id": "Bu sipariş özetinin süresi doldu. Asistandan özeti yeniden iste."}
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
