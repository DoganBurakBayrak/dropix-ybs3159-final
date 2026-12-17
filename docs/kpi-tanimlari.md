# REFRESH CRM · KPI Tanımları

Bütün göstergeler veritabanındaki kayıtlardan anlık hesaplanır; hiçbir KPI tabloda
hazır değer olarak saklanmaz. Siteden gelen gerçek kayıtlar (`is_synthetic = 0`) ve
sentetik kayıtlar (`is_synthetic = 1`) hesaplara birlikte girer.

## Temel kavramlar

| Kavram | Tanım |
|---|---|
| Geçerli sipariş | `orders.order_status = 'teslim_edildi'` olan sipariş. |
| İptal sipariş | `order_status = 'iptal'`. Hiçbir satış hesabına girmez. |
| Açık sipariş | `order_status` değeri `beklemede`, `onaylandi` veya `hazir` olan sipariş. Satışa girmez, operasyon takibinde kullanılır. |
| Kalem tutarı | `quantity × unit_price_at_sale_kurus − discount_kurus` (kuruş). Negatif olamaz. |
| Ücretsiz yeniden basım | `order_items.is_free_reprint = 1`. Tutarı 0 kabul edilir, gelir üretmez. |
| Dönem | Seçilen başlangıç ve bitiş tarihleri arası (iki uç dahil). Varsayılan: bugün dahil son 30 gün. |
| Önceki dönem | Seçilen dönemle aynı uzunlukta, hemen önceki aralık. |
| Teslim anı | `orders.delivered_at`. Yalnızca `teslim_edildi` siparişte doludur; CRM'de sipariş "Teslim Edildi"ye çekildiği an yazılır, başka duruma çekilince silinir. |
| Bugün | Sunucunun yerel tarihi. Hafta Pazartesi başlar. |
| Müşteri tipi | `ogrenci` (Öğrenci), `kulup` (Kulüp / topluluk), `esnaf` (Esnaf), `bireysel` (ekranda "Diğer": hediye arayanlar, eski fotoğraf sahipleri vb.). Siteden gelen siparişte müşteri kendisi seçer. |

## Bugün ekranı KPI'ları (CRM açılış ekranı)

| KPI | Formül | Not |
|---|---|---|
| Bugünkü sipariş | `date(order_date) = bugün` ve `order_status <> 'iptal'` olan sipariş sayısı | Gerçek + sentetik. |
| Bugünkü ciro | `date(delivered_at) = bugün` olan teslim edilmiş siparişlerin kalem tutarları toplamı (ücretsiz yeniden basım hariç) | Ciro teslimde oluşur; iptal ve açık siparişler girmez. |
| Bekleyen iş | `order_status` değeri `beklemede`, `onaylandi` veya `hazir` olan sipariş sayısı | Alt bilgi: bunlardan `due_date <= bugün` olanlar (bugün yetişmesi gereken ya da gecikmiş). |
| Aynı gün teslim oranı | Pay: son 30 günde (bugün dahil) saat 16:00'dan önce verilmiş ve `date(delivered_at) = date(order_date)` olan sipariş sayısı. Payda: son 30 günde 16:00'dan önce verilmiş teslim edilmiş sipariş sayısı | 16:00 sonrası siparişlere aynı gün sözü verilmediği için paydaya girmez. Payda 0 ise "—". |
| Yeni müşteri (bu hafta) | `date(created_at)` bu haftanın Pazartesisi ile bugün arasında olan müşteri sayısı | İlk kez form dolduran ya da CRM'e eklenen kişi kayıt anında sayılır. |
| Açık mesaj | `tickets.status` değeri `acik` veya `islemde` olan kayıt sayısı | Dönemden bağımsız. |

**Gecikmiş sipariş:** `due_date` bugünden önce olduğu hâlde `beklemede`, `onaylandi` ya da `hazir` durumunda kalan sipariş. Sentetik veride gecikmiş / bekleyen iş oranı %5'in altında tutulur (veri kalitesi kontrolü 21).

**Rol ve ekranlar:** Stüdyo yöneticisi tüm ekranlar; Üretim sorumlusu Bugün; Pazarlama sorumlusu Analiz, Segmentler, Kampanyalar; Müşteri hizmetleri Müşteriler, Mesajlar.

**Üretim panosu:** Açık siparişlerin tamamı ile bugün teslim edilenler gösterilir. Kart, `due_date <= bugün` ise turuncu kenarlıkla "bugün yetişmeli" olarak işaretlenir. İptal edilen sipariş panodan çıkar ve bir daha değiştirilemez.

## Dönem KPI'ları (Analiz ekranında güncellenecek)


