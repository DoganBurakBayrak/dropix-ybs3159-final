"""Müşteri metrikleri (R, F, M) ve kurala dayalı segmentler.

Geçerli sipariş = teslim edilmiş sipariş. Tanımlar docs/kpi-tanimlari.md ile aynıdır.
Kurallar sırayla denenir; müşteri ilk uyan segmente girer.
"""
from datetime import date

LINE_TOTAL = ("CASE WHEN i.is_free_reprint = 1 THEN 0 "
              "ELSE i.quantity * i.unit_price_at_sale_kurus - i.discount_kurus END")

SEGMENTS = {
    "yok": "Henüz sipariş yok",
    "uykuda": "Uykuda",
    "soguyan": "Soğuyan",
    "kaybolmak_uzere": "Kaybolmak Üzere",
    "yeni": "Yeni Gelenler",
    "sadik_kulup": "Sadık Kulüpler",
    "hediye": "Hediye Avcıları",
    "duzenli": "Düzenli Müşteriler",
    "tek_seferlik": "Tek Seferlik",
}


# Segment kartlarında (A5) gösterilecek aksiyon önerileri
ACTIONS = {
    "yok": "İlk siparişe yönelik tasarım seansı daveti gönder.",
    "uykuda": "Yılda bir kez, dönem başı ya da yılbaşı gibi büyük bir fırsatta hatırlat; sık mesaj atma.",
    "soguyan": "Son siparişine benzer yeni bir tasarım örneği ve sınırlı süreli küçük bir indirimle geri çağır.",
    "kaybolmak_uzere": "Kişisel bir mesajla son siparişini hatırlat, tekrar sipariş için hızlı teslim öner.",
    "yeni": "İlk teslimden sonra memnuniyetini sor, ikinci sipariş için bir öneri gönder.",
    "sadik_kulup": "Yeni dönem ve etkinlik takvimine göre toplu tişört teklifini erken gönder.",
    "hediye": "Sevgililer Günü, Anneler Günü ve yılbaşı öncesi kişiye özel hediye fikirleri gönder.",
    "duzenli": "Sık aldığı ürünle ilgili yeni tasarım örneklerini paylaş.",
    "tek_seferlik": "İlk siparişini tamamlayan bir ürün öner (ör. tişört alana sticker seti).",
}


def segment_of(m):
    """m: {'frequency', 'recency_days', 'first_days', 'customer_type', 'gift_share'}"""
    f, r = m["frequency"], m["recency_days"]
    if f == 0:
        return "yok"
    if r > 230:
        return "uykuda"
    if r > 120:
        return "soguyan"
    if r > 60 and f >= 2:
        return "kaybolmak_uzere"
    if m["first_days"] <= 30:
        return "yeni"
    if m["customer_type"] == "kulup" and f >= 3:
        return "sadik_kulup"
    if m["gift_share"] >= 0.5:
        return "hediye"
    if f >= 2:
        return "duzenli"
    return "tek_seferlik"


def customer_metrics(conn, today=None, customer_id=None):
    """Her müşteri için R, F, M ve segment. customer_id verilirse yalnızca o müşteri."""
    today = today or date.today()
    where = "WHERE c.customer_id = ?" if customer_id else ""
    args = (customer_id,) if customer_id else ()
    rows = conn.execute(f"""
        SELECT c.customer_id, c.display_name, c.email, c.phone, c.customer_type, c.acquisition_channel,
               c.status, c.created_at, c.is_synthetic,
               COUNT(DISTINCT o.order_id)                     AS frequency,
               COALESCE(SUM({LINE_TOTAL}), 0)                 AS monetary_kurus,
               COALESCE(SUM(CASE WHEN p.category = 'hediyelik' THEN {LINE_TOTAL} END), 0) AS gift_kurus,
               MAX(o.order_date)                              AS last_order,
               MIN(o.order_date)                              AS first_order
          FROM customers c
          LEFT JOIN orders o ON o.customer_id = c.customer_id AND o.order_status = 'teslim_edildi'
          LEFT JOIN order_items i ON i.order_id = o.order_id
          LEFT JOIN products p ON p.product_id = i.product_id
          {where}
         GROUP BY c.customer_id""", args).fetchall()
    result = []
    for r in rows:
        m = dict(r)
        m["recency_days"] = (today - date.fromisoformat(m["last_order"][:10])).days if m["last_order"] else None
        m["first_days"] = (today - date.fromisoformat(m["first_order"][:10])).days if m["first_order"] else None
        m["gift_share"] = m["gift_kurus"] / m["monetary_kurus"] if m["monetary_kurus"] else 0
        m["segment"] = segment_of(m)
        m["segment_label"] = SEGMENTS[m["segment"]]
        result.append(m)
    return result
