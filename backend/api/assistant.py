"""Dropix Asistan uç noktaları (/api/assistant). Çekirdek ai-app/src/dropix_ai içinde."""
import secrets
import sys
import time
from pathlib import Path

from flask import Blueprint, jsonify, request, session

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ai-app" / "src"))
from backend.api.admin import ROLES, effective_role, is_logged_in  # noqa: E402
from dropix_ai import admin as admin_ai, customer, llm  # noqa: E402

bp = Blueprint("assistant", __name__, url_prefix="/api/assistant")

ADMIN_ROLES = ("yonetici", "pazarlama")   # yönetici asistanını kullanabilen roller
RATE_LIMIT, RATE_WINDOW = 30, 10 * 60   # bir IP'den 10 dakikada en fazla 30 mesaj (kota koruması)
_hits = {}                              # ip → istek zamanları


def _rate_limited():
    ip, now = request.remote_addr or "?", time.time()
    hits = [t for t in _hits.get(ip, []) if now - t < RATE_WINDOW]
    hits.append(now)
    _hits[ip] = hits
    return len(hits) > RATE_LIMIT


def _owner(create=False):
    """Tarayıcı oturumunun asistan kimliği (imzalı Flask oturum çerezinde). Taslaklar buna bağlanır."""
    if create and "ast_sid" not in session:
        session["ast_sid"] = secrets.token_urlsafe(16)
    return session.get("ast_sid")


def _not_found():
    return jsonify(ok=False, error="Sipariş özeti bulunamadı.", errors={"pending_id": customer.NOT_FOUND}), 404


@bp.before_request
def json_only():
    if not request.is_json:
        return jsonify(ok=False, error="İstek JSON olmalı."), 415
    return None


@bp.post("/customer")
def customer_chat():
    if _rate_limited():
        return jsonify(ok=False, error="Çok fazla mesaj gönderdin, birkaç dakika sonra tekrar dene."), 429
    data = request.get_json(silent=True) or {}
    try:
        result = customer.reply(data.get("messages"), _owner(create=True))
    except ValueError:
        return jsonify(ok=False, error="Bir mesaj yaz."), 400
    except llm.AssistantUnavailable:
        return jsonify(ok=False, error=llm.FALLBACK), 503
    return jsonify(ok=True, **result)


@bp.post("/customer/confirm")
def customer_confirm():
    data = request.get_json(silent=True) or {}
    ok, result = customer.confirm_order(data.get("pending_id"), data.get("kvkk") is True, _owner())
    if not ok and "pending_id" in result:
        return _not_found()
    if not ok:
        return jsonify(ok=False, error="Sipariş kaydedilemedi.", errors=result), 400
    return jsonify(
        ok=True, **result,
        message=f"Talebin alındı. Sipariş no: {result['order_no']}. Onay için seni telefonla arayacağız.",
    ), 201


@bp.post("/customer/pending")
def customer_pending():
    """Sayfa değişince sipariş özeti kartını geri getirmek için."""
    data = request.get_json(silent=True) or {}
    order = customer.peek_pending(data.get("pending_id"), _owner())
    if not order:
        return _not_found()
    return jsonify(ok=True, pending_order=order)


# ---------- Yönetici asistanı ----------
def _admin_guard():
    """Giriş yoksa 401, rol yönetici ya da pazarlama değilse 403; uygunsa None."""
    if not is_logged_in():
        return jsonify(ok=False, error="Bu işlem için giriş yapmalısın."), 401
    if effective_role() not in ADMIN_ROLES:
        return jsonify(ok=False, error="Bu işlem için yetkin yok."), 403
    return None


@bp.post("/admin")
def admin_chat():
    denied = _admin_guard()
    if denied:
        return denied
    if _rate_limited():
        return jsonify(ok=False, error="Çok fazla mesaj gönderdin, birkaç dakika sonra tekrar dene."), 429
    data = request.get_json(silent=True) or {}
    role = effective_role()
    try:
        result = admin_ai.reply(data.get("messages"), ROLES[role][0], ROLES[role][1])
    except ValueError:
        return jsonify(ok=False, error="Bir mesaj yaz."), 400
    except llm.AssistantUnavailable:
        return jsonify(ok=False, error=llm.FALLBACK), 503
    return jsonify(ok=True, **result)


@bp.post("/admin/campaign-options")
def admin_campaign_options():
    denied = _admin_guard()
    if denied:
        return denied
    return jsonify(ok=True, targets=admin_ai.campaign_targets())


@bp.post("/admin/campaign-text")
def admin_campaign_text():
    """'Metni yaz' butonu: Gemini'den JSON metin ister, kaydetmez."""
    denied = _admin_guard()
    if denied:
        return denied
    data = request.get_json(silent=True) or {}
    if admin_ai.other_channel(data):
        return jsonify(ok=False, error="Kampanyalar yalnızca e-posta ile hazırlanır."), 400
    if _rate_limited():
        return jsonify(ok=False, error="Çok fazla istek gönderdin, birkaç dakika sonra tekrar dene."), 429
    try:
        result = admin_ai.write_campaign(data.get("segment"))
    except ValueError:
        return jsonify(ok=False, error="Segment seç."), 400
    except llm.AssistantUnavailable:
        return jsonify(ok=False, error=llm.FALLBACK), 503
    return jsonify(ok=True, campaign=result)


@bp.post("/admin/campaign")
def admin_save_campaign():
    """'Taslak olarak kaydet' butonu: kullanıcının isteğiyle; model bu adresi çağıramaz."""
    denied = _admin_guard()
    if denied:
        return denied
    ok, result = admin_ai.save_campaign(request.get_json(silent=True) or {})
    if not ok:
        return jsonify(ok=False, error="Taslak kaydedilemedi.", errors=result), 400
    return jsonify(ok=True, **result, message="Taslak Kampanyalar ekranına kaydedildi."), 201
