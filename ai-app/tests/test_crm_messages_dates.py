"""CRM: mesaj–müşteri bağlantısı, bekleyen iş ayrımı ve "Bu yıl" karşılaştırması (geçici veritabanı, mail gönderilmez)."""
import sqlite3
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from testenv import app, count, db  # noqa: E402

from backend.api.crm_analytics import _year_ago  # noqa: E402


def login(client):
    with client.session_transaction() as s:
        s["admin_id"], s["admin_role"], s["admin_email"] = 1, "yonetici", "yonetici@refresh.test"


def execute(sql, *args):
    conn = sqlite3.connect(db.DB_PATH)
    try:
        with conn:
            return conn.execute(sql, args).lastrowid
    finally:
        conn.close()


def contact(client, email, name="Deneme Gönderen"):
    return client.post("/api/contact", json={"name": name, "email": email, "topic": "soru",
                                             "message": "Kupa baskısı için fiyat sormak istiyorum.", "kvkk": True})


class ContactLinkTests(unittest.TestCase):
    def setUp(self):
        self.c = app.test_client()

    def test_contact_links_matching_customer(self):
        cid = execute("INSERT INTO customers (display_name, email) VALUES ('Müşteri 9101', 'esles@ornek.test')")
        r = contact(self.c, "  ESLES@Ornek.test ")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(count("SELECT customer_id FROM tickets ORDER BY ticket_id DESC LIMIT 1"), cid)

    def test_contact_unmatched_creates_no_customer(self):
        before = count("SELECT COUNT(*) FROM customers")
        r = contact(self.c, "kayitsiz@ornek.test")
        self.assertEqual(r.status_code, 201)
        self.assertIsNone(count("SELECT customer_id FROM tickets ORDER BY ticket_id DESC LIMIT 1"))
        self.assertEqual(count("SELECT COUNT(*) FROM customers"), before)
        login(self.c)
        t = [x for x in self.c.get("/api/admin/tickets?view=tumu&q=kayitsiz").get_json()["tickets"]]
        self.assertEqual(len(t), 1)
        self.assertIsNone(t[0]["customer_id"])

    def test_messages_list_links_by_email(self):
        # Önce mesaj gelir (müşteri yok), sonra aynı e-postayla iki müşteri kaydı oluşur: en eskisine bağlanır
        contact(self.c, "sonra@ornek.test", name="Sonra Gelen")
        tid = count("SELECT MAX(ticket_id) FROM tickets")
        self.assertIsNone(count("SELECT customer_id FROM tickets WHERE ticket_id = ?", tid))
        old = execute("INSERT INTO customers (display_name, email, created_at) VALUES ('Müşteri 9102', ' Sonra@ornek.test', '2026-01-01 10:00:00')")
        execute("INSERT INTO customers (display_name, email, created_at) VALUES ('Müşteri 9103', 'sonra@ornek.test', '2026-02-01 10:00:00')")
        login(self.c)
        t = [x for x in self.c.get("/api/admin/tickets?view=tumu").get_json()["tickets"] if x["ticket_id"] == tid][0]
        self.assertEqual(t["customer_id"], old)
        self.assertEqual(t["customer_name"], "Müşteri 9102")
        profile = self.c.get(f"/api/admin/customers/{old}").get_json()
        self.assertIn(tid, [x["ticket_id"] for x in profile["tickets"]])
        # Kayıt değişmez: bağlantı okuma anında kurulur
        self.assertIsNone(count("SELECT customer_id FROM tickets WHERE ticket_id = ?", tid))


class PendingSplitTests(unittest.TestCase):
    def test_pending_today_and_overdue(self):
        cid = execute("INSERT INTO customers (display_name) VALUES ('Müşteri 9104')")
        today = date.today()
        base = (count("""SELECT COUNT(*) FROM orders WHERE order_status IN ('beklemede', 'onaylandi', 'hazir')
                         AND due_date = ?""", today.isoformat()),
                count("""SELECT COUNT(*) FROM orders WHERE order_status IN ('beklemede', 'onaylandi', 'hazir')
                         AND due_date < ?""", today.isoformat()))
        late = (today - timedelta(days=2)).isoformat()
        execute("INSERT INTO orders (customer_id, order_date, due_date) VALUES (?, ?, ?)", cid, late + " 11:00:00", late)
        execute("INSERT INTO orders (customer_id, due_date) VALUES (?, ?)", cid, today.isoformat())
        c = app.test_client()
        login(c)
        k = c.get("/api/admin/today").get_json()["kpis"]
        self.assertEqual((k["pending_today"], k["pending_overdue"]), (base[0] + 1, base[1] + 1))


class ThisYearCompareTests(unittest.TestCase):
    def test_year_ago_handles_feb_29(self):
        self.assertEqual(_year_ago(date(2026, 12, 20)), date(2025, 12, 20))
        self.assertEqual(_year_ago(date(2028, 2, 29)), date(2027, 2, 28))

    def test_this_year_compares_with_same_dates_last_year(self):
        c = app.test_client()
        login(c)
        t = date.today()
        start = date(t.year, 1, 1)
        p = c.get(f"/api/admin/analytics?from={start}&to={t}&compare=gecen_yil").get_json()["previous"]
        self.assertEqual((p["start"], p["end"]), (_year_ago(start).isoformat(), _year_ago(t).isoformat()))
        self.assertTrue(p["last_year"])
        # Diğer aralıklar: aynı uzunlukta, hemen önceki dönem
        p = c.get(f"/api/admin/analytics?from={start}&to={t}").get_json()["previous"]
        length = (t - start).days + 1
        self.assertEqual(p["end"], (start - timedelta(days=1)).isoformat())
        self.assertEqual((date.fromisoformat(p["end"]) - date.fromisoformat(p["start"])).days + 1, length)
        self.assertFalse(p["last_year"])


if __name__ == "__main__":
    unittest.main()
