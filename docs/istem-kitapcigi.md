# REFRESH · İstem Kitapçığı (YBS3159 Final)

Bu belgede projede kullanılan bütün CO-STAR istemleri kullanıldıkları sırayla yer alır.
Düzeltilen istemler ayrı numarayla kaydedilir (ör. İstem 07-R1).

---

## İSTEM 01 · Proje iskeleti ve tek komutla çalışan Flask sunucusu
**Parça:** Altyapı / Back-end · **Araç:** Claude · **Tarih:** 15.12.2026

**C — Context (Bağlam):** REFRESH, Bandırma'da yapay zekâ destekli tasarım ve aynı gün baskı stüdyosudur. YBS3159 final projesi için web sitesi, CRM ve yapay zekâ asistanından oluşan, tek SQLite veritabanını paylaşan full stack bir sistem kuruyoruz. Back-end Python + Flask, proje yalnızca yerelde çalışacak. Bu ilk adımda içerik yok, yalnızca iskelet kurulacak.

**O — Objective (Amaç):** Hocanın istediği klasör düzenini oluştur. Tek komutla (`python app.py`) siteyi `/`, CRM'i `/admin`, API'yi `/api` altında sunan bir Flask uygulaması kur. Ortak veritabanı bağlantısını hazırla. Bu adımda tablo, sentetik veri ve sayfa tasarımı yapma.

**S — Style (Biçim):**
- Python 3 + Flask. Ek paket olarak yalnızca `flask` ve `python-dotenv` kullanılacak. Veritabanı için Python'un hazır `sqlite3` modülü kullanılacak.
- Bağımlılıklar `requirements.txt` dosyasında olacak. Kurulum proje içindeki bir sanal ortama (`.venv`) yapılacak.
- Klasörler: `website/`, `backend/` (api, services), `database/` (seed), `crm/`, `ai-app/` (src, knowledge, prompts), `docs/` (screenshots).
- Kod sade, yorumlar Türkçe ve kısa olacak. Gereksiz dosya, katman ve kütüphane yok.

**T — Tone (Üslup):** Sade çözümü seven kıdemli bir Python / Flask geliştiricisi gibi davran.

**A — Audience (Kitle):** Projeyi kendi bilgisayarında çalıştıracak YBS öğrencisi ve repoyu inceleyecek öğretim üyesi.

**R — Response (Çıktı):**
1. Klasör yapısı.
2. `.gitignore`: `.venv`, `__pycache__`, `.env`, veritabanı dosyası, PyInstaller çıktıları.
3. `.env.example` boş şablon olacak: `PORT`, `GMAIL_USER`, `GMAIL_APP_PASSWORD`, `GEMINI_API_KEY`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `SECRET_KEY`.
4. Kök dizinde `app.py`:
   - `website/` klasörünü `/` altında, `crm/` klasörünü `/admin` altında sunar.
   - `GET /api/health` endpoint'i `{"ok": true}` döner.
   - Tanımsız API yolunda Türkçe JSON hata mesajı verir.
5. `backend/db.py`: SQLite dosyasını açar, `foreign_keys` ayarını açık tutar ve `database/schema.sql` varsa uygular.
6. Yer tutucu sayfalar: `website/index.html` ve `crm/index.html`. Yalnızca "yapım aşamasında" yazacak.
7. `requirements.txt` ve kısa bir README iskeleti: yalnızca proje adı ve kurulum / çalıştırma adımları. Olmayan bir özelliği yazmayacak.

**Kabul kriterleri:** `pip install -r requirements.txt` ve `python app.py` hatasız çalışıyor. `localhost:5000`, `/admin` ve `/api/health` açılıyor. `.env` dosyası `.gitignore` içinde.

**Sonuç notu:** İlk denemede çalıştı (Python 3.14, Flask 3.1.3). `/`, `/admin` ve `/api/health` 200 döndü; tanımsız API yolu Türkçe JSON hatasıyla 404 döndü. Boş klasörler git'te görünsün diye `.gitkeep` eklendi.

---

