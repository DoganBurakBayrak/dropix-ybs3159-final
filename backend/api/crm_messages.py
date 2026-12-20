"""CRM gelen mesajlar: iletişim formu, mağaza ve asistan talepleri; sorumlu, durum ve öncelik değişikliği."""
from flask import jsonify, request

from backend.api.admin import bp, screen
from backend.db import get_connection

STATUSES = {"acik": "Açık", "islemde": "İşlemde", "cozuldu": "Çözüldü"}
CATEGORIES = {"soru": "Soru", "teklif": "Teklif", "sikayet": "Şikâyet", "baski_hatasi": "Baskı hatası"}
SOURCES = {"iletisim_formu": "İletişim formu", "magaza": "Mağaza", "asistan": "Asistan"}
PRIORITIES = {"yuksek": "Yüksek", "normal": "Normal", "dusuk": "Düşük"}
TEAM = ("Tasarım", "Tezgâh", "Yönetici")       # mesajın atanabileceği stüdyo ekipleri
PAGE_SIZE = 25
# Müşteriye bağlanmamış mesaj (t.customer_id boş) okuma anında gönderen e-postasıyla eşleştirilir:
# aynı e-postalı en eski müşteri. Veritabanına yazılmaz; mesaj müşteri kaydından önce geldiyse de bağlanır.
EMAIL_MATCH = """(SELECT cu.customer_id FROM customers cu
                   WHERE t.sender_email IS NOT NULL AND lower(trim(cu.email)) = lower(trim(t.sender_email))
                   ORDER BY cu.created_at, cu.customer_id LIMIT 1)"""
TICKET_CUSTOMER_JOIN = f"LEFT JOIN customers c ON c.customer_id = COALESCE(t.customer_id, {EMAIL_MATCH})"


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
            where.append(f"t.{key} = ?")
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
            SELECT t.ticket_id, c.customer_id, t.related_order_id, t.source, t.sender_name, t.sender_email,
                   t.subject, t.message, t.category, t.priority, t.status, t.assigned_to, t.created_at,
                   t.resolved_at, t.is_synthetic, c.display_name AS customer_name
              FROM tickets t {TICKET_CUSTOMER_JOIN}
             WHERE {sql_where} ORDER BY {order}, t.ticket_id LIMIT ? OFFSET ?""",
                            args + [PAGE_SIZE, (page - 1) * PAGE_SIZE]).fetchall()
    finally:
        conn.close()
    return jsonify(ok=True, total=total, page=page, page_size=PAGE_SIZE,
                   counts={"acik": counts.get("acik", 0) + counts.get("islemde", 0),
                           "cozuldu": counts.get("cozuldu", 0), "tumu": sum(counts.values())},
                   tickets=[dict(r) for r in rows],
                   meta={"statuses": STATUSES, "categories": CATEGORIES, "sources": SOURCES,
                         "priorities": PRIORITIES, "team": TEAM})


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
