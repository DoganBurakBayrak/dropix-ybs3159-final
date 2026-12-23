"""Kampanya testleri: yalnızca e-posta kanalı, test maili, mail gizliliği. SMTP ve ayarlar sahtedir."""
import os
import sys
import time
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from testenv import app, count, db  # noqa: E402

from backend.api import crm_campaigns  # noqa: E402
from backend.services import mailer  # noqa: E402

STUDIO, SECRET = "studyo@ornek.test", "sahte-sifre-123"
TEXT = "Merhaba,\n\nKulüp tişörtünü <b>birlikte</b> tasarlayalım & basalım. Teslim gününü telefonda netleştiririz."
NEW = {"campaign_name": "Deneme kampanyası", "target_segment": "tum_musteriler", "budget_tl": "0",
       "end_date": date.today().isoformat(), "email_subject": "Kulüp tişörtün hazır mı?", "email_text": TEXT}


class FakeSMTP:
    """Gerçek bağlantı açmaz; bağlantı ayarlarını ve gönderilen mailleri tutar."""
    connections, sent, error = [], [], None

    def __init__(self, *args, **kwargs):
        FakeSMTP.connections.append(kwargs)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def login(self, user, password):
        if FakeSMTP.error:
            raise FakeSMTP.error

    def send_message(self, msg):
        FakeSMTP.sent.append(msg)


def add_campaign(subject="Kulüp tişörtün hazır mı?", text=TEXT):
    conn = db.get_connection()
    try:
        with conn:
            return conn.execute(
                "INSERT INTO campaigns (campaign_name, target_segment, start_date, end_date, email_subject, email_text)"
                " VALUES ('Test', 'kulup', '2026-01-01', '2026-01-10', ?, ?)", (subject, text)).lastrowid
    finally:
        conn.close()


