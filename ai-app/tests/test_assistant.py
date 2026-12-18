"""REFRESH Asistan otomatik testleri. Gemini sahte istemciyle taklit edilir: kota harcanmaz, ağa çıkılmaz.

Çalıştırma (proje kökünden): python -m unittest discover -s ai-app/tests -v
Testler şemadan kurulan geçici bir veritabanında çalışır; database/refresh.db'ye dokunmaz.
"""
import os
import sqlite3
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import backend.db as db  # noqa: E402

_tmp = tempfile.TemporaryDirectory()
db.DB_PATH = Path(_tmp.name) / "test.db"
db.init_db()

import backend.services.mailer as mailer  # noqa: E402
mailer.notify_studio = lambda *a, **k: None   # testte e-posta gönderilmez

from app import app  # noqa: E402
from backend.api import assistant as assistant_api  # noqa: E402
from refresh_ai import customer, llm  # noqa: E402

SECRET = "GIZLI-ANAHTAR-DENEME-123"


def _day():
    d = date.today() + timedelta(days=2)
    return (d + timedelta(days=1) if d.weekday() == 6 else d).isoformat()


ORDER_ARGS = {"urun_id": 1, "adet": 2, "tarih": _day(), "saat": "11:00", "musteri_tipi": "ogrenci",
              "fikir_notu": "Kulüp logosu", "ad": "Test Kullanıcı", "telefon": "0500 000 00 00",
              "eposta": "test@ornek.test"}


def resp(text=None, calls=None):
    """Gemini yanıtını taklit eder."""
    fcs = [SimpleNamespace(name=n, args=a) for n, a in (calls or [])]
    return SimpleNamespace(text=text, function_calls=fcs or None,
                           candidates=[SimpleNamespace(content="model-turn")])


class FakeModels:
    def __init__(self, script):
        self.script, self.calls = list(script), []

    def generate_content(self, model, contents, config):
        self.calls.append(contents)
        item = self.script.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


def use_fake(*script):
    fake = SimpleNamespace(models=FakeModels(script))
    llm._client = fake
    return fake.models


def count(sql, *args):
    conn = sqlite3.connect(db.DB_PATH)
    try:
        return conn.execute(sql, args).fetchone()[0]
    finally:
        conn.close()


