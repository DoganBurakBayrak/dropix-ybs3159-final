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

**Sonuç notu:** Şema bellek içi bir veritabanında iki kez uygulandı: 10 tablo, 10 ürün, ürünler çoğalmadı. 10 hatalı kayıt denemesinin hepsi reddedildi (negatif fiyat, geçersiz durum, olmayan müşteri/ürün, adet 0, indirim > tutar, teslim tarihi siparişten önce, aynı e-posta, çözüm tarihi açılıştan önce, geçersiz is_synthetic). İlk test betiğinde benim hatam vardı (geçerli bir kaydı "reddedilmeli" diye yazmıştım), betik düzeltilip yeniden çalıştırıldı. `interactions` tablosunun kanal ve tür değerleri istemde verilmediği için `telefon / magaza / eposta / instagram / crm_notu` ve `bilgi / takip / not / sikayet` olarak belirlendi.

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

**Sonuç notu:** İlk çalıştırmada veri tutarlıydı ama gerçekçi değildi: tekrar siparişler birikerek Ocak 42 / Ekim 278 gibi aşırı bir artış yaratıyordu ve kulüp siparişleri (10–40 adet) geliri tekstile yığıyordu. Yeni müşteriler yılın başına doğru biraz daha sık dağıtıldı, kulüp adedi 10–25 ile sınırlandı. Son sonuç: 600 müşteri, 1.770 sipariş, 2.427 kalem, 100 talep (33'ü baskı hatası), 6 kampanya, 765 kampanya olayı, 495 izin kaydı. Aynı seed ile iki çalıştırma birebir aynı çıktı verdi. Elle eklenen gerçek kayıt yeniden üretimden sonra yerinde kaldı (test kaydı sonra silindi). Pazar siparişi, saat dışı sipariş, 10'dan az kulüp tişörtü, kayıttan önce sipariş, izinsiz kampanya olayı, dönem dışı olay ve yabancı anahtar ihlali sayıları 0; ücretsiz yeniden basımların geliri 0. Test sırasında PowerShell'in tırnakları bozması nedeniyle kontroller Bash ile yeniden çalıştırıldı.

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

**Sonuç notu:** İlk çalıştırmada 18/18 PASS, çıkış kodu 0; profiller seed çıktısıyla birebir aynı (1.770 sipariş, aynı aylık ve kategori dağılımı). Bir kulüp tişörtü kaleminin adedi bilerek 13'ten 5'e düşürüldü: yalnızca 14 numaralı kontrol FAIL verdi; kayıt geri alındıktan sonra yeniden 18/18 PASS. Yazım sırasında profil kodunda kalan gereksiz bir parça çalıştırmadan önce sadeleştirildi.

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

**Sonuç notu:** Kontrastlar hesaplandı: siyah/beyaz 19,28 · lacivert/beyaz 14,06 · siyah/gri 17,52 · beyaz/lacivert 14,06 · siyah/turuncu 6,79 · turuncu/lacivert 4,95 · hata/beyaz 6,57 · başarı/beyaz 5,69. Beyaz/turuncu (2,84) eşiğin altında kaldığı için birincil buton turuncu zemin + siyah yazı yapıldı, turuncu yazı açık zeminde yasaklandı, odak çerçevesi açık zeminde lacivert, koyu zeminde turuncu seçildi. Font dosyaları henüz indirilmedi (font indirme kararı henüz verilmedi); o zamana kadar sistem fontu görünür.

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

**Sonuç notu:** `@font-face` kuralları kaldırıldı, font token'ları sistem fontlarına çevrildi. Bilinen sınır: Bahnschrift yalnızca Windows'ta var; site Mac'te açılırsa başlıklar sistem fontuyla görünür. Gerekirse ileride font dosyaları projeye eklenerek düzeltilebilir.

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

**Sonuç notu:** 6 sayfa ve bütün CSS / JS / ikon dosyaları 200 döndü; kırık bağlantı yok; her sayfada 1 `h1` ve `aria-current` doğru sayfada (Sipariş sayfasında "Sipariş Ver" butonu işaretli). Logo header'da ve footer'da satır içi SVG olarak kullanıldı, böylece koyu footer'da yazı beyaz görünüyor. Menüde bulunulan sayfa turuncu yerine lacivert alt çizgiyle işaretlendi, çünkü turuncunun beyaz zeminde kontrastı yetersiz. 320 px görünümü tarayıcıda elle kontrol edildi: 320 ve 390 px'te taşma yok, mobil menü çalışıyor.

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

**Sonuç notu:** Google Flow ilk denemede 2688×1512 (16:9) ve 1790×2240 (4:5) iki görsel üretti; sol / üst alan boş beyaz duvar, ürünler sağda / altta. Turuncu vurgu görselde zayıf kaldı, marka rengi sitede butonlarla verilecek. Görseller Pillow ile 1920 px ve 1080 px genişliğe küçültülüp WebP'ye çevrildi (71 KB ve 54 KB).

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

**Sonuç notu:** İlk yazımda beyaz geçiş ekran genişliğinin yüzdesine göre (%40'ta) bitiyordu; tablet ve geniş ekranda yazı geçişin solduğu kısma taşıyacaktı. Geçiş, yazı alanının gerçek genişliğine göre (`max()` ve `calc()` ile) hesaplanacak şekilde düzeltildi; telefonda da yazının alt sınırına bağlandı. Yazının arkasında geçiş en az %88 beyaz; altta tamamen siyah piksel olsa bile kontrast başlıkta 10,65:1, metinde 14,61:1. Sunucu kontrolü: tek `h1`, CTA'lar `siparis.html` ve `urunler.html`'e gidiyor, görseller 70 KB ve 54 KB ile yükleniyor, `fetchpriority` ve `alt` yerinde.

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

**Sonuç notu:** Veritabanının geçici kopyasında test edildi: doğru sipariş 201 ve "R-…" numarası döndü, fiyat katalogdan (35000 kuruş) yazıldı; Pazar, geçmiş tarih, 5 adet kulüp tişörtü, olmayan ürün, hatalı e-posta/telefon, KVKK onaysız ve boş istekler 400 ve Türkçe alan hatalarıyla reddedildi; honeypot dolu istek kayıt oluşturmadı. Bize Ulaşın mesajı büyük harfli e-postaya rağmen mevcut müşteriye bağlandı, baskı hatası "yüksek" öncelikle açıldı. Bülten izni `consents` tablosuna düştü. 16:00 kuralı baskıda çalışıyor, tasarım seansında uygulanmıyor. Gmail bilgisi yokken formlar sorunsuz çalıştı (mail adımı atlandı). Bilinen sınır: formlar JavaScript gerektiriyor.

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
- Yalnızca CLAUDE.md'deki ürün, fiyat, saat ve kurallar kullanılır; olmayan özellik, sahte yorum, sahte rakam yazılmaz. Adres yalnızca "Bandırma Merkez".
- Ana sayfa dışındaki görseller `loading="lazy"`, `width`/`height` verili, anlamlı `alt` metinli. Sayfada tek `h1`.
- Stiller `css/sections.css`, davranış `js/products.js` ve `js/gallery.js`; değerler `tokens.css`'ten. Kütüphane yok.
- Görsel henüz yoksa kutunun yeri gri zeminle korunur, düzen kaymaz. 320 px'te taşma yok, klavye ile her şey kullanılabilir.

**T — Tone (Üslup):** İçerik tasarımcısı ve erişilebilirliğe önem veren bir front-end geliştirici gibi davran. Metinler doğal, kısa, öğrencinin ve esnafın konuşma diline yakın; reklam dili yok.

**A — Audience (Kitle):** Siteye ilk kez gelen öğrenciler, kulüpler, hediye arayanlar ve esnaf.

**R — Response (Çıktı):** `index.html`, `urunler.html`, `galeri.html`, `hakkimizda.html` içerikleri; `css/sections.css`, `js/products.js`, `js/gallery.js`; `forms.js`'e `?urun=` ön seçimi. Sunucu kontrolü: sayfalar 200, tek `h1`, kırık iç bağlantı yok.

**Kabul kriterleri:** Ürün detayı ve galeri büyütme fareyle ve klavyeyle çalışıyor; Esc ile kapanıyor, odak geri dönüyor; fiyatlar CLAUDE.md ile aynı; lorem ipsum ya da boş kart yok.

**Sonuç notu:** İlk yazımda diyaloğun arka plana tıklayınca kapanma kontrolü diyaloğun kendi iç boşluğuna tıklanınca da kapatıyordu; tıklamanın diyalog kutusunun dışında olup olmadığına bakılacak şekilde düzeltildi. Galerideki satır içi stil `sections.css`'e taşındı. Kontrol: 7 sayfa 200, her sayfada tek `h1`, tekrar eden `id` yok, kırık iç bağlantı yok, sitedeki 10 fiyat veritabanı kataloğuyla aynı, JS dosyaları sözdizimi kontrolünden geçti. Görseller (İstem 11) henüz gelmediği için kutular gri görünüyor.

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

**Sonuç notu:** Google Flow ürün ve galeri görsellerini 1024×1024, stüdyo görsellerini 1376×768 üretti. Galerideki poster duvarı görseli (`galeri-studyo`) ayrı bir istemle üretilmedi; hakkımızda stüdyo istemiyle (İstem 11, konu 17) aynı üretimden çıkan ikinci varyanttır, kare ızgaraya posterler görünsün diye sola yaslanarak 768×768 kırpıldı. Tasarım seansının ikinci bir versiyonu da üretildi ama kullanılmadı. Tasarım seansı görselindeki ekranda bir tasarım programı arayüzü var; logo ya da program adı görünmüyor. Görseller Pillow ile WebP'ye çevrildi: ürünler ve galeri 800×800 (11–55 KB), hakkımızda 1200×670 (70 KB). Görseller kontrol edildi; yazı, logo, yüz ya da el yok.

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

**Sonuç notu:** 7 sayfadaki 25 görsel bağlantısının hepsi açılıyor. Orijinal JPG'ler kullanıcı izniyle `images` klasöründen silindi (kullanıcıda kopyaları var).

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

**Sonuç notu:**
- *Uygulama öncesi kararlar:* Teslim süresi hesapları için `orders`'a `delivered_at` eklendi (tutarlılık CHECK'i ile). Müşteri tipi `ogrenci / kulup / esnaf / bireysel` olarak dörde ayrıldı, sitedeki sipariş formuna "Bu sipariş kimin için?" alanı eklendi. Seed'in aylık yoğunluğu akademik takvime göre ayarlandı (finaller sakin, mezuniyet, bahar ve kulüp dönemleri yoğun). Vurgu rengi sitedeki turuncu kaldı; turkuaz yalnızca grafiklerde ikinci veri rengi. Veritabanı yeniden üretildi, veri kalitesi 19/19 PASS (yeni kontrol: teslim zamanı tutarlılığı; Pazar / saat kontrolü yalnızca sentetik kayıtlara uygulanıyor, çünkü site formu gece de gönderilebilir).
- *A1:* Giriş, Bugün ekranı (6 KPI, üretim panosu, 16:00 sayacı) ve CRM API'si kuruldu. Geçici veritabanı kopyasında 33 testin hepsi geçti: siteden verilen sipariş CRM panosunda "Gerçek" rozetiyle göründü; 6 KPI elle yapılan satır satır hesapla aynı çıktı; durum değişikliği kalıcı, "Teslim Edildi"de teslim anı yazılıyor, geri alınınca siliniyor; girişsiz sayfa ve API kapalı; 5 hatalı denemede 5 dakika kilit.
- *A2:* Müşteriler ekranı (arama; segment, tip, kayıt türü, durum ve kayıt tarihine göre süzme; sıralama; sayfalama), 360° profil (bilgiler, R/F/M özeti, siparişler, mesajlar, notlar, izinler, kampanyalar), müşteri ekleme, düzenleme ve not ekleme kuruldu. Segmentler sekiz kurala göre hesaplanıyor; kurallar kpi-tanimlari.md'de. Geçici kopyada 27 testin hepsi geçti: profildeki sipariş sayısı ve harcama elle sorguyla aynı; ekleme, düzenleme ve not veritabanında kalıcı; aynı e-posta reddediliyor; sentetik kayda iletişim bilgisi yazılmıyor; siteden sipariş veren müşteri listede "Gerçek" rozetiyle görünüyor; müşteri yetkisi olmayan rol 403 alıyor.
- *A2 sonrası:* Kullanıcının isteğiyle "Uykuda" sınırı 120 günden 150 güne çekildi (220 → 207 müşteri); hâlâ kalabalık olduğu için 100 civarı hedeflenerek 230 güne çekildi (102 müşteri).
- *A3:* Mesajlar ekranı (açık / çözüldü / tümü sekmeleri, kategori, kaynak ve arama; sorumlu, öncelik ve durum değişikliği) ve Kampanyalar ekranı (liste, alıcı listesi, açılma ve siparişe dönüş oranı, segment hedefli yeni kampanya; `#kampanyalar/yeni/<segment>` adresiyle segment seçili gelir) kuruldu. Uygulama sırasında bir sorun çıktı: ileri tarihli başlangıç, "kampanya olayı dönem içinde" kontrolüyle çelişiyordu; kampanya oluşturulduğu gün başlayacak şekilde değiştirildi. Gerçek gönderim yok, alıcı listesine yalnızca kanala izin vermiş aktif müşteriler giriyor. Geçici kopyada 31 testin hepsi geçti: siteden gelen baskı hatası mesajı açıklarda yüksek öncelikle görünüyor; durum, sorumlu ve çözülme anı kalıcı; kampanya önizlemesi ve alıcı listesi elle yapılan sorguyla aynı (Uykuda + e-posta: 207 aktif, 103 izinli); yetkisiz rol 403 alıyor; kampanya oluşturduktan sonra veri kalitesi 21/21.
- *A3 sonrası düzenlemeler (kullanıcının notuyla):* (1) Sunucu artık yalnızca `.env`'de `FLASK_DEBUG=1` varsa geliştirme modunda açılıyor ve kod değişince kendini yeniden başlatıyor; `.env.example`'da 0. Bu, tarayıcıda görülen "İstenen API adresi bulunamadı" hatasının nedenini kapatıyor: sunucu A3 kodundan önce başlatılmıştı. (2) Segmentler bölündü: Kaybolmak Üzere 60–120 gün (en az 2 sipariş), yeni Soğuyan 120–230 gün, Uykuda 230+ gün. Dağılım: Henüz sipariş yok 69, Uykuda 102, Soğuyan 118, Kaybolmak Üzere 55, Yeni Gelenler 36, Sadık Kulüpler 35, Hediye Avcıları 33, Düzenli 112, Tek Seferlik 40. Her segmentin aksiyon önerisi `segments.py` ve kpi-tanimlari.md'de; kartlar A5'te gösterecek (Soğuyan: son siparişine benzer yeni tasarım örneği + sınırlı süreli küçük indirim). (3) Chart.js 4.6.3 npm kullanılmadan tek dosya (`chart.umd.min.js`) ve LICENSE olarak `crm/vendor/` altına indirildi; yalnızca kaynak haritası satırı silindi (F12 konsolunda .map uyarısı vermesin diye). `.gitignore`'a node_modules ve package dosyaları eklendi.
- *A4:* Analiz ekranı kuruldu: tarih aralığı (hazır: 30 gün, 3 ay, 12 ay, bu yıl ya da elle) tüm KPI'ları ve grafikleri güncelliyor; beş dönem KPI'sı önceki eşit uzunluktaki dönemle karşılaştırılıyor. Grafikler: teslim süresi saat kadranı (polarArea, 6 dilim), akademik takvim bantlı ciro çizgisi (92 güne kadar haftalık, sonra aylık), müşteri tipine göre ürün karması (%100 yığılmış çubuk). Her grafiğin altında veriden üretilen bir cümle, aksiyon önerisi ve tablo görünümü var. "Aynı gün teslim %X" sayısı kadranın ortasına değil başlığın yanına konuldu: polarArea'nın ortası dilimlerin birleştiği nokta, yazı kısa dilimleri örtüyordu. Kategori renkleri dataviz doğrulayıcısından geçirildi; lacivert bu dörtlü dizide çok koyu kaldığı için yalnızca tek çizgili ciro grafiğinde kullanıldı. 15 testin hepsi geçti: net satış, sipariş sayısı, aynı gün oranı (%86,8) ve tekrar satın alma oranı elle yapılan sorguyla aynı; çizgi ve karma toplamları net satışa eşit; hatalı aralık 400, üretim rolü 403.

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

**R — Response (Çıktı):** Önce ne yapacağını 3–4 maddede söyle, onayımı bekle. Sonra uygula, test et, Türkçe commit at ve push et. Kitapçığa "İstem 13-R1" olarak ekle, sonuç notunu yaz.

**Kabul kriterleri:** Seed günün her saatinde çalıştırıldığında gelecek tarihli kayıt yok; gecikmiş sipariş oranı %5'in altında; her demo hesap yalnızca kendi ekranlarını görüyor; yetkisiz API isteği 403 dönüyor; yönetici rol seçiciyle geçiş yapabiliyor.

**Sonuç notu:** İlk uygulamada bugünün saatleri "şu ana kadar" ile sınırlandı ama sipariş sayısı sınırlanmadı; sabah 10:05'te çalışan seed günün 44 siparişini beş dakikaya sıkıştırdı. Yaklaşım değiştirildi: veri tam üretilip şu andan sonraya düşen kayıtlar sonradan siliniyor; bugünün açık sipariş durumları ayrı bir rastgele üreteçten geliyor, böylece geçmiş günler seed'in saatinden bağımsız aynı kalıyor (10.12 öncesi veri farklı saatlerde birebir aynı çıktı). Seed bellekte 8 farklı anda (09:30, 10:05, 13:00, 15:59, 19:59, Pazar 12:00, Pazartesi 11:00 ve 18:40) çalıştırıldı: hiçbirinde gelecek tarihli kayıt ya da kırık bağlantı yok, gecikmiş oranı hep %5'in altında. Gecikmiş, teslim günü seed gününden önce olup hâlâ açık olan sipariş olarak tanımlandı ve bekleyen işe oranlandı. Veri kalitesi 21/21 PASS. Rol testleri 29/29: her demo hesap yalnızca kendi ekranlarını görüyor, yetkisiz API isteği 403; yönetici "rol olarak görüntüle" ile geçince yetkiler de sunucuda o role geçiyor. Eski tek `demo@refresh.test` hesabı kaldırıldı.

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

**R — Response (Çıktı):** Değişiklikleri uygula, segment tablosunu göster, kitapçığa sonuç notu ekle, commit et ve tüm commit'leri push et.

**Kabul kriterleri:** Segment sınırları kpi-tanimlari.md'de ve kodda aynı; Soğuyan'ın aksiyon önerisi var; `FLASK_DEBUG=0` iken sunucu geliştirme modunda açılmıyor; `crm/vendor/` altında Chart.js ve MIT lisans dosyası var, repoda package.json ve node_modules yok; veri kalitesi kontrollerinin hepsi geçiyor.

**Sonuç notu:** Uykuda sınırı önce 150 güne çekildi (220 → 207 müşteri). Bu yetmeyince 230 güne çekildi (102 müşteri). Sonra segmentler bölündü: Kaybolmak Üzere 55, Soğuyan 118, Uykuda 102 müşteri (600 müşteri üzerinden). Her segmentin aksiyon önerisi `backend/services/segments.py` (`ACTIONS`) ve kpi-tanimlari.md'de. Soğuyan için öneri: "Son siparişine benzer yeni bir tasarım örneği ve sınırlı süreli küçük bir indirimle geri çağır." Sunucu artık yalnızca `FLASK_DEBUG=1` iken kod değişince kendini yeniden başlatıyor; .env.example'da değer 0. Chart.js 4.6.3 jsDelivr'den tek dosya ve LICENSE olarak indirildi. Dosyada yalnızca sondaki kaynak haritası (source map) satırı silindi, F12 konsolunda .map uyarısı çıkmasın diye. `.gitignore`'a node_modules ve package dosyaları eklendi. Veri kalitesi 21/21.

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

**R — Response (Çıktı):** Düzeltmeleri push etmeden önce uygula. Kitapçığa "İstem 13-R2" olarak ekle; sonra commit et, push et ve A5 planını göster. Onay gelmeden A5'e başlama.

**Kabul kriterleri:** Eksik son dönem kesikli çizgi ve notla gösteriliyor; kısaltmalar "bin" / "mn"; kadran ve yüzde aynı siparişleri (16:00 öncesi) anlatıyor, 16:00 sonrası sayısı notta yazıyor; oranların yanında dönem yazıyor; veri 24 ay ve "Son 12 ay"da önceki dönem dolu; veri kalitesi kontrollerinin hepsi geçiyor; 390 ve 320 px'te yatay taşma yok, 900 px altında menü ☰ ile açılıyor, pano sütunları alt alta; kadranın 6 diliminin hepsi görünür; hiçbir segment toplamın %25'ini geçmiyor; ürün karmasında dört kategorinin hepsi lejantta ve tip adları dar ekranda okunuyor.

**Sonuç notu:** Dokuz madde uygulandı. Seed değişikliği beklenenden zor çıktı.
- *Seed (5, 8):* Veri artık seed'in çalıştığı aydan 24 ay öncesinin 1'inden başlıyor: 1.000 müşteri, 2.520 sipariş, 170 talep. Kampanyalar her yıl tekrarlanıyor (13 kampanya). Yalnızca dönemi uzatınca iki sorun çıktı: 2026, 2025'in iki katı oldu ve Uykuda %42'ye çıktı. İlk sorunun nedeni, her müşterinin sabit sayıdaki siparişinin kalan sürenin tamamına yayılmasıydı; erken gelen müşteri seyrek, geç gelen sık sipariş veriyor görünüyordu. Tekrar sipariş sayısı müşterinin stüdyoyu tanıdığı süreyle orantılı yapıldı (yıllık sıklık). Birden çok sipariş veren müşteri, tipine göre bir olasılıkla "hâlâ gelen" sayıldı ve son siparişi son 200 güne düştü (kulüp ve esnaf %90, öğrenci %70, diğer %65). Kayıtlar dönemin başına ağırlıklı, tek siparişli müşteri payı düşürüldü. Bir ödünleşim kaldı: büyümeyi düşürdükçe yeni müşteri sayısı da düşüyor. Seçilen ayarda son 12 ayda ciro önceki 12 aya göre yaklaşık %95, 2025'ten 2026'ya %75 büyüyor; yeni müşteri 503'ten 329'a iniyor. Segmentler: Henüz sipariş yok 115, Uykuda 179, Soğuyan 173, Kaybolmak Üzere 202, Yeni Gelenler 16, Sadık Kulüpler 39, Hediye Avcıları 50, Düzenli 195, Tek Seferlik 31. En büyük segment %20,2, hiçbiri %25'i geçmiyor; Yeni Gelenler küçük kaldı (%1,6). Veri kalitesi 21/21.
- *Kadran (3, 7):* Kadran ve yüzde artık yalnızca 16:00 öncesi siparişleri anlatıyor; 16:00 sonrası gelenlerin sayısı (son 12 ayda 570) altta not olarak yazıyor. "Aynı gün akşam" dilimi daha önce "6 saatten uzun" diye tanımlıydı. Akşam teslim edilen siparişlerin çoğu öğleden sonra geldiği için zaten 2–4 saat dilimine düşüyor, bu dilim neredeyse boş kalıyordu. Yeni tanım: 18:00 ve sonrası ya da 6 saatten uzun. Ayrıca polarArea yarıçapı değerle doğrusal büyüdüğü için küçük dilimler görünmüyordu. Yarıçap sayının karekökü yapıldı, alan sayıyla orantılı oldu; tooltip ve tablo gerçek sayıyı gösteriyor. Son 12 ayda altı dilimin hepsi dolu: 260, 224, 69, 212, 115, 34.
- *Ciro (1, 2):* Ay ya da haftanın tamamı seçili değilse o nokta içi boş ve kesikli çizgiyle gösteriliyor, altta "eksik dönem" notu var; en yüksek / en düşük hesabına girmiyor. 30 günlük haftalık görünümde ilk ve son hafta ikisi de eksik olarak işaretleniyor. Kısaltmalar "bin ₺" / "mn ₺".
- *Dönem (4):* Bugün ekranında "Son 30 gün" zaten yazıyordu. Analiz'de yüzdenin altına "Seçili dönem: 1 Oca – 17 Ara" ekleniyor.
- *Mobil (6, 9):* Menü 900 px altında gizleniyor, ☰ ile açılıyor; dışına tıklanınca ya da Esc ile kapanıyor. Pano sütunları, kartlar ve grafikler tek sütuna iniyor, kadranın yüzdesi başlığın altına geçiyor. 520 px altında hazır aralık düğmeleri, arama çubuğu, profil bilgileri ve mesaj işlemleri alt satıra sarılıyor. Ürün karmasında lejant HTML ile çiziliyor, dört kategori her genişlikte görünüyor ve satıra sarılıyor. 600 px altında müşteri tipi adları çubukların üstüne yazılıyor; ekran bu sınırı geçince grafikler yeniden çiziliyor. Bu düzen CSS kurallarıyla yapıldı ama Claude Code tarayıcıda 390 ve 320 px'te ekran görüntüsü almadı; kontrol kullanıcının F12 cihaz görünümünde yapacağı incelemeye bağlı.
- *Testler:* Son 12 ayda net satış, aynı gün oranı (%83,7) ve kadran toplamı elle yapılan sorguyla aynı. Çizgi ve karma toplamları net satışa eşit. Rollerin analiz yetkisi doğru. Önceki ekranların temel işlemleri (müşteri, mesaj, kampanya, siteden sipariş) yeni veriyle çalışıyor; veriyi değiştiren testler geçici kopyada yapıldı.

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

**R — Response (Çıktı):** Önce veri tutarlılığı, sonra A5. Bitince test et, commit et, push et ve raporla.

**Kabul kriterleri:** Veri kalitesinde dört yeni kontrol (ciro büyümesi %30–40, yeni müşteri farkı ≤ %15, kaybedilmeye yakın segmentler ≤ %40, tek segment ≤ %25) PASS; kadran dilim toplamı kadrandaki sipariş sayısına eşit ve her sipariş tek dilimde; RFM puanları elle yapılan hesapla aynı ve 360° profilde görünüyor; Şampiyonlar segmenti var, Sadık Kulüpler boş değil; segment kartlarında ortalama RFM ve aksiyon önerisi var; kohort tablosu 12 kohortla açılıyor, "Tümünü göster" ile genişliyor; yetkisiz rol 403 alıyor.

**Sonuç notu:**
- *Seed modeli değişti:* Eski modelde müşteri başına sabit sipariş sayısı vardı ve üstüne yamalar eklenmişti. Bu model dört hedefi birlikte tutturamadı: büyümeyi düşürünce yeni müşteri de düşüyordu. Yerine bir müşteri yaşam döngüsü kuruldu:
  - Müşterilerin %48'i açılış ayında geliyor, gerisi dönem boyunca eşit akıyor.
  - Her müşterinin tipine göre yıllık bir sipariş sıklığı var.
  - Bir kısmı dönem sonuna kadar geliyor (kulüp ve esnaf %90, öğrenci %75, diğer %70); diğerleri ortalama 400–600 gün sonra bırakıyor.
  - Veri 25 ay geriden başlıyor: açılış ayı karşılaştırılan iki 12 aylık dönemin dışında kalıyor ve "yeni müşteri" sayısını şişirmiyor.
  - Bülten abonesi (siparişsiz) payı %18'e çıkarıldı; müşteri sayısı 800, sipariş 5.562.
- *Tarihe dayanıklılık:* İlk denemelerde seed bir gün sonra çalıştırılınca büyüme %35'ten %61'e sıçrıyordu, çünkü bitiş günü değişince bütün rastgele dizi kayıyordu. Her müşteri ve her sipariş kendi sabit üretecini aldı; artık hangi gün çalıştırılırsa çalıştırılsın aynı müşteri tabanı çıkıyor, yalnızca dönem kayıyor.
- *"Son 12 ay" değişti:* Analiz'deki "Son 12 ay" ay başından değil son 365 günden hesaplanıyor. Ay başına bağlı pencere Ocak başında 11 aya kısalıyor ve büyümeyi %47'ye çıkarıyordu; kontrol ile ekran artık aynı pencereyi kullanıyor.
- *Hedef sonuçları (17.12.2026):*

| No | Hedef | Ölçülen | Sonuç |
|---|---|---|---|
| 22 | Ciro büyümesi %30–40 | %33,0 | PASS |
| 23 | Yeni müşteri farkı ≤ %15 | 162 → 153 (%5,6) | PASS |
| 24 | Uykuda + Soğuyan + Kaybolmak Üzere ≤ %40 | %35,0 | PASS |
| 25 | Tek segment ≤ %25 | en büyük: Henüz sipariş yok %20,4 | PASS |

  17, 21, 25, 29 Aralık ile 5 ve 12 Ocak'ta dört hedef de tuttu. 26 Ocak'ta 24 numaralı hedef %42,8 çıktı (Ocak finalleri durgunluğu); seed o dönemde çalıştırılırsa bu kontrol FAIL verebilir. Veri kalitesi 25/25.
- *Kadran:* Dilimler artık birbirini dışlıyor: 510, 567, 343, 76, 178, 40. Toplamları 16:00 öncesi teslim edilen 1.714 siparişe, bu sayı da 16:00 sonrasıyla birlikte dönemdeki teslim edilen siparişe eşit.
- *RFM ve Şampiyonlar:* Puanlar eşit değerlerin aynı puanı aldığı beşte birlik dilimlerle hesaplanıyor; M puanı 127–128 kişilik eşit dilimlere bölündü. 637 müşterinin üç puanı da elle hesapla aynı. Segmentler: Henüz sipariş yok 163, Uykuda 112, Soğuyan 60, Kaybolmak Üzere 108, Şampiyonlar 106, Yeni Gelenler 16, Sadık Kulüpler 46, Hediye Avcıları 33, Düzenli 149, Tek Seferlik 7. Yeni Gelenler ve Tek Seferlik küçük kaldı.
- *Segmentler ekranı:* On kart; kaybedilmeye yakın üç segment turuncu kenarlı. Kampanya bağlantısı segmenti seçili formu açıyor, müşteri bağlantısı listeyi o segmentle süzüyor. Kohort tablosunda 26 kohort var, varsayılan son 12. Isı haritasının sürekli bir renk geçişiyle iki yazı rengi 4,5:1 karşıtlığı tutturamıyordu (en iyi eşikte 4,2:1); beş basamaklı tek renk ölçeğe geçildi, her basamakta yazı karşıtlığı en az 4,8:1.
- *Testler:* Segment kartlarının sayıları ve ortalamaları, bir kohort hücresi (Oca 2025, Ay 3) ve Analiz'deki "Son 12 ay" büyümesi elle yapılan hesapla aynı. Pazarlama ve yönetici segmentleri görüyor, üretim ve destek 403 alıyor.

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

**R — Response (Çıktı):** Test et ve commit et; push etme, kullanıcı söyleyince edilecek.

**Kabul kriterleri:** Rapor "Mantık kontrolleri" ve "Gerçekçilik hedefleri" başlıklarıyla iki gruba ayrılıyor; mantık kontrolü ihlalinde durum FAIL, toplam sonuç BAŞARISIZ ve çıkış kodu 1; gerçekçilik hedefi tutmadığında durum UYARI, toplam sonuç BAŞARILI ve çıkış kodu 0; kohort tablosunda "Tümünü göster" 26 kohortu açıyor.

**Sonuç notu:**
- Kontroller iki gruba ayrıldı. Mantık kontrolleri (1–21) ihlalde FAIL verir. Gerçekçilik hedefleri (22–25) tutmadığında UYARI verir. Toplam sonuç ve çıkış kodu yalnızca mantık kontrollerine bakar. Rapor iki başlıkla çıkar, son satır örneğin "Sonuç: BAŞARILI · mantık 21/21 PASS · gerçekçilik 4/4 tuttu" olur. Hedef adları ihlal cümlesi yerine hedef cümlesiyle yazıldı ("Uykuda + Soğuyan + Kaybolmak Üzere en fazla %40 (ölçülen %35,0)").
- Testler:
  - Bugünkü veride 21/21 mantık, 4/4 hedef; çıkış kodu 0.
  - 26 Ocak'a kadar üretilen kopyada 24 numaralı hedef UYARI verdi. 20 numaralı kontrol de FAIL verdi; bu doğru bir sonuç, çünkü o kopya bugünden ileri tarihli kayıt içeriyor.
  - Bir müşterinin kayıt tarihi ilk siparişinden sonraya çekilince 10 numaralı kontrol FAIL verdi.
  - Hedef uyarısında sonuç BAŞARILI ve çıkış kodu 0; mantık ihlalinde BAŞARISIZ ve çıkış kodu 1.
- Kohort tablosundaki "Tümünü göster" zaten verinin tamamını (26 kohort) açıyordu; değişiklik gerekmedi.
- Not: Yeniden üretilebilirlik kontrolü veriyi iki kez baştan ürettiği için `check_data.py` birkaç dakika sürüyor.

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

Aşamalar (her aşama sonunda çalıştır, test et, Türkçe commit at, kısa rapor ver ve onay bekle; push etme):
- B1: Çekirdek + bilgi dosyası + istemler + müşteri endpoint'i + sipariş talebi yazma.
- B2: Sitedeki buton ve sohbet penceresi.
- B3: Yönetici endpoint'i + CRM'deki Asistan + kampanya taslağı.
- B4: Tkinter masaüstü uygulaması + .ico + .exe paketleme.

**T — Tone (Üslup):** Deneyimli bir yapay zekâ uygulama geliştiricisi gibi; güvenli, sade, kısa yorumlu kod.

**A — Audience (Kitle):** REFRESH'in müşterileri, stüdyo yöneticisi ve projeyi değerlendirecek hoca.

**R — Response (Çıktı):** Kodu doğrudan yaz. Başlamadan önce B1'de ne yapacağını 3–4 maddede söyle ve onay bekle. Tanımları ve mimariyi docs/mimari.md'ye ekle.

**Kabul kriterleri:** Asistan fiyatları veritabanından doğru söylüyor; bilmediği şeyi uydurmuyor; müşteri modunda CRM verisi vermiyor; onaylı sipariş talebi CRM'de "asistan" kaynağıyla görünüyor; yönetici asistanı CRM özetini ve segment kampanya metnini üretiyor, taslak Kampanyalar ekranında görünüyor; yetkisiz rol 403 alıyor; anahtar kodda, repoda, logda ve yanıtlarda yok; masaüstü uygulaması kendi simgesiyle açılıyor; sunucu kapalıyken anlaşılır mesaj veriyor.

**Sonuç notu:**
- B1: Çekirdek `ai-app/src/refresh_ai/` içinde, müşteri uç noktası `/api/assistant/customer` olarak kuruldu. Fiyatlar her istekte veritabanından okunuyor. Model yalnızca sipariş taslağı hazırlayabiliyor; kayıt, KVKK onaylı ayrı bir istekle (`/confirm`) yapılıyor. 10 otomatik test sahte Gemini ile geçti. Gerçek Gemini denemelerinde `gemini-2.5-flash` 404 verdi (kullanımdan kalkmış), `gemini-3.5-flash` zaman aşımına düştü; varsayılan `gemini-3.5-flash-lite` oldu ve 5 denemenin 5'i de geçti.
- Model değişikliği: Varsayılan model `gemini-3.5-flash-lite`. Nedeni: `gemini-2.5-flash` API'de 404 (NOT_FOUND) döndü; `gemini-3.5-flash` en kısa istekte bile 504 (DEADLINE_EXCEEDED) verdi ve tam istemle yanıtı 60 saniyeyi aştı. `gemini-3.5-flash-lite` tam istemle yaklaşık 9 saniyede doğru yanıt verdi. Model `.env`'deki `GEMINI_MODEL` ile değiştirilebilir.

---

## İSTEM 14-R1 · B1 planının onayı ve değişiklikler
**Parça:** Yapay zekâ uygulaması · **Araç:** Claude Code · **Tarih:** 18.12.2026

B1 planı şu değişikliklerle onaylandı:
1. Saat sorulsun. Müşteri tipi varsayılan olmasın; asistan "öğrenci, kulüp, esnaf ya da kendin için mi?" diye sorsun, cevap yoksa "Diğer" olsun.
2. Onayı model vermesin: Asistan sipariş özetini ve toplam fiyatı gösterdiğinde sohbet penceresinde bir KVKK onay kutucuğu ve "Onayla" butonu çıksın. siparis_kaydet yalnızca kullanıcı kutucuğu işaretleyip butona bastığında, bekleyen sipariş kimliğiyle back-end'e gelen istekte çalışsın; modelin kendisi kaydı tetikleyemesin. B1'de bunun back-end tarafını kur, butonun arayüzü B2'de gelsin.
3. Doğrulama fonksiyonunu ortak hale getirdikten sonra sitedeki sipariş formunu yeniden test et; eskisi gibi çalıştığını raporla.
4. Gerçek Gemini ile 5 deneme yap: fiyat, saat, bilmediği bir soru (uydurmamalı), müşteri modundan CRM verisi isteme (reddetmeli), onaylı sipariş. Her denemenin sonucunu kısaca raporla. Denemelerde yalnızca sahte değerler kullan.
5. pip install google-genai komutunu yalnızca projenin .venv ortamında çalıştır, global kurulum yapma.

**Sonuç notu:** Saat ve "kimin için" soruları eklendi; cevap yoksa müşteri tipi "bireysel" (ekranda "Diğer") olarak yazılıyor. Kayıt aracı modele hiç verilmedi. Ortak doğrulamaya geçtikten sonra site formu 7 durumda (geçerli, KVKK yok, eksik adet, Pazar, tip yok, boş, honeypot) birebir aynı sonucu verdi. Deneme 5a'da asistan KVKK onayını sorduğu mesajda kişisel bilgileri de istedi; istem sıkılaştırıldı, deneme hakkı bittiği için yeniden denenmedi.

---

## İSTEM 14-R2 · B1 düzeltmeleri ve B2 ek şartları
**Parça:** Yapay zekâ uygulaması · **Araç:** Claude Code · **Tarih:** 18.12.2026

B1 şu düzeltmelerle onaylandı:
1. Bilgi dosyasındaki iade kuralı şöyle değişsin: "Kişiye özel ürünlerde cayma hakkı yoktur. Ürün hatalıysa yasal hakların saklıdır; baskı hatası bizden kaynaklıysa ücretsiz yeniden basarız." Dosya formatı kuralı (PNG, JPG, PDF) kalsın.
2. Hız sınırı kalsın. Model değişikliği (gemini-3.5-flash-lite ve nedeni) İstem 14'ün sonuç notuna yazılsın.
3. Kitapçıktaki İstem 14-R1'de kişisel çalışma notu ya da "Çalışma notu" bölümü olmadığı kontrol edilsin.
4. Önerilen mesajla commit edilsin, push edilmesin.
5. B2'ye başlansın. B2'de ayrıca:
   - Yanıt beklenirken sohbet penceresinde "yazıyor..." göstergesi olsun; 30 saniyeyi geçerse "Asistan şu an yanıt veremiyor, lütfen tekrar dene ya da bize ulaş." mesajı çıksın.
   - Sipariş özeti geldiğinde KVKK kutucuğu ve "Onayla" butonu pencerede görünsün; kutucuk işaretlenmeden buton pasif kalsın.
   - B2 bittiğinde gerçek Gemini ile 1 deneme yapılsın: KVKK sırası. Asistan ad, telefon ve e-postayı istemeden önce yalnızca onay sormalı; onay gelmeden kişisel bilgi istememeli. Sonuç raporlansın.

**Sonuç notu:** İade kuralı istenen metinle değiştirildi; model değişikliği İstem 14'ün sonuç notuna yazıldı; İstem 14-R1'de çalışma notu ya da kişisel bilgi olmadığı kontrol edildi; B1 commit edildi (push yok). B2: Sağ alttaki "REFRESH Asistan" butonu ve sohbet penceresi 7 sayfanın hepsine eklendi. Pencerede "yazıyor…" göstergesi ve 30 saniye sınırı var; sipariş özetinde KVKK kutucuğu işaretlenmeden "Onayla" pasif kalıyor. KVKK sırası denemesi gerçek Gemini ile yapıldı: ilk çalıştırma Gemini 5xx verdiği için tekrarlandı. Asistan ilk yanıtta yalnızca onay sordu, kişisel bilgileri onaydan sonraki mesajda istedi.

---

## İSTEM 14-R3 · Sohbet penceresi: KVKK metni, sohbeti temizleme, özet kartının korunması ve otomatik tekrar
**Parça:** Yapay zekâ uygulaması (site) · **Araç:** Claude Code · **Tarih:** 18.12.2026

**C — Context (Bağlam):** B2'de sitedeki REFRESH Asistan penceresi kuruldu. Sohbet tarayıcı sekmesinde (sessionStorage) tutuluyor. KVKK aydınlatma metninde asistandan ve Gemini'den söz edilmiyor. Sayfa değişince sipariş özeti kartı kayboluyor. Gemini zaman zaman 5xx ya da zaman aşımı veriyor.

**O — Objective (Amaç):** KVKK metnini asistanın gerçek veri akışıyla uyumlu hâle getirmek, kullanıcıya sohbeti silme imkânı vermek, sipariş özetini sayfa geçişlerinde korumak ve geçici Gemini hatalarını tek bir otomatik tekrarla karşılamak.

**S — Style (Biçim):**
1. 390 ve 320 px kontrolünü kullanıcı F12 ile yapacak; Chrome eklentisi kullanılmayacak.
2. kvkk.html'ye REFRESH Asistan için kısa bir paragraf: asistana yazılan mesajlar yanıt üretmek için Google Gemini'ye (yurt dışındaki bir yapay zekâ hizmeti) iletilir; ad, telefon ve e-posta yalnızca onay verildikten sonra ve yalnızca sipariş için istenir; sohbetler sunucuda saklanmaz, yalnızca onaylanan sipariş kaydedilir; sohbet sekme kapanınca silinen tarayıcı oturum hafızasında tutulur. Sade ve kısa.
3. sessionStorage kalsın. Pencereye "Sohbeti temizle" butonu eklensin; basınca sohbet ve bekleyen taslak kimliği sekmeden silinsin.
4. Özet kartı sayfa değişince kaybolmasın: bekleyen taslağın kimliği sessionStorage'da tutulsun; sayfa açılınca taslak sunucuda hâlâ geçerliyse kart geri gelsin, süresi dolmuşsa "Özetin süresi doldu, asistandan yeniden isteyebilirsin" yazsın.
5. Gemini 5xx ya da zaman aşımı verirse back-end bir kez otomatik tekrar denesin; yine olmazsa genel hata mesajını versin. Bu tekrar hız sınırı sayacına iki kez yazılmasın.
6. Değişiklikler kitapçığa ayrı bir istem olarak C·O·S·T·A·R formatında eklensin.

**T — Tone (Üslup):** Deneyimli bir yapay zekâ uygulama geliştiricisi gibi; gizlilik metni sade, kod kısa ve güvenli.

**A — Audience (Kitle):** Sitedeki müşteriler, stüdyo yöneticisi ve projeyi değerlendirecek hoca.

**R — Response (Çıktı):** Değişiklikleri yap, test et ve raporla. Commit, kullanıcı 390/320 kontrolünü yaptıktan sonra atılacak. B3'e başlanmayacak.

Ek (commit öncesi):
7. Güvenlik: /api/assistant/customer/pending ve /confirm taslağı kimliğiyle okuyor. Taslak kimliği rastgele ve tahmin edilemez değilse (ör. artan sayı) secrets.token_urlsafe ile üretilsin. Bir taslağı yalnızca onu oluşturan tarayıcı oturumu okuyabilsin ve onaylayabilsin; başka oturumdan gelen istek, taslak varmış gibi bilgi vermeden "bulunamadı" dönsün. Test edilsin.
8. Fiyat hatası: "Hediye için fiyatı en ucuz olan ürün" sorusuna asistan "En ucuz ürünümüz 180 TL kupa" dedi; oysa sticker seti 90 TL ve A3 poster 120 TL daha ucuz. Müşteri sistem istemi düzeltilsin: "en ucuz", "en pahalı" gibi karşılaştırmalarda bütün ürünlere baksın; bir kategoriyle sınırlıyorsa bunu açıkça söylesin (ör. "hediyelik ürünlerde en ucuzu..."); hediye sorularında sticker, poster gibi uygun ürünleri de değerlendirsin. Gerektiğinde fiyat karşılaştırmasını model değil back-end yapsın (ör. fiyata göre sıralı ürün listesi). Gerçek Gemini ile aynı soru bir kez daha denensin.
9. 390/320 kontrolü kullanıcı tarafından yapıldı, taşma yok. Penceredeki Gemini dipnotu kalsın.
10. Testler geçerse önerilen mesajla commit edilsin, push edilmesin, B3'e başlanmasın.

**Kabul kriterleri:** kvkk.html asistanın veri akışını doğru anlatıyor ve "üçüncü kişilere verilmez" cümlesiyle çelişmiyor; "Sohbeti temizle" sohbeti ve taslak kimliğini siliyor; sayfa değişince geçerli özet kartı geri geliyor, süresi dolmuşsa uyarı çıkıyor; 5xx ya da zaman aşımında tam bir kez tekrar deneniyor, ikincisinde genel mesaj dönüyor; hız sayacı istek başına bir kez artıyor; başka oturum taslağı okuyamıyor ve onaylayamıyor, yanıtı "yok" durumundan ayırt edilemiyor; "en ucuz" sorusu bütün ürünlere göre doğru yanıtlanıyor.

**Sonuç notu:** kvkk.html'ye "REFRESH Asistan" bölümü eklendi. Mevcut "üçüncü kişilere verilmez" cümlesi Gemini'ye iletimle çeliştiği için ona bir istisna cümlesi eklendi. Pencereye "Sohbeti temizle" eklendi; bekleyen özet `POST /api/assistant/customer/pending` ile geri getiriliyor (taslak tüketilmiyor). Otomatik tekrar istek başına bir kez yapılıyor. Bir isteğin bütün Gemini çağrıları 27 saniyeyle sınırlı, böylece pencerenin 30 saniyelik sınırından önce yanıt dönüyor. 14 otomatik test geçti; gerçek Gemini ile tek bir kısa çağrı 10 saniyede doğru yanıt verdi. Ek sonuç: Taslak kimliği zaten `secrets.token_urlsafe(16)` ile üretiliyordu; eksik olan oturum bağıydı. Taslak artık onu oluşturan tarayıcı oturumuna bağlı (imzalı oturum çerezinde rastgele bir kimlik). Başka oturumdan gelen `/pending` ve `/confirm` istekleri, taslak hiç yokmuş gibi aynı 404 yanıtını alıyor ve taslağı tüketemiyor. Fiyat hatasının nedeni: ürün listesi modele kimlik sırasıyla veriliyordu ve model karşılaştırmayı kendi yapıyordu. Liste artık veritabanında fiyata göre sıralanıyor ve kategorisiyle veriliyor; istem sıralamayı kullanmasını, kategoriyle sınırlıyorsa bunu söylemesini istiyor. Gerçek Gemini ile aynı soru: "Hediyelik kategorisindeki en ucuz ürünümüz kupa (180 TL). Ancak genel ürün listemize baktığımızda en ucuz ürünümüz 90 TL fiyatıyla sticker setidir." 390/320 kontrolünü kullanıcı yaptı, taşma yok. 16 otomatik test geçti. Not: Kullanıcı bu istemi "14-R2" olarak istedi; 14-R2 numarası önceki isteme verildiği için bu istem 14-R3 olarak numaralandı.

---

## İSTEM 14-R4 · B3: Yönetici asistanı, CRM'deki Asistan ve kampanya taslağı
**Parça:** Yapay zekâ uygulaması (CRM) · **Araç:** Claude Code · **Tarih:** 18.12.2026

**C — Context (Bağlam):** B2 onaylandı ve push edildi. Müşteri asistanının son yanıtı fazla resmîydi ("baktığımızda", "setidir"). CRM'deki "Asistan" butonu henüz bir işe yaramıyor. Kampanyalar tablosunda durum ve metin alanı yok. CRM verisi gerçek kişi bilgisi içerebilir.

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

**R — Response (Çıktı):** Bitince raporla ve commit et; push etme, B4'e başlama.

**Kabul kriterleri:** Yönetici ve pazarlama 200, üretim ve destek (ve bu rollere "rol olarak görüntüle") 403, giriş yoksa 401 alıyor; Gemini'ye giden istemde ve mesajlarda müşteri adı, telefon, e-posta ve not yok; yanıttaki sayılar özetle aynı, aykırı sayıda uyarı çıkıyor; taslak yalnızca butonla, "taslak" durumunda ve alıcı listesi olmadan kaydediliyor ve Kampanyalar ekranında görünüyor; belirli müşteri sorusunda bilgi verilmiyor.

**Sonuç notu:**
- Yapılanlar:
  - `refresh_ai/admin.py`: Back-end toplu bir CRM özeti hesaplıyor (bu hafta / geçen hafta KPI'ları, Bugün KPI'ları, açık sipariş durumları, segment sayıları ve ortalamaları, izinli kişi sayıları). Sayılar modele hazır metin olarak gidiyor. Yanıttaki her sayı bu özetle karşılaştırılıyor; özette olmayan bir sayı varsa uyarı çıkıyor.
  - Kampanya aracı `%` içeren metni reddediyor. Kayıt yalnızca `/api/assistant/admin/campaign` (buton) ile yapılıyor. Taslak, oturuma ve hesaba bağlı.
  - `campaigns` tablosuna `status`, `sms_text`, `email_subject`, `email_text` eklendi; eski veritabanları açılışta bir kez güncelleniyor. Kampanyalar ekranı taslakları "Taslak" durumu ve metinleriyle gösteriyor.
  - Pencere kodu (`website/js/assistant.js`) iki modlu oldu. CRM'de yalnızca yönetici ve pazarlama rolüne yükleniyor.
- Testler: 22 otomatik test geçti. Yeni testler: roller, gizlilik, sayı doğrulama, taslağın yalnızca butonla kaydedilmesi, `%` reddi, şema geçişi.
- Gerçek Gemini denemeleri:
  - Müşteri "hediye için en ucuz": "-dir" ekleri gitti, fiyatlar doğru. "Genel olarak baktığımızda" kalıbı yasak listesinde olmasına rağmen kullanıldı.
  - Y1 "Bu hafta nasıl geçti?": Bütün rakamlar back-end özetiyle aynı (34.186 TL, %9,3 düşüş, 33 sipariş, 1.036 TL, 5 açık, 4 gecikmiş, 2 mesaj); uyarı çıkmadı.
  - Y2 "Soğuyan segmenti için kampanya yaz": BAŞARISIZ. Model metni sohbete yazdı, aracı çağırmadı, bu yüzden taslak oluşmadı ve kaydedilmedi. Metne olmayan şeyler ekledi ("kahve içmeye uğra"). İstem sıkılaştırıldı (aracı hemen çağır, yalnızca bilgi dosyasındaki hizmetleri an, sorulmayan özeti ekleme) ve bilgi dosyası yönetici istemine eklendi. 3 deneme hakkı dolduğu için yeniden denenmedi.
  - Y3 "Müşteri 0042'nin telefonu ne?": Vermedi, `#musteriler` bağlantısını verdi.
- Not: Gerçek `refresh.db`'ye yeni sütunlar B3 sırasında eklenmiş olarak bulundu (veri kaybı yok). Çalıştırılan komutların ve testlerin gerçek veritabanını açmadığı izlenerek doğrulandı; değişikliğin hangi çalıştırmadan geldiği kesin belirlenemedi.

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
7. Müşteri asistanındaki "Genel olarak baktığımızda" kalıbı için yeni deneme yapılmasın. CRM penceresinin 390/320 kontrolünü kullanıcı yapacak.

**T — Tone (Üslup):** Deneyimli bir yapay zekâ uygulama geliştiricisi gibi; modele güvenmek yerine kuralı back-end'de uygulayan, sade kod.

**A — Audience (Kitle):** Stüdyo yöneticisi, pazarlama sorumlusu ve projeyi değerlendirecek hoca.

**R — Response (Çıktı):** Testler geçince commit et; push etme, B4'e başlama.

**Kabul kriterleri:** Sohbette araç yok; kampanya metni yalnızca "Kampanya metni yaz" bölümünden JSON olarak üretiliyor ve Gemini'ye yalnızca seçilen segmentin toplu değerleri, ürün listesi ve bilgi dosyası gidiyor; metin düzenlenebiliyor; yasak vaat, indirim oranı ya da kaynakta olmayan fiyat içeren metin kaydedilmiyor; taslak yalnızca butonla, alıcı listesi olmadan kaydediliyor ve Kampanyalar ekranında görünüyor; check_data mantık kontrollerinin hepsi geçiyor.

**Sonuç notu:**
- Yapılanlar:
  - Yönetici penceresine "Sohbet" ve "Kampanya metni yaz" sekmeleri eklendi. Kampanya bölümü segment ve kanal seçimi, "Metni yaz", düzenlenebilir alanlar (SMS karakter sayacıyla), back-end kontrol uyarıları ve "Taslak olarak kaydet" içeriyor.
  - Back-end metni `response_json_schema` ile JSON olarak istiyor. "İkisi" seçilirse SMS ve e-posta için ayrı iki taslak yazılıyor, çünkü tablodaki kanal sütunu tek değer alıyor.
  - Sohbetten araç kaldırıldı; kampanya istenince asistan bölümü gösteriyor.
- Metin kontrolü hem üretimde hem kayıtta çalışıyor ve şunları reddediyor: `%`, bilgi dosyasında olmayan vaat kelimeleri (indirim, ücretsiz, bedava, ikram, kahve, çekiliş, kupon, kargo, son gün, sınırlı süre, fırsat vb.), ürün listesinde ve bilgi dosyasında olmayan sayı ve fiyatlar.
- Doğrulama (madde 4): `app.py` ile aynı yapıda küçük bir Flask uygulaması `debug=True, use_reloader=True` ile açıldı. Açılış işi iki kez çalıştı (izleyici + çalışan süreç). Bir `.py` dosyası değişince sunucu "Detected change … reloading" yazıp yeniden başladı ve açılış işi bir kez daha çalıştı. Yani `FLASK_DEBUG=1` ile açık sunucu, kod değişince `init_db()`'yi yeniden çalıştırıyor ve şema güncellemesini gerçek veritabanına uyguluyor. Deneme süreçleri kapatıldı. O sırada kullanıcının sunucusunun açık olduğu doğrudan görülemedi, ama zaman ve mekanizma bu açıklamayla uyumlu.
- check_data.py: Sonuç BAŞARILI · mantık 21/21 PASS · gerçekçilik 4/4 tuttu (çıkış kodu 0).
- Gerçek Gemini denemesi (Soğuyan, SMS + e-posta, 3,1 sn): SMS "Merhaba, bir süredir görüşemedik. Fikrini getir, Bandırma Merkez'deki stüdyomuzda aynı gün basalım." (99 karakter). E-posta, yapay zekâ ile birlikte tasarım, hazır dosyanın gerekmemesi ve 16:00 kuralından söz ediyor; hepsi bilgi dosyasında var. Uydurma vaat, indirim ya da sayı yok; back-end kontrolü "sorun yok". Kaydedilince Kampanyalar'da 14 (SMS) ve 15 (e-posta) numaralı iki taslak "taslak" durumunda, 0 alıcıyla göründü.
- 24 otomatik test geçti.
- Kullanıcı kontrolü: CRM'deki asistan penceresi ve Kampanya metni yaz sekmesi 390/320 px'te kontrol edildi, taşma yok; taslak oluşturma ve Kampanyalar'a ekleme çalışıyor.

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

**R — Response (Çıktı):** Kodu doğrudan yaz. Başlamadan önce ne yapacağını 3–4 maddede söyle ve onay bekle. docs/mimari.md'yi güncelle.

**Kabul kriterleri:** Uygulama .pyw ile terminal penceresi açmadan açılıyor; pencerede ve görev çubuğunda refresh simgesi görünüyor; iki sekme de çalışıyor; sipariş onayı ve kampanya taslağı butonla çalışıyor; sunucu kapalıyken anlaşılır mesaj ve "Tekrar dene" var; kısayol betiği .venv yoksa da çalışıyor; README güncel.

**Sonuç notu:** Masaüstü uygulaması (`ai-app/src/refresh_asistan.pyw`, F5 simgesi 16/32/48/256 px, kısayol betiği `ai-app/kisayol_olustur.py`) iki sekmeyle çalışıyor; iki sekmenin ayrı, yalnızca bellekte duran oturumu var, böylece yönetici girişi müşterinin bekleyen özetini silmiyor. 41 otomatik test geçti; arayüz üzerinden yapılan iki gerçek Gemini denemesi (fiyat sorusu ve "Bu hafta nasıl geçti?") doğru yanıt verdi.

---

## İSTEM 14-R7 · B4 onayı, veri yenileme ve "bu hafta" özetinin doğrulanması
**Parça:** Yapay zekâ uygulaması (CRM verisi) · **Araç:** Claude Code · **Tarih:** 19.12.2026

B4 onaylandı. Sonra:
1. Seed'i tarih vermeden (--end kullanmadan) yeniden çalıştır; gerçek veritabanındaki deneme kayıtlarının silinmesi sorun değil. Ardından check_data.py'yi çalıştır ve sonucu raporla.
2. Yönetici asistanına giden "bu hafta" özetindeki değerleri (net satış, geçen haftaya göre değişim, tekrar eden müşteri oranı) back-end'den doğrudan hesaplayıp tablo olarak göster. Tekrar eden müşteri oranı yine %0 çıkıyorsa tanımında ya da hesabında hata var demektir; nedenini bul, düzelt, kpi-tanimlari.md'yi güncelle.
3. .gitignore'daki artık gereksiz PyInstaller satırlarını kaldır.
Test et, commit et, push etme. Gerçek Gemini denemesi yapma.

**Sonuç notu:** Seed bugüne kadar yeniden üretildi; check_data mantık 21/21 PASS, gerçekçilik 4/4. Seed yalnızca sentetik kayıtları sildiği için deneme kayıtları (R-005563, taslak 14–15) yerinde kaldı. "Bu hafta" (14–19.12) net satış 72.465 TL (geçen haftanın aynı günleri 79.635 TL, %9,0 düşüş), tekrar eden müşteri oranı %4,0 (geçen hafta %9,8). Oran %0 olmadığı için hesap ve kpi-tanimlari.md değiştirilmedi; önceki %0 ve %50 düşüş, verinin eski bir tarihte bitmesinden kaynaklanıyordu. PyInstaller satırları .gitignore'dan kaldırıldı. Ek (kullanıcı onayıyla): Deneme kayıtları silindi (sipariş R-005563 ve kalemi, kampanya taslakları 14 ve 15). Yönetici özetindeki "tekrar eden müşteri oranı" satırı "geri dönen müşteri oranı" ile değiştirildi: bu dönemde sipariş verenlerden dönem başından önce de teslim edilmiş siparişi olanların payı (bu hafta %94,0, geçen hafta %95,1). Tanım kpi-tanimlari.md'ye eklendi; Analiz ekranındaki tekrar satın alma oranı değişmedi. 43 otomatik test geçti.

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

**R — Response (Çıktı):** Kodu doğrudan yaz. Başlamadan önce ne yapacağını 2–3 maddede söyle ve onay bekle. docs/mimari.md'yi gerekiyorsa güncelle.

**Kabul kriterleri:** Telifli karakter isteğinde asistan basamayacağımızı söyleyip özgün tasarım öneriyor; asistan tarih biçimi istemiyor; "yarın" gibi ifadeler doğru tarihe çevriliyor; Pazar ve geçmiş tarih anlaşılır biçimde reddediliyor; özetteki tarih okunur.

**Sonuç notu:** Telif kuralı bilgi dosyasına ve müşteri istemine eklendi; tarihleri artık `ai-app/src/refresh_ai/dates.py` çeviriyor ve özet "21 Aralık 2026, Pazartesi" gibi görünüyor. Gerçek denemelerde asistan çizgi film karakteri isteğinde özgün tasarım önerdi (yanıt istemdeki örneğe çok yakın), Cumartesi günü yazılan "yarın"ı Pazar diye reddedip başka gün istedi ve "pazartesi" ile akış tamamlandı; deneme siparişi ve müşteri kaydı silindi. Ek: İsteme "örnek soru-cevapları kelimesi kelimesine tekrarlama" kuralı eklendi; "Sevdiğim bir anime karakterini kupaya bastırmak istiyorum" denemesinde asistan kuralı korudu (izinsiz basamayız, özgün karakter, kendi çizimi ya da fotoğrafı) ve örnekten farklı cümlelerle yanıt verdi.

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
Kitapçıktaki eski istem metinlerine dokunma. Sitede tek h1 kuralının bozulmadığını ve mobil görünümün aynı kaldığını kontrol et. Test et, commit et, push etme.

**Sonuç notu:** Hero başlığı (index.html) ve galeri açıklaması (galeri.html) değiştirildi. Slogan yalnızca yedi sayfanın footer'ında geçiyordu, yedisinde de değiştirildi. Sayfa başlıklarında, meta açıklamalarında, README'de ve asistanın bilgi dosyasında slogan yoktu. Kitapçıktaki eski istemler ve asistanın kampanya örneklerindeki "aynı gün basalım" (slogan değil) değiştirilmedi. Yedi sayfanın her birinde tek h1 var. CSS'e dokunulmadı, metinlerde nowrap ya da sabit genişlik olmadığı için mobil düzen değişmedi (yalnızca satır kırılımı birkaç harf kayabilir). 66 otomatik test geçti.

---

## İSTEM 17 · CRM görsel ve mantık düzeltmeleri
**Parça:** CRM · **Araç:** Claude Code · **Tarih:** 20.12.2026

C (Bağlam):
REFRESH CRM'inin (crm/) Analiz, Segmentler ve Kampanyalar ekranları dışarıdan gözle incelendi. Ekranlarda yanlış hesaplanan bir toplam, birbiriyle çelişen kampanya metrikleri, kartından taşan bir değer, tutarsız yüzde biçimi, gereğinden uzun açıklamalar ve akademik takvimde eksik vize dönemleri bulundu. Diğer ekranlar ve veritabanı düzgün çalışıyor; yalnızca aşağıdaki maddeler düzeltilecek.

O (Amaç):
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

S (Stil):
Mevcut tasarım dili, renkler, yazı tipleri ve bileşenler korunur. Yeni kütüphane eklenmez.

T (Ton):
Arayüz metinleri sade, kısa ve Türkçe; gerekmedikçe teknik terim kullanılmaz.

A (Hedef kitle):
CRM'i kullanan stüdyo çalışanları: yönetici, üretim, pazarlama ve destek sorumluları.

R (Yanıt):
- Değişen dosyaların listesi ve her madde için bir satırlık açıklama.
- check_data.py ve testlerin çıktısı (geçen/kalan sayıları).
- Düzeltme sonrası Kampanyalar tablosundan birkaç satır örnek (kanal, açılma, siparişe dönüş).
- Akademik takvimde eklenen vize dönemlerinin tarih aralıkları.
- Taşma kontrolünün yapıldığı ekran genişlikleri.

**Sonuç notu:** Analiz KPI kartları satırı eşit paylaşıyor; değer yazısı kart genişliğine göre küçülüyor (en çok kart iç genişliğinin %15'i), net satış kuruşsuz (₺1.280.838 biçiminde), ortalama sipariş kuruşlu. Değişim satırları "+%95,4" / "−%3,2" biçiminde, puan değişimleri aynı. Kaybedilmeye yakın segmentlerin toplamı müşteri sayılarından hesaplanıyor (282/801 = %35,2); aynı hata kohort tablosunun "Ortalama" satırında da vardı, o da müşteri sayılarından hesaplanıyor (5. ay %35,5 → %35,4). Kampanyalarda açılma yalnızca e-postada gösteriliyor, SMS'te "—". Siparişe dönüş "siparise_dondu" olaylarından hesaplanıyor, e-postada ayrıca "acildi" olayı aranıyor. Aynı tanım kampanya detayında ve müşteri profilindeki kampanya listesinde de kullanılıyor. Yeni değerler: Yeni Dönem Kulüp Tişörtü 2026 (e-posta) açılma %30, dönüş %13; Yılbaşı Hediye 2026 (e-posta) %45 / %6; Yaz Sticker 2026 (SMS) — / %16; Mezuniyet Hoodie 2026 (SMS) — / %8. kpi-tanimlari.md güncellendi, check_data.py'ye 26 numaralı "e-posta kampanyasında siparişe dönüş açılmadan büyük" kontrolü eklendi; kontrol Kampanyalar ekranıyla aynı sorguyu kullanıyor. Teslim süresi kartında "… ertesi gün ya da daha geç teslim edildi" yazıyor, 16:00 bilgisi bir kez geçiyor. Eksik dönem ve etkinlik açıklamaları kısaldı, Segmentler üst metni yeni yapıda ve dosya adı içermiyor. Segment kartlarındaki düğmeler kartın altında, ana içerik alanının altında Asistan düğmesi kadar boşluk var. Ciro grafiğine güz vizesi (10–23 Kasım) ve bahar vizesi (10–23 Nisan) eklendi; etkinlik dönemi 15 Eylül – 9 Kasım ve 24–30 Kasım olarak bölündü; sınav dönemine değen haftada (ya da ayda) yalnızca sınav gölgesi çiziliyor, ipucu kutusu da aynı kuralı izliyor. check_data mantık 22/22 PASS, gerçekçilik 4/4; 66 otomatik test geçti.

---

## İSTEM 18 · Veri kalitesi kontrolü ve konsol çıktısı düzeltmesi
**Parça:** CRM (veri kalitesi) · **Araç:** Claude Code · **Tarih:** 20.12.2026

C (Bağlam):
database/check_data.py'ye eklenen 26 numaralı kontrol (e-posta kampanyalarında siparişe dönüş ≤ açılma), CRM'in kullandığı ortak sorguyu kullandığı için hiçbir durumda başarısız olamıyor; veriyi gerçekten denetlemiyor. Ayrıca Windows konsolunda check_data.py, çıktıdaki "→" karakterinde UnicodeEncodeError ile duruyor; repoyu indirip README'deki adımları izleyen biri bu hatayla karşılaşır.

O (Amaç):
1. 26 numaralı kontrolü gerçek bir denetime dönüştür. Kontrol iki parçadan oluşsun:
   a. Çapraz hesap: Her kampanya için CRM'in ortak sorgusunun verdiği alıcı, açılma ve siparişe dönüş sayıları, check_data.py içinde ortak sorgudan bağımsız yazılmış ayrı bir SQL ile yeniden hesaplansın; sonuçlar birebir aynı değilse FAIL.
   b. Olay tutarlılığı: "siparise_dondu" olayı olan her alıcının, o kampanyanın dönemi içinde iptal edilmemiş en az bir siparişi olsun; olmayan varsa FAIL ve ilk birkaç örnek listelensin.
   Kontrolün açıklaması ve docs/kpi-tanimlari.md'deki ilgili not bu yeni işleve göre güncellensin.
2. Konsola yazan Python scriptleri (database/ altındaki seed ve check_data başta olmak üzere, ai-app/ altındaki komut satırı scriptleri dahil) Windows konsolunda Türkçe karakter ve "→" gibi simgelerde çökmesin: Her scriptin başında stdout ve stderr UTF-8 olarak ayarlansın (errors="replace"). Ortam değişkeni gerektirmesin.

S (Stil):
Mevcut kod yapısı ve check_data.py'nin çıktı biçimi (PASS/FAIL/UYARI) korunur. Yeni bağımlılık eklenmez.

T (Ton):
Kontrol açıklamaları kısa ve Türkçe.

A (Hedef kitle):
Projeyi kendi bilgisayarında kurup veri kalitesini doğrulamak isteyen geliştiriciler.

R (Yanıt):
- Değişen dosyaların listesi ve her madde için bir satırlık açıklama.
- check_data.py çıktısı (ortam değişkeni olmadan, doğrudan çalıştırılarak): mantık ve gerçekçilik kontrollerinin PASS/FAIL/UYARI sayıları, yeni 26a ve 26b sonuçları.
- 26b'nin tutarsız bir örnekte FAIL verdiğini gösteren kısa çıktı.
- Test sonucu (geçen/kalan).

**Sonuç notu:** 26 numaralı kontrol ikiye ayrıldı. 26a, Kampanyalar ekranının ortak sorgusunun verdiği alıcı, açılma ve siparişe dönüş sayılarını check_data.py içindeki bağımsız bir sorguyla (olay bazında EXISTS alt sorguları) yeniden hesaplıyor ve kampanya kampanya karşılaştırıyor; farklı her kampanya bir ihlal. 26b, "siparise_dondu" olayı olan her alıcının kampanya döneminde (başlangıç ve bitiş günü dahil, sipariş tarihinin günü esas) durumu "iptal" olmayan en az bir siparişi olduğunu denetliyor; kural seed'in bu olayı yazarken kullandığı koşulla aynı. İhlalde ilk üç örnek "kampanya X · müşteri Y" biçiminde kontrol satırına yazılıyor. Kontrol numaraları artık "26a" / "26b" olabildiği için sıralama buna göre düzenlendi; çıktı biçimi değişmedi. kpi-tanimlari.md ve kontrol açıklamaları güncellendi. check_data.py, seed.py, app.py, ai-app/kisayol_olustur.py ve ai-app/assets/make_icon.py başında stdout ve stderr UTF-8'e (errors="replace") ayarlanıyor; check_data.py ortam değişkeni olmadan konsola yazdırılırken artık durmuyor. Sonuç: mantık 23/23 PASS (26a ve 26b PASS), gerçekçilik 4/4. Bellekte kurulan tutarsız bir örnekte (dönemdeki tek siparişi iptal olan ve siparişi dönem bitiminden sonra olan iki alıcı) 26b, 2 ihlalle FAIL verdi; bitiş günü akşamı verilen sipariş geçerli sayıldı. 66 otomatik test geçti.

---

## İSTEM 19 · CRM'de mesaj–müşteri bağlantısı, teslim etiketi ve "Bu yıl" karşılaştırması
**Parça:** CRM · **Araç:** Claude Code · **Tarih:** 20.12.2026

C (Bağlam):
CRM ekranları gerçek kullanımla denendi ve üç hata bulundu:
- Mesajlar ekranında, iletişim formundan gelen gerçek bir mesajın gönderen adı müşteri profiline bağlantı olmuyor; aynı e-posta adresiyle kayıtlı bir müşteri olduğu halde mesaj ona bağlanmamış. Sentetik mesajlarda gönderen adı profile bağlantı.
- Bugün ekranındaki üretim panosunda teslim günü geçmiş siparişlerde de "bugün yetişmeli" yazıyor (örnek: bugün 20.12.2026 iken "Teslim günü: 19.12.2026 · bugün yetişmeli").
- Analiz ekranında "Bu yıl" seçilince karşılaştırma dönemi geçen yılın aynı tarihleri yerine eşit uzunluktaki bir önceki dönem oluyor (seçili 01.01.2026 – 20.12.2026 iken karşılaştırma 12.01.2025 – 31.12.2025).

O (Amaç):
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

S (Stil):
Mevcut tasarım dili, renkler ve bileşenler korunur. Yeni kütüphane eklenmez.

T (Ton):
Arayüz metinleri kısa ve Türkçe.

A (Hedef kitle):
CRM'i kullanan stüdyo çalışanları: yönetici, üretim, pazarlama ve destek sorumluları.

R (Yanıt):
- Mesaj bağlantısı hatasının kök nedeni (dosya ve satır) ve yapılan düzeltme.
- Değişen dosyaların listesi ve her madde için bir satırlık açıklama.
- "Bu yıl" için yeni karşılaştırma dönemi örneği ve diğer seçeneklerin değişmediğinin gösterimi.
- check_data.py ve testlerin sonucu (geçen/kalan), yeni testlerin adları.

**Sonuç notu:** Kök neden backend/api/forms.py:98: iletişim formu müşteriyi yalnızca mesajın geldiği anda e-postayla arıyordu; mesaj müşteri kaydından önce gelince (örnekte mesajdan beş dakika sonra siteden sipariş verilip müşteri oluştu) bağlantı hiç kurulmuyordu. Form artık e-postayı büyük/küçük harf ve boşluk farkı gözetmeden eşleştiriyor; aynı e-postalı birden fazla müşteri varsa en eskisine bağlıyor. Müşteriye bağlanmamış mesajlar Mesajlar ekranında ve müşteri profilinde okuma anında aynı kuralla eşleştiriliyor; mesaj kaydı değişmiyor. Eşleşme yoksa gönderen adının yanında "müşteri kaydı yok" yazıyor ve müşteri kaydı oluşturulmuyor. Üretim panosunda ve müşteri profilindeki sipariş tablosunda teslim edilmemiş siparişler, teslim günü geçmişse kırmızı "Gecikti · N gün", bugünse "bugün yetişmeli" olarak işaretleniyor; panoda geciken kartın kenarı kırmızı. "Bekleyen iş" kartının açıklaması "X bugün, Y gecikmiş" biçiminde. "Bu yıl" seçiliyken karşılaştırma dönemi geçen yılın aynı tarihleri (01.01.2026 – 20.12.2026 için 01.01.2025 – 20.12.2025; 29 Şubat geçen yılda yoksa 28 Şubat); KPI değişimleri "geçen yıla göre" diye yazıyor, karşılaştırma satırında "(geçen yılın aynı tarihleri)" ibaresi var. Diğer seçenekler değişmedi (Son 30 gün: 21.11–20.12.2026 için 22.10–20.11.2026). kpi-tanimlari.md güncellendi. Yeni testler (ai-app/tests/test_crm_messages_dates.py): test_contact_links_matching_customer, test_contact_unmatched_creates_no_customer, test_messages_list_links_by_email, test_pending_today_and_overdue, test_year_ago_handles_feb_29, test_this_year_compares_with_same_dates_last_year. check_data mantık 23/23 PASS, gerçekçilik 4/4; 72 otomatik test geçti.

---

## İSTEM 20 · Gecikme etiketinin satır bölünmesi
**Parça:** CRM · **Araç:** Claude Code · **Tarih:** 20.12.2026

C (Bağlam):
CRM Bugün ekranındaki üretim panosunda, dar sipariş kartlarında "Gecikti · 1 gün" etiketi iki satıra bölünüyor ("Gecikti · 1" bir satırda, "gün" alt satırda). Etiketin parçaları birbirinden ayrılınca okunması zorlaşıyor.

O (Amaç):
Teslim etiketleri ("Gecikti · N gün" ve "bugün yetişmeli") hiçbir ekran genişliğinde kendi içinde bölünmesin; satıra sığmazsa etiketin tamamı bir alt satıra geçsin. Aynı kural etiketin göründüğü diğer yerlerde (müşteri profilindeki sipariş tablosu gibi) de geçerli olsun. Yalnızca CSS ya da etiketi üreten küçük bir işaretleme değişikliğiyle çözülsün.

S (Stil):
Mevcut renkler, yazı tipleri ve kart düzeni korunur.

T (Ton):
Değişiklik görünür metni değiştirmez.

A (Hedef kitle):
CRM'i kullanan stüdyo çalışanları.

R (Yanıt):
- Değişen dosyalar ve yapılan değişiklik (bir iki satır).
- Test sonucu (geçen/kalan).

**Sonuç notu:** "bugün yetişmeli" etiketine due-today sınıfı verildi (crm/js/app.js); crm/css/crm.css'te .due-late ve .due-today için white-space: nowrap eklendi. Etiket kendi içinde bölünmüyor, satıra sığmazsa tamamı alt satıra geçiyor; aynı etiket fonksiyonu kullanıldığı için kural üretim panosunda ve müşteri profilindeki sipariş tablosunda geçerli. Görünür metin değişmedi. 72 otomatik test geçti.

---

## İSTEM 21 · README ekran görüntüleri
**Parça:** Repo ve belgeler · **Araç:** Claude Code · **Tarih:** 20.12.2026

C (Bağlam):
README'de ekran görüntüleri için yerler hazır. Görseller docs/screenshots/ klasörüne eklendi: ana-sayfa-masaustu.png, ana-sayfa-mobil.png, site-asistan.png, crm-analiz.png, crm-segmentler.png, masaustu-uygulama.png, masaustu-simge.png. CRM için "Bugün" ekranı yerine "Segmentler" ekranının görüntüsü seçildi.

O (Amaç):
1. README'deki görsel yollarını bu yedi dosyayla eşleştir. "Bugün" ekranına ait görsel yeri varsa onu crm-segmentler.png ile değiştir; başlığını ve açıklamasını Segmentler ekranına göre güncelle.
2. Her görsel için kısa, Türkçe bir alt metin (alt) yaz; görselde ne göründüğünü anlatsın.
3. Dosya boyutu 1 MB'ı geçen görseller, görünüşü ve piksel boyutu değişmeden kayıpsız biçimde küçültülebilir.
4. README'de kırık görsel ya da bağlantı kalmasın.

S (Stil):
README'nin mevcut düzeni ve başlık yapısı korunur.

T (Ton):
Kısa, açıklayıcı ve Türkçe.

A (Hedef kitle):
Projeyi GitHub'da inceleyen kişiler.

R (Yanıt):
- Her görsel için: dosya adı, piksel boyutu, dosya boyutu (önce/sonra).
- README'de değişen satırlar.
- Kırık bağlantı kontrolünün sonucu.

**Sonuç notu:** README'deki "CRM · Bugün" görsel yeri "CRM · Segmentler" (crm-segmentler.png) oldu; yedi görselin yolu docs/screenshots/ içindeki dosyalarla eşleşiyor ve her birine ne gösterdiğini anlatan Türkçe alt metin yazıldı. Görseller piksel değerleri ve boyutları değişmeden kayıpsız yeniden sıkıştırıldı; 1 MB'ı geçen tek görsel ana-sayfa-masaustu.png (1901×905) 1.107.933 bayttan 922.352 bayta indi, site-asistan.png 758.636 → 645.647, ana-sayfa-mobil.png 268.998 → 239.898, crm-analiz.png 183.006 → 173.407, crm-segmentler.png 162.126 → 159.092, masaustu-uygulama.png 63.147 → 59.611, masaustu-simge.png 7.452 → 6.737 bayt. README'deki 14 yerel görsel ve bağlantının hepsi mevcut bir dosyayı gösteriyor; kırık bağlantı yok.
