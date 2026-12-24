"""Tasarımını anlat: müşterinin fikrini Gemini ile yapılandırılmış alanlara ayırır, taslağı oturuma bağlı bekletir.

Model yalnızca alan önerir; hepsi backend/services/design.py ile doğrulanır. Kayıt, müşterinin ayrı formda
KVKK kutucuğunu işaretleyip göndermesiyle yapılır (submit); addaki ve e-postadaki bilgi modele hiç gitmez.
Bir tasarımda en fazla 2 istek yapılır (fikir, sorulara yanıt); telifli istekte "özgün tasarım" 1 ek istektir.
"""
import re
import unicodedata
from pathlib import Path

from backend.db import get_connection
from backend.services import design, mailer, validation as v
from backend.services.orders import customer_id_by_email
from dropix_ai import llm
from dropix_ai.drafts import DraftStore

PROMPT = Path(__file__).resolve().parents[2] / "prompts" / "tasarim-istemi.md"
NOT_FOUND = "Tasarım özetinin süresi doldu ya da daha önce gönderildi."
UNSET = "belirsiz"
_drafts = DraftStore()        # önizlemesi açılan tasarımlar: 30 dakika, oturuma bağlı, bir kez gönderilir
_originals = DraftStore()     # telifli istekten sonra tek "özgün tasarım" hakkı; fikir değil; anılan adlar, ürün ve renk tutulur

_EMAIL = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")
_PHONE = re.compile(r"(?<!\d)(?:\+?90[\s().-]*|0[\s().-]*)?5\d{2}[\s().-]*\d{3}[\s.-]*\d{2}[\s.-]*\d{2}(?!\d)")

COPYRIGHT = ("Bilinen karakterleri, marka logolarını ve takım armalarını izinsiz basamıyoruz. "
             "Fikrin burada duruyor; istersen özgün bir tasarım yapalım, istersen stüdyoda birlikte tasarlayalım.")
ORIGINAL = "Bu, özgün bir tasarım önerisi."
STARTER = ORIGINAL + " Yazıyı ve simgeyi buradan seçebilirsin."
MOTIF = "özgün bir motif"      # fikirden çıkarılan adların yerine modele giden söz
ORIGINAL_RULE = """

# ÖZGÜN TASARIM
Müşteri özgün bir tasarım istiyor. Ürünü, rengi, temayı ve duyguyu fikirden al. "özgün bir motif" sözü geçiyorsa yerine SİMGELER
listesinden temaya uyan genel bir simge seç; tema belli değilse sade bir simge öner. Bu sözü yazi, studyo_notu ya da
cizilemeyen alanına yazma ve yerine bir karakter, marka, takım ya da kişi tahmin etme.
Hiçbir alanda bilinen bir karakter, marka, takım ya da kişi adı, repliği ya da sloganı, "benzeri" ya da "aynısı" gibi bir ifade olmasın.
Bu adımda telifli alanı yalnızca senin doldurduğun alanlar içindir: alanlarda böyle bir ad ya da ayırt edici özellik varsa true,
yoksa false. Soru sorma."""


def _schema(opts):
    keys = lambda name: [o["key"] for o in opts[name]]
    colors = {"type": "string", "enum": keys("colors") + [UNSET]}
    positions = sorted({p["key"] for group in opts["positions"].values() for p in group})
    texts = lambda n: {"type": "array", "items": {"type": "string"}, "maxItems": n}
    props = {
        "urun_id": {"type": "integer"}, "urun_rengi": colors, "yazi": {"type": "string"}, "yazi_rengi": colors,
        "simge": {"type": "string", "enum": keys("symbols")}, "simge_rengi": colors,
        "konum": {"type": "string", "enum": positions + [UNSET]}, "stil": {"type": "string", "enum": keys("styles")},
        "studyo_notu": {"type": "string"}, "cizilemeyen": texts(5), "telifli": {"type": "boolean"},
        "telifli_ifadeler": texts(5), "sorular": texts(2),
    }
    return {"type": "object", "properties": props, "required": list(props)}


