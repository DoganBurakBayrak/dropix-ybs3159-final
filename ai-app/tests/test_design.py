"""Tasarımını anlat: alan doğrulama, telif seçenekleri, gizlilik, oturum, kayıt, CRM ve çizim. Gemini ve mail sahtedir."""
import json
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from testenv import app, assistant_api, count, db, llm, resp, use_fake  # noqa: E402

from backend.services import design, mailer  # noqa: E402
from dropix_ai import design as design_ai  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
URL = "/api/assistant/customer/design"
MODEL = {"urun_id": 4, "urun_rengi": "lacivert", "yazi": "Kahve Kulübü", "yazi_rengi": "belirsiz", "simge": "kahve",
         "simge_rengi": "belirsiz", "konum": "belirsiz", "stil": "retro", "studyo_notu": "20 adet",
         "cizilemeyen": [], "telifli": False, "telifli_ifadeler": [], "sorular": []}
FIELDS = {"product_id": 1, "product_color": "siyah", "print_text": "Dalga", "text_color": "beyaz", "symbol": "dalga",
          "symbol_color": "mavi", "position": "gogus", "style": "sade", "note": ""}
CONTACT = {"name": "Deneme Gönderen", "email": "tasarim@example.com", "kvkk": True}


def model(**change):
    return resp(json.dumps({**MODEL, **change}))


def tickets():
    return count("SELECT COUNT(*) FROM tickets"), count("SELECT COUNT(*) FROM design_requests")


class DesignCase(unittest.TestCase):
    def setUp(self):
        self.c = app.test_client()
        assistant_api._hits.clear()
        self.addCleanup(setattr, llm, "_client", None)

    def ask(self, *texts, **extra):
        messages = [{"role": "assistant" if i % 2 else "user", "text": t} for i, t in enumerate(texts or ["Lacivert kupa"])]
        return self.c.post(URL, json={"messages": messages, **extra})

    def open(self, **change):
        assistant_api._hits.clear()
        return self.c.post(URL + "/open", json={"fields": {**FIELDS, **change}})

    def submit(self, fields=None, client=None, design_id=None, **change):
        design_id = design_id or self.open().get_json()["design"]["id"]
        return (client or self.c).post(URL + "/submit", json={"design_id": design_id, "fields": fields or FIELDS,
                                                               **CONTACT, **change})


class DescribeTests(DesignCase):
    def test_idea_becomes_validated_fields(self):
        before = tickets()
        fake = use_fake(model())
        j = self.ask().get_json()
        f = j["design"]["fields"]
        self.assertEqual((j["step"], f["product_id"], f["product_color"], f["symbol"]), ("hazir", 4, "lacivert", "kahve"))
        self.assertEqual((f["text_color"], f["symbol_color"]), ("beyaz", "beyaz"), "belirtilmeyen yazı rengi okunur olmalı")
        self.assertEqual(f["position"], "orta")
        self.assertEqual(len(fake.calls), 1)
        self.assertIsNone(fake.configs[0].tools)
        self.assertEqual(tickets(), before, "model kayıt oluşturmamalı")

    def test_values_outside_lists_are_not_used(self):
        use_fake(model(urun_id=99, urun_rengi="<svg>", simge="ejderha", konum="sirt", stil="x", yazi_rengi="#fff"))
        j = self.ask().get_json()
        f = j["design"]["fields"]
        self.assertEqual((f["product_id"], f["product_color"], f["symbol"], f["style"], f["text_color"]),
                         (1, "beyaz", "yok", "sade", "siyah"))
        self.assertIn("Ürün belirtmediğin için", j["message"])

    def test_at_most_two_questions_once(self):
        fake = use_fake(model(sorular=["Hangi ürün?", "Ne yazsın?", "Kaç adet?"]), model(sorular=["Bir soru daha?"]))
        first = self.ask("Bir şey istiyorum").get_json()
        self.assertEqual((first["step"], first["message"]), ("sorular", "Hangi ürün?\nNe yazsın?"))
        self.assertEqual(self.ask("Bir şey istiyorum", first["message"], "Kupa").get_json()["step"], "hazir")
        self.assertEqual(len(fake.calls), 2)

    def test_undrawable_goes_to_note(self):
        use_fake(model(simge="yok", cizilemeyen=["kaykay süren kedi"], studyo_notu="a " * 400))
        j = self.ask().get_json()
        self.assertEqual(j["undrawable"], ["kaykay süren kedi"])
        self.assertIn("kaykay süren kedi", j["message"])
        self.assertTrue(j["design"]["fields"]["note"].endswith("Önizlemede çizilemeyen: kaykay süren kedi"))
        self.assertLessEqual(len(j["design"]["fields"]["note"]), design.NOTE_MAX)
        self.assertEqual(j["session"]["id"], 10)

    def test_long_text_is_kept_in_note(self):
        full = "Bandırma Üniversitesi Fotoğraf Kulübü Bahar Şenliği"
        use_fake(model(yazi=full))
        f = self.ask().get_json()["design"]["fields"]
        self.assertLessEqual(len(f["print_text"]), design.TEXT_MAX)
        self.assertIn(full, f["note"])

    def test_contact_info_does_not_reach_model(self):
        fake = use_fake(model())
        r = self.ask("Kupa istiyorum, 0500 000 00 00 ve kisi@ornek.test, +90 (500) 111-22-33")
        sent = repr(fake.calls) + str(fake.configs[0].system_instruction)
        for value in ("0500", "000 00 00", "111", "kisi@", "ornek.test"):
            self.assertNotIn(value, sent)
        self.assertIn("göndermedim", r.get_json()["message"])
        llm._client = None                     # gönderme adımı modeli hiç çağırmaz
        with mock.patch.object(llm, "generate_json") as gen, mock.patch.object(llm, "chat") as chat:
            self.assertEqual(self.submit().status_code, 201)
        gen.assert_not_called()
        chat.assert_not_called()

    def test_errors_are_generic_and_not_logged(self):
        use_fake(RuntimeError("GIZLI fikir"))
        with self.assertLogs("dropix_ai", "WARNING") as logs:
            r = self.ask("GIZLI fikir")
        self.assertEqual((r.status_code, r.get_json()["error"]), (503, llm.FALLBACK))
        self.assertNotIn("GIZLI", " ".join(logs.output))
        self.assertEqual(self.c.post(URL, json={"messages": []}).status_code, 400)


