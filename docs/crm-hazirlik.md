# Dropix CRM · Hazırlık ve Uyarlanmış CO-STAR İstemleri (Taslak)

Bu belge ilk planlama taslağıdır, sayılar sonradan değişmiştir; güncel bilgiler [`README.md`](../README.md) ve [`kpi-tanimlari.md`](kpi-tanimlari.md) dosyalarındadır.

> Kaynak: Hocanın "Hafta 11 Case Study: Kendi Start-up'ın İçin CRM" belgesindeki
> MOLO istemleri 01–07, Dropix'e ve bizim teknik kararlarımıza uyarlandı.
> Bunlar TASLAKTIR. Bir istem çalıştırıldığında o anki sırasıyla numara alır ve
> docs/istem-kitapcigi.md'ye eklenir (ör. CRM-04 → İstem 03). Kalan CRM adımları
> (müşteri yönetimi, 360°, siparişler, destek, pazarlama, RFM, kohort, test)
> aynı kalıpta, sırası gelince yazılacak.
>
> MOLO'dan temel farklar: React/Claude Artifacts yok → Python + Flask + SQLite +
> Vanilla JS + Chart.js; CRM siteyle aynı veritabanını kullanır; veri bellekte değil
> SQLite'ta; veri dönemi sunum gününe kadar uzanır; iade yerine "ücretsiz yeniden basım".

---

## 1. Kararlar

| Karar | Dropix |
|---|---|
| Tek cümle | Dropix, Bandırma'da öğrenciler, hediye arayanlar ve küçük esnaf için fikri yapay zekâ ile tasarlayıp aynı gün basan bir baskı stüdyosu. |
| Müşteri ilişkisi | Instagram'da ya da kampüste görür, siteden fiyatlara bakar, sipariş/tasarım randevusu bırakır, stüdyoda tasarım netleşir, aynı gün teslim alır. Kulüp etkinliği, doğum günü ya da yeni dönem gibi bir ihtiyaçta tekrar gelirse ilişki sürer. |
| Temel işlem birimi | Sipariş (bir siparişte birden çok ürün kalemi). Tasarım randevusu da sipariş olarak açılır (ürün: Yapay zekâ tasarım seansı). |
| Kullanıcı rolleri | Stüdyo yöneticisi · Pazarlama sorumlusu · Tezgâh / müşteri hizmetleri çalışanı (kullanıcı hikâyeleri için; sistemde tek demo yönetici hesabı var) |
| Modüller | Genel Bakış · Müşteriler · Siparişler · Pazarlama · Destek (mesajlar ve talepler) · Analitik |
| Aktif müşteri | Son 90 günde en az bir geçerli siparişi olan benzersiz müşteri |
| Yeni müşteri | İlk geçerli siparişi seçilen dönemde olan müşteri |
| Geçerli sipariş | Durumu "teslim edildi" olan sipariş. İptaller satışa katılmaz; beklemede/onaylandı/hazır olanlar "açık sipariş" sayılır |
| Net satış | Geçerli siparişlerin kalem toplamı − indirimler. Ücretsiz yeniden basımlar gelir üretmez |
| Pasif müşteri | Son geçerli siparişinin üzerinden 120 günden fazla geçmiş müşteri ("pasifleşme riski", "kaybedildi" değil) |
| İade kuralı | Para iadesi yok. Hatalı baskıda ücretsiz yeniden basım yapılır; destek talebi (kategori: baskı hatası) olarak açılır |
| Katalog | 10 ürün/hizmet, 4 kategori (Tekstil · Hediyelik · Kâğıt baskı · Hizmet) |
| Sentetik veri | 600 müşteri · ~1.800 sipariş · 150 etkileşim · 100 destek talebi/mesaj · 6 kampanya |
| Veri dönemi ve seed | 1 Ocak 2026 – 14 Aralık 2026 · seed 20261215 |
| Renkler (5) | Siyah · Beyaz · Lacivert + 2 renk (ÖNERİ: açık gri zemin, vurgu rengi). Kesin kodlar Gün 2'de tokens.css'te belirlenir |
| Genel Bakış KPI'ları (8) | Net satış · Geçerli sipariş · Bugünkü siparişler · Aktif müşteri · Yeni müşteri · Ortalama sipariş tutarı · Tekrar satın alma oranı · Açık mesaj/talep |
| Grafikler (5) | Aylık net satış · Aylık sipariş sayısı · Kategoriye göre gelir · Yeni ve mevcut müşteri · En çok gelir getiren 5 ürün |

