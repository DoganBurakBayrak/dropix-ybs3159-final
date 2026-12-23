"""Dropix · sentetik CRM verisi üretici.

Kullanım:
    python database/seed/seed.py                  # veri şu ana kadar üretilir (önerilen)
    python database/seed/seed.py --end 2026-12-14 # geçmiş bir günün 20:00'ına kadar üret

Hiçbir kayıt seed'in çalıştığı andan sonraya düşmez: bugünün siparişleri yalnızca şu ana
kadar üretilir, teslim saati gelmemiş olanlar açık (beklemede / onaylandı / hazır) kalır.

Yalnızca sentetik kayıtları (is_synthetic = 1) silip yeniden üretir; siteden gelen
gerçek kayıtlara ve ürün kataloğuna dokunmaz. Aynı seed ve bitiş tarihiyle
her çalıştırmada aynı veri üretilir.
"""
import argparse
import math
import random
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

for _s in (sys.stdout, sys.stderr): _s.reconfigure(encoding="utf-8", errors="replace") if hasattr(_s, "reconfigure") else None  # Windows konsolunda Türkçe karakter ve simgeler çökmesin

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from werkzeug.security import generate_password_hash  # noqa: E402

from backend.db import get_connection, init_db  # noqa: E402

# ---------- Sabitler ----------
SEED = 20261215
MONTHS_BACK = 25          # veri, bitiş ayından 25 ay önceki ayın 1'inden başlar: son 24 ay tam dolu,
                          # açılış ayı karşılaştırılan iki 12 aylık dönemin dışında kalır
DEFAULT_END = date(2026, 12, 14)

# CRM demo hesapları (rol başına bir tane): README'de "yalnızca demo hesaplar" olarak yazılıdır
DEMO_PASSWORD = "demo1234"
DEMO_ACCOUNTS = {
    "yonetici@dropix.test": "yonetici",
    "uretim@dropix.test": "uretim",
    "pazarlama@dropix.test": "pazarlama",
    "destek@dropix.test": "destek",
}

N_CUSTOMERS = 800
N_INTERACTIONS = 250
N_TICKETS = 170            # baskı hatası talepleri dahil toplam
NO_ORDER_RATE = 0.18       # yalnızca mesaj / bülten bırakan müşteriler
CANCEL_RATE = 0.05
REPRINT_RATE = 0.02        # baskı hatası → ücretsiz yeniden basım
DISCOUNT_IN_CAMPAIGN = 0.25
DISCOUNT_OUTSIDE = 0.03
MAX_LATE_SHARE = 0.04      # gecikmiş sipariş / bekleyen iş üst sınırı (kontrol eşiği %5)

# bireysel = CRM'de "Diğer" (hediye arayanlar, eski fotoğraf sahipleri vb.)
CUSTOMER_TYPES = {"ogrenci": 30, "kulup": 20, "bireysel": 35, "esnaf": 15}
ACQUISITION = {
    "ogrenci": {"instagram": 40, "kampus": 30, "tavsiye": 20, "web": 10},
    "kulup": {"kampus": 50, "instagram": 25, "tavsiye": 15, "web": 10},
    "bireysel": {"instagram": 35, "tavsiye": 25, "web": 20, "magaza": 20},
    "esnaf": {"tavsiye": 35, "magaza": 35, "web": 15, "instagram": 15},
}
# Müşteri yaşam döngüsü:
# - Müşterilerin LAUNCH_SHARE kadarı açılıştaki ilk LAUNCH_DAYS günde gelir, gerisi dönem boyunca akar.
# - Her müşterinin tipine göre yıllık sipariş sıklığı vardır (sipariş / yıl, ağırlık).
# - LOYAL olasılığıyla dönem sonuna kadar gelir; değilse ortalaması MEAN_LIFE gün olan bir süre sonra bırakır.
LAUNCH_SHARE = 0.48
LAUNCH_DAYS = 30
YEARLY_RATE = {
    "ogrenci": [(2.5, 40), (4, 35), (7, 25)],
    "kulup": [(4, 30), (7, 40), (12, 30)],
    "bireysel": [(2.5, 45), (3.5, 35), (6, 20)],
    "esnaf": [(5, 30), (9, 40), (14, 30)],
}
# Hedefler (veri kalitesi 22–25): son 365 günde ciro önceki 365 güne göre %30–40 artar, yeni müşteri sayısı
# iki dönemde %15'ten az farklı, Uykuda + Soğuyan + Kaybolmak Üzere ≤ %40, hiçbir segment > %25.
LOYAL = {"kulup": 0.9, "esnaf": 0.9, "ogrenci": 0.75, "bireysel": 0.7}
MEAN_LIFE = {"kulup": 600, "esnaf": 600, "ogrenci": 450, "bireysel": 400}
SALES_CHANNELS = {"magaza": 50, "web_form": 25, "telefon": 15, "asistan": 10}
# Akademik takvim: Ekim–Kasım kulüp etkinlikleri, Mayıs bahar şenlikleri yoğun; yaz tatili sakin
MONTH_WEIGHT = {1: 0.9, 2: 1.2, 3: 1.1, 4: 1.2, 5: 1.5, 6: 1.1,
                7: 0.6, 8: 0.6, 9: 1.3, 10: 1.6, 11: 1.4, 12: 1.2}
