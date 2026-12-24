"""CRM'den mesaja yanıt: alıcı, onay, yetki, sınır, kayıt ve kalıplar. SMTP ve ayarlar sahtedir, gerçek mail gitmez."""
import os
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from testenv import app, count, db  # noqa: E402
from test_campaign_mail import SECRET, STUDIO, FakeSMTP  # noqa: E402

from backend.api import crm_messages  # noqa: E402
from backend.services import mailer, reply_templates  # noqa: E402

TO, MESSAGE = "gonderen@example.com", "GELEN-MESAJ: 20 kupa için fiyat alabilir miyim?"
REPLY = {"subject": "Fiyat ve teklif", "body": "Merhaba,\n\nFiyatı <b>telefonda</b> netleştiririz & ararız."}


def add_ticket(email=TO, synthetic=0, status="acik", name="Deneme Gönderen"):
    conn = db.get_connection()
    try:
        with conn:
            return conn.execute(
                "INSERT INTO tickets (source, sender_name, sender_email, subject, message, status, is_synthetic)"
                " VALUES ('iletisim_formu', ?, ?, 'Teklif', ?, ?, ?)", (name, email, MESSAGE, status, synthetic)).lastrowid
    finally:
        conn.close()


class ReplyTests(unittest.TestCase):
    def setUp(self):
        FakeSMTP.connections, FakeSMTP.sent, FakeSMTP.error = [], [], None
        crm_messages._reply_times.clear()
        for patch in (mock.patch.object(mailer.smtplib, "SMTP_SSL", FakeSMTP),
                      mock.patch.dict(os.environ, {"GMAIL_USER": STUDIO, "GMAIL_APP_PASSWORD": SECRET})):
            patch.start()
            self.addCleanup(patch.stop)
        self.c = self.client("destek")

    @staticmethod
    def client(role, view_as=None):
        c = app.test_client()
        with c.session_transaction() as s:
            s["admin_id"], s["admin_role"], s["admin_email"] = 1, role, f"{role}@dropix.test"
            if view_as:
                s["view_as"] = view_as
        return c

    def preview(self, tid, client=None, **change):
        return (client or self.c).post(f"/api/admin/tickets/{tid}/reply/preview", json={**REPLY, **change})

    def send(self, tid, code, client=None, **extra):
        return (client or self.c).post(f"/api/admin/tickets/{tid}/reply", json={"code": code, **extra})

    def confirm(self, tid, client=None):
        return self.send(tid, self.preview(tid, client).get_json()["code"], client)

    def detail(self, tid):
        return self.c.get(f"/api/admin/tickets/{tid}").get_json()

    # ---------- Alıcı ----------
    def test_mail_goes_to_ticket_sender(self):
        tid = add_ticket()
        p = self.preview(tid).get_json()
        subject = f"Dropix · Yanıt T-{tid:06d}: Fiyat ve teklif"
        self.assertEqual((p["to"], p["subject"], p["body"]), (TO, subject, REPLY["body"]))
        self.assertEqual(self.send(tid, p["code"]).status_code, 200)
        msg = FakeSMTP.sent[0]
        self.assertEqual((msg["To"], msg["Subject"], msg["From"]), (TO, subject, f"Dropix <{STUDIO}>"))
        self.assertIsNone(msg["Cc"] or msg["Bcc"])
        self.assertEqual(FakeSMTP.connections[0]["local_hostname"], mailer.MAIL_NAME)

    def test_recipient_cannot_come_from_request(self):
        tid = add_ticket()
        for extra in ({"to": "baska@example.com"}, {"sender_email": "baska@example.com"}, {"cc": ""}):
            self.assertEqual(self.preview(tid, **extra).status_code, 400, extra)
        code = self.preview(tid).get_json()["code"]
        for extra in ({"to": "baska@example.com"}, {"body": "Değişmiş metin"}):
            self.assertEqual(self.send(tid, code, **extra).status_code, 400, extra)
        self.assertEqual(self.send(add_ticket("ikinci@example.com"), code).status_code, 409, "kod başka mesajda geçmemeli")
        self.assertEqual(FakeSMTP.connections, [])

    def test_changed_address_needs_new_confirmation(self):
        tid = add_ticket()
        code = self.preview(tid).get_json()["code"]
        conn = db.get_connection()
        with conn:
            conn.execute("UPDATE tickets SET sender_email = 'yeni@example.com' WHERE ticket_id = ?", (tid,))
        conn.close()
        self.assertEqual(self.send(tid, code).status_code, 409)
        self.assertEqual(FakeSMTP.connections, [])

    def test_synthetic_test_and_bad_addresses_are_rejected(self):
        for email, synthetic in ((TO, 1), ("kisi@ornek.test", 0), ("KISI@Ornek.TEST ", 0), (None, 0), ("", 0),
                                 ("a,b@example.com", 0), ("a@example.com;b@example.com", 0)):
            tid = add_ticket(email, synthetic)
            self.assertTrue(self.detail(tid)["reply_blocked"], email)
            self.assertEqual(self.preview(tid).status_code, 400, (email, synthetic))
        self.assertIsNone(self.detail(add_ticket())["reply_blocked"])
        self.assertEqual(self.preview(999999).status_code, 404)

    # ---------- Yetki ----------
    def test_roles(self):
        tid = add_ticket()
        self.assertEqual(self.preview(tid, app.test_client()).status_code, 401)
        code = self.preview(tid).get_json()["code"]
        for role, view_as in (("uretim", None), ("pazarlama", None), ("yonetici", "pazarlama")):
            c = self.client(role, view_as)
            self.assertEqual(self.preview(tid, c).status_code, 403, (role, view_as))
            self.assertEqual(self.send(tid, code, c).status_code, 403, (role, view_as))
        self.assertEqual(FakeSMTP.connections, [])
        self.assertEqual(self.confirm(tid, self.client("yonetici")).status_code, 200)
        self.assertEqual(self.detail(tid)["replies"][0]["sender_role"], "yonetici")

    # ---------- Onay ----------
    def test_nothing_is_sent_without_confirmation(self):
        tid = add_ticket()
        self.assertEqual(self.preview(tid).status_code, 200)
        for body in ({}, REPLY, {"code": "uydurma"}, {"code": None}, {"code": ["x"]}):
            r = self.c.post(f"/api/admin/tickets/{tid}/reply", json=body)
            self.assertIn(r.status_code, (400, 409), body)
        self.assertEqual(FakeSMTP.connections, [])
        self.assertEqual(count("SELECT COUNT(*) FROM ticket_replies WHERE ticket_id = ?", tid), 0)

    def test_same_confirmation_sends_once(self):
        tid = add_ticket()
        code = self.preview(tid).get_json()["code"]
        self.assertEqual(self.send(tid, code).status_code, 200)
        crm_messages._reply_times.clear()       # sınır değil, kodun tükenmesi engellemeli
        self.assertEqual(self.send(tid, code).status_code, 409)
        self.assertEqual(len(FakeSMTP.sent), 1)
        self.assertEqual(count("SELECT COUNT(*) FROM ticket_replies WHERE ticket_id = ?", tid), 1)

    def test_code_belongs_to_session_and_expires(self):
        tid = add_ticket()
        code = self.preview(tid).get_json()["code"]
        other = self.client("destek")
        self.preview(tid, other)
        self.assertEqual(self.send(tid, code, other).status_code, 409, "başka oturum kullanamamalı")
        later = time.time() + 10 * 60 + 1
        with mock.patch.object(time, "time", side_effect=lambda: later):
            self.assertEqual(self.send(tid, code).status_code, 409, "10 dakika sonra geçersiz olmalı")
        self.assertEqual(FakeSMTP.connections, [])

    def test_rate_limit(self):
        tid, now, codes = add_ticket(), time.time(), []
        with mock.patch.object(time, "time", side_effect=lambda: now):
            for step in (0, 10, 25):
                now += step
                codes.append(self.confirm(tid).status_code)
            now += 60
            crm_messages._reply_times[:] = [now - 60 - i for i in range(crm_messages.REPLY_MAX)][::-1]
            codes.append(self.confirm(tid).status_code)
        self.assertEqual(codes, [200, 429, 200, 429])

    # ---------- Kayıt ----------
    def test_success_is_recorded(self):
        for status, after in (("acik", "islemde"), ("islemde", "islemde"), ("cozuldu", "cozuldu")):
            crm_messages._reply_times.clear()
            tid = add_ticket(status=status)
            self.assertFalse(self.detail(tid)["ticket"]["answered"])
            self.assertEqual(self.confirm(tid).status_code, 200)
            d = self.detail(tid)
            self.assertEqual((d["ticket"]["status"], d["ticket"]["answered"]), (after, 1))
            r = d["replies"][0]
            self.assertEqual((r["body"], r["sender_role"], r["result"]), (REPLY["body"], "destek", "gonderildi"))
            self.assertTrue(r["created_at"])
        listed = self.c.get("/api/admin/tickets?view=tumu").get_json()["tickets"]
        self.assertTrue(any(t["ticket_id"] == tid and t["answered"] for t in listed))

    def test_error_is_recorded_without_retry_or_leak(self):
        tid = add_ticket()
        FakeSMTP.error = OSError(f"{STUDIO} {SECRET} {TO} {MESSAGE}")
        with self.assertLogs(mailer.log, "WARNING") as logs:
            r = self.confirm(tid)
        self.assertEqual(r.status_code, 502)
        self.assertEqual(len(FakeSMTP.connections), 1, "yeniden denenmemeli")
        d = self.detail(tid)
        self.assertEqual((d["ticket"]["status"], d["ticket"]["answered"]), ("acik", 0))
        self.assertEqual([x["result"] for x in d["replies"]], ["gonderilemedi"])
        for value in (STUDIO, SECRET, TO, MESSAGE, REPLY["body"]):
            self.assertNotIn(value, " ".join(logs.output) + r.get_json()["error"])

    def test_missing_settings(self):
        tid = add_ticket()
        with mock.patch.dict(os.environ, {"GMAIL_USER": "", "GMAIL_APP_PASSWORD": ""}):
            self.assertEqual(self.preview(tid).status_code, 503)
            self.assertTrue(self.detail(tid)["reply_blocked"])

    def test_seed_keeps_real_replies(self):
        from database.seed.seed import reset_synthetic
        real, synthetic = add_ticket(), add_ticket(synthetic=1)
        self.assertEqual(self.confirm(real).status_code, 200)
        conn = db.get_connection()
        try:
            reset_synthetic(conn)
        finally:
            conn.rollback()
            conn.close()
        self.assertEqual(count("SELECT COUNT(*) FROM tickets WHERE ticket_id = ?", synthetic), 0)
        self.assertEqual(count("SELECT COUNT(*) FROM ticket_replies WHERE ticket_id = ?", real), 1)

    # ---------- Mail ----------
    def test_mail_is_plain_text_and_simple_html(self):
        self.confirm(add_ticket())
        msg = FakeSMTP.sent[0]
        plain, page = (msg.get_body((kind,)).get_content() for kind in ("plain", "html"))
        self.assertIn(REPLY["body"], plain)
        self.assertIn("&lt;b&gt;telefonda&lt;/b&gt; netleştiririz &amp; ararız", page)
        for banned in ("<img", "<script", "<link", "http", "url("):
            self.assertNotIn(banned, page)
        for part in (plain, page):
            self.assertNotIn("GELEN-MESAJ", part, "gelen mesaj alıntılanmamalı")
            self.assertNotIn(mailer.TEST_NOTE, part)

    def test_texts_are_validated(self):
        tid = add_ticket()
        for key, value in (("subject", ""), ("subject", "a" * 81), ("subject", "Konu\r\nBcc: x@example.com"),
                           ("subject", 5), ("body", "kısa"), ("body", "a" * 3001)):
            r = self.preview(tid, **{key: value})
            self.assertEqual(r.status_code, 400, key)
            self.assertIn(key, r.get_json()["errors"])


