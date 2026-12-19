"""Doğal tarih çevirme testleri ve müşteri asistanında tarih akışı (sahte Gemini).

Çalıştırma: python -m unittest discover -s ai-app/tests -v
"""
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from testenv import ORDER_ARGS, _day, app, assistant_api, llm, resp, use_fake  # noqa: E402

from refresh_ai import customer, dates  # noqa: E402

FRI = date(2026, 12, 18)   # Cuma
WED = date(2026, 12, 16)   # Çarşamba


class ParseDateTests(unittest.TestCase):
    def check(self, text, today, expected):
        self.assertEqual(dates.parse_date(text, today), expected, text)

    def test_today_and_tomorrow(self):
        self.check("bugün", WED, WED)
        self.check("Yarın", WED, date(2026, 12, 17))
        self.check("yarına", WED, date(2026, 12, 17))
        self.check("yarından sonra", WED, date(2026, 12, 18))

    def test_weekday_name(self):
        self.check("pazartesi", WED, date(2026, 12, 21))
        self.check("cuma", WED, date(2026, 12, 18))
        self.check("cumartesi günü", WED, date(2026, 12, 19))
        self.check("Perşembeye", WED, date(2026, 12, 17))

    def test_friday_on_friday_is_next_week(self):
        self.check("cuma", FRI, date(2026, 12, 25))

    def test_next_week(self):
        self.check("haftaya cuma", WED, date(2026, 12, 25))
        self.check("gelecek hafta pazartesi", FRI, date(2026, 12, 21))

    def test_day_and_month(self):
        self.check("22 Aralık", WED, date(2026, 12, 22))
        self.check("22 aralıkta", WED, date(2026, 12, 22))
        self.check("22 ARALIK 2026", WED, date(2026, 12, 22))
        self.check("22.12", WED, date(2026, 12, 22))
        self.check("22/12/2026", WED, date(2026, 12, 22))
        self.check("2026-12-22", WED, date(2026, 12, 22))

    def test_sunday_is_parsed_then_rejected_by_validation(self):
        self.check("pazar", WED, date(2026, 12, 20))

    def test_recent_date_without_year_stays_in_past(self):
        self.check("10 Aralık", WED, date(2026, 12, 10))          # 6 gün önce: geçmiş tarih
        self.check("20 Kasım", WED, date(2026, 11, 20))           # 26 gün önce: geçmiş tarih

    def test_old_date_without_year_is_next_year(self):
        self.check("5 Ocak", WED, date(2027, 1, 5))
        self.check("1 Kasım", WED, date(2027, 11, 1))             # 45 gün önce: gelecek yıl

    def test_unclear(self):
        for text in ("bir ara", "", "31 Şubat", "sonra bakarız", "haftaya"):
            self.check(text, WED, None)

    def test_readable(self):
        self.assertEqual(dates.readable(date(2026, 12, 22)), "22 Aralık 2026, Salı")


class CustomerDateFlowTests(unittest.TestCase):
    """Model müşterinin ifadesini araca verir; çevirme ve doğrulama back-end'de."""

    def setUp(self):
        self.c = app.test_client()
        assistant_api._hits.clear()

    def tearDown(self):
        llm._client = None

    def tool_reply(self, tarih):
        fake = use_fake(resp(calls=[("siparis_taslagi_hazirla", {**ORDER_ARGS, "tarih": tarih})]), resp("Tamam."))
        r = self.c.post("/api/assistant/customer", json={"messages": [{"role": "user", "text": "sipariş"}]})
        return r.get_json(), fake.calls[1][-1].parts[0].function_response.response

    def test_sunday_rejected_with_reason(self):
        _, tool = self.tool_reply("pazar")
        self.assertEqual(tool["durum"], "hata")
        self.assertIn("Pazar", tool["hatalar"]["date"])
        self.assertTrue(tool["anlasilan_tarih"].endswith("Pazar"))

    def test_past_date_rejected(self):
        _, tool = self.tool_reply((date.today() - timedelta(days=1)).isoformat())
        self.assertIn("Geçmiş", tool["hatalar"]["date"])

    def test_unclear_date_asks_again(self):
        _, tool = self.tool_reply("bir ara")
        self.assertEqual(tool["hatalar"]["date"], customer.UNCLEAR_DATE)

    def test_summary_date_is_readable(self):
        j, tool = self.tool_reply(_day())
        expected = dates.readable(date.fromisoformat(_day()))
        self.assertEqual(tool["ozet"]["date"], expected)
        self.assertEqual(j["pending_order"]["date"], expected)

    def test_prompt_and_tool_do_not_ask_for_format(self):
        self.assertNotIn("YYYY", customer.system_prompt())
        self.assertNotIn("YYYY", str(customer.TOOL.parameters_json_schema))

    def test_copyright_rule_in_prompt_and_knowledge(self):
        text = customer.system_prompt()
        self.assertIn("# Telif ve izin", text)
        self.assertIn("## Telif ve izin", text)   # bilgi dosyası da isteme giriyor


if __name__ == "__main__":
    unittest.main()
