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
| Önceki dönem | Seçilen dönemle aynı uzunlukta, hemen önceki aralık. "Bu yıl" seçiliyken geçen yılın aynı tarihleri (01.01.2025 – 20.12.2025 gibi; 29 Şubat geçen yılda yoksa 28 Şubat). |
| Teslim anı | `orders.delivered_at`. Yalnızca `teslim_edildi` siparişte doludur; CRM'de sipariş "Teslim Edildi"ye çekildiği an yazılır, başka duruma çekilince silinir. |
| Bugün | Sunucunun yerel tarihi. Hafta Pazartesi başlar. |
| Müşteri tipi | `ogrenci` (Öğrenci), `kulup` (Kulüp / topluluk), `esnaf` (Esnaf), `bireysel` (ekranda "Diğer": hediye arayanlar, eski fotoğraf sahipleri vb.). Siteden gelen siparişte müşteri kendisi seçer. |

## Bugün ekranı KPI'ları (CRM açılış ekranı)

| KPI | Formül | Not |
|---|---|---|
| Bugünkü sipariş | `date(order_date) = bugün` ve `order_status <> 'iptal'` olan sipariş sayısı | Gerçek + sentetik. |
| Bugünkü ciro | `date(delivered_at) = bugün` olan teslim edilmiş siparişlerin kalem tutarları toplamı (ücretsiz yeniden basım hariç) | Ciro teslimde oluşur; iptal ve açık siparişler girmez. |
| Bekleyen iş | `order_status` değeri `beklemede`, `onaylandi` veya `hazir` olan sipariş sayısı | Alt bilgi: bunlardan `due_date = bugün` olanlar (bugün) ve `due_date < bugün` olanlar (gecikmiş), ayrı ayrı. |
| Aynı gün teslim oranı | Pay: son 30 günde (bugün dahil) saat 16:00'dan önce verilmiş ve `date(delivered_at) = date(order_date)` olan sipariş sayısı. Payda: son 30 günde 16:00'dan önce verilmiş teslim edilmiş sipariş sayısı | 16:00 sonrası siparişlere aynı gün sözü verilmediği için paydaya girmez. Payda 0 ise "—". |
| Yeni müşteri (bu hafta) | `date(created_at)` bu haftanın Pazartesisi ile bugün arasında olan müşteri sayısı | İlk kez form dolduran ya da CRM'e eklenen kişi kayıt anında sayılır. |
| Açık mesaj | `tickets.status` değeri `acik` veya `islemde` olan kayıt sayısı | Dönemden bağımsız. |

**Gecikmiş sipariş:** `due_date` bugünden önce olduğu hâlde `beklemede`, `onaylandi` ya da `hazir` durumunda kalan sipariş. Sentetik veride gecikmiş / bekleyen iş oranı %5'in altında tutulur (veri kalitesi kontrolü 21).

**Rol ve ekranlar:** Stüdyo yöneticisi tüm ekranlar; Üretim sorumlusu Bugün; Pazarlama sorumlusu Analiz, Segmentler, Kampanyalar; Müşteri hizmetleri Müşteriler, Mesajlar.

**Üretim panosu:** Açık siparişlerin tamamı ile bugün teslim edilenler gösterilir. Teslim edilmemiş kart, `due_date = bugün` ise turuncu kenarlıkla "bugün yetişmeli", `due_date < bugün` ise kırmızı kenarlıkla "Gecikti · N gün" olarak işaretlenir; müşteri profilindeki sipariş tablosunda da aynı etiket görünür. İptal edilen sipariş panodan çıkar ve bir daha değiştirilemez.

## Dönem KPI'ları (Analiz ekranı)