## İSTEM 02 · CRM gereksinim analizi ve KPI tanımları
**Parça:** CRM · **Araç:** Claude · **Tarih:** 15.12.2026
_(Hocanın Hafta 11 MOLO İstem 02'sinden REFRESH'e uyarlandı.)_

**C — Context (Bağlam):** REFRESH'in proje iskeleti kuruldu: Flask sunucusu siteyi `/`, CRM'i `/admin`, API'yi `/api` altında sunuyor. Site, CRM ve asistan tek bir SQLite veritabanını paylaşıyor. REFRESH, Bandırma'da yapay zekâ destekli tasarım ve aynı gün baskı stüdyosu. İşlem birimi sipariş, bir siparişte birden çok ürün kalemi olabiliyor.

**O — Objective (Amaç):** Mevcut projeyi koruyarak CRM'in fonksiyonel gereksinimlerini, veri ihtiyaçlarını ve iş kurallarını tanımla. Bunları sonraki istemlerde (veri modeli, sentetik veri, dashboard) kullanılacak biçimde yapılandır.

**S — Style (Biçim):** Profesyonel gereksinim analizi yap. Kullanıcı hikâyeleri, kabul kriterleri ve veri ilişkileri tutarlı olsun. Her gereksinim ölçülebilir ve test edilebilir olsun. Kısa ve sade Markdown kullan.

**T — Tone (Üslup):** Deneyimli bir iş analisti ve yazılım mimarı gibi sistematik, açık ve tutarlı davran.

**A — Audience (Kitle):** Stüdyo yöneticisi, pazarlama sorumlusu, tezgâh / müşteri hizmetleri çalışanı ve CRM'i geliştiren YBS öğrencisi.

**R — Response (Çıktı):**
1. Genel Bakış, Müşteriler, Siparişler, Pazarlama, Destek ve Analitik modülleri için temel gereksinimleri belirle.
2. Her modül için en az üç kullanıcı hikâyesi yaz.
3. Müşteri, sipariş, mesaj / şikâyet (destek talebi) ve kampanya kavramlarını birbirinden ayır.
4. Şu tanımları ölçülebilir biçimde `docs/kpi-tanimlari.md` dosyasına yaz:
   - **Geçerli sipariş:** Durumu `teslim_edildi` olan sipariş. İptaller satışa katılmaz.
   - **Net satış:** Geçerli siparişlerin kalem toplamından indirimler düşülerek bulunur, kuruş cinsinden tutulur. Ücretsiz yeniden basımlar gelir sayılmaz.
   - **Aktif müşteri:** Son 90 günde en az bir geçerli siparişi olan benzersiz müşteri.
   - **Yeni müşteri:** İlk geçerli siparişi seçilen dönemde olan müşteri.
   - **Pasif müşteri:** Son geçerli siparişinin üzerinden 120 günden fazla geçmiş müşteri. "Kaybedildi" değil, "pasifleşme riski" olarak etiketlenir.
   - **Ortalama sipariş tutarı:** Net satışın geçerli sipariş sayısına bölümü.
   - **Tekrar satın alma oranı:** Dönemde 2 veya daha fazla geçerli siparişi olan müşteri sayısının, dönemde en az 1 geçerli siparişi olan müşteri sayısına bölümü.
   - **Açık talep:** Durumu `acik` veya `islemde` olan destek talebi ya da mesaj.
   - **İade kuralı:** Para iadesi yok. Hatalı baskıda ücretsiz yeniden basım yapılır ve `baski_hatasi` kategorisinde bir destek talebi açılır.
5. Sipariş durum akışını tanımla: beklemede → onaylandı → hazır → teslim_edildi. Her aşamadan iptal'e geçilebilir.
6. Siteden gelen gerçek kayıtlarla sentetik kayıtları ayır: `is_synthetic` alanı 0 veya 1 olacak.
7. Temel CRUD işlemlerini ve rolleri tanımla. Sistemde tek bir demo yönetici hesabı olacak. Roller yalnızca kullanıcı hikâyeleri için kullanılır.
8. Her modül için kabul kriterleri yaz.
9. Gereksinimleri `docs/crm-gereksinimler.md` dosyasına kaydet.
10. Bu aşamada veri üretme, tablo oluşturma ve kod yazma. Mevcut iskeleti bozma.