# Gün aralığına göre ek çarpan: final sınavları sakin, mezuniyet haftaları yoğun
ACADEMIC_WINDOWS = [((1, 2), (1, 20), 0.55),   # güz finalleri
                    ((6, 1), (6, 14), 0.55),   # bahar finalleri
                    ((6, 15), (7, 5), 1.6)]    # mezuniyet
SATURDAY_WEIGHT = 1.4
HOUR_WEIGHT = {10: 5, 11: 7, 12: 9, 13: 9, 14: 10, 15: 10, 16: 9, 17: 9, 18: 8, 19: 5}

# Ürün ID'leri schema.sql'deki katalogla aynıdır
PRODUCT_PREFS = {
    "ogrenci": {1: 30, 2: 20, 8: 20, 4: 10, 6: 10, 10: 10},
    "kulup": {3: 35, 1: 10, 2: 10, 8: 15, 6: 15, 7: 10, 10: 5},
    "bireysel": {4: 25, 5: 20, 9: 15, 1: 20, 2: 10, 6: 5, 10: 5},
    "esnaf": {6: 25, 7: 20, 8: 20, 10: 25, 1: 10},
}
# Ay → ürün çarpanı (mevsimsellik)
SEASON_BOOST = {
    2: {4: 2.0, 5: 2.0},                          # Sevgililer Günü
    5: {3: 2.0, 8: 1.5, 4: 1.8, 5: 1.8, 9: 1.5},  # bahar şenlikleri, Anneler Günü
    6: {2: 1.8, 4: 1.3},                          # mezuniyet
    9: {3: 2.0, 2: 1.5, 1: 1.5},                  # yeni dönem
    10: {3: 2.5, 6: 1.5, 7: 1.5},                 # kulüp etkinlikleri
    11: {3: 2.0, 6: 1.5},
    12: {4: 1.8, 5: 1.8, 2: 1.5},                 # yılbaşı
}