| KPI | Formül | Not |
|---|---|---|
| Net satış | Dönemdeki geçerli siparişlerin kalem tutarları toplamı (ücretsiz yeniden basımlar hariç) | Kuruş olarak hesaplanır, TL olarak gösterilir. |
| Geçerli sipariş sayısı | Dönemde `order_date`'i olan geçerli siparişlerin sayısı | |
| Bugünkü siparişler | `due_date = bugün` olan açık siparişlerin sayısı | "Bugün ne teslim edilecek?" sorusunun cevabı. |
| Aktif müşteri | Bitiş tarihinden geriye 90 gün içinde en az bir geçerli siparişi olan benzersiz `customer_id` sayısı | |
| Yeni müşteri | İlk geçerli siparişi dönem içinde olan benzersiz müşteri sayısı | Kayıt tarihi değil, ilk geçerli sipariş tarihi esas alınır. |
| Ortalama sipariş tutarı | Net satış ÷ geçerli sipariş sayısı | Payda 0 ise "—" gösterilir. |
| Tekrar satın alma oranı | Pay: dönemde 2 veya daha fazla geçerli siparişi olan müşteri sayısı. Payda: dönemde en az 1 geçerli siparişi olan müşteri sayısı | Yüzde olarak gösterilir; payda 0 ise "—". Uzun dönemler için anlamlıdır; tek haftada bir müşterinin iki sipariş vermesi nadir olduğundan haftalık değer düşük çıkar. |
| Geri dönen müşteri oranı | Pay: dönemde en az 1 geçerli siparişi olan ve dönem başından önce de geçerli siparişi bulunan müşteri sayısı. Payda: dönemde en az 1 geçerli siparişi olan müşteri sayısı | Yüzde olarak gösterilir; payda 0 ise "—". Yalnızca yönetici asistanının haftalık özetinde kullanılır (`returning_rate`, `ai-app/src/refresh_ai/admin.py`). Analiz ekranında tekrar satın alma oranı gösterilir. |
| Açık mesaj / talep | `tickets.status` değeri `acik` veya `islemde` olan kayıt sayısı | Dönemden bağımsız, anlık durum. |
| Pasif müşteri | Son geçerli siparişinin üzerinden 120 günden fazla geçmiş müşteri | "Kaybedildi" değil, "pasifleşme riski" olarak etiketlenir. |

Analiz ekranında gösterilenler: net satış, teslim edilen sipariş, ortalama sipariş, yeni müşteri, tekrar satın alma oranı. Her biri, seçilen aralıkla aynı uzunluktaki bir önceki dönemle karşılaştırılır (oranlarda fark puan olarak). "Bu yıl" seçiliyken karşılaştırma geçen yılın aynı tarih aralığıyla yapılır; "Son 30 gün", "Son 3 ay", "Son 12 ay" ve elle seçilen tarihlerde eşit uzunluktaki önceki dönem kuralı geçerlidir.

## Analiz grafikleri

Hepsi seçilen tarih aralığındaki **teslim edilmiş** siparişlerle, sipariş tarihine göre hesaplanır (`backend/api/crm_analytics.py`).

