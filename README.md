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
- Otomatik testler (Gemini taklit edilir, kota harcamaz, geçici veritabanında çalışır):
  `python -m unittest discover -s ai-app/tests -v`

## Üçüncü taraf kütüphaneler

| Kütüphane | Sürüm | Lisans | Yer |
|---|---|---|---|
| google-genai (Google GenAI Python SDK) | 3.11.1 | Apache-2.0 | `requirements.txt`; yalnızca sunucuda Gemini çağrısı için |
| Chart.js | 4.6.3 | MIT (`crm/vendor/LICENSE`) | `crm/vendor/chart.umd.min.js`; yalnızca sondaki kaynak haritası (source map) satırı silindi |
