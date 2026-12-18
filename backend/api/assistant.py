"""REFRESH Asistan uç noktaları (/api/assistant). Çekirdek ai-app/src/refresh_ai içinde."""
import sys
import time
from pathlib import Path

from flask import Blueprint, jsonify, request

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ai-app" / "src"))
from refresh_ai import customer, llm  # noqa: E402

bp = Blueprint("assistant", __name__, url_prefix="/api/assistant")

RATE_LIMIT, RATE_WINDOW = 30, 10 * 60   # bir IP'den 10 dakikada en fazla 30 mesaj (kota koruması)
_hits = {}                              # ip → istek zamanları


def _rate_limited():
    ip, now = request.remote_addr or "?", time.time()
    hits = [t for t in _hits.get(ip, []) if now - t < RATE_WINDOW]
    hits.append(now)
    _hits[ip] = hits
    return len(hits) > RATE_LIMIT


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
        result = customer.reply(data.get("messages"))
    except ValueError:
        return jsonify(ok=False, error="Bir mesaj yaz."), 400
    except llm.AssistantUnavailable:
        return jsonify(ok=False, error=llm.FALLBACK), 503
    return jsonify(ok=True, **result)


@bp.post("/customer/confirm")
def customer_confirm():
    data = request.get_json(silent=True) or {}
    ok, result = customer.confirm_order(data.get("pending_id"), data.get("kvkk") is True)
    if not ok:
        return jsonify(ok=False, error="Sipariş kaydedilemedi.", errors=result), 400
    return jsonify(
        ok=True, **result,
        message=f"Talebin alındı. Sipariş no: {result['order_no']}. Onay için seni telefonla arayacağız.",
    ), 201
