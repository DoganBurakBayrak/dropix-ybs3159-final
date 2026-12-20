"""REFRESH · veri kalitesi denetimi.

Kullanım: python database/check_data.py
Her kontrol PASS / FAIL ve ihlal sayısıyla yazdırılır; FAIL varsa çıkış kodu 1 olur.
run_checks() aynı sonuçları liste olarak döndürür (durum: PASS / FAIL / UYARI) (CRM Veri Kalitesi paneli için).
"""
import hashlib
import sqlite3
import sys
from datetime import date, timedelta
from pathlib import Path

for _s in (sys.stdout, sys.stderr): _s.reconfigure(encoding="utf-8", errors="replace") if hasattr(_s, "reconfigure") else None  # Windows konsolunda Türkçe karakter ve simgeler çökmesin

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend.db import get_connection  # noqa: E402
from backend.api.crm_campaigns import CAMPAIGN_METRICS_SQL  # noqa: E402

PK = {
    "customers": "customer_id", "products": "product_id", "orders": "order_id",
    "order_items": "order_item_id", "interactions": "interaction_id", "tickets": "ticket_id",
    "campaigns": "campaign_id", "campaign_events": "event_id", "consents": "consent_id",
    "admin_users": "admin_id",
}

# (no, ad, ihlal sayısını döndüren SQL)
SQL_CHECKS = [
    (2, "Eksik zorunlu alan", """
        SELECT (SELECT COUNT(*) FROM customers WHERE trim(display_name) = '')
             + (SELECT COUNT(*) FROM tickets WHERE trim(subject) = '' OR trim(message) = '')
             + (SELECT COUNT(*) FROM campaigns WHERE trim(campaign_name) = '')"""),
    (4, "Geçersiz tarih aralığı", """
        SELECT (SELECT COUNT(*) FROM tickets WHERE resolved_at < created_at)
             + (SELECT COUNT(*) FROM orders WHERE due_date < substr(order_date, 1, 10))
             + (SELECT COUNT(*) FROM campaigns WHERE end_date < start_date)"""),
    (5, "Kalemsiz ya da negatif toplamlı sipariş", """
        SELECT (SELECT COUNT(*) FROM orders o
                 WHERE NOT EXISTS (SELECT 1 FROM order_items i WHERE i.order_id = o.order_id))
             + (SELECT COUNT(*) FROM (SELECT order_id FROM order_items GROUP BY order_id
                 HAVING SUM(quantity * unit_price_at_sale_kurus - discount_kurus) < 0))"""),
    (6, "Negatif / sıfır adet, negatif fiyat, aşırı indirim", """
        SELECT COUNT(*) FROM order_items
         WHERE quantity <= 0 OR unit_price_at_sale_kurus < 0 OR discount_kurus < 0
            OR discount_kurus > quantity * unit_price_at_sale_kurus"""),
    (8, "Destek talebinin müşteri / sipariş bağlantısı", """
        SELECT COUNT(*) FROM tickets t
          LEFT JOIN customers c ON c.customer_id = t.customer_id
          LEFT JOIN orders o ON o.order_id = t.related_order_id
         WHERE (t.customer_id IS NOT NULL AND c.customer_id IS NULL)
            OR (t.related_order_id IS NOT NULL AND (o.order_id IS NULL OR o.customer_id IS NOT t.customer_id))"""),
    (9, "Kampanya olayı geçerli kampanya ve dönem içinde", """
        SELECT COUNT(*) FROM campaign_events e LEFT JOIN campaigns k USING (campaign_id)
         WHERE k.campaign_id IS NULL OR e.event_date < k.start_date OR e.event_date > k.end_date"""),
    (10, "Müşteri kaydı ilk siparişten sonra değil", """
        SELECT COUNT(*) FROM customers c
          JOIN (SELECT customer_id, MIN(order_date) AS first_order FROM orders GROUP BY customer_id) f
            USING (customer_id)
         WHERE c.created_at > f.first_order"""),
    (11, "Tekrarlanan sentetik müşteri adı", """
        SELECT COUNT(*) FROM (SELECT display_name FROM customers WHERE is_synthetic = 1
                               GROUP BY display_name HAVING COUNT(*) > 1)"""),
    (13, "Pazar günü ya da 10:00–20:00 dışı sentetik sipariş", """
        SELECT COUNT(*) FROM orders
         WHERE is_synthetic = 1 AND (strftime('%w', order_date) = '0'
            OR CAST(substr(order_date, 12, 2) AS INTEGER) NOT BETWEEN 10 AND 19)"""),
    (14, "Ürünün en az adedinin altında kalem", """
        SELECT COUNT(*) FROM order_items i JOIN products p USING (product_id)
         WHERE i.quantity < p.min_quantity"""),
    (15, "16:00 öncesi sentetik sipariş aynı gün teslim değil", """
        SELECT COUNT(*) FROM orders
         WHERE is_synthetic = 1 AND CAST(substr(order_date, 12, 2) AS INTEGER) < 16
           AND due_date <> substr(order_date, 1, 10)"""),
    (16, "Yeniden basımın baskı hatası talebi yok", """
        SELECT COUNT(DISTINCT i.order_id) FROM order_items i
         WHERE i.is_free_reprint = 1
           AND NOT EXISTS (SELECT 1 FROM tickets t
                            WHERE t.related_order_id = i.order_id AND t.category = 'baski_hatasi')"""),
    (17, "İzni olmayan müşteriye kampanya", """
        SELECT COUNT(*) FROM campaign_events e JOIN campaigns k USING (campaign_id)
         WHERE NOT EXISTS (SELECT 1 FROM consents s
                            WHERE s.customer_id = e.customer_id AND s.channel = k.channel
                              AND s.permission_status = 'verildi')"""),
    (18, "Sentetik müşteride e-posta / telefon", """
        SELECT COUNT(*) FROM customers
         WHERE is_synthetic = 1 AND (email IS NOT NULL OR phone IS NOT NULL)"""),
    (19, "Teslim zamanı tutarsız (teslimsiz sipariş dolu / teslim edilen boş / siparişten önce)", """
        SELECT COUNT(*) FROM orders
         WHERE (order_status = 'teslim_edildi') <> (delivered_at IS NOT NULL)
            OR delivered_at < order_date"""),
    (20, "Gelecek tarihli kayıt (denetimin çalıştığı andan sonra)", """
        SELECT (SELECT COUNT(*) FROM customers WHERE created_at > datetime('now', 'localtime'))
             + (SELECT COUNT(*) FROM orders WHERE order_date > datetime('now', 'localtime')
                                              OR delivered_at > datetime('now', 'localtime'))
             + (SELECT COUNT(*) FROM tickets WHERE created_at > datetime('now', 'localtime')
                                               OR resolved_at > datetime('now', 'localtime'))
             + (SELECT COUNT(*) FROM interactions WHERE interaction_date > datetime('now', 'localtime'))
             + (SELECT COUNT(*) FROM consents WHERE updated_at > datetime('now', 'localtime'))
             + (SELECT COUNT(*) FROM campaign_events WHERE event_date > date('now', 'localtime'))"""),
    # Referans gün: seed'in çalıştığı gün (son sentetik sipariş). Gecikmiş = teslim günü geçmiş, hâlâ açık.
    (21, "Gecikmiş sentetik sipariş bekleyen işin %5'i ya da fazlası", """
        WITH ref AS (SELECT MAX(substr(order_date, 1, 10)) AS d FROM orders WHERE is_synthetic = 1),
             open AS (SELECT due_date FROM orders
                       WHERE is_synthetic = 1 AND order_status IN ('beklemede', 'onaylandi', 'hazir'))
        SELECT CASE WHEN (SELECT COUNT(*) FROM open) > 0
                     AND 100 * (SELECT COUNT(*) FROM open, ref WHERE due_date < ref.d)
                         >= 5 * (SELECT COUNT(*) FROM open)
                    THEN 1 ELSE 0 END"""),
]


