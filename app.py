"""REFRESH · tek komutla çalışan sunucu.

Site /, CRM /admin, API /api altında sunulur.
Çalıştırma: python app.py
"""
import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory

from backend.api.forms import bp as forms_bp
from backend.db import init_db

ROOT = Path(__file__).resolve().parent
WEBSITE_DIR = ROOT / "website"
CRM_DIR = ROOT / "crm"

load_dotenv(ROOT / ".env")

app = Flask(__name__, static_folder=None)
# .env'de SECRET_KEY yoksa her açılışta geçici bir anahtar üretilir
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY") or os.urandom(32).hex()
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024  # form istekleri küçük olmalı


# ---------- API ----------
app.register_blueprint(forms_bp)


@app.get("/api/health")
def health():
    return jsonify(ok=True)


# ---------- CRM (/admin) ----------
@app.get("/admin")
@app.get("/admin/")
def crm_index():
    return send_from_directory(CRM_DIR, "index.html")


@app.get("/admin/<path:filename>")
def crm_files(filename):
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
    # Yalnızca bu bilgisayardan erişilir
    app.run(host="127.0.0.1", port=port, debug=False)