# Her yıl tekrarlanan kampanyalar: (ad, hedef, (ay, gün) başlangıç, (ay, gün) bitiş, bütçe, konu, metin)
# Metinler yalnızca bilgi dosyasına ve ürün kataloğuna dayanır; indirim ya da yeni vaat içermez.
CAMPAIGN_TEMPLATES = [
    ("Sevgililer Günü Kupa", "bireysel", (2, 1), (2, 14), 150000,
     "Sevgililer Günü için kişiye özel kupa",
     "Merhaba,\n\nSevgililer Günü için aklında bir fikir varsa onu kişiye özel bir kupaya çevirelim. "
     "Hazır tasarım gerekmez; fikrini anlatman yeterli, stüdyoda birlikte tasarlarız.\n\n"
     "Sipariş talebini sitemizdeki formdan bırakabilirsin."),
    ("Anneler Günü Kanvas", "bireysel", (4, 27), (5, 10), 150000,
     "Annen için bir fotoğrafını kanvasa basalım",
     "Merhaba,\n\nAnneler Günü için kendi çektiğin bir fotoğrafı kanvas tabloya basabiliriz. "
     "Dosyanı PNG, JPG ya da PDF olarak getirebilirsin.\n\n"
     "Fotoğraf eski ya da yıpranmışsa önce restore ederiz. Sipariş talebini sitemizdeki formdan bırakabilirsin."),
    ("Mezuniyet Hoodie", "ogrenci", (6, 1), (6, 20), 100000,
     "Mezuniyet için kendi hoodie tasarımın",
     "Merhaba,\n\nMezuniyeti kendi tasarımın bir hoodie ile hatırlamak ister misin? "
     "Fikrini anlat, stüdyoda yapay zekâ araçlarıyla birlikte tasarlayalım.\n\n"
     "Sipariş talebini bıraktığında seni arayıp fiyatı ve teslim saatini netleştiririz."),
    ("Yaz Sticker", "esnaf", (7, 6), (7, 26), 80000,
     "Dükkânının logosuyla sticker seti",
     "Merhaba,\n\nKendi dükkânının logosunu 20 adetlik sticker setine basabiliriz. "
     "Logon PNG, JPG ya da PDF olarak varsa getirmen yeterli; yoksa fikrini stüdyoda birlikte tasarlarız.\n\n"
     "Sipariş talebini sitemizdeki formdan bırakabilirsin."),
    ("Yeni Dönem Kulüp Tişörtü", "kulup", (9, 14), (10, 4), 200000,
     "Yeni dönem için kulüp tişörtünü tasarlayalım",
     "Merhaba,\n\nYeni dönem etkinliklerin için kulüp tişörtünü birlikte tasarlayalım. "
     "Toplu tişört en az 10 adetle veriliyor, fiyatı adet başına.\n\n"
     "Talebini sitemizdeki formdan bırak; teslim gününü telefonda netleştiririz."),
    ("Yılbaşı Hediye", "tum_musteriler", (12, 1), (12, 14), 200000,
     "Yılbaşı hediyeni birlikte tasarlayalım",
     "Merhaba,\n\nYılbaşı için kişiye özel bir kupa, tişört ya da kanvas tablo hazırlayabiliriz. "
     "Fikrini anlatman yeterli; tasarımı stüdyoda birlikte yaparız.\n\n"
     "Sipariş talebini bıraktığında seni arayıp fiyatı ve teslim gününü netleştiririz."),
]