def check_campaign_crosscheck(conn):
    """26a: Kampanyalar ekranının sayıları (ortak sorgu) bağımsız bir sorguyla yeniden hesaplanır; farklı kampanya = ihlal."""
    crm = {r[0]: tuple(r[1:]) for r in conn.execute(
        f"SELECT campaign_id, sent, opened, converted FROM ({CAMPAIGN_METRICS_SQL})")}
    own = conn.execute("""
        SELECT k.campaign_id,
               (SELECT COUNT(DISTINCT e.customer_id) FROM campaign_events e
                 WHERE e.campaign_id = k.campaign_id AND e.event_type = 'gonderildi'),
               (SELECT COUNT(DISTINCT e.customer_id) FROM campaign_events e
                 WHERE e.campaign_id = k.campaign_id AND e.event_type = 'acildi'),
               (SELECT COUNT(DISTINCT e.customer_id) FROM campaign_events e
                 WHERE e.campaign_id = k.campaign_id AND e.event_type = 'siparise_dondu'
                   AND (k.channel <> 'eposta' OR EXISTS (
                        SELECT 1 FROM campaign_events a
                         WHERE a.campaign_id = e.campaign_id AND a.customer_id = e.customer_id
                           AND a.event_type = 'acildi')))
          FROM campaigns k""").fetchall()
    return sum(1 for r in own if crm.get(r[0]) != tuple(r[1:]))