class CopyrightTests(DesignCase):
    TELIF = {"telifli": True, "telifli_ifadeler": ["Ünlü Karakter"], "studyo_notu": "Ünlü Karakter"}

    def test_no_preview_and_no_record(self):
        before = tickets()
        use_fake(model(**self.TELIF, sorular=["Hangi ürün?"]))
        j = self.ask("Ünlü Karakter olan tişört").get_json()
        self.assertEqual((j["step"], j["message"]), ("telif", design_ai.COPYRIGHT))
        self.assertNotIn("design", j)
        self.assertTrue(j["original_id"])
        self.assertEqual(tickets(), before)

    def test_original_design_works_once(self):
        fake = use_fake(model(**self.TELIF), model(simge="simsek", studyo_notu="Enerjik, sarı tonlar", sorular=["Soru?"]))
        idea = "Ünlü Karakter olan tişört"
        oid = self.ask(idea).get_json()["original_id"]
        other = app.test_client().post(URL, json={"messages": [{"role": "user", "text": idea}], "original_id": oid})
        self.assertEqual(other.status_code, 409, "başka oturum bu hakkı kullanamamalı")
        j = self.ask(idea, original_id=oid).get_json()
        self.assertEqual((j["step"], j["design"]["fields"]["symbol"]), ("hazir", "simsek"))
        self.assertIn("ÖZGÜN TASARIM", str(fake.configs[1].system_instruction))
        self.assertEqual(self.ask(idea, original_id=oid).status_code, 409)
        self.assertEqual(len(fake.calls), 2, "özgün tasarım en fazla 1 ek istek")

    def start(self, idea):
        """İlk adım: telifli yanıt. Ardından gelen özgün tasarım yanıtını döndürür."""
        oid = self.ask(idea).get_json()["original_id"]
        return self.ask(idea, original_id=oid).get_json()

    ZUPILO = {"telifli": True, "telifli_ifadeler": ["Zupilo"], "urun_id": 2, "urun_rengi": "siyah"}

    def test_marked_names_do_not_reach_second_request(self):
        for idea in ("Siyah hoodie, üstünde Zupilo olsun. Neşeli ve sarı bir hava istiyorum.",
                     "Siyah hoodie, ZUPİLO'lu olsun, zupilonun adı da yazsın. Neşeli ve sarı bir hava istiyorum."):
            fake = use_fake(model(**self.ZUPILO), model(urun_id=2, urun_rengi="siyah", simge="gunes", yazi="", studyo_notu="Neşeli"))
            j = self.start(idea)
            sent = design_ai._fold(repr(fake.calls[1]) + str(fake.configs[1].system_instruction))
            self.assertNotIn("zupilo", sent)
            for kept in ("siyah hoodie", design_ai.MOTIF, "neşeli ve sarı bir hava"):
                self.assertIn(design_ai._fold(kept), sent)
            self.assertEqual((j["step"], j["original"], j["starter"]), ("hazir", True, False))
            self.assertTrue(j["message"].startswith("Bu, özgün bir tasarım önerisi."))
            self.assertEqual(j["design"]["fields"]["symbol"], "gunes")

    def test_names_are_found_in_different_spellings(self):
        clean = lambda text, *names: design_ai._without(text, names)[0]
        self.assertEqual(clean("Kaptan Zupi'nin ve kaptan-zupi", "Kaptan Zupi"), f"{design_ai.MOTIF} ve {design_ai.MOTIF}")
        self.assertEqual(clean("ZŞK'li gözlük, zşkara", "ZŞK"), f"{design_ai.MOTIF} gözlük, zşkara")
        self.assertEqual(clean("Zupi Kaptan Zupi", "Kaptan Zupi", "Zupi"), f"{design_ai.MOTIF} {design_ai.MOTIF}")
        self.assertEqual(design_ai._without("Mavi kupa", ["Zupilo", "!"]), ("Mavi kupa", False))

    def test_unusable_result_opens_starter_preview(self):
        ok = {"urun_id": 2, "urun_rengi": "siyah", "yazi": "", "studyo_notu": "", "simge": "ay"}
        for second in (model(**{**ok, "telifli": True}), model(**{**ok, "yazi": "Zupilo"}), model(**{**ok, "telifli": None}),
                       model(**{**ok, "studyo_notu": "zupilonun sarısı"}), model(**{**ok, "cizilemeyen": ["dans eden ZUPİLO"]}),
                       model(**{**ok, "yazi": "x" * 45 + " Zupilo"}), model(**{**ok, "simge": "yok"}), RuntimeError("hata")):
            before = tickets()
            fake = use_fake(model(**self.ZUPILO), second)
            j = self.start("Siyah hoodie, üstünde Zupilo olsun")
            f = j["design"]["fields"]
            self.assertEqual((j["step"], j["starter"], j["message"]), ("hazir", True, design_ai.STARTER))
            self.assertEqual((f["product_id"], f["product_color"], f["print_text"], f["symbol"], f["note"]), (2, "siyah", "", "yok", ""))
            self.assertEqual((j["session"]["id"], j["undrawable"]), (10, []))
            self.assertNotIn("zupilo", design_ai._fold(json.dumps(j, ensure_ascii=False)))
            self.assertEqual(len(fake.calls), 2, "başlangıç önizlemesi için ek istek yapılmamalı")
            self.assertEqual(tickets(), before)

    def test_no_request_when_names_cannot_be_removed(self):
        for names in ([], ["Başka Yazım"]):
            fake = use_fake(model(**{**self.ZUPILO, "telifli_ifadeler": names, "urun_id": 0, "urun_rengi": "belirsiz"}))
            j = self.start("Zupilo olsun")
            self.assertEqual((j["starter"], j["design"]["fields"]["product_id"], len(fake.calls)), (True, 1, 1))
            self.assertIn("Ürün belirtmediğin için", j["message"])

    def test_missing_product_and_color_come_from_first_step(self):
        use_fake(model(**self.ZUPILO), model(urun_id=0, urun_rengi="belirsiz", simge="ay"))
        f = self.start("Siyah hoodie, üstünde Zupilo olsun")["design"]["fields"]
        self.assertEqual((f["product_id"], f["product_color"], f["text_color"]), (2, "siyah", "beyaz"))

    def test_session_button_selects_catalog_product(self):
        use_fake(model(**self.TELIF))
        s = self.ask().get_json()["session"]
        conn = db.get_connection()
        try:
            row = conn.execute("SELECT product_name, current_price_kurus FROM products WHERE product_id = ?", (s["id"],)).fetchone()
        finally:
            conn.close()
        self.assertEqual((s["name"], s["price"]), (row[0], f"{row[1] // 100} TL"))
        self.assertIn("tasarım seansı (30 dk)", s["name"])
        page = (ROOT / "website" / "siparis.html").read_text(encoding="utf-8")
        self.assertIn(f'<option value="{s["id"]}" data-price="{row[1] // 100}" data-min="1">{s["name"]} · {s["price"]}</option>', page)

    def test_messages_avoid_copy_wording(self):
        for text in (design_ai.COPYRIGHT, design_ai.STARTER):
            self.assertNotRegex(text.casefold(), "benzer|aynısı")


