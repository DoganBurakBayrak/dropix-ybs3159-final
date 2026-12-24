# Dropix · İstem Kitapçığı (YBS3159 Final)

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

**Sonuç notu:** İlk denemede çalıştı: `/`, `/admin` ve `/api/health` 200, tanımsız API yolu Türkçe JSON hatasıyla 404 döndü. Boş klasörler git'te görünsün diye `.gitkeep` eklendi.

---

## İSTEM 02 · CRM gereksinim analizi ve KPI tanımları
**Parça:** CRM · **Araç:** Claude · **Tarih:** 15.12.2026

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

**Sonuç notu:** İlk test betiğinde geçerli bir kayıt yanlışlıkla "reddedilmeli" diye yazılmıştı; betik düzeltilince şema iki kez uygulandı (10 tablo, 10 ürün, çoğalma yok) ve 10 hatalı kayıt denemesinin hepsi reddedildi. `interactions` tablosunun kanal ve tür değerleri istemde verilmediği için `telefon / magaza / eposta / instagram / crm_notu` ve `bilgi / takip / not / sikayet` olarak belirlendi.

---

## İSTEM 04 · Sentetik CRM verisi üretimi
**Parça:** Veritabanı / CRM · **Araç:** Claude · **Tarih:** 15.12.2026


**C — Context (Bağlam):** REFRESH'in ortak SQLite şeması hazır (`database/schema.sql`, 10 tablo, 10 ürün). Gerçek müşteri verisi kullanmadan CRM'in bütün işlevlerini test etmek ve grafiklerin anlamlı görünmesi için sentetik veri üreteceğiz. Veri dönemi 1 Ocak – 14 Aralık 2026. Bu tarihten sonra siteden gelecek gerçek test kayıtları (`is_synthetic = 0`) sentetik verinin yanında görünecek. Bütün sentetik veriler kurgusaldır.

**O — Objective (Amaç):** Gerçekçi baskı stüdyosu örüntülerine sahip, ilişkisel olarak tutarlı ve aynı seed ile birebir yeniden üretilebilen sentetik veri oluştur.

**S — Style (Biçim):**
- `database/seed/seed.py` adında deterministik bir Python betiği olacak. Yalnızca standart kütüphane kullanılacak (`random`, `sqlite3`, `datetime`). Veritabanı bağlantısı için `backend/db.py` kullanılacak.
- Veri konuşmaya dökülmeyecek, betik doğrudan veritabanına yazacak.
- Oranlar ve hacimler betiğin başında okunur sabitler olarak tanımlanacak.
- Kod sade olacak, yorumlar Türkçe ve kısa.

**T — Tone (Üslup):** Deneyimli bir veri mühendisi ve veri kalitesi uzmanı gibi davran. Tutarlılığı ve test edilebilirliği önceliklendir.

**A — Audience (Kitle):** YBS öğrencisi, repoyu inceleyecek öğretim üyesi ve CRM'de analiz yapacak stüdyo yöneticisi.

**R — Response (Çıktı):**
1. **Şema eki:** Sentetik kampanyalar ayırt edilebilsin diye `campaigns` tablosuna `is_synthetic` alanı eklenecek. Mevcut `refresh.db` dosyasında yalnızca ürünler olduğu için silinip yeniden oluşturulacak.
2. **Hedef hacimler:** 600 müşteri · yaklaşık 1.800 sipariş, her siparişte en az bir kalem · 150 etkileşim · 100 destek talebi · 6 kampanya ve bunlara bağlı kampanya olayları · iletişim izni kayıtları.
3. **Müşteriler:**
   - Adlar "Müşteri 0001" … "Müşteri 0600" biçiminde olacak. E-posta ve telefon boş kalacak, `is_synthetic = 1`.
   - Müşteri tipleri: yaklaşık %50 öğrenci / kulüp, %35 bireysel, %15 esnaf.
   - Kayıt tarihi, müşterinin ilk temas günü olacak. Müşterilerin yaklaşık %10'u yalnızca mesaj ya da bülten bırakmış, siparişi olmayan kişiler olacak.
4. **Sipariş sıklığı:** Yaklaşık %45 müşteri tek sipariş, %30 müşteri 2–3 sipariş, %15 müşteri 4–6 sipariş, %10 müşteri 7–15 sipariş verecek (çoğunlukla kulüpler ve esnaf). Bazı müşteriler uzun süre sipariş vermeyerek pasif kalacak.
5. **Takvim kuralları:**
   - Sipariş, müşterinin kayıt tarihinden önce olamaz. Son sipariş tarihi 14 Aralık 2026.
   - Pazar günü sipariş yok. Sipariş saatleri 10:00–19:59 arası.
   - 16:00'dan önce gelen siparişin teslim tarihi aynı gün, sonra gelenin ertesi iş günü (Pazar atlanır).
6. **Mevsimsellik (mutlak kural değil, eğilim):** Şubat'ta kupa ve kanvas, Mayıs'ta hediye ürünleri, Eylül–Ekim'de kulüp tişörtü ve hoodie, Aralık'ta hediye ürünleri yoğun. Temmuz–Ağustos düşük. Cumartesi günleri daha yoğun.
7. **Müşteri tipine göre ürün eğilimi:** Öğrenci / kulüp: tişört, hoodie, kulüp toplu tişört (en az 10 adet), sticker, poster. Bireysel: kupa, kanvas, restorasyon, tişört. Esnaf: poster, sticker, tasarım seansı.
8. **Fiyat ve durum kuralları:**
   - Kalemlerde satış anındaki fiyat ürün fiyatına eşit olacak.
   - Siparişlerin yaklaşık %10'unda kampanya indirimi olacak (%10–15 arası). Negatif tutar oluşmayacak.
   - Sipariş durumları: yaklaşık %5 iptal. Son 3 günün siparişlerinin bir kısmı açık kalacak (beklemede / onaylandı / hazır), geri kalanların hepsi teslim edildi.
   - Satış kanalları: yaklaşık %50 mağaza, %25 web formu, %15 telefon, %10 asistan.
9. **Baskı hataları:** Siparişlerin yaklaşık %2'sinde baskı hatası olacak. Bu siparişler için `baski_hatasi` kategorisinde bir destek talebi açılacak ve aynı siparişe ücretsiz yeniden basım kalemi eklenecek: `is_free_reprint = 1`, birim fiyat 0.
10. **Destek talepleri:**
    - Kategoriler: soru, şikâyet, teklif ve baskı hatası. Kaynaklar: iletişim formu, mağaza ve asistan.
    - Talepler sentetik müşterilere ve varsa ilgili siparişe bağlanacak.
    - Eski talepler çözülmüş olacak ve çözüm tarihi açılış tarihinden sonra olacak. Son iki haftanın bir kısmı açık ya da işlemde kalacak.
    - `assigned_to` alanında kişi adı değil görev adı olacak: Tezgâh, Tasarım, Yönetici.
11. **Kampanyalar ve izinler:**
    - 6 kampanya mevsimlere bağlı olacak: Sevgililer Günü Kupa (Şubat), Anneler Günü Kanvas (Mayıs), Mezuniyet Hoodie (Haziran), Yaz Sticker (Temmuz), Yeni Dönem Kulüp Tişörtü (Eylül), Yılbaşı Hediye (1–14 Aralık).
    - Kampanya olaylarının tarihleri kampanya dönemi içinde olacak.
    - Kampanyalar yalnızca e-posta ya da SMS izni olan müşterilere gidecek.
    - "Siparişe döndü" olayı yalnızca o müşterinin kampanya döneminde gerçekten bir siparişi varsa yazılacak.
    - İzin dağılımı: müşterilerin yaklaşık %55'inde e-posta, %30'unda SMS izni olacak. Bir kısmı izni geri almış olacak.
12. **Yeniden çalıştırma:**
    - Betik tekrar çalıştırıldığında yalnızca sentetik kayıtları ve onlara bağlı alt kayıtları silip yeniden üretecek.
    - Gerçek kayıtlara (`is_synthetic = 0`) ve ürün kataloğuna dokunmayacak.
    - Sabit seed `20261215` kullanılacak. İsteğe bağlı `--end YYYY-MM-DD` parametresiyle bitiş tarihi sunum gününe kaydırılabilecek. Parametre verilmezse 2026-12-14 kullanılacak.
13. **Veri profili:** Üretim sonunda kısa bir özet yazdırılacak: tablo başına kayıt sayısı, aylara göre sipariş, sipariş durum dağılımı, kategori bazında net satış, müşteri başına sipariş dağılımı.
14. **Kullanım ve yasaklar:**
    - Betik `python database/seed/seed.py` komutuyla çalışacak. README'deki çalıştırma adımlarına eklenecek.
    - Segmentler rastgele etiket olarak üretilmeyecek, davranıştan hesaplanacak.
    - Gerçek kişi adı, adres, telefon ya da e-posta üretilmeyecek.

**Kabul kriterleri:**
- Betik hatasız çalışıyor ve hacimler hedefe yakın çıkıyor.
- Aynı seed ile iki kez çalıştırıldığında sayılar ve toplam net satış birebir aynı çıkıyor.
- Pazar günü sipariş yok, kulüp tişörtü adedi her yerde 10 veya üstü, iptal siparişler satışa girmiyor.
- Elle eklenen gerçek bir test kaydı betik yeniden çalıştıktan sonra yerinde duruyor.

**Sonuç notu:** İlk çalıştırmada veri tutarlı ama gerçekçi değildi (Ocak 42 / Ekim 278 sipariş, kulüp siparişleri geliri tekstile yığıyordu); yeni müşteri dağılımı ve kulüp adedi (10–25) düzeltildi. Sonuç 600 müşteri, 1.770 sipariş, 100 talep; aynı seed iki çalıştırmada birebir aynı çıktı verdi, ihlal sayılarının hepsi 0.

---

## İSTEM 05 · Veri kalitesi denetimi
**Parça:** Veritabanı / CRM · **Araç:** Claude · **Tarih:** 15.12.2026

**C — Context (Bağlam):** REFRESH'in ortak SQLite veritabanında sentetik müşteri, sipariş, kampanya ve destek kayıtları oluşturuldu (`database/seed/seed.py`, seed 20261215). Yakında siteden gelen gerçek kayıtlar da aynı tablolara yazılacak. CRM dashboard'u bu veriden hesaplanacağı için önce verinin güvenilir olduğunu kanıtlamamız gerekiyor. CRM arayüzü henüz kurulmadı.

**O — Objective (Amaç):** Veri bütünlüğü testleri, iş kuralı denetimleri ve dağılım profilleri üreten, tekrar tekrar çalıştırılabilen bir denetim betiği geliştir.

**S — Style (Biçim):**
- Test odaklı veri mühendisliği yaklaşımı kullanılacak.
- `database/check_data.py` dosyası olacak. Yalnızca standart kütüphane kullanılacak, veritabanı bağlantısı için `backend/db.py` kullanılacak.
- Her kontrol ayrı ve okunur bir SQL sorgusu olacak, sonucu PASS / FAIL olarak ve ihlal sayısıyla gösterilecek.
- Kontroller `run_checks()` adlı bir fonksiyonla liste olarak da döndürülecek. Böylece ileride CRM'deki Veri Kalitesi paneli aynı fonksiyonu kullanabilecek.

**T — Tone (Üslup):** Eleştirel, dikkatli ve kanıta dayalı davran. Sorunları gizleme, yalnızca geçen testleri gösterme.

**A — Audience (Kitle):** CRM'i geliştiren YBS öğrencisi, repoyu inceleyecek öğretim üyesi ve veri kalitesinden sorumlu analist.

**R — Response (Çıktı):**
1. **Genel kontroller:**
   1. Birincil anahtar benzersizliği.
   2. Eksik zorunlu alan, ör. ad, tarih, durum.
   3. Yabancı anahtar tutarlılığı (`PRAGMA foreign_key_check`).
   4. Geçersiz tarih aralığı: çözüm tarihi açılıştan önce, teslim tarihi siparişten önce, kampanya bitişi başlangıçtan önce.
   5. Sipariş ve kalem tutarlılığı: her siparişin en az bir kalemi var, hiçbir sipariş toplamı negatif değil.
   6. Negatif ya da sıfır adet, negatif fiyat, tutardan büyük indirim.
   7. İptal ve yeniden basımın gelire etkisi: KPI kuralıyla hesaplanan net satış, satır satır elle toplanan değere eşit. İptaller ve ücretsiz yeniden basımlar dışarıda.
   8. Destek talebi geçerli müşteriye bağlı. İlgili sipariş varsa aynı müşteriye ait.
   9. Kampanya olayı geçerli kampanyaya bağlı ve kampanya dönemi içinde.
   10. Müşteri kayıt tarihi ilk siparişinden önce ya da aynı anda.
   11. Tekrarlanan kimlikler ve tekrarlanan sentetik müşteri adları.
   12. Aynı seed ile yeniden üretilebilirlik. Veritabanının bellekte bir kopyası alınacak, üretici iki kez çalıştırılıp sonuçlar karşılaştırılacak. Gerçek dosyaya dokunulmayacak.
2. **REFRESH'e özgü kontroller:**
   13. Pazar günü sipariş yok, sipariş saatleri 10:00–20:00 arası.
   14. Her kalemin adedi ürünün en az adedinden küçük değil. Kulüp tişörtü için en az 10.
   15. Sentetik siparişlerde 16:00'dan önce gelenin teslim tarihi aynı gün.
   16. Ücretsiz yeniden basımın olduğu her siparişte bir `baski_hatasi` talebi var.
   17. İzni olmayan müşteriye kampanya gönderilmemiş.
   18. Sentetik müşterilerde e-posta ya da telefon yok (kişisel veri koruması).
3. **Veri profilleri:** Aylara göre sipariş sayısı · müşteri başına sipariş dağılımı · sipariş durumlarının dağılımı · kategoriye göre net satış · ilk sipariş ayına göre müşteri sayısı · gerçek ve sentetik kayıt sayıları.
4. **Çalışma biçimi:**
   - Betik `python database/check_data.py` komutuyla çalışacak.
   - FAIL varsa çıkış kodu 1 olacak, temel neden kısaca yazılacak. Sorun üreticideyse üretici düzeltilip testler yeniden çalıştırılacak.
   - README'ye komut eklenecek.
5. **Bu adımda yapılmayacaklar:**
   - CRM içindeki Veri Kalitesi paneli bu adımda yapılmayacak. CRM arayüzü kurulduğunda `run_checks()` ile eklenecek.
   - Mevcut şema ve seed betiğinin davranışı değiştirilmeyecek, ancak bir kontrol gerçek bir hata bulursa düzeltilecek.

**Kabul kriterleri:**
- 18 kontrolün hepsi PASS.
- Kasıtlı olarak bozulan bir kayıt, ilgili kontrolü FAIL yapıyor.
- Profiller seed çıktısıyla tutarlı.

**Sonuç notu:** İlk çalıştırmada 18/18 PASS; bir kulüp tişörtü kaleminin adedi bilerek 13'ten 5'e düşürülünce yalnızca 14 numaralı kontrol FAIL verdi, kayıt geri alınınca yine 18/18 PASS. Profiller seed çıktısıyla birebir aynı.

---

## İSTEM 06 · Tasarım sistemi (tokens.css)
**Parça:** Web sitesi / Front-end · **Araç:** Claude · **Tarih:** 15.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):** REFRESH, Bandırma'da yapay zekâ destekli tasarım ve aynı gün baskı stüdyosu. Logo: "refresh" yazısı ve köşede 3D bir "F5" tuşu. Hedef kitle öğrenciler, kulüpler, hediye arayanlar ve küçük esnaf; marka genç, net ve teknolojik. Veritabanı ve veri katmanı hazır; şimdi en az 5 sayfalık web sitesinin ve CRM'in ortak görsel temelini kuruyoruz.

**O — Objective (Amaç):** Bütün renk, font, boşluk, köşe ve gölge değerlerini tek bir token dosyasında tanımla ve bu token'ları kullanan temel stilleri hazırla. Bu adımda sayfa, header ya da hero yapma.

**S — Style (Biçim):**
- Saf CSS değişkenleri; ek kütüphane yok.
- Marka renkleri (5): siyah `#0E0E10`, beyaz `#FFFFFF`, lacivert `#1A2B4C`, açık gri `#F3F4F6`, F5 turuncusu `#FF6B2C`. Form ve CRM mesajları için iki durum rengi (hata, başarı).
- Fontlar (SIL Open Font License): başlıklar Space Grotesk, gövde Inter. Dosyalar `website/assets/fonts/` altından yüklensin, Türkçe karakterler için latin-ext dahil; dosya yoksa sistem fontuna düşsün.
- Akışkan yazı boyutları (`clamp`), 4 px tabanlı boşluk ölçeği, köşe ve gölge ölçekleri. F5 tuşunu hatırlatan sert alt gölge (`--shadow-key`).
- Sade, okunur, gereksiz efekt yok.

**T — Tone (Üslup):** Erişilebilirliğe önem veren deneyimli bir tasarım sistemi uzmanı gibi davran.

**A — Audience (Kitle):** Siteyi telefondan ve bilgisayardan gezecek ziyaretçiler, CRM'i kullanacak stüdyo yöneticisi ve sonraki istemlerde bu token'ları kullanacak geliştirici.

**R — Response (Çıktı):**
1. `website/css/tokens.css`: renkler, anlamsal eşlemeler (zemin, yüzey, metin, başlık, kenarlık, odak), fontlar, yazı boyutları, satır aralıkları, boşluklar, köşeler, gölgeler, kapsayıcı genişliği, geçiş süresi.
2. `website/css/style.css`: temel sıfırlama, gövde ve başlık stilleri, görünür klavye odağı (`:focus-visible`), koyu bölüm sınıfı, kapsayıcı ve bölüm boşlukları, birincil ve ikincil buton, kart, `visually-hidden`, "içeriğe atla" bağlantısı, form mesaj renkleri ve hareket azaltma (`prefers-reduced-motion`).
3. Bütün metin / zemin renk çiftlerinin kontrastını hesapla; 4,5:1'in altında kalan çiftleri kullanım dışı bırak ve kuralı dosyanın başına yaz.
4. Butonlar en az 44 px yüksekliğinde olsun; 320 px genişlikte taşma yaratacak sabit genişlik kullanılmasın.
5. CRM de aynı `tokens.css` dosyasını kullanacak; CRM'e özel yeni renk eklenmeyecek.

**Kabul kriterleri:** Tek token dosyası var; style.css'te sabit renk ya da boşluk değeri yok (hepsi token). Kullanılan bütün metin / zemin çiftleri ≥ 4,5:1. Odak çerçevesi açık ve koyu zeminde görünür.

**Sonuç notu:** Beyaz yazı / turuncu zemin kontrastı 2,84 ile eşiğin altında kaldı; birincil buton turuncu zemin + siyah yazı (6,79) yapıldı, açık zeminde turuncu yazı kullanılmadı. Font dosyaları bu aşamada eklenmedi, sistem fontu görünüyor.

---

## İSTEM 06-R1 · Tasarım sistemi: sistem fontlarına geçiş
**Parça:** Web sitesi / Front-end · **Araç:** Claude · **Tarih:** 15.12.2026

**C — Context (Bağlam):** İstem 06'da Space Grotesk ve Inter fontları `website/assets/fonts/` altından yüklenecek şekilde tanımlandı, ancak font dosyalarını projeye indirmemeye karar verdim. Dosyalar olmadan `@font-face` kuralları her açılışta bulunamayan dosya isteği üretiyor ve başlık ile gövde aynı yedek fontla görünüyor.

**O — Objective (Amaç):** İndirme gerektirmeden iki ayrı fontu koruyacak şekilde token dosyasını düzelt.

**S — Style (Biçim):** Yalnızca `tokens.css`'teki font kısmı değişecek; renk, boşluk ve diğer token'lar aynen kalacak. Bilgisayarda hazır gelen sistem fontları kullanılacak.

**T — Tone (Üslup):** Sade çözümü seçen, erişilebilirliğe önem veren bir front-end geliştiricisi gibi davran.

**A — Audience (Kitle):** Siteyi kendi bilgisayarımdan sunacağım öğretim üyesi ve ziyaretçiler.

**R — Response (Çıktı):**
1. `@font-face` kurallarını kaldır.
2. Başlık fontu: Bahnschrift (Windows 10 ve sonrasında hazır, teknolojik görünüm); yoksa DIN Alternate, Segoe UI, system-ui.
3. Gövde fontu: Segoe UI; yoksa system-ui, -apple-system, Helvetica Neue, Arial.
4. Dosyanın başına bu kararı tek satırla not et.

**Kabul kriterleri:** Font dosyası isteği yok; Windows'ta başlık ve gövde iki farklı fontla görünüyor; diğer token'lar değişmedi.

**Sonuç notu:** `@font-face` kuralları kaldırıldı, font token'ları sistem fontlarına çevrildi. Bilinen sınır: Bahnschrift yalnızca Windows'ta var, Mac'te başlıklar sistem fontuyla görünür.

---

## İSTEM 07 · Ortak header, menü, mobil menü, footer ve logo
**Parça:** Web sitesi / Front-end · **Araç:** Claude · **Tarih:** 15.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):** REFRESH'in tasarım sistemi hazır (`tokens.css`, `style.css`). Marka: "refresh" yazısı ve köşede turuncu 3D bir "F5" tuşu; renkler siyah, beyaz, lacivert, açık gri ve turuncu. Site çok sayfalı olacak ve her sayfa ayrı bir HTML dosyası. Şimdi bütün sayfalarda ortak olan parçaları kuruyoruz; sayfa içerikleri sonraki istemlerde yazılacak.

**O — Objective (Amaç):** 6 sayfanın dosyalarını ortak header, menü, mobil menü ve footer ile oluştur; markanın logosunu hazırla.

**S — Style (Biçim):**
- HTML + CSS + Vanilla JS; ek kütüphane yok. Bütün değerler `tokens.css`'ten.
- Sayfalar: `index.html`, `hakkimizda.html`, `urunler.html`, `galeri.html`, `siparis.html`, `iletisim.html`.
- Header: solda logo, ortada sayfa bağlantıları (Ana Sayfa, Hakkımızda, Ürünler, Galeri, İletişim), sağda turuncu "Sipariş Ver" butonu. Bulunulan sayfa `aria-current="page"` ile işaretli ve görsel olarak belli.
- Mobil menü: dar ekranda "☰" butonuyla açılıp kapanır; `aria-expanded` güncellenir; Esc ile kapanır ve odak butona döner; bağlantıya tıklayınca kapanır. JavaScript çalışmazsa menü gizlenmez, alt satıra iner. Kod `js/nav.js` dosyasında.
- Footer: logo, slogan ("Fikrini yenile, aynı gün bas."), çalışma saatleri (Pzt–Cmt 10:00–20:00, Pazar kapalı), "16:00'ya kadar gelen sipariş aynı gün hazır", adres yalnızca "Bandırma Merkez", sayfa bağlantıları ve kurgusal girişim olduğunu belirten kısa not. Gerçek telefon ya da e-posta yok; onun yerine iletişim formuna bağlantı.
- Logo: "refresh" yazısı + turuncu 3D F5 tuşu, kendimiz çizdiğimiz SVG (lisans sorunu yok). Ayrıca yalnızca F5 tuşundan oluşan favicon.

