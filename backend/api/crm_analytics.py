"""CRM Analiz: dönem KPI'ları, teslim süresi dağılımı, ciro çizgisi, müşteri tipine göre ürün karması.

Geçerli sipariş = teslim edilmiş sipariş; tarih olarak sipariş tarihi esas alınır (kpi-tanimlari.md).
"""
from collections import defaultdict
from datetime import date, datetime, timedelta

from flask import jsonify, request

from backend.api.admin import LINE_TOTAL, bp, screen
from backend.db import get_connection

MAX_DAYS = 731
WEEKLY_UP_TO = 92        # 3 aya kadar haftalık, daha uzunsa aylık ciro
DELIVERY_BUCKETS = ("0–2 saat", "2–4 saat", "4–6 saat", "6+ saat (aynı gün akşam)", "Ertesi gün", "2+ gün")
CATEGORIES = {"tekstil": "Tekstil", "kagit_baski": "Kâğıt baskı", "hediyelik": "Hediyelik", "hizmet": "Hizmet"}
TYPES = {"ogrenci": "Öğrenci", "kulup": "Kulüp", "esnaf": "Esnaf", "bireysel": "Diğer"}
MONTHS = ("Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara")


def next_business_day(d):
    d += timedelta(days=1)
    return d + timedelta(days=1) if d.weekday() == 6 else d


def period_kpis(conn, start, end):
    s, e = start.isoformat(), end.isoformat()
    net, orders = conn.execute(f"""
        SELECT COALESCE(SUM({LINE_TOTAL}), 0), COUNT(DISTINCT o.order_id)
          FROM orders o JOIN order_items i USING (order_id)
         WHERE o.order_status = 'teslim_edildi' AND date(o.order_date) BETWEEN ? AND ?""", (s, e)).fetchone()
    new = conn.execute("""
        SELECT COUNT(*) FROM (SELECT customer_id, MIN(date(order_date)) AS first FROM orders
                               WHERE order_status = 'teslim_edildi' GROUP BY customer_id)
         WHERE first BETWEEN ? AND ?""", (s, e)).fetchone()[0]
    buyers, repeat = conn.execute("""
        SELECT COUNT(*), COALESCE(SUM(n >= 2), 0) FROM (
            SELECT COUNT(*) AS n FROM orders
             WHERE order_status = 'teslim_edildi' AND date(order_date) BETWEEN ? AND ? GROUP BY customer_id)""",
                                  (s, e)).fetchone()
    return {"net_kurus": net, "orders": orders, "aov_kurus": round(net / orders) if orders else None,
            "new_customers": new, "repeat_rate": round(100 * repeat / buyers, 1) if buyers else None,
            "buyers": buyers}


def delivery(conn, start, end):
    """Yalnızca 16:00'dan önce gelen teslim edilmiş siparişler: aynı gün sözü bu siparişlere verilir.

    Dilimler birbirini dışlar: önce teslim günü (aynı gün / sonraki iş günü / daha sonra), aynı gün
    teslimlerde yalnızca geçen süre: 0–2, 2–4, 4–6 saat ve 6 saatten uzun ("aynı gün akşam").
    """
    rows = conn.execute("""
        SELECT order_date, delivered_at FROM orders
         WHERE order_status = 'teslim_edildi' AND date(order_date) BETWEEN ? AND ?""",
                        (start.isoformat(), end.isoformat())).fetchall()
    counts = [0] * len(DELIVERY_BUCKETS)
    after16 = 0
    for r in rows:
        o, d = datetime.fromisoformat(r["order_date"]), datetime.fromisoformat(r["delivered_at"])
        if o.hour >= 16:
            after16 += 1
            continue
        hours = (d - o).total_seconds() / 3600
        if d.date() == o.date():
            i = 0 if hours < 2 else 1 if hours < 4 else 2 if hours < 6 else 3
        else:
            i = 4 if d.date() <= next_business_day(o.date()) else 5
        counts[i] += 1
    before16 = sum(counts)
    same_day = sum(counts[:4])
    return {"labels": DELIVERY_BUCKETS, "counts": counts, "total": before16, "before16": before16,
            "after16": after16, "same_day_rate": round(100 * same_day / before16, 1) if before16 else None,
            "missed": before16 - same_day}


