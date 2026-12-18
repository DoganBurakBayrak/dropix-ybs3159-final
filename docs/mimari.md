# REFRESH · Mimari

Tek Flask sunucusu (`app.py`) siteyi `/`, CRM'i `/admin`, API'yi `/api` altında sunar.
Site, CRM ve asistan aynı SQLite veritabanını (`database/refresh.db`) kullanır.

## REFRESH Asistan

### Bileşenler

| Yer | Görev |
|---|---|
| `ai-app/src/refresh_ai/llm.py` | Gemini çağrısı, araç döngüsü, geçmişi son 10 mesaja kırpma, hata yönetimi |
| `ai-app/src/refresh_ai/customer.py` | Müşteri asistanı: sistem istemini kurar, sipariş taslağı aracı, onaylı kayıt |
| `ai-app/knowledge/refresh-bilgi.md` | Saatler, 16:00 kuralı, teslim, dosya formatları, iade, SSS (fiyat yok) |
| `ai-app/prompts/` | Sistem istemleri ve asistan için kullanılan CO-STAR istemlerinin kopyası |
| `backend/api/assistant.py` | `/api/assistant` uç noktaları (Flask blueprint) |
| `backend/services/orders.py` | Sipariş doğrulama ve kayıt; site formu ile asistan aynı fonksiyonu kullanır |
| `ai-app/tests/test_assistant.py` | Sahte Gemini istemcisiyle otomatik testler |
| `website/js/assistant.js`, `website/css/assistant.css` | Sitedeki "REFRESH Asistan" butonu ve sohbet penceresi (tüm sayfalarda) |

### Uç noktalar

| Yöntem ve yol | Erişim | İş |
|---|---|---|
| `POST /api/assistant/customer` | Herkese açık (IP başına 10 dk'da 30 mesaj) | `{"messages": [{"role": "user"/"assistant", "text": "..."}]}` alır; `reply` ve varsa `pending_order` döndürür |
| `POST /api/assistant/customer/confirm` | Yalnızca taslağı oluşturan tarayıcı oturumu | `{"pending_id": "...", "kvkk": true}` ile bekleyen taslağı siparişe çevirir |
| `POST /api/assistant/customer/pending` | Yalnızca taslağı oluşturan tarayıcı oturumu | Taslak hâlâ geçerliyse özetini döndürür (tüketmez), değilse 404 |

İstekler yalnızca JSON kabul edilir (diğerleri 415).

### Müşteri asistanı akışı

1. Her istekte sistem istemi yeniden kurulur: müşteri istemi + bugünün tarihi + **veritabanından okunan ürün listesi ve fiyatlar** + bilgi dosyası. Ürün listesi veritabanında fiyata göre sıralanır ve kategorisiyle verilir; "en ucuz / en pahalı" karşılaştırmasını model hesaplamaz, sıralamayı kullanır.
2. Geçmiş istemciden gelir; sunucu son 10 mesajı alır, her mesajı 1000 karakterle sınırlar. Sohbet veritabanına yazılmaz.
3. Modelin tek aracı `siparis_taslagi_hazirla`'dır. Araç, site formunun doğrulamasını (`validate_order`) çalıştırır:
   - hata varsa hataları modele döndürür, model eksik bilgiyi yeniden sorar;
   - geçerliyse toplamı veritabanı fiyatıyla hesaplar, taslağı **yalnızca bellekte** 30 dakika saklar ve yanıta `pending_order` (kimlik + özet) ekler.
4. Model kayıt yapamaz; kayıt aracı modele hiç verilmez. Kayıt, kullanıcının KVKK kutucuğunu işaretleyip Onayla'ya basmasıyla gelen `confirm` isteğinde yapılır. Doğrulama bu anda yeniden çalışır (KVKK dahil). Sipariş `sales_channel = 'asistan'`, `order_status = 'beklemede'`, `is_synthetic = 0` olarak yazılır. Taslak kimliği tek kullanımlıktır.
   - Taslak kimliği `secrets.token_urlsafe(16)` ile üretilir (128 bit, tahmin edilemez) ve taslak, onu oluşturan tarayıcı oturumuna bağlanır (imzalı Flask oturum çerezindeki rastgele `ast_sid`). `/pending` ve `/confirm` başka oturumdan gelirse, taslağın yok ya da süresi dolmuş olduğu durumla birebir aynı 404 yanıtını döner. Başka oturumun denemesi taslağı tüketmez.
5. Kayıttan sonra stüdyoya e-posta bildirimi gider (yalnızca `.env`'de Gmail bilgisi varsa).

### Sohbet penceresi (site)

- Sohbet ve bekleyen taslağın kimliği yalnızca tarayıcı sekmesinde (`sessionStorage`) tutulur; sekme kapanınca silinir. "Sohbeti temizle" ikisini de siler; sipariş onaylanınca sohbet temizlenir.
- Sayfa değişince bekleyen özet kartı `/pending` ile geri getirilir; süresi dolmuşsa "Özetin süresi doldu, asistandan yeniden isteyebilirsin." yazılır.
- Yanıt beklenirken "yazıyor…" görünür; 30 saniyede yanıt gelmezse istek kesilir ve "Asistan şu an yanıt veremiyor, lütfen tekrar dene ya da bize ulaş." yazılır.
- Özet kartında KVKK kutucuğu işaretlenmeden "Onayla" butonu pasiftir.
- Model yanıtı HTML olarak değil düz metin olarak basılır; yalnızca sitenin kendi sayfa adları bağlantıya çevrilir.

### Gizlilik ve hata yönetimi

- Gemini yalnızca sunucudan çağrılır; anahtar `.env`'deki `GEMINI_API_KEY`'den okunur, kodda ve repoda yoktur.
- Model `GEMINI_MODEL` ile seçilir; boşsa `gemini-3.5-flash-lite`.
- Gemini 5xx ya da zaman aşımı verirse istek başına bir kez otomatik tekrar denenir. Bir isteğin tüm Gemini çağrıları toplam 27 saniyeyle sınırlıdır; böylece sitedeki 30 saniyelik sınırdan önce yanıt döner. Tekrar aynı HTTP isteği içinde olduğu için hız sınırı sayacına bir kez yazılır.
- Anahtar yoksa, kota dolarsa, süre dolarsa ya da model hatası olursa kullanıcı yalnızca "Asistan şu an yanıt veremiyor, lütfen bize ulaşın." mesajını görür (HTTP 503). Loga yalnızca hata türünün adı yazılır; hata mesajı, anahtar ve istem metni yazılmaz.
- Müşteri asistanının CRM verisine erişimi yoktur: sistem istemine yalnızca ürün listesi ve bilgi dosyası girer.
- Ad, telefon ve e-posta istenmeden önce asistan KVKK bilgisi verir ve bu bilgilerin Google Gemini'ye iletildiğini söyler.