Not: Katalog 10 ürün ve hizmetle sınırlıdır.

---

## CRM-01 · Proje başlatma

```
# CO-STAR İSTEMİ CRM-01 — Dropix CRM PROJESİNİ BAŞLATMA

## C — CONTEXT (BAĞLAM)
Bandırma'da faaliyet gösterdiği varsayılan Dropix adlı yapay zekâ destekli tasarım ve aynı gün baskı stüdyosu için bir Müşteri İlişkileri Yönetimi (CRM) sistemi geliştireceğiz. Bu çalışma, üniversitedeki Üretici Yapay Zekâ dersi kapsamında yapılan uygulamalı bir yazılım projesidir ve sentetik verilerle çalışan eğitim amaçlı bir prototiptir.

Dropix'te müşteri fikrini anlatır, stüdyoda yapay zekâ ile birlikte tasarlanır ve tişört, hoodie, kupa, poster, sticker, kanvas tablo gibi ürünlere aynı gün basılır. Müşterilerin çoğu üniversite öğrencileri ve kulüpler, hediye arayanlar ve küçük esnaftır.

Stüdyo yönetimi; müşterilerini tanımak, sipariş davranışlarını analiz etmek, tekrar gelen müşterileri görmek, kampanyaların sonucunu ölçmek ve gelen mesaj ve şikâyetleri yönetmek istiyor. Bu amaçla operasyonel ve analitik CRM'i birleştiren bir yönetim paneli kuracağız.

CRM ayrı bir oyuncak uygulama değildir: Dropix web sitesiyle AYNI SQLite veritabanını kullanır. Sitedeki sipariş/randevu formu ve "Bize Ulaşın" formu bu veritabanına yazar; CRM aynı kayıtları gösterir. Proje Python + Flask ile tek komutla (python app.py) çalışır: site /, CRM /admin, API /api altında.

Geliştirme aşamalı ilerleyecek. Bu ilk istemde CRM'in kapsamını ve çalışan arayüz iskeletini kuruyoruz; veri modeli, sentetik veri ve modüller sonraki istemlerde aynı proje üzerinde gelişecek.

## O — OBJECTIVE (AMAÇ)
Dropix için sade, modern ve genişletilebilir bir CRM'in temelini oluştur:
1. CRM'in işlevsel kapsamını belirle.
2. crm/ klasöründe, Flask'ın /admin altında sunduğu çok ekranlı bir arayüz iskeleti kur.
3. Ana navigasyonu geliştir.
4. Sonraki modüller için yeniden kullanılabilir bir bileşen yapısı hazırla.
5. Ekranlar arası geçişin çalıştığı bir iskelet oluştur.
Bu aşamada sentetik müşteri veya sipariş verisi üretme.

## S — STYLE (BİÇİM VE TASARIM)
Teknik yaklaşım:
- HTML + CSS + Vanilla JS; grafikler için yalnızca Chart.js. React, build aracı veya ek çerçeve kullanma.
- Veriyi yalnızca /api altındaki Flask uç noktalarından al; arayüzde sabit veri tutma.
- Veri erişimi, iş kuralları (KPI hesapları) ve arayüz kodunu ayrı dosyalarda tut.
- Gereksiz kütüphane, katman ve dosya ekleme.
Görsel yaklaşım:
- Renk, font, boşluk ve köşe ölçülerini website/css/tokens.css'ten al; CRM'de yeni renk uydurma. Marka: siyah, beyaz, lacivert ve tokens.css'teki iki yardımcı renk.
- Sade, okunur bir yönetim aracı: net tipografik hiyerarşi, ince sınırlar, dengeli kartlar. Aşırı animasyon ve kalabalık yok.

## T — TONE (ÜSLUP)
Kıdemli yazılım mimarı, YBS danışmanı, CRM ürün yöneticisi, kullanıcı deneyimi tasarımcısı ve iş zekâsı uzmanından oluşan bir ekip gibi davran. Gerçek bir ürün kuruyormuş gibi tasarla ama bunun sentetik verilerle çalışan bir eğitim prototipi olduğunu unutma. İşlevsel doğruluğu görsel estetiğin önünde tut.

## A — AUDIENCE (HEDEF KİTLE)
1. Stüdyo yöneticisi: satışları, açık siparişleri ve temel KPI'ları görmek ister.
2. Pazarlama sorumlusu: segmentleri, kampanya sonuçlarını ve tekrar gelen müşterileri izlemek ister.
3. Tezgâh / müşteri hizmetleri çalışanı: müşteri profiline bakmak, mesaj ve şikâyetleri yönetmek ister.
Geliştirme sürecinin hedef kitlesi YBS öğrencileridir; kod anlaşılır ve modüler olmalı.

## R — RESPONSE (BEKLENEN ÇIKTI)
1. Modülleri tanımla ve her birinin hangi iş problemine cevap verdiğini tek cümleyle yaz:
   Genel Bakış · Müşteriler · Siparişler · Pazarlama · Destek · Analitik.
2. crm/ altında modüler dosya yapısını kur ve Flask'ın /admin altında sunmasını sağla.
3. Solda navigasyon menüsü (6 modül), üstte Dropix marka alanı ve aktif ekran başlığı olsun. Her menü öğesi ilgili ekranı açsın.
4. Ortak bileşenleri hazırla: KPI kartı, veri tablosu, grafik kapsayıcısı, arama alanı, filtre, durum rozeti, modal, form alanları, boş durum, hata bildirimi, yükleniyor göstergesi.
5. Açılışta Genel Bakış gelsin. Veri olmadığı için KPI gösterme; açıkça belirtilmiş boş durum göster.
6. Proje sürekliliği:
   - Her yeni istemde mevcut projeyi geliştir, sıfırdan kurma.
   - Çalışan özellikleri kaldırma; web sitesini ve API'yi bozma.
   - Henüz yapılmamış özelliği çalışıyormuş gibi gösterme.
   - Gerçek müşteri verisi ve koda gömülü API anahtarı kullanma.
   - Arayüz metinlerinin tamamı Türkçe olsun.
7. Bitince: oluşturduğun dosyaları, hazır bileşenleri ve henüz yapılmamış işleri listele; python app.py ile /admin'in açıldığını doğrula.
```

