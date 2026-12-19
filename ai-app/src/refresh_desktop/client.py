"""Masaüstü uygulamasının Flask sunucusuyla konuşan kısmı (yalnızca standart kütüphane).

Oturum çerezi yalnızca bellekteki CookieJar'da durur; diske yazılmaz, uygulama kapanınca silinir.
Kullanıcıya giden hiçbir mesajda dosya yolu, adres ya da teknik ayrıntı yoktur.
"""
import json
import os
import socket
import urllib.error
import urllib.request
from http.cookiejar import CookieJar

DEFAULT_URL = "http://127.0.0.1:" + os.getenv("PORT", "5000")
TIMEOUT = 35            # sunucu Gemini çağrılarını 27 sn ile sınırlıyor
SERVER_DOWN = "Önce sunucuyu başlatın: python app.py"
GENERIC = "Asistan şu an yanıt veremiyor, lütfen tekrar deneyin ya da bize ulaşın."


class ServerDown(Exception):
    """Sunucuya hiç bağlanılamadı."""


class Client:
    def __init__(self, base_url=DEFAULT_URL):
        self.base_url = base_url.rstrip("/")
        self.cookies = CookieJar()   # yalnızca bellek
        self._opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cookies))

    def request(self, path, data=None):
        """data verilirse JSON POST, verilmezse GET. Her zaman {'ok', 'status', ...} döndürür.
        Sunucu kapalıysa ServerDown fırlatır."""
        body = None if data is None else json.dumps(data).encode("utf-8")
        req = urllib.request.Request(self.base_url + path, data=body, method="GET" if body is None else "POST",
                                     headers={"Content-Type": "application/json", "Accept": "application/json"})
        try:
            with self._opener.open(req, timeout=TIMEOUT) as r:
                return self._parse(r.status, r.read())
        except urllib.error.HTTPError as e:
            with e:
                return self._parse(e.code, e.read())
        except (socket.timeout, TimeoutError):
            return {"ok": False, "status": 0, "error": GENERIC}
        except urllib.error.URLError as e:
            if isinstance(e.reason, (socket.timeout, TimeoutError)):
                return {"ok": False, "status": 0, "error": GENERIC}
            raise ServerDown() from None
        except OSError:   # bağlantı reddedildi, ağ yok vb.
            raise ServerDown() from None

    @staticmethod
    def _parse(status, raw):
        try:
            data = json.loads(raw.decode("utf-8"))
            if not isinstance(data, dict):
                raise ValueError
        except ValueError:
            data = {}
        data["status"] = status
        data.setdefault("ok", 200 <= status < 300)
        # Sunucunun kendi Türkçe mesajları yalnızca 4xx ve 503'te gösterilir; diğer hatalarda genel mesaj
        if not data["ok"] and (not data.get("error") or not (400 <= status < 500 or status == 503)):
            data["error"] = GENERIC
        return data

    # ---------- Uç noktalar ----------
    def health(self):
        """{'ok': True, 'debug': bool} gibi; 'debug' sunucunun geliştirme modunda olup olmadığını söyler."""
        return self.request("/api/health")

    def customer(self, messages):
        return self.request("/api/assistant/customer", {"messages": messages})

    def confirm(self, pending_id):
        return self.request("/api/assistant/customer/confirm", {"pending_id": pending_id, "kvkk": True})

    def login(self, email, password):
        return self.request("/api/admin/login", {"email": email, "password": password})

    def logout(self):
        try:
            self.request("/api/admin/logout", {})
        except ServerDown:
            pass
        self.cookies.clear()

    def admin(self, messages):
        return self.request("/api/assistant/admin", {"messages": messages})

    def campaign_options(self):
        return self.request("/api/assistant/admin/campaign-options", {})

    def campaign_text(self, segment, channel):
        return self.request("/api/assistant/admin/campaign-text", {"segment": segment, "channel": channel})

    def save_campaign(self, fields):
        return self.request("/api/assistant/admin/campaign", fields)