def _lists(opts):
    line = lambda items: ", ".join(f"{o['key']} ({o['label']})" for o in items)
    items = "\n".join(f"- {p['id']}: {p['name']} · konumlar: {line(opts['positions'][p['kind']])}" for p in opts["products"])
    return (f"\n\n# ÜRÜNLER VE KONUMLAR\n{items}\n\n# RENKLER\n{line(opts['colors'])}\n\n"
            f"# SİMGELER\n{line(opts['symbols'])}\n\n# STİLLER\n{line(opts['styles'])}")


def _mask(text):
    """Fikre yazılmış e-posta ve telefon modele gitmez."""
    return _PHONE.sub("[iletişim bilgisi]", _EMAIL.sub("[iletişim bilgisi]", text))


def _texts(value, limit, size):
    items = value if isinstance(value, list) else []
    return [" ".join(x.split())[:size] for x in items if isinstance(x, str) and x.strip()][:limit]


def _clean(value):
    return "".join(c for c in value if c == "\n" or c.isprintable()).strip() if isinstance(value, str) else ""


def _cut(text, size):
    return text if len(text) <= size else text[:size + 1].rsplit(" ", 1)[0][:size].strip()


_FOLD = str.maketrans("İIıŞşÇçĞğÜüÖöÂâÎîÛû", "iiissccgguuooaaiiuu")


def _fold(text):
    """Büyük/küçük harf ve Türkçe harf farkını kaldırır; konumlar kaymasın diye uzunluk değişmez."""
    return "".join(low if len(low := c.lower()) == 1 else c for c in text.translate(_FOLD))


def _spans(text, names):
    """Adların metindeki yerleri: bitişik ya da ayrı yazım ve Türkçe ekler dahil."""
    spans = []
    for name in names:
        words = re.findall(r"[^\W_]+", _fold(unicodedata.normalize("NFC", name)))
        if len("".join(words)) < 2:
            continue
        suffix = r"\w*" if len("".join(words)) > 3 else ""      # kısa adlar başka kelimelerin başıyla karışmasın
        pattern = r"(?<!\w)" + r"[\W_]*".join(map(re.escape, words)) + suffix + r"(?!\w)(?:['’]\w+)?"
        spans += [m.span() for m in re.finditer(pattern, _fold(text))]
    return sorted(spans)


def _without(text, names):
    """Adları fikirden çıkarır: (metin, en az bir ad bulundu mu)."""
    text = unicodedata.normalize("NFC", text)
    spans, out, end = _spans(text, names), "", 0
    for a, b in spans:
        if a >= end:
            out += text[end:a] + MOTIF
        end = max(end, b)
    return out + text[end:], bool(spans)


def _original(talk, first, opts):
    """Özgün tasarım adımı: (model çıktısı ya da None). En fazla 1 istek yapılır.

    Adlar fikirden çıkarılamıyorsa istek hiç yapılmaz. Denetim müşterinin cümlesine değil, üretilen alanlara uygulanır.
    """
    cleaned = [_without(line, first["names"]) for line in talk]
    if not any(found for _, found in cleaned):
        return None
    try:
        raw = llm.generate_json(PROMPT.read_text(encoding="utf-8") + _lists(opts) + ORIGINAL_RULE,
                                "\n".join(line for line, _ in cleaned), _schema(opts))
    except llm.AssistantUnavailable:
        return None
    written = "\n".join([_clean(raw.get("yazi")), _clean(raw.get("studyo_notu")), *_texts(raw.get("cizilemeyen"), 5, 120)])
    names = first["names"] + _texts(raw.get("telifli_ifadeler"), 5, 60)
    if raw.get("telifli") is not False or _spans(unicodedata.normalize("NFC", written), names):
        return None
    # Modelin boş bıraktığı ürün ve renk ilk adımdan tamamlanır
    if raw.get("urun_id") not in [p["id"] for p in opts["products"]]:
        raw["urun_id"] = first["urun_id"]
    if raw.get("urun_rengi") not in [c["key"] for c in opts["colors"]]:
        raw["urun_rengi"] = first["urun_rengi"]
    return None if design.is_empty(_fields(raw, opts, _texts(raw.get("cizilemeyen"), 5, 120))[1]) else raw