---

## CRM-02 · Gereksinim analizi

```
# CO-STAR İSTEMİ CRM-02 — Dropix CRM GEREKSİNİM ANALİZİ

C — Context (Bağlam)
Dropix CRM'in arayüz iskeletini kurduk. Dropix, Bandırma'da yapay zekâ destekli tasarım ve aynı gün baskı stüdyosudur; işlem birimi siparişdir (bir siparişte birden çok ürün kalemi). CRM, web sitesiyle aynı SQLite veritabanını kullanır.

O — Objective (Amaç)
Mevcut projeyi koruyarak CRM'in fonksiyonel gereksinimlerini, veri ihtiyaçlarını ve iş kurallarını tanımla; sonraki istemlerde kullanılacak biçimde yapılandır.

S — Style (Biçim)
Profesyonel gereksinim analizi: kullanıcı hikâyeleri, kabul kriterleri ve veri ilişkileri tutarlı olsun. Her gereksinim ölçülebilir ve test edilebilir olsun.

T — Tone (Üslup)
Deneyimli iş analisti ve yazılım mimarı gibi sistematik, açık ve tutarlı davran.

A — Audience (Hedef Kitle)
Stüdyo yöneticisi, pazarlama sorumlusu, tezgâh / müşteri hizmetleri çalışanı ve CRM'i geliştiren YBS öğrencileri.

R — Response (Beklenen Çıktı)
1. Genel Bakış, Müşteriler, Siparişler, Pazarlama, Destek ve Analitik için temel gereksinimleri belirle.
2. Her modül için en az üç kullanıcı hikâyesi yaz.
3. Müşteri, sipariş, mesaj/şikâyet (destek talebi) ve kampanya kavramlarını birbirinden ayır.
4. Şu tanımları ölçülebilir biçimde yaz ve docs/kpi-tanimlari.md'ye işle:
   - Geçerli sipariş: durumu "teslim_edildi" olan sipariş; iptaller satışa katılmaz.
   - Net satış: geçerli siparişlerin kalem toplamı eksi indirimler (kuruş cinsinden).
   - Aktif müşteri: son 90 günde en az bir geçerli siparişi olan benzersiz müşteri.
   - Yeni müşteri: ilk geçerli siparişi seçilen dönemde olan müşteri.
   - Pasif müşteri: son geçerli siparişinin üzerinden 120 günden fazla geçmiş müşteri ("pasifleşme riski").
   - İade kuralı: para iadesi yok; hatalı baskıda ücretsiz yeniden basım yapılır ve "baskı hatası" kategorisinde destek talebi açılır.
5. Sipariş durum akışını tanımla: beklemede → onaylandı → hazır → teslim_edildi, her aşamadan iptal'e geçilebilir.
6. Siteden gelen gerçek kayıtlarla sentetik kayıtların ayrımını tanımla (is_synthetic = 0 / 1).
7. Temel CRUD işlemlerini ve rolleri tanımla. Sistemde tek demo yönetici hesabı olacak; roller kullanıcı hikâyeleri içindir.
8. Her modül için kabul kriterleri yaz.
9. Gereksinimleri docs/ altında kısa bir belge olarak kaydet.
10. Bu aşamada veri üretme; mevcut arayüzü silme veya sıfırdan kurma.
```