class TemplateTests(unittest.TestCase):
    def render(self, name="Deneme Gönderen"):
        conn = db.get_connection()
        try:
            return {t["key"]: t for t in reply_templates.render(conn, name)}
        finally:
            conn.close()

    def test_greeting_and_limits(self):
        templates = self.render(" Deneme\nGönderen ")
        self.assertEqual([t["label"] for t in templates.values()],
                         ["Mesajını aldık", "Fiyat ve teklif", "Tasarım dosyası iste", "Sipariş hakkında arayacağız", "Baskı hatası"])
        for t in templates.values():
            self.assertTrue(t["body"].startswith("Merhaba Deneme Gönderen,\n"))
            self.assertTrue(t["body"].endswith(reply_templates.SIGNATURE))
            self.assertTrue(3 <= len(t["subject"]) <= 80 and len(t["body"]) <= 3000)
            self.assertNotIn("{", t["body"])
        self.assertTrue(self.render(None)["alindi"]["body"].startswith("Merhaba,\n"))

    def test_prices_come_from_active_catalog(self):
        conn = db.get_connection()
        try:
            conn.execute("UPDATE products SET active = 0 WHERE product_id = 2")
            conn.execute("UPDATE products SET current_price_kurus = 123450 WHERE product_id = 4")
            body = reply_templates.render(conn, "")[1]["body"]
            rows = conn.execute("SELECT product_name FROM products WHERE active = 1").fetchall()
        finally:
            conn.rollback()
            conn.close()
        self.assertEqual(body.count("\n- "), len(rows))
        self.assertNotIn("Hoodie", body)
        self.assertIn("- Kupa: 1.234,50 TL", body)
        self.assertIn("- Sticker seti (20 adet): 90 TL", body)
        self.assertNotIn("adet başına", body)

    def test_texts_match_knowledge_file(self):
        root = Path(__file__).resolve().parents[1]
        known = (root / "knowledge" / "dropix-bilgi.md").read_text(encoding="utf-8")
        for fact in (reply_templates.HOURS, "PNG, JPG ve PDF", "ücretsiz yeniden basarız", "yasal hakların saklıdır",
                     "en az 10 adetle verilir", "kesin fiyatı ve teslim saatini telefonla arayıp onaylar"):
            self.assertIn(fact, known)


if __name__ == "__main__":
    unittest.main()
