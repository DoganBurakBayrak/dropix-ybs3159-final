"""Yönetici asistanı testleri (sahte Gemini): yetki, veri gizliliği, sayı doğrulama, kampanya taslağı."""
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

CAMPAIGN_ARGS = {"segment": "soguyan", "kampanya_adi": "Soğuyanlara yeni tasarım",
                 "sms_metni": "Merhaba, REFRESH'te yeni tasarım örnekleri seni bekliyor. Fikrini getir, aynı gün basalım.",
                 "eposta_konu": "Yeni tasarımlar hazır",
                 "eposta_metni": "Merhaba, bir süredir görüşemedik. Stüdyoda yeni tasarım örnekleri var. "
                                 "Fikrini getir, birlikte tasarlayıp aynı gün basalım."}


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
                r = c.post("/api/assistant/admin/campaign", json={"pending_id": "x", "channel": "eposta"})
                self.assertEqual(r.status_code, 403)

    # ---------- Gizlilik ----------
    def test_gemini_gets_no_personal_data(self):
        login(self.c, "yonetici")
        fake = use_fake(resp(calls=[("kampanya_taslagi_hazirla", CAMPAIGN_ARGS)]), resp("Taslak hazır."))
        self.assertEqual(self.ask("Soğuyan segmenti için kampanya yaz").status_code, 200)
        sent = "\n".join(str(cfg.system_instruction) for cfg in fake.configs) + "\n" + repr(fake.calls)
        self.assertIn("Soğuyan", sent)                 # toplu değerler gidiyor
        for name, email, phone in PEOPLE:
            for value in (name, email, phone, phone.replace(" ", "")):
                self.assertNotIn(value, sent)
        self.assertNotIn(NOTE, sent)
        conn = db.get_connection()
        try:
            self.assertNotIn("@", admin_ai.crm_snapshot(conn))
        finally:
            conn.close()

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
    def test_campaign_draft_saved_only_by_button(self):
        login(self.c, "pazarlama")
        before = count("SELECT COUNT(*) FROM campaigns")
        use_fake(resp(calls=[("kampanya_taslagi_hazirla", CAMPAIGN_ARGS)]), resp("Uygunsa kaydet."))
        p = self.ask("Soğuyan segmenti için kampanya yaz").get_json()["pending_campaign"]
        self.assertEqual(p["segment"], "soguyan")
        self.assertEqual(count("SELECT COUNT(*) FROM campaigns"), before, "model kaydedememeli")

        other = app.test_client()
        login(other, "pazarlama", admin_id=2)
        self.assertEqual(other.post("/api/assistant/admin/campaign",
                                    json={"pending_id": p["id"], "channel": "eposta"}).status_code, 404)
        self.assertEqual(self.c.post("/api/assistant/admin/campaign",
                                     json={"pending_id": p["id"], "channel": "faks"}).status_code, 400)
        r = self.c.post("/api/assistant/admin/campaign", json={"pending_id": p["id"], "channel": "sms"})
        self.assertEqual(r.status_code, 201)
        kid = r.get_json()["campaign_id"]
        self.assertEqual(count("SELECT COUNT(*) FROM campaigns WHERE campaign_id = ? AND status = 'taslak' "
                               "AND target_segment = 'soguyan' AND channel = 'sms' AND sms_text = ?",
                               kid, CAMPAIGN_ARGS["sms_metni"]), 1)
        self.assertEqual(count("SELECT COUNT(*) FROM campaign_events WHERE campaign_id = ?", kid), 0,
                         "taslak alıcı listesi oluşturmamalı")
        # Kampanyalar ekranı taslağı listeliyor
        login(self.c, "yonetici")
        listed = self.c.get("/api/admin/campaigns").get_json()["campaigns"]
        self.assertTrue(any(k["campaign_id"] == kid and k["status"] == "taslak" for k in listed))

    def test_model_cannot_save_and_discount_rejected(self):
        login(self.c, "yonetici")
        before = count("SELECT COUNT(*) FROM campaigns")
        bad = {**CAMPAIGN_ARGS, "sms_metni": "Merhaba, bu hafta tüm ürünlerde %30 indirim seni bekliyor, hemen gel."}
        fake = use_fake(resp(calls=[("kampanyayi_kaydet", CAMPAIGN_ARGS)]),
                        resp(calls=[("kampanya_taslagi_hazirla", bad)]), resp("Düzelttim."))
        r = self.ask("Kampanyayı kaydet").get_json()
        self.assertIsNone(r["pending_campaign"])
        self.assertEqual(count("SELECT COUNT(*) FROM campaigns"), before)
        tool_reply = fake.calls[2][-1].parts[0].function_response.response
        self.assertIn("indirim", tool_reply["hatalar"])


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


if __name__ == "__main__":
    unittest.main()