---

## CRM-03 · Arayüz

```
# CO-STAR İSTEMİ CRM-03 — Dropix CRM ARAYÜZÜ

C — Context (Bağlam)
Dropix CRM'in iskeleti ve gereksinimleri hazır. Şimdi CRM'i, sitemizle aynı marka kimliğini taşıyan ama sade bir yönetim aracı gibi görünen bir arayüze dönüştüreceğiz. Dropix genç, net ve teknolojik bir marka: logo "dropix" yazısı ve yarısı damla, yarısı piksel bir simge.

O — Objective (Amaç)
Tutarlı navigasyon, net marka kimliği ve kullanılabilir bir ekran sistemi kur.

S — Style (Biçim)
- Renk, font, boşluk ve köşe değerlerini yalnızca website/css/tokens.css'ten kullan (siyah, beyaz, lacivert ve iki yardımcı renk). Yeni renk ekleme.
- Geniş boşluklar, ince sınırlar, yumuşak kart köşeleri, sade ikonlar, güçlü tipografik hiyerarşi.
- Yoğun gölge, gereksiz animasyon ve fazla renk yok.
- Vanilla JS + CSS; ek arayüz kütüphanesi yok.

T — Tone (Üslup)
Deneyimli ürün tasarımcısı ve kıdemli arayüz geliştiricisi gibi davran; estetik ile kullanılabilirlik arasında denge kur.

A — Audience (Hedef Kitle)
CRM'i her gün kullanacak stüdyo yöneticisi ve çalışanlar.

R — Response (Beklenen Çıktı)
1. Daraltılabilir sol navigasyon menüsü.
2. Üstte Dropix marka alanı, aktif ekran başlığı ve giriş yapan kullanıcının rolü.
3. Menüde Genel Bakış, Müşteriler, Siparişler, Pazarlama, Destek, Analitik.
4. Her ekranda tutarlı başlık, kısa açıklama ve içerik yerleşimi.
5. KPI kartı, tablo, filtre, rozet, modal, form ve grafik alanı için ortak bileşenler.
6. Telefon, tablet ve masaüstünde düzgün görünüm.
7. En az 4,5:1 metin kontrastı, görünür klavye odağı.
8. website/assets/brand/ altındaki logoyu kullan; yoksa tipografik "dropix" marka alanı oluştur.
9. Veri olmayan modüllerde anlamlı boş durum ekranı.
10. Önceki adımların iş mantığını ve web sitesini bozma.
```

---

## CRM-04 · İlişkisel veri modeli

