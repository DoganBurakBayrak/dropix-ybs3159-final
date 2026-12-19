# REFRESH · YBS3159 Final Projesi

Bandırma'da yapay zekâ destekli tasarım ve aynı gün baskı stüdyosu için web sitesi, CRM ve yapay zekâ asistanı.

> Proje geliştirme aşamasında; bu README parçalar tamamlandıkça güncellenecek.

## Kurulum ve çalıştırma

1. `.env.example` dosyasını kopyalayıp `.env` yapın; `SECRET_KEY` satırına rastgele uzun bir metin yazın.
   Gmail ve Gemini alanları boş kalabilir; o özellikler atlanır, site ve CRM yine çalışır.
2. Python 3 kurulu olmalı. Proje klasöründe sanal ortam oluşturun ve etkinleştirin:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   ```
3. Bağımlılıkları kurun:
   ```
   pip install -r requirements.txt
   ```
4. Sentetik CRM verisini üretin (sabit seed; siteden gelen gerçek kayıtlara dokunmaz):
   ```
   python database/seed/seed.py
   ```
   Bitişten geriye 25 aylık veri üretilir (800 kurgusal müşteri, "Müşteri 0001" biçiminde; açılış ayından sonra karşılaştırılabilir 24 ay). Veri betiğin çalıştığı ana kadar gelir; hiçbir kayıt gelecek tarihli olmaz. Geçmiş bir günle bitirmek için: `python database/seed/seed.py --end 2026-12-14`

   Bu adım CRM demo hesaplarını da oluşturur.

   Veri kalitesini denetlemek için (21 mantık kontrolü PASS / FAIL; 4 gerçekçilik hedefi tutmazsa yalnızca UYARI):
   ```
   python database/check_data.py
   ```
   Veri kalitesi kontrolü birkaç dakika sürebilir: yeniden üretilebilirlik kontrolü veriyi bellekte iki kez baştan üretir. Bu üretim veritabanının bellekteki kopyasında yapılır; `refresh.db` ve siteden gelen kayıtlar değişmez.
5. Sunucuyu başlatın:
   ```
   python app.py
   ```
6. Tarayıcıda açın: site `http://localhost:5000`, CRM `http://localhost:5000/admin`.

## CRM demo hesapları

Yalnızca demo hesaplar; gerçek şifreler değildir, seed betiği oluşturur. Hepsinin şifresi `demo1234`.

| Rol | E-posta | Gördüğü ekranlar |
|---|---|---|
| Stüdyo yöneticisi | `yonetici@refresh.test` | Hepsi; üst bardan "Rol olarak görüntüle" ile diğer rollere geçebilir |
| Üretim sorumlusu | `uretim@refresh.test` | Bugün (KPI'lar, üretim panosu, sipariş durumları) |
| Pazarlama sorumlusu | `pazarlama@refresh.test` | Analiz, Segmentler, Kampanyalar |
| Müşteri hizmetleri | `destek@refresh.test` | Müşteriler, Mesajlar |

## REFRESH Asistan

Çekirdek `ai-app/src/refresh_ai/` içinde; Gemini yalnızca sunucudan çağrılır. Ayrıntılar: `docs/mimari.md`.

- `.env`'de `GEMINI_API_KEY` yoksa asistan "Asistan şu an yanıt veremiyor, lütfen bize ulaşın." der; site ve CRM yine çalışır.
- Model `GEMINI_MODEL` ile değiştirilebilir; boşsa `gemini-3.5-flash-lite`.
- Yönetici asistanı (CRM'de sağ alttaki "Asistan"): yalnızca yönetici ve pazarlama rolü. Gemini'ye yalnızca toplu CRM değerleri gider. Kampanya metni penceredeki "Kampanya metni yaz" bölümünden üretilir, düzenlenebilir ve yalnızca "Taslak olarak kaydet" butonuyla Kampanyalar ekranına taslak olarak yazılır (gönderim yapılmaz).
- Müşteri asistanı siparişi kendisi kaydetmez: özeti ve toplamı gösterir; kayıt yalnızca ayrı onay isteğiyle (`POST /api/assistant/customer/confirm`, KVKK onayı zorunlu) yapılır.
- Otomatik testler (Gemini taklit edilir, kota harcamaz, geçici veritabanında çalışır; masaüstü istemcisi ve kısayol betiği dahil):
  `python -m unittest discover -s ai-app/tests -v`

### Masaüstü uygulaması

REFRESH Asistan, Windows'ta masaüstündeki kendi simgesiyle açılan bir Tkinter uygulaması olarak da çalışır. Uygulama Flask sunucusuna bağlanır. Ek paket gerekmez, yalnızca Python'un standart kütüphanesini kullanır. `.exe` paketi yoktur: sunucu zaten Python gerektirdiği için `.pyw` başlatıcısı ve masaüstü kısayolu kullanılır.

1. Yukarıdaki kurulumu yapın ve sunucuyu başlatın: `python app.py`. Uygulama sunucu açıkken çalışır. Sunucu kapalıysa pencerede "Önce sunucuyu başlatın: python app.py" mesajı ve "Tekrar dene" butonu görünür.
2. Masaüstü kısayolunu bir kez oluşturun (proje klasöründe):
   ```
   python ai-app/kisayol_olustur.py
   ```
   Betik masaüstüne refresh simgeli "REFRESH Asistan" kısayolunu koyar. Önce projenin `.venv` klasöründeki `pythonw`'yi arar; yoksa bilgisayardaki Python'u kullanır. Kısayolu Windows'un kendi aracı (PowerShell) oluşturur.
3. Kısayola çift tıklayın. `.pyw` uzantısı sayesinde terminal penceresi açılmaz. Kısayolsuz açmak için: `pythonw ai-app/src/refresh_asistan.pyw`

- **Müşteri** sekmesi sitedeki asistanla aynıdır. Sipariş özeti gelince KVKK kutucuğu ve "Onayla" butonu çıkar; kutucuk işaretlenmeden buton pasiftir.
- **Yönetici** sekmesinde CRM demo hesabıyla (yönetici ya da pazarlama) giriş yapılır. "Sohbet" ve "Kampanya metni yaz" bölümleri vardır; taslak yalnızca "Taslak olarak kaydet" butonuyla kaydedilir.
- Oturum çerezi yalnızca bellekte tutulur ve uygulama kapanınca silinir. Şifre ve çerez diske yazılmaz.
- Pencere ve görev çubuğu simgesi `ai-app/assets/refresh.ico` (16, 32, 48, 256 px). Bu dosya `python ai-app/assets/make_icon.py` ile yeniden üretilebilir.

<!-- Ekran görüntüleri: docs/screenshots/masaustu-simge.png ve docs/screenshots/masaustu-uygulama.png -->
![Masaüstündeki REFRESH Asistan simgesi](docs/screenshots/masaustu-simge.png)

![REFRESH Asistan masaüstü uygulaması](docs/screenshots/masaustu-uygulama.png)

## Üçüncü taraf kütüphaneler

| Kütüphane | Sürüm | Lisans | Yer |
|---|---|---|---|
| google-genai (Google GenAI Python SDK) | 3.11.1 | Apache-2.0 | `requirements.txt`; yalnızca sunucuda Gemini çağrısı için |
| Chart.js | 4.6.3 | MIT (`crm/vendor/LICENSE`) | `crm/vendor/chart.umd.min.js`; yalnızca sondaki kaynak haritası (source map) satırı silindi |
