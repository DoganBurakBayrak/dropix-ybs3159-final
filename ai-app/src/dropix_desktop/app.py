"""Dropix Asistan masaüstü uygulaması (Tkinter, yalnızca standart kütüphane).

Başlatıcı: ai-app/src/dropix_asistan.pyw. Uygulama Flask sunucusuna bağlanır; Gemini yalnızca sunucuda çağrılır.
Ağ istekleri arka plan iş parçacığında çalışır, sonuç kuyrukla arayüze döner (pencere donmaz).
"""
import ctypes
import queue
import sys
import threading
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import messagebox, ttk

from .client import GENERIC, SERVER_DOWN, Client, ServerDown

APP_ID = "Dropix.Asistan"   # Windows görev çubuğunda Python yerine kendi simgemiz görünsün
ICON = Path(__file__).resolve().parents[2] / "assets" / "dropix.ico"
TITLE = "Dropix Asistan"

# Marka renkleri (website/css/tokens.css)
BLACK, WHITE, NAVY, GRAY, ACCENT = "#0E0E10", "#FFFFFF", "#1A2B4C", "#F3F4F6", "#FF6B2C"
ERROR, SUCCESS, MUTED = "#B42318", "#067647", "#4B5563"
HEAD = "Bahnschrift"
BODY = "Segoe UI"

DEMO_EMAIL = "yonetici@dropix.test"
EXPIRED = "Özetin süresi doldu, asistandan yeniden isteyebilirsin."
DESIGN_HELLO = ("Aklındaki tasarımı yaz: hangi ürün, üstünde ne olsun, hangi renkler? "
                "Ad, telefon ya da e-posta yazma; talebi sitede gönderirken ayrı bir formda sorulur.")
DESIGN_NOTE = ("Temsilidir; son tasarım stüdyoda hazırlanır, renk seçenekleri stüdyoda netleşir. "
               "Önizleme, düzenleme ve stüdyoya gönderme sitede yapılır.")
ORDER_LABELS = [("product", "Ürün"), ("quantity", "Adet"), ("unit_price", "Birim fiyat"), ("total", "Toplam"),
                ("date", "Tarih"), ("time", "Saat"), ("note", "Fikir notu"), ("name", "Ad"),
                ("phone", "Telefon"), ("email", "E-posta")]


def error_text(j):
    errors = j.get("errors")
    if isinstance(errors, dict) and errors:
        return " ".join(str(v) for v in errors.values())
    return j.get("error") or GENERIC


class Chat(ttk.Frame):
    """Sohbet kutusu: salt okunur metin + giriş satırı. on_send(metin) ile mesajı dışarı verir."""

    def __init__(self, parent, on_send):
        super().__init__(parent, style="Body.TFrame")
        self.on_send = on_send
        self.text = tk.Text(self, wrap="word", state="disabled", relief="flat", bg=WHITE, fg=BLACK,
                            font=(BODY, 10), padx=10, pady=8, highlightthickness=1, highlightbackground="#D1D5DB")
        bar = ttk.Scrollbar(self, command=self.text.yview)
        self.text.configure(yscrollcommand=bar.set)
        self.text.tag_configure("user", foreground=NAVY, font=(BODY, 10, "bold"), spacing1=6)
        self.text.tag_configure("bot", spacing1=6)
        self.text.tag_configure("error", foreground=ERROR, spacing1=6)
        self.text.tag_configure("warn", foreground=MUTED, font=(BODY, 9, "italic"))
        self.text.tag_configure("typing", foreground=MUTED, font=(BODY, 10, "italic"), spacing1=6)

        row = ttk.Frame(self, style="Body.TFrame")
        self.entry = ttk.Entry(row, font=(BODY, 11))
        self.send_btn = ttk.Button(row, text="Gönder", style="Accent.TButton", command=self._send)
        self.entry.bind("<Return>", lambda e: self._send())
        self.entry.pack(side="left", fill="x", expand=True, ipady=4)
        self.send_btn.pack(side="left", padx=(8, 0))

        row.pack(side="bottom", fill="x", pady=(8, 0))
        bar.pack(side="right", fill="y")
        self.text.pack(side="left", fill="both", expand=True)

    def _send(self):
        msg = self.entry.get().strip()
        if msg and str(self.send_btn["state"]) != "disabled":
            self.entry.delete(0, "end")
            self.on_send(msg)

    def add(self, kind, msg):
        prefix = {"user": "Sen: ", "bot": "Asistan: "}.get(kind, "")
        self.text.configure(state="normal")
        self.text.insert("end", prefix + msg + "\n", kind)
        self.text.configure(state="disabled")
        self.text.see("end")

    def set_busy(self, busy):
        """Beklerken 'yazıyor…' gösterir ve göndermeyi kapatır."""
        self.send_btn.configure(state="disabled" if busy else "normal")
        self.text.configure(state="normal")
        if busy:
            self.text.insert("end", "Asistan yazıyor…\n", "typing")
        else:
            for start, end in reversed(list(zip(*[iter(self.text.tag_ranges("typing"))] * 2))):
                self.text.delete(start, end)
        self.text.configure(state="disabled")
        self.text.see("end")
        if not busy:
            self.entry.focus_set()

    def clear(self):
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.configure(state="disabled")


class CustomerTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, style="Body.TFrame", padding=12)
        self.app, self.client, self.messages = app, Client(), []
        top = ttk.Frame(self, style="Body.TFrame")
        ttk.Label(top, text="Ürün, fiyat ve saatleri sor; fikrini anlat, sipariş özeti hazırlayalım.",
                  style="Muted.TLabel").pack(side="left")
        ttk.Button(top, text="Sohbeti temizle", command=self.clear).pack(side="right")
        self.design_messages = None     # None: sohbet; liste: "Tasarımını anlat" açık
        self.design_btn = ttk.Button(top, text="Tasarımını anlat", command=self.toggle_design)
        self.design_btn.pack(side="right", padx=(0, 8))
        top.pack(fill="x", pady=(0, 8))
        self.card = ttk.Frame(self, style="Body.TFrame")
        self.card.pack(side="bottom", fill="x")
        self.chat = Chat(self, self.send)
        self.chat.pack(fill="both", expand=True)

    # ---------- Tasarımını anlat: özet metin olarak gösterilir, önizleme sitede açılır ----------
    def toggle_design(self):
        self.design_messages = [] if self.design_messages is None else None
        on = self.design_messages is not None
        self.design_btn.configure(text="Sohbete dön" if on else "Tasarımını anlat")
        self.chat.add("bot", DESIGN_HELLO if on else "Sohbete döndük. Ürün, fiyat ve sipariş için yazabilirsin.")

    def send_design(self, original_id=None):
        messages = list(self.design_messages)
        self.chat.set_busy(True)
        self.app.run(lambda: self.client.design(messages, original_id), lambda j: self._design_reply(j, messages))

    def _design_reply(self, j, messages):
        self.chat.set_busy(False)
        if not j.get("ok"):
            self.chat.add("error", error_text(j))
            if self.design_messages is not None:
                self.design_messages = messages[:-1] if j.get("status") != 409 else []
            return
        self.chat.add("bot", j.get("message", ""))
        step, session = j.get("step"), j.get("session")
        asked = messages + [{"role": "assistant", "text": j.get("message", "")}] if step == "sorular" else []
        if self.design_messages is not None:
            self.design_messages = asked        # özet ya da telif yanıtından sonra yeni fikir baştan başlar
        if step == "sorular":
            return
        box = self._empty_card("Tasarım özeti" if step == "hazir" else "Nasıl devam edelim?")
        row = 0
        if step == "hazir":
            for row, (label, value) in enumerate(j["design"]["summary"], 1):
                ttk.Label(box, text=label, style="CardKey.TLabel").grid(row=row, column=0, sticky="nw", padx=(0, 12))
                ttk.Label(box, text=value, style="Card.TLabel", wraplength=520).grid(row=row, column=1, sticky="w")
            fields = j["design"]["fields"]
            ttk.Label(box, text=DESIGN_NOTE, style="CardKey.TLabel", wraplength=600).grid(
                row=row + 1, column=0, columnspan=2, sticky="w", pady=(6, 0))
            ttk.Button(box, text="Sitede önizle", style="Accent.TButton",
                       command=lambda: webbrowser.open(self.client.design_url(fields))).grid(
                row=row + 2, column=0, columnspan=2, sticky="w", pady=(8, 0))
        elif j.get("original_id"):
            original = ttk.Button(box, text="Özgün bir tasarım yap", style="Accent.TButton")

            def make():
                original.configure(state="disabled")
                self.design_messages = messages
                self.design_btn.configure(text="Sohbete dön")
                self.send_design(j["original_id"])
            original.configure(command=make)
            original.grid(row=1, column=0, sticky="w")
        if session and (step == "telif" or j.get("undrawable") or j.get("starter")):
            ttk.Button(box, text="Stüdyoda birlikte tasarlayalım", command=lambda: webbrowser.open(
                f"{self.client.base_url}/siparis.html?urun={session['id']}")).grid(
                row=row + 3, column=0, columnspan=2, sticky="w", pady=(8, 0))
            ttk.Label(box, text=f"{session['name']} · {session['price']}. Seansta da telifli karakter ve logo basılmaz.",
                      style="CardKey.TLabel", wraplength=600).grid(row=row + 4, column=0, columnspan=2, sticky="w")

    def _empty_card(self, title):
        for w in self.card.winfo_children():
            w.destroy()
        box = ttk.LabelFrame(self.card, text=title, style="Card.TLabelframe", padding=10)
        box.pack(fill="x", pady=(10, 0))
        return box

    def send(self, msg):
        if self.design_messages is not None:
            self.chat.add("user", msg)
            self.design_messages.append({"role": "user", "text": msg})
            return self.send_design()
        self.messages.append({"role": "user", "text": msg})
        self.chat.add("user", msg)
        self.chat.set_busy(True)
        self.app.run(lambda: self.client.customer(self.messages[-10:]), self._reply)

    def _reply(self, j):
        self.chat.set_busy(False)
        if not j.get("ok"):
            self.chat.add("error", j.get("error") or GENERIC)
            return
        self.messages.append({"role": "assistant", "text": j.get("reply", "")})
        self.chat.add("bot", j.get("reply", ""))
        if j.get("warning"):
            self.chat.add("warn", j["warning"])
        if j.get("pending_order"):
            self.show_card(j["pending_order"])

    def show_card(self, order):
        """Sipariş özeti kartı: KVKK kutucuğu işaretlenmeden 'Onayla' pasif. Kaydı model değil kullanıcı yapar."""
        box = self._empty_card("Sipariş özeti")
        rows = [(label, order.get(key)) for key, label in ORDER_LABELS if order.get(key) not in (None, "")]
        for i, (label, value) in enumerate(rows):
            ttk.Label(box, text=label, style="CardKey.TLabel").grid(row=i // 2, column=(i % 2) * 2, sticky="w", padx=(0, 6))
            ttk.Label(box, text=str(value), style="Card.TLabel", wraplength=230).grid(
                row=i // 2, column=(i % 2) * 2 + 1, sticky="w", padx=(0, 18))
        r = (len(rows) + 1) // 2
        kvkk = tk.BooleanVar(value=False)
        check = ttk.Checkbutton(box, variable=kvkk, style="Card.TCheckbutton",
                                text="KVKK aydınlatma metnini okudum, bilgilerimin bu sipariş için kullanılmasını onaylıyorum.")
        check.grid(row=r, column=0, columnspan=4, sticky="w", pady=(8, 0))
        link = ttk.Label(box, text="KVKK metnini aç", style="Link.TLabel", cursor="hand2")
        link.bind("<Button-1>", lambda e: webbrowser.open(self.client.base_url + "/kvkk.html"))
        link.grid(row=r + 1, column=0, columnspan=2, sticky="w")
        ok = ttk.Button(box, text="Onayla", style="Accent.TButton", state="disabled")
        ok.grid(row=r + 1, column=3, sticky="e", pady=(6, 0))
        status = ttk.Label(box, text="", style="Card.TLabel", wraplength=600)
        status.grid(row=r + 2, column=0, columnspan=4, sticky="w", pady=(6, 0))
        kvkk.trace_add("write", lambda *a: ok.configure(state="normal" if kvkk.get() else "disabled"))

        def done(j):
            if j.get("ok"):
                status.configure(text=j.get("message", ""), foreground=SUCCESS)
                check.configure(state="disabled")
                self.messages = []   # kişisel bilgiler sonraki isteklere gitmesin
                return
            if isinstance(j.get("errors"), dict) and "pending_id" in j["errors"]:
                status.configure(text=EXPIRED, foreground=ERROR)
                check.configure(state="disabled")
                return
            status.configure(text=error_text(j), foreground=ERROR)
            ok.configure(state="normal" if kvkk.get() else "disabled")

        def confirm():
            if not kvkk.get():
                return
            ok.configure(state="disabled")
            status.configure(text="Kaydediliyor…", foreground=MUTED)
            self.app.run(lambda: self.client.confirm(order.get("id")), done)

        ok.configure(command=confirm)

    def clear(self):
        self.messages = []
        if self.design_messages is not None:
            self.design_messages = []
        self.chat.clear()
        for w in self.card.winfo_children():
            w.destroy()


class CampaignPanel(ttk.Frame):
    """'Kampanya metni yaz': model yalnızca metin önerir; kayıt 'Taslak olarak kaydet' butonuyla olur."""

    def __init__(self, parent, admin):
        super().__init__(parent, style="Body.TFrame", padding=(0, 10, 0, 0))
        self.admin, self.campaign = admin, None
        self.targets = {}
        row = ttk.Frame(self, style="Body.TFrame")
        ttk.Label(row, text="Segment", style="Body.TLabel").pack(side="left")
        self.segment = ttk.Combobox(row, state="readonly", width=24)
        self.segment.pack(side="left", padx=(6, 14))
        self.go = ttk.Button(row, text="Metni yaz", style="Accent.TButton", command=self.write)
        self.go.pack(side="left")
        row.pack(fill="x")
        self.status = ttk.Label(self, text="", style="Body.TLabel", wraplength=700)
        self.status.pack(fill="x", pady=(6, 0))

        self.form = ttk.Frame(self, style="Body.TFrame")
        f = self.form
        f.columnconfigure(1, weight=1)
        self.note = ttk.Label(f, style="Muted.TLabel", wraplength=700)
        self.note.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 6))
        self.name = self._entry(f, "Kampanya adı", 1)
        self.subject = self._entry(f, "E-posta konusu", 2)
        ttk.Label(f, text="E-posta metni", style="Body.TLabel").grid(row=3, column=0, sticky="nw", padx=(0, 8), pady=3)
        self.body = tk.Text(f, height=6, wrap="word", font=(BODY, 10), relief="solid", bd=1)
        self.body.grid(row=3, column=1, sticky="ew", pady=3)
        self.issues = ttk.Label(f, style="Error.TLabel", wraplength=700)
        self.save_btn = ttk.Button(f, text="Taslak olarak kaydet", style="Accent.TButton", command=self.save)
        self.msg = ttk.Label(f, style="Body.TLabel", wraplength=700)

    @staticmethod
    def _entry(parent, label, row):
        ttk.Label(parent, text=label, style="Body.TLabel").grid(row=row, column=0, sticky="nw", padx=(0, 8), pady=3)
        e = ttk.Entry(parent, font=(BODY, 10))
        e.grid(row=row, column=1, sticky="ew", pady=3)
        return e

    def load_options(self, j):
        self.targets = {t["label"]: t["key"] for t in j.get("targets", [])}
        self.segment.configure(values=list(self.targets))
        if self.targets:
            self.segment.current(0)

    def reset(self):
        self.form.pack_forget()
        self.status.configure(text="")
        self.campaign = None

    def write(self):
        seg = self.targets.get(self.segment.get())
        if not seg:
            return
        self.go.configure(state="disabled")
        self.form.pack_forget()
        self.status.configure(text="Asistan yazıyor…", foreground=MUTED)
        self.admin.app.run(lambda: self.admin.client.campaign_text(seg), self._written)

    def _written(self, j):
        self.go.configure(state="normal")
        if j.get("status") == 401:
            return self.admin.expired()
        if not j.get("ok"):
            self.status.configure(text=j.get("error") or GENERIC, foreground=ERROR)
            return
        self.status.configure(text="")
        self.preview(j["campaign"])

    def preview(self, c):
        self.campaign = c
        a = c.get("audience") or {}
        self.note.configure(text=f"{c.get('segment_label')}: {a.get('members')} aktif müşteri · e-posta izinli "
                                 f"{a.get('eposta')}. Metni düzenleyebilirsin; kaydedince "
                                 "Kampanyalar'a taslak olarak düşer, müşterilere mail gitmez.")
        self.name.delete(0, "end")
        self.name.insert(0, c.get("name", ""))
        self.subject.delete(0, "end")
        self.subject.insert(0, c.get("email_subject", ""))
        self._set_text(self.body, c.get("email_text", ""))
        self._show_issues(c.get("issues"))
        self.save_btn.configure(state="normal")
        self.save_btn.grid(row=7, column=1, sticky="e", pady=(6, 0))
        self.msg.configure(text="")
        self.msg.grid(row=8, column=0, columnspan=2, sticky="w", pady=(6, 0))
        self.form.pack(fill="both", expand=True, pady=(8, 0))

    @staticmethod
    def _set_text(widget, value):
        widget.delete("1.0", "end")
        widget.insert("1.0", value or "")

    def _show_issues(self, errors):
        text = " ".join(str(v) for v in (errors or {}).values())
        if text:
            self.issues.configure(text="Kontrol: " + text)
            self.issues.grid(row=6, column=0, columnspan=2, sticky="w", pady=(4, 0))
        else:
            self.issues.grid_remove()

    def save(self):
        c = self.campaign
        fields = {"segment": c["segment"], "name": self.name.get().strip(),
                  "email_subject": self.subject.get().strip(), "email_text": self.body.get("1.0", "end-1c").strip()}
        self.save_btn.configure(state="disabled")
        self.msg.configure(text="Kaydediliyor…", foreground=MUTED)
        self.admin.app.run(lambda: self.admin.client.save_campaign(fields), self._saved)

    def _saved(self, j):
        if j.get("status") == 401:
            return self.admin.expired()
        if j.get("ok"):
            self._show_issues(None)
            self.msg.configure(text=f"{j.get('message', '')} Taslak no: {j.get('campaign_id')}.", foreground=SUCCESS)
            return
        self.save_btn.configure(state="normal")
        self._show_issues(j.get("errors"))
        self.msg.configure(text=j.get("error") or GENERIC, foreground=ERROR)


class AdminTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, style="Body.TFrame", padding=12)
        self.app, self.client, self.messages = app, Client(), []

        # Giriş ekranı (yalnızca demo hesap; şifre bellekte bile tutulmaz, girişten sonra kutu temizlenir)
        self.login_box = ttk.Frame(self, style="Body.TFrame")
        ttk.Label(self.login_box, text="Yönetici girişi", style="H2.TLabel").grid(row=0, column=0, columnspan=2,
                                                                                   sticky="w", pady=(0, 4))
        ttk.Label(self.login_box, text="Yalnızca CRM demo hesabı (yönetici ya da pazarlama rolü).",
                  style="Muted.TLabel").grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 10))
        ttk.Label(self.login_box, text="E-posta", style="Body.TLabel").grid(row=2, column=0, sticky="w", pady=4)
        self.email = ttk.Entry(self.login_box, width=32, font=(BODY, 10))
        self.email.insert(0, DEMO_EMAIL)
        self.email.grid(row=2, column=1, sticky="w", pady=4)
        ttk.Label(self.login_box, text="Şifre", style="Body.TLabel").grid(row=3, column=0, sticky="w", pady=4)
        self.password = ttk.Entry(self.login_box, width=32, show="•", font=(BODY, 10))
        self.password.grid(row=3, column=1, sticky="w", pady=4)
        self.password.bind("<Return>", lambda e: self.login())
        self.login_btn = ttk.Button(self.login_box, text="Giriş yap", style="Accent.TButton", command=self.login)
        self.login_btn.grid(row=4, column=1, sticky="w", pady=(8, 0))
        self.login_msg = ttk.Label(self.login_box, text="", style="Error.TLabel", wraplength=420)
        self.login_msg.grid(row=5, column=0, columnspan=2, sticky="w", pady=(8, 0))

        # Giriş sonrası: Sohbet ve Kampanya metni yaz
        self.main = ttk.Frame(self, style="Body.TFrame")
        top = ttk.Frame(self.main, style="Body.TFrame")
        self.who = ttk.Label(top, text="", style="Muted.TLabel")
        self.who.pack(side="left")
        ttk.Button(top, text="Çıkış", command=self.logout).pack(side="right")
        top.pack(fill="x", pady=(0, 8))
        inner = ttk.Notebook(self.main, style="Inner.TNotebook")
        chat_page = ttk.Frame(inner, style="Body.TFrame", padding=(0, 10, 0, 0))
        self.chat = Chat(chat_page, self.send)
        self.chat.pack(fill="both", expand=True)
        self.campaign = CampaignPanel(inner, self)
        inner.add(chat_page, text="Sohbet")
        inner.add(self.campaign, text="Kampanya metni yaz")
        inner.pack(fill="both", expand=True)
        self.show_login()

    def show_login(self, msg=""):
        self.main.pack_forget()
        self.login_msg.configure(text=msg)
        self.login_box.pack(anchor="nw")

    def login(self):
        email, password = self.email.get().strip(), self.password.get()
        self.password.delete(0, "end")
        if not email or not password:
            self.login_msg.configure(text="E-posta ve şifre gir.")
            return
        self.login_btn.configure(state="disabled")
        self.login_msg.configure(text="")

        def work():
            j = self.client.login(email, password)
            if not j.get("ok"):
                return j
            opts = self.client.campaign_options()   # rol kontrolü: yalnızca yönetici ve pazarlama
            if opts.get("status") == 403:
                self.client.logout()
                return {"ok": False, "error": "Bu hesap asistanı kullanamaz; yönetici ya da pazarlama hesabıyla gir."}
            return {**opts, "email": email}

        self.app.run(work, self._logged_in)

    def _logged_in(self, j):
        self.login_btn.configure(state="normal")
        if not j.get("ok"):
            self.login_msg.configure(text=j.get("error") or GENERIC)
            return
        self.campaign.load_options(j)
        self.who.configure(text=f"Giriş yapıldı: {j['email']}")
        self.login_box.pack_forget()
        self.main.pack(fill="both", expand=True)

    def send(self, msg):
        self.messages.append({"role": "user", "text": msg})
        self.chat.add("user", msg)
        self.chat.set_busy(True)
        self.app.run(lambda: self.client.admin(self.messages[-10:]), self._reply)

    def _reply(self, j):
        self.chat.set_busy(False)
        if j.get("status") == 401:
            return self.expired()
        if not j.get("ok"):
            self.chat.add("error", j.get("error") or GENERIC)
            return
        self.messages.append({"role": "assistant", "text": j.get("reply", "")})
        self.chat.add("bot", j.get("reply", ""))
        if j.get("warning"):
            self.chat.add("warn", j["warning"])

    def _reset(self):
        self.messages = []
        self.chat.clear()
        self.campaign.reset()

    def expired(self):
        self.client.cookies.clear()
        self._reset()
        self.show_login("Oturum kapandı, yeniden giriş yap.")

    def logout(self):
        self._reset()
        self.show_login()
        self.app.run(self.client.logout, lambda j: None)


