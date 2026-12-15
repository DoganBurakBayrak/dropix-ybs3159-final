"""REFRESH · sentetik CRM verisi üretici.

Kullanım:
    python database/seed/seed.py                  # bitiş tarihi 2026-12-14
    python database/seed/seed.py --end 2026-12-19 # bitişi sunum gününe kaydır

Yalnızca sentetik kayıtları (is_synthetic = 1) silip yeniden üretir; siteden gelen
gerçek kayıtlara ve ürün kataloğuna dokunmaz. Aynı seed ve bitiş tarihiyle
her çalıştırmada aynı veri üretilir.
"""
import argparse
import random
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from backend.db import get_connection, init_db  # noqa: E402

# ---------- Sabitler ----------
SEED = 20261215
START = date(2026, 1, 1)
DEFAULT_END = date(2026, 12, 14)

N_CUSTOMERS = 600
N_INTERACTIONS = 150
N_TICKETS = 100            # baskı hatası talepleri dahil toplam
NO_ORDER_RATE = 0.10       # yalnızca mesaj / bülten bırakan müşteriler
CANCEL_RATE = 0.05
REPRINT_RATE = 0.02        # baskı hatası → ücretsiz yeniden basım
DISCOUNT_IN_CAMPAIGN = 0.25
DISCOUNT_OUTSIDE = 0.03
OPEN_DAYS = 3              # son 3 günün siparişlerinin bir kısmı açık kalır

CUSTOMER_TYPES = {"ogrenci_kulup": 50, "bireysel": 35, "esnaf": 15}
ACQUISITION = {
    "ogrenci_kulup": {"kampus": 40, "instagram": 35, "tavsiye": 15, "web": 10},
    "bireysel": {"instagram": 35, "tavsiye": 25, "web": 20, "magaza": 20},
    "esnaf": {"tavsiye": 35, "magaza": 35, "web": 15, "instagram": 15},
}
# Müşteri başına sipariş sayısı: (alt, üst) aralığı ve tipe göre ağırlık
ORDER_BUCKETS = [(1, 1), (2, 3), (4, 8), (8, 16)]
BUCKET_WEIGHTS = {
    "ogrenci_kulup": [42, 30, 15, 13],
    "bireysel": [55, 30, 12, 3],
    "esnaf": [30, 30, 20, 20],
}
SALES_CHANNELS = {"magaza": 50, "web_form": 25, "telefon": 15, "asistan": 10}
MONTH_WEIGHT = {1: 1.0, 2: 1.3, 3: 1.0, 4: 1.0, 5: 1.2, 6: 1.1,
                7: 0.6, 8: 0.6, 9: 1.5, 10: 1.4, 11: 1.0, 12: 1.4}
SATURDAY_WEIGHT = 1.4
EARLY_TILT = 0.9           # yeni müşteriler yılın başına doğru daha sık (birikimli büyümeyi dengeler)
HOUR_WEIGHT = {10: 5, 11: 7, 12: 9, 13: 9, 14: 10, 15: 10, 16: 9, 17: 9, 18: 8, 19: 5}

# Ürün ID'leri schema.sql'deki katalogla aynıdır
PRODUCT_PREFS = {
    "ogrenci_kulup": {1: 25, 2: 15, 3: 20, 8: 20, 6: 10, 7: 5, 10: 5},
    "bireysel": {4: 25, 5: 20, 9: 15, 1: 20, 2: 10, 6: 5, 10: 5},
    "esnaf": {6: 25, 7: 20, 8: 20, 10: 25, 1: 10},
}
# Ay → ürün çarpanı (mevsimsellik)
SEASON_BOOST = {
    2: {4: 2.0, 5: 2.0},
    5: {4: 1.8, 5: 1.8, 9: 1.5},
    6: {2: 1.8},
    9: {3: 2.5, 2: 1.5, 1: 1.5},
    10: {3: 2.0, 2: 1.5},
    12: {4: 1.8, 5: 1.8, 2: 1.5},
}