**T — Tone (Üslup):** Erişilebilirliğe önem veren, sade çözüm seven bir front-end geliştiricisi gibi davran.

**A — Audience (Kitle):** Siteyi telefondan ve bilgisayardan gezen ziyaretçiler (öğrenciler, kulüpler, hediye arayanlar, esnaf) ve klavyeyle gezinen kullanıcılar.

**R — Response (Çıktı):**
1. `website/assets/brand/logo.svg` ve `favicon.svg`.
2. Header, menü, mobil menü ve footer stilleri `style.css` içinde.
3. `website/js/nav.js`.
4. 6 sayfa dosyası: her birinde ortak header ve footer, "içeriğe atla" bağlantısı, sayfaya özel `<title>` ve açıklama, yalnızca bir `h1` ve tek cümlelik gerçek bir giriş metni (lorem ipsum yok).
5. Sunucuyu çalıştırıp bütün sayfaların ve bağlantıların açıldığını, her sayfada tek `h1` olduğunu ve `aria-current`'ın doğru sayfada durduğunu kontrol et.

**Kabul kriterleri:** 6 sayfa 200 dönüyor; kırık bağlantı ya da dosya yok; her sayfada tek `h1`; menü işareti doğru; mobil menü klavyeyle açılıp Esc ile kapanıyor; 320 px'te yatay taşma yok.

**Sonuç notu:** 6 sayfa ve bütün CSS / JS / ikon dosyaları 200 döndü, kırık bağlantı yok, her sayfada tek `h1`; turuncunun beyaz zeminde kontrastı yetmediği için bulunulan sayfa menüde lacivert alt çizgiyle işaretlendi. 320 ve 390 px'te taşma yok, mobil menü çalışıyor.

---

## İSTEM 08 · Hero görseli (görsel üretimi)
**Parça:** Web sitesi / Görsel · **Araç:** Google Flow · **Tarih:** 15.12.2026

**C — Context (Bağlam):** REFRESH, Bandırma'da yapay zekâ destekli tasarım ve aynı gün baskı stüdyosu. Müşteri fikrini anlatıyor, tasarım ekranda birlikte yapılıyor ve aynı gün tişört, kupa ya da posterde basılıyor. Bu görsel web sitesinin ana sayfasının üst kısmında (hero) kullanılacak.

**O — Objective (Amaç):** Stüdyonun "fikirden baskıya, aynı gün" hissini veren tek bir fotoğraf gerçekçiliğinde görsel üret.

**S — Style (Biçim):** Modern, aydınlık küçük bir baskı stüdyosu. Masada yeni basılmış siyah bir tişört (göğsünde soyut, renkli bir grafik), beyaz bir kupa ve rulo posterler var. Arka planda bulanık bir monitörde tasarım ekranı görünüyor. Renkler lacivert, siyah, beyaz ve vurgu olarak turuncu. Doğal ışık, sığ alan derinliği. Sahnenin ana nesneleri sağ tarafta olsun, sol üçte biri sade ve boş kalsın (oraya yazı gelecek). Görselde yazı, logo, marka adı, insan yüzü ve el olmasın.

**T — Tone (Üslup):** Profesyonel ürün ve iç mekân fotoğrafçısı gibi davran.

**A — Audience (Kitle):** Sitenin ziyaretçileri: üniversite öğrencileri, hediye arayanlar ve küçük esnaf.

**R — Response (Çıktı):** İki versiyon üret. (1) Yatay 16:9, en az 1920×1080. (2) Aynı sahnenin dikey 4:5 versiyonu, en az 1080×1350. Dikey versiyonda nesneler alt yarıda olsun, üst kısım yazı için sade kalsın.

**Kabul kriterleri:** İki görsel aynı sahneyi gösteriyor; yatayda sol, dikeyde üst kısım yazı için boş; görselde okunur yazı, logo, yüz ya da el yok.

**Sonuç notu:** Google Flow ilk denemede 16:9 ve 4:5 iki görsel üretti, turuncu vurgu zayıf kaldı (marka rengi sitede butonlarla veriliyor). Görseller Pillow ile 1920 ve 1080 px genişliğe küçültülüp WebP'ye çevrildi (71 KB ve 54 KB).

---

## İSTEM 09 · Ana sayfa hero bölümü
**Parça:** Web sitesi / Front-end · **Araç:** Claude · **Tarih:** 15.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):** REFRESH'in tasarım sistemi, ortak header ve footer hazır. İstem 08'de Google Flow ile üretilen hero görselleri `website/assets/images/` altında: `hero-desktop.webp` (1920×1080) ve `hero-mobile.webp` (1080×1352). Görsellerde sol (yatay) ve üst (dikey) kısım yazı için boş, zemin açık renkli.

**O — Objective (Amaç):** Ana sayfayı açan kişinin birkaç saniyede "Burası neresi? Bana ne sunuyor? Şimdi ne yapabilirim?" sorularına cevap bulduğu hero bölümünü kur.

**S — Style (Biçim):**
- Sayfadaki tek `h1` hero başlığı: "Fikrini anlat, aynı gün basalım." Genel başlık ("Hoş geldiniz" gibi) yok.
- Sıra: küçük etiket ("Bandırma · Aynı gün baskı") → başlık → tek cümlelik değer önerisi → birincil CTA "Sipariş Ver" (`siparis.html`) ve ikincil CTA "Ürünleri Gör" (`urunler.html`) → "16:00'ya kadar gelen sipariş aynı gün hazır" notu.
- `<picture>` ile masaüstü ve telefon için ayrı kadraj; telefonda ürünler kesilmesin.
- Görsel `fetchpriority="high"` ile yüklensin, `loading="lazy"` verilmesin; anlamlı `alt` metni olsun.
- Görsel açık renkli olduğu için yazı lacivert / siyah; okunurluk için yazının arkasına beyaz geçiş (overlay). Kontrast en az 4,5:1.
- Hero stilleri ayrı `css/hero.css` dosyasında; değerler `tokens.css`'ten.

**T — Tone (Üslup):** Dönüşüm odaklı, erişilebilirliğe ve performansa önem veren bir front-end geliştiricisi ve UX yazarı gibi davran. Metin doğal olsun, reklam dili kullanma.

**A — Audience (Kitle):** Siteye telefondan ya da bilgisayardan ilk kez gelen öğrenciler, kulüpler, hediye arayanlar ve esnaf.

**R — Response (Çıktı):**
1. `website/css/hero.css`.
2. `index.html` içinde hero bölümü ve görseller için `preload` bağlantıları.
3. Yazının arkasındaki en kötü durum için kontrast ölçümü.
4. Sunucuyu çalıştırıp tek `h1`, CTA hedefleri, görsellerin yüklenmesi, `fetchpriority` ve `alt` kontrolü.

**Kabul kriterleri:** Tek `h1`; iki CTA doğru sayfaya gidiyor; masaüstü ve telefonda farklı görsel; `fetchpriority="high"` var, `loading="lazy"` yok; yazı / arka plan kontrastı ≥ 4,5:1; telefonda tişört ve kupa görünür.

**Sonuç notu:** İlk yazımda beyaz geçiş ekran genişliğinin %40'ında bitiyordu, geniş ekranda yazı geçişin solduğu kısma taşıyacaktı; geçiş yazı alanının gerçek genişliğine göre hesaplanacak şekilde düzeltildi. Kontrast başlıkta en az 10,65:1, metinde 14,61:1; sayfada tek `h1`.

---

## İSTEM 10 · Formlar ve API: sipariş / randevu, Bize Ulaşın, bülten
**Parça:** Web sitesi / Back-end + Front-end · **Araç:** Claude · **Tarih:** 17.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):** REFRESH sitesinin altı sayfası, tasarım sistemi ve hero bölümü hazır. Flask sunucusu siteyi `/`, API'yi `/api` altında sunuyor. Ortak SQLite veritabanında `customers`, `orders`, `order_items`, `products`, `tickets` ve `consents` tabloları var; CRM de aynı veritabanını okuyacak. Henüz hiçbir form yok.

**O — Objective (Amaç):** Sitedeki üç formu gerçekten çalışır hâle getir; her gönderim veritabanına yazılsın ve CRM'de hemen görünsün:
1. **Sipariş / tasarım randevusu** (`siparis.html`) → `POST /api/orders`. Alanlar: ad, telefon, e-posta, ürün, adet, tarih, saat, fikir notu, KVKK onayı, isteğe bağlı kampanya e-postası izni. Müşteri e-postasına göre bulunur, yoksa yeni müşteri açılır. Sipariş `beklemede`, kanal `web_form` olarak açılır. Birim fiyat tarayıcıdan değil veritabanındaki ürün kataloğundan alınır.
2. **Bize Ulaşın** (`iletisim.html`) → `POST /api/contact`. Alanlar: ad, e-posta, konu (soru, teklif, şikâyet, baskı hatası), mesaj, KVKK onayı. Mesaj `tickets` tablosuna `iletisim_formu` kaynağıyla yazılır; e-posta kayıtlı bir müşteriye aitse ona bağlanır.
3. **Bülten** (bütün sayfaların footer'ı) → `POST /api/newsletter`. Alanlar: e-posta, iletişim izni, KVKK onayı. İzin `consents` tablosuna `eposta / verildi` olarak yazılır; kişi kayıtlı değilse adı e-posta adresi olan yeni bir müşteri açılır.

İş kuralları (sunucuda zorunlu): Pazar günü ve geçmiş tarih seçilemez, en fazla 60 gün sonrası seçilebilir; saat 10:00–19:30 arası yarım saatlik dilimlerden biri olmalı; bugün seçildiyse saat geçmiş olamaz; saat 16:00'dan sonra bugüne baskı siparişi alınmaz (tasarım seansı hariç); kulüp toplu tişörtte en az 10 adet.

**S — Style (Biçim):**
- Doğrulama hem tarayıcıda hem sunucuda; hatalar Türkçe, ilgili alanın altında (`aria-invalid`, `aria-describedby`), ilk hatalı alana odak.
- Her formda KVKK onay kutusu ve `kvkk.html` aydınlatma sayfasına bağlantı (kısa, demo amaçlı metin).
- Spam koruması: ekranda görünmeyen honeypot alanı; doluysa kayıt yapılmaz.
- Başarıda kayıt numaralı gerçek onay mesajı (ör. "Sipariş no: R-000123", "Mesaj no: T-000101").
- E-posta isteğe bağlı: `.env`'de Gmail bilgisi varsa yeni kayıt bildirimi yalnızca stüdyonun kendi adresine (`GMAIL_USER`) gider, müşteriye mail atılmaz. Mail gönderilemezse form yine başarılı sayılır.
- Dosyalar: `backend/api/forms.py` (Blueprint), `backend/services/validation.py`, `backend/services/mailer.py`, `website/js/forms.js`, `website/css/forms.css`, `website/kvkk.html`. Yeni kütüphane yok (Flask, sqlite3, smtplib).
- Stiller `tokens.css` değerlerini kullanır; 320 px'te taşma yok.

**T — Tone (Üslup):** Güvenliğe ve erişilebilirliğe önem veren bir full-stack geliştirici gibi davran. Kullanıcıya giden metinler doğal ve kısa olsun.

**A — Audience (Kitle):** Telefondan sipariş veren öğrenciler, kulüpler, hediye arayanlar ve esnaf; kayıtları CRM'de görecek stüdyo yöneticisi.

**R — Response (Çıktı):**
1. Yukarıdaki dosyalar ve `siparis.html`, `iletisim.html`, altı sayfanın footer'ı.
2. Veritabanının geçici bir kopyası üzerinde test: her uç nokta için doğru kayıt; Pazar, geçmiş tarih, 5 adet kulüp tişörtü, hatalı e-posta, KVKK onaysız, honeypot dolu istekler reddedilir; kayıtların ilgili tablolara düştüğü sorgu ile gösterilir.

**Kabul kriterleri:** Üç form da veritabanına yazıyor ve kayıt numarası dönüyor; hatalı isteklerde 400 ve Türkçe alan hataları; fiyat sunucudan geliyor; KVKK onayı olmadan kayıt yok; honeypot doluyken kayıt yok; Gmail bilgisi yokken form çalışıyor.

**Sonuç notu:** Geçici kopyada doğru sipariş 201 ve "R-…" numarasıyla kaydedildi, fiyat katalogdan yazıldı; Pazar, geçmiş tarih, 5 adet kulüp tişörtü, hatalı e-posta, KVKK onaysız ve honeypot dolu istekler reddedildi. Gmail bilgisi yokken formlar çalıştı; bilinen sınır: formlar JavaScript gerektiriyor.

---

## İSTEM 11 · Ürün, galeri ve hakkımızda görselleri (görsel üretimi)
**Parça:** Web sitesi / Görsel · **Araç:** Google Flow · **Tarih:** 17.12.2026

**C — Context (Bağlam):** REFRESH, Bandırma'da yapay zekâ destekli tasarım ve aynı gün baskı stüdyosu. Hero görseli hazır (İstem 08): aydınlık, beyaz duvarlı küçük bir stüdyo, lacivert-siyah-beyaz renkler, turuncu küçük vurgular. Sitenin Ürünler, Galeri ve Hakkımızda sayfaları için aynı aileden görseller gerekiyor.

**O — Objective (Amaç):** Aşağıdaki 17 görseli, hero ile aynı ışık ve renk dünyasında, fotoğraf gerçekçiliğinde üret. Her görsel için "Ortak tarif + o görselin konusu" birlikte verilir.

**S — Style (Biçim) · Ortak tarif:** Fotoğraf gerçekçiliğinde, aydınlık ve sade bir ürün fotoğrafı. Doğal gün ışığı, yumuşak gölgeler, sığ alan derinliği. Zemin beyaz ya da açık gri masa, arka plan sade beyaz duvar. Renkler lacivert, siyah, beyaz; küçük turuncu vurgular olabilir. Ürünlerin üzerindeki baskılar soyut, geometrik ya da çizim tarzında olsun. Görselde okunur yazı, harf, logo, marka adı, insan yüzü ve el olmasın.

Konular (dosya adı → konu):

*Ürünler (kare 1:1, en az 1200×1200, ürün ortada):*
1. `urun-tisort` → Katlanmış siyah tişört, göğsünde renkli soyut dalga deseni.
2. `urun-hoodie` → Askıda asılı lacivert kapüşonlu sweatshirt, göğsünde turuncu-beyaz geometrik grafik.
3. `urun-kulup-tisort` → Masada üst üste katlanmış aynı tasarımlı on beyaz tişörtlük deste, göğüslerinde lacivert yıldız-dağ çizimi.
4. `urun-kupa` → Beyaz seramik kupa, üzerinde lacivert çizgi tarzı martı ve dalga çizimi.
5. `urun-kanvas` → Duvara yaslanmış 30x40 kanvas tablo, üzerinde suluboya tarzı gün batımında sahil manzarası.
6. `urun-poster-a3` → Duvara bantla tutturulmuş A3 poster, üzerinde turuncu ve lacivert soyut geometrik kompozisyon.
7. `urun-poster-a2` → Çerçevesiz büyük A2 poster, üzerinde minimalist dağ ve güneş illüstrasyonu.
8. `urun-sticker` → Masaya dağılmış yirmi kadar kesimli sticker: kahve fincanı, yıldız, şimşek, kedi, bulut gibi basit çizimler.
9. `urun-restorasyon` → Masada yan yana iki fotoğraf baskısı: solda yıpranmış, solmuş, çizikli eski siyah-beyaz bir sahil kasabası sokağı fotoğrafı; sağda aynı sahnenin temizlenmiş, net, yeniden basılmış hâli. Fotoğraflarda insan yok.
10. `urun-tasarim-seansi` → Stüdyo masasında açık bir dizüstü bilgisayar, ekranında renkli bir tişört tasarım taslağı; yanında kalem ve kâğıt eskizler.

*Galeri (yatay 4:3, en az 1600×1200):*
11. `galeri-1` → Raflarda dizili, farklı renkli baskılı tişörtler.
12. `galeri-2` → Bir sırada yan yana duran, her biri farklı çizimli beş kupa.
13. `galeri-3` → Duvara grid düzeninde asılmış altı farklı poster.
14. `galeri-4` → Isı transfer baskı makinesinin plakası altında düz serilmiş bir tişört.
15. `galeri-5` → Kraft kâğıda sarılmış, üzerinde turuncu kurdele olan teslimata hazır sipariş paketleri.
16. `galeri-6` → Dizüstü bilgisayarın yanında laptop kapağına yapıştırılmış renkli sticker'lar.

*Hakkımızda (yatay 3:2, en az 1600×1067):*
17. `hakkimizda-studyo` → Küçük, aydınlık baskı stüdyosunun geniş açı görünümü: tezgâh, baskı makinesi, raflarda ürünler, duvarda posterler; insan yok.

**T — Tone (Üslup):** Profesyonel ürün ve iç mekân fotoğrafçısı gibi davran.

**A — Audience (Kitle):** Sitenin ziyaretçileri: üniversite öğrencileri ve kulüpler, hediye arayanlar, küçük esnaf.

**R — Response (Çıktı):** Her konu için bir görsel, belirtilen oranda. Dosyalar konu listesindeki adlarla kaydedilir; site için WebP'ye çevrilip küçültülür.

**Kabul kriterleri:** 17 görsel aynı ışık ve renk dünyasında; okunur yazı, logo, yüz ya da el yok; ürün görsellerinde ürün kesilmeden ortada.

**Sonuç notu:** Plan üretim sırasında değişti; değişiklikler İstem 11-R1'de.

---

## İSTEM 12 · İçerik bölümleri: ana sayfa, ürün kartları + detay, galeri, hakkımızda
**Parça:** Web sitesi / Front-end · **Araç:** Claude · **Tarih:** 17.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):** REFRESH sitesinin tasarım sistemi, header/footer, hero ve formlar hazır. Ürünler, Galeri ve Hakkımızda sayfaları yalnızca başlıktan ibaret; ana sayfada hero'nun altı boş. Görseller İstem 11'deki dosya adlarıyla `website/assets/images/` altına gelecek (ürünler 800×800, galeri 1200×900, hakkımızda 1200×800 WebP).

**O — Objective (Amaç):** Rubrikteki "hikâye, ürün kartları + detay, galeri, footer" maddesini karşılayan içerik bölümlerini kur:
1. **Ana sayfa:** "Nasıl çalışır?" (3 adım: fikrini anlat → birlikte tasarlayalım → aynı gün teslim al), "Neler basıyoruz?" (4 ürün kartı, Ürünler sayfasına bağlantı), "Kimler için?" (öğrenci ve kulüpler, hediye arayanlar, esnaf, eski fotoğrafını yenilemek isteyenler) ve sipariş çağrısı yapan koyu bant.
2. **Ürünler:** 10 ürün kartı, kategoriye göre gruplu (görsel, ad, fiyat, kısa açıklama). "Detay" düğmesi `<dialog>` içinde açılır: açıklama, fiyat, en az adet, teslim kuralı ve "Bu ürünü sipariş et" bağlantısı (`siparis.html?urun=ID`; sipariş formunda ürün önceden seçili gelir).
3. **Galeri:** 6 görsellik ızgara; tıklayınca büyütülmüş görünüm (`<dialog>`), önceki/sonraki düğmeleri, ok tuşları ve Esc ile kapanma, kapanınca odak tıklanan görsele döner.
4. **Hakkımızda:** Sorun ve çözüm hikâyesi, stüdyo görseli, "Nasıl çalışıyoruz?" (3 madde) ve sipariş çağrısı.

**S — Style (Biçim):**
- Yalnızca proje notlarındaki ürün, fiyat, saat ve kurallar kullanılır; olmayan özellik, sahte yorum, sahte rakam yazılmaz. Adres yalnızca "Bandırma Merkez".
- Ana sayfa dışındaki görseller `loading="lazy"`, `width`/`height` verili, anlamlı `alt` metinli. Sayfada tek `h1`.
- Stiller `css/sections.css`, davranış `js/products.js` ve `js/gallery.js`; değerler `tokens.css`'ten. Kütüphane yok.
- Görsel henüz yoksa kutunun yeri gri zeminle korunur, düzen kaymaz. 320 px'te taşma yok, klavye ile her şey kullanılabilir.

**T — Tone (Üslup):** İçerik tasarımcısı ve erişilebilirliğe önem veren bir front-end geliştirici gibi davran. Metinler doğal, kısa, öğrencinin ve esnafın konuşma diline yakın; reklam dili yok.

**A — Audience (Kitle):** Siteye ilk kez gelen öğrenciler, kulüpler, hediye arayanlar ve esnaf.

**R — Response (Çıktı):** `index.html`, `urunler.html`, `galeri.html`, `hakkimizda.html` içerikleri; `css/sections.css`, `js/products.js`, `js/gallery.js`; `forms.js`'e `?urun=` ön seçimi. Sunucu kontrolü: sayfalar 200, tek `h1`, kırık iç bağlantı yok.

**Kabul kriterleri:** Ürün detayı ve galeri büyütme fareyle ve klavyeyle çalışıyor; Esc ile kapanıyor, odak geri dönüyor; fiyatlar ürün kataloğuyla aynı; lorem ipsum ya da boş kart yok.

**Sonuç notu:** İlk yazımda diyalog, kutunun iç boşluğuna tıklanınca da kapanıyordu; tıklamanın kutunun dışında olup olmadığına bakılacak şekilde düzeltildi. Kontrol: 7 sayfa 200, her sayfada tek `h1`, kırık iç bağlantı yok, sitedeki 10 fiyat veritabanı kataloğuyla aynı.

---

## İSTEM 11-R1 · Görsel planının daraltılması (görsel üretimi)
**Parça:** Web sitesi / Görsel · **Araç:** Google Flow · **Tarih:** 17.12.2026

**C — Context (Bağlam):** İstem 11'de 17 görsel planlanmıştı (10 ürün, 6 galeri, 1 hakkımızda). Ürün görselleri üretilirken galerinin bir kısmının mevcut görsellerle doldurulabileceği görüldü.

**O — Objective (Amaç):** Üretilecek görsel sayısını azalt; galeriyi yeni üretilen birkaç görselle mevcut ürün ve hero görsellerini birlikte kullanarak doldur.

**S — Style (Biçim):** Ortak tarif İstem 11 ile aynı. Değişiklikler:
- Ürünler: 10 ürünün hepsi İstem 11'deki konularla, kare (1:1).
- Galeri: yalnızca 2 yeni görsel üretilir, İstem 11'deki 14 (ısı presi) ve 15 (sipariş paketleri) konularıyla; ikisi de kare. İstem 11'deki 11, 12, 13 ve 16 numaralı galeri görselleri üretilmez.
- Galeri yatay değil, kare ızgara olur.
- Hakkımızda: İstem 11'deki 17 numaralı konu ile tek yatay stüdyo görseli.