def check_conversion_events(conn):
    """26b: "siparise_dondu" olayı olan alıcının kampanya döneminde (başlangıç ve bitiş günü dahil)
    iptal edilmemiş en az bir siparişi olmalı; seed olayı aynı kuralla yazar. [(kampanya, müşteri), ...] döndürür."""
    return conn.execute("""
        SELECT DISTINCT e.campaign_id, e.customer_id
          FROM campaign_events e JOIN campaigns k USING (campaign_id)
         WHERE e.event_type = 'siparise_dondu'
           AND NOT EXISTS (SELECT 1 FROM orders o
                            WHERE o.customer_id = e.customer_id AND o.order_status <> 'iptal'
                              AND date(o.order_date) BETWEEN k.start_date AND k.end_date)
         ORDER BY e.campaign_id, e.customer_id""").fetchall()


def check_pk(conn):
    total = 0
    for table, pk in PK.items():
        total += conn.execute(f"SELECT COUNT(*) - COUNT(DISTINCT {pk}) FROM {table}").fetchone()[0]
    return total


def check_fk(conn):
    return len(conn.execute("PRAGMA foreign_key_check").fetchall())


def check_revenue_rule(conn):
    """KPI sorgusuyla hesaplanan net satış, satır satır elle toplanana eşit mi?"""
    kpi = conn.execute("""
        SELECT COALESCE(SUM(i.quantity * i.unit_price_at_sale_kurus - i.discount_kurus), 0)
          FROM order_items i JOIN orders o USING (order_id)
         WHERE o.order_status = 'teslim_edildi' AND i.is_free_reprint = 0""").fetchone()[0]
    manual = 0
    for status, qty, price, disc, reprint in conn.execute("""
            SELECT o.order_status, i.quantity, i.unit_price_at_sale_kurus, i.discount_kurus, i.is_free_reprint
              FROM order_items i JOIN orders o USING (order_id)"""):
        if status == "teslim_edildi" and not reprint:
            manual += qty * price - disc
    return 0 if kpi == manual else 1


def _fingerprint(conn):
    rows = conn.execute("""
        SELECT o.order_date, o.order_status, o.sales_channel, i.product_id, i.quantity, i.discount_kurus
          FROM orders o JOIN order_items i USING (order_id)
         WHERE o.is_synthetic = 1 ORDER BY o.order_date, i.product_id, i.quantity""").fetchall()
    extra = [conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
             for t in ("customers", "tickets", "campaign_events", "consents", "interactions")]
    return hashlib.sha256(repr((rows, extra)).encode()).hexdigest()


def check_reproducible(conn):
    """Veritabanının bellekteki iki kopyasında üreticiyi çalıştırıp sonuçları karşılaştırır."""
    from database.seed.seed import DEFAULT_END, generate, reset_synthetic
    last = conn.execute("SELECT MAX(substr(order_date, 1, 10)) FROM orders WHERE is_synthetic = 1").fetchone()[0]
    end = date.fromisoformat(last) if last else DEFAULT_END
    prints = []
    for _ in range(2):
        mem = sqlite3.connect(":memory:")
        conn.backup(mem)
        mem.execute("PRAGMA foreign_keys = ON")
        reset_synthetic(mem)
        generate(mem, end)
        prints.append(_fingerprint(mem))
        mem.close()
    return 0 if prints[0] == prints[1] else 1