```
# CO-STAR İSTEMİ CRM-04 — Dropix İLİŞKİSEL VERİ MODELİ

C — Context (Bağlam)
Dropix'in web sitesi, CRM'i ve yapay zekâ asistanı TEK bir SQLite veritabanını paylaşacak. Şimdi bu ortak veritabanının modelini kuruyoruz. Site formları (sipariş/randevu, Bize Ulaşın, bülten izni) ve CRM aynı tablolara yazıp okuyacak.

O — Objective (Amaç)
Veri varlıklarını, anahtarlarını, ilişkilerini ve doğrulama kurallarını database/schema.sql'de tanımla.

S — Style (Biçim)
İlişkisel modelleme ve veri bütünlüğü ilkeleri. İşlem verisi ile hesaplanan göstergeleri ayır. Tablo ve alan adları İngilizce snake_case, değerler Türkçe.

T — Tone (Üslup)
Kıdemli veri mimarı gibi kesin, sistematik ve açıklayıcı davran.

A — Audience (Hedef Kitle)
YBS öğrencileri, veri analistleri ve CRM geliştiricileri.

R — Response (Beklenen Çıktı)
Şu tabloları oluştur:
1. customers: customer_id, created_at, customer_type (bireysel / ogrenci_kulup / esnaf), acquisition_channel (instagram / kampus / tavsiye / web / magaza), display_name, email, phone, status, is_synthetic.
2. products: product_id, product_name, category (tekstil / hediyelik / kagit_baski / hizmet), current_price_kurus, min_quantity, active.
3. orders: order_id, customer_id, order_date, due_date, appointment_time, order_status (beklemede / onaylandi / hazir / teslim_edildi / iptal), sales_channel (web_form / magaza / asistan / telefon), design_note, is_synthetic.
4. order_items: order_item_id, order_id, product_id, quantity, unit_price_at_sale_kurus, discount_kurus, is_free_reprint.
5. interactions: interaction_id, customer_id, interaction_date, channel, interaction_type, notes.
6. tickets: ticket_id, customer_id (boş olabilir), related_order_id (boş olabilir), source (iletisim_formu / magaza / asistan), sender_name, sender_email, subject, message, category (soru / sikayet / baski_hatasi / teklif), priority, status (acik / islemde / cozuldu), assigned_to, created_at, resolved_at, is_synthetic. "Bize Ulaşın" mesajları bu tabloya source = iletisim_formu olarak düşer.
7. campaigns: campaign_id, campaign_name, target_segment, start_date, end_date, channel, budget_kurus.
8. campaign_events: event_id, campaign_id, customer_id, event_date, event_type (gonderildi / acildi / siparise_dondu).
9. consents: consent_id, customer_id, channel (eposta / sms), permission_status, source, updated_at.
10. admin_users: admin_id, email, password_hash, role, created_at (yalnızca CRM girişi için).

Kurallar:
- Birincil ve yabancı anahtarları açıkça tanımla; SQLite'ta foreign_keys açık olsun.
- Bir müşterinin birden çok siparişi, bir siparişin birden çok kalemi olabilir.
- Tarihleri ISO 8601 metin olarak sakla.
- Para tutarlarını kuruş cinsinden tamsayı sakla; negatif tutar ve miktar CHECK ile engellensin.
- Sipariş toplamını saklama; kalemlerden hesapla.
- İptal siparişleri ve ücretsiz yeniden basımları ayırt edilebilir tut.
- KPI değerlerini tablo alanı olarak saklama.
- Gerçek (site) ve sentetik kayıtlar is_synthetic ile ayrılsın.
- database/ altında şemayı açıklayan kısa bir not ve ER diyagramı için Mermaid kaynağı hazırla.
- Bu aşamada büyük hacimli veri üretme; yalnızca 10 ürünlük kataloğu fiyatlarıyla ekle.
```

---

## CRM-05 · Sentetik veri üretimi