| Grafik | Tanım |
|---|---|
| Teslim süresi (saat kadranı, polarArea) | Yalnızca **16:00'dan önce gelen** teslim edilmiş siparişler (aynı gün sözü bunlara verilir; yüzde ile kadran aynı siparişleri anlatır). Dilimler birbirini dışlar, her sipariş tek dilime düşer: önce teslim gününe bakılır (aynı gün / sonraki iş günü "ertesi gün" / daha sonrası "2+ gün"); aynı gün teslimler yalnızca geçen süreye (teslim anı − sipariş anı) göre 0–2, 2–4, 4–6 saat ve 6 saatten uzun ("aynı gün akşam") diye ayrılır. Dilim toplamı = kadrandaki sipariş sayısı. Dilim yarıçapı sipariş sayısının karekökü, böylece dilim alanı sayıyla orantılı ve küçük dilimler kaybolmaz. Büyük sayı: bu siparişlerden aynı gün teslim edilenlerin oranı, yanında seçili dönem. 16:00 sonrası gelenlerin sayısı grafiğin altında not olarak yazılır. |
| Ciro ve akademik takvim | Net satışın çizgisi; aralık 92 günü geçmiyorsa haftalık, geçiyorsa aylık. Seçili aralık bir ayı ya da haftayı tam kapsamıyorsa (ör. ayın 17'si) o nokta **eksik dönem**: içi boş nokta ve kesikli çizgiyle gösterilir, en yüksek / en düşük hesabına girmez. Arka plan bantları her yıl tekrar eder: sınav dönemi (2–20 Ocak, 1–14 Haziran), etkinlik dönemi (Mayıs bahar şenlikleri, 15 Haziran–5 Temmuz mezuniyet, 15 Eylül–30 Kasım yeni dönem ve kulüp etkinlikleri). |
| Ürün karması | Her müşteri tipinin net satışında tekstil, kâğıt baskı, hediyelik ve hizmet kategorilerinin payı (%100 yığılmış çubuk). |

Her grafiğin altında veriden üretilen bir cümle, bir aksiyon önerisi ve "Tablo olarak göster" görünümü vardır. Tutar kısaltmaları Türkçe: "200 bin ₺", "1,2 mn ₺".

**Aynı gün teslim oranının dönemi:** Bugün ekranında son 30 gün, Analiz'de seçili dönem; iki ekranda da oranın yanında yazılı. Tanım ikisinde de aynı: 16:00'dan önce gelen teslim edilmiş siparişlerden aynı takvim gününde teslim edilenlerin payı.

**Sentetik veri dönemi:** Seed'in çalıştığı aydan 25 ay öncesinin 1'inden bugüne (ilk ay açılış dönemi; karşılaştırılan iki 12 aylık dönem bunun dışında kalır). "Son 12 ay" = son 365 gün. Kampanyalar her yıl tekrarlanır (ör. "Yılbaşı Hediye 2025").

**Renkler:** Kategori renkleri mavi `#3A62B4`, turuncu `#F47230`, turkuaz `#0F9E8A`, sarı `#F2A600`. Renk körlüğü ayrımı ve parlaklık kontrollerinden geçti. Turuncu ve sarının beyaz zemine karşıtlığı 3:1'in altında olduğu için çubuklarda yüzde etiketi ve tablo görünümü var. Teslim süresinde aynı gün dilimleri maviden koyu maviye, sonraki günler turuncu. Ciro çizgisi lacivert.

## Hesaplama kuralları

- İptal siparişler ve ücretsiz yeniden basımlar satış, ortalama sipariş tutarı ve tekrar satın alma hesaplarına girmez.
- Para iadesi yoktur. Hatalı baskıda ücretsiz yeniden basım yapılır ve `baski_hatasi` kategorisinde bir destek talebi açılır.
- Müşteriler her zaman benzersiz `customer_id` ile sayılır.
- Önceki dönem karşılaştırmasında önceki değer 0 ise değişim yüzdesi gösterilmez (sıfıra bölme yok).
- Para değerleri Türk lirası olarak biçimlendirilir (ör. 1.250,00 ₺).

## Müşteri metrikleri ve segmentler (Müşteriler ve Segmentler ekranları)

Hesap yalnızca **teslim edilmiş** siparişlerle yapılır (`backend/services/segments.py`).

| Metrik | Tanım |
|---|---|
| R (yakınlık) | Bugün − son teslim edilen siparişin tarihi (gün) |
| F (sıklık) | Teslim edilen sipariş sayısı |
| M (parasal) | Teslim edilen satırların toplamı (adet × birim fiyat − indirim; ücretsiz yeniden basım 0) |
| Hediye payı | Hediyelik kategorisindeki harcama / M |

Kurallar sırayla denenir, müşteri ilk uyan segmente girer:

**RFM puanları (1–5):** Teslim edilmiş en az bir siparişi olan müşteriler arasında beşte birlik dilimler. Puan = 1 + ⌊5 × (değeri kendisinden küçük olan müşteri sayısı) / müşteri sayısı⌋. R'de son siparişe kalan gün sayısının eksisi kullanılır (yakın tarih yüksek puan), F'de sipariş sayısı, M'de toplam harcama. Eşit değerler aynı puanı alır, bu yüzden dilimler tam eşit olmayabilir (ör. çok sayıda F = 1). Siparişi olmayan müşteride puan yoktur. Puanlar 360° profilde açıklamasıyla, segment kartlarında ortalama olarak gösterilir.

| Sıra | Segment | Kural | Aksiyon önerisi |
|---|---|---|---|
| 1 | Henüz sipariş yok | F = 0 | İlk siparişe yönelik tasarım seansı daveti |
| 2 | Uykuda | R > 230 gün | Yılda bir büyük fırsatta (dönem başı, yılbaşı) hatırlatma; sık mesaj yok |
| 3 | Soğuyan | 120 < R ≤ 230 gün | Son siparişine benzer yeni tasarım örneği + sınırlı süreli küçük indirim |
| 4 | Kaybolmak Üzere | 60 < R ≤ 120 gün ve F ≥ 2 | Kişisel mesajla son siparişini hatırlatma, hızlı teslim önerisi |
| 5 | Şampiyonlar | R, F ve M puanlarının üçü de ≥ 4 | İndirim değil ayrıcalık: yeni ürünleri önce onlara göster, tavsiye iste |
| 6 | Yeni Gelenler | İlk teslim edilen sipariş son 30 günde | Memnuniyet sorusu, ikinci sipariş önerisi |
| 7 | Sadık Kulüpler | Tip kulüp ve F ≥ 3 | Yeni dönem ve etkinlik takvimine göre erken toplu tişört teklifi |
| 8 | Hediye Avcıları | Hediye payı ≥ %50 | Özel günler öncesi kişiye özel hediye fikirleri |
| 9 | Düzenli Müşteriler | F ≥ 2 | Sık aldığı ürünle ilgili yeni tasarım örnekleri |
| 10 | Tek Seferlik | Geri kalanlar (F = 1) | İlk siparişini tamamlayan ürün önerisi |

Burada R gün olarak son siparişten bu yana geçen süredir. 60–120 gün arasında tek siparişi olan müşteri "Kaybolmak Üzere"ye girmez; kural sırasına göre Şampiyonlar, Hediye Avcıları ya da Tek Seferlik olur.

**Kaybedilmeye yakın segmentler:** Uykuda + Soğuyan + Kaybolmak Üzere. Segmentler ekranında turuncu kenarla gösterilir, toplam payı ekranın başında yazar.

## Kohort tablosu (Segmentler ekranı)

Kohort = müşterinin ilk teslim edilen siparişinin ayı. Hücre (kohort, Ay k): o kohorttaki müşterilerden, ilk sipariş ayından k ay sonraki takvim ayında en az bir siparişi teslim edilenlerin yüzdesi. Ay 0 her zaman %100 olduğu için gösterilmez; Ay 1–11 gösterilir. Varsayılan son 12 kohort, "Tümünü göster" ile hepsi. Henüz gelmemiş aylar boş; içinde bulunulan ay eksik dönemdir (* ile işaretli), renk ölçeğine ve ortalamaya girmez. Ortalama satırı: eksik olmayan hücrelerin kohort büyüklüğüyle ağırlıklı ortalaması. Renk: tek renk (turkuaz) beş basamak, en yüksek orana göre; yazı karşıtlığı her basamakta en az 4,5:1.

## Sentetik veri hedefleri (veri kalitesi 22–25, yalnızca uyarı)

Referans gün son sentetik sipariş günüdür; "son 12 ay" = son 365 gün, önceki dönem = ondan önceki 365 gün (Analiz'deki "Son 12 ay" ile aynı).

| No | Hedef |
|---|---|
| 22 | Son 12 ayda net satış, önceki 12 aya göre %30–40 artmış |
| 23 | Yeni müşteri (ilk teslim edilen siparişi dönemde olan) sayısı iki dönemde birbirinden en fazla %15 farklı |
| 24 | Uykuda + Soğuyan + Kaybolmak Üzere toplamı müşterilerin en fazla %40'ı |
| 25 | Hiçbir segment müşterilerin %25'inden fazla değil |

Bu dördü mantık kontrolü değil, gerçekçilik hedefidir: tutmadığında rapor UYARI verir ve toplam sonuç başarısız sayılmaz. Mantık kontrolleri (1–21, 26a ve 26b: gelecek tarihli kayıt, iptalin ciroya girmemesi, negatif tutar, kayıttan önce sipariş vb.) ihlalde FAIL verir. Seed bu hedeflere göre ayarlıdır. Denenen tarihlerden 17, 21, 25 ve 29 Aralık ile 5 ve 12 Ocak'ta dördü de tuttu. 26 Ocak'ta 24 numaralı hedef %42,8 çıktı (Ocak finallerindeki durgunlukta son siparişler 60 günü geçiyor); akademik takvimin sakin dönemlerinde seed çalıştırılırsa bu hedef uyarı verebilir; sınav döneminde bu oranın değişmesi gerçekçidir.

## Kampanya metrikleri (Kampanyalar ekranı)

| Metrik | Tanım |
|---|---|
| Alıcı | Kampanyaya "gonderildi" kaydı olan farklı müşteri sayısı |
| Açılma | Yalnızca e-posta: "acildi" kaydı olan müşteri / alıcı. SMS'te açılma ölçülemez, "—" gösterilir. |
| Siparişe dönüş | E-posta: kampanyayı açan ("acildi") ve kampanya döneminde sipariş veren ("siparise_dondu") müşteri / alıcı. SMS: kampanya döneminde sipariş veren ("siparise_dondu") müşteri / alıcı. |

Siparişe dönüş, siparişin kampanya sayesinde verildiğini göstermez; ölçülen yalnızca "açtı ve kampanya döneminde sipariş verdi" (SMS'te "kampanya döneminde sipariş verdi") durumudur. "siparise_dondu" kaydı, alıcının kampanya başlangıcı ile bitişi arasında iptal edilmemiş bir siparişi olduğunda yazılır. Bu tanımla e-postada siparişe dönüş açılmayı geçemez. check_data.py iki mantık kontrolüyle denetler (FAIL): 26a, Kampanyalar ekranının alıcı, açılma ve siparişe dönüş sayılarını ekranın sorgusundan bağımsız bir sorguyla yeniden hesaplar ve kampanya kampanya karşılaştırır; 26b, "siparise_dondu" kaydı olan her alıcının kampanya döneminde (başlangıç ve bitiş günü dahil) iptal edilmemiş en az bir siparişi olduğunu doğrular ve ihlalde ilk üç örneği yazar.

Yeni kampanyada alıcı listesi, oluşturulduğu anda hedef segmentteki **aktif** ve seçilen kanala (e-posta / SMS) **izin vermiş** müşterilerden hazırlanır. Kampanya o gün başlar. Gerçek e-posta ya da SMS gönderilmez. Açılma ve siparişe dönüş yalnızca sentetik kampanyalarda dolu; yeni kampanyalarda bunları ölçecek bir gönderim altyapısı yok.

## Mesaj kuralları (Mesajlar ekranı)

"Açık ve işlemde" sekmesi önce yüksek öncelikli, sonra en eski mesajı gösterir. Durum "Çözüldü" yapılınca çözülme anı yazılır, yeniden açılınca silinir. Sorumlu: Tasarım, Tezgâh, Yönetici ya da atanmamış.