**Kabul kriterleri:**
- İki belge oluşmuş olacak.
- 6 modülün her birinde en az 3 kullanıcı hikâyesi ve kabul kriterleri bulunacak.
- KPI tanımlarında pay ve payda açıkça yazılmış olacak.
- Terimler `crm-hazirlik.md` ile tutarlı olacak: aynı durum adları ve aynı tablo adları.

**Sonuç notu:** İlk denemede iki belge oluşturuldu (`docs/crm-gereksinimler.md`, `docs/kpi-tanimlari.md`). Kod yazılmadı, iskelet değişmedi.

---

## İSTEM 03 · Ortak veritabanının ilişkisel veri modeli
**Parça:** Veritabanı / CRM · **Araç:** Claude · **Tarih:** 15.12.2026
_(Hocanın Hafta 11 MOLO İstem 04'ünden REFRESH'e ve SQLite'a uyarlandı.)_

**C — Context (Bağlam):** REFRESH, Bandırma'da yapay zekâ destekli tasarım ve aynı gün baskı stüdyosu. Flask iskeleti hazır, gereksinimler ve KPI tanımları `docs/crm-gereksinimler.md` ile `docs/kpi-tanimlari.md` dosyalarında yazılı. Web sitesi, CRM ve yapay zekâ asistanı TEK bir SQLite veritabanını (`database/refresh.db`) paylaşacak. `backend/db.py` sunucu açılırken `database/schema.sql` dosyasını uyguluyor.

**O — Objective (Amaç):** Veri varlıklarını, anahtarlarını, ilişkilerini ve doğrulama kurallarını `database/schema.sql` dosyasında tanımla. Ürün kataloğunu ekle ve ER diyagramının kaynağını hazırla. Bu adımda sentetik müşteri ya da sipariş verisi üretme.

**S — Style (Biçim):**
- SQLite yazımı kullanılacak. Her tablo `CREATE TABLE IF NOT EXISTS` ile yazılacak, böylece şema her açılışta güvenle yeniden uygulanabilir.
- Tablo ve alan adları İngilizce snake_case, alanlardaki değerler Türkçe olacak (ör. `teslim_edildi`).
- İlişkisel modelleme ve veri bütünlüğü ilkelerine uyulacak. İşlem verisi ile hesaplanan göstergeler ayrı tutulacak.
- Sade ve okunur bir dosya olacak. Her tablonun üstünde tek satırlık Türkçe açıklama bulunacak.

**T — Tone (Üslup):** Kıdemli bir veri mimarı gibi kesin, sistematik ve açıklayıcı davran.

**A — Audience (Kitle):** YBS öğrencisi, repoyu inceleyecek öğretim üyesi ve sonraki istemlerde bu şemayı kullanacak geliştirici.

**R — Response (Çıktı):**
1. Tablolar:
   - `customers`: customer_id, created_at, customer_type (bireysel / ogrenci_kulup / esnaf), acquisition_channel (instagram / kampus / tavsiye / web / magaza), display_name, email, phone, status (aktif / pasif), is_synthetic.
   - `products`: product_id, product_name, category (tekstil / hediyelik / kagit_baski / hizmet), current_price_kurus, min_quantity, active.
   - `orders`: order_id, customer_id, order_date, due_date, appointment_time, order_status (beklemede / onaylandi / hazir / teslim_edildi / iptal), sales_channel (web_form / magaza / asistan / telefon), design_note, is_synthetic.
   - `order_items`: order_item_id, order_id, product_id, quantity, unit_price_at_sale_kurus, discount_kurus, is_free_reprint.
   - `interactions`: interaction_id, customer_id, interaction_date, channel, interaction_type, notes.
   - `tickets`: ticket_id, customer_id (boş olabilir), related_order_id (boş olabilir), source (iletisim_formu / magaza / asistan), sender_name, sender_email, subject, message, category (soru / sikayet / baski_hatasi / teklif), priority (dusuk / normal / yuksek), status (acik / islemde / cozuldu), assigned_to, created_at, resolved_at, is_synthetic.
   - `campaigns`: campaign_id, campaign_name, target_segment, start_date, end_date, channel, budget_kurus.
   - `campaign_events`: event_id, campaign_id, customer_id, event_date, event_type (gonderildi / acildi / siparise_dondu).
   - `consents`: consent_id, customer_id, channel (eposta / sms), permission_status (verildi / geri_alindi), source, updated_at.
   - `admin_users`: admin_id, email, password_hash, role, created_at. Bu adımda yalnızca tablo kurulacak, hesap eklenmeyecek.
2. Kurallar:
   - Birincil ve yabancı anahtarlar açıkça tanımlanacak. Bir müşterinin çok siparişi, bir siparişin çok kalemi olabilecek.
   - Durum, kategori ve kanal alanları `CHECK` ile yalnızca yukarıdaki değerleri kabul edecek.
   - Tarihler ISO 8601 metin olarak saklanacak.
   - Para tutarları kuruş cinsinden tamsayı olacak. Negatif tutar ve sıfır ya da negatif adet `CHECK` ile engellenecek.
   - Sipariş toplamı saklanmayacak, kalemlerden hesaplanacak. Hiçbir KPI tablo alanı olarak tutulmayacak.
   - `is_synthetic` alanı 0 veya 1 olacak.
   - E-posta girilmişse `customers` tablosunda benzersiz olacak. Siteden aynı e-postayla gelen kişi aynı müşteriye bağlanacak.
   - Sık sorgulanan alanlara index eklenecek: sipariş tarihi, müşteri, durum, talep durumu.
3. Ürün kataloğu (`INSERT OR IGNORE`, sabit ID'lerle): 1 Tişört baskı (tekstil, 350 TL) · 2 Hoodie baskı (tekstil, 650 TL) · 3 Kulüp toplu tişört, adet (tekstil, 280 TL, en az 10) · 4 Kupa (hediyelik, 180 TL) · 5 Kanvas tablo 30x40 (hediyelik, 450 TL) · 6 Poster A3 (kagit_baski, 120 TL) · 7 Poster A2 (kagit_baski, 200 TL) · 8 Sticker seti 20 adet (kagit_baski, 90 TL) · 9 Fotoğraf restorasyonu + baskı (hizmet, 250 TL) · 10 Yapay zekâ tasarım seansı 30 dk (hizmet, 150 TL). Diğerlerinde en az adet 1.
4. `database/er-diagram.md`: Mermaid `erDiagram` ile bütün tablolar ve ilişkiler, altında kısa bir açıklama. GitHub bu dosyayı diyagram olarak gösterir.
5. Bitince şemayı boş bir veritabanına uygulayıp kontrol et: 10 tablo oluşuyor, 10 ürün ekleniyor, yabancı anahtar ve `CHECK` ihlalleri reddediliyor. Test için eklenen deneme kayıtları silinecek.

**Kabul kriterleri:**
- `python app.py` açılınca `refresh.db` 10 tabloyla oluşuyor ve `products` tablosunda 10 ürün var.
- Şema ikinci kez uygulandığında hata vermiyor ve ürünler çoğalmıyor.
- Negatif fiyat, geçersiz durum ya da olmayan bir müşteriye bağlı sipariş eklenemiyor.
- ER diyagramı GitHub'da görüntülenebiliyor.

**Sonuç notu:** Şema bellek içi bir veritabanında iki kez uygulandı: 10 tablo, 10 ürün, ürünler çoğalmadı. 10 hatalı kayıt denemesinin hepsi reddedildi (negatif fiyat, geçersiz durum, olmayan müşteri/ürün, adet 0, indirim > tutar, teslim tarihi siparişten önce, aynı e-posta, çözüm tarihi açılıştan önce, geçersiz is_synthetic). İlk test betiğinde benim hatam vardı (geçerli bir kaydı "reddedilmeli" diye yazmıştım), betik düzeltilip yeniden çalıştırıldı. `interactions` tablosunun kanal ve tür değerleri istemde verilmediği için `telefon / magaza / eposta / instagram / crm_notu` ve `bilgi / takip / not / sikayet` olarak belirlendi.
