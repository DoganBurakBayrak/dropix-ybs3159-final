"""Sıkça sorulan sorular: yanıtlar bilgi dosyasıyla aynı mı, bağlantılar var olan yerlere mi gidiyor?"""
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urldefrag

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "website"


def read(path):
    return path.read_text(encoding="utf-8")


class Page(HTMLParser):
    """Sayfadaki id'leri, SSS bölümündeki soru-yanıtları ve bağlantıları toplar."""

    def __init__(self, html):
        super().__init__()
        self.ids, self.items, self.links = set(), [], []
        self.in_faq, self.part = False, None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "section":
            self.in_faq = a.get("id") == "sss"
        if not self.in_faq:
            return
        if tag == "details":
            self.items.append({"summary": "", "p": ""})
        elif tag in ("summary", "p") and self.items:
            self.part = tag
        elif tag == "a":
            self.links.append(a["href"])

    def handle_endtag(self, tag):
        if tag == self.part:
            self.part = None
        elif tag == "section":
            self.in_faq = False
        elif tag == "div" and self.in_faq and self.items:
            self.part = None

    def handle_data(self, data):
        if self.in_faq and self.part:
            self.items[-1][self.part] += data


class FaqTests(unittest.TestCase):
    def setUp(self):
        self.html = read(WEB / "index.html")
        self.page = Page(self.html)
        self.info = " ".join(read(ROOT / "ai-app" / "knowledge" / "dropix-bilgi.md").split())

    def answer(self, word):
        found = [i["p"] for i in self.page.items if word in i["summary"]]
        self.assertEqual(len(found), 1, word)
        return found[0]

    def same(self, answer, *phrases):
        for phrase in phrases:
            self.assertIn(phrase, self.info, "bilgi dosyası")
            self.assertIn(phrase, answer, "SSS")

    def test_eight_questions_with_short_answers(self):
        self.assertEqual(len(self.page.items), 8)
        for item in self.page.items:
            self.assertTrue(item["summary"].endswith("?"))
            self.assertLessEqual(len(re.findall(r"[.!?](?:\s|$)", item["p"])), 3, item["summary"])

    def test_same_day_rule_matches_info(self):
        answer = self.answer("aynı gün")
        self.same(answer, "16:00'ya kadar gelen sipariş aynı gün hazır olur", "16:00'dan sonra gelen",
                  "ertesi iş günü hazır olur", "Pazar iş günü değil")
        self.assertEqual(set(re.findall(r"\d\d:\d\d", answer)), {"16:00"})

    def test_opening_hours_match_info(self):
        answer = self.answer("saatlerde")
        self.same(answer, "Pazartesi–Cumartesi 10:00–20:00 açığız", "Pazar kapalıyız", "10:00 ile 19:30 arasında")
        self.assertEqual(set(re.findall(r"\d\d:\d\d", answer)), {"10:00", "20:00", "19:30"})

    def test_return_policy_matches_info(self):
        self.same(self.answer("İade"), "Kişiye özel ürünlerde cayma hakkı yoktur.",
                  "Ürün hatalıysa yasal hakların saklıdır; baskı hatası bizden kaynaklıysa ücretsiz yeniden basarız.")

    def test_links_go_to_existing_pages_and_sections(self):
        self.assertTrue(self.page.links)
        for href in self.page.links:
            name, anchor = urldefrag(href)
            self.assertTrue((WEB / name).is_file(), href)
            if anchor:
                self.assertIn(anchor, Page(read(WEB / name)).ids, href)

    def test_price_links_open_the_right_product(self):
        products = read(WEB / "urunler.html")
        for anchor, title in (("urun-10", "Yapay zekâ tasarım seansı"), ("urun-3", "Kulüp toplu tişört")):
            self.assertIn(f"urunler.html#{anchor}", self.page.links)
            card = products.split(f'id="{anchor}"', 1)[1].split("</article>", 1)[0]
            self.assertIn(f"<h3>{title}", card)
            self.assertRegex(card, r'class="product__price">[^<]*\d+ TL')

    def test_footer_link_on_every_page(self):
        pages = sorted(WEB.glob("*.html"))
        self.assertEqual(len(pages), 7)
        for page in pages:
            self.assertIn('href="index.html#sss"', read(page).split("<footer", 1)[1], page.name)
        self.assertIn("sss", self.page.ids)


if __name__ == "__main__":
    unittest.main()
