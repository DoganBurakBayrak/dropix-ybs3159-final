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

## KPI'lar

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