def profile_targets(conn):
    """Sentetik verinin anlattığı hikâye tutarlı mı (İstem 13-R3)? [(no, ad, ihlal), ...]

    Referans gün: son sentetik sipariş günü (seed'in çalıştığı gün). "Son 12 ay" = son 365 gün,
    önceki dönem = ondan önceki 365 gün; Analiz ekranındaki "Son 12 ay" ile aynı pencere.
    """
    from collections import Counter

    from backend.services.segments import CHURN, customer_metrics
    last = conn.execute("SELECT MAX(substr(order_date, 1, 10)) FROM orders WHERE is_synthetic = 1").fetchone()[0]
    if not last:
        return []
    ref = date.fromisoformat(last)
    cur = (ref - timedelta(days=364), ref)
    prev = (cur[0] - timedelta(days=365), cur[0] - timedelta(days=1))
    line = ("CASE WHEN i.is_free_reprint = 1 THEN 0 "
            "ELSE i.quantity * i.unit_price_at_sale_kurus - i.discount_kurus END")

    def net(w):
        return conn.execute(f"""SELECT COALESCE(SUM({line}), 0) FROM orders o JOIN order_items i USING (order_id)
                                 WHERE o.order_status = 'teslim_edildi' AND date(o.order_date) BETWEEN ? AND ?""",
                            (w[0].isoformat(), w[1].isoformat())).fetchone()[0]

    def new(w):
        return conn.execute("""SELECT COUNT(*) FROM (SELECT MIN(date(order_date)) AS f FROM orders
                                WHERE order_status = 'teslim_edildi' GROUP BY customer_id) WHERE f BETWEEN ? AND ?""",
                            (w[0].isoformat(), w[1].isoformat())).fetchone()[0]

    n_cur, n_prev, c_cur, c_prev = net(cur), net(prev), new(cur), new(prev)
    growth = 100 * (n_cur / n_prev - 1) if n_prev else float("inf")
    new_diff = 100 * abs(c_cur - c_prev) / max(c_prev, 1)
    seg = Counter(m["segment"] for m in customer_metrics(conn, today=ref))
    total = sum(seg.values())
    churn = 100 * sum(seg[k] for k in CHURN) / total
    top_key, top_n = seg.most_common(1)[0]
    top = 100 * top_n / total
    f = lambda x: f"{x:.1f}".replace(".", ",")
    return [
        (22, f"Son 12 ayda ciro büyümesi %30–40 (ölçülen %{f(growth)})", 0 if 30 <= growth <= 40 else 1),
        (23, f"Yeni müşteri farkı iki dönemde en fazla %15 ({c_prev} → {c_cur}, fark %{f(new_diff)})",
         0 if new_diff <= 15 else 1),
        (24, f"Uykuda + Soğuyan + Kaybolmak Üzere en fazla %40 (ölçülen %{f(churn)})", 0 if churn <= 40 else 1),
        (25, f"Hiçbir segment %25'ten büyük değil (en büyük: {top_key} %{f(top)})", 0 if top <= 25 else 1),
    ]


TARGET_NOS = (22, 23, 24, 25)   # gerçekçilik hedefleri: tutmazsa yalnızca UYARI, toplam sonucu bozmaz


def run_checks(conn=None):
    """[(no, ad, ihlal_sayısı, durum), ...] döndürür.

    Mantık kontrolleri (1–21, 26a, 26b) ihlalde FAIL verir. Gerçekçilik hedefleri (22–25) seed'in çalıştığı güne
    bağlıdır (ör. Ocak sınav döneminde kayıp segmentler büyür), bu yüzden tutmadığında yalnızca UYARI verir.
    """
    own = conn is None
    conn = conn or get_connection()
    try:
        results = [(1, "Birincil anahtar benzersizliği", check_pk(conn)),
                   (3, "Yabancı anahtar tutarlılığı", check_fk(conn)),
                   (7, "İptal ve yeniden basım satışa girmiyor", check_revenue_rule(conn)),
                   (12, "Aynı seed ile yeniden üretilebilirlik", check_reproducible(conn)),
                   ("26a", "Kampanya sayıları bağımsız hesapla aynı değil", check_campaign_crosscheck(conn))]
        bad = check_conversion_events(conn)
        examples = ", ".join(f"kampanya {k} · müşteri {c}" for k, c in bad[:3])
        results.append(("26b", "Siparişe dönüş olayı var ama kampanya döneminde iptal edilmemiş sipariş yok"
                        + (f" (örnek: {examples})" if bad else ""), len(bad)))
        results += [(no, name, conn.execute(sql).fetchone()[0]) for no, name, sql in SQL_CHECKS]
        results += profile_targets(conn)
        return [(no, name, n, "PASS" if n == 0 else "UYARI" if no in TARGET_NOS else "FAIL")
                for no, name, n in sorted(results, key=lambda r: (int(str(r[0]).rstrip("ab")), str(r[0])))]
    finally:
        if own:
            conn.close()