def _fields(raw, opts, undrawable):
    """Modelin çıktısını tasarım alanlarına çevirir: listede olmayan değer kullanılmaz, varsayılan alınır."""
    pick = lambda key, name, default: raw.get(key) if raw.get(key) in [o["key"] for o in opts[name]] else default
    product = next((p for p in opts["products"] if type(raw.get("urun_id")) is int and p["id"] == raw["urun_id"]), None)
    kind = (product or opts["products"][0])["kind"]
    ground = pick("urun_rengi", "colors", "beyaz")
    text_color = pick("yazi_rengi", "colors", design.readable_color(ground))
    positions = [o["key"] for o in opts["positions"][kind]]
    full = " ".join(_clean(raw.get("yazi")).split())
    text = _cut(full, design.TEXT_MAX)
    extra = ([f"Yazının tamamı: {full}"] if text != full else []) + (
        ["Önizlemede çizilemeyen: " + "; ".join(undrawable)] if undrawable else [])
    # Çizilemeyen istek nottan önce yer ayırır: uzun not onu kesmesin
    tail = _cut("\n".join(extra), design.NOTE_MAX)
    note = _cut(_clean(raw.get("studyo_notu")), max(design.NOTE_MAX - len(tail) - 1, 0))
    return product, {
        "product_id": (product or opts["products"][0])["id"], "product_color": ground, "print_text": text,
        "text_color": text_color, "symbol": pick("simge", "symbols", "yok"),
        "symbol_color": pick("simge_rengi", "colors", ""),
        "position": raw.get("konum") if raw.get("konum") in positions else positions[0],
        "style": pick("stil", "styles", "sade"), "note": "\n".join(x for x in (note, tail) if x),
    }


def _ready(conn, d, owner):
    """Doğrulanmış tasarımı bekletir ve önizleme için gereken her şeyi döndürür."""
    return {"design": {"id": _drafts.put(d, owner), "fields": d,
                       "summary": [list(r) for r in design.summary(conn, d)]},
            "options": design.options(conn), "session": design.studio_session(conn)}


