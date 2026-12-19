"""Yönetici asistanı testleri (sahte Gemini): yetki, veri gizliliği, sayı doğrulama, kampanya taslağı."""
import json
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from testenv import app, assistant_api, count, db, llm, resp, use_fake  # noqa: E402

from refresh_ai import admin as admin_ai  # noqa: E402

PEOPLE = [("Müşteri 9001", "m9001@ornek.test", "0500 000 90 01"),
          ("Müşteri 9002", "m9002@ornek.test", "0500 000 90 02"),
          ("Müşteri 9003", "m9003@ornek.test", "0500 000 90 03")]
NOTE = "GIZLI-NOT-annemin-dogum-gunu"

GEMINI_JSON = {"sms": "Merhaba, bir süredir görüşemedik. Fikrini getir, REFRESH'te birlikte tasarlayıp aynı gün basalım.",
               "email_konu": "Fikrin hâlâ aklında mı?",
               "email_metin": "Merhaba, bir süredir görüşemedik. Aklındaki fikri stüdyoya getir, yapay zekâ ile "
                              "birlikte tasarlayalım. Kupa 180 TL, tişört baskı 350 TL. 16:00'ya kadar gelirsen aynı gün hazır."}
SAVE = {"segment": "soguyan", "channel": "ikisi", "name": "Soğuyan · deneme", "sms": GEMINI_JSON["sms"],
        "email_subject": GEMINI_JSON["email_konu"], "email_text": GEMINI_JSON["email_metin"]}


def setUpModule():
    """Geçici veritabanına kişisel bilgisi olan birkaç müşteri ve teslim edilmiş sipariş ekler."""
    conn = db.get_connection()
    with conn:
        for i, (name, email, phone) in enumerate(PEOPLE):
            cid = conn.execute("INSERT INTO customers (display_name, email, phone, created_at) VALUES (?, ?, ?, ?)",
                               (name, email, phone, "2025-01-01 10:00:00")).lastrowid
            when = (datetime.now() - timedelta(days=150 + i)).strftime("%Y-%m-%d 11:00:00")
            oid = conn.execute(
                "INSERT INTO orders (customer_id, order_date, due_date, order_status, delivered_at, design_note) "
                "VALUES (?, ?, ?, 'teslim_edildi', ?, ?)", (cid, when, when[:10], when, NOTE)).lastrowid
            conn.execute("INSERT INTO order_items (order_id, product_id, quantity, unit_price_at_sale_kurus) "
                         "VALUES (?, 1, 1, 35000)", (oid,))
            conn.execute("INSERT INTO consents (customer_id, channel, permission_status) VALUES (?, 'eposta', 'verildi')",
                         (cid,))
    conn.close()


def login(client, role, view_as=None, admin_id=1):
    with client.session_transaction() as s:
        s["admin_id"], s["admin_role"], s["admin_email"] = admin_id, role, f"{role}@refresh.test"
        if view_as:
            s["view_as"] = view_as