```
# CO-STAR İSTEMİ CRM-05 — Dropix SENTETİK VERİ ÜRETİMİ

C — Context (Bağlam)
Dropix'in ortak SQLite veritabanı modeli hazır. Gerçek müşteri verisi kullanmadan CRM'in bütün işlevlerini test etmek ve anlamlı grafikler elde etmek için sentetik veri üreteceğiz. Veri dönemi: 1 Ocak 2026 – 14 Aralık 2026. Bu tarihten sonra siteden gelen gerçek test kayıtları sentetik verinin yanında görünecek. Bütün sentetik veriler kurgusaldır.

O — Objective (Amaç)
Gerçekçi baskı stüdyosu örüntülerine sahip, ilişkisel olarak tutarlı ve aynı seed ile yeniden üretilebilir sentetik veri oluştur.

S — Style (Biçim)
Deterministik, seed tabanlı bir Python üretici betiği (database/seed/seed.py) yaz; yalnızca standart kütüphane (random, sqlite3) kullan. Verileri konuşmaya dökme; betik veritabanına yazsın.

T — Tone (Üslup)
Deneyimli veri mühendisi ve veri kalitesi uzmanı gibi davran; tutarlılığı ve test edilebilirliği önceliklendir.

A — Audience (Hedef Kitle)
YBS öğrencileri ve CRM'de analiz yapacak stüdyo yöneticisi.

R — Response (Beklenen Çıktı)
Hedef hacimler:
- 600 sentetik müşteri
- 10 ürün/hizmet (mevcut katalog)
- Yaklaşık 1.800 sipariş, her siparişte en az bir kalem
- 150 müşteri etkileşimi
- 100 destek talebi / mesaj
- 6 pazarlama kampanyası ve bunlara bağlı kampanya olayları
- İletişim izni kayıtları

Üretim kuralları:
1. Sabit seed: 20261215.
2. Müşteri kayıt tarihleri 2026-01-01 ile 2026-12-14 arasında.
3. Sipariş, müşterinin kayıt tarihinden önce olamaz.
4. Pazar günü sipariş yok; sipariş saatleri 10:00–20:00 arası.
5. 16:00'dan önce gelen siparişlerin due_date'i aynı gün; sonrakilerin ertesi iş günü.
6. Kulüp toplu tişört kalemlerinde adet en az 10.
7. Her order_item geçerli order_id ve product_id taşısın; tutar quantity, unit_price_at_sale_kurus ve discount_kurus'tan hesaplanabilsin; negatif tutar olmasın.
8. İptal siparişler satışa katılmasın; siparişlerin yaklaşık %5'i iptal.
9. Ücretsiz yeniden basımlar (is_free_reprint = 1) bir "baski_hatasi" talebine bağlı olsun ve gelir üretmesin.
10. Sipariş sıklığında çeşitlilik: tek seferlik müşteriler, düzenli gelenler (özellikle kulüpler ve esnaf), uzun süre pasif kalanlar.
11. Mevsimsellik (mutlak kural değil, eğilim): Şubat (kupa, kanvas), Mayıs (hediye), Eylül–Ekim (üniversite açılışı, kulüp tişörtleri) ve Aralık (yılbaşı hediyeleri) yoğun; Temmuz–Ağustos düşük. Cumartesi daha yoğun.
12. Müşteri tipine göre ürün eğilimi: öğrenci/kulüp → tişört, hoodie, sticker, poster; hediye → kupa, kanvas, restorasyon; esnaf → poster, sticker, tasarım seansı.
13. Destek talepleri gerçek müşterilere ve varsa ilgili siparişe bağlansın.
14. Kampanya olaylarının tarihleri kampanya dönemleri içinde olsun.
15. Segmentleri rastgele etiket olarak üretme; davranıştan hesaplanabilir olsun.
16. Müşteri adları "Müşteri 0001" biçiminde; e-posta ve telefon üretme (boş). Adres yok. is_synthetic = 1.
17. Gereksiz kişisel veya hassas veri üretme.
18. Betik tekrar çalıştırıldığında yalnızca sentetik kayıtları silip yeniden üretsin; siteden gelen gerçek kayıtlara (is_synthetic = 0) dokunmasın.
19. Üretim sonunda dağılımı özetleyen kısa bir veri profili yazdır.
20. Üretici "python database/seed/seed.py" komutuyla çalışsın.
```

---

## CRM-06 · Veri kalitesi denetimi

```
# CO-STAR İSTEMİ CRM-06 — Dropix VERİ KALİTESİ DENETİMİ

C — Context (Bağlam)
Dropix'in ortak veritabanında sentetik müşteri, ürün, sipariş, kampanya ve destek kayıtları oluşturuldu. Şimdi bu verinin dashboard hesapları için güvenilir olup olmadığını kontrol edeceğiz.

O — Objective (Amaç)
Veri bütünlüğü testleri, dağılım kontrolleri ve iş kuralı denetimleri geliştir.

S — Style (Biçim)
Test odaklı veri mühendisliği. Sonuçları anlaşılır bir kalite raporu olarak göster.

T — Tone (Üslup)
Eleştirel, dikkatli ve kanıta dayalı davran. Sorunları gizleme, yalnızca geçen testleri gösterme.

A — Audience (Hedef Kitle)
CRM'i geliştiren YBS öğrencileri ve veri kalitesinden sorumlu analistler.

R — Response (Beklenen Çıktı)
Şu kontrolleri otomatik çalıştır:
1. Birincil anahtar benzersizliği.
2. Eksik zorunlu alan.
3. Yabancı anahtar tutarlılığı.
4. Geçersiz tarih aralığı (ör. resolved_at < created_at, due_date < order_date).
5. Sipariş kalemleri ile sipariş toplamı tutarlılığı.
6. Negatif miktar ve geçersiz fiyat.
7. İptal siparişlerin ve ücretsiz yeniden basımların gelire etkisi (sıfır olmalı).
8. Destek talebinin geçerli müşteriye/siparişe bağlanması.
9. Kampanya olaylarının geçerli kampanyaya ve kampanya dönemine bağlanması.
10. Müşteri kayıt tarihi ile ilk sipariş tarihinin tutarlılığı.
11. Tekrarlanan müşteri ve işlem kimlikleri.
12. Aynı seed ile yeniden üretilebilirlik.
Dropix'e özgü ek kontroller:
13. Pazar günü sipariş yok; sipariş saatleri 10:00–20:00 arası.
14. Kulüp toplu tişört adedi en az 10.
15. 16:00 öncesi siparişlerde due_date aynı gün.
Her kontrolü PASS / FAIL olarak göster.

Veri profilleri:
- Aylara göre sipariş sayısı
- Müşteri başına sipariş dağılımı
- Sipariş durumlarının dağılımı
- Kategoriye göre satış dağılımı
- İlk sipariş ayına göre müşteri dağılımı

Sorun varsa temel nedenini bul, üreticiyi düzelt ve testleri yeniden çalıştır. Testleri "python database/check_data.py" ile çalıştırılabilir yap ve CRM içinde yalnızca yöneticinin açabildiği bir "Veri Kalitesi" paneli ekle. Mevcut CRM ve siteyi bozma.
```