CAMPAIGNS = [
    ("Sevgililer Günü Kupa", "bireysel", "2026-02-01", "2026-02-14", "eposta", 150000),
    ("Anneler Günü Kanvas", "bireysel", "2026-04-27", "2026-05-10", "eposta", 150000),
    ("Mezuniyet Hoodie", "ogrenci_kulup", "2026-06-01", "2026-06-20", "sms", 100000),
    ("Yaz Sticker", "esnaf", "2026-07-06", "2026-07-26", "sms", 80000),
    ("Yeni Dönem Kulüp Tişörtü", "ogrenci_kulup", "2026-09-14", "2026-10-04", "eposta", 200000),
    ("Yılbaşı Hediye", "tum_musteriler", "2026-12-01", "2026-12-14", "eposta", 200000),
]

DESIGN_NOTES = {
    "ogrenci_kulup": [
        "Kulüp logosu ön göğüse, arkaya etkinlik adı.",
        "Bahar şenliği için ekip tişörtü, beden listesi ekte.",
        "Bölüm adı ve yıl, sade tek renk baskı.",
        "Poster: konser duyurusu, tarih ve yer bilgisi.",
        "Sticker seti: kulüp maskotu, 3 farklı renk.",
    ],
    "bireysel": [
        "Doğum günü için fotoğraflı kupa.",
        "Eski aile fotoğrafı, yırtık köşe onarılacak.",
        "Kanvasa çocuk çizimi, renkler canlandırılsın.",
        "Tişörte evcil hayvan illüstrasyonu.",
        "Yıldönümü için isim ve tarih yazılı tasarım.",
    ],
    "esnaf": [
        "Kafe menüsü için A3 poster, iki dil.",
        "Açılış kampanyası afişi, logo ekte.",
        "Ürün paketleri için yuvarlak sticker.",
        "Vitrin için indirim posteri.",
        "Logo yenileme için tasarım seansı.",
    ],
}
TICKET_TEMPLATES = {
    "soru": [
        ("Teslim süresi", "Saat 15:00'te verirsem bugün alabilir miyim?"),
        ("Dosya formatı", "Elimdeki görsel düşük çözünürlüklü, baskıya uygun olur mu?"),
        ("Çalışma saatleri", "Cumartesi günü açık mısınız?"),
        ("Ürün bilgisi", "Hoodie baskıda hangi renkler var?"),
    ],
    "sikayet": [
        ("Teslim gecikmesi", "Siparişim söylenen saatte hazır değildi."),
        ("Renk farkı", "Baskı rengi ekranda gördüğümden koyu çıktı."),
        ("Beden sorunu", "Tişört bedeni beklediğimden küçük geldi."),
    ],
    "teklif": [
        ("Toplu sipariş", "Kulübümüz için 40 tişört fiyatı alabilir miyiz?"),
        ("Kurumsal sticker", "Dükkanımız için ayda 200 sticker gerekiyor."),
        ("Etkinlik posteri", "Haftalık etkinlik posterleri için düzenli çalışma teklifi."),
    ],
}
REPRINT_TICKET = ("Baskı hatası", "Baskıda kayma var, yeniden basılması gerekiyor.")
ASSIGNEES = ["Tezgâh", "Tasarım", "Yönetici"]
INTERACTION_NOTES = {
    "bilgi": "Fiyat ve teslim süresi bilgisi verildi.",
    "takip": "Sipariş sonrası memnuniyet soruldu.",
    "not": "Tasarım tercihleri not edildi.",
    "sikayet": "Sözlü şikâyet alındı, çözüm önerildi.",
}


def wchoice(rng, weights: dict):
    return rng.choices(list(weights), weights=list(weights.values()))[0]


def business_days(start: date, end: date):
    """Pazar hariç günler ve her günün yoğunluk ağırlığı."""
    days, weights = [], []
    d = start
    while d <= end:
        if d.weekday() != 6:
            days.append(d)
            w = MONTH_WEIGHT[d.month] * (SATURDAY_WEIGHT if d.weekday() == 5 else 1.0)
            weights.append(w)
        d += timedelta(days=1)
    return days, weights


def random_time(rng, day: date) -> datetime:
    hour = wchoice(rng, HOUR_WEIGHT)
    return datetime(day.year, day.month, day.day, hour, rng.randrange(60), rng.randrange(60))