def revenue(conn, start, end):
    daily = {r[0]: (r[1], r[2]) for r in conn.execute(f"""
        SELECT date(o.order_date), SUM({LINE_TOTAL}), COUNT(DISTINCT o.order_id)
          FROM orders o JOIN order_items i USING (order_id)
         WHERE o.order_status = 'teslim_edildi' AND date(o.order_date) BETWEEN ? AND ?
         GROUP BY 1""", (start.isoformat(), end.isoformat()))}
    weekly = (end - start).days + 1 <= WEEKLY_UP_TO
    buckets, d = [], start
    while d <= end:
        if weekly:
            full_start = d - timedelta(days=d.weekday())                   # pazartesi
            full_end = d + timedelta(days=6 - d.weekday())                 # pazar
            label = f"{d.day} {MONTHS[d.month - 1]}"
        else:
            full_start = d.replace(day=1)
            full_end = date(d.year + d.month // 12, d.month % 12 + 1, 1) - timedelta(days=1)
            label = f"{MONTHS[d.month - 1]} {d.year % 100:02d}"
        b_end = min(full_end, end)
        net = orders = 0
        x = d
        while x <= b_end:
            n, c = daily.get(x.isoformat(), (0, 0))
            net, orders, x = net + n, orders + c, x + timedelta(days=1)
        # Eksik dönem: aralık ayı/haftayı tam kapsamıyor (ör. ayın 17'si); çizgide düşüş gibi görünmesin
        buckets.append({"label": label, "start": d.isoformat(), "end": b_end.isoformat(),
                        "net_kurus": net, "orders": orders, "partial": d > full_start or b_end < full_end})
        d = b_end + timedelta(days=1)
    return {"granularity": "hafta" if weekly else "ay", "buckets": buckets}


def product_mix(conn, start, end):
    net = defaultdict(int)
    for t, cat, n in conn.execute(f"""
        SELECT c.customer_type, p.category, SUM({LINE_TOTAL})
          FROM orders o JOIN order_items i USING (order_id) JOIN products p USING (product_id)
          JOIN customers c ON c.customer_id = o.customer_id
         WHERE o.order_status = 'teslim_edildi' AND date(o.order_date) BETWEEN ? AND ?
         GROUP BY 1, 2""", (start.isoformat(), end.isoformat())):
        net[(t, cat)] = n
    return {"types": TYPES, "categories": CATEGORIES,
            "rows": [{"type": t, "total_kurus": sum(net[(t, c)] for c in CATEGORIES),
                      "by_category": {c: net[(t, c)] for c in CATEGORIES}} for t in TYPES]}


def _year_ago(d):
    try:
        return d.replace(year=d.year - 1)
    except ValueError:                      # 29 Şubat
        return d.replace(year=d.year - 1, day=28)


@bp.get("/analytics")
@screen("analiz")
def analytics():
    today = date.today()
    try:
        start = date.fromisoformat(request.args.get("from", ""))
        end = date.fromisoformat(request.args.get("to", ""))
    except ValueError:
        return jsonify(ok=False, error="Başlangıç ve bitiş tarihini seç."), 400
    end = min(end, today)
    if start > end:
        return jsonify(ok=False, error="Başlangıç, bitişten sonra olamaz."), 400
    if (end - start).days + 1 > MAX_DAYS:
        return jsonify(ok=False, error="En fazla iki yıllık bir aralık seçebilirsin."), 400
    last_year = request.args.get("compare") == "gecen_yil"
    if last_year:
        # "Bu yıl": geçen yılın aynı tarihleri; 29 Şubat geçen yılda yoksa 28 Şubat
        prev_start, prev_end = _year_ago(start), _year_ago(end)
    else:
        # Diğer aralıklar: aynı uzunlukta, hemen önceki dönem
        length = end - start + timedelta(days=1)
        prev_end = start - timedelta(days=1)
        prev_start = prev_end - length + timedelta(days=1)
    conn = get_connection()
    try:
        return jsonify(ok=True, start=start.isoformat(), end=end.isoformat(),
                       previous={"start": prev_start.isoformat(), "end": prev_end.isoformat(), "last_year": last_year,
                                 **period_kpis(conn, prev_start, prev_end)},
                       kpis=period_kpis(conn, start, end), delivery=delivery(conn, start, end),
                       revenue=revenue(conn, start, end), mix=product_mix(conn, start, end))
    finally:
        conn.close()