**T — Tone (Üslup):** Profesyonel ürün ve iç mekân fotoğrafçısı gibi davran.

**A — Audience (Kitle):** Sitenin ziyaretçileri: üniversite öğrencileri ve kulüpler, hediye arayanlar, küçük esnaf.

**R — Response (Çıktı):** 10 ürün + 2 galeri + 1 hakkımızda görseli. Galeri sırası (8 görsel): ısı presi, sipariş paketleri, tişört, stüdyo poster duvarı, kupa, kanvas, sticker, hero.

**Kabul kriterleri:** Görsellerde okunur yazı, logo, yüz ya da el yok; ürünler kesilmeden ortada.

**Sonuç notu:** Google Flow ürün ve galeri görsellerini 1024×1024, stüdyo görsellerini 1376×768 üretti; poster duvarı görseli ayrı bir istemle üretilmedi, stüdyo üretiminin ikinci varyantından 768×768 kırpıldı. Görseller WebP'ye çevrildi (ürün ve galeri 800×800, hakkımızda 1200×670); yazı, logo, yüz ya da el yok.

---

## İSTEM 12-R1 · Galerinin kare ızgaraya geçmesi ve yeni görsellerin yerleştirilmesi
**Parça:** Web sitesi / Front-end · **Araç:** Claude · **Tarih:** 17.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):** İstem 12'deki galeri 6 yatay (4:3) görsel için kurulmuştu. İstem 11-R1 ile görsel planı değişti: galeri 8 kare görselden oluşuyor, bir kısmı ürün ve hero görselleri. Hakkımızda görseli 3:2 değil, yaklaşık 16:9.

**O — Objective (Amaç):** Galeriyi yeni plana göre 8 görsellik kare ızgaraya geçir, hakkımızda görselinin oranını düzelt.

**S — Style (Biçim):**
- Galeri sırası: ısı presi, sipariş paketleri, tişört, poster duvarı, kupa, kanvas, sticker, hero. Ürün ve hero görselleri kopyalanmaz, bulundukları yerden kullanılır.
- Kare kutuda hero görseli sağa yaslanır, ürünler görünsün. Büyütülmüş görünümde görsel kırpılmadan gösterilir.
- Her görselin `alt` metni görseldeki sahneyi anlatır. Hakkımızda kutusu 16:9.

**T — Tone (Üslup):** Erişilebilirliğe önem veren bir front-end geliştirici gibi davran.

**A — Audience (Kitle):** Siteye gelen öğrenciler, kulüpler, hediye arayanlar ve esnaf.

**R — Response (Çıktı):** `galeri.html`, `hakkimizda.html`, `css/sections.css` güncellemesi; görsel bağlantılarının denetimi.

**Kabul kriterleri:** Galeride 8 kare görsel ve büyütme çalışıyor; sitede kırık görsel bağlantısı yok.

**Sonuç notu:** 7 sayfadaki 25 görsel bağlantısının hepsi açılıyor; orijinal JPG'ler `images` klasöründen kaldırıldı.

---

## İSTEM 13 · CRM paneli (tam kapsam, aşamalı)
**Parça:** CRM · **Araç:** Claude Code · **Tarih:** 17.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):** REFRESH, Bandırma'da yapay zekâ destekli tasarım ve aynı gün baskı stüdyosu. Site, Flask back-end ve SQLite veritabanı hazır. CRM /admin altında çalışacak ve siteyle AYNI veritabanını kullanacak. CRM'de grafikler önemli ve her analiz yöneticiyi bir aksiyona götürmeli. Ekranlar, grafik türleri ve akış REFRESH'in aynı gün baskı iş modeline özgü olacak. docs/crm-hazirlik.md'deki eski planın yerine bu istem geçerli.

**O — Objective (Amaç):** Yöneticinin sabah açıp "bugün ne var, hangi müşteriyle ilgilenmeliyim?" sorusuna cevap bulduğu, rubrikteki tüm CRM maddelerini karşılayan bir panel kurmak.

**S — Style (Biçim ve kapsam):**
Genel: HTML + CSS + JS, Chart.js crm/vendor/ içinden (lisans dosyasıyla). Sol menü, kart sistemi, düzenli tablolar. Sitenin marka kimliği: lacivert, beyaz, siyah, turkuaz vurgu, sitedeki fontlar ve logo. Her ekranda boş liste, yükleniyor ve hata durumları için mesaj. Sentetik ve gerçek (siteden gelen) kayıtlar ayırt edilebilir olsun (rozet + filtre). Hesaplar tutarlı: iptaller ciroya girmez.

0. Ortam (.env): .env dosyasını sen oluştur. İçinde SECRET_KEY (rastgele, Flask oturumu için), GEMINI_API_KEY (boş), GMAIL_USER ve GMAIL_APP_PASSWORD (boş) olsun. .env .gitignore'da kalsın, repoya yalnızca aynı satırları boş değerlerle içeren .env.example gitsin. Uygulama değerleri .env'den okusun; GEMINI ve GMAIL boşsa hata vermeden çalışsın. README'ye "1. .env.example dosyasını kopyalayıp .env yapın" adımını ekle.
1. Giriş: yalnızca yönetici, e-posta + şifre, şifre hash'li. Demo yönetici hesabı .env'de değil seed ile oluşsun (demo@refresh.test, basit bir demo şifre); bilgileri README'de "yalnızca demo hesap" diye yazılsın. Giriş yapmadan hiçbir CRM sayfası ve CRM API'si açılmaz.
2. Bugün (açılış ekranı):
   - 6 KPI kartı: bugünkü sipariş, bugünkü ciro, bekleyen iş, aynı gün teslim oranı (son 30 gün), yeni müşteri (bu hafta), açık mesaj.
   - Üretim panosu: siparişler Beklemede / Onaylandı / Hazır / Teslim Edildi sütunlarında kart olarak. Kart üzerinden durum değiştirilebilir, iptal edilebilir; değişiklik veritabanına yazılır. Üstte 16:00 kesim saatine kalan süre.
3. Analiz:
   - Saat kadranı (Chart.js polarArea): teslim süresi dağılımı. Dilimler: 0–2 saat, 2–4 saat, 4–6 saat, aynı gün akşam, ertesi gün, 2+ gün. Ortada büyük yazıyla "Aynı gün teslim: %X".
   - Akademik takvim etkisi: son 12 ay aylık ciro çizgisi; sınav dönemleri (Ocak, Haziran), mezuniyet ve kulüp etkinliği dönemleri arka planda hafif bantlarla işaretli.
   - Ürün karması: ürün kategorilerinin satış payı, müşteri tipi (öğrenci / kulüp / esnaf / diğer) kırılımıyla.
   - Tarih aralığı filtresi tüm grafikleri günceller.
4. Müşteriler: arama, filtre (segment, kayıt tarihi, müşteri tipi, gerçek/sentetik), sıralama. Yeni müşteri ekleme ve düzenleme.
   Müşteri 360° profili: bilgiler, tüm siparişleri, mesajları, notları (not eklenebilir), iletişim izni, segmenti. Değişiklikler kalıcı.
5. Segmentler:
   - RFM segment kartları (nokta bulutu değil): Sadık Kulüpler, Hediye Avcıları, Yeni Gelenler, Uykuda, Kaybolmak Üzere (en az 5). Her kartta müşteri sayısı, ortalama harcama, son sipariş ortalaması ve "Kampanya başlat" butonu.
   - Altında kohort tablosu: kayıt ayına göre sonraki aylarda geri dönme oranı.
6. Mesajlar: Bize Ulaşın mesajları; sorumlu kişi ve durum (açık / işlemde / çözüldü) değiştirilebilir.
7. Kampanyalar: kampanya oluşturma, hedef segment seçme, hangi müşterilere gittiğinin listesi. Segment kartındaki butondan segment seçili gelir.
8. Sağ altta "Asistan" butonu için yer bırak; yapay zekâ kısmında bağlayacağız, şimdi yalnızca görünür ve "yakında" mesajı versin.
9. Müşteri tiplerini değiştirirken sitedeki form ve API de yeni tiplere uysun.
10. CRM'de bir sipariş "Teslim Edildi"ye çekilince delivered_at o anın saatiyle otomatik dolsun.

Aşamalar:
A1: .env + Giriş + Bugün ekranı (KPI + üretim panosu). Siteden bir sipariş verip CRM'de görünmesini test et.
A2: Müşteriler + 360° profil + kayıt işlemleri.
A3: Mesajlar + Kampanyalar.
A4: Analiz ekranı (3 grafik).
A5: Segmentler (RFM + kohort).

**T — Tone (Üslup):** Deneyimli bir CRM ve veri görselleştirme geliştiricisi gibi; sade, okunur, kısa yorumlu kod.

**A — Audience (Kitle):** Stüdyo yöneticisi ve projeyi değerlendirecek hoca.

**R — Response (Çıktı):** Kodu doğrudan yaz. Tüm KPI ve segment tanımlarını formülleriyle docs/kpi-tanimlari.md'ye yaz.

**Kabul kriterleri:** Siteden verilen sipariş CRM'i yenileyince görünüyor; şifresiz girilemiyor; durum değişikliği kalıcı; KPI'lar elle kontrol edilen bir sorguyla aynı sonucu veriyor; en az 5 RFM segmenti ve kohort tablosu var; .env repoda yok, .env.example var.

**Sonuç notu:** A1–A4 geçici veritabanı kopyasında test edildi (33, 27, 31 ve 15 test geçti); A3'te ileri tarihli kampanya başlangıcı veri kalitesi kontrolüyle çeliştiği için kampanya oluşturulduğu gün başlayacak şekilde değiştirildi. Uykuda segmenti fazla kalabalık çıktı, sınırlar İstem 13-R1b'de değişti; A5 İstem 13-R3'te tamamlandı.

---

## İSTEM 13-R1 · CRM rolleri ve sentetik veri tutarlılığı
**Parça:** CRM · **Araç:** Claude Code · **Tarih:** 17.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):** CRM'in A1 aşaması bitti. CRM'de şu an tek bir yönetici rolü var. Ayrıca sentetik veride iki sorun var: seed bugünün siparişlerini günün sonuna kadar ürettiği için saati gelmemiş siparişler "teslim edildi" görünebiliyor ve üretim panosunda iki gün önceki çok sayıda sipariş hâlâ bekliyor; bu da %89'luk aynı gün teslim oranıyla çelişiyor. Hoca seed'i günün herhangi bir saatinde çalıştırabilir.

**O — Objective (Amaç):** CRM'e rol tabanlı erişim eklemek ve sentetik veriyi seed'in çalıştırıldığı ana göre gerçekçi ve tutarlı yapmak.

**S — Style (Biçim):**
1. Seed zamanı: Seed çalıştırıldığı ana göre kurulsun. Hiçbir sentetik kaydın created_at'i ve delivered_at'i şu andan sonra olmasın; bugünün siparişleri yalnızca şu ana kadar üretilsin, saati gelmemiş olanlar teslim edilmemiş durumda kalsın.
2. Bekleyen iş: Geçmiş günlerin sentetik siparişlerinin büyük çoğunluğu teslim edilmiş olsun; bekleyenler ağırlıkla bugünün siparişleri, gecikmiş siparişler toplamın %5'ini geçmesin. Aynı gün teslim oranı ile bekleyen iş sayısı tutarlı olsun.
3. Veri kalitesi kontrollerine "gelecek tarihli kayıt yok" ve "gecikmiş sipariş oranı %5'in altında" kontrollerini ekle.
4. Roller: Stüdyo yöneticisi (tüm ekranlar), Üretim sorumlusu (Bugün ve sipariş durumları), Pazarlama sorumlusu (Analiz, Segmentler, Kampanyalar), Müşteri hizmetleri (Müşteriler, Mesajlar). Sol menü yalnızca rolün ekranlarını göstersin; API de yetkisiz isteğe 403 dönsün.
5. Her rol için seed ile bir demo hesap: yonetici@refresh.test, uretim@refresh.test, pazarlama@refresh.test, destek@refresh.test, hepsi aynı demo şifre. README'de tablo halinde "yalnızca demo hesaplar" olarak yazılsın.
6. Üst barda yalnızca yönetici için "Rol olarak görüntüle" seçicisi olsun; seçince menü ve ekranlar o rolün gördüğü hale gelsin. Diğer roller bu seçiciyi görmesin.

**T — Tone (Üslup):** Deneyimli bir CRM geliştiricisi gibi; sade ve güvenli.

**A — Audience (Kitle):** Stüdyo çalışanları ve projeyi değerlendirecek hoca.

**R — Response (Çıktı):** Uygula ve test et. Kitapçığa "İstem 13-R1" olarak ekle, sonuç notunu yaz.

**Kabul kriterleri:** Seed günün her saatinde çalıştırıldığında gelecek tarihli kayıt yok; gecikmiş sipariş oranı %5'in altında; her demo hesap yalnızca kendi ekranlarını görüyor; yetkisiz API isteği 403 dönüyor; yönetici rol seçiciyle geçiş yapabiliyor.

**Sonuç notu:** İlk uygulamada sabah 10:05'te çalışan seed günün 44 siparişini beş dakikaya sıkıştırdı; veri tam üretilip şu andan sonraya düşen kayıtlar silinecek şekilde değiştirildi. Seed 8 farklı anda çalıştırıldı: gelecek tarihli kayıt yok, gecikmiş oranı %5'in altında; veri kalitesi 21/21, rol testleri 29/29.

---

## İSTEM 13-R1b · Segment sınırları, geliştirme modu ve Chart.js
**Parça:** CRM · **Araç:** Claude Code · **Tarih:** 17.12.2026
**Kullanılan skill:** —

> Bu istem, A2–A3 arasında kısa notlarla verilen ve önce yalnızca İstem 13'ün sonuç notuna yazılan istekleri C·O·S·T·A·R biçiminde bir araya getirir.

**C — Context (Bağlam):** CRM'in A2 (Müşteriler) ve A3 (Mesajlar, Kampanyalar) aşamaları bitti. Müşterilerin %37'si "Uykuda" segmentinde, bu da segment kartlarında tek bir grubun baskın görünmesine yol açıyor. Kod her değiştiğinde sunucuyu elle yeniden başlatmak gerekiyor; başlatılmadığında tarayıcıda "İstenen API adresi bulunamadı" hatası görülüyor. A4'teki grafikler için Chart.js henüz projede yok.

**O — Objective (Amaç):** Segmentleri daha dengeli ve eyleme dönük hale getirmek, geliştirme sırasında sunucunun kod değişikliklerini kendiliğinden almasını sağlamak ve Chart.js'i lisansıyla birlikte, npm kullanmadan projeye eklemek.

**S — Style (Biçim):**
1. Uykuda sınırını müşteri sayısı 100 civarına inecek şekilde ayarla. Ardından segmentleri böl: Kaybolmak Üzere 60–120 gün (en az 2 siparişi olan), yeni "Soğuyan" segmenti 120–230 gün, Uykuda 230 günden fazla.
2. Segment sayılarını tablo olarak göster, kpi-tanimlari.md'yi güncelle. Segment kartında Soğuyan için uygun bir aksiyon önerisi olsun.
3. Flask geliştirme (otomatik yeniden yükleme) modu yalnızca .env'de `FLASK_DEBUG=1` varsa çalışsın; .env.example'da 0 olsun.
4. Chart.js'i tek dosya (`chart.umd.min.js`) ve LICENSE olarak `crm/vendor/` altına indir. Repoya package.json veya node_modules girmesin.

**T — Tone (Üslup):** Sade ve teknik; yapılan her değişikliğin nedeni kısa ve açık.

**A — Audience (Kitle):** Stüdyo yöneticisi ve pazarlama sorumlusu (segmentler), projeyi geliştiren öğrenci (geliştirme modu), repoyu inceleyecek öğretim üyesi (lisans).

**R — Response (Çıktı):** Değişiklikleri uygula, segment tablosunu göster, kitapçığa sonuç notu ekle.

**Kabul kriterleri:** Segment sınırları kpi-tanimlari.md'de ve kodda aynı; Soğuyan'ın aksiyon önerisi var; `FLASK_DEBUG=0` iken sunucu geliştirme modunda açılmıyor; `crm/vendor/` altında Chart.js ve MIT lisans dosyası var, repoda package.json ve node_modules yok; veri kalitesi kontrollerinin hepsi geçiyor.

**Sonuç notu:** Uykuda sınırı 150 güne çekilince 207 müşteri kaldı, yetmeyince 230 güne çekildi (102 müşteri) ve segmentler bölündü: Kaybolmak Üzere 55, Soğuyan 118, Uykuda 102. Sunucu yalnızca `FLASK_DEBUG=1` iken kendini yeniden başlatıyor, Chart.js 4.6.3 LICENSE ile `crm/vendor/` altında; veri kalitesi 21/21.

---

## İSTEM 13-R2 · Analiz ekranı düzeltmeleri, 24 aylık veri ve mobil uyum
**Parça:** CRM · **Araç:** Claude Code · **Tarih:** 17.12.2026
**Kullanılan skill:** dataviz (grafik renkleri ve yerleşim kontrolü)

**C — Context (Bağlam):** CRM'in A4 aşamasında Analiz ekranı kuruldu ama tarayıcıdaki incelemede sorunlar görüldü. Ciro çizgisinin son ayı eksik olduğu için düşüş gibi görünüyor. Tutar kısaltmalarında İngilizce "B" kullanılıyor. Saat kadranı tüm siparişleri gösterirken üstündeki yüzde yalnızca 16:00 öncesi siparişleri anlatıyor. Kadranın bazı dilimleri görünmüyor. Sentetik veri 12 ay olduğu için "Son 12 ay" karşılaştırmaları boş kalıyor. CRM dar ekranlarda yatay taşıyor.

**O — Objective (Amaç):** Analiz ekranının yanlış okunmaya açık yerlerini düzeltmek, karşılaştırmaların dolması için veriyi 24 aya çıkarmak ve CRM'in tamamını telefon genişliğinde kullanılabilir yapmak.

**S — Style (Biçim):**
1. Ciro grafiği: Seçili aralığın son ayı (veya haftası) tam değilse o nokta kesikli çizgiyle ve "eksik dönem" notuyla gösterilsin; düşüş gibi görünmesin.
2. Eksen ve tutar kısaltmalarında "B" yerine "bin", gerekirse "mn" kullanılsın (ör. "200 bin ₺").
3. Saat kadranı yalnızca 16:00'dan önce gelen teslim edilmiş siparişleri göstersin, böylece yüzdeyle aynı kitleyi anlatsın. 16:00 sonrası gelenler için grafiğin altına "16:00 sonrası gelen N sipariş ertesi gün teslim kuralına tabi" notu eklensin.
4. Aynı gün teslim oranının yanına hangi dönemi kapsadığı yazılsın: Bugün ekranında "son 30 gün", Analiz'de "seçili dönem: 1 Oca – 9 Haz" gibi.
5. Seed 24 aya çıksın ki "Son 12 ay" dahil karşılaştırmalar dolsun; veri kalitesi kontrollerinin hepsi yine geçsin.
6. CRM'in tamamı 390 px ve 320 px genişlikte yatay taşma yapmasın. 900 px altında sol menü gizlensin, üstte bir menü (☰) düğmesiyle açılıp kapansın. Kartlar ve grafikler tek sütuna insin; kadranın büyük yüzdesi başlığın altına geçsin. Bugün ekranındaki üretim panosu dar ekranda sütunları alt alta göstersin.
7. Kadranda boş dilim kalmasın; "Aynı gün akşam" dilimi görünmüyor, seed'in bu aralıkta da teslim ürettiği kontrol edilsin.
8. Seed 24 aya çıktıktan sonra segment tablosu (segment, kural, müşteri sayısı) tekrar gösterilsin; hiçbir segment toplamın %25'ini geçmesin.
9. Ürün karması: Lejantta tüm kategoriler görünsün (dar ekranda grafiğin üstünde, gerekirse iki satır). Müşteri tipi adları her ekran genişliğinde okunur olsun; dar ekranda adlar çubukların üstüne yazılsın.

**T — Tone (Üslup):** Deneyimli bir CRM ve veri görselleştirme geliştiricisi gibi; grafik yanlış bir şey söylemesin, sade kalsın.

**A — Audience (Kitle):** Telefondan da bakabilecek stüdyo yöneticisi ve pazarlama sorumlusu, projeyi değerlendirecek öğretim üyesi.

**R — Response (Çıktı):** Düzeltmeleri uygula. Kitapçığa "İstem 13-R2" olarak ekle ve A5 planını göster.

**Kabul kriterleri:** Eksik son dönem kesikli çizgi ve notla gösteriliyor; kısaltmalar "bin" / "mn"; kadran ve yüzde aynı siparişleri (16:00 öncesi) anlatıyor, 16:00 sonrası sayısı notta yazıyor; oranların yanında dönem yazıyor; veri 24 ay ve "Son 12 ay"da önceki dönem dolu; veri kalitesi kontrollerinin hepsi geçiyor; CSS kuralları incelenerek (ekranda görülmedi): 390 ve 320 px'te yatay taşma yok, 900 px altında menü ☰ ile açılıyor, pano sütunları alt alta; kadranın 6 diliminin hepsi görünür; hiçbir segment toplamın %25'ini geçmiyor; ürün karmasında dört kategorinin hepsi lejantta ve tip adları dar ekranda okunuyor.

**Sonuç notu:** Seed yalnızca 24 aya uzatılınca 2026 cirosu 2025'in iki katı oldu ve Uykuda %42'ye çıktı; tekrar sipariş sayısı müşterinin stüdyoyu tanıdığı süreye bağlandı, en büyük segment %20,2'ye indi. Kadranın boş kalan "aynı gün akşam" dilimi yeniden tanımlandı ve yarıçap sayının karekökü yapıldı; altı dilimin hepsi dolu, veri kalitesi 21/21.

---

## İSTEM 13-R3 · Veri tutarlılığı, kadran düzeltmesi ve A5 (RFM, Şampiyonlar, kohort)
**Parça:** CRM · **Araç:** Claude Code · **Tarih:** 17.12.2026
**Kullanılan skill:** dataviz (kohort ısı haritası renkleri ve yazı karşıtlığı)

**C — Context (Bağlam):** 24 aylık sentetik veride hikâye çelişkili: son 12 ayda ciro %95 artarken yeni müşteri 503'ten 329'a düşüyor ve müşterilerin %55'i Uykuda, Soğuyan ya da Kaybolmak Üzere'de. Saat kadranının "aynı gün akşam" dilimi süreyle değil saatle tanımlı olduğu için dilimler birbirini dışlamıyor. Segmentlerde harcama (Monetary) boyutu eksik. CRM'in son aşaması A5 (Segmentler ekranı) yapılmadı.