def next_business_day(d: date) -> date:
    d += timedelta(days=1)
    return d + timedelta(days=1) if d.weekday() == 6 else d


def fmt(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def pick_items(rng, ctype: str, month: int):
    prefs = dict(PRODUCT_PREFS[ctype])
    for pid, mult in SEASON_BOOST.get(month, {}).items():
        if pid in prefs:
            prefs[pid] *= mult
    n = rng.choices([1, 2, 3], weights=[70, 25, 5])[0]
    chosen = []
    while len(chosen) < n and len(chosen) < len(prefs):
        pid = wchoice(rng, prefs)
        if pid not in chosen:
            chosen.append(pid)
    items = []
    for pid in chosen:
        if pid == 3:
            qty = rng.randint(10, 25)
        elif pid in (6, 7, 8) and ctype == "esnaf":
            qty = rng.randint(1, 6)
        elif pid in (9, 10):
            qty = 1
        else:
            qty = rng.choices([1, 2, 3], weights=[75, 18, 7])[0]
        items.append((pid, qty))
    return items


def reset_synthetic(conn):
    synth = "SELECT customer_id FROM customers WHERE is_synthetic = 1"
    conn.executescript(f"""
        DELETE FROM campaign_events
         WHERE campaign_id IN (SELECT campaign_id FROM campaigns WHERE is_synthetic = 1)
            OR customer_id IN ({synth});
        DELETE FROM campaigns WHERE is_synthetic = 1;
        DELETE FROM tickets WHERE is_synthetic = 1;
        DELETE FROM order_items WHERE order_id IN (SELECT order_id FROM orders WHERE is_synthetic = 1);
        DELETE FROM orders WHERE is_synthetic = 1;
        DELETE FROM interactions WHERE customer_id IN ({synth});
        DELETE FROM consents WHERE customer_id IN ({synth});
        DELETE FROM customers WHERE is_synthetic = 1;
    """)


def generate(conn, end: date):
    rng = random.Random(SEED)
    days, day_w = business_days(START, end)
    prices = dict(conn.execute("SELECT product_id, current_price_kurus FROM products"))
    camp_ranges = [(date.fromisoformat(c[2]), date.fromisoformat(c[3])) for c in CAMPAIGNS]

    # 1) Müşteriler: ilk temas günü, tip, sipariş sayısı
    n_days = len(days)
    signup_w = [w * (1 + EARLY_TILT / 2 - EARLY_TILT * i / n_days) for i, w in enumerate(day_w)]
    raw = []
    for _ in range(N_CUSTOMERS):
        ctype = wchoice(rng, CUSTOMER_TYPES)
        idx = rng.choices(range(n_days), weights=signup_w)[0]
        first_dt = random_time(rng, days[idx])
        if rng.random() < NO_ORDER_RATE:
            k = 0
        else:
            lo, hi = rng.choices(ORDER_BUCKETS, weights=BUCKET_WEIGHTS[ctype])[0]
            k = rng.randint(lo, hi)
        raw.append((first_dt, idx, ctype, k))
    raw.sort(key=lambda r: r[0])

    customers = []  # (customer_id, created_dt, ctype)
    for i, (first_dt, idx, ctype, k) in enumerate(raw, start=1):
        cur = conn.execute(
            "INSERT INTO customers (created_at, customer_type, acquisition_channel, display_name, is_synthetic)"
            " VALUES (?, ?, ?, ?, 1)",
            (fmt(first_dt), ctype, wchoice(rng, ACQUISITION[ctype]), f"Müşteri {i:04d}"),
        )
        customers.append((cur.lastrowid, first_dt, ctype, idx, k))

    # 2) Sipariş tarihleri (ilk sipariş = ilk temas anı)
    planned = []  # (dt, customer_id, ctype)
    for cid, first_dt, ctype, idx, k in customers:
        if k == 0:
            continue
        planned.append((first_dt, cid, ctype))
        later_days, later_w = days[idx + 1:], day_w[idx + 1:]
        if later_days:
            for d in rng.choices(later_days, weights=later_w, k=k - 1):
                planned.append((random_time(rng, d), cid, ctype))
    planned.sort(key=lambda p: (p[0], p[1]))

    # 3) Siparişler ve kalemler
    open_from = end - timedelta(days=OPEN_DAYS - 1)
    orders_by_customer = defaultdict(list)  # cid → [(order_id, dt, status)]
    delivered = []
    for dt, cid, ctype in planned:
        d = dt.date()
        if d >= open_from:
            status = rng.choices(["beklemede", "onaylandi", "hazir", "teslim_edildi", "iptal"],
                                 weights=[25, 25, 20, 25, 5])[0]
        else:
            status = "iptal" if rng.random() < CANCEL_RATE else "teslim_edildi"
        due = d if dt.hour < 16 else next_business_day(d)
        items = pick_items(rng, ctype, d.month)
        appt = None
        if any(pid == 10 for pid, _ in items):
            appt = f"{rng.randint(10, 19):02d}:{rng.choice(['00', '30'])}"
        note = rng.choice(DESIGN_NOTES[ctype]) if rng.random() < 0.7 else None
        cur = conn.execute(
            "INSERT INTO orders (customer_id, order_date, due_date, appointment_time, order_status,"
            " sales_channel, design_note, is_synthetic) VALUES (?, ?, ?, ?, ?, ?, ?, 1)",
            (cid, fmt(dt), due.isoformat(), appt, status, wchoice(rng, SALES_CHANNELS), note),
        )
        oid = cur.lastrowid
        in_campaign = any(s <= d <= e for s, e in camp_ranges)
        disc_rate = DISCOUNT_IN_CAMPAIGN if in_campaign else DISCOUNT_OUTSIDE
        pct = rng.choice([10, 15]) if rng.random() < disc_rate else 0
        for pid, qty in items:
            gross = qty * prices[pid]
            conn.execute(
                "INSERT INTO order_items (order_id, product_id, quantity, unit_price_at_sale_kurus, discount_kurus)"
                " VALUES (?, ?, ?, ?, ?)",
                (oid, pid, qty, prices[pid], gross * pct // 100),
            )
        orders_by_customer[cid].append((oid, dt, status))
        if status == "teslim_edildi":
            delivered.append((oid, cid, dt, items))

    # 4) Baskı hataları: ücretsiz yeniden basım + destek talebi
    end_close = datetime(end.year, end.month, end.day, 20, 0, 0)
    n_reprint = round(len(delivered) * REPRINT_RATE)
    name_of = {c[0]: f"Müşteri {i:04d}" for i, c in enumerate(customers, start=1)}
    tickets = 0
    for oid, cid, dt, items in rng.sample(delivered, n_reprint):
        pid, qty = items[0]
        conn.execute(
            "INSERT INTO order_items (order_id, product_id, quantity, unit_price_at_sale_kurus,"
            " discount_kurus, is_free_reprint) VALUES (?, ?, ?, 0, 0, 1)",
            (oid, pid, qty),
        )
        created = min(dt + timedelta(hours=rng.randint(2, 30)), end_close)
        resolved = created + timedelta(hours=rng.randint(3, 48))
        status, res = ("cozuldu", fmt(resolved)) if resolved <= end_close else ("islemde", None)
        conn.execute(
            "INSERT INTO tickets (customer_id, related_order_id, source, sender_name, subject, message,"
            " category, priority, status, assigned_to, created_at, resolved_at, is_synthetic)"
            " VALUES (?, ?, 'magaza', ?, ?, ?, 'baski_hatasi', 'yuksek', ?, 'Tasarım', ?, ?, 1)",
            (cid, oid, name_of[cid], *REPRINT_TICKET, status, fmt(created), res),
        )
        tickets += 1

    # 5) Diğer destek talepleri
    for _ in range(N_TICKETS - tickets):
        cid, first_dt, ctype, idx, k = rng.choice(customers)
        d = rng.choices(days[idx:], weights=day_w[idx:])[0]
        created = max(random_time(rng, d), first_dt)
        category = rng.choices(["soru", "sikayet", "teklif"], weights=[45, 20, 35])[0]
        subject, message = rng.choice(TICKET_TEMPLATES[category])
        related = None
        if category == "sikayet":
            past = [o for o in orders_by_customer[cid] if o[1] <= created]
            if past:
                related = rng.choice(past)[0]
        priority = "yuksek" if category == "sikayet" else rng.choice(["dusuk", "normal"])
        if (end - created.date()).days < 14:
            status = rng.choices(["acik", "islemde", "cozuldu"], weights=[40, 30, 30])[0]
        else:
            status = "cozuldu"
        res = None
        if status == "cozuldu":
            resolved = created + timedelta(hours=rng.randint(2, 72))
            if resolved <= end_close:
                res = fmt(resolved)
            else:
                status = "islemde"
        conn.execute(
            "INSERT INTO tickets (customer_id, related_order_id, source, sender_name, subject, message,"
            " category, priority, status, assigned_to, created_at, resolved_at, is_synthetic)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)",
            (cid, related, rng.choices(["iletisim_formu", "magaza", "asistan"], weights=[45, 40, 15])[0],
             name_of[cid], subject, message, category, priority, status,
             None if status == "acik" else rng.choice(ASSIGNEES), fmt(created), res),
        )

    # 6) Etkileşimler
    for _ in range(N_INTERACTIONS):
        cid, first_dt, ctype, idx, k = rng.choice(customers)
        d = rng.choices(days[idx:], weights=day_w[idx:])[0]
        itype = rng.choices(list(INTERACTION_NOTES), weights=[40, 30, 20, 10])[0]
        conn.execute(
            "INSERT INTO interactions (customer_id, interaction_date, channel, interaction_type, notes)"
            " VALUES (?, ?, ?, ?, ?)",
            (cid, fmt(max(random_time(rng, d), first_dt)),
             rng.choices(["telefon", "magaza", "eposta", "instagram", "crm_notu"], weights=[25, 35, 15, 15, 10])[0],
             itype, INTERACTION_NOTES[itype]),
        )

    # 7) İletişim izinleri (KVKK)
    consent_ok = defaultdict(set)  # kanal → izinli müşteri ID'leri
    for cid, first_dt, ctype, idx, k in customers:
        for channel, rate in (("eposta", 0.55), ("sms", 0.30)):
            if rng.random() >= rate:
                continue
            revoked = rng.random() < 0.10
            when = first_dt
            if revoked:
                later = days[idx:]
                when = max(random_time(rng, rng.choice(later)), first_dt)
            else:
                consent_ok[channel].add(cid)
            conn.execute(
                "INSERT INTO consents (customer_id, channel, permission_status, source, updated_at)"
                " VALUES (?, ?, ?, ?, ?)",
                (cid, channel, "geri_alindi" if revoked else "verildi",
                 rng.choice(["web", "magaza"]), fmt(when)),
            )

    # 8) Kampanyalar ve olaylar (yalnızca izinli müşterilere)
    for name, segment, s, e, channel, budget in CAMPAIGNS:
        s_d, e_d = date.fromisoformat(s), min(date.fromisoformat(e), end)
        if s_d > end:
            continue
        cur = conn.execute(
            "INSERT INTO campaigns (campaign_name, target_segment, start_date, end_date, channel,"
            " budget_kurus, is_synthetic) VALUES (?, ?, ?, ?, ?, ?, 1)",
            (name, segment, s, e_d.isoformat(), channel, budget),
        )
        camp_id = cur.lastrowid
        for cid, first_dt, ctype, idx, k in customers:
            if first_dt.date() >= s_d or cid not in consent_ok[channel]:
                continue
            if segment != "tum_musteriler" and ctype != segment:
                continue
            conn.execute("INSERT INTO campaign_events (campaign_id, customer_id, event_date, event_type)"
                         " VALUES (?, ?, ?, 'gonderildi')", (camp_id, cid, s))
            if channel == "eposta" and rng.random() < 0.40:
                opened = s_d + timedelta(days=rng.randint(0, (e_d - s_d).days))
                conn.execute("INSERT INTO campaign_events (campaign_id, customer_id, event_date, event_type)"
                             " VALUES (?, ?, ?, 'acildi')", (camp_id, cid, opened.isoformat()))
            for oid, dt, status in orders_by_customer[cid]:
                if s_d <= dt.date() <= e_d and status != "iptal":
                    conn.execute("INSERT INTO campaign_events (campaign_id, customer_id, event_date, event_type)"
                                 " VALUES (?, ?, ?, 'siparise_dondu')", (camp_id, cid, dt.date().isoformat()))
                    break


def profile(conn):
    print("\n--- Veri profili (yalnızca sentetik kayıtlar) ---")
    counts = {
        "customers": "SELECT COUNT(*) FROM customers WHERE is_synthetic = 1",
        "orders": "SELECT COUNT(*) FROM orders WHERE is_synthetic = 1",
        "order_items": "SELECT COUNT(*) FROM order_items oi JOIN orders o USING(order_id) WHERE o.is_synthetic = 1",
        "interactions": "SELECT COUNT(*) FROM interactions i JOIN customers c USING(customer_id) WHERE c.is_synthetic = 1",
        "tickets": "SELECT COUNT(*) FROM tickets WHERE is_synthetic = 1",
        "campaigns": "SELECT COUNT(*) FROM campaigns WHERE is_synthetic = 1",
        "campaign_events": "SELECT COUNT(*) FROM campaign_events e JOIN campaigns c USING(campaign_id) WHERE c.is_synthetic = 1",
        "consents": "SELECT COUNT(*) FROM consents s JOIN customers c USING(customer_id) WHERE c.is_synthetic = 1",
    }
    for table, q in counts.items():
        print(f"{table:16} {conn.execute(q).fetchone()[0]}")

    print("\nAylara göre sipariş:")
    for month, n in conn.execute(
            "SELECT substr(order_date, 1, 7), COUNT(*) FROM orders WHERE is_synthetic = 1 GROUP BY 1 ORDER BY 1"):
        print(f"  {month}  {n}")

    print("\nSipariş durumları:")
    for status, n in conn.execute(
            "SELECT order_status, COUNT(*) FROM orders WHERE is_synthetic = 1 GROUP BY 1 ORDER BY 2 DESC"):
        print(f"  {status:14} {n}")

    print("\nKategoriye göre net satış (teslim edilen, yeniden basım hariç):")
    total = 0
    for cat, kurus in conn.execute("""
            SELECT p.category, SUM(oi.quantity * oi.unit_price_at_sale_kurus - oi.discount_kurus)
              FROM order_items oi JOIN orders o USING(order_id) JOIN products p USING(product_id)
             WHERE o.is_synthetic = 1 AND o.order_status = 'teslim_edildi' AND oi.is_free_reprint = 0
             GROUP BY 1 ORDER BY 2 DESC"""):
        total += kurus
        print(f"  {cat:12} {kurus / 100:>12,.2f} TL")
    print(f"  {'TOPLAM':12} {total / 100:>12,.2f} TL")

    print("\nMüşteri başına sipariş:")
    per = Counter(n for (n,) in conn.execute("""
            SELECT COUNT(o.order_id) FROM customers c LEFT JOIN orders o USING(customer_id)
             WHERE c.is_synthetic = 1 GROUP BY c.customer_id"""))
    for label, lo, hi in (("0", 0, 0), ("1", 1, 1), ("2-3", 2, 3), ("4-6", 4, 6), ("7+", 7, 999)):
        print(f"  {label:4} {sum(v for k, v in per.items() if lo <= k <= hi)} müşteri")


def main():
    parser = argparse.ArgumentParser(description="REFRESH sentetik veri üretici")
    parser.add_argument("--end", type=date.fromisoformat, default=DEFAULT_END,
                        help="Veri döneminin bitiş tarihi (YYYY-MM-DD)")
    args = parser.parse_args()

    init_db()
    conn = get_connection()
    try:
        reset_synthetic(conn)
        generate(conn, args.end)
        conn.commit()
        print(f"Sentetik veri üretildi · seed {SEED} · dönem {START} – {args.end}")
        profile(conn)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
