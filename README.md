# Dropix Baskı Stüdyosu

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="website/assets/brand/logo-dark.svg">
    <img src="website/assets/brand/logo.svg" alt="Dropix logosu" width="320">
  </picture>
</p>

Bu proje, Üretici Yapay Zekâ dersi (YBS3159) için hazırlanmış kurgusal bir girişimdir.

Bandırma'da yapay zekâ destekli tasarım ve aynı gün baskı stüdyosu.

## Projenin parçaları

- **Web sitesi:** Altı sayfa ve KVKK metni; ana sayfada sıkça sorulan sorular bölümü. Sipariş / tasarım randevusu, Bize Ulaşın ve bülten formları sunucuya kaydedilir.
- **CRM (`/admin`):** Yalnızca giriş yapan demo hesaplar açabilir. Bugün (KPI'lar ve sipariş durumlarının değiştirildiği üretim panosu), Analiz, Müşteriler ve 360° profil, Segmentler (RFM, kohort), Mesajlar (tasarım talepleri ve yazdırılabilir iş föyü, gerçek mesajlara onaylı e-posta yanıtı) ve Kampanyalar (yalnızca e-posta; kampanya kaydetmek müşterilere mail göndermez, istenirse stüdyonun kendi adresine test maili gönderilir).
- **Dropix Asistan:** Gemini ile çalışan asistan. Sitede müşteri asistanı (sohbet ve temsili önizlemeli "Tasarımını anlat"), CRM'de yönetici asistanı ve ikisini birlikte içeren bir masaüstü uygulaması.
- Üç parça da aynı SQLite veritabanını kullanır: siteden ya da asistandan gelen sipariş ve tasarım talebi, CRM'i yenileyince görünür.

## Bağlantılar

Proje yerelde çalışır; canlı yayında değildir. Aşağıdaki kurulumdan sonra:

- Site: http://localhost:5000
- CRM: http://localhost:5000/admin

## Ekran görüntüleri

### Ana sayfa (masaüstü)
![Masaüstünde Dropix ana sayfası: solda "Fikrini anlat, aynı gün üretelim." başlığı, Sipariş Ver ve Ürünleri Gör düğmeleri; sağda baskı makinesi, desenli tişört, beyaz kupa ve rulo posterlerin olduğu stüdyo görseli](docs/screenshots/ana-sayfa-masaustu.png)

### Ana sayfa (mobil)
![Dar ekranda Dropix ana sayfası: üstte logo ve menü düğmesi, ortada ana başlık ve iki düğme, sağ altta Dropix Asistan düğmesi](docs/screenshots/ana-sayfa-mobil.png)

### Dropix Asistan · Sohbet
![Ana sayfanın sağında açık Dropix Asistan penceresinin Sohbet sekmesi: kupanın fiyatını soran kullanıcıya asistan adet başı 180 TL yanıtını veriyor](docs/screenshots/site-asistan.png)

### Dropix Asistan · Tasarımını anlat
![Tasarımını anlat sekmesi: solda üzerinde sarı güneş simgesi ve "günaydın" yazısı olan gri kupanın temsili önizlemesi, 180 TL fiyatı ve simge renginin zor okunduğu uyarısı; sağda ürün, renk, yazı, stil ve simge alanları](docs/screenshots/asistan-tasarim.png)

### CRM · Tasarım talebi ve iş föyü
![CRM'de bir tasarım talebinin ayrıntısı: solda sol göğsünde güneş simgesi ve "merhaba" yazısı olan gri tişört önizlemesi; sağda talebin özeti, telif kontrolü hatırlatması ve İş föyü (PDF) düğmesi; altta sorumlu, öncelik ve durum seçimleri](docs/screenshots/crm-tasarim-talebi.png)

### CRM · Analiz
![CRM Analiz ekranı, son 12 ay: net satış, teslim edilen sipariş, ortalama sipariş, yeni müşteri ve tekrar satın alma kartları; altta teslim süresi dağılımı ve sınav ile etkinlik dönemleri işaretli aylık ciro grafiği](docs/screenshots/crm-analiz.png)

### CRM · Segmentler
![CRM Segmentler ekranı: yaklaşık 800 müşterinin dağıldığı on segment kartı; kartlarda müşteri sayısı, kural, ortalama harcama, RFM puanları, öneri ve düğmeler; kaybedilmeye yakın üç segment turuncu kenarlı](docs/screenshots/crm-segmentler.png)

### Masaüstü uygulaması
![Dropix Asistan masaüstü uygulamasının Müşteri sekmesi: pazar günü çalışma, en ucuz ürün ve meyve baskılı dört kupa üzerine sohbet; asistan son olarak gün ve saat soruyor](docs/screenshots/masaustu-uygulama.png)

### Masaüstü simgesi
![Windows masaüstündeki Dropix Asistan kısayolu: yarısı turuncu damla, yarısı lacivert piksellerden oluşan simge](docs/screenshots/masaustu-simge.png)

## Kullanılan teknolojiler

- **HTML, CSS, JavaScript (çerçevesiz):** Çok sayfalı site ve CRM ek derleme adımı olmadan çalışsın, her sayfa ayrı bir `.html` dosyası olsun diye.
- **Python + Flask:** Site, CRM ve API'yi tek bir sunucudan, tek komutla (`python app.py`) sunmak için yeterince küçük ve sade.
- **SQLite (`sqlite3`):** Kurulum gerektirmeyen tek dosyalık bir veritabanı; site, CRM ve asistan aynı dosyayı paylaşır.
- **Chart.js:** CRM grafiklerini tek bir JavaScript dosyasıyla, ek araç kurmadan çizmek için.
- **Gemini API (`google-genai`):** Asistanın sohbeti, müşterinin fikrini tasarım alanlarına ayırma ve kampanya metni için; anahtar yalnızca sunucuda kullanılır.
- **python-dotenv:** Anahtar ve şifreleri koddan ayırıp `.env` dosyasından okumak için.
- **Tkinter:** Masaüstü uygulaması Python'la birlikte gelen bu kütüphaneyle yazıldı, ek paket gerekmez.
- **smtplib (standart kütüphane):** Bize Ulaşın mesajlarını, yeni sipariş ve tasarım talebi bildirimlerini ve kampanya test maillerini stüdyoya, CRM'den onaylanan yanıtları mesajı gönderene Gmail üzerinden iletmek için.

## Kurulum ve çalıştırma

1. **Python 3.11 ya da üstünü kurun** (python.org). Kurulumda "Add Python to PATH" seçeneğini işaretleyin.
2. **Sanal ortamı oluşturun ve bağımlılıkları kurun** (proje klasöründe):
   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. **`.env` dosyasını hazırlayın:** `.env.example` dosyasını kopyalayıp adını `.env` yapın. `SECRET_KEY` satırına rastgele uzun bir değer yazın; şu komut bir tane üretir:
   ```
   python -c "import secrets; print(secrets.token_hex(32))"
   ```
   `SECRET_KEY` boş kalırsa uygulama yine açılır, her başlatmada geçici bir anahtar üretir. Bu durumda sunucu yeniden başlayınca CRM oturumu kapanır.
4. **Asistan için Gemini anahtarı:** Google AI Studio'dan kendi ücretsiz Gemini API anahtarınızı alıp `.env`'deki `GEMINI_API_KEY` satırına yazın. Anahtar yoksa site ve CRM çalışır, yalnızca asistan "Asistan şu an yanıt veremiyor, lütfen bize ulaşın." der. Asistan internet bağlantısı ister.
5. **E-posta (isteğe bağlı):** Bize Ulaşın mesajlarının, yeni siparişlerin ve tasarım taleplerinin stüdyonun mail kutusuna gelmesi için `.env`'deki `GMAIL_USER` (Gmail adresi) ve `GMAIL_APP_PASSWORD` (Gmail uygulama şifresi) satırlarını doldurun. Uygulama şifresi, Google hesabında iki adımlı doğrulama açıkken oluşturulur. Boş kalırsa formlar yine çalışır; mesajlar veritabanına ve CRM'e düşer, yalnızca mail gönderilmez. Kampanya ayrıntısındaki "Kendime test maili gönder" düğmesi de bu iki ayarı kullanır; mail yalnızca `GMAIL_USER` adresine gider. CRM'deki mesaj yanıtları da bu hesaptan gönderilir, yani yanıtı alan kişi `GMAIL_USER` adresini görür.
6. **Sentetik veriyi üretin ve kontrol edin:**
   ```
   python database/seed/seed.py
   python database/check_data.py
   ```
   Seed, betiğin çalıştığı ana kadar 25 aylık veri üretir: 800 kurgusal müşteri, "Müşteri 0001" biçiminde, `is_synthetic = 1`. Siteden gelen kayıtlara dokunmaz ve CRM demo hesaplarını da oluşturur. Geçmiş bir günde bitirmek için: `python database/seed/seed.py --end 2026-12-14`.
   Veri kalitesi kontrolü 23 mantık kontrolünü (PASS / FAIL) ve 4 gerçekçilik hedefini (tutmazsa yalnızca UYARI) çalıştırır. Genellikle birkaç saniye sürer; kontrol verinin bellekteki kopyasında yapılır, `dropix.db` değişmez.
7. **Sunucuyu başlatın:**
   ```
   python app.py
   ```
   Site http://localhost:5000, CRM http://localhost:5000/admin adresinde açılır.
8. **Masaüstü uygulaması:** Kısayolu bir kez oluşturun:
   ```
   python ai-app/kisayol_olustur.py
   ```
   Betik masaüstüne dropix simgeli "Dropix Asistan" kısayolunu koyar. Uygulama sunucuya bağlandığı için önce 7. adımdaki sunucu açık olmalıdır. Sunucu kapalıysa pencerede "Önce sunucuyu başlatın: python app.py" mesajı ve "Tekrar dene" butonu görünür.

Otomatik testler (154 test; Gemini taklit edilir, kota harcanmaz, geçici veritabanında çalışır):
```
python -m unittest discover -s ai-app/tests -v
```

Tasarım önizlemesi ve iş föyü gibi JavaScript testleri Node.js varsa çalışır, yoksa atlanır; projenin çalışması için Node.js gerekmez.

## CRM demo hesapları

Yalnızca demo hesaplar; gerçek şifreler değildir, seed betiği oluşturur. Hepsinin şifresi `demo1234`.

| Rol | E-posta | Gördüğü ekranlar |
|---|---|---|
| Stüdyo yöneticisi | `yonetici@dropix.test` | Hepsi; üst bardan "Rol olarak görüntüle" ile diğer rollere geçebilir |
| Üretim sorumlusu | `uretim@dropix.test` | Bugün (KPI'lar, üretim panosu, sipariş durumları) |
| Pazarlama sorumlusu | `pazarlama@dropix.test` | Analiz, Segmentler, Kampanyalar |
| Müşteri hizmetleri | `destek@dropix.test` | Müşteriler, Mesajlar |

## Dropix Asistan

Çekirdek `ai-app/src/dropix_ai/` içinde; Gemini yalnızca sunucudan çağrılır. Ayrıntılar: [`docs/mimari.md`](docs/mimari.md).

- **Müşteri asistanı** (sitenin her sayfasında sağ alttaki "Dropix Asistan"): Ürün, fiyat, saat ve teslim sorularını bilgi dosyası (`ai-app/knowledge/`) ve veritabanındaki ürün listesiyle yanıtlar. Bilmediği bir şeyde "Bunu bilmiyorum, en doğrusu bize ulaşman." der. Fikri dinleyip ürün ve tasarım yönü önerir, sipariş özetini hazırlar.
- **Sipariş kaydı:** Asistan siparişi kendisi kaydetmez. Özeti ve toplamı gösterir; kayıt ancak kullanıcı KVKK kutucuğunu işaretleyip "Onayla"ya basınca yapılır ve sipariş CRM'e düşer.
- **Tasarımını anlat** (müşteri asistanının ikinci bölümü): Yazılan fikri Gemini ürün, renk, yazı, simge, konum, stil ve not alanlarına ayırır; görsel üretmez. Temsili önizlemeyi site bu alanlardan SVG olarak çizer (6 ürün şablonu, 13 simge). Alanlar elle değiştirildiğinde yapay zekâya yeniden sorulmaz. Talep, ayrı formdaki KVKK onayından sonra CRM'e "Tasarım talebi" olarak düşer. Telifli karakter, logo ve arma isteklerinde önizleme açılmaz; özgün tasarım ya da stüdyoda tasarım seansı önerilir. Tanımayı model yaptığı için son kontrol stüdyodadır. CRM'deki "İş föyü (PDF)" düğmesi talebi tek sayfalık A4 belge olarak tarayıcının yazdırma penceresinde açar.
- **Yönetici asistanı** (CRM'de sağ alttaki "Asistan"; yalnızca yönetici ve pazarlama rolü): CRM'in toplu değerlerini yorumlar. "Kampanya metni yaz" bölümünde seçilen segment için e-posta konusu ve metni hazırlar; metin düzenlenebilir ve yalnızca "Taslak olarak kaydet" butonuyla Kampanyalar ekranına taslak olarak yazılır (müşterilere mail gönderilmez). Taslak, ayrıntısındaki "Kampanyaya dönüştür" düğmesiyle dolu gelen form kaydedilince kampanya olur.
- Model `.env`'deki `GEMINI_MODEL` ile değiştirilebilir; boşsa `gemini-3.5-flash-lite`.

### Masaüstü uygulaması

Dropix Asistan, Windows'ta masaüstündeki kendi simgesiyle açılan bir Tkinter uygulaması olarak da çalışır. `.exe` paketi yoktur: sunucu zaten Python gerektirdiği için `.pyw` başlatıcısı ve masaüstü kısayolu kullanılır. `.pyw` uzantısı sayesinde terminal penceresi açılmaz. Kısayolsuz açmak için: `pythonw ai-app/src/dropix_asistan.pyw`.

- **Müşteri** sekmesi sitedeki asistanla aynıdır: sipariş özeti gelince KVKK kutucuğu ve "Onayla" butonu çıkar, kutucuk işaretlenmeden buton pasiftir.
- Müşteri sekmesindeki "Tasarımını anlat" düğmesi tasarım özetini metin olarak gösterir; önizleme ve gönderme "Sitede önizle" ile sitede yapılır.
- **Yönetici** sekmesinde CRM demo hesabıyla (yönetici ya da pazarlama) giriş yapılır; "Sohbet" ve "Kampanya metni yaz" bölümleri vardır.
- Oturum yalnızca uygulama açıkken bellekte tutulur, şifre diske yazılmaz.
- Simge: `ai-app/assets/dropix.ico` (16, 24, 32, 48, 64, 128, 256 px); `python ai-app/assets/make_icon.py` ile yeniden üretilebilir.

## Proje yapısı

| Klasör | İçerik |
|---|---|
| `website/` | Site sayfaları, `css/` (tek token dosyası `tokens.css` dahil), `js/`, `assets/` (logo, görseller) |
| `backend/` | Flask API (`api/`: formlar, CRM, asistan uç noktaları) ve servisler (`services/`: doğrulama, sipariş, tasarım talebi, e-posta, yanıt kalıpları, segmentler), `db.py` (veritabanı bağlantısı) |
| `crm/` | CRM paneli (`/admin`): sayfalar, `css/`, `js/` ekran modülleri ve iş föyü, `vendor/` Chart.js |
| `database/` | `schema.sql`, `seed/seed.py` (sabit seed'li sentetik veri), `check_data.py` (veri kalitesi), [`er-diagram.md`](database/er-diagram.md) |
| `ai-app/` | `src/` (asistan çekirdeği `dropix_ai/`, masaüstü uygulaması `dropix_desktop/`), `knowledge/` (bilgi dosyası), `prompts/` (sistem istemleri ve CO-STAR istemleri), `assets/` (simge), `tests/`, `kisayol_olustur.py` (masaüstü kısayolu) |
| `docs/` | [`istem-kitapcigi.md`](docs/istem-kitapcigi.md) (bütün CO-STAR istemleri), [`kpi-tanimlari.md`](docs/kpi-tanimlari.md), [`mimari.md`](docs/mimari.md), [`crm-gereksinimler.md`](docs/crm-gereksinimler.md), `screenshots/` |
| `app.py` | Sunucu: site `/`, CRM `/admin`, API `/api` |
| `requirements.txt`, `.env.example` | Python bağımlılıkları ve `.env` şablonu |

## Üçüncü taraf kütüphaneler

| Kütüphane | Sürüm | Lisans | Yer |
|---|---|---|---|
| Flask | 3.1.3 | BSD-3-Clause | `requirements.txt`; sunucu |
| python-dotenv | 1.2.4 | BSD-3-Clause | `requirements.txt`; `.env` okuma |
| google-genai (Google GenAI Python SDK) | 3.11.1 | Apache-2.0 | `requirements.txt`; yalnızca sunucuda Gemini çağrısı için |
| Chart.js | 4.6.3 | MIT (`crm/vendor/LICENSE`) | `crm/vendor/chart.umd.min.js`; yalnızca sondaki kaynak haritası (source map) satırı silindi |

Sitedeki fotoğraf görünümlü görseller (`website/assets/images/`) Google Flow ile üretildi; logo ve simgeler proje için çizildi.

## Ekip

- **@DoganBurakBayrak** · Tasarım, geliştirme ve test (tek kişilik proje)

Proje Claude Code ile, CO-STAR istemleriyle geliştirildi; bütün istemler sırasıyla [`docs/istem-kitapcigi.md`](docs/istem-kitapcigi.md) dosyasında.
