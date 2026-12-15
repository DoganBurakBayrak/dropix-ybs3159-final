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
