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

### Uç noktalar

| Yöntem ve yol | Erişim | İş |
|---|---|---|
| `POST /api/assistant/customer` | Herkese açık (IP başına 10 dk'da 30 mesaj) | `{"messages": [{"role": "user"/"assistant", "text": "..."}]}` alır; `reply` ve varsa `pending_order` döndürür |
| `POST /api/assistant/customer/confirm` | Herkese açık | `{"pending_id": "...", "kvkk": true}` ile bekleyen taslağı siparişe çevirir |

İstekler yalnızca JSON kabul edilir (diğerleri 415).

### Müşteri asistanı akışı

1. Her istekte sistem istemi yeniden kurulur: müşteri istemi + bugünün tarihi + **veritabanından okunan ürün listesi ve fiyatlar** + bilgi dosyası.
2. Geçmiş istemciden gelir; sunucu son 10 mesajı alır, her mesajı 1000 karakterle sınırlar. Sohbet veritabanına yazılmaz.
3. Modelin tek aracı `siparis_taslagi_hazirla`'dır. Araç, site formunun doğrulamasını (`validate_order`) çalıştırır:
   - hata varsa hataları modele döndürür, model eksik bilgiyi yeniden sorar;
   - geçerliyse toplamı veritabanı fiyatıyla hesaplar, taslağı **yalnızca bellekte** 30 dakika saklar ve yanıta `pending_order` (kimlik + özet) ekler.
4. Model kayıt yapamaz; kayıt aracı modele hiç verilmez. Kayıt, kullanıcının KVKK kutucuğunu işaretleyip Onayla'ya basmasıyla gelen `confirm` isteğinde yapılır. Doğrulama bu anda yeniden çalışır (KVKK dahil). Sipariş `sales_channel = 'asistan'`, `order_status = 'beklemede'`, `is_synthetic = 0` olarak yazılır. Taslak kimliği tek kullanımlıktır.
5. Kayıttan sonra stüdyoya e-posta bildirimi gider (yalnızca `.env`'de Gmail bilgisi varsa).

### Gizlilik ve hata yönetimi

- Gemini yalnızca sunucudan çağrılır; anahtar `.env`'deki `GEMINI_API_KEY`'den okunur, kodda ve repoda yoktur.
- Model `GEMINI_MODEL` ile seçilir; boşsa `gemini-3.5-flash-lite`.
- Anahtar yoksa, kota dolarsa, zaman aşımı (30 sn) ya da model hatası olursa kullanıcı yalnızca "Asistan şu an yanıt veremiyor, lütfen bize ulaşın." mesajını görür (HTTP 503). Loga yalnızca hata türünün adı yazılır; hata mesajı, anahtar ve istem metni yazılmaz.
- Müşteri asistanının CRM verisine erişimi yoktur: sistem istemine yalnızca ürün listesi ve bilgi dosyası girer.
- Ad, telefon ve e-posta istenmeden önce asistan KVKK bilgisi verir ve bu bilgilerin Google Gemini'ye iletildiğini söyler.
