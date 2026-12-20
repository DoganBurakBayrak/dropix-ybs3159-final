"""CRM Segmentler: RFM tabanlı segment kartları ve aylık kohort (tekrar gelme) tablosu."""
from datetime import date

from flask import jsonify, request

from backend.api.admin import bp, screen
from backend.db import get_connection
from backend.services.segments import ACTIONS, CHURN, RULES, SEGMENTS, customer_metrics

COHORT_MONTHS = 11      # Ay 1 … Ay 11 (Ay 0 her kohortta %100 olduğu için gösterilmez)
MONTHS = ("Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara")


def _avg(values):
    values = [v for v in values if v is not None]
    return round(sum(values) / len(values), 1) if values else None


@bp.get("/segments")
@screen("segmentler")
def segments():
    conn = get_connection()
    try:
        metrics = customer_metrics(conn)
    finally:
        conn.close()
    total = len(metrics)
    cards = []
    for key, label in SEGMENTS.items():
        group = [m for m in metrics if m["segment"] == key]
        cards.append({
            "key": key, "label": label, "rule": RULES[key], "action": ACTIONS[key],
            "count": len(group), "share": round(100 * len(group) / total, 1) if total else 0,
            "avg_monetary_kurus": round(sum(m["monetary_kurus"] for m in group) / len(group)) if group else None,
            "avg_recency_days": _avg([m["recency_days"] for m in group]),
            "avg_r": _avg([m["r_score"] for m in group]), "avg_f": _avg([m["f_score"] for m in group]),
            "avg_m": _avg([m["m_score"] for m in group]),
            "churn": key in CHURN,
        })
    # Toplam pay müşteri sayılarından hesaplanır, sonra yuvarlanır (yuvarlanmış yüzdeler toplanmaz)
    churn_count = sum(c["count"] for c in cards if c["churn"])
    return jsonify(ok=True, total=total, segments=cards,
                   churn_share=round(100 * churn_count / total, 1) if total else 0)


def _month_index(iso):
    return int(iso[:4]) * 12 + int(iso[5:7]) - 1


@bp.get("/cohorts")
@screen("segmentler")
def cohorts():
    """Kohort = ilk teslim edilen siparişin ayı. Hücre: kohorttan o ay (ilk aydan k ay sonra) en az bir
    teslim edilen siparişi olan müşterilerin oranı. Henüz gelmemiş aylar boş, içinde bulunulan ay eksik dönem."""
    show_all = request.args.get("all") == "1"
    today = date.today()
    now_idx = today.year * 12 + today.month - 1
    conn = get_connection()
    try:
        rows = conn.execute("""
            SELECT o.customer_id, substr(o.order_date, 1, 7) AS m, f.first_m
              FROM orders o
              JOIN (SELECT customer_id, substr(MIN(order_date), 1, 7) AS first_m FROM orders
                     WHERE order_status = 'teslim_edildi' GROUP BY customer_id) f USING (customer_id)
             WHERE o.order_status = 'teslim_edildi'
             GROUP BY o.customer_id, m""").fetchall()
    finally:
        conn.close()
    members, active = {}, {}
    for r in rows:
        c = _month_index(r["first_m"] + "-01")
        members.setdefault(c, set()).add(r["customer_id"])
        k = _month_index(r["m"] + "-01") - c
        if 1 <= k <= COHORT_MONTHS:
            active.setdefault((c, k), set()).add(r["customer_id"])
    keys = sorted(members, reverse=True)
    available = len(keys)
    keys = keys if show_all else keys[:12]
    out = []
    for c in keys:
        size = len(members[c])
        cells = []
        for k in range(1, COHORT_MONTHS + 1):
            if c + k > now_idx:
                cells.append(None)                   # bu ay henüz gelmedi
            else:
                cells.append({"pct": round(100 * len(active.get((c, k), ())) / size, 1),
                              "count": len(active.get((c, k), ())), "partial": c + k == now_idx})
        out.append({"label": f"{MONTHS[c % 12]} {c // 12}", "month": f"{c // 12}-{c % 12 + 1:02d}",
                    "size": size, "cells": cells})
    # Özet: verisi tam olan (eksik dönem olmayan) hücrelerin kohort büyüklüğüyle ağırlıklı ortalaması;
    # yuvarlanmış yüzdeler yerine müşteri sayılarından hesaplanır, sonra yuvarlanır
    summary = []
    for k in range(COHORT_MONTHS):
        full = [(r["size"], r["cells"][k]) for r in out if r["cells"][k] and not r["cells"][k]["partial"]]
        n = sum(s for s, _ in full)
        summary.append(round(100 * sum(cell["count"] for _, cell in full) / n, 1) if n else None)
    return jsonify(ok=True, cohorts=out, months=COHORT_MONTHS, available=available, show_all=show_all,
                   average=summary)