class SubmitTests(DesignCase):
    def test_invalid_fields_are_rejected(self):
        for change in ({"product_id": 9}, {"product_id": "1"}, {"product_id": True}, {"product_color": "<b>"}, {"text_color": ""},
                       {"symbol": "ejderha"}, {"symbol_color": "#fff"}, {"position": "orta"}, {"style": None},
                       {"print_text": "a" * 41}, {"print_text": "a\u202eb"}, {"note": "a" * 501}, {"svg": "<svg/>"},
                       {"name": "Ad"}, {"email": "a@example.com"}):
            self.assertEqual(self.open(**change).status_code, 400, change)
            self.assertEqual(self.submit({**FIELDS, **change}).status_code, 400, change)
        for bad in (None, [], "x"):
            self.assertEqual(self.c.post(URL + "/open", json={"fields": bad}).status_code, 400)

    def test_symbol_color_defaults_to_text_color(self):
        self.assertEqual(self.open(symbol_color="").get_json()["design"]["fields"]["symbol_color"], "beyaz")

    def test_no_record_without_consent_or_content(self):
        before = tickets()
        self.open()
        for change in ({"kvkk": False}, {"kvkk": None}, {"name": ""}, {"email": "x"}):
            self.assertEqual(self.submit(**change).status_code, 400, change)
        empty = {**FIELDS, "print_text": "", "symbol": "yok"}
        self.assertIn("design", self.submit(empty).get_json()["errors"])
        self.assertEqual(tickets(), before)
        self.assertEqual(self.submit({**empty, "note": "Kendi fotoğrafım"}).status_code, 201)

    def test_draft_belongs_to_session_and_is_sent_once(self):
        did = self.open().get_json()["design"]["id"]
        other = app.test_client()
        self.assertEqual(other.post(URL + "/pending", json={"design_id": did}).status_code, 404)
        self.assertEqual(self.submit(client=other, design_id=did).status_code, 404)
        self.assertEqual(self.c.post(URL + "/pending", json={"design_id": did}).status_code, 200)
        self.assertEqual(self.submit(design_id=did).status_code, 201)
        self.assertEqual(self.submit(design_id=did).status_code, 404)

    def test_order_and_design_drafts_are_separate(self):
        did = self.open().get_json()["design"]["id"]
        self.assertEqual(self.c.post("/api/assistant/customer/confirm", json={"pending_id": did, "kvkk": True}).status_code, 404)
        self.assertEqual(self.submit(design_id=did).status_code, 201)

    def test_studio_mail_has_plain_summary(self):
        with mock.patch.object(mailer, "notify_studio") as notify:
            self.submit({**FIELDS, "print_text": "<b>Dalga</b>"})
        subject, body = notify.call_args.args
        self.assertRegex(subject, r"^Dropix · Yeni tasarım talebi T-\d{6}$")
        for line in ("Ürün: Tişört baskı", "Yazı: <b>Dalga</b>", "Simge rengi: Mavi", design.COPYRIGHT_CHECK):
            self.assertIn(line, body)



