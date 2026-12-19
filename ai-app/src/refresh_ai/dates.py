"""Müşterinin doğal tarih ifadesini ("yarın", "cuma", "haftaya cuma", "22 Aralık") gerçek tarihe çevirir.

Dönüştürmeyi model değil bu modül yapar, bugünün tarihine göre. Anlaşılamayan ifadede None döner.
Kurallar: gün adı bugünden SONRAKİ ilk o gündür (bugün cumaysa "cuma" gelecek haftanın cuması);
"haftaya X" gelecek takvim haftasının (pazartesi–pazar) X günüdür. Yılsız bir tarih son 31 gün içinde
geçmişse bu yıl sayılır (doğrulama "geçmiş tarih" diye reddeder), daha eskiyse gelecek yıl sayılır.
"""
import re
from datetime import date, timedelta

MONTHS = ("Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim",
          "Kasım", "Aralık")
DAYS = ("Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar")
PAST_WINDOW = 31   # yılsız tarih bu kadar gün içinde geçmişse "geçmiş tarih" sayılır

_ASCII = str.maketrans("çğıöşü", "cgiosu")


def _norm(word):
    return word.translate(_ASCII)


# Uzun adlar önce: "cumartesi" "cuma"dan, "pazartesi" "pazar"dan önce denenmeli
_WEEKDAYS = sorted(((_norm(d.lower()), i) for i, d in enumerate(DAYS)), key=lambda x: -len(x[0]))
_MONTHS = {_norm(m.lower()): i for i, m in enumerate(MONTHS, 1)}


def _lower(text):
    return text.replace("I", "ı").replace("İ", "i").lower()


def readable(day):
    """date → '22 Aralık 2026, Salı'."""
    return f"{day.day} {MONTHS[day.month - 1]} {day.year}, {DAYS[day.weekday()]}"


def _make(y, m, d):
    try:
        return date(y, m, d)
    except ValueError:
        return None


def _without_year(m, d, today):
    day = _make(today.year, m, d)
    if day is None:
        return None
    if day < today and (today - day).days > PAST_WINDOW:
        day = _make(today.year + 1, m, d)
    return day


def parse_date(text, today):
    """Doğal tarih ifadesini date'e çevirir; anlaşılamazsa None."""
    raw = _lower(str(text or "")).strip()
    t = _norm(re.sub(r"['’]", "", raw))
    words = re.findall(r"[a-z]+|\d+", t)
    if not words:
        return None

    # Sayısal biçimler: 2026-12-22, 22.12.2026, 22/12, 22-12-26
    m = re.fullmatch(r"\s*(\d{4})-(\d{1,2})-(\d{1,2})\s*", t)
    if m:
        return _make(int(m[1]), int(m[2]), int(m[3]))
    m = re.fullmatch(r"\s*(\d{1,2})[./-](\d{1,2})(?:[./-](\d{2}|\d{4}))?\s*", t)
    if m:
        d, mo = int(m[1]), int(m[2])
        if m[3]:
            y = int(m[3])
            return _make(y + 2000 if y < 100 else y, mo, d)
        return _without_year(mo, d, today)

    # Göreli günler ("yarına", "yarından sonra", "bugün")
    if t.startswith(("yarindan sonra", "obur gun", "obur gune")):
        return today + timedelta(days=2)
    if words[0].startswith("bugun"):
        return today
    if words[0].startswith("yarin"):
        return today + timedelta(days=1)

    # Gün + ay (+ yıl): "22 aralık", "22 aralıkta", "22 aralık 2026"
    for i, w in enumerate(words[:-1]):
        if w.isdigit() and len(w) <= 2:
            month = next((n for name, n in _MONTHS.items() if words[i + 1].startswith(name)), None)
            if month:
                year = words[i + 2] if i + 2 < len(words) and words[i + 2].isdigit() else None
                if year and len(year) == 4:
                    return _make(int(year), month, int(w))
                return _without_year(month, int(w), today)

    # Gün adı: "cuma", "cumaya", "bu cuma", "haftaya cuma", "gelecek hafta pazartesi"
    next_week = any(w.startswith("haftaya") for w in words) or (
        any(w.startswith("hafta") for w in words) and any(w in ("gelecek", "sonraki", "onumuzdeki") for w in words))
    for w in words:
        wd = next((i for name, i in _WEEKDAYS if w.startswith(name)), None)
        if wd is not None:
            if next_week:
                monday = today - timedelta(days=today.weekday()) + timedelta(days=7)
                return monday + timedelta(days=wd)
            return today + timedelta(days=(wd - today.weekday() - 1) % 7 + 1)
    return None
