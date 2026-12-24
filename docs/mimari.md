# Dropix · Mimari

Tek Flask sunucusu (`app.py`) siteyi `/`, CRM'i `/admin`, API'yi `/api` altında sunar.
Site, CRM ve asistan aynı SQLite veritabanını (`database/dropix.db`) kullanır.

## Dropix Asistan

### Bileşenler

| Yer | Görev |
|---|---|
| `ai-app/src/dropix_ai/llm.py` | Gemini çağrısı, araç döngüsü, geçmişi son 10 mesaja kırpma, hata yönetimi |
| `ai-app/src/dropix_ai/customer.py` | Müşteri asistanı: sistem istemini kurar, sipariş taslağı aracı, onaylı kayıt |
| `ai-app/src/dropix_ai/admin.py` | Yönetici asistanı: toplu CRM özeti (sohbet), sayı doğrulama, kampanya metni üretimi (JSON), metin kontrolü ve taslak kaydı |
| `ai-app/src/dropix_ai/design.py` | Tasarımını anlat: fikri alanlara ayırma, telif seçenekleri, onaylı kayıt |
| `ai-app/src/dropix_ai/drafts.py` | Onay bekleyen sipariş ve tasarım taslakları (bellekte, 30 dk, oturuma bağlı) |
| `ai-app/knowledge/dropix-bilgi.md` | Saatler, 16:00 kuralı, teslim, dosya formatları, iade, SSS (fiyat yok) |
| `ai-app/prompts/` | Sistem istemleri ve asistan için kullanılan CO-STAR istemlerinin kopyası |
| `backend/api/assistant.py` | `/api/assistant` uç noktaları (Flask blueprint) |
| `backend/services/orders.py` | Sipariş doğrulama ve kayıt; site formu ile asistan aynı fonksiyonu kullanır |
| `backend/services/design.py` | Tasarım listeleri (ürün, renk, simge, konum, stil), alan doğrulama, özet ve kayıt |
| `website/js/design-preview.js` | Temsili önizlemeyi çizen kod; site ve CRM aynı dosyayı kullanır |
| `crm/js/job-sheet.js` | Tasarım talebinin tek sayfalık A4 iş föyü; Mesajlar ekranının verisini kullanır, ayrı uç noktası yoktur |
| `website/js/design.js` | "Tasarımını anlat" bölümü (ilk açılışta yüklenir) |
| `ai-app/tests/test_assistant.py` | Sahte Gemini istemcisiyle otomatik testler |
| `website/js/assistant.js`, `website/css/assistant.css` | Sohbet penceresi: sitede müşteri modu (tüm sayfalarda), CRM'de yönetici modu |
| `ai-app/src/dropix_asistan.pyw` | Masaüstü başlatıcısı (pythonw, terminal penceresi yok) |
| `ai-app/src/dropix_desktop/client.py` | Masaüstü uygulamasının sunucu istemcisi (urllib, çerez yalnızca bellekte) |
| `ai-app/src/dropix_desktop/app.py` | Tkinter arayüzü: Müşteri ve Yönetici sekmeleri |
| `ai-app/assets/dropix.ico`, `make_icon.py` | Damla ve piksel simgesi, beyaz zeminli (16/24/32/48/64/128/256 px) ve onu standart kütüphaneyle çizen üretici |
| `ai-app/kisayol_olustur.py` | Masaüstüne "Dropix Asistan" kısayolunu PowerShell ile oluşturur |
| `ai-app/tests/test_desktop.py` | Masaüstü istemcisi (sahte sunucu, gerçek Flask + sahte Gemini) ve kısayol betiği testleri |

### Uç noktalar