# Logo simgesi, website/assets/brand/icon.svg ile aynı 120×120 koordinatlar; kareler: (x, y, kenar)
LOGO_PIXELS = [(63, 28, 12), (63, 43, 12), (63, 58, 12), (63, 73, 12), (63, 88, 12), (78, 58, 12), (78, 73, 12), (78, 88, 9), (94, 66, 8), (82, 44, 7)]


def draw_logo(parent, size):
    """Koyu zemin sürümü: turuncu yarım damla, beyaz pikseller."""
    k = size / 120
    curve = [(60 * (1 - t) ** 3 + 126 * (1 - t) ** 2 * t + 78 * (1 - t) * t ** 2 + 26 * t ** 3,
              10 * (1 - t) ** 3 + 114 * (1 - t) ** 2 * t + 162 * (1 - t) * t ** 2 + 74 * t ** 3)
             for t in (i / 20 for i in range(21))]
    arc = [(60 - (34 ** 2 - d * d) ** 0.5, 74 + d) for d in range(0, 35, 2)]
    canvas = tk.Canvas(parent, width=size, height=size, bg=NAVY, highlightthickness=0)
    canvas.create_polygon([v * k for p in curve + arc for v in p], fill=ACCENT, outline="")
    for x, y, s in LOGO_PIXELS:
        canvas.create_rectangle(x * k, y * k, (x + s) * k, (y + s) * k, fill=WHITE, outline="")
    return canvas


