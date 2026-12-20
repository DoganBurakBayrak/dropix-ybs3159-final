"""CRM API'si (/api/admin). Giriş dışındaki her uç nokta yönetici oturumu ister."""
import time
from datetime import date, timedelta
from functools import wraps

from flask import Blueprint, jsonify, request, session
from werkzeug.security import check_password_hash

from backend.db import get_connection

bp = Blueprint("admin", __name__, url_prefix="/api/admin")

MAX_FAILS, LOCK_SECONDS = 5, 5 * 60
_fails = {}  # ip → (yanlış deneme sayısı, kilit bitiş zamanı)

# Rol → görebildiği ekranlar (menü sırası). Her API uç noktası bir ekrana bağlıdır.
SCREENS = ("bugun", "analiz", "musteriler", "segmentler", "mesajlar", "kampanyalar")
ROLES = {
    "yonetici": ("Stüdyo yöneticisi", SCREENS),
    "uretim": ("Üretim sorumlusu", ("bugun",)),
    "pazarlama": ("Pazarlama sorumlusu", ("analiz", "segmentler", "kampanyalar")),
    "destek": ("Müşteri hizmetleri", ("musteriler", "mesajlar")),
}

STATUSES = ("beklemede", "onaylandi", "hazir", "teslim_edildi", "iptal")
OPEN_STATUSES = ("beklemede", "onaylandi", "hazir")
# Kalem tutarı (kuruş): ücretsiz yeniden basım gelir sayılmaz
LINE_TOTAL = "CASE WHEN i.is_free_reprint = 1 THEN 0 ELSE i.quantity * i.unit_price_at_sale_kurus - i.discount_kurus END"


def is_logged_in():
    return "admin_id" in session


def effective_role():
    """Yönetici "rol olarak görüntüle" seçtiyse o rol, değilse hesabın kendi rolü."""
    role = session.get("admin_role")
    if role == "yonetici" and session.get("view_as") in ROLES:
        return session["view_as"]
    return role