class CrmCase(DesignCase):
    def setUp(self):
        super().setUp()
        self.no = self.submit({**FIELDS, "note": "Kulüp için"}).get_json()["ticket_no"]
        self.tid = int(self.no[2:])
        self.crm = app.test_client()
        with self.crm.session_transaction() as s:
            s["admin_id"], s["admin_role"], s["admin_email"] = 1, "destek", "destek@dropix.test"


class CrmTests(CrmCase):
    def test_request_is_listed_with_design(self):
        listed = lambda q: [t["ticket_id"] for t in self.crm.get(f"/api/admin/tickets?view=tumu&{q}").get_json()["tickets"]]
        self.assertIn(self.tid, listed("category=tasarim&source=asistan"))
        self.assertNotIn(self.tid, listed("category=teklif"))
        d = self.crm.get(f"/api/admin/tickets/{self.tid}").get_json()
        self.assertEqual((d["ticket"]["category"], d["ticket"]["is_synthetic"]), ("tasarim", 0))
        self.assertEqual(d["design"]["fields"], {**FIELDS, "note": "Kulüp için"})
        self.assertIn(["Simge rengi", "Mavi"], d["design"]["summary"])
        self.assertEqual(d["design"]["check"], "Telif kontrolü stüdyoda yapılır.")
        self.assertEqual(d["templates"][0]["label"], "Tasarım talebini aldık")

    def test_reply_works(self):
        with mock.patch.object(mailer, "mail_enabled", return_value=True), \
                mock.patch.object(mailer, "send_reply", return_value=True) as send:
            self.assertIsNone(self.crm.get(f"/api/admin/tickets/{self.tid}").get_json()["reply_blocked"])
            p = self.crm.post(f"/api/admin/tickets/{self.tid}/reply/preview",
                              json={"subject": "Tasarım talebini aldık", "body": "Merhaba, talebini aldık."}).get_json()
            r = self.crm.post(f"/api/admin/tickets/{self.tid}/reply", json={"code": p["code"]})
        self.assertEqual((r.status_code, send.call_args.args[0]), (200, CONTACT["email"]))

    def test_other_messages_are_unchanged(self):
        r = self.c.post("/api/contact", json={"name": "Deneme", "email": "a@ornek.test", "topic": "soru",
                                              "message": "Kupa için soru soruyorum.", "kvkk": True})
        d = self.crm.get(f"/api/admin/tickets/{int(r.get_json()['ticket_no'][2:])}").get_json()
        self.assertEqual((d["ticket"]["category"], d["design"]), ("soru", None))
        self.assertNotIn("Tasarım talebini aldık", [t["label"] for t in d["templates"]])

    def test_profile_and_seed(self):
        from database.seed.seed import reset_synthetic
        conn = db.get_connection()
        try:
            reset_synthetic(conn)
        finally:
            conn.rollback()
            conn.close()
        self.assertEqual(count("SELECT COUNT(*) FROM design_requests WHERE ticket_id = ?", self.tid), 1)


