"""Mailler: stüdyoya yeni kayıt bildirimi ve kampanya test maili, mesaj gönderene CRM'den yanıt (isteğe bağlı).

Bildirimin ve test mailinin alıcısı her zaman .env'deki GMAIL_USER, yani stüdyonun kendi adresidir.
Başka adrese yalnızca send_reply gönderir; adresi ona CRM, mesajın veritabanındaki kaydından verir.
GMAIL_USER ve GMAIL_APP_PASSWORD yoksa mail gönderilmez; formlar yine çalışır, kayıt veritabanında kalır.
"""
import html
import logging
import os
import smtplib
import threading
import time
from email.message import EmailMessage
from email.utils import formataddr, formatdate, make_msgid

MAIL_NAME = "dropix.test"   # EHLO ve Message-ID'de bilgisayarın adı yerine kullanılan sabit ad
TEST_NOTE = "Bu bir test mailidir, müşterilere gönderilmedi."
log = logging.getLogger(__name__)


def mail_enabled():
    return bool(os.getenv("GMAIL_USER") and os.getenv("GMAIL_APP_PASSWORD"))


def wait_seconds(times, lock, gap, limit, window=3600):
    """Gönderim sınırı: aşıldıysa beklenecek saniye; değilse denemeyi `times` listesine yazar ve 0 döndürür."""
    with lock:
        now = time.time()
        times[:] = [t for t in times if now - t < window]
        if len(times) >= limit:
            return int(window - (now - times[0])) + 1
        if times and now - times[-1] < gap:
            return int(gap - (now - times[-1])) + 1
        times.append(now)
        return 0


def wait_message(wait):
    left = f"{wait} saniye" if wait <= 90 else f"{wait // 60 + 1} dakika"
    return f"Çok sık denedin. {left} sonra tekrar gönderebilirsin."


def _message(subject, body, reply_to=None, html_body=None, to=None):
    user = os.getenv("GMAIL_USER")
    msg = EmailMessage()
    msg["From"] = formataddr(("Dropix", user))
    msg["To"] = to or user
    msg["Subject"] = " ".join(subject.split())      # başlığa satır sonu girmesin
    msg["Date"] = formatdate()
    msg["Message-ID"] = make_msgid(domain=MAIL_NAME)
    if reply_to:
        msg["Reply-To"] = reply_to
    msg.set_content(body)
    if html_body:
        msg.add_alternative(html_body, subtype="html")
    return msg


def _send(subject, body, reply_to=None, html_body=None, to=None):
    """Bir kez dener. Hata metninde adres geçebileceği için loga yalnızca hatanın türü yazılır."""
    try:
        msg = _message(subject, body, reply_to, html_body, to)
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, local_hostname=MAIL_NAME, timeout=15) as smtp:
            smtp.login(os.getenv("GMAIL_USER"), os.getenv("GMAIL_APP_PASSWORD"))
            smtp.send_message(msg)
    except Exception as exc:  # mail hatası isteği bozmaz
        log.warning("Mail gönderilemedi (%s).", type(exc).__name__)
        return False
    return True


def _html(text, footer=""):
    """Sade HTML: kullanıcı metni kaçışlanır; dış görsel, bağlantı ve izleme kodu yok."""
    paragraphs = "".join(
        f'<p style="margin:0 0 16px">{html.escape(p.strip()).replace(chr(10), "<br>")}</p>'
        for p in text.replace("\r\n", "\n").split("\n\n") if p.strip())
    return ('<!doctype html><html lang="tr"><head><meta charset="utf-8"></head>'
            '<body style="margin:0;padding:24px;background:#F3F4F6;color:#0E0E10;'
            'font:16px/1.6 \'Segoe UI\',Arial,sans-serif">'
            '<div style="max-width:560px;margin:0 auto;padding:24px;background:#FFFFFF;border-top:4px solid #FF6B2C">'
            '<p style="margin:0 0 24px;color:#1A2B4C;font-size:24px;font-weight:700">dropix</p>'
            f'{paragraphs}'
            f'{footer}</div></body></html>')


TEST_FOOTER = ('<p style="margin:24px 0 0;padding-top:16px;border-top:1px solid #D9DBDF;color:#4B5563;font-size:14px">'
               f'{TEST_NOTE}<br>Dropix Baskı Stüdyosu</p>')


def send_campaign_test(subject, text):
    """Kampanya mailinin örneğini stüdyo adresine gönderir ve sonucu bekler. Gönderildiyse True."""
    return _send(f"[Test] {subject}", f"{text}\n\n--\n{TEST_NOTE}\nDropix Baskı Stüdyosu\n",
                 html_body=_html(text, TEST_FOOTER))


def send_reply(to, subject, text):
    """CRM'den onaylanan yanıtı mesajı gönderene yollar ve sonucu bekler. Gönderildiyse True."""
    return _send(subject, f"{text}\n", html_body=_html(text), to=to)


def notify_studio(subject, body, reply_to=None):
    """Bildirimi arka planda gönderir; Gmail bilgisi yoksa hiçbir şey yapmaz."""
    if not mail_enabled():
        return False
    threading.Thread(target=_send, args=(subject, body, reply_to), daemon=True).start()
    return True