class CampaignMailTests(unittest.TestCase):
    def setUp(self):
        FakeSMTP.connections, FakeSMTP.sent, FakeSMTP.error = [], [], None
        crm_campaigns._test_times.clear()
        for patch in (mock.patch.object(mailer.smtplib, "SMTP_SSL", FakeSMTP),
                      mock.patch.dict(os.environ, {"GMAIL_USER": STUDIO, "GMAIL_APP_PASSWORD": SECRET})):
            patch.start()
            self.addCleanup(patch.stop)
        self.c = self.client("yonetici")

    @staticmethod
    def client(role, view_as=None):
        c = app.test_client()
        with c.session_transaction() as s:
            s["admin_id"], s["admin_role"], s["admin_email"] = 1, role, f"{role}@dropix.test"
            if view_as:
                s["view_as"] = view_as
        return c

    def send(self, kid, client=None, body=None, query=""):
        return (client or self.c).post(f"/api/admin/campaigns/{kid}/test-mail{query}", json={} if body is None else body)

    # ---------- Kanal ----------
    def test_sms_channel_is_rejected(self):
        before = count("SELECT COUNT(*) FROM campaigns")
        r = self.c.post("/api/admin/campaigns", json={**NEW, "channel": "sms"})
        self.assertEqual(r.status_code, 400)
        self.assertIn("channel", r.get_json()["errors"])
        self.assertEqual(self.c.get("/api/admin/campaigns/preview?target=tum_musteriler&channel=sms").status_code, 400)
        self.assertEqual(count("SELECT COUNT(*) FROM campaigns"), before)

    def test_schema_has_no_channel(self):
        conn = db.get_connection()
        try:
            for table in ("campaigns", "consents"):
                cols = {r[1] for r in conn.execute(f"PRAGMA table_info({table})")}
                self.assertFalse(cols & {"channel", "sms_text"}, table)
        finally:
            conn.close()

    # ---------- Kaydetme ----------
    def test_create_uses_consent_and_sends_no_mail(self):
        conn = db.get_connection()
        with conn:
            ids = [conn.execute("INSERT INTO customers (display_name, created_at) VALUES (?, '2025-01-01 10:00:00')",
                                (f"Müşteri 80{i:02d}",)).lastrowid for i in range(3)]
            for cid, status in zip(ids, ("verildi", "geri_alindi")):
                conn.execute("INSERT INTO consents (customer_id, permission_status) VALUES (?, ?)", (cid, status))
            for cid in ids:
                conn.execute("INSERT INTO orders (customer_id, order_date, due_date, order_status, delivered_at) VALUES "
                             "(?, '2025-02-03 11:00:00', '2025-02-03', 'teslim_edildi', '2025-02-03 15:00:00')", (cid,))
        conn.close()
        r = self.c.post("/api/admin/campaigns", json=NEW)
        self.assertEqual(r.status_code, 201, r.get_json())
        kid = r.get_json()["campaign_id"]
        recipients = {x["customer_id"] for x in self.c.get(f"/api/admin/campaigns/{kid}").get_json()["recipients"]}
        self.assertIn(ids[0], recipients)
        self.assertFalse(recipients & set(ids[1:]), "izni olmayan ya da geri alan müşteri listeye girmemeli")
        self.assertEqual((FakeSMTP.connections, FakeSMTP.sent), ([], []), "kaydetmek mail göndermemeli")

    def test_subject_and_text_are_validated(self):
        for key, value in (("email_subject", ""), ("email_subject", "a" * 81), ("email_subject", "Konu\r\nBcc: x@ornek.test"),
                           ("email_text", ""), ("email_text", "kısa"), ("email_text", "a" * 1201)):
            r = self.c.post("/api/admin/campaigns", json={**NEW, key: value})
            self.assertEqual(r.status_code, 400, (key, value[:20]))
            self.assertIn(key, r.get_json()["errors"])

    # ---------- Test maili ----------
    def test_mail_goes_only_to_studio(self):
        kid = add_campaign()
        events = count("SELECT COUNT(*) FROM campaign_events")
        r = self.send(kid)
        self.assertEqual(r.status_code, 200)
        self.assertNotIn(STUDIO, r.get_data(as_text=True))
        self.assertEqual(len(FakeSMTP.sent), 1)
        msg = FakeSMTP.sent[0]
        self.assertEqual(msg["To"], STUDIO)
        self.assertEqual(msg["From"], f"Dropix <{STUDIO}>")
        self.assertIsNone(msg["Cc"] or msg["Bcc"])
        self.assertEqual(msg["Subject"], "[Test] Kulüp tişörtün hazır mı?")
        self.assertEqual(count("SELECT COUNT(*) FROM campaign_events"), events, "test maili metriklere yazılmamalı")

    def test_mail_parts_are_plain_and_safe_html(self):
        self.send(add_campaign())
        msg = FakeSMTP.sent[0]
        plain = msg.get_body(("plain",)).get_content()
        page = msg.get_body(("html",)).get_content()
        self.assertIn("<b>birlikte</b>", plain)
        self.assertIn("&lt;b&gt;birlikte&lt;/b&gt; tasarlayalım &amp; basalım", page)
        for part in (plain, page):
            self.assertIn(mailer.TEST_NOTE, part)
        for banned in ("<b>", "<img", "<script", "<link", "http", "url("):
            self.assertNotIn(banned, page)

    def test_subject_cannot_inject_headers(self):
        self.send(add_campaign(subject="Konu\r\nBcc: baska@ornek.test"))
        msg = FakeSMTP.sent[0]
        self.assertIsNone(msg["Bcc"])
        self.assertNotIn("\n", msg["Subject"])

    def test_recipient_in_request_is_rejected(self):
        kid = add_campaign()
        for body in ({"to": "baska@ornek.test"}, {"email": "baska@ornek.test"}, {"recipients": []}, []):
            self.assertEqual(self.send(kid, body=body).status_code, 400, body)
        self.assertEqual(self.send(kid, query="?to=baska@ornek.test").status_code, 400)
        self.assertEqual(FakeSMTP.sent, [])

    def test_roles(self):
        kid = add_campaign()
        self.assertEqual(self.send(kid, app.test_client()).status_code, 401)
        for role, view_as in (("uretim", None), ("destek", None), ("yonetici", "destek")):
            self.assertEqual(self.send(kid, self.client(role, view_as)).status_code, 403, (role, view_as))
        self.assertEqual(FakeSMTP.sent, [])
        self.assertEqual(self.send(kid, self.client("pazarlama")).status_code, 200)

    def test_empty_subject_or_text_is_rejected(self):
        for subject, text in ((None, TEXT), ("  ", TEXT), ("Konu", None), ("Konu", "")):
            self.assertEqual(self.send(add_campaign(subject, text)).status_code, 400)
        self.assertEqual(self.send(999999).status_code, 404)
        self.assertEqual(FakeSMTP.sent, [])

    def test_rate_limit(self):
        kid, now = add_campaign(), time.time()
        with mock.patch.object(crm_campaigns.time, "time", side_effect=lambda: now):
            codes = []
            for step in (0, 30, 40, 70, 70, 70, 70):      # saniye: ikincisi 60 saniyeden erken, sonuncusu altıncı gönderim
                now += step
                codes.append(self.send(kid).status_code)
        self.assertEqual(codes, [200, 429, 200, 200, 200, 200, 429])
        self.assertEqual(len(FakeSMTP.sent), 5)

    def test_error_is_not_retried_and_hides_address(self):
        kid = add_campaign()
        FakeSMTP.error = OSError(f"{STUDIO} {SECRET}")
        with self.assertLogs(mailer.log, "WARNING") as logs:
            r = self.send(kid)
        self.assertEqual(r.status_code, 502)
        self.assertEqual(len(FakeSMTP.connections), 1, "yeniden denenmemeli")
        for secret in (STUDIO, SECRET):
            self.assertNotIn(secret, " ".join(logs.output) + r.get_data(as_text=True))

    def test_missing_settings(self):
        with mock.patch.dict(os.environ, {"GMAIL_USER": "", "GMAIL_APP_PASSWORD": ""}):
            self.assertEqual(self.send(add_campaign()).status_code, 503)
        self.assertEqual(FakeSMTP.connections, [])

    def test_computer_name_is_not_sent(self):
        self.send(add_campaign())
        self.assertEqual(FakeSMTP.connections[0]["local_hostname"], mailer.MAIL_NAME)
        self.assertTrue(FakeSMTP.sent[0]["Message-ID"].endswith(f"@{mailer.MAIL_NAME}>"))


class SeedCampaignTests(unittest.TestCase):
    def test_texts_fit_rules(self):
        from database.seed.seed import CAMPAIGN_TEMPLATES
        from dropix_ai import admin as admin_ai
        for name, segment, _, _, _, subject, text in CAMPAIGN_TEMPLATES:
            fields = {"name": name, "email_subject": subject, "email_text": text}
            self.assertEqual(admin_ai.check_campaign_text(fields, admin_ai._campaign_source()), {}, name)
            if segment in ("kulup", "tum_musteriler"):
                self.assertNotIn("aynı gün", text)
                self.assertIn("telefon" if segment == "kulup" else "teslim gününü", text)


if __name__ == "__main__":
    unittest.main()
