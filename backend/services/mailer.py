"""Yeni kayıt bildirimi (isteğe bağlı).

.env'de GMAIL_USER ve GMAIL_APP_PASSWORD varsa bildirim stüdyonun kendi adresine gider.
Bilgi yoksa ya da gönderim başarısız olursa form yine çalışır; kayıt veritabanında kalır.
"""
import logging
import os
import smtplib
import threading
from email.message import EmailMessage
from email.utils import formataddr

log = logging.getLogger(__name__)


def mail_enabled():
    return bool(os.getenv("GMAIL_USER") and os.getenv("GMAIL_APP_PASSWORD"))


def _send(subject, body, reply_to):
    user = os.getenv("GMAIL_USER")
    msg = EmailMessage()
    msg["From"] = formataddr(("Dropix", user))
    msg["To"] = user
    msg["Subject"] = subject
    if reply_to:
        msg["Reply-To"] = reply_to
    msg.set_content(body)
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15) as smtp:
            smtp.login(user, os.getenv("GMAIL_APP_PASSWORD"))
            smtp.send_message(msg)
    except Exception as exc:  # mail hatası formu bozmaz
        log.warning("Bildirim maili gönderilemedi: %s", exc)


def notify_studio(subject, body, reply_to=None):
    """Bildirimi arka planda gönderir; Gmail bilgisi yoksa hiçbir şey yapmaz."""
    if not mail_enabled():
        return False
    # Başlıklara satır sonu girmesin
    subject = " ".join(subject.split())
    threading.Thread(target=_send, args=(subject, body, reply_to), daemon=True).start()
    return True