class App:
    def __init__(self, root):
        self.root, self.jobs = root, queue.Queue()
        root.title(TITLE)
        try:
            root.iconbitmap(default=str(ICON))
        except tk.TclError:
            pass   # simge yoksa varsayılan simgeyle devam
        root.report_callback_exception = self._unexpected
        scale = root.winfo_fpixels("1i") / 96
        root.geometry(f"{int(860 * scale)}x{int(720 * scale)}")
        root.minsize(int(640 * scale), int(560 * scale))
        root.configure(bg=WHITE)
        self._styles()

        # Sunucu geliştirme modundaysa (FLASK_DEBUG=1) en üstte kırmızı uyarı
        self.dev_banner = tk.Label(root, text="GELİŞTİRME MODU AÇIK", bg=ERROR, fg=WHITE,
                                   font=(BODY, 11, "bold"), pady=6)
        header = tk.Frame(root, bg=NAVY, padx=16, pady=10)
        draw_logo(header, int(38 * scale)).pack(side="left", padx=(0, 4))
        tk.Label(header, text="dropix", bg=NAVY, fg=WHITE, font=(HEAD, 20, "bold")).pack(side="left", padx=(0, 12))
        tk.Label(header, text="Asistan", bg=NAVY, fg=WHITE, font=(BODY, 13)).pack(side="left", pady=(4, 0))
        header.pack(fill="x")
        self.header = header

        self.tabs = ttk.Notebook(root)
        self.customer = CustomerTab(self.tabs, self)
        self.admin = AdminTab(self.tabs, self)
        self.tabs.add(self.customer, text="Müşteri")
        self.tabs.add(self.admin, text="Yönetici")

        self.down = ttk.Frame(root, style="Body.TFrame", padding=40)
        ttk.Label(self.down, text="Sunucuya ulaşılamıyor", style="H2.TLabel").pack(pady=(30, 6))
        ttk.Label(self.down, text=SERVER_DOWN, style="Body.TLabel").pack()
        self.down_msg = ttk.Label(self.down, text="", style="Muted.TLabel")
        self.down_msg.pack(pady=(6, 0))
        self.retry_btn = ttk.Button(self.down, text="Tekrar dene", style="Accent.TButton", command=self.retry)
        self.retry_btn.pack(pady=16)

        root.after(100, self._poll)
        self.retry()

    def _styles(self):
        s = ttk.Style(self.root)
        s.theme_use("clam")
        s.configure(".", font=(BODY, 10), background=WHITE, foreground=BLACK)
        s.configure("TNotebook", background=GRAY, borderwidth=0)
        s.configure("TNotebook.Tab", font=(BODY, 11), padding=(18, 6), background=GRAY, foreground=NAVY)
        s.map("TNotebook.Tab", background=[("selected", WHITE)], foreground=[("selected", NAVY)],
              font=[("selected", (BODY, 11, "bold"))])
        s.configure("Inner.TNotebook", background=WHITE)
        s.configure("Inner.TNotebook.Tab", font=(BODY, 10), padding=(12, 4))
        s.configure("Body.TFrame", background=WHITE)
        s.configure("Body.TLabel", background=WHITE)
        s.configure("Muted.TLabel", background=WHITE, foreground=MUTED)
        s.configure("Error.TLabel", background=WHITE, foreground=ERROR)
        s.configure("H2.TLabel", background=WHITE, foreground=NAVY, font=(HEAD, 15, "bold"))
        s.configure("Link.TLabel", background=GRAY, foreground=NAVY, font=(BODY, 10, "underline"))
        s.configure("Card.TLabelframe", background=GRAY, bordercolor="#D1D5DB")
        s.configure("Card.TLabelframe.Label", background=GRAY, foreground=NAVY, font=(BODY, 10, "bold"))
        s.configure("Card.TLabel", background=GRAY)
        s.configure("CardKey.TLabel", background=GRAY, foreground=MUTED)
        s.configure("Card.TCheckbutton", background=GRAY)
        s.map("Card.TCheckbutton", background=[("active", GRAY)])
        s.configure("TButton", padding=(12, 5))
        # Turuncu zeminde yalnızca siyah yazı (tokens.css kontrast kuralı)
        s.configure("Accent.TButton", background=ACCENT, foreground=BLACK, font=(BODY, 10, "bold"),
                    bordercolor=BLACK)
        s.map("Accent.TButton", background=[("disabled", "#E5E7EB"), ("active", "#FF8A57")],
              foreground=[("disabled", "#6B7280")])

    # ---------- Arka plan işleri ----------
    def run(self, work, done):
        """work() arka planda çalışır, sonucu done(sonuç) ile arayüze döner. Sunucu kapalıysa ekran değişir."""
        def target():
            try:
                result = work()
            except ServerDown:
                result = {"ok": False, "status": 0, "error": SERVER_DOWN, "down": True}
            except Exception:   # noqa: BLE001 · ayrıntı gösterilmez
                result = {"ok": False, "status": 0, "error": GENERIC}
            self.jobs.put((done, result))
        threading.Thread(target=target, daemon=True).start()

    def _poll(self):
        try:
            while True:
                done, result = self.jobs.get_nowait()
                done(result)
                if isinstance(result, dict) and result.get("down"):
                    self.show_down()
        except queue.Empty:
            pass
        self.root.after(100, self._poll)

    def show_down(self):
        self.tabs.pack_forget()
        self.down.pack(fill="both", expand=True)

    def retry(self):
        self.retry_btn.configure(state="disabled")
        self.down_msg.configure(text="Bağlanılıyor…")
        self.run(self.customer.client.health, self._health)

    def _health(self, j):
        self.retry_btn.configure(state="normal")
        ok = isinstance(j, dict) and j.get("ok") is True
        self.show_dev_banner(ok and j.get("debug") is True)
        if ok:
            self.down.pack_forget()
            self.tabs.pack(fill="both", expand=True)
        else:
            self.down_msg.configure(text="Sunucuya hâlâ ulaşılamıyor." if self.down.winfo_ismapped() else "")
            self.show_down()

    def show_dev_banner(self, on):
        if on and not self.dev_banner.winfo_ismapped():
            self.dev_banner.pack(fill="x", before=self.header)
        elif not on:
            self.dev_banner.pack_forget()

    def _unexpected(self, *args):
        """Beklenmeyen hata: ayrıntı (dosya yolu, iz) gösterilmez."""
        messagebox.showerror(TITLE, "Beklenmeyen bir sorun oluştu. Uygulamayı kapatıp yeniden açın.")


def main():
    if sys.platform == "win32":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
            ctypes.windll.shcore.SetProcessDpiAwareness(1)   # projeksiyonda bulanık yazı olmasın
        except (AttributeError, OSError):
            pass
    root = tk.Tk()
    App(root)
    root.mainloop()