class AdminAssistantTests(unittest.TestCase):
    def setUp(self):
        self.c = app.test_client()
        assistant_api._hits.clear()

    def tearDown(self):
        llm._client = None

    def ask(self, text="Bu hafta nasıl geçti?", client=None):
        return (client or self.c).post("/api/assistant/admin", json={"messages": [{"role": "user", "text": text}]})

    # ---------- Yetki ----------
    def test_roles(self):
        self.assertEqual(self.ask().status_code, 401)
        for role, view_as, code in (("uretim", None, 403), ("destek", None, 403),
                                    ("yonetici", "uretim", 403), ("pazarlama", None, 200), ("yonetici", None, 200)):
            c = app.test_client()
            login(c, role, view_as)
            use_fake(resp("Özet."))
            self.assertEqual(self.ask(client=c).status_code, code, (role, view_as))
            if code == 403:
                for url, body in (("/api/assistant/admin/campaign-options", {}),
                                  ("/api/assistant/admin/campaign-text", {"segment": "soguyan", "channel": "sms"}),
                                  ("/api/assistant/admin/campaign", SAVE)):
                    self.assertEqual(c.post(url, json=body).status_code, 403, url)

    # ---------- Gizlilik ----------
    def test_chat_gets_no_personal_data_and_no_tools(self):
        login(self.c, "yonetici")
        fake = use_fake(resp("Özet."))
        self.assertEqual(self.ask().status_code, 200)
        cfg = fake.configs[0]
        self.assertIsNone(cfg.tools, "sohbette araç olmamalı; kampanya ayrı bölümden yazılır")
        sent = str(cfg.system_instruction) + repr(fake.calls)
        self.assertIn("Soğuyan", sent)                 # toplu değerler gidiyor
        self._no_personal_data(sent)

    def test_campaign_writer_gets_only_segment_aggregates(self):
        login(self.c, "pazarlama")
        fake = use_fake(resp(json.dumps(GEMINI_JSON)))
        r = self.c.post("/api/assistant/admin/campaign-text", json={"segment": "soguyan", "channel": "ikisi"})
        self.assertEqual(r.status_code, 200)
        c = r.get_json()["campaign"]
        self.assertEqual(c["sms"], GEMINI_JSON["sms"])
        self.assertEqual(c["issues"], {})
        cfg = fake.configs[0]
        self.assertEqual(cfg.response_mime_type, "application/json")
        sent = str(cfg.system_instruction) + repr(fake.calls)
        self.assertIn("Soğuyan", sent)
        self.assertNotIn("Şampiyonlar", sent, "yalnızca seçilen segment gitmeli")
        self._no_personal_data(sent)

    def _no_personal_data(self, sent):
        for name, email, phone in PEOPLE:
            for value in (name, email, phone, phone.replace(" ", "")):
                self.assertNotIn(value, sent)
        self.assertNotIn(NOTE, sent)
        self.assertNotIn("@", sent.replace("@refresh.test", ""))

    # ---------- Rakamlar ----------
    def test_numbers_are_checked_against_snapshot(self):
        conn = db.get_connection()
        snap = admin_ai.crm_snapshot(conn)
        conn.close()
        self.assertEqual(admin_ai.unverified_numbers("Soğuyan segmentinde 3 müşteri var.", snap), [])
        self.assertEqual(admin_ai.unverified_numbers("Ciro 98.765 TL arttı.", snap), ["98.765"])
        login(self.c, "yonetici")
        use_fake(resp("Bu hafta ciro 98.765 TL oldu."))
        self.assertIn("98.765", self.ask().get_json()["warning"])

    # ---------- Kampanya taslağı ----------
    def test_save_draft_only_by_button(self):
        login(self.c, "pazarlama")
        before = count("SELECT COUNT(*) FROM campaigns")
        use_fake(resp(json.dumps(GEMINI_JSON)))
        self.c.post("/api/assistant/admin/campaign-text", json={"segment": "soguyan", "channel": "ikisi"})
        self.assertEqual(count("SELECT COUNT(*) FROM campaigns"), before, "metin üretmek kaydetmemeli")
        r = self.c.post("/api/assistant/admin/campaign", json=SAVE)
        self.assertEqual(r.status_code, 201)
        ids = r.get_json()["campaign_ids"]
        self.assertEqual(len(ids), 2, "ikisi: SMS ve e-posta için iki taslak")
        for kid in ids:
            self.assertEqual(count("SELECT COUNT(*) FROM campaigns WHERE campaign_id = ? AND status = 'taslak' "
                                   "AND target_segment = 'soguyan'", kid), 1)
            self.assertEqual(count("SELECT COUNT(*) FROM campaign_events WHERE campaign_id = ?", kid), 0,
                             "taslak alıcı listesi oluşturmamalı")
        self.assertEqual(count("SELECT COUNT(*) FROM campaigns WHERE campaign_id = ? AND channel = 'sms' AND sms_text = ?",
                               ids[0], SAVE["sms"]), 1)
        login(self.c, "yonetici")
        listed = self.c.get("/api/admin/campaigns").get_json()["campaigns"]
        self.assertTrue(all(any(k["campaign_id"] == i and k["status"] == "taslak" for k in listed) for i in ids))

    def test_unknown_promises_are_rejected(self):
        login(self.c, "yonetici")
        before = count("SELECT COUNT(*) FROM campaigns")
        cases = {"vaat": [{"sms": "Merhaba, bu hafta tüm ürünlerde %30 indirim var, gel aynı gün basalım."},
                          {"email_text": SAVE["email_text"] + " Gelene kahve ikramımız var."},
                          {"sms": "Merhaba, ilk 10 kişiye ÜCRETSİZ sticker seti! Fikrini getir, aynı gün basalım."}],
                 "sayi": [{"email_text": SAVE["email_text"] + " Kupa şimdi sadece 99 TL."}]}
        for key, variants in cases.items():
            for change in variants:
                r = self.c.post("/api/assistant/admin/campaign", json={**SAVE, **change})
                self.assertEqual(r.status_code, 400, change)
                self.assertIn(key, r.get_json()["errors"], change)
        self.assertEqual(count("SELECT COUNT(*) FROM campaigns"), before)
        # model yasak vaat yazarsa önizlemede uyarı çıkar
        use_fake(resp(json.dumps({**GEMINI_JSON, "sms": "Merhaba, bu ay kargo bedava! Fikrini getir, aynı gün basalım."})))
        c = self.c.post("/api/assistant/admin/campaign-text", json={"segment": "soguyan", "channel": "sms"}).get_json()
        self.assertIn("vaat", c["campaign"]["issues"])
        self.assertEqual(c["campaign"]["email_text"], "", "istenmeyen kanal boş kalmalı")

    def test_invalid_input(self):
        login(self.c, "yonetici")
        self.assertEqual(self.c.post("/api/assistant/admin/campaign-text",
                                     json={"segment": "yok-boyle", "channel": "sms"}).status_code, 400)
        self.assertEqual(self.c.post("/api/assistant/admin/campaign", json={**SAVE, "channel": "faks"}).status_code, 400)


