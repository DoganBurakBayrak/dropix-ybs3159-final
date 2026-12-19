"""Form alanları için sunucu tarafı kontroller. Hata mesajları Türkçe döner."""
import re
from datetime import date, datetime, timedelta

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[a-zA-Z]{2,}$")
OPEN_HOUR, LAST_SLOT_HOUR = 10, 19          # son randevu dilimi 19:30
SAME_DAY_CUTOFF_HOUR = 16                   # 16:00'dan sonra aynı gün baskı yok
MAX_DAYS_AHEAD = 60
TIME_SLOTS = [f"{h:02d}:{m:02d}" for h in range(OPEN_HOUR, LAST_SLOT_HOUR + 1) for m in (0, 30)]


def text(data, key):
    """Alanı metin olarak, baş/son boşlukları atılmış döndürür."""
    value = data.get(key)
    return value.strip() if isinstance(value, str) else ""


def checked(data, key):
    return data.get(key) in (True, "on", "true", "1", 1)


def check_name(value, errors, key="name"):
    if not value:
        errors[key] = "Adını yazmalısın."
    elif len(value) < 2 or len(value) > 80:
        errors[key] = "Ad 2 ile 80 karakter arasında olmalı."


def check_email(value, errors, key="email"):
    if not value:
        errors[key] = "E-posta adresini yazmalısın."
    elif len(value) > 120 or not EMAIL_RE.match(value):
        errors[key] = "Geçerli bir e-posta adresi yaz (ör. ad@ornek.test)."


def normalize_phone(value):
    """05xx xxx xx xx biçimine çevirir; geçersizse None."""
    digits = re.sub(r"\D", "", value)
    if digits.startswith("90") and len(digits) == 12:
        digits = digits[2:]
    if len(digits) == 10 and digits.startswith("5"):
        digits = "0" + digits
    if len(digits) == 11 and digits.startswith("05"):
        return f"{digits[:4]} {digits[4:7]} {digits[7:9]} {digits[9:]}"
    return None


def check_phone(value, errors, key="phone"):
    if not value:
        errors[key] = "Telefon numaranı yazmalısın."
        return None
    phone = normalize_phone(value)
    if not phone:
        errors[key] = "Telefonu 05xx xxx xx xx biçiminde yaz."
    return phone


def check_kvkk(data, errors):
    if not checked(data, "kvkk"):
        errors["kvkk"] = "Devam etmek için KVKK aydınlatma metnini onaylamalısın."


def check_date_time(date_str, time_str, errors, same_day_cutoff=True, now=None):
    """Randevu tarihi ve saatini kontrol eder."""
    now = now or datetime.now()
    today = now.date()
    try:
        day = date.fromisoformat(date_str)
    except ValueError:
        errors["date"] = "Bir tarih seç."
        day = None

    if day:
        if day < today:
            errors["date"] = "Geçmiş bir tarih seçilemez."
        elif day > today + timedelta(days=MAX_DAYS_AHEAD):
            errors["date"] = f"En fazla {MAX_DAYS_AHEAD} gün sonrası için randevu alınabilir."
        elif day.weekday() == 6:
            errors["date"] = "Pazar günü kapalıyız, başka bir gün seç."
        elif day == today and same_day_cutoff and now.hour >= SAME_DAY_CUTOFF_HOUR:
            errors["date"] = "16:00'dan sonra aynı gün baskı alamıyoruz, yarını ya da sonrasını seç."

    if time_str not in TIME_SLOTS:
        errors["time"] = "10:00 ile 19:30 arasında bir saat seç."
    elif day == today and "date" not in errors and time_str <= now.strftime("%H:%M"):
        errors["time"] = "Bu saat geçti, daha ileri bir saat seç."
