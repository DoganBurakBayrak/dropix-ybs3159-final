"""CRM gelen mesajlar: iletişim formu, mağaza ve asistan talepleri; sorumlu, durum, öncelik ve e-postayla yanıt.

Yanıt iki adımdır: /reply/preview alıcıyı mesaj kaydından alıp konu ve metinle birlikte bellekte bekletir ve tek
kullanımlık bir onay kodu döndürür; /reply yalnızca bu kodu alır ve onay penceresinde görünen maili gönderir.
"""
import re
import secrets
import sys
import threading
from pathlib import Path

from flask import jsonify, request, session

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ai-app" / "src"))
from backend.api.admin import ROLES, bp, effective_role, screen  # noqa: E402
from backend.db import get_connection  # noqa: E402
from backend.services import design, mailer, reply_templates  # noqa: E402
from dropix_ai.drafts import DraftStore  # noqa: E402

STATUSES = {"acik": "Açık", "islemde": "İşlemde", "cozuldu": "Çözüldü"}
CATEGORIES = {"soru": "Soru", "teklif": "Teklif", "sikayet": "Şikâyet", "baski_hatasi": "Baskı hatası",
              "tasarim": "Tasarım talebi"}
SOURCES = {"iletisim_formu": "İletişim formu", "magaza": "Mağaza", "asistan": "Asistan"}
PRIORITIES = {"yuksek": "Yüksek", "normal": "Normal", "dusuk": "Düşük"}
TEAM = ("Tasarım", "Tezgâh", "Yönetici")       # mesajın atanabileceği stüdyo ekipleri
PAGE_SIZE = 25
REPLY_SUBJECT, REPLY_BODY = (3, 80), (10, 3000)     # konunun düzenlenebilen kısmı ve metin (karakter)
REPLY_GAP, REPLY_MAX = 30, 20       # iki yanıt arasında en az 30 saniye, saatte en fazla 20 (bütün hesaplar için ortak)
_reply_times, _reply_lock = [], threading.Lock()
_pending = DraftStore(ttl=10 * 60)  # onay bekleyen yanıtlar: 10 dakika, yalnızca önizlemeyi açan oturumda
# Tek ve düz bir adres: virgül, boşluk gibi ikinci alıcı ekleyebilecek karakterler geçmez
_ADDRESS = re.compile(r"[A-Za-z0-9._%+'-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
ANSWERED = "EXISTS (SELECT 1 FROM ticket_replies r WHERE r.ticket_id = t.ticket_id AND r.result = 'gonderildi') AS answered"
# Müşteriye bağlanmamış mesaj (t.customer_id boş) okuma anında gönderen e-postasıyla eşleştirilir:
# aynı e-postalı en eski müşteri. Veritabanına yazılmaz; mesaj müşteri kaydından önce geldiyse de bağlanır.
EMAIL_MATCH = """(SELECT cu.customer_id FROM customers cu
                   WHERE t.sender_email IS NOT NULL AND lower(trim(cu.email)) = lower(trim(t.sender_email))
                   ORDER BY cu.created_at, cu.customer_id LIMIT 1)"""
TICKET_CUSTOMER_JOIN = f"LEFT JOIN customers c ON c.customer_id = COALESCE(t.customer_id, {EMAIL_MATCH})"
# Tasarım kaydı olan mesaj "Tasarım talebi" kategorisinde görünür (tickets.category'de 'teklif' olarak durur)
CATEGORY = """CASE WHEN EXISTS (SELECT 1 FROM design_requests d WHERE d.ticket_id = t.ticket_id)
                   THEN 'tasarim' ELSE t.category END"""
TICKET_SELECT = f"""SELECT t.ticket_id, c.customer_id, t.related_order_id, t.source, t.sender_name, t.sender_email,
                   t.subject, t.message, {CATEGORY} AS category, t.priority, t.status, t.assigned_to, t.created_at,
                   t.resolved_at, t.is_synthetic, c.display_name AS customer_name, {ANSWERED}
              FROM tickets t {TICKET_CUSTOMER_JOIN}"""


def _meta():
    return {"statuses": STATUSES, "categories": CATEGORIES, "sources": SOURCES, "priorities": PRIORITIES, "team": TEAM}


@bp.get("/tickets")
@screen("mesajlar")
def list_tickets():
    a = request.args
    where, args = ["1 = 1"], []
    view = a.get("view", "acik")
    if view == "acik":
        where.append("t.status IN ('acik', 'islemde')")
    elif view == "cozuldu":
        where.append("t.status = 'cozuldu'")
    for key, allowed in (("category", CATEGORIES), ("source", SOURCES)):
        if a.get(key) in allowed:
            where.append(f"{CATEGORY if key == 'category' else 't.' + key} = ?")
            args.append(a[key])
    q = a.get("q", "").strip()
    if q:
        where.append("(t.subject LIKE ? OR t.message LIKE ? OR t.sender_name LIKE ? OR t.sender_email LIKE ?"
                     " OR c.display_name LIKE ? OR t.ticket_id = ?)")
        like = f"%{q}%"
        args += [like] * 5 + [q.lstrip("Tt-").lstrip("0") or "-1"]
    page = int(a["page"]) if a.get("page", "").isdigit() and int(a["page"]) > 0 else 1
    sql_where = " AND ".join(where)
    conn = get_connection()
    try:
        counts = dict(conn.execute("SELECT status, COUNT(*) FROM tickets GROUP BY status").fetchall())
        total = conn.execute(f"SELECT COUNT(*) FROM tickets t {TICKET_CUSTOMER_JOIN}"
                             f" WHERE {sql_where}", args).fetchone()[0]
        # Açıklar önce yüksek öncelik, sonra en eski (bekleyen iş); çözülenler en yeni önce
        order = ("CASE t.priority WHEN 'yuksek' THEN 0 WHEN 'normal' THEN 1 ELSE 2 END, t.created_at"
                 if view == "acik" else "t.created_at DESC")
        rows = conn.execute(f"""
            {TICKET_SELECT}
             WHERE {sql_where} ORDER BY {order}, t.ticket_id LIMIT ? OFFSET ?""",
                            args + [PAGE_SIZE, (page - 1) * PAGE_SIZE]).fetchall()
    finally:
        conn.close()
    return jsonify(ok=True, total=total, page=page, page_size=PAGE_SIZE,
                   counts={"acik": counts.get("acik", 0) + counts.get("islemde", 0),
                           "cozuldu": counts.get("cozuldu", 0), "tumu": sum(counts.values())},
                   tickets=[dict(r) for r in rows],
                   meta=_meta())


@bp.patch("/tickets/<int:tid>")
@screen("mesajlar")
def update_ticket(tid):
    data = request.get_json(silent=True) or {}
    sets, args = [], []
    if "status" in data:
        if data["status"] not in STATUSES:
            return jsonify(ok=False, error="Geçersiz durum."), 400
        sets.append("status = ?, resolved_at = CASE WHEN ? = 'cozuldu'"
                    " THEN COALESCE(resolved_at, MAX(datetime('now', 'localtime'), created_at)) END")
        args += [data["status"], data["status"]]
    if "assigned_to" in data:
        if data["assigned_to"] not in TEAM + ("",):
            return jsonify(ok=False, error="Geçersiz sorumlu."), 400
        sets.append("assigned_to = ?")
        args.append(data["assigned_to"] or None)
    if "priority" in data:
        if data["priority"] not in PRIORITIES:
            return jsonify(ok=False, error="Geçersiz öncelik."), 400
        sets.append("priority = ?")
        args.append(data["priority"])
    if not sets:
        return jsonify(ok=False, error="Değiştirilecek alan yok."), 400
    conn = get_connection()
    try:
        with conn:
            cur = conn.execute(f"UPDATE tickets SET {', '.join(sets)} WHERE ticket_id = ?", args + [tid])
        if not cur.rowcount:
            return jsonify(ok=False, error="Mesaj bulunamadı."), 404
        row = conn.execute("SELECT status, assigned_to, priority, resolved_at FROM tickets WHERE ticket_id = ?",
                           (tid,)).fetchone()
    finally:
        conn.close()
    return jsonify(ok=True, ticket=dict(row))


# ---------- Mesaj ayrıntısı ve yanıt ----------
def _recipient(ticket):
    """(adres, None) ya da (None, neden): yalnızca gerçek mesajlar ve gerçek adresler yanıtlanabilir."""
    if ticket["is_synthetic"]:
        return None, "Sentetik mesajlar yanıtlanamaz."
    address = (ticket["sender_email"] or "").strip().lower()
    if not address:
        return None, "Bu mesajda e-posta adresi yok."
    if address.endswith(".test"):
        return None, ".test uzantılı adreslere mail gönderilmez."
    if not _ADDRESS.fullmatch(address):
        return None, "Bu mesajdaki e-posta adresi geçerli değil."
    return address, None


def _ticket(conn, tid):
    return conn.execute("SELECT * FROM tickets WHERE ticket_id = ?", (tid,)).fetchone()


def _subject_prefix(tid):
    return f"Dropix · Yanıt T-{tid:06d}: "


@bp.get("/tickets/<int:tid>")
@screen("mesajlar")
def ticket_detail(tid):
    conn = get_connection()
    try:
        row = conn.execute(f"{TICKET_SELECT} WHERE t.ticket_id = ?", (tid,)).fetchone()
        if not row:
            return jsonify(ok=False, error="Mesaj bulunamadı."), 404
        replies = conn.execute("""SELECT subject, body, sender_role, created_at, result FROM ticket_replies
                                   WHERE ticket_id = ? ORDER BY reply_id DESC""", (tid,)).fetchall()
        d = conn.execute("SELECT * FROM design_requests WHERE ticket_id = ?", (tid,)).fetchone()
        request_design = d and {"fields": {k: d[k] for k in design.FIELDS}, "summary": design.summary(conn, d),
                                "options": design.options(conn, d["product_id"]), "check": design.COPYRIGHT_CHECK}
        templates = reply_templates.render(conn, row["sender_name"], bool(d))
    finally:
        conn.close()
    blocked = _recipient(row)[1]
    if not blocked and not mailer.mail_enabled():
        blocked = "Mail ayarları yapılmamış; yanıt gönderilemez."
    return jsonify(ok=True, ticket=dict(row), meta=_meta(), reply_blocked=blocked, templates=templates,
                   subject_prefix=_subject_prefix(tid), design=request_design,
                   replies=[{**dict(r), "role_label": ROLES[r["sender_role"]][0]} for r in replies])


@bp.post("/tickets/<int:tid>/reply/preview")
@screen("mesajlar")
def preview_reply(tid):
    """Onay penceresinin içeriği ve tek kullanımlık onay kodu. Mail göndermez, veritabanına yazmaz."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or set(data) != {"subject", "body"} or request.args:
        return jsonify(ok=False, error="İstekte yalnızca konu ve metin olabilir; alıcı mesaj kaydından alınır."), 400
    texts = {k: v.strip().replace("\r\n", "\n") if isinstance(v, str) else "" for k, v in data.items()}
    errors = {}
    for key, (lo, hi) in (("subject", REPLY_SUBJECT), ("body", REPLY_BODY)):
        if not lo <= len(texts[key]) <= hi:
            errors[key] = f"{lo} ile {hi} karakter arasında olmalı (şu an {len(texts[key])})."
    if not texts["subject"].isprintable():
        errors["subject"] = "Konu tek satır olmalı."
    if errors:
        return jsonify(ok=False, error="Düzeltilmesi gereken alanlar var.", errors=errors), 400
    conn = get_connection()
    try:
        ticket = _ticket(conn, tid)
    finally:
        conn.close()
    if not ticket:
        return jsonify(ok=False, error="Mesaj bulunamadı."), 404
    address, blocked = _recipient(ticket)
    if blocked:
        return jsonify(ok=False, error=blocked), 400
    if not mailer.mail_enabled():
        return jsonify(ok=False, error="Mail ayarları yapılmamış; yanıt gönderilemez."), 503
    mail = {"ticket_id": tid, "to": address, "subject": _subject_prefix(tid) + texts["subject"], "body": texts["body"]}
    if "reply_sid" not in session:
        session["reply_sid"] = secrets.token_urlsafe(16)
    return jsonify(ok=True, code=_pending.put(mail, session["reply_sid"]),
                   to=mail["to"], subject=mail["subject"], body=mail["body"])


@bp.post("/tickets/<int:tid>/reply")
@screen("mesajlar")
def send_reply(tid):
    """Onaylanan yanıtı bir kez gönderir ve sonucu kaydeder. Hata olursa yeniden denemez."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or set(data) != {"code"} or request.args:
        return jsonify(ok=False, error="İstekte yalnızca onay kodu olabilir."), 400
    expired = (jsonify(ok=False, error="Bu onayın süresi doldu ya da daha önce kullanıldı. Yanıtı yeniden önizle."), 409)
    code, owner = data["code"], session.get("reply_sid")
    mail = _pending.get(code, owner)
    if not mail or mail["ticket_id"] != tid:
        return expired
    if not mailer.mail_enabled():
        return jsonify(ok=False, error="Mail ayarları yapılmamış; yanıt gönderilemez."), 503
    wait = mailer.wait_seconds(_reply_times, _reply_lock, REPLY_GAP, REPLY_MAX)
    if wait:
        return jsonify(ok=False, error=mailer.wait_message(wait)), 429
    if not _pending.get(code, owner, take=True):    # kod burada tükenir: aynı onay ikinci kez gönderemez
        return expired
    conn = get_connection()
    try:
        ticket = _ticket(conn, tid)
        if not ticket or _recipient(ticket)[0] != mail["to"]:
            return jsonify(ok=False, error="Mesaj kaydı değişti. Yanıtı yeniden önizle."), 409
        with conn:
            reply_id = conn.execute(
                "INSERT INTO ticket_replies (ticket_id, subject, body, sender_role) VALUES (?, ?, ?, ?)",
                (tid, mail["subject"], mail["body"], effective_role())).lastrowid
        sent = mailer.send_reply(mail["to"], mail["subject"], mail["body"])
        with conn:
            conn.execute("UPDATE ticket_replies SET result = ? WHERE reply_id = ?",
                         ("gonderildi" if sent else "gonderilemedi", reply_id))
            if sent:
                conn.execute("UPDATE tickets SET status = 'islemde' WHERE ticket_id = ? AND status = 'acik'", (tid,))
    finally:
        conn.close()
    if not sent:
        return jsonify(ok=False, error="Yanıt gönderilemedi. Mail ayarlarını ve interneti kontrol et."), 502
    return jsonify(ok=True, message="Yanıt gönderildi.")