| Yöntem ve yol | Erişim | İş |
|---|---|---|
| `POST /api/assistant/customer` | Herkese açık (IP başına 10 dk'da 30 mesaj) | `{"messages": [{"role": "user"/"assistant", "text": "..."}]}` alır; `reply` ve varsa `pending_order` döndürür |
| `POST /api/assistant/customer/confirm` | Yalnızca taslağı oluşturan tarayıcı oturumu | `{"pending_id": "...", "kvkk": true}` ile bekleyen taslağı siparişe çevirir |
| `POST /api/assistant/customer/pending` | Yalnızca taslağı oluşturan tarayıcı oturumu | Taslak hâlâ geçerliyse özetini döndürür (tüketmez), değilse 404 |

| `POST /api/assistant/customer/design` | Herkese açık (aynı istek sınırı) | `{"messages", "original_id"?}` → `step`: `sorular`, `telif` ya da `hazir` |
| `POST /api/assistant/customer/design/open` | Aynı | `{"fields"}` alanlarını doğrular, taslak açar; Gemini çağrılmaz |
| `POST /api/assistant/customer/design/pending` | Yalnızca taslağı oluşturan oturum | Taslağı geri getirir (tüketmez), yoksa 404 |
| `POST /api/assistant/customer/design/submit` | Yalnızca taslağı oluşturan oturum | `design_id`, `fields`, `name`, `email`, `kvkk` ile talebi kaydeder |
| `POST /api/assistant/admin` | Giriş yapmış yönetici ve pazarlama rolü (giriş yoksa 401, diğer roller 403) | Yönetici sohbeti (araçsız); `reply` ve varsa `warning` döndürür |
| `POST /api/assistant/admin/campaign-options` | Aynı roller | Segment listesi |
| `POST /api/assistant/admin/campaign-text` | Aynı roller | `{"segment"}` → Gemini'den JSON metin; kaydetmez, kontrol sonucunu (`issues`) döndürür |
| `POST /api/assistant/admin/campaign` | Aynı roller | Kullanıcının (düzenlediği) metni kontrol eder, Kampanyalar'a `status = 'taslak'` yazar |

İstekler yalnızca JSON kabul edilir (diğerleri 415). "Rol olarak görüntüle" açıksa görüntülenen rol esas alınır.

### Müşteri asistanı akışı

1. Her istekte sistem istemi yeniden kurulur: müşteri istemi + bugünün tarihi + **veritabanından okunan ürün listesi ve fiyatlar** + bilgi dosyası. Ürün listesi veritabanında fiyata göre sıralanır ve kategorisiyle verilir; "en ucuz / en pahalı" karşılaştırmasını model hesaplamaz, sıralamayı kullanır.
2. Geçmiş istemciden gelir; sunucu son 10 mesajı alır, her mesajı 1000 karakterle sınırlar. Sohbet veritabanına yazılmaz.
3. Modelin tek aracı `siparis_taslagi_hazirla`'dır. Model tarihi müşterinin kendi ifadesiyle verir ("yarın", "cuma", "haftaya pazartesi", "22 Aralık"); `ai-app/src/dropix_ai/dates.py` bunu bugünün tarihine göre gerçek tarihe çevirir. Gün adı bugünden sonraki ilk o gündür (bugün cumaysa "cuma" gelecek haftanın cuması); yılsız bir tarih son 31 gün içinde geçmişse geçmiş tarih sayılır, daha eskiyse gelecek yıl. Çevrilemeyen ifadede araç modele "tarih anlaşılamadı, yeniden sor" döndürür; tarih hatalarında anlaşılan tarih de ("20 Aralık 2026, Pazar") modele gider. Ardından araç site formunun doğrulamasını (`validate_order`) çalıştırır:
   - hata varsa hataları modele döndürür, model eksik bilgiyi yeniden sorar;
   - geçerliyse toplamı veritabanı fiyatıyla hesaplar, taslağı **yalnızca bellekte** 30 dakika saklar ve yanıta `pending_order` (kimlik + özet) ekler. Özetteki tarih okunur biçimdedir ("22 Aralık 2026, Salı"); kayıtta ISO tarih kullanılır.
4. Model kayıt yapamaz; kayıt aracı modele hiç verilmez. Kayıt, kullanıcının KVKK kutucuğunu işaretleyip Onayla'ya basmasıyla gelen `confirm` isteğinde yapılır. Doğrulama bu anda yeniden çalışır (KVKK dahil). Sipariş `sales_channel = 'asistan'`, `order_status = 'beklemede'`, `is_synthetic = 0` olarak yazılır. Taslak kimliği tek kullanımlıktır.
   - Taslak kimliği `secrets.token_urlsafe(16)` ile üretilir (128 bit, tahmin edilemez) ve taslak, onu oluşturan tarayıcı oturumuna bağlanır (imzalı Flask oturum çerezindeki rastgele `ast_sid`). `/pending` ve `/confirm` başka oturumdan gelirse, taslağın yok ya da süresi dolmuş olduğu durumla birebir aynı 404 yanıtını döner. Başka oturumun denemesi taslağı tüketmez.
5. Kayıttan sonra stüdyoya e-posta bildirimi gider (yalnızca `.env`'de Gmail bilgisi varsa).

### Tasarımını anlat akışı

1. Müşterinin fikri `design` adresine gelir; içindeki e-posta ve cep telefonu maskelenerek Gemini'ye gönderilir. Model yalnızca şu JSON'u döndürür: `urun_id`, `urun_rengi`, `yazi`, `yazi_rengi`, `simge`, `simge_rengi`, `konum`, `stil`, `studyo_notu`, `cizilemeyen[]`, `telifli`, `telifli_ifadeler[]`, `sorular[]` (en fazla 2). Aracı yoktur, kayıt oluşturamaz.
2. Sorular bir kez sorulur. Bir tasarım için 1, soru varsa 2 istek yapılır; geçici bir hatada her istek en fazla bir kez yinelenir.
3. Listede olmayan değer kullanılmaz, varsayılanı alınır. Yazı rengi belirtilmediyse zeminde okunan siyah ya da beyaz seçilir. 40 karakteri aşan yazının tamamı ve çizilemeyen istekler stüdyo notuna yazılır.
4. **Telif:** Model telifli bir istek bildirirse önizleme ve kayıt oluşmaz, iki seçenek sunulur. "Özgün bir tasarım yap" tek kullanımlık bir kimlikle en fazla 1 ek istek yapar. İlk adımda işaretlenen adlar (ekleri ve farklı yazımlarıyla) fikirden çıkarılıp yerine "özgün bir motif" yazılır; adlar bulunamazsa istek hiç yapılmaz. Denetim müşterinin cümlesine değil, üretilen yazı, not ve çizilemeyen isteklere uygulanır. Uygun sonuç çıkmazsa ilk istekteki ürün ve renkle, yazısız ve simgesiz bir başlangıç önizlemesi ve tasarım seansı düğmesi açılır. Tanımayı model yapar, kesin değildir; CRM'de "Telif kontrolü stüdyoda yapılır." notu bu yüzden durur.
5. Önizlemeyi `design-preview.js` doğrulanmış alanlardan çizer. Yazı yalnızca metin düğümü olarak eklenir, baskı alanına sığana kadar satırlara bölünür ve küçültülür; alan ayrıca kırpılır. Alan değişiklikleri tarayıcıda çizilir, istek atılmaz.
6. "Stüdyoya gönder" ayrı bir formda ad, e-posta ve KVKK onayı ister. Sunucu bütün alanları yeniden doğrular; yazı, simge ve not birlikte boşsa reddeder. Talep `tickets` ve `design_requests` tablolarına aynı işlemde yazılır, stüdyoya düz metin özet gider (Gmail bilgisi varsa).
7. CRM'de `design_requests` kaydı olan mesaj "Tasarım talebi" kategorisinde görünür; `tickets.category` değeri `teklif` olarak kalır, böylece mevcut tablo değişmez.
8. Masaüstündeki "Sitede önizle" alanları adresin `#tasarim=` kısmında taşır. Tarayıcı bu kısmı sunucuya göndermez; sayfa onu okur okumaz adres çubuğundan siler ve alanları `design/open` ile doğrulatır. Ad ve e-posta taşınmaz.
9. Fikir metni veritabanına, loga ya da sunucu belleğine yazılmaz. Çıkan alanlar taslak olarak bellekte tutulur; 30 dakika sonra kullanılamaz, bellekten bir sonraki taslak açılınca ya da sunucu kapanınca silinir.

### Yönetici asistanı akışı

1. Back-end her istekte toplu bir CRM özeti hesaplar (`crm_snapshot`):
   - bu hafta (Pazartesi–bugün) ve geçen haftanın aynı günleri: net ciro, geçerli sipariş, ortalama sepet, yeni müşteri, tekrar oranı, değişim yüzdeleri;
   - bugün ve açık işler: Bugün ekranındaki KPI'lar ve açık siparişlerin durum sayıları;
   - segmentler: her segmentin müşteri sayısı, payı, ortalama harcaması, son siparişten bu yana ortalama gün, e-posta izinli aktif müşteri sayısı.
   Sayılar modele biçimlendirilmiş metin olarak gider; model hesap yapmaz.
2. **Gizlilik:** Özette müşteri adı, telefonu, e-postası, sipariş notu ya da tek bir müşteri kaydı yoktur. Belirli bir müşteri sorulursa asistan Müşteriler ekranını (`#musteriler`) gösterir.
3. **Sayı doğrulama:** Yanıttaki (ve taslak metinlerindeki) her sayı, özet, ürün listesi ve kullanıcının mesajıyla karşılaştırılır. Kaynakta olmayan bir sayı varsa yanıta uyarı eklenir. 0–10 arası küçük sayılar (madde numarası vb.) serbesttir.
4. Sohbette araç yoktur. "Kampanya yaz" denirse asistan metni sohbete yazmaz, "Kampanya metni yaz" bölümünü gösterir.
5. **Kampanya metni yaz** (pencerede ayrı sekme): Kullanıcı segment seçer. Back-end Gemini'den yapılandırılmış çıktı ister (`response_mime_type = application/json`, şema: `email_konu`, `email_metin`). Girdi olarak yalnızca seçilen segmentin toplu değerleri, ürün listesi ve bilgi dosyası gider. Metin önizlenir ve düzenlenebilir.
6. **Metin kontrolü** (`check_campaign_text`, hem üretimde hem kayıtta): uzunluklar; `%`; bilgi dosyasında olmayan vaatler (indirim, ücretsiz, bedava, ikram, kahve, çekiliş, kupon, kargo, son gün, sınırlı süre, fırsat …); ürün listesinde ve bilgi dosyasında olmayan sayı ve fiyatlar; "uzun süredir uğramadın" türü ifadelerin Uykuda, Soğuyan ve Kaybolmak Üzere dışındaki hedeflerde kullanılması. Çalışma günleri "Pazartesi–Cumartesi" biçimine çevrilir. Sorun varsa önizlemede uyarı çıkar, kayıt reddedilir (400).
7. "Taslak olarak kaydet" butonu metni `campaigns` tablosuna `status = 'taslak'`, hedef segment ve metinle yazar. Taslak için alıcı listesi (`campaign_events`) oluşturulmaz, yani hiçbir şey "gönderildi" sayılmaz. Model bu adrese erişemez. Kampanyalar ekranı taslağı "Taslak" durumuyla ve metinleriyle gösterir. Ayrıntıdaki "Kampanyaya dönüştür" düğmesi Yeni kampanya formunu taslakla doldurur; form kaydedilince aynı kayıt kampanyaya dönüşür (`draft_id`) ve alıcı listesi o anda oluşur. Bu formda hedefe uymayan ifadeler yalnızca uyarı verir, kaydı engellemez.
8. Şema: `campaigns` tablosuna `status`, `email_subject`, `email_text` sütunları eklendi. Eski veritabanı dosyalarına `init_db` (`python app.py` açılışı) bu sütunları bir kez ekler (`backend/db.py`, `_migrate`). Mevcut kampanyalar `aktif` olur, veri silinmez. Not: `FLASK_DEBUG=1` ile açık sunucu bir `.py` dosyası değişince kendini yeniden başlatır ve `__main__` altındaki `init_db()` yeniden çalışır; şema değişiklikleri bu yüzden açık geliştirme sunucusunda hemen uygulanır.

### Kampanya test maili

`POST /api/admin/campaigns/<id>/test-mail` (yönetici ve pazarlama rolü) kampanyanın konusunu ve metnini `backend/services/mailer.py` ile stüdyonun kendi adresine (`GMAIL_USER`) gönderir. İstek gövdesi boş JSON olmalıdır (`{}`); alıcı ya da başka bir alan gelirse 400 döner. Konusu ya da metni boş kampanya da 400 alır. Mail düz metin ve sade HTML sürümü içerir; dış görsel ve izleme kodu yoktur. İki gönderim arasında en az 60 saniye olmalı, saatte en fazla 5 gönderim yapılabilir (429); sayaç bellektedir, sunucu yeniden açılınca sıfırlanır. Hata olursa yeniden denenmez (502). Test maili `campaign_events` tablosuna yazılmaz. Kampanyayı kaydetmek hiçbir mail göndermez.

### Mesaja yanıt

Mesaj ayrıntısı (`#mesajlar/<id>`, yönetici ve destek rolü) mesajı, yanıt geçmişini ve "Yanıtla" düğmesini gösterir. Hazır kalıplar `backend/services/reply_templates.py` içindedir; fiyatlar her açılışta ürün kataloğundan okunur.

1. `POST /api/admin/tickets/<id>/reply/preview` yalnızca `subject` ve `body` alır. Alıcıyı mesaj kaydından okur, maili 10 dakika bellekte tutar ve onay penceresinin içeriğiyle birlikte tek kullanımlık bir onay kodu döndürür. Mail göndermez.
2. `POST /api/admin/tickets/<id>/reply` yalnızca bu kodu alır ve bekleyen maili olduğu gibi gönderir. Kod yalnızca önizlemeyi açan oturumda geçerlidir ve bir kez kullanılır; süresi dolmuş ya da kullanılmış kod 409, fazladan alan 400 alır.
3. Sentetik mesajlar, `.test` uzantılı ve geçersiz adresler reddedilir (400). İki yanıt arasında en az 30 saniye olmalı, saatte en fazla 20 yanıt gönderilebilir (429).
4. Yanıt `ticket_replies` tablosuna gönderimden önce `gonderiliyor` olarak yazılır, sonuç `gonderildi` ya da `gonderilemedi` olur; sunucu o sırada kapanırsa ekranda "Sonuç belirsiz" görünür. Başarılı yanıtta mesaj "Yanıtlandı" etiketi alır ve durumu "Açık" ise "İşlemde" olur. Hatada etiket ve durum değişmez, yeniden denenmez (502).
5. Tablo, `python app.py` ilk açıldığında `init_db` ile oluşur; mevcut kayıtlar değişmez.

Kişinin bu maile verdiği karşılık CRM'e değil, stüdyonun Gmail kutusuna gelir.

### Sohbet penceresi (site ve CRM)

- CRM'de pencere betiği yalnızca yönetici ve pazarlama rolünde yüklenir; sağ alttaki "Asistan" butonu diğer rollerde görünmez.
- CRM'deki sohbet ayrı bir anahtarla sekmede tutulur ve "Sohbeti temizle" ile silinir.

- Sohbet ve bekleyen taslağın kimliği yalnızca tarayıcı sekmesinde (`sessionStorage`) tutulur; sekme kapanınca silinir. "Sohbeti temizle" ikisini de siler; sipariş onaylanınca sohbet temizlenir.
- Sayfa değişince bekleyen özet kartı `/pending` ile geri getirilir; süresi dolmuşsa "Özetin süresi doldu, asistandan yeniden isteyebilirsin." yazılır.
- Yanıt beklenirken "yazıyor…" görünür; 30 saniyede yanıt gelmezse istek kesilir ve "Asistan şu an yanıt veremiyor, lütfen tekrar dene ya da bize ulaş." yazılır.
- Özet kartında KVKK kutucuğu işaretlenmeden "Onayla" butonu pasiftir.
- Model yanıtı HTML olarak değil düz metin olarak basılır; yalnızca sitenin kendi sayfa adları bağlantıya çevrilir.

### Masaüstü uygulaması

- Masaüstü uygulaması Flask sunucusunun bir istemcisidir. Siteyle aynı `/api/assistant` ve `/api/admin/login` uç noktalarını kullanır, veritabanına ya da Gemini'ye doğrudan bağlanmaz. Adres `http://127.0.0.1:5000`; `PORT` ortam değişkeniyle değişir.
- Müşteri ve Yönetici sekmesinin her birinin ayrı istemcisi ve ayrı çerez kabı (`CookieJar`) vardır. Yönetici girişi sunucu oturumunu sıfırladığı için ortak çerez, müşterinin bekleyen sipariş özetini silerdi. Çerezler yalnızca bellektedir; uygulama kapanınca silinir. Şifre kutusu giriş isteği gönderilirken temizlenir.
- Ağ istekleri arka plan iş parçacığında çalışır, sonuç kuyrukla arayüze döner; Gemini beklenirken pencere donmaz. İstek sınırı 35 sn (sunucu Gemini çağrılarını 27 sn ile sınırlar).
- Hata mesajları: sunucu kapalıysa "Önce sunucuyu başlatın: python app.py" ve "Tekrar dene". Sunucunun kendi Türkçe mesajları yalnızca 4xx ve 503'te gösterilir; diğer hatalarda, zaman aşımında ve beklenmeyen durumlarda yalnızca genel mesaj çıkar. Dosya yolu, iz (traceback) ya da adres gösterilmez. Pencere başlığı sabittir: "Dropix Asistan".
- Uygulama Windows'ta kendi uygulama kimliğini (AppUserModelID `Dropix.Asistan`) tanımlar. Böylece görev çubuğunda Python simgesi yerine `dropix.ico` görünür.
- Kısayol betiği masaüstü klasörünü Windows'a sorar (OneDrive'a taşınmış masaüstünde de doğru yer) ve yolları PowerShell'e ortam değişkeniyle verir; betikte sabit yol yoktur. Oluşan `.lnk` repoya girmez (`.gitignore`).

### Gizlilik ve hata yönetimi

- Gemini yalnızca sunucudan çağrılır; anahtar `.env`'deki `GEMINI_API_KEY`'den okunur, kodda ve repoda yoktur.
- Model `GEMINI_MODEL` ile seçilir; boşsa `gemini-3.5-flash-lite`.
- Gemini 5xx ya da zaman aşımı verirse istek başına bir kez otomatik tekrar denenir. Bir isteğin tüm Gemini çağrıları toplam 27 saniyeyle sınırlıdır; böylece sitedeki 30 saniyelik sınırdan önce yanıt döner. Tekrar aynı HTTP isteği içinde olduğu için hız sınırı sayacına bir kez yazılır.
- Anahtar yoksa, kota dolarsa, süre dolarsa ya da model hatası olursa kullanıcı yalnızca "Asistan şu an yanıt veremiyor, lütfen bize ulaşın." mesajını görür (HTTP 503). Loga yalnızca hata türünün adı yazılır; hata mesajı, anahtar ve istem metni yazılmaz.
- Müşteri asistanının CRM verisine erişimi yoktur: sistem istemine yalnızca ürün listesi ve bilgi dosyası girer.
- Ad, telefon ve e-posta istenmeden önce asistan KVKK bilgisi verir ve bu bilgilerin Google Gemini'ye iletildiğini söyler.