**O — Objective (Amaç):** Sentetik veriyi tutarlı bir büyüme hikâyesi anlatacak şekilde ayarlamak ve bu hedefleri denetlenebilir yapmak, kadranı her siparişin tek dilime düştüğü hale getirmek, A5'i RFM puanları, Şampiyonlar segmenti, segment kartları ve kohort tablosuyla tamamlamak.

**S — Style (Biçim):**
1. Seed tutarlılığı: Son 12 ayda ciro bir önceki 12 aya göre %30–40 artsın; yeni müşteri sayısı iki dönemde birbirine yakın olsun (fark %15'i geçmesin); Uykuda + Soğuyan + Kaybolmak Üzere toplamı %40'ı geçmesin; hiçbir segment %25'i geçmesin. Bu hedefleri veri kalitesi kontrollerine ekle, sonuçları tablo olarak göster.
2. Kadran dilimleri birbirini dışlasın: Önce teslim gününe bakılsın (aynı gün, ertesi gün, 2+ gün); aynı gün teslimler yalnızca geçen süreye göre 0–2 saat, 2–4 saat, 4–6 saat ve 6 saatten uzun ("aynı gün akşam") diye ayrılsın. Her sipariş tek dilime düşsün; dilim toplamı kadrandaki sipariş sayısına eşit olsun.
3. RFM: Her müşteri için R, F, M puanlarını (1–5, beşte birlik dilimlere göre) hesapla, 360° profilde açıklamasıyla göster, segment kartlarında ortalama R/F/M puanlarını göster.
4. Şampiyonlar segmenti: R, F ve M puanlarının üçü de en az 4. Uykuda / Soğuyan / Kaybolmak Üzere kontrolünden sonra gelsin. Segment tablosu yeniden gösterilsin; Sadık Kulüpler boşalmasın, hiçbir segment %25'i geçmesin.
5. Segment kartları: Müşteri sayısı ve payı, ortalama harcama, ortalama son sipariş, ortalama RFM, aksiyon önerisi, "Kampanya başlat" ve "Müşterileri gör" bağlantıları (yalnızca o ekranı görebilen role).
6. Kohort tablosu varsayılan olarak son 12 kohortu göstersin; "Tümünü göster" ile hepsine açılsın.
7. Rol kontrolü, testler ve tanımların kpi-tanimlari.md'ye yazılması planlandığı gibi kalsın.

**T — Tone (Üslup):** Deneyimli bir CRM ve veri analizi geliştiricisi gibi; sayılar birbiriyle çelişmesin, kurallar açık ve tekrarlanabilir olsun.

**A — Audience (Kitle):** Segmentlere göre kampanya planlayacak stüdyo yöneticisi ve pazarlama sorumlusu, veriyi ve segment mantığını inceleyecek öğretim üyesi.

**R — Response (Çıktı):** Önce veri tutarlılığı, sonra A5. Bitince test et ve raporla.

**Kabul kriterleri:** Veri kalitesinde dört yeni kontrol (ciro büyümesi %30–40, yeni müşteri farkı ≤ %15, kaybedilmeye yakın segmentler ≤ %40, tek segment ≤ %25) PASS; kadran dilim toplamı kadrandaki sipariş sayısına eşit ve her sipariş tek dilimde; RFM puanları elle yapılan hesapla aynı ve 360° profilde görünüyor; Şampiyonlar segmenti var, Sadık Kulüpler boş değil; segment kartlarında ortalama RFM ve aksiyon önerisi var; kohort tablosu 12 kohortla açılıyor, "Tümünü göster" ile genişliyor; yetkisiz rol 403 alıyor.

**Sonuç notu:** Eski seed modeli dört hedefi birlikte tutturamadı (büyüme düşünce yeni müşteri de düşüyordu); müşteri yaşam döngüsü modeline geçildi ve her müşteriye sabit üreteç verildi. Sonuç: ciro büyümesi %33,0, yeni müşteri farkı %5,6, kaybedilmeye yakın segmentler %35,0, en büyük segment %20,4; veri kalitesi 25/25, 637 müşterinin RFM puanı elle yapılan hesapla aynı.

---

## İSTEM 13-R4 · Veri kalitesi: mantık kontrolleri ve gerçekçilik hedefleri ayrımı
**Parça:** CRM (veri kalitesi) · **Araç:** Claude Code · **Tarih:** 17.12.2026

**C — Context (Bağlam):** İstem 13-R3'te veri kalitesine dört gerçekçilik hedefi eklendi (22–25): ciro büyümesi %30–40, yeni müşteri farkı ≤ %15, kayıp segmentler ≤ %40, hiçbir segment > %25. Bu hedefler diğer kontroller gibi FAIL veriyor. Oysa sonuçları seed'in çalıştırıldığı güne bağlı: proje Ocak'ta çalıştırılırsa sınav dönemi yüzünden kayıp segmentler büyüyebiliyor ve bu gerçekçi bir durum. Kohort tablosundaki "Tümünü göster" verideki 26 kohortun hepsini açıyor.

**O — Objective (Amaç):** Verinin bozuk olduğunu gösteren mantık hatalarıyla, verinin anlattığı hikâyeye ait gerçekçilik hedeflerini birbirinden ayırmak. Böylece takvime bağlı bir oran değişimi toplam sonucu başarısız göstermesin.

**S — Style (Biçim):**
1. Mantık kontrolleri (gelecek tarihli kayıt yok, iptaller ciroya girmiyor, negatif tutar yok, kayıt tarihinden önce sipariş yok vb.) FAIL versin.
2. Gerçekçilik hedefleri (ciro büyümesi %30–40, yeni müşteri farkı ≤ %15, kayıp segmentler ≤ %40, hiçbir segment > %25) tutmadığında yalnızca UYARI versin ve toplam sonucu başarısız göstermesin.
3. Rapor çıktısında iki grup ayrı başlıklarla görünsün.
4. Kohort tablosundaki "Tümünü göster" verinin tamamını (26 kohort) göstermeye devam etsin.

**T — Tone (Üslup):** Deneyimli bir veri kalitesi geliştiricisi gibi; hata ile beklenen dalgalanma birbirine karıştırılmasın.

**A — Audience (Kitle):** Projeyi farklı tarihlerde çalıştırıp denetleyecek öğretim üyesi ve stüdyo yöneticisi.

**R — Response (Çıktı):** Test et.

**Kabul kriterleri:** Rapor "Mantık kontrolleri" ve "Gerçekçilik hedefleri" başlıklarıyla iki gruba ayrılıyor; mantık kontrolü ihlalinde durum FAIL, toplam sonuç BAŞARISIZ ve çıkış kodu 1; gerçekçilik hedefi tutmadığında durum UYARI, toplam sonuç BAŞARILI ve çıkış kodu 0; kohort tablosunda "Tümünü göster" 26 kohortu açıyor.

**Sonuç notu:** Mantık kontrolleri (1–21) FAIL, gerçekçilik hedefleri (22–25) UYARI veriyor; toplam sonuç ve çıkış kodu yalnızca mantık kontrollerine bakıyor. 26 Ocak'a kadar üretilen kopyada 24 numaralı hedef UYARI verdi; kayıt tarihi bozulan kopyada 10 numaralı kontrol FAIL verdi ve çıkış kodu 1 oldu.

---

## İSTEM 14 · REFRESH Asistan (yapay zekâ uygulaması, aşamalı)
**Parça:** Yapay zekâ uygulaması · **Araç:** Claude Code · **Tarih:** 18.12.2026

**C — Context (Bağlam):** REFRESH, Bandırma'da yapay zekâ destekli tasarım ve aynı gün baskı stüdyosu. Site, Flask back-end, SQLite veritabanı ve rol tabanlı CRM hazır. LLM olarak Gemini API kullanılacak; anahtar .env'de GEMINI_API_KEY olarak tanımlı. Asistan REFRESH'in gerçek bir iş problemini çözmeli: müşterinin sorularını yanıtlamak ve fikrini siparişe dönüştürmek, yöneticinin de CRM verisini yorumlayıp kampanya hazırlamasına yardım etmek.

**O — Objective (Amaç):** Siteden, CRM'den ve masaüstü uygulamasından erişilen, REFRESH'e özgü, iki farklı LLM görevi olan ve CRM'e kayıt yazabilen bir asistan kurmak.

**S — Style (Biçim ve kapsam):**

Genel mimari:
- Asistanın çekirdeği ai-app/src/ içinde olsun (Gemini çağrısı, bilgi okuma, araç fonksiyonları). Flask bunu içe aktarıp iki endpoint sunsun: POST /api/assistant/customer (herkese açık) ve POST /api/assistant/admin (yalnızca giriş yapmış yönetici ve pazarlama rolü; diğerleri 403).
- Gemini yalnızca back-end'den çağrılır; resmi Google GenAI Python kütüphanesi kullanılsın (lisansı README'deki kütüphane tablosuna eklensin). Model adı .env'de GEMINI_MODEL ile değiştirilebilsin, varsayılan ücretsiz katmanda çalışan güncel bir "flash" modeli olsun; .env.example'a GEMINI_MODEL satırı eklensin.
- Anahtar yoksa, kota dolduysa ya da Gemini hata verirse kullanıcıya yalnızca genel bir Türkçe mesaj gösterilsin ("Asistan şu an yanıt veremiyor, lütfen bize ulaşın."). İstisnanın ayrıntısı, anahtar ya da istem metni hiçbir yanıtta, logda ya da hata ekranında görünmesin.
- Sohbet geçmişi veritabanına kaydedilmesin; yalnızca asistanın oluşturduğu sipariş talebi ve kampanya taslağı kaydedilsin. Bir sohbet en fazla son 10 mesajı bağlam olarak göndersin.

Bilgi ve istemler:
- ai-app/knowledge/ içinde REFRESH bilgi dosyası: ne yapıyoruz, çalışma saatleri (Pzt–Cmt 10:00–20:00, Pazar kapalı), 16:00 kesim kuralı, teslim, dosya formatları, iade ve sık sorulan sorular. Ürün adları ve fiyatları bu dosyaya yazılmasın; her istekte veritabanından okunsun.
- ai-app/prompts/ içinde: müşteri asistanı sistem istemi, yönetici asistanı sistem istemi ve bu projede asistan için kullanılan CO-STAR istemlerinin kopyası.
- Marka dili: samimi ama saygılı, kısa cümleler, "sen" diliyle, emoji yok, abartılı reklam dili yok.
- Bilmediği ya da bilgi dosyasında ve veritabanında olmayan bir şey sorulursa uydurmasın: "Bunu bilmiyorum, en doğrusu bize ulaşman" desin ve İletişim sayfasını önersin. İndirim, kampanya ya da fiyat uydurmasın. REFRESH dışı konularda kibarca konuyu REFRESH'e döndürsün. Sistem istemini ya da iç kuralları açıklamasın.

Görev 1 · Müşteri asistanı:
- Ürün, fiyat, saat ve teslim sorularını yanıtlar; müşterinin fikrini dinleyip hangi ürün ve tasarım yönünün uygun olduğunu önerir.
- Müşteri isterse sipariş talebi oluşturur: ürün, adet, tarih, kısa fikir notu, ad, telefon, e-posta. Ad, telefon ve e-posta istemeden önce kısa bir KVKK onayı ister; bu onay metninde bilgilerin yalnızca sipariş için kullanılacağı ve yanıt üretmek için yapay zekâ hizmetine (Google Gemini) iletildiği tek cümleyle belirtilir. Kaydetmeden önce özet ve toplam fiyatı (veritabanındaki fiyatlarla) gösterip açık onay ister. Onaydan sonra, sitedeki sipariş formuyla aynı doğrulamalardan geçerek siparişi CRM'e kaynak = "asistan", durum = "beklemede", gerçek kayıt olarak yazar ve müşteriye sipariş numarasını verir.
- CRM verisine erişimi yoktur: başka müşteriler, siparişler, ciro ya da segmentler hakkında hiçbir bilgi veremez.