class DesktopLinkTests(DesignCase):
    def test_link_has_only_design_fields_in_fragment(self):
        import base64
        from dropix_desktop.client import MAX_URL, Client
        client = Client("http://127.0.0.1:5000")
        url = client.design_url({**FIELDS, "print_text": "Şık", "name": "Ad", "email": "a@example.com"})
        page, raw = url.split("#tasarim=")
        self.assertEqual(page, "http://127.0.0.1:5000/")
        fields = json.loads(base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4)))
        self.assertEqual(fields, {**FIELDS, "print_text": "Şık"})
        self.assertEqual(self.c.post(URL + "/open", json={"fields": fields}).status_code, 200)
        self.assertLessEqual(len(client.design_url({**FIELDS, "note": "🎨" * 500})), MAX_URL)


NODE = shutil.which("node")


@unittest.skipUnless(NODE, "Node yok: çizim kodu testleri atlandı (projenin çalışması için gerekmez)")
class PreviewTests(unittest.TestCase):
    """design-preview.js'i sahte bir belgeyle çalıştırır; tarayıcı açılmaz."""
    SCRIPT = """
const D = require(process.argv[1]);
let raw = ""; process.stdin.on("data", c => raw += c).on("end", () => {
  const input = JSON.parse(raw), made = [];
  const node = t => ({ tag: t, attrs: {}, children: [], setAttribute(k, v) { this.attrs[k] = v; }, appendChild(n) { this.children.push(n); } });
  const doc = { createElementNS: (ns, t) => { const n = node(t); made.push(t); return n; } };
  const kind = f => input.options.products.find(p => p.id === f.product_id).kind;
  const out = input.designs.map(f => {
    const texts = [], walk = n => { if (n.tag === "text") texts.push(n.textContent); n.children.forEach(walk); };
    walk(D.render(f, input.options, doc));
    const place = D.layout(f, kind(f));
    return { texts, place, widths: place.text ? place.text.lines.map(l => D.measure(l, place.text.size, f.style)) : [], warnings: D.colorWarnings(f, input.options) };
  });
  process.stdout.write(JSON.stringify({ out, tags: [...new Set(made)], symbols: Object.keys(D.SYMBOLS), styles: Object.keys(D.STYLES),
    kinds: Object.fromEntries(Object.entries(D.KINDS).map(([k, v]) => [k, Object.keys(v.areas)])) }));
});"""

    def draw(self, *designs):
        conn = db.get_connection()
        try:
            opts = design.options(conn)
        finally:
            conn.close()
        run = subprocess.run([NODE, "-e", self.SCRIPT, str(ROOT / "website" / "js" / "design-preview.js")], timeout=60,
                             input=json.dumps({"options": opts, "designs": [{**FIELDS, **d} for d in designs]}),
                             capture_output=True, encoding="utf-8")
        self.assertEqual(run.returncode, 0, run.stderr)
        return json.loads(run.stdout)

    def test_lists_match_drawing_code(self):
        r = self.draw({})
        self.assertEqual(set(r["symbols"]) | {"yok"}, set(design.SYMBOLS))
        self.assertEqual(set(r["styles"]), set(design.STYLES))
        self.assertEqual({k: set(v) for k, v in r["kinds"].items()}, {k: set(v) for k, v in design.POSITIONS.items()})

    def test_every_text_fits_its_area(self):
        texts = ("W" * 40, "MÜHENDİSLİK FAKÜLTESİ BAHAR ŞENLİĞİ 2026", "Afyonkarahisarlılaştıramadıklarımızdan", "a", "Ş Ğ " * 10)
        designs = [{"product_id": pid, "position": pos, "style": style, "symbol": symbol, "print_text": text.strip()}
                   for pid, kind in design.KINDS.items() for pos in design.POSITIONS[kind]
                   for style in design.STYLES for symbol in ("yok", "dag") for text in texts]
        for d, r in zip(designs, self.draw(*designs)["out"]):
            x, y, w, h = r["place"]["area"]
            t, s = r["place"]["text"], r["place"]["symbol"]
            self.assertTrue(all(width <= w + 0.01 for width in r["widths"]), d)
            self.assertGreaterEqual(t["y"], y - 0.01, d)
            self.assertLessEqual(t["y"] + t["step"] * len(t["lines"]), y + h + 0.01, d)
            self.assertEqual("".join(t["lines"]).replace(" ", ""), d["print_text"].replace(" ", ""), "yazı eksilmemeli")
            if s:
                self.assertTrue(x <= s["x"] and s["x"] + s["size"] <= x + w and s["y"] + s["size"] <= t["y"] + 0.01, d)

    def test_markup_is_drawn_as_text(self):
        evil = "<script>alert(1)</script><svg onload=x>"
        r = self.draw({"print_text": evil, "position": "sirt"})
        self.assertEqual("".join(r["out"][0]["texts"][:-1]).replace(" ", ""), evil.replace(" ", ""))
        self.assertLessEqual(set(r["tags"]), {"svg", "title", "rect", "clipPath", "g", "path", "ellipse", "text"})
        for name in ("design-preview.js", "design.js"):
            code = (ROOT / "website" / "js" / name).read_text(encoding="utf-8")
            self.assertNotRegex(code, r"innerHTML|insertAdjacentHTML|document\.write|\beval\(", name)

    def test_low_contrast_warns_with_suggestion(self):
        same, close, fine, unused = self.draw(
            {"product_color": "siyah", "text_color": "siyah", "symbol_color": "lacivert"}, {"product_color": "beyaz", "text_color": "sari"},
            {"product_color": "beyaz", "text_color": "siyah"}, {"print_text": "", "symbol": "yok", "text_color": "siyah"})["out"]
        self.assertEqual([(w["field"], w["suggestion"]["key"]) for w in same["warnings"]],
                         [("text_color", "beyaz"), ("symbol_color", "beyaz")])
        self.assertEqual([(w["field"], w["suggestion"]["key"]) for w in close["warnings"]], [("text_color", "siyah")])
        self.assertEqual((fine["warnings"], unused["warnings"]), ([], []))