def period_start(end: date) -> date:
    m = end.year * 12 + end.month - 1 - MONTHS_BACK
    return date(m // 12, m % 12 + 1, 1)


def campaigns_for(start: date, end: date):
    """Dönemde başlayan kampanyalar (yıl adıyla): (ad, hedef, başlangıç, bitiş, bütçe, konu, metin)."""
    out = []
    for y in range(start.year, end.year + 1):
        for name, seg, (m1, d1), (m2, d2), *rest in CAMPAIGN_TEMPLATES:
            s, e = date(y, m1, d1), date(y, m2, d2)
            if start <= s <= end:
                out.append((f"{name} {y}", seg, s.isoformat(), e.isoformat(), *rest))
    return out

DESIGN_NOTES = {
    "ogrenci": [
        "Bölüm adı ve yıl, sade tek renk baskı.",
        "Oda için konser posteri.",
        "Laptop için sticker seti, kendi çizimim.",
        "Mezuniyet hoodie'si, arkaya sınıf yılı.",
        "Arkadaşa doğum günü kupası.",
    ],
    "kulup": [
        "Kulüp logosu ön göğüse, arkaya etkinlik adı.",
        "Bahar şenliği için ekip tişörtü, beden listesi ekte.",
        "Poster: konser duyurusu, tarih ve yer bilgisi.",
        "Sticker seti: kulüp maskotu, 3 farklı renk.",
        "Tanışma günü afişi, A2.",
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
            for (m1, d1), (m2, d2), mult in ACADEMIC_WINDOWS:
                if (m1, d1) <= (d.month, d.day) <= (m2, d2):
                    w *= mult
            weights.append(w)
        d += timedelta(days=1)
    return days, weights


def random_time(rng, day: date) -> datetime:
    hour = wchoice(rng, HOUR_WEIGHT)
    return datetime(day.year, day.month, day.day, hour, rng.randrange(60), rng.randrange(60))


def next_business_day(d: date) -> date:
    d += timedelta(days=1)
    return d + timedelta(days=1) if d.weekday() == 6 else d


def at(day: date, hour: int, minute: int) -> datetime:
    return datetime(day.year, day.month, day.day, hour, minute)


def delivery_time(rng, dt: datetime) -> datetime:
    """Siparişin teslim anı. 16:00'dan önce gelen çoğunlukla aynı gün, sonra gelen ertesi iş günü."""
    d = dt.date()
    close = at(d, 19, 59)
    if dt.hour < 16:
        kind = rng.choices(["hizli", "orta", "uzun", "aksam", "ertesi", "gec"], weights=[30, 32, 18, 10, 7, 3])[0]
    else:
        kind = rng.choices(["aksam", "ertesi", "gec"], weights=[10, 85, 5])[0]
    if kind in ("hizli", "orta", "uzun"):
        lo, hi = {"hizli": (30, 120), "orta": (120, 240), "uzun": (240, 360)}[kind]
        t = dt + timedelta(minutes=rng.randint(lo, hi))
        if t <= close:
            return t
        kind = "ertesi"
    if kind == "aksam":
        start = max(dt + timedelta(minutes=30), at(d, 18, 0))
        if start <= close:
            return start + timedelta(minutes=rng.randint(0, int((close - start).total_seconds() // 60)))
        kind = "ertesi"
    nd = next_business_day(d)
    if kind == "gec":
        nd = next_business_day(nd)
        return at(nd, rng.randint(10, 18), rng.randrange(60))
    return at(nd, rng.randint(10, 13), rng.randrange(60))


def poisson(rng, lam: float) -> int:
    """Poisson dağılımlı rastgele sayı (Knuth); lam küçük olduğu için yeterli."""
    limit, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= rng.random()
        if p <= limit:
            return k
        k += 1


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


def trim_future(conn, cutoff: datetime):
    """Seed'in çalıştığı andan sonraya düşen sentetik kayıtları siler ya da düzeltir."""
    c = fmt(cutoff)
    synth = "SELECT customer_id FROM customers WHERE is_synthetic = 1"
    future_c = f"SELECT customer_id FROM customers WHERE is_synthetic = 1 AND created_at > '{c}'"
    future_o = f"SELECT order_id FROM orders WHERE is_synthetic = 1 AND order_date > '{c}'"
    conn.executescript(f"""
        DELETE FROM campaign_events WHERE customer_id IN ({future_c}) OR event_date > '{c[:10]}';
        DELETE FROM tickets WHERE is_synthetic = 1
           AND (created_at > '{c}' OR related_order_id IN ({future_o}) OR customer_id IN ({future_c}));
        UPDATE tickets SET status = 'islemde', resolved_at = NULL WHERE is_synthetic = 1 AND resolved_at > '{c}';
        DELETE FROM order_items WHERE order_id IN ({future_o});
        DELETE FROM orders WHERE order_id IN ({future_o});
        DELETE FROM interactions WHERE customer_id IN ({synth})
           AND (interaction_date > '{c}' OR customer_id IN ({future_c}));
        DELETE FROM consents WHERE customer_id IN ({future_c});
        UPDATE consents SET permission_status = 'verildi',
               updated_at = (SELECT created_at FROM customers x WHERE x.customer_id = consents.customer_id)
         WHERE customer_id IN ({synth}) AND updated_at > '{c}';
        DELETE FROM customers WHERE customer_id IN ({future_c});
    """)


def open_status(rng, dt: datetime, now: datetime) -> str:
    """Teslim anı henüz gelmemiş siparişin üretimdeki yeri: yeni gelen beklemede, sonra onay, sonra hazır."""
    waited = (now - dt).total_seconds() / 60
    if waited < 20:
        return "beklemede"
    if waited < 60:
        return rng.choice(["beklemede", "onaylandi"])
    return rng.choices(["onaylandi", "hazir"], weights=[40, 60])[0]


def generate(conn, end: date, cutoff: datetime = None):
    """end gününe kadar veri üretir; cutoff (varsayılan end 20:00) sonrasına hiçbir kayıt düşmez."""
    rng = random.Random(SEED)
    # Açık sipariş durumları ayrı üreteçten: seed'in çalıştığı saat geçmiş günlerin verisini değiştirmez
    srng = random.Random(SEED + 1)
    cutoff = cutoff or datetime(end.year, end.month, end.day, 20, 0, 0)
    start = period_start(end)
    CAMPAIGNS = campaigns_for(start, end)
    days, day_w = business_days(start, end)

    def rt(d):
        return random_time(rng, d)
    prices = dict(conn.execute("SELECT product_id, current_price_kurus FROM products"))
    camp_ranges = [(date.fromisoformat(c[2]), date.fromisoformat(c[3])) for c in CAMPAIGNS]

    # 1) Müşteriler: ilk temas günü (açılış dönemi + düzenli akış), tip
    n_days = len(days)
    launch = [i for i, d in enumerate(days) if (d - days[0]).days < LAUNCH_DAYS]
    # Her müşterinin kendi üreteci var: seed hangi gün çalıştırılırsa çalıştırılsın aynı müşteri tabanı
    # (tip, kayıt anı, sıklık, kalma süresi) çıkar; yalnızca dönem kayar. Böylece hedefler tarihe bağlı oynamaz.
    raw = []
    for n_ in range(N_CUSTOMERS):
        crng = random.Random(f"{SEED}-musteri-{n_}")
        ctype = wchoice(crng, CUSTOMER_TYPES)
        if crng.random() < LAUNCH_SHARE:
            idx = launch[int(crng.random() * len(launch))]
        else:
            idx = crng.choices(range(n_days), weights=day_w)[0]
        raw.append((random_time(crng, days[idx]), idx, ctype, crng.random() < NO_ORDER_RATE, crng))
    raw.sort(key=lambda r: r[0])

    customers = []  # (customer_id, created_dt, ctype, idx, sipariş sayısı)
    planned = []    # (dt, customer_id, ctype)
    for i, (first_dt, idx, ctype, no_order, crng) in enumerate(raw, start=1):
        cur = conn.execute(
            "INSERT INTO customers (created_at, customer_type, acquisition_channel, display_name, is_synthetic)"
            " VALUES (?, ?, ?, ?, 1)",
            (fmt(first_dt), ctype, wchoice(rng, ACQUISITION[ctype]), f"Müşteri {i:04d}"),
        )
        cid = cur.lastrowid
        if no_order:
            customers.append((cid, first_dt, ctype, idx, 0))
            continue
        # 2) Sipariş tarihleri: ilk sipariş ilk temas anında; tekrarlar müşteri aktif kaldığı sürece
        rate = crng.choices([r for r, _ in YEARLY_RATE[ctype]], weights=[w for _, w in YEARLY_RATE[ctype]])[0]
        life = None if crng.random() < LOYAL[ctype] else crng.expovariate(1 / MEAN_LIFE[ctype])
        last_day = end if life is None else min(end, first_dt.date() + timedelta(days=life))
        active = [j for j in range(idx + 1, n_days) if days[j] <= last_day]
        n = poisson(crng, rate * (last_day - first_dt.date()).days / 365) if active else 0
        picks = crng.choices([days[j] for j in active], weights=[day_w[j] for j in active], k=n) if n else []
        # Her siparişin içeriği (ürün, adet, iptal, teslim, indirim) kendi üretecinden: dönem kayınca değişmez
        planned.append((first_dt, cid, ctype, crng.random()))
        planned.extend((random_time(crng, d), cid, ctype, crng.random()) for d in picks)
        customers.append((cid, first_dt, ctype, idx, 1 + n))
    planned.sort(key=lambda p: (p[0], p[1]))

    # 3) Siparişler ve kalemler
    orders_by_customer = defaultdict(list)  # cid → [(order_id, dt, status)]
    delivered = []
    for dt, cid, ctype, oseed in planned:
        orng = random.Random(oseed)
        d = dt.date()
        due = d if dt.hour < 16 else next_business_day(d)
        delivered_at = None
        if orng.random() < CANCEL_RATE:
            status = "iptal"
        else:
            t = delivery_time(orng, dt)
            if t <= cutoff:
                status, delivered_at = "teslim_edildi", fmt(t)
            else:                      # teslim anı gelmedi: sipariş üretimde bekler
                status = open_status(srng, dt, cutoff)
        items = pick_items(orng, ctype, d.month)
        appt = None
        if any(pid == 10 for pid, _ in items):
            appt = f"{orng.randint(10, 19):02d}:{orng.choice(['00', '30'])}"
        note = orng.choice(DESIGN_NOTES[ctype]) if orng.random() < 0.7 else None
        cur = conn.execute(
            "INSERT INTO orders (customer_id, order_date, due_date, appointment_time, order_status,"
            " sales_channel, design_note, delivered_at, is_synthetic) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1)",
            (cid, fmt(dt), due.isoformat(), appt, status, wchoice(orng, SALES_CHANNELS), note, delivered_at),
        )
        oid = cur.lastrowid
        in_campaign = any(s <= d <= e for s, e in camp_ranges)
        disc_rate = DISCOUNT_IN_CAMPAIGN if in_campaign else DISCOUNT_OUTSIDE
        pct = orng.choice([10, 15]) if orng.random() < disc_rate else 0
        for pid, qty in items:
            gross = qty * prices[pid]
            conn.execute(
                "INSERT INTO order_items (order_id, product_id, quantity, unit_price_at_sale_kurus, discount_kurus)"
                " VALUES (?, ?, ?, ?, ?)",
                (oid, pid, qty, prices[pid], gross * pct // 100),
            )
        orders_by_customer[cid].append((oid, dt, status))
        # Baskı hatası adayları: 7 günden eski teslimler (seed'in saati bu seçimi değiştirmesin)
        if status == "teslim_edildi" and d <= end - timedelta(days=7):
            delivered.append((oid, cid, dt, items))

    # 4) Baskı hataları: ücretsiz yeniden basım + destek talebi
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
        created = min(dt + timedelta(hours=rng.randint(2, 30)), cutoff)
        resolved = created + timedelta(hours=rng.randint(3, 48))
        status, res = ("cozuldu", fmt(resolved)) if resolved <= cutoff else ("islemde", None)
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
        created = max(rt(d), first_dt)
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
            if resolved <= cutoff:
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
            (cid, fmt(max(rt(d), first_dt)),
             rng.choices(["telefon", "magaza", "eposta", "instagram", "crm_notu"], weights=[25, 35, 15, 15, 10])[0],
             itype, INTERACTION_NOTES[itype]),
        )

    # 7) E-posta izinleri (KVKK)
    consent_ok = set()  # izinli müşteri ID'leri
    for cid, first_dt, ctype, idx, k in customers:
        if rng.random() >= 0.55:
            continue
        revoked = rng.random() < 0.10
        when = first_dt
        if revoked:
            when = max(rt(rng.choice(days[idx:])), first_dt)
        else:
            consent_ok.add(cid)
        conn.execute(
            "INSERT INTO consents (customer_id, permission_status, source, updated_at) VALUES (?, ?, ?, ?)",
            (cid, "geri_alindi" if revoked else "verildi", rng.choice(["web", "magaza"]), fmt(when)),
        )

    # 8) Kampanyalar ve olaylar (yalnızca izinli müşterilere)
    for name, segment, s, e, budget, subject, text in CAMPAIGNS:
        s_d, e_d = date.fromisoformat(s), min(date.fromisoformat(e), end)
        if s_d > end:
            continue
        cur = conn.execute(
            "INSERT INTO campaigns (campaign_name, target_segment, start_date, end_date, budget_kurus,"
            " email_subject, email_text, is_synthetic) VALUES (?, ?, ?, ?, ?, ?, ?, 1)",
            (name, segment, s, e_d.isoformat(), budget, subject, text),
        )
        camp_id = cur.lastrowid
        for cid, first_dt, ctype, idx, k in customers:
            if first_dt.date() >= s_d or cid not in consent_ok:
                continue
            if segment != "tum_musteriler" and ctype != segment:
                continue
            conn.execute("INSERT INTO campaign_events (campaign_id, customer_id, event_date, event_type)"
                         " VALUES (?, ?, ?, 'gonderildi')", (camp_id, cid, s))
            if rng.random() < 0.40:
                opened = s_d + timedelta(days=rng.randint(0, (e_d - s_d).days))
                conn.execute("INSERT INTO campaign_events (campaign_id, customer_id, event_date, event_type)"
                             " VALUES (?, ?, ?, 'acildi')", (camp_id, cid, opened.isoformat()))
            for oid, dt, status in orders_by_customer[cid]:
                if s_d <= dt.date() <= e_d and status != "iptal":
                    conn.execute("INSERT INTO campaign_events (campaign_id, customer_id, event_date, event_type)"
                                 " VALUES (?, ?, ?, 'siparise_dondu')", (camp_id, cid, dt.date().isoformat()))
                    break

    # 9) Şu andan sonraya düşen kayıtlar silinir (bugünün henüz gelmemiş müşteri ve siparişleri)
    trim_future(conn, cutoff)

    # 10) Gecikmiş siparişler: teslim günü geçmiş ama hâlâ açık olanlar bekleyen işin küçük bir payı kalır
    today = cutoff.date().isoformat()
    pending = conn.execute("SELECT COUNT(*) FROM orders WHERE is_synthetic = 1"
                           " AND order_status IN ('beklemede', 'onaylandi', 'hazir')").fetchone()[0]
    late = [r[0] for r in conn.execute(
        "SELECT order_id FROM orders WHERE is_synthetic = 1 AND order_status IN ('beklemede', 'onaylandi', 'hazir')"
        " AND due_date < ? ORDER BY order_id", (today,))]
    keep = min(len(late), int(pending * MAX_LATE_SHARE))
    for oid in srng.sample(late, len(late) - keep):   # fazlası teslim gününün akşamı teslim edilmiş sayılır
        conn.execute("UPDATE orders SET order_status = 'teslim_edildi', delivered_at = due_date || ' 18:30:00'"
                     " WHERE order_id = ?", (oid,))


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


def seed_admin(conn):
    """CRM demo hesapları (yalnızca demo; şifreler veritabanında hash olarak durur)."""
    for email, role in DEMO_ACCOUNTS.items():
        conn.execute(
            "INSERT INTO admin_users (email, password_hash, role) VALUES (?, ?, ?)"
            " ON CONFLICT (email) DO UPDATE SET password_hash = excluded.password_hash, role = excluded.role",
            (email, generate_password_hash(DEMO_PASSWORD), role),
        )


def main():
    parser = argparse.ArgumentParser(description="Dropix sentetik veri üretici")
    parser.add_argument("--end", type=date.fromisoformat, default=None,
                        help="Geçmiş bir bitiş günü (YYYY-MM-DD); verilmezse veri şu ana kadar üretilir")
    args = parser.parse_args()
    now = datetime.now().replace(microsecond=0)
    if args.end is None or args.end == now.date():
        end, cutoff = now.date(), now
    elif args.end < now.date():
        end, cutoff = args.end, datetime(args.end.year, args.end.month, args.end.day, 20, 0, 0)
    else:
        parser.error("Bitiş tarihi bugünden ileri olamaz (gelecek tarihli kayıt üretilmez).")

    init_db()
    conn = get_connection()
    try:
        reset_synthetic(conn)
        generate(conn, end, cutoff)
        seed_admin(conn)
        conn.commit()
        print(f"Sentetik veri üretildi · seed {SEED} · dönem {period_start(end)} – {cutoff:%Y-%m-%d %H:%M}")
        profile(conn)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
