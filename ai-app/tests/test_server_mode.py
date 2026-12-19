"""Sunucu ayarları: yalnızca 127.0.0.1'de dinleme ve geliştirme modu uyarısı.

Çalıştırma: python -m unittest discover -s ai-app/tests -v
"""
import os
import runpy
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from testenv import ROOT, app  # noqa: E402

BANNER = "GELİŞTİRME MODU AÇIK"


class ListenAddressTests(unittest.TestCase):
    def test_python_app_py_listens_only_on_localhost(self):
        for flag in ("0", "1"):
            with mock.patch.dict(os.environ, {"FLASK_DEBUG": flag}), mock.patch("flask.Flask.run") as run:
                runpy.run_path(str(ROOT / "app.py"), run_name="__main__")
            self.assertEqual(run.call_args.kwargs["host"], "127.0.0.1", f"FLASK_DEBUG={flag}")
            self.assertEqual(run.call_args.kwargs["debug"], flag == "1")


class DevBannerTests(unittest.TestCase):
    PAGES = ("/", "/urunler.html", "/kvkk.html", "/admin/login")

    def setUp(self):
        self.c = app.test_client()
        self.old = app.config["DEV_MODE"]

    def tearDown(self):
        app.config["DEV_MODE"] = self.old

    def test_banner_on_every_page_when_debug(self):
        app.config["DEV_MODE"] = True
        for page in self.PAGES:
            html = self.c.get(page).get_data(as_text=True)
            self.assertIn(BANNER, html, page)
            self.assertLess(html.index(BANNER), html.lower().index("<body") + 300, page)   # en üstte

    def test_no_banner_when_debug_off(self):
        app.config["DEV_MODE"] = False
        for page in self.PAGES:
            self.assertNotIn(BANNER, self.c.get(page).get_data(as_text=True), page)

    def test_banner_not_added_to_api_or_css(self):
        app.config["DEV_MODE"] = True
        self.assertNotIn(BANNER, self.c.get("/api/health").get_data(as_text=True))
        self.assertNotIn(BANNER, self.c.get("/css/tokens.css").get_data(as_text=True))

    def test_health_reports_only_debug_flag(self):
        for flag in (True, False):
            app.config["DEV_MODE"] = flag
            self.assertEqual(self.c.get("/api/health").get_json(), {"ok": True, "debug": flag})


class SecretKeyTests(unittest.TestCase):
    """SECRET_KEY boşsa ya da yoksa uygulama çökmez; geçici rastgele bir anahtarla çalışır."""

    def load_app(self, env):
        with mock.patch.dict(os.environ, env), mock.patch("dotenv.load_dotenv"):
            if "SECRET_KEY" not in env:
                os.environ.pop("SECRET_KEY", None)
            return runpy.run_path(str(ROOT / "app.py"), run_name="app_secret_test")["app"]

    def test_empty_or_missing_key_gets_temporary_key(self):
        keys = []
        for env in ({"SECRET_KEY": ""}, {"SECRET_KEY": "   "}, {}):
            new_app = self.load_app(env)
            key = new_app.config["SECRET_KEY"]
            self.assertEqual(len(key), 64, env)
            keys.append(key)
            client = new_app.test_client()
            with client.session_transaction() as s:   # imzalı oturum çerezi bu anahtarla çalışmalı
                s["deneme"] = 1
            self.assertEqual(client.get("/api/health").status_code, 200)
        self.assertEqual(len(set(keys)), 3)   # her açılışta farklı

    def test_given_key_is_used(self):
        self.assertEqual(self.load_app({"SECRET_KEY": "sabit-deneme-anahtari"}).config["SECRET_KEY"],
                         "sabit-deneme-anahtari")


if __name__ == "__main__":
    unittest.main()