@unittest.skipUnless(NODE, "Node yok: arayüz testi atlandı")
class MessageOrderTests(unittest.TestCase):
    """design.js'i sahte bir belgeyle çalıştırır: önce müşterinin fikri, altında yanıt ve seçenekler."""
    SCRIPT = """
class N {
  constructor(tag, attrs, text) { this.tag = tag; this.attrs = attrs || {}; this.own = text || ""; this.kids = []; this.on = {}; this.value = ""; }
  appendChild(n) { this.kids.push(n); return n; }
  replaceChildren(...n) { this.kids = n; }
  setAttribute(k, v) { this.attrs[k] = v; }
  addEventListener(t, f) { this.on[t] = f; }
  focus() {}
  set textContent(v) { this.own = v; this.kids = []; }
  get textContent() { return this.own + this.kids.map(k => k.textContent).join(""); }
  all(tag) { return this.kids.flatMap(k => (k.tag === tag ? [k] : []).concat(k.all(tag))); }
}
global.window = { DropixDesign: { render: () => new N("svg"), colorWarnings: () => [] } };
const store = {};
global.sessionStorage = { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = v; } };
require(process.argv[1]);
let raw = ""; process.stdin.on("data", c => raw += c).on("end", async () => {
  const answers = JSON.parse(raw), sent = [], screens = [], view = new N("div");
  const post = (url, body) => { sent.push(body); return Promise.resolve(answers.shift()); };
  const wait = () => new Promise(r => setTimeout(r, 5));
  const shot = () => screens.push(view.kids.map(k => k.textContent));
  window.DropixDesignForm(view, { post, el: (t, a, x) => new N(t, a, x), api: "/d", errorText: j => j.error, timeout: "" }, null);
  const say = async text => { view.all("textarea")[0].value = text; view.all("form")[0].on.submit({ preventDefault() {} }); await wait(); shot(); };
  await say("FIKIR"); await say("YANIT");
  view.all("button").find(b => b.textContent === "Özgün bir tasarım yap").on.click(); await wait(); shot();
  process.stdout.write(JSON.stringify({ screens, sent }));
});"""

    def test_customer_idea_is_above_reply_and_options(self):
        opts = {"products": [{"id": 1, "name": "Tişört", "price": "350 TL", "min": 1, "kind": "tisort"}], "symbols": [], "styles": [],
                "colors": [], "positions": {"tisort": [{"key": "gogus", "label": "Göğüs"}]}, "text_max": 40, "note_max": 500}
        session = {"id": 10, "name": "Seans", "price": "150 TL"}
        answers = [{"ok": True, "step": "sorular", "message": "SORU"},
                   {"ok": True, "step": "telif", "message": "TELIF", "original_id": "O", "session": session},
                   {"ok": True, "step": "hazir", "message": design_ai.STARTER, "undrawable": [], "original": True, "starter": True,
                    "session": session, "options": opts, "design": {"id": "D", "fields": {**FIELDS, "print_text": "", "symbol": "yok"}}}]
        run = subprocess.run([NODE, "-e", self.SCRIPT, str(ROOT / "website" / "js" / "design.js")], timeout=60,
                             input=json.dumps(answers), capture_output=True, encoding="utf-8")
        self.assertEqual(run.returncode, 0, run.stderr)
        out = json.loads(run.stdout)
        question, notice, preview = out["screens"]
        self.assertEqual(question[:2], ["FIKIR", "SORU"])
        self.assertEqual(notice[:4], ["FIKIR", "YANIT", "TELIF", "Özgün bir tasarım yap"])
        self.assertIn("Stüdyoda birlikte tasarlayalım", notice[5])
        self.assertEqual(preview[0], design_ai.STARTER)
        self.assertIn("Stüdyoda birlikte tasarlayalım", " ".join(preview))
        self.assertEqual([m.get("original_id") for m in out["sent"]], [None, None, "O"])