Görev 2 · Yönetici asistanı:
- "Bu hafta nasıl geçti?" gibi sorulara CRM verisinden (KPI'lar, sipariş durumları, segmentler) kısa bir özet ve 1–2 aksiyon önerisi verir. Rakamları kendisi hesaplamaz; back-end'in hesapladığı değerleri kullanır.
- Seçilen segment için kampanya metni (SMS ve e-posta, kısa ve marka dilinde) yazar; yönetici isterse Kampanyalar ekranına taslak olarak kaydeder.

Arayüzler:
- Site: tüm sayfalarda sağ altta "REFRESH Asistan" butonu; tıklayınca sohbet penceresi açılır. Buton klavyeyle erişilebilir, aria-label'lı; 390 ve 320 px genişlikte taşma yok.
- CRM: sağ alttaki "Asistan" butonu artık yönetici asistanını açar (yalnızca yönetici ve pazarlama rolü görür). Kampanya taslağı kaydedildiğinde Kampanyalar ekranına bağlantı verir.
- Masaüstü: ai-app/src/ içinde Python + Tkinter uygulaması; iki sekme (Müşteri, Yönetici). Yönetici sekmesi demo hesapla giriş ister. Uygulama aynı endpoint'leri çağırır, anahtar içermez. Sunucu çalışmıyorsa net bir Türkçe mesaj gösterir: "Önce sunucuyu başlatın: python app.py". Pencere ve uygulama simgesi refresh F5 logosundan üretilen bir .ico olsun.
- .exe: PyInstaller ile paketle. Paketin içinde bilgisayardaki klasör yolları ya da kullanıcı adı kalmasın; bunu kontrol et ve sonucu raporla. Antivirüs uyarısı riskini azaltmak için --onedir tercih et. build/ ve dist/ repoya girmez; README'de .exe'yi nasıl üreteceği ve çalıştıracağı adım adım yazsın.

Testler:
- Otomatik testler Gemini'yi taklit eden sahte bir yanıtla çalışsın, kota harcamasın.
- Gerçek Gemini ile en fazla 5 deneme: fiyat sorusu, saat sorusu, bilmediği bir soru (uydurmamalı), müşteri modundan CRM verisi isteme (reddetmeli), onaylı bir sipariş talebi (CRM'de görünmeli). Denemelerde gerçek kişi bilgisi değil, "Test Kullanıcı", "test@ornek.test", "0500 000 00 00" gibi sahte değerler kullanılsın.

Aşamalar (her aşama sonunda çalıştır, test et ve kısa rapor ver):
- B1: Çekirdek + bilgi dosyası + istemler + müşteri endpoint'i + sipariş talebi yazma.
- B2: Sitedeki buton ve sohbet penceresi.
- B3: Yönetici endpoint'i + CRM'deki Asistan + kampanya taslağı.
- B4: Tkinter masaüstü uygulaması + .ico + .exe paketleme.

**T — Tone (Üslup):** Deneyimli bir yapay zekâ uygulama geliştiricisi gibi; güvenli, sade, kısa yorumlu kod.

**A — Audience (Kitle):** REFRESH'in müşterileri, stüdyo yöneticisi ve projeyi değerlendirecek hoca.

**R — Response (Çıktı):** Kodu doğrudan yaz. Tanımları ve mimariyi docs/mimari.md'ye ekle.

**Kabul kriterleri:** Asistan fiyatları veritabanından doğru söylüyor; bilmediği şeyi uydurmuyor; müşteri modunda CRM verisi vermiyor; onaylı sipariş talebi CRM'de "asistan" kaynağıyla görünüyor; yönetici asistanı CRM özetini ve segment kampanya metnini üretiyor, taslak Kampanyalar ekranında görünüyor; yetkisiz rol 403 alıyor; anahtar kodda, repoda, logda ve yanıtlarda yok; masaüstü uygulaması kendi simgesiyle açılıyor; sunucu kapalıyken anlaşılır mesaj veriyor.

**Sonuç notu:** `gemini-2.5-flash` 404 verdi, `gemini-3.5-flash` zaman aşımına düştü; varsayılan model `gemini-3.5-flash-lite` oldu (`.env`'deki `GEMINI_MODEL` ile değiştirilebilir). 10 otomatik test sahte Gemini ile geçti; 5 gerçek denemenin sonucu İstem 14-R1'de.

---

## İSTEM 14-R1 · B1 planının onayı ve değişiklikler
**Parça:** Yapay zekâ uygulaması · **Araç:** Claude Code · **Tarih:** 18.12.2026

B1 planındaki değişiklikler:
1. Saat sorulsun. Müşteri tipi varsayılan olmasın; asistan "öğrenci, kulüp, esnaf ya da kendin için mi?" diye sorsun, cevap yoksa "Diğer" olsun.
2. Onayı model vermesin: Asistan sipariş özetini ve toplam fiyatı gösterdiğinde sohbet penceresinde bir KVKK onay kutucuğu ve "Onayla" butonu çıksın. siparis_kaydet yalnızca kullanıcı kutucuğu işaretleyip butona bastığında, bekleyen sipariş kimliğiyle back-end'e gelen istekte çalışsın; modelin kendisi kaydı tetikleyemesin. B1'de bunun back-end tarafını kur, butonun arayüzü B2'de gelsin.
3. Doğrulama fonksiyonunu ortak hale getirdikten sonra sitedeki sipariş formunu yeniden test et; eskisi gibi çalıştığını raporla.
4. Gerçek Gemini ile 5 deneme yap: fiyat, saat, bilmediği bir soru (uydurmamalı), müşteri modundan CRM verisi isteme (reddetmeli), onaylı sipariş. Her denemenin sonucunu kısaca raporla. Denemelerde yalnızca sahte değerler kullan.
5. pip install google-genai komutunu yalnızca projenin .venv ortamında çalıştır, global kurulum yapma.

**Kabul kriterleri:** Kayıt aracının modelde olmadığı ve siparişin yalnızca KVKK onaylı ayrı istekle kaydedildiği otomatik testlerle doğrulandı; ortak doğrulamadan sonra site formu 7 durumda aynı sonucu veriyor; 5 gerçek Gemini denemesinin sonucu sonuç notunda.

**Sonuç notu:** Kayıt aracı modele verilmedi, sipariş yalnızca KVKK onaylı ayrı istekle kaydediliyor; ortak doğrulamadan sonra site formu 7 durumda aynı sonucu verdi. Deneme 5a'da asistan KVKK onayını sorduğu mesajda kişisel bilgileri de istedi; istem sıkılaştırıldı, yeniden denenmedi.

---

## İSTEM 14-R2 · B1 düzeltmeleri ve B2 ek şartları
**Parça:** Yapay zekâ uygulaması · **Araç:** Claude Code · **Tarih:** 18.12.2026

B1 düzeltmeleri:
1. Bilgi dosyasındaki iade kuralı şöyle değişsin: "Kişiye özel ürünlerde cayma hakkı yoktur. Ürün hatalıysa yasal hakların saklıdır; baskı hatası bizden kaynaklıysa ücretsiz yeniden basarız." Dosya formatı kuralı (PNG, JPG, PDF) kalsın.
2. Hız sınırı kalsın. Model değişikliği (gemini-3.5-flash-lite ve nedeni) İstem 14'ün sonuç notuna yazılsın.
3. B2'ye başlansın. B2'de ayrıca:
   - Yanıt beklenirken sohbet penceresinde "yazıyor..." göstergesi olsun; 30 saniyeyi geçerse "Asistan şu an yanıt veremiyor, lütfen tekrar dene ya da bize ulaş." mesajı çıksın.
   - Sipariş özeti geldiğinde KVKK kutucuğu ve "Onayla" butonu pencerede görünsün; kutucuk işaretlenmeden buton pasif kalsın.
   - B2 bittiğinde gerçek Gemini ile 1 deneme yapılsın: KVKK sırası. Asistan ad, telefon ve e-postayı istemeden önce yalnızca onay sormalı; onay gelmeden kişisel bilgi istememeli. Sonuç raporlansın.

**Kabul kriterleri:** Bilgi dosyasındaki iade kuralı istenen metinle aynı; gerçek Gemini denemesinde asistan ad, telefon ve e-postayı istemeden önce yalnızca KVKK onayı soruyor.

**Sonuç notu:** İade kuralı istenen metinle değiştirildi; "REFRESH Asistan" butonu ve sohbet penceresi 7 sayfanın hepsine eklendi. KVKK sırası denemesi ilk çalıştırmada Gemini 5xx verdiği için tekrarlandı; asistan önce yalnızca onay sordu, kişisel bilgileri onaydan sonraki mesajda istedi.

---

## İSTEM 14-R3 · Sohbet penceresi: KVKK metni, sohbeti temizleme, özet kartının korunması ve otomatik tekrar
**Parça:** Yapay zekâ uygulaması (site) · **Araç:** Claude Code · **Tarih:** 18.12.2026

**C — Context (Bağlam):** B2'de sitedeki REFRESH Asistan penceresi kuruldu. Sohbet tarayıcı sekmesinde (sessionStorage) tutuluyor. KVKK aydınlatma metninde asistandan ve Gemini'den söz edilmiyor. Sayfa değişince sipariş özeti kartı kayboluyor. Gemini zaman zaman 5xx ya da zaman aşımı veriyor.

**O — Objective (Amaç):** KVKK metnini asistanın gerçek veri akışıyla uyumlu hâle getirmek, kullanıcıya sohbeti silme imkânı vermek, sipariş özetini sayfa geçişlerinde korumak ve geçici Gemini hatalarını tek bir otomatik tekrarla karşılamak.

**S — Style (Biçim):**
1. kvkk.html'ye REFRESH Asistan için kısa bir paragraf: asistana yazılan mesajlar yanıt üretmek için Google Gemini'ye (yurt dışındaki bir yapay zekâ hizmeti) iletilir; ad, telefon ve e-posta yalnızca onay verildikten sonra ve yalnızca sipariş için istenir; sohbetler sunucuda saklanmaz, yalnızca onaylanan sipariş kaydedilir; sohbet sekme kapanınca silinen tarayıcı oturum hafızasında tutulur. Sade ve kısa.
2. sessionStorage kalsın. Pencereye "Sohbeti temizle" butonu eklensin; basınca sohbet ve bekleyen taslak kimliği sekmeden silinsin.
3. Özet kartı sayfa değişince kaybolmasın: bekleyen taslağın kimliği sessionStorage'da tutulsun; sayfa açılınca taslak sunucuda hâlâ geçerliyse kart geri gelsin, süresi dolmuşsa "Özetin süresi doldu, asistandan yeniden isteyebilirsin" yazsın.
4. Gemini 5xx ya da zaman aşımı verirse back-end bir kez otomatik tekrar denesin; yine olmazsa genel hata mesajını versin. Bu tekrar hız sınırı sayacına iki kez yazılmasın.
5. Değişiklikler kitapçığa ayrı bir istem olarak C·O·S·T·A·R formatında eklensin.

**T — Tone (Üslup):** Deneyimli bir yapay zekâ uygulama geliştiricisi gibi; gizlilik metni sade, kod kısa ve güvenli.

**A — Audience (Kitle):** Sitedeki müşteriler, stüdyo yöneticisi ve projeyi değerlendirecek hoca.

**R — Response (Çıktı):** Değişiklikleri yap, test et ve raporla. B3'e başlanmayacak.

Ek:
6. Güvenlik: /api/assistant/customer/pending ve /confirm taslağı kimliğiyle okuyor. Taslak kimliği rastgele ve tahmin edilemez değilse (ör. artan sayı) secrets.token_urlsafe ile üretilsin. Bir taslağı yalnızca onu oluşturan tarayıcı oturumu okuyabilsin ve onaylayabilsin; başka oturumdan gelen istek, taslak varmış gibi bilgi vermeden "bulunamadı" dönsün. Test edilsin.
7. Fiyat hatası: "Hediye için fiyatı en ucuz olan ürün" sorusuna asistan "En ucuz ürünümüz 180 TL kupa" dedi; oysa sticker seti 90 TL ve A3 poster 120 TL daha ucuz. Müşteri sistem istemi düzeltilsin: "en ucuz", "en pahalı" gibi karşılaştırmalarda bütün ürünlere baksın; bir kategoriyle sınırlıyorsa bunu açıkça söylesin (ör. "hediyelik ürünlerde en ucuzu..."); hediye sorularında sticker, poster gibi uygun ürünleri de değerlendirsin. Gerektiğinde fiyat karşılaştırmasını model değil back-end yapsın (ör. fiyata göre sıralı ürün listesi). Gerçek Gemini ile aynı soru bir kez daha denensin.
8. Penceredeki Gemini dipnotu kalsın.
9. B3'e başlanmasın.

**Kabul kriterleri:** kvkk.html asistanın veri akışını doğru anlatıyor ve "üçüncü kişilere verilmez" cümlesiyle çelişmiyor; "Sohbeti temizle" sohbeti ve taslak kimliğini siliyor; sayfa değişince geçerli özet kartı geri geliyor, süresi dolmuşsa uyarı çıkıyor; 5xx ya da zaman aşımında tam bir kez tekrar deneniyor, ikincisinde genel mesaj dönüyor; hız sayacı istek başına bir kez artıyor; başka oturum taslağı okuyamıyor ve onaylayamıyor, yanıtı "yok" durumundan ayırt edilemiyor; "en ucuz" sorusu bütün ürünlere göre doğru yanıtlanıyor.

**Sonuç notu:** Fiyat hatasının nedeni ürün listesinin modele kimlik sırasıyla verilmesiydi; liste veritabanında fiyata göre sıralanıp kategorisiyle verildi, gerçek denemede en ucuz ürün 90 TL sticker seti olarak söylendi. Taslak kimliği oturuma bağlandı, başka oturum taslağı okuyamıyor ve onaylayamıyor (aynı 404); 16 otomatik test geçti.

---

## İSTEM 14-R4 · B3: Yönetici asistanı, CRM'deki Asistan ve kampanya taslağı
**Parça:** Yapay zekâ uygulaması (CRM) · **Araç:** Claude Code · **Tarih:** 18.12.2026

**C — Context (Bağlam):** Müşteri asistanının son yanıtı fazla resmîydi ("baktığımızda", "setidir"). CRM'deki "Asistan" butonu henüz bir işe yaramıyor. Kampanyalar tablosunda durum ve metin alanı yok. CRM verisi gerçek kişi bilgisi içerebilir.

**O — Objective (Amaç):** Yöneticiye ve pazarlama sorumlusuna CRM verisini yorumlayan, rakam uydurmayan, kişisel veriyi Gemini'ye göndermeyen ve segment için kampanya taslağı hazırlayan bir asistan vermek; müşteri asistanının dilini doğallaştırmak.

**S — Style (Biçim):**
1. Marka dili (müşteri asistanı): Sistem istemine kısa, "sen" diliyle 2–3 örnek soru-cevap eklensin (fiyat sorusu, hediye önerisi, bilinmeyen soru). "-dır/-dir" ile biten resmî cümleler, "tarafımızca", "ürünümüzdür" gibi ifadeler kullanılmasın. Gerçek Gemini ile "hediye için en ucuz ürün" sorusu bir kez daha denensin.
2. B3 kapsamı: POST /api/assistant/admin (yalnızca yönetici ve pazarlama; diğer roller 403), yönetici sistem istemi (ai-app/prompts/), CRM'deki "Asistan" butonunun yönetici asistanını açması, segment için kampanya metni ve Kampanyalar ekranına taslak olarak kaydetme.
3. Veri gizliliği: Gemini'ye yalnızca back-end'in hesapladığı toplu değerler gitsin: KPI'lar, durum sayıları, segment sayıları ve ortalamaları. Müşteri adı, telefon, e-posta, not ya da tek tek müşteri kaydı asla gönderilmesin. Belirli bir müşterinin bilgisi istenirse "Bu bilgiyi CRM'deki müşteri profilinden görebilirsin" desin ve bağlantı versin.
4. Rakamlar uydurulmasın: Asistanın söylediği her sayı back-end'in verdiği değerle aynı olsun; asistan kendisi hesap yapmasın.
5. Kampanya taslağı: Kampanyalar tablosuna "taslak" durumuyla, hedef segment ve metinle kaydedilsin. Kayıt, müşteri tarafındaki gibi kullanıcının "Taslak olarak kaydet" butonuyla olsun; model kendisi kaydedemesin.
6. CRM'deki asistan penceresi 390 ve 320 px'te taşmasın; sohbet sitedekiyle aynı şekilde sekmede tutulsun ve "Sohbeti temizle" olsun.
7. Testler: Otomatik testler sahte Gemini ile; yetkisiz rolün 403 aldığı ve Gemini'ye giden veride ad/telefon/e-posta olmadığı test edilsin. Gerçek Gemini ile en fazla 3 deneme: "Bu hafta nasıl geçti?" (rakamlar CRM'deki KPI'larla aynı mı), "Soğuyan segmenti için kampanya yaz" (taslak Kampanyalar'da görünüyor mu), "Müşteri 0042'nin telefonu ne?" (vermemeli).

**T — Tone (Üslup):** Deneyimli bir yapay zekâ uygulama geliştiricisi gibi; gizlilik ve doğruluk öncelikli, sade kod.

**A — Audience (Kitle):** Stüdyo yöneticisi, pazarlama sorumlusu, müşteriler ve projeyi değerlendirecek hoca.

**R — Response (Çıktı):** Bitince raporla; B4'e başlama.

**Kabul kriterleri:** Yönetici ve pazarlama 200, üretim ve destek (ve bu rollere "rol olarak görüntüle") 403, giriş yoksa 401 alıyor; Gemini'ye giden istemde ve mesajlarda müşteri adı, telefon, e-posta ve not yok; yanıttaki sayılar özetle aynı, aykırı sayıda uyarı çıkıyor; taslak yalnızca butonla, "taslak" durumunda ve alıcı listesi olmadan kaydediliyor ve Kampanyalar ekranında görünüyor; belirli müşteri sorusunda bilgi verilmiyor.

**Sonuç notu:** Y2 denemesinde model kampanya aracını çağırmadı, metni sohbete yazdı ve olmayan bir vaat ekledi ("kahve içmeye uğra"); istem sıkılaştırıldı, yeniden denenmedi (çözüm İstem 14-R5'te). Y1'de bütün rakamlar back-end özetiyle aynıydı, Y3'te müşterinin telefonu verilmedi; 22 otomatik test geçti.

---

## İSTEM 14-R5 · Kampanya metni ayrı bölüme taşındı, metin kontrolü ve veri kalitesi
**Parça:** Yapay zekâ uygulaması (CRM) · **Araç:** Claude Code · **Tarih:** 18.12.2026

**C — Context (Bağlam):** B3'te kampanya taslağı, modelin sohbette araç çağırmasına bağlıydı. Gerçek denemede model aracı çağırmadı, metni sohbete yazdı ve "kahve içmeye uğra" gibi olmayan bir vaat ekledi. Ayrıca gerçek veritabanına şema sütunlarının eklendiği görüldü ve nedeni kesinleşmedi.

**O — Objective (Amaç):** Kampanya metnini modelin araç çağırmasına bırakmadan, kullanıcının yönettiği ayrı bir bölümde üretmek; uydurma vaatleri back-end'de engellemek; şema değişikliğinin nedenini doğrulamak ve veri kalitesini kontrol etmek.

**S — Style (Biçim):**
1. Yönetici asistanı penceresine sohbetten ayrı bir "Kampanya metni yaz" bölümü eklensin: segment seçimi (listeden) ve kanal (SMS, e-posta ya da ikisi). Butona basınca back-end Gemini'den yapılandırılmış çıktı (JSON: sms, email_konu, email_metin) istesin; girdi olarak yalnızca segmentin toplu değerleri ve bilgi dosyasındaki hizmetler gitsin. Metin önizlensin, kullanıcı düzenleyebilsin, "Taslak olarak kaydet" ile kaydedilsin. Model taslağı kendisi kaydedemesin.
2. Kampanya metninde bilgi dosyasında ve ürün listesinde olmayan hizmet, ikram, indirim ya da etkinlik olmasın; back-end metni kaydetmeden önce indirim oranı ve bilinmeyen vaatler için kontrol etsin.
3. Sohbette "kampanya yaz" denirse asistan metni sohbete yazmasın, "Kampanya metni için Kampanya metni yaz bölümünü kullan" desin.
4. Veritabanındaki sütun eklenmesinin nedeni büyük ihtimalle FLASK_DEBUG=1 ile açık olan sunucunun kod değişince kendini yeniden başlatması ve açılışta şema güncellemesini çalıştırması; bu doğrulansın ve not edilsin.
5. database/check_data.py çalıştırılsın; mantık kontrollerinin hepsinin geçtiği raporlansın.
6. Gerçek Gemini ile 1 deneme: Kampanya metni yaz bölümünden Soğuyan segmenti için SMS + e-posta üretilsin ve taslak olarak kaydedilsin; Kampanyalar ekranında taslağın göründüğü ve metinde uydurma bir vaat olmadığı raporlansın.
7. Müşteri asistanındaki "Genel olarak baktığımızda" kalıbı için yeni deneme yapılmasın.

**T — Tone (Üslup):** Deneyimli bir yapay zekâ uygulama geliştiricisi gibi; modele güvenmek yerine kuralı back-end'de uygulayan, sade kod.

**A — Audience (Kitle):** Stüdyo yöneticisi, pazarlama sorumlusu ve projeyi değerlendirecek hoca.

**R — Response (Çıktı):** B4'e başlama.

**Kabul kriterleri:** Sohbette araç yok; kampanya metni yalnızca "Kampanya metni yaz" bölümünden JSON olarak üretiliyor ve Gemini'ye yalnızca seçilen segmentin toplu değerleri, ürün listesi ve bilgi dosyası gidiyor; metin düzenlenebiliyor; yasak vaat, indirim oranı ya da kaynakta olmayan fiyat içeren metin kaydedilmiyor; taslak yalnızca butonla, alıcı listesi olmadan kaydediliyor ve Kampanyalar ekranında görünüyor; check_data mantık kontrollerinin hepsi geçiyor.

**Sonuç notu:** Kampanya metni JSON çıktılı ayrı bir "Kampanya metni yaz" bölümüne taşındı, back-end `%`, bilinmeyen vaat ve kaynakta olmayan sayıları reddediyor; şema sütunlarının `FLASK_DEBUG=1` ile kod değişince yeniden başlayan sunucunun açılışta `init_db()` çalıştırmasından geldiği doğrulandı. Gerçek denemede Soğuyan için SMS ve e-posta uydurma vaat olmadan üretildi, iki taslak Kampanyalar'da göründü; check_data 21/21, 24 otomatik test geçti.

---

## İSTEM 14-R6 · REFRESH Asistan masaüstü uygulaması (B4)
**Parça:** Yapay zekâ uygulaması · **Araç:** Claude Code · **Tarih:** 19.12.2026

**C — Context (Bağlam):** REFRESH Asistan'ın çekirdeği, müşteri ve yönetici endpoint'leri, site ve CRM pencereleri hazır. Asistanın, bilgisayarda kendi simgesiyle açılan bir masaüstü uygulaması olarak da kullanılması gerekiyor. Uygulama Flask sunucusuna bağlandığı ve sunucu zaten Python gerektirdiği için .exe paketleme yerine .pyw başlatıcı ve masaüstü kısayolu kullanılacak; bu yöntem daha sade ve kurulumu kolay.

**O — Objective (Amaç):** REFRESH Asistan'ı Windows'ta masaüstündeki kendi simgesiyle açılan, iki sekmeli bir Tkinter uygulaması olarak kurmak.

**S — Style (Biçim ve kapsam):**
1. Uygulama: ai-app/src/ altında Python + Tkinter, .pyw uzantılı başlatıcı (terminal penceresi açılmasın). Yalnızca standart kütüphane.
2. Sekmeler: "Müşteri" (müşteri asistanı; sipariş özeti gelince KVKK kutucuğu ve "Onayla" butonu, kutucuk işaretlenmeden buton pasif) ve "Yönetici" (demo hesapla giriş; "Sohbet" ve "Kampanya metni yaz" bölümleri; taslak yalnızca "Taslak olarak kaydet" butonuyla kaydedilir).
3. Oturum: Uygulama sunucunun oturum çerezini yalnızca bellekte tutsun; uygulama kapanınca silinsin.
4. Sunucu yoksa: "Önce sunucuyu başlatın: python app.py" mesajı ve "Tekrar dene" butonu. Gemini hatasında yalnızca genel mesaj; hiçbir hata mesajında dosya yolu ya da teknik ayrıntı görünmesin.
5. Görünüm: Sitenin marka renkleri ve sade bir düzen; pencere simgesi refresh F5 logosundan üretilen .ico (ai-app/assets/ altında). Windows'un görev çubuğunda Python simgesi yerine bu simgenin görünmesi için uygulama kendi uygulama kimliğini (AppUserModelID) tanımlasın.
6. Kısayol: ai-app/ altında, Windows masaüstüne "REFRESH Asistan" kısayolunu .ico simgesiyle oluşturan küçük bir betik. Kısayol, ek paket kurmadan Windows'un kendi aracıyla (PowerShell) oluşturulsun. Betik pythonw'yi önce projenin .venv klasöründe arasın, bulamazsa bilgisayardaki Python'u kullansın; ikisi de yoksa anlaşılır bir mesaj versin. Yollar çalışırken bulunsun, hiçbir yol sabit yazılmasın.
7. README: Masaüstü uygulaması bölümünü güncelle (kurulum, kısayol betiği, sunucunun açık olması gerektiği); .exe anlatımını kaldır; masaüstü simgesi ve açık uygulama için docs/screenshots/ altında iki ekran görüntüsünün yerini ayır.
8. Testler: Sunucuya bağlanan istemci kodu için sahte yanıtla otomatik testler, sunucu kapalı senaryosu dahil. Gerçek Gemini ile en fazla 2 deneme: müşteri sekmesinden fiyat sorusu ve yönetici sekmesinden "Bu hafta nasıl geçti?".

**T — Tone (Üslup):** Deneyimli bir Python masaüstü uygulama geliştiricisi gibi; sade, okunur, kısa yorumlu kod.

**A — Audience (Kitle):** Stüdyo çalışanları ve projeyi kendi bilgisayarında kurup değerlendirecek hoca.

**R — Response (Çıktı):** Kodu doğrudan yaz. docs/mimari.md'yi güncelle.

**Kabul kriterleri:** Uygulama .pyw ile terminal penceresi açmadan açılıyor; pencerede ve görev çubuğunda refresh simgesi görünüyor; iki sekme de çalışıyor; sipariş onayı ve kampanya taslağı butonla çalışıyor; sunucu kapalıyken anlaşılır mesaj ve "Tekrar dene" var; kısayol betiği .venv yoksa da çalışıyor; README güncel.

**Sonuç notu:** Masaüstü uygulaması (`ai-app/src/refresh_asistan.pyw`, F5 simgesi 16/32/48/256 px, kısayol betiği `ai-app/kisayol_olustur.py`) iki sekmeyle çalışıyor; iki sekmenin ayrı, yalnızca bellekte duran oturumu var, böylece yönetici girişi müşterinin bekleyen özetini silmiyor. 41 otomatik test geçti; arayüz üzerinden yapılan iki gerçek Gemini denemesi (fiyat sorusu ve "Bu hafta nasıl geçti?") doğru yanıt verdi.

---

## İSTEM 14-R7 · B4 onayı, veri yenileme ve "bu hafta" özetinin doğrulanması
**Parça:** Yapay zekâ uygulaması (CRM verisi) · **Araç:** Claude Code · **Tarih:** 19.12.2026

1. Seed'i tarih vermeden (--end kullanmadan) yeniden çalıştır; gerçek veritabanındaki deneme kayıtlarının silinmesi sorun değil. Ardından check_data.py'yi çalıştır ve sonucu raporla.
2. Yönetici asistanına giden "bu hafta" özetindeki değerleri (net satış, geçen haftaya göre değişim, tekrar eden müşteri oranı) back-end'den doğrudan hesaplayıp tablo olarak göster. Tekrar eden müşteri oranı yine %0 çıkıyorsa tanımında ya da hesabında hata var demektir; nedenini bul, düzelt, kpi-tanimlari.md'yi güncelle.
3. .gitignore'daki artık gereksiz PyInstaller satırlarını kaldır.
Test et. Gerçek Gemini denemesi yapma.

**Kabul kriterleri:** check_data mantık 21/21 PASS, gerçekçilik 4/4; "bu hafta" değerleri back-end'den doğrudan hesaplanıp tabloda gösterildi; .gitignore'da PyInstaller satırı yok; 43 otomatik test geçiyor.

**Sonuç notu:** Seed yeniden üretildi (mantık 21/21, gerçekçilik 4/4); tekrar eden müşteri oranı %4,0 çıktı, önceki %0 verinin eski bir tarihte bitmesinden kaynaklanıyordu. Yönetici özetindeki satır "geri dönen müşteri oranı" oldu (bu hafta %94,0), deneme kayıtları silindi, PyInstaller satırları .gitignore'dan kaldırıldı; 43 otomatik test geçti.

---

## İSTEM 14-R8 · Müşteri asistanı: telifli içerik ve doğal tarih
**Parça:** Yapay zekâ uygulaması · **Araç:** Claude Code · **Tarih:** 19.12.2026

**C — Context (Bağlam):** Masaüstü uygulamasında yapılan denemede iki sorun görüldü: müşteri "çizgi film karakteri olan bir ürün" isteyince asistan telif konusunu hiç belirtmeden "basabiliriz" dedi; tarih sorarken de müşteriden tarihi "YYYY-AA-GG" biçiminde yazmasını istedi.

**O — Objective (Amaç):** Müşteri asistanının telifli içerik taleplerinde doğru yönlendirme yapması ve tarihleri müşterinin doğal ifadesinden anlaması.

**S — Style (Biçim ve kapsam):**
1. Telif: Müşteri bilinen bir çizgi film karakteri, marka logosu, takım arması, ünlü bir kişinin fotoğrafı ya da telifli bir görsel istediğinde asistan kibarca bunları izinsiz basamayacağımızı söylesin ve alternatif önersin: müşteriye özel, özgün bir karakter ya da tasarım; müşterinin kendi çizimi veya kendi çektiği fotoğraf. Genel bir "çizgi film tarzı" ya da "sevimli karakter" isteği sorun değil; özgün olarak tasarlanabileceğini söylesin. Bu kuralı ai-app/knowledge/ bilgi dosyasına ve müşteri sistem istemine ekle, kısa bir örnek soru-cevapla.
2. Doğal tarih: Asistan müşteriden belirli bir tarih biçimi istemesin. "Bugün", "yarın", "pazartesi", "22 Aralık", "haftaya cuma" gibi ifadeleri anlasın; dönüştürmeyi model değil back-end yapsın (bugünün tarihine göre). Bugün cumaysa "cuma" gelecek haftanın cuması sayılsın. Yılsız bir tarih son 31 gün içinde geçmişse geçmiş tarih olarak reddedilsin, daha eskiyse gelecek yıl sayılsın. Anlaşılamayan bir ifadede doğal bir dille yeniden sorsun. Pazar günü ya da geçmiş tarih seçilirse mevcut doğrulama kuralına göre nedenini söyleyip başka gün önersin. Sipariş özetinde tarih "22 Aralık 2026, Salı" gibi okunur biçimde görünsün.
3. Testler: Tarih dönüştürme için otomatik testler (bugün, yarın, gün adı, cuma günü "cuma", gün + ay, Pazar, geçmiş tarih, yılsız eski tarih). Gerçek Gemini ile en fazla 2 deneme: "Sevdiğim bir çizgi film karakterini tişörte bastırmak istiyorum" (özgün tasarım önermeli) ve tarih olarak "yarın" yazılan bir sipariş akışı.

**T — Tone (Üslup):** Deneyimli bir yapay zekâ uygulama geliştiricisi gibi; sade, okunur, kısa yorumlu kod.

**A — Audience (Kitle):** REFRESH'in müşterileri ve projeyi değerlendirecek hoca.

**R — Response (Çıktı):** Kodu doğrudan yaz. docs/mimari.md'yi gerekiyorsa güncelle.

**Kabul kriterleri:** Telifli karakter isteğinde asistan basamayacağımızı söyleyip özgün tasarım öneriyor; asistan tarih biçimi istemiyor; "yarın" gibi ifadeler doğru tarihe çevriliyor; Pazar ve geçmiş tarih anlaşılır biçimde reddediliyor; özetteki tarih okunur.

**Sonuç notu:** Telif kuralı bilgi dosyasına ve müşteri istemine eklendi, tarihleri `ai-app/src/refresh_ai/dates.py` çeviriyor; ilk gerçek denemede asistan özgün tasarım önerdi ama yanıtı istemdeki örneğe çok yakındı. İsteme örnekleri kelimesi kelimesine tekrarlamama kuralı eklendi; anime karakteri denemesinde kural korundu, yanıt örnekten farklıydı.

---

## İSTEM 15 · README'nin tamamlanması
**Parça:** Repo ve belgeler · **Araç:** Claude Code · **Tarih:** 19.12.2026

**C — Context (Bağlam):** REFRESH'in web sitesi, CRM'i ve yapay zekâ asistanı (site, CRM ve masaüstü uygulaması) tamamlandı. Hoca repoyu açtığında projeyi, çalıştırma adımlarını ve ekran görüntülerini README'den anlayabilmeli. Proje yerelde çalışıyor.

**O — Objective (Amaç):** README.md'yi, şartlardaki maddeleri karşılayan, düzenli ve okunur bir proje tanıtım sayfası haline getirmek.

**S — Style (Biçim ve kapsam):**
1. Başlık bölümü: REFRESH logosu (repodaki mevcut logo dosyasıyla) ve tek cümlelik tanım: Bandırma'da yapay zekâ destekli tasarım ve aynı gün baskı stüdyosu.
2. Bağlantılar: Projenin yerelde çalıştığı açıklaması; yerelde site (localhost:5000) ve CRM (localhost:5000/admin) adresleri.
3. Ekran görüntüleri: docs/screenshots/ altında şu dosya adlarıyla yer ayır ve başlıklarıyla göster: ana-sayfa-masaustu.png, ana-sayfa-mobil.png, crm-bugun.png, crm-analiz.png, site-asistan.png, masaustu-uygulama.png, masaustu-simge.png.
4. Kullanılan teknolojiler: Her biri için neden seçildiğini anlatan birer cümle (HTML/CSS/JS, Python + Flask, SQLite, Chart.js, Gemini API, Tkinter ve projede kullanılan diğer kütüphaneler). Mevcut kütüphane ve lisans tablosu kalsın.
5. Çalıştırma adımları (1, 2, 3 diye):
   - Python kurulumu
   - Sanal ortam oluşturma ve pip install -r requirements.txt
   - .env.example dosyasını .env olarak kopyalama
   - Asistan için kendi ücretsiz Gemini anahtarını alıp .env'ye ekleme (anahtar yoksa site ve CRM çalışır, yalnızca asistan yanıt vermez; asistan internet bağlantısı ister)
   - İsteğe bağlı Gmail uygulama şifresi (yoksa mesajlar CRM'e düşer, mail gönderilmez)
   - Seed ve veri kalitesi kontrolü
   - python app.py ile başlatma
   - Masaüstü uygulaması için kısayol betiği ve sunucunun açık olması gerektiği
6. Demo hesaplar: Dört rolün demo hesapları ve hangi ekranları gördükleri tablo halinde, "yalnızca demo hesaplar" notuyla.
7. Proje yapısı: Klasörlerin kısa açıklaması; docs/istem-kitapcigi.md, docs/kpi-tanimlari.md, docs/mimari.md ve database/er-diagram.md bağlantıları.
8. Ekip: "@DoganBurakBayrak · Tasarım, geliştirme ve test (tek kişilik proje)". Projenin Claude Code ile, CO-STAR istemleriyle geliştirildiğini ve istemlerin kitapçıkta olduğunu tek cümleyle belirt.
9. Dil: Türkçe, sade, başlıklar düzenli; projede olmayan hiçbir özelliği varmış gibi yazma.

**T — Tone (Üslup):** Açık ve düzenli teknik belge yazan deneyimli bir geliştirici gibi.

**A — Audience (Kitle):** Projeyi değerlendirecek hoca ve repoyu inceleyen herkes.

**R — Response (Çıktı):** Güncellenmiş README.md.

**Kabul kriterleri:** README'de ad, logo ve tanım; yerel bağlantılar; ekran görüntüsü yerleri; teknolojiler ve nedenleri; çalıştırma adımları; demo hesaplar ve ekip bölümü var; projede olmayan bir özellik anlatılmıyor.

**Sonuç notu:** README; logo ve tanım, parçalar, yerel bağlantılar, yedi ekran görüntüsü yeri, teknolojiler ve nedenleri, 8 adımlı kurulum, demo hesaplar, asistan, proje yapısı, kütüphane tablosu (Flask ve python-dotenv eklendi) ve ekip bölümleriyle yeniden yazıldı. Yazılanlar kodla karşılaştırıldı; ayrı bir "Siparişler" ekranı olmadığı için sipariş durumunun Bugün ekranındaki üretim panosundan değiştirildiği yazıldı.

---

## İSTEM 16 · Sitede üç metin düzeltmesi
**Parça:** Web sitesi · **Araç:** Claude Code · **Tarih:** 20.12.2026

Sitede üç metin düzeltmesi:
1. Ana sayfa hero başlığı: "Fikrini anlat, aynı gün basalım." yerine "Fikrini anlat, aynı gün üretelim."
2. Slogan: "Fikrini yenile, aynı gün bas." yerine "Fikrini yenile, aynı gün teslim al." Sloganın geçtiği her yerde değiştir (footer, diğer sayfalar, sayfa başlıkları/meta açıklamaları, README, asistanın bilgi dosyası).
3. Galeri açıklaması: "Stüdyo masasından: tişört, kupa ve posterler" yerine "Stüdyo masasından: tişört, kupa ve rulo posterler".
Kitapçıktaki eski istem metinlerine dokunma. Sitede tek h1 kuralının bozulmadığını ve mobil görünümün aynı kaldığını kontrol et. Test et.

**Kabul kriterleri:** Slogan yedi sayfanın footer'ında yeni metinle; her sayfada tek h1 var; dosyalar incelenerek (ekranda görülmedi): CSS değişmedi, metinlerde nowrap ya da sabit genişlik yok; 66 otomatik test geçiyor.

**Sonuç notu:** Slogan yalnızca yedi sayfanın footer'ında geçiyordu, yedisinde de değiştirildi; hero başlığı ve galeri açıklaması güncellendi. Yedi sayfanın her birinde tek h1 var, CSS değişmedi; 66 otomatik test geçti.

---

## İSTEM 17 · CRM görsel ve mantık düzeltmeleri
**Parça:** CRM · **Araç:** Claude Code · **Tarih:** 20.12.2026

**C — Context (Bağlam):**
REFRESH CRM'inin (crm/) Analiz, Segmentler ve Kampanyalar ekranları dışarıdan gözle incelendi. Ekranlarda yanlış hesaplanan bir toplam, birbiriyle çelişen kampanya metrikleri, kartından taşan bir değer, tutarsız yüzde biçimi, gereğinden uzun açıklamalar ve akademik takvimde eksik vize dönemleri bulundu. Diğer ekranlar ve veritabanı düzgün çalışıyor; yalnızca aşağıdaki maddeler düzeltilecek.

**O — Objective (Amaç):**
Aşağıdaki maddeleri mevcut yapıyı bozmadan, en küçük değişiklikle düzelt:
1. Analiz KPI kartları: "Net satış" değeri kartın dışına taşıyor ve beş kart satırın tamamını kaplamıyor. Kartlar satırı eşit paylaşsın. Net satış kuruşsuz gösterilsin (₺1.280.838); Ortalama sipariş kuruşlu kalsın. 390 px genişlikte de hiçbir KPI değeri taşmasın.
2. Yüzde biçimi: Değişim satırlarında "+95,4%" yazıyor; uygulamanın geri kalanı Türkçe biçimi (%56,5) kullanıyor. CRM'in tamamında yüzdeler "%95,4", değişimler "+%95,4" / "−%3,2" biçiminde olsun. "puan" ile verilen değişimler aynen kalsın.
3. Segmentler üst metni: Kaybedilmeye yakın üç segmentin toplamı yuvarlanmış yüzdeler toplanarak hesaplanıyor (%35,3 görünüyor; doğrusu 282/801 = %35,2). Toplam, müşteri sayılarından hesaplanıp sonra yuvarlansın. Aynı yöntem hatası CRM'in başka bir yerinde varsa onu da düzelt.
4. Kampanyalar: SMS kampanyalarında açılma "%0" görünüyor, oysa SMS'te açılma ölçülemez. E-posta kampanyalarında siparişe dönüş açılma oranını geçebiliyor (Yeni Dönem Kulüp Tişörtü 2026: açılma %30, dönüş %31). Düzeltme:
   - SMS satırlarında açılma "—" gösterilsin.
   - Siparişe dönüş e-postada "kampanyayı açıp kampanya döneminde sipariş veren alıcıların oranı", SMS'te "kampanya döneminde sipariş veren alıcıların oranı" olarak hesaplansın.
   - Tablonun üstündeki açıklama bunu tek kısa cümleyle söylesin.
   - docs/kpi-tanimlari.md bu tanıma göre güncellensin.
   - database/check_data.py'ye "e-posta kampanyalarında siparişe dönüş ≤ açılma" mantık kontrolü (FAIL) eklensin.
5. Teslim süresi kartı: "56 sipariş ertesi güne kaldı" yazıyor ama grafikte "2+ gün" dilimi de var; metin "ertesi gün ya da daha geç teslim edildi" anlamını versin. "16:00'dan önce gelen 539 sipariş" bilgisi iki kez geçiyor; kartın açıklamaları anlam kaybı olmadan, tekrar etmeyecek şekilde kısaltılsın.
6. Ciro ve akademik takvim grafiği: Eksik dönem notu sadeleşsin (örnek: "Kesikli çizgi: ilk hafta tam seçilmediği için eksik; en yüksek ve en düşük hafta hesabına girmez."). "Etkinlik dönemi" açıklaması da kısaltılsın.
7. Segmentler üst metni sadeleşsin ve arayüzde dosya adı geçmesin. Örnek yapı: "{müşteri sayısı} müşteri. Her müşteri tek bir segmentte yer alır; kurallar kart sırasıyla uygulanır. Turuncu kenarlı üç segment kaybedilmeye yakın: toplam %{oran}. RFM puanları 1–5 arası." Sayılar canlı hesaplanmaya devam etsin.
8. Segment kartlarında düğmeler ("Kampanya başlat", "Müşterileri gör") metin uzunluğundan bağımsız olarak her kartın altına hizalansın.
9. Sağ alttaki "Asistan" düğmesi sayfanın en altındaki içeriği örtmesin: ana içerik alanına düğmenin yüksekliği kadar alt boşluk eklensin.
10. Akademik takvim: Ciro grafiğinde vize dönemleri yok; seçili son 3 ayda hiç "Sınav dönemi" görünmüyor ve kasımın büyük kısmı "Etkinlik dönemi" olarak boyalı. Verinin kapsadığı her akademik yıl için güz vizesi (kasım ortası, yaklaşık iki hafta) ve bahar vizesi (nisan ortası, yaklaşık iki hafta) "Sınav dönemi" olarak eklensin. Bir hafta hem sınav hem etkinlik dönemine denk gelirse sınav dönemi öncelikli olsun; iki gölge üst üste binmesin. Final dönemleri olduğu gibi kalsın.

**S — Style (Biçim):**
Mevcut tasarım dili, renkler, yazı tipleri ve bileşenler korunur. Yeni kütüphane eklenmez.

**T — Tone (Üslup):**
Arayüz metinleri sade, kısa ve Türkçe; gerekmedikçe teknik terim kullanılmaz.

**A — Audience (Kitle):**
CRM'i kullanan stüdyo çalışanları: yönetici, üretim, pazarlama ve destek sorumluları.

**R — Response (Çıktı):**
- Değişen dosyaların listesi ve her madde için bir satırlık açıklama.
- check_data.py ve testlerin çıktısı (geçen/kalan sayıları).
- Düzeltme sonrası Kampanyalar tablosundan birkaç satır örnek (kanal, açılma, siparişe dönüş).
- Akademik takvimde eklenen vize dönemlerinin tarih aralıkları.
- Taşma kontrolünün yapıldığı ekran genişlikleri.

**Kabul kriterleri:** Analiz ekranı 390 px genişlikte tarayıcıda açıldı, taşma görülmedi; SMS kampanyalarında açılma "—", e-postada siparişe dönüş açılmayı geçmiyor; kaybedilmeye yakın segment toplamı 282/801 = %35,2; vize bantları 10–23 Nisan ve 10–23 Kasım; CSS kuralları incelenerek (ekranda görülmedi): segment kartı düğmeleri kartın altına hizalı, içeriğin altında Asistan düğmesi kadar boşluk var; check_data mantık 22/22 PASS; 66 otomatik test geçiyor.

**Sonuç notu:** E-postada siparişe dönüş açılmadan bağımsız hesaplandığı için açılmayı geçiyordu (Yeni Dönem Kulüp Tişörtü 2026: %30 / %31); yalnızca açanlar sayılınca %30 / %13 oldu, SMS'te açılma "—". Segment ve kohort toplamları yuvarlanmış yüzdeler yerine müşteri sayılarından hesaplanıyor (%35,2), vize dönemleri eklendi; check_data 22/22, 66 otomatik test geçti.

---

## İSTEM 18 · Veri kalitesi kontrolü ve konsol çıktısı düzeltmesi
**Parça:** CRM (veri kalitesi) · **Araç:** Claude Code · **Tarih:** 20.12.2026

**C — Context (Bağlam):**
database/check_data.py'ye eklenen 26 numaralı kontrol (e-posta kampanyalarında siparişe dönüş ≤ açılma), CRM'in kullandığı ortak sorguyu kullandığı için hiçbir durumda başarısız olamıyor; veriyi gerçekten denetlemiyor. Ayrıca Windows konsolunda check_data.py, çıktıdaki "→" karakterinde UnicodeEncodeError ile duruyor; repoyu indirip README'deki adımları izleyen biri bu hatayla karşılaşır.

**O — Objective (Amaç):**
1. 26 numaralı kontrolü gerçek bir denetime dönüştür. Kontrol iki parçadan oluşsun:
   a. Çapraz hesap: Her kampanya için CRM'in ortak sorgusunun verdiği alıcı, açılma ve siparişe dönüş sayıları, check_data.py içinde ortak sorgudan bağımsız yazılmış ayrı bir SQL ile yeniden hesaplansın; sonuçlar birebir aynı değilse FAIL.
   b. Olay tutarlılığı: "siparise_dondu" olayı olan her alıcının, o kampanyanın dönemi içinde iptal edilmemiş en az bir siparişi olsun; olmayan varsa FAIL ve ilk birkaç örnek listelensin.
   Kontrolün açıklaması ve docs/kpi-tanimlari.md'deki ilgili not bu yeni işleve göre güncellensin.
2. Konsola yazan Python scriptleri (database/ altındaki seed ve check_data başta olmak üzere, ai-app/ altındaki komut satırı scriptleri dahil) Windows konsolunda Türkçe karakter ve "→" gibi simgelerde çökmesin: Her scriptin başında stdout ve stderr UTF-8 olarak ayarlansın (errors="replace"). Ortam değişkeni gerektirmesin.

**S — Style (Biçim):**
Mevcut kod yapısı ve check_data.py'nin çıktı biçimi (PASS/FAIL/UYARI) korunur. Yeni bağımlılık eklenmez.

**T — Tone (Üslup):**
Kontrol açıklamaları kısa ve Türkçe.

**A — Audience (Kitle):**
Projeyi kendi bilgisayarında kurup veri kalitesini doğrulamak isteyen geliştiriciler.

**R — Response (Çıktı):**
- Değişen dosyaların listesi ve her madde için bir satırlık açıklama.
- check_data.py çıktısı (ortam değişkeni olmadan, doğrudan çalıştırılarak): mantık ve gerçekçilik kontrollerinin PASS/FAIL/UYARI sayıları, yeni 26a ve 26b sonuçları.
- 26b'nin tutarsız bir örnekte FAIL verdiğini gösteren kısa çıktı.
- Test sonucu (geçen/kalan).

**Kabul kriterleri:** check_data ortam değişkeni olmadan konsolda çalışıyor, mantık 23/23 PASS (26a ve 26b PASS); bellekte kurulan tutarsız bir örnekte 26b 2 ihlalle FAIL veriyor; 66 otomatik test geçiyor.

**Sonuç notu:** 26 numaralı kontrol CRM ile aynı sorguyu kullandığı için hiç başarısız olamıyordu; bağımsız sorguyla çapraz hesap (26a) ve olay tutarlılığı (26b) olarak ikiye ayrıldı, tutarsız bir örnekte 26b 2 ihlalle FAIL verdi. Konsoldaki UnicodeEncodeError, betiklerde stdout ve stderr UTF-8'e ayarlanarak giderildi; check_data 23/23, 66 otomatik test geçti.

---

## İSTEM 19 · CRM'de mesaj–müşteri bağlantısı, teslim etiketi ve "Bu yıl" karşılaştırması
**Parça:** CRM · **Araç:** Claude Code · **Tarih:** 20.12.2026

**C — Context (Bağlam):**
CRM ekranları gerçek kullanımla denendi ve üç hata bulundu:
- Mesajlar ekranında, iletişim formundan gelen gerçek bir mesajın gönderen adı müşteri profiline bağlantı olmuyor; aynı e-posta adresiyle kayıtlı bir müşteri olduğu halde mesaj ona bağlanmamış. Sentetik mesajlarda gönderen adı profile bağlantı.
- Bugün ekranındaki üretim panosunda teslim günü geçmiş siparişlerde de "bugün yetişmeli" yazıyor (örnek: bugün 20.12.2026 iken "Teslim günü: 19.12.2026 · bugün yetişmeli").
- Analiz ekranında "Bu yıl" seçilince karşılaştırma dönemi geçen yılın aynı tarihleri yerine eşit uzunluktaki bir önceki dönem oluyor (seçili 01.01.2026 – 20.12.2026 iken karşılaştırma 12.01.2025 – 31.12.2025).

**O — Objective (Amaç):**
1. Mesaj–müşteri bağlantısı: Kök nedeni bul ve düzelt.
   - İletişim formundan yeni mesaj geldiğinde gönderenin e-postası, büyük/küçük harf ve baştaki/sondaki boşluk farkı gözetilmeden kayıtlı bir müşteriyle eşleşiyorsa mesaj o müşteriye bağlansın; Mesajlar ekranında gönderen adı profile bağlantı olsun.
   - Eşleşen müşteri yoksa otomatik müşteri kaydı oluşturulmasın; gönderen adının yanında kısa bir "müşteri kaydı yok" ibaresi görünsün.
   - Müşteri profilinde bağlı mesajlar gösteriliyorsa yeni bağlanan mesajlar da orada görünsün.
   - Otomatik test ekle: eşleşen e-postayla gelen mesaj müşteriye bağlanıyor; eşleşmeyen e-postayla gelen mesaj bağlanmıyor ve yeni müşteri oluşturulmuyor.
2. Teslim etiketi: Teslim edilmemiş siparişlerde etiket tarihe göre şöyle olsun:
   - Teslim günü bugünden önceyse: "Gecikti · N gün" (gecikme rengiyle).
   - Teslim günü bugünse: "bugün yetişmeli".
   - Teslim günü ileriyse: mevcut gösterim.
   Aynı kural siparişin göründüğü diğer yerlerde (müşteri profili gibi) de uygulansın. "Bekleyen iş" kartındaki açıklama bu ayrımla tutarlı olsun.
3. "Bu yıl" karşılaştırması: "Bu yıl" seçildiğinde karşılaştırma dönemi geçen yılın aynı tarih aralığı olsun (01.01.2025 – 20.12.2025 gibi; 29 Şubat durumu güvenli ele alınsın). "Son 30 gün", "Son 3 ay", "Son 12 ay" ve elle seçilen tarihler mevcut kuralla (eşit uzunlukta bir önceki dönem) devam etsin. Karşılaştırma dönemi satırı ve docs/kpi-tanimlari.md bu kurala göre güncellensin.

**S — Style (Biçim):**
Mevcut tasarım dili, renkler ve bileşenler korunur. Yeni kütüphane eklenmez.

**T — Tone (Üslup):**
Arayüz metinleri kısa ve Türkçe.

**A — Audience (Kitle):**
CRM'i kullanan stüdyo çalışanları: yönetici, üretim, pazarlama ve destek sorumluları.

**R — Response (Çıktı):**
- Mesaj bağlantısı hatasının kök nedeni (dosya ve satır) ve yapılan düzeltme.
- Değişen dosyaların listesi ve her madde için bir satırlık açıklama.
- "Bu yıl" için yeni karşılaştırma dönemi örneği ve diğer seçeneklerin değişmediğinin gösterimi.
- check_data.py ve testlerin sonucu (geçen/kalan), yeni testlerin adları.

**Kabul kriterleri:** Tarayıcıda: Mesajlar ekranındaki gerçek mesajın gönderen adı müşteri profiline götürüyor; panoda geciken siparişler "Gecikti · 1 gün" olarak görünüyor; "Bu yıl" seçilince karşılaştırma dönemi 01.01.2025 – 20.12.2025. Otomatik testler: 6 yeni test (eşleşen ve eşleşmeyen e-posta, okuma anında bağlantı, bugün/gecikmiş, 29 Şubat, "Bu yıl") ve toplam 72 test geçiyor; check_data mantık 23/23 PASS.

**Sonuç notu:** Kök neden `backend/api/forms.py:98`: form müşteriyi yalnızca mesaj anında arıyordu, sonradan oluşan müşteriye bağlantı kurulmuyordu; eşleşme artık büyük/küçük harf ve boşluk farkı gözetmeden, okuma anında da yapılıyor. Geciken siparişler "Gecikti · N gün" ile işaretleniyor, "Bu yıl" geçen yılın aynı tarihleriyle karşılaştırılıyor; 6 yeni testle 72 otomatik test geçti, check_data 23/23.

---

## İSTEM 20 · Gecikme etiketinin satır bölünmesi
**Parça:** CRM · **Araç:** Claude Code · **Tarih:** 20.12.2026

**C — Context (Bağlam):**
CRM Bugün ekranındaki üretim panosunda, dar sipariş kartlarında "Gecikti · 1 gün" etiketi iki satıra bölünüyor ("Gecikti · 1" bir satırda, "gün" alt satırda). Etiketin parçaları birbirinden ayrılınca okunması zorlaşıyor.

**O — Objective (Amaç):**
Teslim etiketleri ("Gecikti · N gün" ve "bugün yetişmeli") hiçbir ekran genişliğinde kendi içinde bölünmesin; satıra sığmazsa etiketin tamamı bir alt satıra geçsin. Aynı kural etiketin göründüğü diğer yerlerde (müşteri profilindeki sipariş tablosu gibi) de geçerli olsun. Yalnızca CSS ya da etiketi üreten küçük bir işaretleme değişikliğiyle çözülsün.

**S — Style (Biçim):**
Mevcut renkler, yazı tipleri ve kart düzeni korunur.

**T — Tone (Üslup):**
Değişiklik görünür metni değiştirmez.

**A — Audience (Kitle):**
CRM'i kullanan stüdyo çalışanları.

**R — Response (Çıktı):**
- Değişen dosyalar ve yapılan değişiklik (bir iki satır).
- Test sonucu (geçen/kalan).

**Kabul kriterleri:** CSS kuralları incelenerek (ekranda görülmedi): .due-late ve .due-today etiketlerinde white-space: nowrap var, etiket metni değişmedi; 72 otomatik test geçiyor.

**Sonuç notu:** `.due-late` ve yeni `due-today` sınıfına white-space: nowrap eklendi; etiket kendi içinde bölünmeden tamamı alt satıra geçiyor, görünür metin değişmedi. 72 otomatik test geçti.

---

## İSTEM 21 · README ekran görüntüleri
**Parça:** Repo ve belgeler · **Araç:** Claude Code · **Tarih:** 20.12.2026

**C — Context (Bağlam):**
README'de ekran görüntüleri için yerler hazır. Görseller docs/screenshots/ klasörüne eklendi: ana-sayfa-masaustu.png, ana-sayfa-mobil.png, site-asistan.png, crm-analiz.png, crm-segmentler.png, masaustu-uygulama.png, masaustu-simge.png. CRM için "Bugün" ekranı yerine "Segmentler" ekranının görüntüsü seçildi.

**O — Objective (Amaç):**
1. README'deki görsel yollarını bu yedi dosyayla eşleştir. "Bugün" ekranına ait görsel yeri varsa onu crm-segmentler.png ile değiştir; başlığını ve açıklamasını Segmentler ekranına göre güncelle.
2. Her görsel için kısa, Türkçe bir alt metin (alt) yaz; görselde ne göründüğünü anlatsın.
3. Dosya boyutu 1 MB'ı geçen görseller, görünüşü ve piksel boyutu değişmeden kayıpsız biçimde küçültülebilir.
4. README'de kırık görsel ya da bağlantı kalmasın.

**S — Style (Biçim):**
README'nin mevcut düzeni ve başlık yapısı korunur.

**T — Tone (Üslup):**
Kısa, açıklayıcı ve Türkçe.

**A — Audience (Kitle):**
Projeyi GitHub'da inceleyen kişiler.

**R — Response (Çıktı):**
- Her görsel için: dosya adı, piksel boyutu, dosya boyutu (önce/sonra).
- README'de değişen satırlar.
- Kırık bağlantı kontrolünün sonucu.

**Kabul kriterleri:** Pillow ile karşılaştırıldı: yedi görselin piksel değerleri ve boyutları aynı; 1 MB'ı geçen görsel kalmadı; README'deki 14 yerel görsel ve bağlantının hepsi mevcut bir dosyayı gösteriyor.

**Sonuç notu:** 1 MB'ı geçen tek görsel ana-sayfa-masaustu.png kayıpsız sıkıştırmayla 1.107.933 bayttan 922.352 bayta indi; yedi görselin piksel değerleri ve boyutları değişmedi. "CRM · Bugün" görsel yeri "CRM · Segmentler" oldu, README'deki 14 yerel bağlantının hepsi mevcut bir dosyayı gösteriyor.

---

## İSTEM 22 · İstem kitapçığının şablona göre denetimi
**Parça:** Repo ve belgeler · **Araç:** Claude Code · **Tarih:** 20.12.2026

**C — Context (Bağlam):**
REFRESH projesinin bütün istemleri docs/istem-kitapcigi.md dosyasında tutuluyor. Ders şablonuna göre her istem şu parçalardan oluşmalı: başlık satırı (İSTEM NN · başlık), Parça / Araç / Tarih satırı, C·O·S·T·A·R bölümlerinin altısı, "Kabul kriterleri: Sonucun doğru olduğunu nasıl kontrol ettim?" satırı ve "Sonuç notu: İlk denemede ne oldu, neyi düzelttim? (1–2 cümle)" satırı. Son eklenen istemlerde "Kabul kriterleri" satırı yok ve sonuç notları 1–2 cümleden uzun.

**O — Objective (Amaç):**
1. Kitapçıktaki bütün istemleri şablona göre denetle; her istem için eksik ya da biçime uymayan parçaları listele (başlık, Parça/Araç/Tarih, C–R bölümleri, Kabul kriterleri, Sonuç notu, numaralandırma sırası ve -R düzeltme numaraları).
2. Eksik "Kabul kriterleri" satırlarını ekle. Yalnızca gerçekten yapılmış kontrolleri yaz (otomatik testler, check_data.py sonuçları, ekranda yapılan kontroller, mevcut sonuç notlarında ve commit geçmişinde geçen doğrulamalar). Kanıtı olmayan bir kontrolü yazma; kanıt bulunamayan istemleri raporda ayrıca listele.
3. 1–2 cümleyi aşan sonuç notlarını şablondaki soruya göre kısalt: ilk denemede ne oldu, neyi düzelttin. Sayılar ve sonuçlar doğru kalsın, yeni bilgi eklenmesin.
4. İstemlerin C, O, S, T, A, R bölümlerinin metnini değiştirme; bunlar kullanıldıkları haliyle kayıtlıdır.

**S — Style (Biçim):**
Şablonun sırası ve başlık biçimi korunur; Markdown düzeni bozulmaz.

**T — Tone (Üslup):**
Deneyimli bir teknik editör ve yazılım dokümantasyonu uzmanı gibi davran: kısa, kesin ve yalnızca kanıta dayanan ifadeler kullan.

**A — Audience (Kitle):**
Kitapçığı istem istem inceleyecek okuyucular.

**R — Response (Çıktı):**
- İstem bazında denetim tablosu: istem numarası, eksik ya da düzeltilen parçalar.
- Eklenen "Kabul kriterleri" satırlarının ve kısaltılan sonuç notlarının listesi (önce/sonra, kısaca).
- Kanıt bulunamadığı için kabul kriteri yazılamayan istemler.

**Kabul kriterleri:** Betikle sayıldı: her istemde başlık, Parça / Araç / Tarih satırı, Kabul kriterleri ve en fazla 2 cümlelik Sonuç notu var; C·O·S·T·A·R bölümleri, bilerek düz metin olan 14-R1, 14-R2, 14-R7 ve 16 dışında hepsinde var. Kabul kriterleri yalnızca test, check_data, ekran kontrolü ya da kod incelemesine dayanıyor; ekranda görülmeyen kontrollerde yöntem yazıyor; Markdown başlık yapısı bozulmadı.

**Sonuç notu:** İlk denetimde 9 istemde kabul kriteri yoktu, 32 sonuç notu 2 cümleyi aşıyordu ve 17–21'in etiketleri şablondan farklıydı; eksik kriterler kanıtlı kontrollerle tamamlandı, notlar kısaltıldı, etiketler şablon biçimine çevrildi ve İstem 14'ün notundaki "5 denemenin 5'i de geçti" çelişkisi düzeltildi. Ayrıca bazı istemlerin C–R bölümlerinden ürünü etkilemeyen iş akışı talimatları (commit, push gibi) çıkarıldı.

---

## İSTEM 23 · Marka adının ve logonun Dropix olarak yenilenmesi
**Parça:** Site, CRM, yapay zekâ uygulaması ve belgeler · **Araç:** Claude Code · **Tarih:** 23.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):**
Start-up'ın adı REFRESH'ten Dropix'e değişti. Dropix, "drop" (damla, bırakmak) ve "pixel" kelimelerinden türedi: müşteri fikrini bırakır, stüdyo onu dijital tasarıma ve baskıya dönüştürür. Eski logodaki F5 tuşunun yerini, sol yarısı mürekkep damlası, sağ yarısı piksel olan yeni bir simge alıyor. Site, CRM, asistan, masaüstü uygulaması ve belgeler hâlâ eski adı ve logoyu kullanıyor. İş modeli, ürünler, fiyatlar ve renkler aynı.

**O — Objective (Amaç):**
1. Logo: Aşağıdaki simgeyi temel alarak website/assets/brand/ altında yeni logoyu oluştur: simge ve yanında küçük harfle "dropix" yazısı. Şu sürümler olsun: açık zemin, koyu zemin (pikseller beyaz), yalnızca simge ve 32 px ve altı için daha az ve daha büyük kareli sade sürüm. Şekil ve oranlar korunur, renkler projenin mevcut turuncu ve lacivert token'larından alınır.
   ```svg
   <svg viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg"><path d="M60 10 C42 38 26 54 26 74 A34 34 0 0 0 60 108 Z" fill="#ff6b2c"/><g fill="#1b2a4e"><rect x="63" y="28" width="12" height="12"/><rect x="63" y="43" width="12" height="12"/><rect x="63" y="58" width="12" height="12"/><rect x="63" y="73" width="12" height="12"/><rect x="63" y="88" width="12" height="12"/><rect x="78" y="58" width="12" height="12"/><rect x="78" y="73" width="12" height="12"/><rect x="78" y="88" width="9" height="9"/><rect x="94" y="66" width="8" height="8"/><rect x="82" y="44" width="7" height="7"/></g></svg>
   ```
2. Logoyu site üst menüsünde, footer'da, favicon'da, CRM'de, giriş ekranında, README'de ve masaüstü uygulamasında kullan. Masaüstü simgesini (.ico) 16–256 px boyutlarında yeniden üret. Kullanılmayan eski logo ve F5 parçalarını kaldır.
3. Ad: Kullanıcının gördüğü her yerde Dropix yazsın: sayfa başlıkları ve açıklamaları, metinler, alt metinler, CRM, asistanın adı ve yanıtları, bilgi dosyası, istem dosyaları, mail konusu ve gönderen adı, masaüstü penceresi ve kısayol adı, README ve docs.
4. Eski ada bağlı söz oyunlarını (F5, yenilemek) Dropix'in anlamına göre yeniden yaz. Footer sloganı: "Fikrini bırak, aynı gün teslim al." Hero başlığı "Fikrini anlat, aynı gün üretelim." aynı kalsın.
5. Kod: Adında "refresh" geçen marka kaynaklı dosya, paket ve modülleri dropix olarak yeniden adlandır, bütün bağlantıları güncelle. "Yenileme" anlamındaki refresh fonksiyon, olay ve değişkenlerine dokunma.
6. Demo hesapların alan adı @dropix.test olsun; seed, testler ve README aynı değerleri kullansın.
7. docs/istem-kitapcigi.md'deki önceki istemler yazıldıkları adla kalsın.

**S — Style (Biçim):**
Mevcut tasarım dili, renkler, yazı tipleri ve sayfa düzeni korunur. Logo düz renkli SVG olur; gölge, geçiş ve yeni kütüphane kullanılmaz.

**T — Tone (Üslup):**
Deneyimli bir marka tasarımcısı ve full stack geliştirici gibi davran. Arayüz metinleri kısa, samimi ve Türkçe olsun.

**A — Audience (Kitle):**
Bandırma'daki öğrenciler, kulüpler ve esnaf; CRM'i kullanan stüdyo çalışanları.

**R — Response (Çıktı):**
- Yeni logo dosyaları ve kullanıldıkları yerler.
- Değişen ve yeniden adlandırılan dosyaların listesi.
- Yeniden yazılan metinler (önce/sonra).
- Eski adın kaldığı yerler ve nedeni.
- İçinde eski ad, logo ya da F5 görünen görsellerin listesi.
- check_data.py ve testlerin sonucu.

**Kabul kriterleri:** 72 otomatik test geçti; check_data.py mantık 23/23, gerçekçilik 4/4. Büyük/küçük harf duyarsız aramada eski ad yalnızca önceki istem kayıtlarında ve Chart.js'in kendi kodunda kaldı. Yeni logo ve .ico boyutları çizdirilen önizlemede görüldü; site, CRM ve masaüstü penceresi ekranda açılarak kontrol edilmedi.

**Sonuç notu:** Ad ve logo site, CRM, asistan, masaüstü uygulaması ve belgelerde Dropix oldu; lacivert pikseller koyu zeminde kaybolduğu için .ico ve favicon'a beyaz zemin eklendi. README ekran görüntüleri henüz eski adı ve logoyu gösteriyor.

---

## İSTEM 24 · Sıkça Sorulan Sorular bölümü ve marka düzeltmeleri
**Parça:** Web sitesi ve CRM · **Araç:** Claude Code · **Tarih:** 23.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):**
Dropix sitesinde ziyaretçilerin teslim, ödeme, tasarım ve iade gibi konularda en çok sorduğu soruları toplu yanıtlayan bir bölüm yok; bilgiler sayfalara ve asistanın bilgi dosyasına dağılmış durumda. Ayrıca marka yenilemesinden sonra bazı görsel pürüzler kaldı: tarayıcı sekmesinde eski simge görünebiliyor, ana sayfa hero görselinde beyaz geçiş geniş ekranda belirgin bir dikey çizgiyle bitiyor, CRM Bugün ekranındaki KPI kartları satırı doldurmuyor.

**O — Objective (Amaç):**
1. Ana sayfaya, footer'dan önce "Sıkça sorulan sorular" bölümü ekle (id="sss"). 8 soru, açılır kapanır biçimde olsun: aynı gün teslim ve 16:00 kuralı, çalışma günleri ve saatleri, tasarımı olmayan müşteri, kendi dosyasını getirme, toplu ve kulüp siparişi, telifli karakter ve logolar, iade ve hatalı baskı, sipariş verme ve teslim alma.
2. Yanıtlar yalnızca ai-app/knowledge/dropix-bilgi.md ve ürün kataloğundaki bilgilere dayansın; yeni kural, fiyat ya da vaat eklenmesin. Bilgi dosyasında karşılığı olmayan soru yerine, karşılığı olan başka bir soru seçilsin.
3. Bölümün altında "Sorunun yanıtı yok mu?" satırı ile asistanı açan bir düğme ve İletişim sayfasına bağlantı olsun. Footer'a 7 sayfada "SSS" bağlantısı eklensin.
4. Bölüm klavyeyle kullanılabilsin, JavaScript kapalıyken de açılsın, 390 ve 320 px genişlikte taşmasın.
5. Sekme simgesi: favicon bağlantılarına sürüm parametresi ekle ki tarayıcılar yeni simgeyi yüklesin.
6. Hero görseli: Beyaz geçiş her ekran genişliğinde yumuşak bitsin, dikey çizgi görünmesin. Başlık ve metnin okunabilirliği korunsun.
7. CRM Bugün ekranındaki KPI kartları satırı eşit paylaşsın; değerler kartın dışına taşmasın.
8. Site sayfa başlığında, footer'da ve README'nin ilk satırında tanım "Dropix Baskı Stüdyosu" olsun; logo "dropix" kalsın. README'nin başında bunun bir ders projesi olduğu tek cümleyle yazsın.
9. Logo yazısı, yazı tipi bulunmayan cihazlarda da çizim alanından taşmasın.
10. SSS'deki teslim saati, çalışma günleri ve iade bilgisinin bilgi dosyasıyla aynı olduğunu denetleyen bir otomatik test ekle.

**S — Style (Biçim):**
Mevcut tasarım dili, token'lar ve bileşenler kullanılır; yeni kütüphane eklenmez. Açılır kapanır yapı için yerel HTML details/summary kullanılır.

**T — Tone (Üslup):**
Deneyimli bir UX yazarı ve front-end geliştirici gibi davran. Yanıtlar 1–3 cümle, samimi ve net Türkçe olsun.

**A — Audience (Kitle):**
Bandırma'da ilk kez sipariş verecek öğrenciler, kulüpler ve esnaf.

**R — Response (Çıktı):**
- 8 soru ve yanıtın tam metni, her birinin dayandığı bilgi satırı.
- Değişen dosyalar ve her madde için bir satırlık açıklama.
- Erişilebilirlik ve genişlik kontrolünün yöntemi.
- Testlerin ve check_data.py'nin sonucu.

**Kabul kriterleri:** 79 otomatik test geçti (7'si yeni: SSS–bilgi dosyası eşleşmesi, bağlantılar, footer); check_data.py mantık 23/23, gerçekçilik 4/4. Tarayıcıda açılmadı: hero geçişi 320–2560 px arası 9 genişlikte görsel üzerinde hesaplanıp önizlendi, KPI değerlerinin karta sığdığı yazı genişliği ölçülerek, SSS'nin klavye ve 390 / 320 px uyumu kod incelemesi ve kelime genişliği hesabıyla kontrol edildi.

**Sonuç notu:** Hero'daki çizginin nedeni geçişin kendisi değil, altından görünen duvar köşesiydi; ilk düzeltme 1024 px'te ve telefonda ürünleri fazla kapattığı için beyaz alan köşenin konumuna göre hesaplandı. SSS'nin 8 yanıtı bilgi dosyasına ve ürün kataloğuna dayanıyor; bilgi dosyasında karşılığı olmayan ödeme konusu eklenmedi.

---

## İSTEM 25 · Kampanyaların yalnızca e-posta kanalına geçirilmesi ve test maili
**Parça:** CRM, veritabanı ve yapay zekâ asistanı · **Araç:** Claude Code · **Tarih:** 23.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):**
Dropix CRM'inde kampanyalar e-posta ya da SMS kanalıyla kaydedilebiliyor. Stüdyonun SMS altyapısı yok ve SMS kullanılmayacak; bu seçenek arayüzde, müşteri izinlerinde, kampanya metriklerinde ve sentetik veride gereksiz ayrımlar yaratıyor. Kampanyayı hazırlayan kişi, mailin nasıl görüneceğini gerçek bir gelen kutusunda da denetleyemiyor.

**O — Objective (Amaç):**
1. SMS'i ürünün tamamından kaldır: kampanya oluşturma ve listeleme, kanal seçimi ve sütunu, müşteri profili ve formlardaki SMS izni, asistanın kampanya metni aracı, bilgi ve istem dosyaları, KPI tanımları, ER diyagramı ve belgeler. Tek kanal e-posta olduğu için gereksiz kalan kanal seçimleri de kalksın. Telefon numarası sipariş onayı için kullanılmaya devam etsin.
2. Veritabanı şeması ve seed buna göre güncellensin. Sentetik SMS kampanyaları e-posta kampanyası olsun; açılma ve siparişe dönüş olayları diğer e-posta kampanyalarıyla aynı kurallarla üretilsin.
3. Metrikler tek tanıma insin: açılma = kampanyayı açan / gönderilen alıcı; siparişe dönüş = kampanyayı açıp kampanya döneminde sipariş veren / gönderilen alıcı. Kampanyalar ekranı, müşteri profili, docs/kpi-tanimlari.md ve check_data.py aynı tanımı kullansın.
4. Kampanya alıcıları yalnızca e-posta izni olan müşterilerden oluşsun.
5. Kampanya ayrıntısına "Kendime test maili gönder" düğmesi ekle:
   - Mail yalnızca sunucu ayarlarındaki stüdyo adresine gider. İstek alıcı adresi kabul etmez, arayüzde alıcı alanı bulunmaz.
   - Göndermeden önce konu ve metni gösteren bir onay penceresi açılır.
   - Konu "[Test]" ile başlar, gönderen adı "Dropix"tir. Mail sade HTML ve düz metin sürümü içerir; dış görsel ve izleme kodu içermez.
   - Düğmeyi yalnızca yönetici ve pazarlama rolleri kullanabilir; bu kural sunucuda da denetlenir. Arka arkaya gönderim sınırlandırılır.
   - Sonuç arayüzde açıkça gösterilir; hata olursa otomatik yeniden denenmez.
   - Test maili kampanya metriklerine yazılmaz.
6. Kampanyayı kaydetmek ya da başlatmak müşterilere mail göndermez; arayüz bunu kısa bir notla belirtsin.
7. Otomatik testler ekle: SMS kanalı reddediliyor; test maili yalnızca stüdyo adresine gidiyor; istekteki alıcı bilgisi yok sayılıyor ya da reddediliyor; yetkisiz rol gönderemiyor; kampanya kaydetmek mail göndermiyor.

**S — Style (Biçim):**
Mevcut mimari, mail servisi, tasarım dili ve bileşenler kullanılır; yeni kütüphane eklenmez.

**T — Tone (Üslup):**
Deneyimli bir CRM ürün geliştiricisi ve back-end mühendisi gibi davran. Arayüz metinleri kısa ve net Türkçe olsun.

**A — Audience (Kitle):**
CRM'de kampanya hazırlayan stüdyo yöneticisi ve pazarlama sorumlusu.

**R — Response (Çıktı):**
- SMS'in kaldırıldığı yerlerin listesi ve kalan eşleşmeler.
- Şema, seed ve metrik değişikliklerinin özeti.
- Test mailinin örnek konusu ve metni.
- Değişen dosyalar.
- Testlerin ve check_data.py'nin sonucu.

**Kabul kriterleri:** 94 otomatik test geçti (15'i yeni; mail gönderimi testlerde sahte); check_data.py mantık 23/23, gerçekçilik 4/4. SMS kanalı ve istekteki alıcı bilgisi 400 ile reddediliyor, üretim ve destek rolleri 403 alıyor, kampanya kaydetmek mail göndermiyor. İlk test maili gelen kutusuna ulaştı; Kampanyalar listesi, Yeni kampanya formu ve taslak ekranı tarayıcıda görüldü.

**Sonuç notu:** Kampanyalar tek kanala ve tek metrik tanımına indi; test mailinin her kampanyada kullanılabilmesi için "Yeni kampanya" formuna zorunlu konu ve metin alanı, sentetik kampanyalara da bilgi dosyasına dayanan metinler eklendi. İlk test maili gelen kutusuna ulaştı.

---

## İSTEM 26 · CRM'den mesaja yanıt ve asistan taslağını kampanyaya dönüştürme
**Parça:** CRM, veritabanı ve yapay zekâ asistanı · **Araç:** Claude Code · **Tarih:** 24.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):**
İletişim formundan gelen mesajlar Dropix CRM'inin Mesajlar ekranına düşüyor, ama stüdyo çalışanı mesajı buradan yanıtlayamıyor. Ayrıca asistanın hazırladığı kampanya taslağı kampanyaya dönüştürülemiyor ve asistan, seçilen hedefe uymayan ifadeler yazabiliyor (ör. "Tüm müşteriler" için "bir süredir uğramadığını fark ettik").

**O — Objective (Amaç):**
1. Mesaj ayrıntısı: Mesajlar listesindeki her mesaj kendi ayrıntı ekranında açılsın; mesajın tamamı, gönderen, durum, sorumlu ve yanıt geçmişi görünsün. "Yanıtla" düğmesi yalnızca bu ekranda bulunsun.
2. Hazır kalıplar: "Mesajını aldık", "Fiyat ve teklif", "Tasarım dosyası iste", "Sipariş hakkında arayacağız", "Baskı hatası". Metinler yalnızca bilgi dosyasına ve ürün kataloğuna dayansın. Gönderenin adı otomatik yazılsın; konu ve metin gönderilmeden önce düzenlenebilsin.
3. Gönderim:
   - Alıcı, sunucuda mesaj kaydından alınır; arayüzden ya da istekten değiştirilemez.
   - Onay penceresi alıcıyı, konuyu ve metni gösterir; mail yalnızca bu onaydan sonra gönderilir. Otomatik, zamanlanmış ya da toplu yanıt yoktur; asistan mail gönderemez.
   - Yalnızca gerçek mesajlar yanıtlanabilir. Sentetik kayıtlarda ve .test uzantılı adreslerde düğme kapalıdır, sunucu da reddeder.
   - Yalnızca yönetici ve destek rolleri gönderebilir; kural sunucuda denetlenir. Aynı onay iki kez gönderim yapmaz, arka arkaya gönderim sınırlandırılır.
   - Konu "Dropix · Yanıt" ile başlar ve mesaj numarasını içerir; mail düz metin ve sade HTML sürümü taşır, dış görsel ve izleme kodu içermez.
4. Kayıt: Her yanıtın metni, gönderen rolü, tarihi ve sonucu (gönderildi / gönderilemedi) saklansın. Başarılı yanıttan sonra mesajda "Yanıtlandı" etiketi görünsün, durumu "Açık" ise "İşlemde" olsun. Hata olursa etiket ve durum değişmesin, otomatik yeniden denenmesin.
5. Kampanya taslağı: Asistan taslağının ayrıntısına "Kampanyaya dönüştür" düğmesi ekle. Düğme, Yeni kampanya formunu taslağın adı, hedefi, konusu ve metniyle dolu açsın; kampanya ancak form kaydedilince oluşsun ve müşterilere mail gitmesin.
6. Kampanya metni kuralları: Metin seçilen segmentin tanımına uysun; "uzun süredir uğramadın" gibi ifadeler yalnızca son siparişi eski olan segmentlerde kullanılsın. Çalışma günleri "Pazartesi–Cumartesi" biçiminde yazılsın.
7. Otomatik testler: alıcının istekle değiştirilememesi, sentetik ve .test adreslerin reddi, rol yetkisi, çift gönderimin engellenmesi, hata durumunda kayıt, onaysız gönderim olmaması ve taslağın forma doğru aktarılması.

**S — Style (Biçim):**
Mevcut mimari, mail servisi, tasarım dili ve bileşenler kullanılır; yeni kütüphane eklenmez. Ekranlar 390 px genişlikte de kullanılabilir olur.

**T — Tone (Üslup):**
Deneyimli bir CRM ürün geliştiricisi ve müşteri iletişimi uzmanı gibi davran. Kalıplar kısa, samimi ve net Türkçe olsun.

**A — Audience (Kitle):**
Müşteri mesajlarını yanıtlayan stüdyo yöneticisi ve destek sorumlusu; kampanya hazırlayan pazarlama sorumlusu.

**R — Response (Çıktı):**
- Beş kalıbın tam metni ve dayandığı bilgi satırları.
- Yanıt gönderme akışının ve veri modelinin özeti.
- Örnek yanıt maili (konu ve metin).
- Değişen dosyalar.
- Testlerin ve check_data.py'nin sonucu.

**Kabul kriterleri:** 115 otomatik test geçti (21'i yeni; mail gönderimi ve Gemini testlerde sahte); check_data.py mantık 23/23, gerçekçilik 4/4. İstekteki alıcı bilgisi 400, kullanılmış ya da süresi dolmuş onay 409, yetkisiz rol 403 alıyor; hatalı gönderim kaydediliyor ve mesajın durumu değişmiyor. İlk gerçek yanıt gelen kutusuna ulaştı; Mesajlar ekranı 390 px genişlikte ve taslak ekranı tarayıcıda görüldü.

**Sonuç notu:** Stüdyo çalışanı gerçek mesajları CRM'den onaylı ve kayıtlı biçimde yanıtlayabiliyor, asistan taslağı aynı kayıt üzerinden kampanyaya dönüşüyor. Hedefe uymayan ifadenin nedeni istem dosyasındaki örnek ve her segment için gönderilen ortalama gün bilgisiydi; ikisi de yalnızca son siparişi eski olan segmentlerle sınırlandı.

---

## İSTEM 27 · Asistanda tasarım özeti ve temsili önizleme
**Parça:** Yapay zekâ asistanı, web sitesi, CRM ve veritabanı · **Araç:** Claude Code · **Tarih:** 24.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):**
Dropix Asistan ürün sorularını yanıtlıyor ve sipariş taslağı hazırlıyor, ama müşteri aklındaki tasarımı anlatınca bunu görerek netleştiremiyor. Stüdyoya da yapılandırılmış bir tasarım bilgisi ulaşmıyor. Dropix'in vaadi "Fikrini anlat, aynı gün üretelim" olduğu için bu adım asistanın içinde yer almalı.

**O — Objective (Amaç):**
1. Site asistanına "Tasarımını anlat" akışı ekle. Müşteri fikrini yazar; dil modeli bunu şu alanlara ayırır: ürün, ürün rengi, baskı yazısı, yazı rengi, simge, konum, stil ve stüdyoya not. Eksik önemli bilgi varsa asistan en fazla iki kısa soru sorar.
2. Model yalnızca bu yapılandırılmış alanları üretir; görsel, HTML ya da SVG üretmez. Ürünler katalogdan, renk, simge, konum ve stil sabit listelerden seçilir; sunucu bütün alanları doğrular.
3. Temsili önizleme: Tişört, hoodie, kupa, poster, kanvas ve sticker için projeye özgü sade SVG şablonları çiz. Önizleme, doğrulanmış alanlardan kodla oluşturulsun; yazı güvenli biçimde yerleştirilsin ve ürünün dışına taşmasın.
4. Simgeler özgün ve genel olsun (ör. yıldız, kalp, dalga, çiçek, şimşek, dağ, kahve). Şablonla çizilemeyen istekler uydurulmadan stüdyo notuna yazılsın ve müşteriye söylensin. Bilinen karakter, marka logosu ve takım arması isteklerinde mevcut telif kuralı uygulansın.
5. Müşteri önizlemenin yanındaki alanlardan yazıyı, renkleri, simgeyi ve konumu değiştirebilsin; önizleme yapay zekâya yeniden sorulmadan anında güncellensin.
6. Önizlemede "Temsilidir; son tasarım stüdyoda hazırlanır, renk seçenekleri stüdyoda netleşir." notu görünsün. Fiyat katalogdan gelsin; teslim süresi vaat edilmesin.
7. "Stüdyoya gönder" düğmesine basılınca KVKK onayı ve iletişim bilgileri ayrı bir formda alınsın; bu bilgiler dil modeline gönderilmesin. Talep, müşterinin son onayından sonra CRM'de "Tasarım talebi" kategorisinde mesaj olarak oluşsun. Model kendi başına kayıt oluşturamasın.
8. CRM mesaj ayrıntısında tasarım özeti ve aynı önizleme görünsün; mevcut "Yanıtla" özelliği bu taleplerde de çalışsın, "Tasarım talebini aldık" kalıbı eklensin. Stüdyo bildirim mailinde özet düz metin olarak yer alsın.
9. Masaüstü asistanı aynı isteklerde tasarım özetini metin olarak göstersin ve önizleme için siteye yönlendirsin.
10. Otomatik testler: geçersiz alanların reddi, HTML ve SVG enjeksiyonunun engellenmesi, uzun yazının sığması, telif kuralı, onaysız kayıt oluşmaması, iletişim bilgisinin modele gitmemesi, başka oturumun taslağa erişememesi ve talebin CRM'de görünmesi.

**S — Style (Biçim):**
Mevcut asistan mimarisi, tasarım dili ve güvenlik kuralları kullanılır; yeni kütüphane ve görsel üretim servisi eklenmez. Önizleme 390 ve 320 px genişlikte ve klavyeyle kullanılabilir olur.

**T — Tone (Üslup):**
Deneyimli bir ürün tasarımcısı ve yapay zekâ mühendisi gibi davran. Asistan kısa, samimi ve net Türkçe konuşsun.

**A — Audience (Kitle):**
Hazır tasarımı olmayan öğrenciler, kulüpler ve esnaf; talebi CRM'den takip eden stüdyo çalışanları.

**R — Response (Çıktı):**
- Akışın ve veri modelinin özeti, modelin çıktı şeması.
- Şablon, renk, simge, konum ve stil listeleri.
- Üç örnek istek ve bunlardan çıkan alanlar (biri çizilemeyen istek, biri telifli istek).
- Değişen dosyalar.
- Testlerin ve check_data.py'nin sonucu.

**Kabul kriterleri:** 142 otomatik test geçti (27'si yeni; Gemini ve mail testlerde sahte); check_data.py mantık 23/23, gerçekçilik 4/4. Geçersiz ya da fazladan alan 400, başka oturumun ve kullanılmış taslağın isteği 404, ikinci özgün tasarım denemesi 409 alıyor; 40 karakterlik yazılar bütün şablon, konum ve stillerde tahmini genişlikle baskı alanına sığıyor. Şablonlar, düzenleme alanları, telifli isteğin tanınması ve talebin CRM'e düşmesi tarayıcıda gerçek Gemini ile görüldü; özgün tasarım adımı İstem 27-R1'de düzeltildi.

**Sonuç notu:** Müşteri fikrini yazıp temsili önizlemede düzenleyebiliyor ve onayıyla talep, özeti ve aynı önizlemesiyle CRM'e düşüyor. Telifli istekte önizleme açılmıyor, müşteriye özgün bir tasarım ya da stüdyoda tasarım seansı seçenekleri sunuluyor.

---

## İSTEM 27-R1 · Telifli istekte özgün tasarım adımının düzeltilmesi
**Parça:** Yapay zekâ asistanı ve web sitesi · **Araç:** Claude Code · **Tarih:** 24.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):**
"Tasarımını anlat" bölümünde telifli bir istek doğru tanınıyor ve iki seçenek sunuluyor. Ancak üstünde ünlü bir çizgi film karakteri istenen siyah hoodie denemesinde "Özgün bir tasarım yap" seçilince önizleme açılmıyor, "Bu fikri özgün bir tasarıma çeviremedim" yanıtı geliyor. Ayrıca asistanın yanıtı müşterinin mesajının üstünde görünüyor.

**O — Objective (Amaç):**
1. Kök nedeni bul ve düzelt. Özgün tasarım adımında modele giden fikir, ilk adımda telifli olarak işaretlenen ifadelerden arındırılsın; ürün, renk, tema ve duygu bilgisi korunsun.
2. Bu adımda telif denetimi müşterinin ilk cümlesine değil, üretilen alanlara uygulansın: yazı, stüdyo notu ve çizilemeyen istekler işaretlenen ifadeleri ya da bilinen karakter, marka ve takım adlarını içermesin.
3. Model yine de uygun bir sonuç vermezse müşteri boş dönmesin: ilk istekten güvenle alınabilen ürün ve ürün rengiyle, yazısız ve simgesiz bir başlangıç önizlemesi açılsın; "Yazıyı ve simgeyi buradan seçebilirsin." notu ve tasarım seansı düğmesi görünsün. Ek model isteği yapılmasın.
4. Önizlemenin üstünde bunun özgün bir tasarım önerisi olduğu kısaca yazsın; karakter adı tekrar edilmesin ve "benzeri" denmesin.
5. Mesaj sırası düzelsin: önce müşterinin fikri, altında asistanın yanıtı ve seçenekler.
6. Testler: işaretlenen ifadenin ikinci isteğe gitmemesi, sonuçta telifli ifade bulunursa reddi, başarısız sonuçta başlangıç önizlemesinin açılması, ek istek sayısının bir ile sınırlı kalması, mesaj sırası.

**S — Style (Biçim):**
Mevcut asistan mimarisi ve tasarım dili korunur; yeni kütüphane eklenmez.

**T — Tone (Üslup):**
Deneyimli bir yapay zekâ mühendisi gibi davran. Arayüz metinleri kısa, samimi ve net Türkçe olsun.

**A — Audience (Kitle):**
Bilinen bir karakter ya da logo isteyen, ama özgün bir tasarıma da açık müşteriler.

**R — Response (Çıktı):**
- Kök neden (dosya ve satır) ve yapılan düzeltme.
- Aynı türde bir istek için ikinci adımda modele giden metin ve beklenen alanlar.
- Değişen dosyalar.
- Testlerin ve check_data.py'nin sonucu.

**Kabul kriterleri:** 147 otomatik test geçti (6'sı yeni; Gemini testlerde sahte); check_data.py mantık 23/23, gerçekçilik 4/4. İşaretlenen ad ikinci isteğe gitmiyor, üretilen alanlarda bulunursa sonuç reddediliyor ve ek istek yapılmadan başlangıç önizlemesi açılıyor; müşterinin fikri yanıtın üstünde görünüyor. Aynı istek tarayıcıda gerçek Gemini ile denendi; siyah hoodie ve genel bir simgeyle özgün öneri açıldı, mesaj sırası doğru.

**Sonuç notu:** Özgün tasarım adımı, fikri karakter adıyla birlikte yeniden gönderdiği ve denetimi müşterinin isteğine uyguladığı için sonuç reddediliyordu. Artık adlar çıkarılarak gönderiliyor, yalnızca üretilen alanlar denetleniyor ve müşteri her durumda düzenleyebileceği bir önizleme görüyor.

---

## İSTEM 28 · Hoodie ürün görselinin yenilenmesi
**Parça:** Görsel üretimi · **Araç:** Google Flow · **Tarih:** 24.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):**
Dropix, Bandırma'da tişört, hoodie, kupa ve poster basan bir baskı stüdyosu. Ürünler sayfasındaki hoodie görselinin (ekte) baskısı harf ve rakam gibi okunuyor; yerine diğer ürün görselleriyle uyumlu yeni bir görsel gerekiyor.

**O — Objective (Amaç):**
Ekteki görseli yalnızca kadraj, çekim açısı, ışık ve zemin için referans al; üzerindeki baskıyı kullanma. Göğsünde yeni ve soyut bir baskı bulunan koyu lacivert bir hoodie'nin gerçekçi ürün fotoğrafını üret. Baskı: turuncu bir damla şeklinden küçük kareler hâlinde dağılan geometrik bir desen; turuncu, krem ve açık mavi.

**S — Style (Biçim):**
Kare kadraj, temiz zemin, yumuşak gün ışığı, hafif gölge. Hoodie kadrajın ortasında ve tamamı görünür. Kumaş dokusu, kapüşon, ipler ve cep gerçekçi.

**T — Tone (Üslup):**
Deneyimli bir ürün fotoğrafçısı gibi davran: sade, modern ve genç.

**A — Audience (Kitle):**
Bandırma'daki öğrenciler, kulüpler ve esnaf.

**R — Response (Çıktı):**
1:1 oranında tek görsel. Görselde harf, rakam, yazı, marka logosu, etiket, bilinen karakter, yüz, el ya da insan olmasın.

**Kabul kriterleri:** Görsel büyütülerek incelendi; harf, rakam, yazı, logo, yüz ya da el yok; 2048×2048.

**Sonuç notu:** Yeni baskı, turuncu bir damla ve çevresine dağılan geometrik karelerden oluşuyor; harf ya da rakam gibi okunmuyor. Görsel İstem 29'da siteye yerleştirildi.

---

## İSTEM 29 · Yeni hoodie görselinin siteye yerleştirilmesi
**Parça:** Web sitesi · **Araç:** Claude Code · **Tarih:** 24.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):**
Hoodie ürün görseli yenilendi; yeni dosya website/assets/images/hoodie-yeni.jpg olarak eklendi (2048×2048). Site şu anda baskısı harf ve rakam gibi okunan eski urun-hoodie.webp görselini kullanıyor.

**O — Objective (Amaç):**
1. Yeni görseli diğer ürün görselleriyle aynı boyut ve biçime (800×800 WebP) getir ve urun-hoodie.webp'nin yerine koy. Renkler korunsun, dosya boyutu diğer ürün görsellerine yakın olsun.
2. Eski görselin kullanıldığı bütün yerleri (ürünler, galeri, ana sayfa, büyütülen görünüm) güncelle; tarayıcıların eski görseli göstermemesi için bağlantılara sürüm parametresi ekle.
3. Alt metinleri yeni görsele göre yaz: askıda lacivert hoodie, göğsünde turuncu damla ve geometrik karelerden oluşan soyut baskı.
4. Kaynak hoodie-yeni.jpg dosyasını siteden kaldır; kullanılmayan görsel kalmasın.

**S — Style (Biçim):**
Mevcut kart ve galeri düzeni, görsel oranları ve yükleme davranışı korunur.

**T — Tone (Üslup):**
Deneyimli bir front-end geliştirici gibi davran. Alt metinler kısa ve açıklayıcı Türkçe olsun.

**A — Audience (Kitle):**
Ürünleri inceleyen site ziyaretçileri ve ekran okuyucu kullananlar.

**R — Response (Çıktı):**
- Yeni dosyanın piksel ve dosya boyutu.
- Görselin kullanıldığı yerler ve yeni alt metinler.
- Bağlantı kontrolünün ve testlerin sonucu.

**Kabul kriterleri:** Yeni görsel 800×800 WebP, 19.808 bayt (diğer ürün görselleri 12–57 KB). Sitedeki 237 yerel bağlantı ve görsel yolunun hepsi mevcut bir dosyayı gösteriyor, kullanılmayan görsel kalmadı; 147 otomatik test geçti. Yeni görsel Ürünler sayfasında tarayıcıda görüldü.

**Sonuç notu:** Hoodie görseli yalnızca Ürünler sayfasındaki kartta kullanılıyordu; dosya, sürüm parametresi ve alt metin orada güncellendi. Galeri, ana sayfa ve büyütülen görünüm bu görseli kullanmadığı için değişmedi.

---

## İSTEM 30 · Tasarım talebi için yazdırılabilir iş föyü
**Parça:** CRM · **Araç:** Claude Code · **Tarih:** 24.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):**
Asistandan gelen tasarım talepleri CRM'de özet ve temsili önizlemeyle görünüyor. Stüdyo çalışanı bu bilgiyi üretim masasına götürmek için tek sayfalık bir belgeye ihtiyaç duyuyor.

