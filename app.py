"""REFRESH · tek komutla çalışan sunucu.

Site /, CRM /admin, API /api altında sunulur.
Çalıştırma: python app.py
"""
import sys
for _s in (sys.stdout, sys.stderr): _s.reconfigure(encoding="utf-8", errors="replace") if hasattr(_s, "reconfigure") else None  # Windows konsolunda Türkçe karakter ve simgeler çökmesin
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from datetime import timedelta

from flask import Flask, jsonify, redirect, request, send_from_directory

from backend.api.admin import bp as admin_bp, is_logged_in
import backend.api.crm_analytics  # noqa: F401  (CRM uç noktaları admin_bp'ye eklenir)
import backend.api.crm_campaigns  # noqa: F401
import backend.api.crm_customers  # noqa: F401
import backend.api.crm_messages  # noqa: F401
import backend.api.crm_segments  # noqa: F401
from backend.api.assistant import bp as assistant_bp
from backend.api.forms import bp as forms_bp
from backend.db import init_db

ROOT = Path(__file__).resolve().parent
WEBSITE_DIR = ROOT / "website"
CRM_DIR = ROOT / "crm"

load_dotenv(ROOT / ".env")

app = Flask(__name__, static_folder=None)
# Geliştirme modu yalnızca .env'de FLASK_DEBUG=1 ise: kod değişince sunucu kendini yeniden başlatır.
# Sunumda ve teslimde 0 kalır (hata sayfası ayrıntı göstermez).
app.config["DEV_MODE"] = os.getenv("FLASK_DEBUG", "0") == "1"
# .env'de SECRET_KEY yoksa ya da boşsa her açılışta geçici bir anahtar üretilir (oturumlar yeniden başlatınca düşer)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "").strip() or os.urandom(32).hex()
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024  # form istekleri küçük olmalı
# Oturum çerezi: JavaScript okuyamaz, başka siteden gelen isteklerde gönderilmez, 8 saat geçerli
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
                  PERMANENT_SESSION_LIFETIME=timedelta(hours=8))


# ---------- API ----------
app.register_blueprint(forms_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(assistant_bp)


@app.get("/api/health")
def health():
    # Masaüstü uygulaması geliştirme modu uyarısını bu alana göre gösterir
    return jsonify(ok=True, debug=app.config["DEV_MODE"])


# ---------- Geliştirme modu uyarısı ----------
DEV_BANNER = ('<div role="alert" style="position:sticky;top:0;z-index:2147483647;background:#B42318;'
              'color:#fff;font:700 15px/1.4 system-ui,sans-serif;text-align:center;padding:8px 12px;'
              'letter-spacing:.06em">GELİŞTİRME MODU AÇIK</div>')
BODY_TAG = re.compile(r"<body[^>]*>", re.IGNORECASE)


@app.after_request
def dev_banner(response):
    """FLASK_DEBUG açıkken site ve CRM sayfalarının en üstüne kırmızı şerit ekler; kapalıyken hiç dokunmaz."""
    if not app.config["DEV_MODE"] or response.status_code != 200 or response.mimetype != "text/html":
        return response
    response.direct_passthrough = False
    html = response.get_data(as_text=True)
    match = BODY_TAG.search(html)
    if match:
        response.set_data(html[:match.end()] + DEV_BANNER + html[match.end():])
    return response


# ---------- CRM (/admin) ----------
@app.get("/admin")
@app.get("/admin/")
def crm_index():
    if not is_logged_in():
        return redirect("/admin/login")
    return send_from_directory(CRM_DIR, "index.html")


@app.get("/admin/login")
def crm_login():
    if is_logged_in():
        return redirect("/admin")
    return send_from_directory(CRM_DIR, "login.html")


@app.get("/admin/<path:filename>")
def crm_files(filename):
    # Yalnızca stil, betik ve görsel dosyaları; sayfalar yukarıdaki yollarla açılır
    if filename.endswith(".html"):
        return redirect("/admin")
    return send_from_directory(CRM_DIR, filename)


# ---------- Web sitesi (/) ----------
@app.get("/")
def site_index():
    return send_from_directory(WEBSITE_DIR, "index.html")


@app.get("/<path:filename>")
def site_files(filename):
    return send_from_directory(WEBSITE_DIR, filename)


# ---------- Hatalar ----------
@app.errorhandler(404)
def not_found(_err):
    if request.path.startswith("/api/"):
        return jsonify(ok=False, error="İstenen API adresi bulunamadı."), 404
    return "Sayfa bulunamadı.", 404


@app.errorhandler(500)
def server_error(_err):
    if request.path.startswith("/api/"):
        return jsonify(ok=False, error="Sunucuda beklenmeyen bir hata oluştu."), 500
    return "Sunucuda beklenmeyen bir hata oluştu.", 500


if __name__ == "__main__":
    init_db()
    port = int(os.getenv("PORT", "5000"))
    dev = app.config["DEV_MODE"]
    # Yalnızca bu bilgisayardan erişilir
    app.run(host="127.0.0.1", port=port, debug=dev, use_reloader=dev)