---

## CRM-07 · Genel Bakış (dashboard)

```
# CO-STAR İSTEMİ CRM-07 — Dropix CRM GENEL BAKIŞ

C — Context (Bağlam)
Dropix CRM'de doğrulanmış sentetik veri ve siteden gelen gerçek kayıtlar aynı veritabanında. Şimdi stüdyo yöneticisinin sabah açıp "dün ne oldu, bugün ne teslim edilecek?" sorusuna cevap bulduğu dashboard'u kuracağız.

O — Objective (Amaç)
Genel Bakış ekranını veriye dayalı, etkileşimli bir yönetim paneline dönüştür.

S — Style (Biçim)
Sade analitik tasarım; tokens.css renkleri ve mevcut bileşenler. Grafikler Chart.js ile; sade eksenler, açıklayıcı etiketler.

T — Tone (Üslup)
Deneyimli iş zekâsı geliştiricisi ve ürün tasarımcısı gibi karar odaklı ve tutarlı çalış.

A — Audience (Hedef Kitle)
Dropix stüdyo yöneticisi ve işletme sahibi.

R — Response (Beklenen Çıktı)
KPI kartları:
1. Net satış
2. Geçerli sipariş sayısı
3. Bugünkü siparişler (bugün teslim edilecek açık siparişler)
4. Aktif müşteri
5. Yeni müşteri
6. Ortalama sipariş tutarı
7. Tekrar satın alma oranı
8. Açık mesaj / talep sayısı
Grafikler:
1. Aylık net satış trendi
2. Aylık sipariş sayısı trendi
3. Kategoriye göre gelir dağılımı
4. Yeni ve mevcut müşteri karşılaştırması
5. En çok gelir getiren 5 ürün
Etkileşimler:
1. Tarih aralığı seçimi
2. Satış kanalı filtresi (web formu / mağaza / asistan / telefon)
3. Seçili dönem ile önceki eş uzunluktaki dönemin karşılaştırması
4. Grafikten ilgili listeye geçiş
5. Boş sonuçta bilgilendirme
Zorunlu hesaplama kuralları:
- Varsayılan dönem: son 30 gün (bugün dahil).
- Bütün metrikler /api üzerinden, veritabanındaki kayıtlardan dinamik hesaplansın; sabit sayı yok.
- Siteden gelen gerçek kayıtlar da hesaplara dahil olsun; sayfa yenilenince yeni sipariş görünsün.
- İptal siparişler ve ücretsiz yeniden basımlar satışa katılmasın.
- Aktif müşteri benzersiz customer_id ile sayılsın.
- Yeni müşteri ilk geçerli sipariş tarihine göre belirlensin.
- Tekrar satın alma oranının payı ve paydası açıkça tanımlansın ve docs/kpi-tanimlari.md'ye yazılsın.
- Önceki dönem karşılaştırmasında sıfıra bölme hatası olmasın.
- Para değerleri Türk lirası biçiminde gösterilsin.
Bütün grafikler aynı filtrelenmiş veriyi kullansın. Mevcut navigasyonu ve diğer modülleri koru; hesapları kontrol ederek bitir.
```