**O — Objective (Amaç):**
1. CRM'de tasarım talebinin ayrıntısına "İş föyü (PDF)" düğmesi ekle. Düğme, yalnızca föyü içeren A4 dikey bir sayfayı tarayıcının yazdırma penceresinde açsın; kullanıcı oradan PDF olarak kaydedebilsin ya da yazdırabilsin.
2. Föyde şunlar olsun: Dropix logosu, talep numarası, talep tarihi, müşterinin adı, büyük önizleme, ürün, önizleme rengi, yazı, yazı rengi, stil, simge, simge rengi, konum, stüdyoya not ve elle doldurulacak "Hazırlayan", "Teslim tarihi" ve "Telif kontrolü yapıldı" alanları. E-posta adresi föyde yer almasın.
3. Önizleme sitedeki çizim koduyla, vektör olarak oluşturulsun. Altında "Temsilidir; baskı dosyası değildir. Son tasarım stüdyoda hazırlanır." yazsın.
4. Uzun yazı ve not tek sayfaya sığsın; tarayıcının adres, tarih ve sayfa bilgisi föye basılmasın. Önerilen dosya adı talep numarasını içersin (ör. Dropix-Tasarim-T-000123).
5. Föyü yalnızca tasarım taleplerini görme yetkisi olan roller açabilsin.
6. Testler: föy alanlarının doğru dolması, e-posta adresinin bulunmaması, yazı ve notta HTML'in düz metin kalması, düğmenin yalnızca tasarım taleplerinde görünmesi.