class CustomerAssistantTests(unittest.TestCase):
    def setUp(self):
        self.c = app.test_client()
        assistant_api._hits.clear()

    def tearDown(self):
        llm._client = None

    def ask(self, text="Merhaba", history=()):
        return self.c.post("/api/assistant/customer",
                           json={"messages": [*history, {"role": "user", "text": text}]})

    def test_prices_come_from_database(self):
        self.assertIn("[1] Tişört baskı: 350 TL", customer.system_prompt())
        conn = db.get_connection()
        with conn:
            conn.execute("UPDATE products SET current_price_kurus = 37500 WHERE product_id = 1")
        conn.close()
        try:
            self.assertIn("[1] Tişört baskı: 375 TL", customer.system_prompt())
        finally:
            conn = db.get_connection()
            with conn:
                conn.execute("UPDATE products SET current_price_kurus = 35000 WHERE product_id = 1")
            conn.close()

    def test_knowledge_file_has_no_prices(self):
        text = customer.KNOWLEDGE.read_text(encoding="utf-8")
        self.assertNotRegex(text, r"\d+\s*TL")

    def test_plain_reply_and_history_limit(self):
        fake = use_fake(resp("Tişört baskı 350 TL."))
        history = [{"role": r, "text": f"m{i}"} for i in range(14) for r in ("user", "assistant")][:14]
        r = self.ask("Tişört kaç para?", history)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["reply"], "Tişört baskı 350 TL.")
        self.assertIsNone(r.get_json()["pending_order"])
        self.assertLessEqual(len(fake.calls[0]), llm.MAX_HISTORY)

    def test_draft_does_not_save_and_confirm_saves(self):
        before = count("SELECT COUNT(*) FROM orders")
        use_fake(resp(calls=[("siparis_taslagi_hazirla", ORDER_ARGS)]), resp("Özet hazır, Onayla'ya bas."))
        r = self.ask("Siparişi hazırla").get_json()
        p = r["pending_order"]
        self.assertEqual(p["total"], "700 TL")
        self.assertEqual(count("SELECT COUNT(*) FROM orders"), before, "taslak kayıt yapmamalı")

        bad = self.c.post("/api/assistant/customer/confirm", json={"pending_id": p["id"], "kvkk": False})
        self.assertIn("kvkk", bad.get_json()["errors"])
        self.assertEqual(bad.status_code, 400)
        ok = self.c.post("/api/assistant/customer/confirm", json={"pending_id": p["id"], "kvkk": True})
        self.assertEqual(ok.status_code, 201)
        order_id = int(ok.get_json()["order_no"][2:])
        self.assertEqual(count("SELECT COUNT(*) FROM orders WHERE order_id = ? AND sales_channel = 'asistan' "
                               "AND order_status = 'beklemede' AND is_synthetic = 0", order_id), 1)
        again = self.c.post("/api/assistant/customer/confirm", json={"pending_id": p["id"], "kvkk": True})
        self.assertEqual(again.status_code, 404, "taslak yalnızca bir kez kaydedilir")

    def test_model_cannot_save_order(self):
        before = count("SELECT COUNT(*) FROM orders")
        fake = use_fake(resp(calls=[("siparis_kaydet", ORDER_ARGS)]), resp("Kaydedemedim."))
        r = self.ask("Siparişimi kaydet").get_json()
        self.assertIsNone(r["pending_order"])
        self.assertEqual(count("SELECT COUNT(*) FROM orders"), before)
        self.assertEqual(len(fake.calls), 2)

    def test_invalid_draft_returns_errors_to_model(self):
        fake = use_fake(resp(calls=[("siparis_taslagi_hazirla", {**ORDER_ARGS, "urun_id": 3, "adet": 5})]),
                        resp("Kulüp tişörtü en az 10 adet."))
        r = self.ask("5 kulüp tişörtü").get_json()
        self.assertIsNone(r["pending_order"])
        tool_reply = fake.calls[1][-1].parts[0].function_response.response
        self.assertEqual(tool_reply["durum"], "hata")
        self.assertIn("quantity", tool_reply["hatalar"])

    def test_gemini_error_is_generic_and_not_logged(self):
        use_fake(RuntimeError(f"quota exceeded key={SECRET}"))
        with self.assertLogs("refresh_ai", level="WARNING") as logs:
            r = self.ask()
        self.assertEqual(r.status_code, 503)
        self.assertEqual(r.get_json()["error"], llm.FALLBACK)
        self.assertNotIn(SECRET, r.get_data(as_text=True))
        self.assertNotIn(SECRET, "\n".join(logs.output))

    def test_missing_key_gives_generic_message(self):
        llm._client = None
        with mock.patch.dict(os.environ):
            os.environ.pop("GEMINI_API_KEY", None)
            r = self.ask()
        self.assertEqual(r.status_code, 503)
        self.assertEqual(r.get_json()["error"], llm.FALLBACK)

    def test_retries_once_on_server_error(self):
        from google.genai import errors
        fake = use_fake(errors.ServerError(503, {}), resp("İkinci denemede yanıt."))
        r = self.ask()
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(fake.calls), 2)
        self.assertEqual(len(assistant_api._hits["127.0.0.1"]), 1, "tekrar hız sayacına ikinci kez yazılmamalı")

    def test_retries_once_on_timeout_then_generic_error(self):
        class ReadTimeout(Exception):
            pass
        fake = use_fake(ReadTimeout(), ReadTimeout(), resp("kullanılmamalı"))
        r = self.ask()
        self.assertEqual(r.status_code, 503)
        self.assertEqual(r.get_json()["error"], llm.FALLBACK)
        self.assertEqual(len(fake.calls), 2, "yalnızca bir kez tekrar denenmeli")

    def test_no_retry_on_client_error(self):
        from google.genai import errors
        fake = use_fake(errors.ClientError(400, {}), resp("kullanılmamalı"))
        self.assertEqual(self.ask().status_code, 503)
        self.assertEqual(len(fake.calls), 1)

    def test_pending_card_can_be_restored(self):
        use_fake(resp(calls=[("siparis_taslagi_hazirla", ORDER_ARGS)]), resp("Özet hazır."))
        pid = self.ask("Siparişi hazırla").get_json()["pending_order"]["id"]
        r = self.c.post("/api/assistant/customer/pending", json={"pending_id": pid})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["pending_order"]["total"], "700 TL")
        # okumak taslağı tüketmez; onaydan sonra artık geri gelmez
        self.assertEqual(self.c.post("/api/assistant/customer/confirm",
                                     json={"pending_id": pid, "kvkk": True}).status_code, 201)
        gone = self.c.post("/api/assistant/customer/pending", json={"pending_id": pid})
        self.assertEqual(gone.status_code, 404)
        self.assertIn("süresi doldu", gone.get_json()["errors"]["pending_id"])

    def test_draft_belongs_to_its_browser_session(self):
        use_fake(resp(calls=[("siparis_taslagi_hazirla", ORDER_ARGS)]), resp("Özet hazır."))
        pid = self.ask("Siparişi hazırla").get_json()["pending_order"]["id"]
        self.assertGreaterEqual(len(pid), 20, "kimlik uzun ve rastgele olmalı")
        other = app.test_client()                       # başka tarayıcı: ayrı çerez
        missing = other.post("/api/assistant/customer/pending", json={"pending_id": "yok-boyle-bir-kimlik"})
        peek = other.post("/api/assistant/customer/pending", json={"pending_id": pid})
        conf = other.post("/api/assistant/customer/confirm", json={"pending_id": pid, "kvkk": True})
        for r in (peek, conf):
            self.assertEqual(r.status_code, 404)
            self.assertEqual(r.get_json(), missing.get_json(), "taslak varmış gibi bilgi vermemeli")
            self.assertNotIn("Test Kullanıcı", r.get_data(as_text=True))
        # başka oturumun denemesi taslağı tüketmez; sahibi hâlâ onaylayabilir
        self.assertEqual(self.c.post("/api/assistant/customer/confirm",
                                     json={"pending_id": pid, "kvkk": True}).status_code, 201)

    def test_product_list_sorted_by_price_with_category(self):
        lines = customer.product_list().splitlines()
        self.assertTrue(lines[0].startswith("1. [8] Sticker seti (20 adet): 90 TL"), lines[0])
        self.assertIn("kategori: Kâğıt baskı", lines[0])
        prices = [int(l.split(": ")[1].split(" TL")[0].replace(".", "")) for l in lines]
        self.assertEqual(prices, sorted(prices))

    def test_requires_json_and_message(self):
        self.assertEqual(self.c.post("/api/assistant/customer", data="x").status_code, 415)
        self.assertEqual(self.c.post("/api/assistant/customer", json={"messages": []}).status_code, 400)


class SiteOrderFormTests(unittest.TestCase):
    """Ortak doğrulamaya geçişten sonra site formu eskisi gibi çalışmalı."""

    def test_site_form(self):
        c = app.test_client()
        body = {"name": "Test Kullanıcı", "phone": "0500 000 00 00", "email": "test@ornek.test",
                "customer_type": "ogrenci", "product_id": 1, "quantity": 2, "date": _day(),
                "time": "11:00", "kvkk": True}
        r = c.post("/api/orders", json=body)
        self.assertEqual(r.status_code, 201)
        order_id = int(r.get_json()["order_no"][2:])
        self.assertEqual(count("SELECT COUNT(*) FROM orders WHERE order_id = ? AND sales_channel = 'web_form'",
                               order_id), 1)
        self.assertEqual(c.post("/api/orders", json={**body, "kvkk": False}).status_code, 400)
        r = c.post("/api/orders", json={**body, "product_id": 3, "quantity": 5})
        self.assertIn("quantity", r.get_json()["errors"])


if __name__ == "__main__":
    unittest.main()