def print_profiles(conn):
    print("\n--- Veri profilleri ---")
    print("Kayıtlar (gerçek / sentetik):")
    for t in ("customers", "orders", "tickets"):
        real, synth = conn.execute(
            f"SELECT SUM(is_synthetic = 0), SUM(is_synthetic = 1) FROM {t}").fetchone()
        print(f"  {t:10} {real or 0} / {synth or 0}")

    print("Aylara göre sipariş:")
    for m, n in conn.execute("SELECT substr(order_date, 1, 7), COUNT(*) FROM orders GROUP BY 1 ORDER BY 1"):
        print(f"  {m}  {n}")

    print("Sipariş durumları:")
    for s, n in conn.execute("SELECT order_status, COUNT(*) FROM orders GROUP BY 1 ORDER BY 2 DESC"):
        print(f"  {s:14} {n}")

    print("Kategoriye göre net satış:")
    for c, k in conn.execute("""
            SELECT p.category, SUM(i.quantity * i.unit_price_at_sale_kurus - i.discount_kurus)
              FROM order_items i JOIN orders o USING (order_id) JOIN products p USING (product_id)
             WHERE o.order_status = 'teslim_edildi' AND i.is_free_reprint = 0
             GROUP BY 1 ORDER BY 2 DESC"""):
        print(f"  {c:12} {k / 100:>14,.2f} TL")

    print("Müşteri başına sipariş:")
    for label, n in conn.execute("""
            SELECT CASE WHEN n = 0 THEN '0' WHEN n = 1 THEN '1' WHEN n <= 3 THEN '2-3'
                        WHEN n <= 6 THEN '4-6' ELSE '7+' END AS b, COUNT(*)
              FROM (SELECT c.customer_id, COUNT(o.order_id) AS n
                      FROM customers c LEFT JOIN orders o USING (customer_id) GROUP BY c.customer_id)
             GROUP BY b ORDER BY MIN(n)"""):
        print(f"  {label:4} {n} müşteri")

    print("İlk sipariş ayına göre müşteri:")
    for m, n in conn.execute("""
            SELECT m, COUNT(*) FROM (SELECT substr(MIN(order_date), 1, 7) AS m FROM orders GROUP BY customer_id)
             GROUP BY m ORDER BY m"""):
        print(f"  {m}  {n}")


def main():
    conn = get_connection()
    try:
        results = run_checks(conn)
        logic = [r for r in results if r[0] not in TARGET_NOS]
        targets = [r for r in results if r[0] in TARGET_NOS]
        print("--- Mantık kontrolleri (ihlal = FAIL) ---")
        for no, name, n, status in logic:
            print(f"{no:>2}. [{status}] {name}" + (f"  ({n} ihlal)" if n else ""))
        print("\n--- Gerçekçilik hedefleri (tutmazsa UYARI, sonucu etkilemez) ---")
        for no, name, n, status in targets:
            print(f"{no:>2}. [{status}] {name}")
        fails = [r for r in logic if r[3] == "FAIL"]
        warns = [r for r in targets if r[3] == "UYARI"]
        print(f"\nSonuç: {'BAŞARILI' if not fails else 'BAŞARISIZ'} · mantık {len(logic) - len(fails)}/{len(logic)} PASS"
              f" · gerçekçilik {len(targets) - len(warns)}/{len(targets)} tuttu"
              + (f" ({len(warns)} uyarı)" if warns else ""))
        print_profiles(conn)
    finally:
        conn.close()
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