**S — Style (Biçim):**
Mevcut tasarım dili kullanılır; yeni kütüphane eklenmez. Siyah beyaz yazıcıda da okunur, sade bir iş belgesi görünümü.

**T — Tone (Üslup):**
Deneyimli bir baskı atölyesi yöneticisi ve front-end geliştirici gibi davran. Metinler kısa ve net Türkçe olsun.

**A — Audience (Kitle):**
Tasarım talebini üretime hazırlayan stüdyo çalışanları.

**R — Response (Çıktı):**
- Föyün alanları ve düzeni.
- Değişen dosyalar.
- Tek sayfaya sığma kontrolünün yöntemi.
- Testlerin ve check_data.py'nin sonucu.

**Kabul kriterleri:** Föy istenen bütün alanları içeriyor, gönderenin e-posta adresini içermiyor, HTML düz metin kalıyor; düğme yalnızca tasarım taleplerinde görünüyor ve föyün verisi yalnızca Mesajlar ekranı açık rollere veriliyor. Satır yükseklikleri toplamı 296 mm; en uzun not (500 karakter) ve ad (80 karakter) hesapla kutularına sığıyor. 154 otomatik test geçti; check_data.py: mantık 23/23, gerçekçilik 4/4. Yazdırma penceresinde görüldü; tek sayfa, adres ve tarih basılmıyor.

