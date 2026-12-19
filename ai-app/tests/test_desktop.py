"""Masaüstü uygulamasının istemci kodu ve kısayol betiği testleri.

Sahte yanıt veren küçük bir HTTP sunucusu ve geçici veritabanıyla çalışan gerçek Flask uygulaması kullanılır;
Gemini sahte istemciyle taklit edilir. Çalıştırma: python -m unittest discover -s ai-app/tests -v
"""
import importlib.util
import json
import socket
import sys
import threading
import unittest
from http.cookiejar import FileCookieJar
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from testenv import ORDER_ARGS, app, assistant_api, count, db, llm, resp, use_fake  # noqa: E402
from werkzeug.security import generate_password_hash  # noqa: E402
from werkzeug.serving import make_server  # noqa: E402

AI_APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AI_APP / "src"))
from refresh_desktop import client as client_mod  # noqa: E402
from refresh_desktop.client import GENERIC, SERVER_DOWN, Client, ServerDown  # noqa: E402


class FakeHandler(BaseHTTPRequestHandler):
    """Yola göre sabit yanıt verir; gelen çerezi ve gövdeyi kaydeder."""
    seen = []

    def log_message(self, *args):
        pass

    def _reply(self, status, body, ctype="application/json", cookie=None):
        raw = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        self.seen.append((self.path, self.headers.get("Cookie"), None))
        self._reply(200, '{"ok": true}')

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])) or b"{}")
        self.seen.append((self.path, self.headers.get("Cookie"), body))
        if self.path == "/login":
            self._reply(200, '{"ok": true}', cookie="session=abc123; HttpOnly; Path=/")
        elif self.path == "/busy":
            self._reply(503, '{"ok": false, "error": "Asistan şu an yanıt veremiyor, lütfen bize ulaşın."}')
        elif self.path == "/crash":
            self._reply(500, "<h1>Traceback</h1> File C:\\gizli\\yol\\app.py", ctype="text/html")
        else:
            self._reply(200, '{"ok": true, "reply": "Tamam"}')


class ClientWithFakeServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), FakeHandler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        FakeHandler.seen.clear()

    def test_json_post_and_cookie_kept_in_memory_only(self):
        c = Client(self.url)
        self.assertTrue(c.request("/login", {"a": 1})["ok"])
        c.request("/next", {})
        self.assertEqual(FakeHandler.seen[0][2], {"a": 1})
        self.assertEqual(FakeHandler.seen[1][1], "session=abc123")
        self.assertNotIsInstance(c.cookies, FileCookieJar)   # diske yazan çerez kabı değil

    def test_clients_do_not_share_cookies(self):
        a, b = Client(self.url), Client(self.url)
        a.request("/login", {})
        b.request("/next", {})
        self.assertIsNone(FakeHandler.seen[-1][1])

    def test_server_message_shown_on_503(self):
        j = Client(self.url).request("/busy", {})
        self.assertFalse(j["ok"])
        self.assertEqual(j["status"], 503)
        self.assertEqual(j["error"], "Asistan şu an yanıt veremiyor, lütfen bize ulaşın.")

    def test_500_gives_generic_message_without_details(self):
        j = Client(self.url).request("/crash", {})
        self.assertEqual(j["error"], GENERIC)
        self.assertNotIn("gizli", json.dumps(j))

    def test_health(self):
        self.assertTrue(Client(self.url).health()["ok"])

    def test_timeout_gives_generic_message(self):
        c = Client(self.url)
        with mock.patch.object(c._opener, "open", side_effect=socket.timeout()):
            j = c.request("/x", {})
        self.assertEqual((j["ok"], j["error"]), (False, GENERIC))

    def test_server_down_raises(self):
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
        s.close()   # bu porta artık kimse dinlemiyor
        with self.assertRaises(ServerDown):
            Client(f"http://127.0.0.1:{port}").health()

    def test_user_messages_have_no_technical_details(self):
        for msg in (SERVER_DOWN, GENERIC):
            for bad in ("\\", "/", "127.0.0.1", "Error", "Traceback"):
                if msg == SERVER_DOWN and bad == "/":
                    continue
                self.assertNotIn(bad, msg)