def describe(messages, owner, original_id=None):
    """Fikri alanlara ayırır. {'step': 'sorular' | 'telif' | 'hazir', 'message', ...} döndürür.

    original_id: telifli yanıtla gelen tek kullanımlık "özgün tasarım" hakkı. Geçersizse LookupError.
    """
    history = llm.trim_history(messages)[-3:]       # fikir, sorular, yanıt
    if not history or history[-1]["role"] != "user":
        raise ValueError
    first = None         # özgün tasarım adımında: ilk adımdan kalan adlar, ürün ve renk
    if original_id is not None:
        first = _originals.get(original_id, owner, take=True)
        if first is None:
            raise LookupError
    said = [_mask(m["text"]) for m in history if m["role"] == "user"]
    masked = any("[iletişim bilgisi]" in t for t in said)
    conn = get_connection()
    try:
        opts = design.options(conn)
        if not opts["products"]:
            raise llm.AssistantUnavailable()
        talk = [("Müşteri: " if m["role"] == "user" else "Asistan: ") + _mask(m["text"]) for m in history]
        final = first is not None or len(said) > 1       # ikinci turda ve özgün tasarımda soru sorulmaz
        starter = False
        if first is not None:
            raw = _original(talk, first, opts)
            starter = raw is None        # uygun sonuç yok: ilk istekteki ürün ve renkle boş başlangıç önizlemesi
            raw = raw or {k: first[k] for k in ("urun_id", "urun_rengi")}
        else:
            system = (PROMPT.read_text(encoding="utf-8") + _lists(opts)
                      + ("\n\nBu son tur: sorular alanını boş bırak, eldeki bilgiyle doldur." if final else ""))
            raw = llm.generate_json(system, "\n".join(talk), _schema(opts))
            if raw.get("telifli") is not False:
                kept = {"names": _texts(raw.get("telifli_ifadeler"), 5, 60), "urun_id": raw.get("urun_id"),
                        "urun_rengi": raw.get("urun_rengi")}
                return {"step": "telif", "message": COPYRIGHT, "original_id": _originals.put(kept, owner),
                        "session": design.studio_session(conn)}

        undrawable = _texts(raw.get("cizilemeyen"), 5, 120)
        product, fields = _fields(raw, opts, undrawable)
        questions = [] if final else _texts(raw.get("sorular"), 2, 160)
        if questions:
            return {"step": "sorular", "message": "\n".join(questions)}
        errors, d = design.validate(conn, fields)
        if errors:
            raise llm.AssistantUnavailable()
        lines = [STARTER if starter else ORIGINAL + " Alanları değiştirdikçe önizleme güncellenir." if first is not None
                 else "Önizlemen hazır; alanları değiştirdikçe güncellenir."]
        if not product:
            lines.append(f"Ürün belirtmediğin için {opts['products'][0]['name']} ile başladım, listeden değiştirebilirsin.")
        if undrawable:
            lines.append("Şunu önizlemede çizemiyorum, stüdyo notuna yazdım: " + "; ".join(undrawable) + ".")
        if masked:
            lines.append("Yazdığın telefon ya da e-postayı yapay zekâya göndermedim; baskıda olsun istiyorsan yazı alanına ekle.")
        return {"step": "hazir", "message": " ".join(lines), "undrawable": undrawable,
                "original": first is not None, "starter": starter, **_ready(conn, d, owner)}
    finally:
        conn.close()


def open_fields(fields, owner):
    """Hazır alanlardan (masaüstü uygulaması, süresi dolan taslak) yeni taslak açar. Gemini çağrılmaz."""
    conn = get_connection()
    try:
        errors, d = design.validate(conn, fields)
        return (False, errors) if errors else (True, _ready(conn, d, owner))
    finally:
        conn.close()


def submit(design_id, fields, data, owner):
    """Müşterinin son onayı: (ok, sonuç). Alanlar ve iletişim bilgileri burada yeniden doğrulanır."""
    errors, name, email = {}, v.text(data, "name"), v.text(data, "email").lower()
    v.check_name(name, errors)
    if not name.isprintable():
        errors["name"] = "Adını tek satırda yaz."
    v.check_email(email, errors)
    v.check_kvkk(data, errors)
    conn = get_connection()
    try:
        bad, d = design.validate(conn, fields)
        errors.update(bad)
        if d and design.is_empty(d):
            errors["design"] = "Göndermek için bir yazı, simge ya da stüdyoya not ekle."
        if errors:
            return False, errors
        if not _drafts.get(design_id, owner, take=True):
            return False, {"design_id": NOT_FOUND}
        with conn:
            tid, text = design.save(conn, d, name, email, customer_id_by_email(conn, email))
    finally:
        conn.close()
    no = f"T-{tid:06d}"
    mailer.notify_studio(f"Dropix · Yeni tasarım talebi {no}",
                         f"Mesaj no: {no}\nAd: {name}\nE-posta: {email}\n\n{text}\n\n{design.COPYRIGHT_CHECK}\n",
                         reply_to=email)
    return True, {"ticket_no": no}


def peek(design_id, owner):
    """Sayfa değişince: taslak hâlâ bu oturumunsa önizleme bilgisi, değilse None. Taslağı tüketmez."""
    d = _drafts.get(design_id, owner)
    if not d:
        return None
    conn = get_connection()
    try:
        return {"design": {"id": design_id, "fields": d, "summary": [list(r) for r in design.summary(conn, d)]},
                "options": design.options(conn), "session": design.studio_session(conn)}
    finally:
        conn.close()