| KPI | Formül | Not |
|---|---|---|
| Net satış | Dönemdeki geçerli siparişlerin kalem tutarları toplamı (ücretsiz yeniden basımlar hariç) | Kuruş olarak hesaplanır, TL olarak gösterilir. |
| Geçerli sipariş sayısı | Dönemde `order_date`'i olan geçerli siparişlerin sayısı | |
| Bugünkü siparişler | `due_date = bugün` olan açık siparişlerin sayısı | "Bugün ne teslim edilecek?" sorusunun cevabı. |
| Aktif müşteri | Bitiş tarihinden geriye 90 gün içinde en az bir geçerli siparişi olan benzersiz `customer_id` sayısı | |
| Yeni müşteri | İlk geçerli siparişi dönem içinde olan benzersiz müşteri sayısı | Kayıt tarihi değil, ilk geçerli sipariş tarihi esas alınır. |
| Ortalama sipariş tutarı | Net satış ÷ geçerli sipariş sayısı | Payda 0 ise "—" gösterilir. |
| Tekrar satın alma oranı | Pay: dönemde 2 veya daha fazla geçerli siparişi olan müşteri sayısı. Payda: dönemde en az 1 geçerli siparişi olan müşteri sayısı | Yüzde olarak gösterilir; payda 0 ise "—". |
| Açık mesaj / talep | `tickets.status` değeri `acik` veya `islemde` olan kayıt sayısı | Dönemden bağımsız, anlık durum. |
| Pasif müşteri | Son geçerli siparişinin üzerinden 120 günden fazla geçmiş müşteri | "Kaybedildi" değil, "pasifleşme riski" olarak etiketlenir. |

## Hesaplama kuralları

- İptal siparişler ve ücretsiz yeniden basımlar satış, ortalama sipariş tutarı ve tekrar satın alma hesaplarına girmez.
- Para iadesi yoktur. Hatalı baskıda ücretsiz yeniden basım yapılır ve `baski_hatasi` kategorisinde bir destek talebi açılır.
- Müşteriler her zaman benzersiz `customer_id` ile sayılır.
- Önceki dönem karşılaştırmasında önceki değer 0 ise değişim yüzdesi gösterilmez (sıfıra bölme yok).
- Para değerleri Türk lirası olarak biçimlendirilir (ör. 1.250,00 ₺).

## Analitik tanımları

RFM segmentleri ve kohort tablosunun tanımları, ilgili istem uygulandığında bu dosyaya eklenecek.

## Müşteri metrikleri ve segmentler (Müşteriler ekranı, A5'te Segmentler ekranı)

Hesap yalnızca **teslim edilmiş** siparişlerle yapılır (`backend/services/segments.py`).

| Metrik | Tanım |
|---|---|
| R (yakınlık) | Bugün − son teslim edilen siparişin tarihi (gün) |
| F (sıklık) | Teslim edilen sipariş sayısı |
| M (parasal) | Teslim edilen satırların toplamı (adet × birim fiyat − indirim; ücretsiz yeniden basım 0) |
| Hediye payı | Hediyelik kategorisindeki harcama / M |

Kurallar sırayla denenir, müşteri ilk uyan segmente girer:

| Sıra | Segment | Kural | Aksiyon önerisi |
|---|---|---|---|
| 1 | Henüz sipariş yok | F = 0 | İlk siparişe yönelik tasarım seansı daveti |
| 2 | Uykuda | R > 230 | Yılda bir büyük fırsatta (dönem başı, yılbaşı) hatırlatma; sık mesaj yok |
| 3 | Soğuyan | 120 < R ≤ 230 | Son siparişine benzer yeni tasarım örneği + sınırlı süreli küçük indirim |
| 4 | Kaybolmak Üzere | 60 < R ≤ 120 ve F ≥ 2 | Kişisel mesajla son siparişini hatırlatma, hızlı teslim önerisi |
| 5 | Yeni Gelenler | İlk teslim edilen sipariş son 30 günde | Memnuniyet sorusu, ikinci sipariş önerisi |
| 6 | Sadık Kulüpler | Tip kulüp ve F ≥ 3 | Yeni dönem ve etkinlik takvimine göre erken toplu tişört teklifi |
| 7 | Hediye Avcıları | Hediye payı ≥ %50 | Özel günler öncesi kişiye özel hediye fikirleri |
| 8 | Düzenli Müşteriler | F ≥ 2 | Sık aldığı ürünle ilgili yeni tasarım örnekleri |
| 9 | Tek Seferlik | Geri kalanlar (F = 1) | İlk siparişini tamamlayan ürün önerisi |

60–120 gün arasında tek siparişi olan müşteri "Kaybolmak Üzere"ye girmez; kural sırasına göre Hediye Avcıları ya da Tek Seferlik olur.

## Kampanya metrikleri (Kampanyalar ekranı)

| Metrik | Tanım |
|---|---|
| Alıcı | Kampanyaya "gonderildi" kaydı olan farklı müşteri sayısı |
| Açılma | "acildi" kaydı olan müşteri / alıcı |
| Siparişe dönüş | "siparise_dondu" kaydı olan müşteri / alıcı |

Yeni kampanyada alıcı listesi, oluşturulduğu anda hedef segmentteki **aktif** ve seçilen kanala (e-posta / SMS) **izin vermiş** müşterilerden hazırlanır. Kampanya o gün başlar. Gerçek e-posta ya da SMS gönderilmez. Açılma ve siparişe dönüş yalnızca sentetik kampanyalarda dolu; yeni kampanyalarda bunları ölçecek bir gönderim altyapısı yok.

## Mesaj kuralları (Mesajlar ekranı)

"Açık ve işlemde" sekmesi önce yüksek öncelikli, sonra en eski mesajı gösterir. Durum "Çözüldü" yapılınca çözülme anı yazılır, yeniden açılınca silinir. Sorumlu: Tasarım, Tezgâh, Yönetici ya da atanmamış.