class MigrationTests(unittest.TestCase):
    def test_old_database_gets_new_columns(self):
        path = Path(tempfile.mkdtemp()) / "old.db"
        conn = sqlite3.connect(path)
        conn.execute("CREATE TABLE campaigns (campaign_id INTEGER PRIMARY KEY, campaign_name TEXT NOT NULL)")
        conn.execute("INSERT INTO campaigns (campaign_name) VALUES ('eski')")
        db._migrate(conn)
        db._migrate(conn)          # ikinci kez çalışınca hata vermez
        cols = [r[1] for r in conn.execute("PRAGMA table_info(campaigns)")]
        self.assertTrue({"status", "sms_text", "email_subject", "email_text"} <= set(cols))
        self.assertEqual(conn.execute("SELECT status FROM campaigns").fetchone()[0], "aktif")
        conn.close()


class ReturningRateTests(unittest.TestCase):
    """Geri dönen müşteri oranı: dönemde alanlardan dönem başından önce de teslim edilmiş siparişi olanların payı."""

    def test_returning_rate(self):
        from datetime import date
        conn = sqlite3.connect(":memory:")
        conn.execute("CREATE TABLE orders (customer_id INTEGER, order_date TEXT, order_status TEXT)")
        conn.executemany("INSERT INTO orders VALUES (?, ?, ?)", [
            (1, "2026-11-01 10:00:00", "teslim_edildi"), (1, "2026-12-15 11:00:00", "teslim_edildi"),  # geri dönen
            (2, "2026-12-15 12:00:00", "teslim_edildi"), (2, "2026-12-16 12:00:00", "teslim_edildi"),  # yeni (2 sipariş)
            (3, "2026-11-01 10:00:00", "iptal"), (3, "2026-12-16 10:00:00", "teslim_edildi"),          # önceki iptal: sayılmaz
            (4, "2026-11-01 10:00:00", "teslim_edildi"), (4, "2026-12-17 10:00:00", "iptal"),          # dönemde alıcı değil
        ])
        self.assertEqual(admin_ai.returning_rate(conn, date(2026, 12, 14), date(2026, 12, 19)), 33.3)
        self.assertIsNone(admin_ai.returning_rate(conn, date(2026, 1, 1), date(2026, 1, 7)))
        conn.close()

    def test_snapshot_uses_returning_rate(self):
        conn = db.get_connection()
        try:
            text = admin_ai.crm_snapshot(conn)
        finally:
            conn.close()
        self.assertIn("Geri dönen müşteri oranı", text)
        self.assertNotIn("Tekrar eden müşteri oranı", text)


if __name__ == "__main__":
    unittest.main()
