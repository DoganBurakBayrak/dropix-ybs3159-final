"""Gemini çağrısı. Anahtar yalnızca ortam değişkeninden okunur; hata ayrıntısı dışarı verilmez."""
import logging
import os
import time

log = logging.getLogger("refresh_ai")

DEFAULT_MODEL = "gemini-3.5-flash-lite"
MAX_HISTORY = 10          # modele giden en fazla mesaj
MAX_TOOL_ROUNDS = 3       # bir yanıtta en fazla araç turu
TOTAL_SECONDS = 27        # bir istek için toplam süre; site penceresi 30 sn sonra vazgeçer
MIN_RETRY_SECONDS = 4     # tekrar için en az bu kadar süre kalmalı
FALLBACK = "Asistan şu an yanıt veremiyor, lütfen bize ulaşın."

_client = None            # testler sahte bir istemciyle değiştirir


class AssistantUnavailable(Exception):
    """Gemini'ye ulaşılamadı (anahtar yok, kota, ağ ya da model hatası)."""


def _get_client():
    global _client
    if _client is None:
        key = os.getenv("GEMINI_API_KEY")
        if not key:
            raise AssistantUnavailable()
        from google import genai
        from google.genai import types
        _client = genai.Client(api_key=key)
    return _client


def trim_history(messages):
    """İstemciden gelen geçmişi temizler: son 10 mesaj, user/assistant rolleri, ilk mesaj kullanıcıdan."""
    clean = []
    for m in messages if isinstance(messages, list) else []:
        if not isinstance(m, dict):
            continue
        role, text = m.get("role"), m.get("text")
        if role in ("user", "assistant") and isinstance(text, str) and text.strip():
            clean.append({"role": role, "text": text.strip()[:1000]})
    clean = clean[-MAX_HISTORY:]
    while clean and clean[0]["role"] != "user":
        clean.pop(0)
    return clean


def _transient(e):
    """Geçici hata mı: Gemini 5xx ya da zaman aşımı."""
    from google.genai import errors
    return isinstance(e, (errors.ServerError, TimeoutError)) or "Timeout" in type(e).__name__


def _generate(client, model, contents, config, deadline, budget):
    """Tek model çağrısı; 5xx ya da zaman aşımında, süre yetiyorsa bir kez daha dener.

    budget: isteğin kalan tekrar hakkı (istek başına bir kez, araç turları dahil).
    """
    from google.genai import types
    while True:
        left = deadline - time.monotonic()
        try:
            cfg = config.model_copy(update={"http_options": types.HttpOptions(timeout=int(max(left, 1) * 1000))})
            return client.models.generate_content(model=model, contents=contents, config=cfg)
        except Exception as e:
            if budget["retries"] < 1 or not _transient(e) or deadline - time.monotonic() < MIN_RETRY_SECONDS:
                raise
            budget["retries"] -= 1
            log.warning("Asistan: geçici Gemini hatası (%s), bir kez daha deneniyor.", type(e).__name__)


def chat(system, history, functions=(), handler=None):
    """Sohbeti Gemini'ye gönderir, araç çağrılarını handler(ad, argümanlar) ile yürütür, metin döndürür.

    Her türlü hata AssistantUnavailable olarak yükselir; ayrıntı loga yazılmaz.
    """
    try:
        from google.genai import types
        client = _get_client()
        config = types.GenerateContentConfig(
            system_instruction=system,
            temperature=0.3,
            tools=[types.Tool(function_declarations=list(functions))] if functions else None,
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        )
        contents = [
            types.Content(role="user" if m["role"] == "user" else "model", parts=[types.Part(text=m["text"])])
            for m in history
        ]
        model = os.getenv("GEMINI_MODEL") or DEFAULT_MODEL
        deadline, budget = time.monotonic() + TOTAL_SECONDS, {"retries": 1}
        for _ in range(MAX_TOOL_ROUNDS + 1):
            resp = _generate(client, model, contents, config, deadline, budget)
            calls = resp.function_calls or []
            if not calls:
                text = (resp.text or "").strip()
                if not text:
                    raise ValueError
                return text
            contents.append(resp.candidates[0].content)
            contents.append(types.Content(role="user", parts=[
                types.Part.from_function_response(name=c.name, response=handler(c.name, dict(c.args or {})))
                for c in calls
            ]))
        raise ValueError
    except AssistantUnavailable:
        log.warning("Asistan: Gemini anahtarı tanımlı değil.")
        raise
    except Exception as e:
        # Yalnızca hata türü yazılır; mesaj, anahtar ya da istem metni loga girmez
        log.warning("Asistan: Gemini yanıt üretemedi (%s).", type(e).__name__)
        raise AssistantUnavailable() from None


def generate_json(system, prompt, schema):
    """Tek istekle yapılandırılmış çıktı (JSON) ister; sözlük döndürür. Araç yok, sohbet geçmişi yok.

    Hata durumları chat() ile aynı: her şey AssistantUnavailable olarak yükselir, ayrıntı loga yazılmaz.
    """
    import json
    try:
        from google.genai import types
        client = _get_client()
        config = types.GenerateContentConfig(
            system_instruction=system,
            temperature=0.4,
            response_mime_type="application/json",
            response_json_schema=schema,
        )
        model = os.getenv("GEMINI_MODEL") or DEFAULT_MODEL
        deadline, budget = time.monotonic() + TOTAL_SECONDS, {"retries": 1}
        resp = _generate(client, model, prompt, config, deadline, budget)
        data = json.loads(resp.text or "")
        if not isinstance(data, dict):
            raise ValueError
        return data
    except AssistantUnavailable:
        log.warning("Asistan: Gemini anahtarı tanımlı değil.")
        raise
    except Exception as e:
        log.warning("Asistan: Gemini yanıt üretemedi (%s).", type(e).__name__)
        raise AssistantUnavailable() from None