def screen(name):
    """Uç noktayı bir ekrana bağlar; rolün o ekranı yoksa 403."""
    def deco(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if name not in ROLES.get(effective_role(), ("", ()))[1]:
                return jsonify(ok=False, error="Bu işlem için yetkin yok."), 403
            return view(*args, **kwargs)
        return wrapper
    return deco


@bp.before_request
def require_admin():
    if request.endpoint in ("admin.login", "admin.me"):
        return None
    if not is_logged_in():
        return jsonify(ok=False, error="Bu işlem için giriş yapmalısın."), 401
    # Durum değiştiren isteklerde yalnızca JSON kabul edilir (başka sitenin formu gönderemez)
    if request.method in ("POST", "PATCH", "PUT", "DELETE") and not request.is_json:
        return jsonify(ok=False, error="İstek JSON olmalı."), 415
    return None


# ---------- Giriş / çıkış ----------
@bp.post("/login")
def login():
    ip = request.remote_addr or "?"
    fails, locked_until = _fails.get(ip, (0, 0))
    if locked_until > time.time():
        wait = int(locked_until - time.time()) // 60 + 1
        return jsonify(ok=False, error=f"Çok fazla hatalı deneme. {wait} dakika sonra tekrar dene."), 429

    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    conn = get_connection()
    try:
        row = conn.execute("SELECT admin_id, email, password_hash, role FROM admin_users WHERE email = ?",
                           (email,)).fetchone()
    finally:
        conn.close()

    if not row or not check_password_hash(row["password_hash"], password):
        fails += 1
        _fails[ip] = (fails, time.time() + LOCK_SECONDS if fails >= MAX_FAILS else 0)
        return jsonify(ok=False, error="E-posta ya da şifre hatalı."), 401

    _fails.pop(ip, None)
    session.clear()
    session.permanent = True
    session["admin_id"] = row["admin_id"]
    session["admin_email"] = row["email"]
    session["admin_role"] = row["role"]
    return jsonify(ok=True)


@bp.post("/logout")
def logout():
    session.clear()
    return jsonify(ok=True)


@bp.get("/me")
def me():
    if not is_logged_in():
        return jsonify(ok=False), 401
    role, eff = session["admin_role"], effective_role()
    return jsonify(
        ok=True, email=session["admin_email"], role=role, role_label=ROLES.get(role, (role,))[0],
        view_as=eff if eff != role else None, view_as_label=ROLES.get(eff, (eff,))[0],
        screens=list(ROLES.get(eff, ("", ()))[1]),
        roles=[{"value": k, "label": v[0]} for k, v in ROLES.items()] if role == "yonetici" else [],
    )


@bp.post("/view-as")
def view_as():
    """Yalnızca yönetici: menüyü ve yetkileri seçilen rolün gördüğü hale getirir."""
    if session.get("admin_role") != "yonetici":
        return jsonify(ok=False, error="Bu işlem için yetkin yok."), 403
    role = (request.get_json(silent=True) or {}).get("role")
    if role not in ROLES:
        return jsonify(ok=False, error="Geçersiz rol."), 400
    if role == "yonetici":
        session.pop("view_as", None)
    else:
        session["view_as"] = role
    return jsonify(ok=True)


# ---------- Bugün ekranı ----------
def _today_kpis(conn, today):
    t = today.isoformat()
    week_start = (today - timedelta(days=today.weekday())).isoformat()
    month_ago = (today - timedelta(days=29)).isoformat()
    q = lambda sql, *a: conn.execute(sql, a).fetchone()[0]

    same_day_total = q("""SELECT COUNT(*) FROM orders
                           WHERE order_status = 'teslim_edildi' AND date(order_date) BETWEEN ? AND ?
                             AND CAST(strftime('%H', order_date) AS INTEGER) < 16""", month_ago, t)
    same_day_ok = q("""SELECT COUNT(*) FROM orders
                        WHERE order_status = 'teslim_edildi' AND date(order_date) BETWEEN ? AND ?
                          AND CAST(strftime('%H', order_date) AS INTEGER) < 16
                          AND date(delivered_at) = date(order_date)""", month_ago, t)
    return {
        "today_orders": q("SELECT COUNT(*) FROM orders WHERE date(order_date) = ? AND order_status <> 'iptal'", t),
        "today_revenue_kurus": q(f"""SELECT COALESCE(SUM({LINE_TOTAL}), 0)
                                      FROM order_items i JOIN orders o USING (order_id)
                                     WHERE o.order_status = 'teslim_edildi' AND date(o.delivered_at) = ?""", t),
        "pending": q("SELECT COUNT(*) FROM orders WHERE order_status IN ('beklemede', 'onaylandi', 'hazir')"),
        "pending_due": q("""SELECT COUNT(*) FROM orders
                             WHERE order_status IN ('beklemede', 'onaylandi', 'hazir') AND due_date <= ?""", t),
        "pending_today": q("""SELECT COUNT(*) FROM orders
                               WHERE order_status IN ('beklemede', 'onaylandi', 'hazir') AND due_date = ?""", t),
        "pending_overdue": q("""SELECT COUNT(*) FROM orders
                                 WHERE order_status IN ('beklemede', 'onaylandi', 'hazir') AND due_date < ?""", t),
        "same_day_rate": round(100 * same_day_ok / same_day_total, 1) if same_day_total else None,
        "same_day_base": same_day_total,
        "new_customers_week": q("SELECT COUNT(*) FROM customers WHERE date(created_at) BETWEEN ? AND ?",
                                week_start, t),
        "open_tickets": q("SELECT COUNT(*) FROM tickets WHERE status IN ('acik', 'islemde')"),
    }


def _board(conn, today, source):
    where = "(o.order_status IN ('beklemede', 'onaylandi', 'hazir') OR date(o.delivered_at) = ?)"
    args = [today.isoformat()]
    if source in ("real", "synthetic"):
        where += " AND o.is_synthetic = ?"
        args.append(1 if source == "synthetic" else 0)
    rows = conn.execute(f"""
        SELECT o.order_id, o.order_status, o.order_date, o.due_date, o.appointment_time, o.design_note,
               o.delivered_at, o.is_synthetic, o.sales_channel, c.customer_id, c.display_name,
               (SELECT group_concat(p.product_name || ' × ' || i.quantity, ', ')
                  FROM order_items i JOIN products p USING (product_id) WHERE i.order_id = o.order_id) AS items,
               (SELECT COALESCE(SUM({LINE_TOTAL}), 0) FROM order_items i WHERE i.order_id = o.order_id) AS total_kurus
          FROM orders o JOIN customers c USING (customer_id)
         WHERE {where}
         ORDER BY o.due_date, COALESCE(o.appointment_time, '99'), o.order_date""", args).fetchall()
    return [dict(r) for r in rows]


@bp.get("/today")
@screen("bugun")
def today_view():
    today = date.today()
    source = request.args.get("source", "all")
    conn = get_connection()
    try:
        return jsonify(ok=True, today=today.isoformat(), kpis=_today_kpis(conn, today),
                       board=_board(conn, today, source))
    finally:
        conn.close()


@bp.patch("/orders/<int:order_id>/status")
@screen("bugun")
def change_status(order_id):
    new = (request.get_json(silent=True) or {}).get("status")
    if new not in STATUSES:
        return jsonify(ok=False, error="Geçersiz durum."), 400
    conn = get_connection()
    try:
        row = conn.execute("SELECT order_status FROM orders WHERE order_id = ?", (order_id,)).fetchone()
        if not row:
            return jsonify(ok=False, error="Sipariş bulunamadı."), 404
        if row["order_status"] == "iptal":
            return jsonify(ok=False, error="İptal edilen sipariş değiştirilemez."), 409
        if row["order_status"] == new:
            return jsonify(ok=True, status=new)
        with conn:
            # Teslim edilince teslim anı otomatik yazılır; başka duruma çekilince silinir
            conn.execute("""
                UPDATE orders
                   SET order_status = ?,
                       delivered_at = CASE WHEN ? = 'teslim_edildi'
                                           THEN MAX(datetime('now', 'localtime'), order_date) END
                 WHERE order_id = ?""", (new, new, order_id))
        updated = conn.execute("SELECT order_status, delivered_at FROM orders WHERE order_id = ?",
                               (order_id,)).fetchone()
    finally:
        conn.close()
    return jsonify(ok=True, status=updated["order_status"], delivered_at=updated["delivered_at"])