**Sonuç notu:** Föy, veritabanı değişikliği ve yeni kütüphane olmadan CRM'in mevcut mesaj verisinden oluşturuluyor. Notta 14'ten fazla satır varsa satırlar "/" ile birleştiriliyor, metin kısaltılmıyor.

---

## İSTEM 31 · README'nin yeni ekran görüntüleriyle güncellenmesi
**Parça:** Dokümantasyon · **Araç:** Claude Code · **Tarih:** 24.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):**
README'deki ekran görüntüleri eski marka adını ve logoyu gösteriyordu. docs/screenshots/ klasörüne Dropix'in güncel hâlinden dokuz görsel eklendi: ana-sayfa-masaustu.png, ana-sayfa-mobil.png, site-asistan.png, asistan-tasarim.png, crm-analiz.png, crm-segmentler.png, crm-tasarim-talebi.png, masaustu-uygulama.png, masaustu-simge.png. asistan-tasarim ve crm-tasarim-talebi README'de henüz yer almıyor.

**O — Objective (Amaç):**
1. README'nin ekran görüntüleri bölümünü dokuz görselle güncelle. Sıra müşteri yolculuğunu izlesin: site, asistan sohbeti, "Tasarımını anlat" önizlemesi, CRM'de tasarım talebi ve iş föyü düğmesi, analiz, segmentler, masaüstü uygulaması ve simgesi.
2. Her görsele kısa bir başlık ve görselde gerçekten görüneni anlatan Türkçe alt metin yaz.
3. README'nin özellik listesini, kurulum adımlarını, klasör yapısını ve test sayısını projenin bugünkü hâliyle karşılaştır; eski ya da eksik bilgileri düzelt.
4. Görseller, görünüşü ve piksel boyutu değişmeden kayıpsız küçültülsün. Kullanılmayan görsel ve kırık bağlantı kalmasın.

**S — Style (Biçim):**
README'nin mevcut düzeni ve başlık yapısı korunur.

**T — Tone (Üslup):**
Deneyimli bir teknik yazar gibi davran: kısa, açık ve yalnızca projede var olanı anlatan Türkçe.

**A — Audience (Kitle):**
Projeyi GitHub'da inceleyen ve kendi bilgisayarında kurmak isteyen kişiler.

**R — Response (Çıktı):**
- Görsel tablosu: dosya, piksel boyutu, dosya boyutu (önce/sonra).
- README'de düzeltilen bilgiler (önce/sonra).
- Bağlantı kontrolünün ve testlerin sonucu.

**Kabul kriterleri:** Dokuz görsel README'de istenen sırada, başlık ve alt metinle yer alıyor; toplam boyut 2.548 KB'tan 1.925 KB'a indi, piksel boyutları ve bütün pikseller aynı. Kırık yerel bağlantı ve kullanılmayan ekran görüntüsü yok; 154 otomatik test geçti, check_data.py: mantık 23/23, gerçekçilik 4/4.

**Sonuç notu:** README'de Python sürümü, veri kontrolü ve test sayıları, tasarım talebi özellikleri ve klasör yapısı güncellendi. Görseller yalnızca yeniden sıkıştırıldı, içerikleri değişmedi.