class ClientWithFlaskTests(unittest.TestCase):
    """Gerçek Flask uygulaması (geçici veritabanı + sahte Gemini) üzerinde uçtan uca."""

    @classmethod
    def setUpClass(cls):
        conn = db.get_connection()
        with conn:
            for email, role in (("yonetici@masaustu.test", "yonetici"), ("uretim@masaustu.test", "uretim")):
                conn.execute("INSERT OR IGNORE INTO admin_users (email, password_hash, role) VALUES (?, ?, ?)",
                             (email, generate_password_hash("deneme-sifre"), role))
        conn.close()
        cls.server = make_server("127.0.0.1", 0, app, threaded=True)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def setUp(self):
        assistant_api._hits.clear()

    def tearDown(self):
        llm._client = None

    def test_customer_chat_draft_and_confirm(self):
        c = Client(self.url)
        use_fake(resp(calls=[("siparis_taslagi_hazirla", ORDER_ARGS)]), resp("Özet hazır, Onayla'ya bas."))
        before = count("SELECT COUNT(*) FROM orders")
        j = c.customer([{"role": "user", "text": "2 tişört istiyorum"}])
        self.assertTrue(j["ok"])
        pid = j["pending_order"]["id"]
        self.assertEqual(count("SELECT COUNT(*) FROM orders"), before)   # model kaydetmez
        self.assertFalse(Client(self.url).confirm(pid)["ok"])           # başka oturum onaylayamaz
        done = c.confirm(pid)
        self.assertTrue(done["ok"])
        self.assertEqual(count("SELECT COUNT(*) FROM orders"), before + 1)

    def test_gemini_error_is_generic(self):
        use_fake(RuntimeError("C:\\gizli\\yol"), RuntimeError("tekrar"))
        j = Client(self.url).customer([{"role": "user", "text": "fiyat?"}])
        self.assertEqual(j["status"], 503)
        self.assertNotIn("gizli", j["error"])

    def test_admin_login_chat_and_logout(self):
        c = Client(self.url)
        self.assertEqual(c.admin([{"role": "user", "text": "Selam"}])["status"], 401)
        self.assertFalse(c.login("yonetici@masaustu.test", "yanlis")["ok"])
        self.assertTrue(c.login("yonetici@masaustu.test", "deneme-sifre")["ok"])
        self.assertTrue(c.campaign_options()["ok"])
        use_fake(resp("Bu hafta sakin geçti."))
        self.assertTrue(c.admin([{"role": "user", "text": "Bu hafta nasıl geçti?"}])["ok"])
        c.logout()
        self.assertEqual(c.campaign_options()["status"], 401)

    def test_other_roles_get_403(self):
        c = Client(self.url)
        c.login("uretim@masaustu.test", "deneme-sifre")
        self.assertEqual(c.campaign_options()["status"], 403)

    def test_admin_login_does_not_drop_customer_draft(self):
        """Uygulama iki sekme için ayrı istemci kullanır: yönetici girişi müşteri taslağını silmez."""
        customer, admin = Client(self.url), Client(self.url)
        use_fake(resp(calls=[("siparis_taslagi_hazirla", ORDER_ARGS)]), resp("Özet hazır."))
        pid = customer.customer([{"role": "user", "text": "sipariş"}])["pending_order"]["id"]
        admin.login("yonetici@masaustu.test", "deneme-sifre")
        self.assertTrue(customer.request("/api/assistant/customer/pending", {"pending_id": pid})["ok"])


class ShortcutScriptTests(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location("kisayol", AI_APP / "kisayol_olustur.py")
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)

    def test_uses_venv_when_present(self):
        with TemporaryDirectory() as tmp:
            exe = Path(tmp) / ".venv" / "Scripts" / "pythonw.exe"
            exe.parent.mkdir(parents=True)
            exe.touch()
            self.mod.ROOT = Path(tmp)
            self.assertEqual(self.mod.find_pythonw(), (exe, ".venv"))

    def test_falls_back_to_system_python_without_venv(self):
        with TemporaryDirectory() as tmp:
            system = Path(tmp) / "Python" / "pythonw.exe"
            system.parent.mkdir()
            system.touch()
            self.mod.ROOT = Path(tmp) / "proje"
            with mock.patch.object(self.mod.sys, "executable", str(system.with_name("python.exe"))):
                self.assertEqual(self.mod.find_pythonw(), (system, "bilgisayardaki Python"))

    def test_clear_message_when_no_python(self):
        with TemporaryDirectory() as tmp:
            self.mod.ROOT = Path(tmp)
            with mock.patch.object(self.mod.sys, "executable", str(Path(tmp) / "python.exe")), \
                 mock.patch.object(self.mod.shutil, "which", return_value=None), \
                 mock.patch.object(self.mod.sys, "platform", "win32"), \
                 mock.patch("builtins.print") as out:
                self.assertEqual(self.mod.main(), 1)
        self.assertIn("pythonw bulunamadı", out.call_args[0][0])

    def test_no_hard_coded_paths(self):
        for f in (AI_APP / "kisayol_olustur.py", AI_APP / "src" / "refresh_asistan.pyw",
                  Path(client_mod.__file__), Path(client_mod.__file__).with_name("app.py")):
            text = f.read_text(encoding="utf-8")
            for bad in (":\\", "Users\\", "Users/", "\\Masaüstü", "/Masaüstü", "OneDrive\\", "OneDrive/"):
                self.assertNotIn(bad, text, f"{f.name}: {bad}")


if __name__ == "__main__":
    unittest.main()