@unittest.skipUnless(NODE, "Node yok: iş föyü testleri atlandı")
class JobSheetTests(CrmCase):
    """job-sheet.js ve messages.js'i sahte bir belgeyle çalıştırır; yazdırma penceresi açılmaz."""
    SCRIPT = """
class N {
  constructor(tag) { this.tag = tag; this.own = ""; this.kids = []; this.attrs = {}; this.style = {}; this.dataset = {}; this.innerHTML = ""; }
  setAttribute(k, v) { this.attrs[k] = v; }
  appendChild(n) { this.kids.push(n); return n; }
  addEventListener() {}
  querySelector() { return new N("x"); }
  set textContent(v) { this.own = v; }
  get textContent() { return this.own + this.kids.map(k => k.textContent).join(""); }
  all(f) { return this.kids.flatMap(k => (f(k) ? [k] : []).concat(k.all(f))); }
}
const byId = {};
global.window = { DropixDesign: require(process.argv[1] + "/website/js/design-preview.js") };
global.document = { getElementById: id => byId[id] = byId[id] || new N(id), querySelector: () => new N("x"), addEventListener() {},
  createElement: t => new N(t), createElementNS: (ns, t) => new N(t) };
global.location = { hash: "" };
["app", "job-sheet", "messages"].forEach(f => {
  if (f === "messages") window.CRM.register = (name, view) => { window.view = view; };
  require(process.argv[1] + "/crm/js/" + f + ".js");
});
let raw = ""; process.stdin.on("data", c => raw += c).on("end", async () => {
  const S = window.DropixJobSheet, input = JSON.parse(raw), out = { screens: [], sheets: [], fits: [] };
  window.CRM.screens = ["mesajlar"];
  for (const d of input.details) {
    window.CRM.api = () => Promise.resolve(d);
    location.hash = "#mesajlar/" + d.ticket.ticket_id;
    window.view(new N("main"), [String(d.ticket.ticket_id)]);
    await new Promise(r => setTimeout(r, 5));
    out.screens.push(byId["msg-detail"].innerHTML);
    if (!d.design) continue;
    const s = S.build(d, "T-000123"), text = t => s.all(n => n.tag === t).map(n => n.textContent);
    out.sheets.push({ all: s.textContent, tags: s.all(() => true).map(n => n.tag), dt: text("dt"), dd: text("dd"), h2: text("h2"),
      p: text("p"), caption: text("figcaption"), logo: s.all(n => n.tag === "img")[0].src });
  }
  out.fits = input.texts.map(([box, t]) => { const f = S.fit(t, S[box]); return { ...f, used: f.lines * f.size * S.PT * S.LINE, height: S[box].height }; });
  process.stdout.write(JSON.stringify(out));
});"""

    def run_js(self, details=(), texts=()):
        run = subprocess.run([NODE, "-e", self.SCRIPT, str(ROOT)], timeout=60, capture_output=True, encoding="utf-8",
                             input=json.dumps({"details": list(details), "texts": list(texts)}))
        self.assertEqual(run.returncode, 0, run.stderr)
        return json.loads(run.stdout)

    def detail(self, **change):
        no = self.submit({**FIELDS, **change}).get_json()["ticket_no"]
        return self.crm.get(f"/api/admin/tickets/{int(no[2:])}").get_json()

    def test_sheet_has_all_fields(self):
        d = self.detail(note="Kulüp için")
        s, empty = self.run_js([d, self.detail(print_text="", symbol="yok", note="Yalnızca not")])["sheets"]
        self.assertEqual(dict(zip(s["dt"], s["dd"])), {
            "Ürün": d["design"]["summary"][0][1], "Önizleme rengi": "Siyah", "Yazı": "Dalga", "Yazı rengi": "Beyaz", "Stil": "Sade",
            "Simge": "Dalga", "Simge rengi": "Mavi", "Konum": "Göğüs ortası"})
        y, m, day = d["ticket"]["created_at"][:10].split("-")
        self.assertEqual(s["p"], ["T-000123", f"{day}.{m}.{y}", CONTACT["name"], "Kulüp için"])
        self.assertEqual(s["h2"], ["Talep numarası", "Talep tarihi", "Müşteri", "Stüdyoya not", "Hazırlayan", "Teslim tarihi",
                                   "Telif kontrolü yapıldı"])
        self.assertEqual(s["caption"], ["Temsilidir; baskı dosyası değildir. Son tasarım stüdyoda hazırlanır."])
        self.assertEqual((s["logo"], s["tags"].count("svg")), ("/assets/brand/logo.svg", 1))
        self.assertTrue((ROOT / "website" / "assets" / "brand" / "logo.svg").is_file())
        values = dict(zip(empty["dt"], empty["dd"]))
        self.assertEqual([values[k] for k in ("Yazı", "Yazı rengi", "Stil", "Simge", "Simge rengi")], ["Yok", "—", "—", "Simge yok", "—"])

    def test_sheet_has_no_email(self):
        d = self.detail(note="Bana TASARIM@example.com adresinden yazın")
        self.assertEqual(d["ticket"]["sender_email"], CONTACT["email"])
        text = self.run_js([d])["sheets"][0]["all"]
        self.assertNotIn(CONTACT["email"], text.lower())
        self.assertIn("Bana [e-posta] adresinden yazın", text)

    def test_markup_stays_text(self):
        evil = "<script>x</script><img src=x>"
        plain = self.run_js([self.detail(note="Not")])["sheets"][0]
        s = self.run_js([self.detail(print_text=evil, note=evil)])["sheets"][0]
        self.assertEqual((s["dd"][2], s["p"][-1]), (evil, evil))
        self.assertEqual(set(s["tags"]), set(plain["tags"]))
        code = (ROOT / "crm" / "js" / "job-sheet.js").read_text(encoding="utf-8")
        self.assertNotRegex(code, r"innerHTML|insertAdjacentHTML|document\.write|\beval\(")

    def test_button_only_on_design_requests(self):
        r = self.c.post("/api/contact", json={"name": "Deneme", "email": "a@ornek.test", "topic": "teklif",
                                              "message": "Kupa için teklif istiyorum.", "kvkk": True})
        other = self.crm.get(f"/api/admin/tickets/{int(r.get_json()['ticket_no'][2:])}").get_json()
        design_screen, other_screen = self.run_js([self.detail(), other])["screens"]
        self.assertIn("İş föyü (PDF)", design_screen)
        self.assertIn("Kupa için teklif istiyorum.", other_screen)
        self.assertNotIn("İş föyü", other_screen)

    def test_only_message_roles_can_open(self):
        for role, status in (("yonetici", 200), ("destek", 200), ("uretim", 403), ("pazarlama", 403)):
            with self.crm.session_transaction() as s:
                s["admin_role"] = role
            self.assertEqual(self.crm.get(f"/api/admin/tickets/{self.tid}").status_code, status, role)
        self.assertEqual(app.test_client().get(f"/api/admin/tickets/{self.tid}").status_code, 401)

    def test_longest_texts_fit_their_boxes(self):
        texts = [["NOTE", t] for t in ("W" * 500, "🎨" * 500, "a\n" * 249 + "a", "Uzun bir not " * 38, ("W" * 60 + "\n") * 8, "Kısa")]
        texts += [["NAME", "W" * 80], ["NAME", "🎨" * 80], ["NAME", "Deneme"]]
        for (box, text), f in zip(texts, self.run_js(texts=texts)["fits"]):
            self.assertLessEqual(f["used"], f["height"], text[:20])
            self.assertGreaterEqual(f["size"], 8, text[:20])
            self.assertEqual(re.sub(r"[\s/]", "", f["text"]), re.sub(r"\s", "", text), "metin eksilmemeli")

    def test_rows_add_up_to_one_page(self):
        css = (ROOT / "crm" / "css" / "crm.css").read_text(encoding="utf-8")
        rows, gap, height, pad = re.search(r"\.job-sheet \{\s*display: grid; grid-template-rows: ([^;]+); gap: (\d+)mm;"
                                           r" width: 210mm; height: (\d+)mm; padding: (\d+)mm", css).groups()
        rows = [int(x) for x in re.findall(r"\d+", rows)]
        self.assertLessEqual(sum(rows) + int(gap) * (len(rows) - 1) + 2 * int(pad), int(height))
        self.assertLess(int(height), 297)


if __name__ == "__main__":
    unittest.main()
