# Dropix CRM · Gereksinimler

Dropix CRM, stüdyo yöneticisinin sabah açıp "dün ne oldu, bugün ne teslim edilecek,
kimle ilgilenmeliyim?" sorularına cevap bulduğu paneldir. Web sitesiyle aynı SQLite
veritabanını kullanır ve `/admin` altında çalışır. KPI formülleri: `kpi-tanimlari.md`.

## 1. Kavramlar

| Kavram | Ne demek? | Tablo |
|---|---|---|
| Müşteri | Sipariş veren ya da form dolduran kişi veya kurum (öğrenci kulübü, esnaf). Bir müşterinin çok siparişi olabilir. | `customers` |
| Sipariş | Stüdyoya verilen baskı işi. Bir siparişte birden çok ürün kalemi olabilir. Tasarım randevusu da sipariş olarak açılır (ürün: Yapay zekâ tasarım seansı). | `orders`, `order_items` |
| Destek talebi | "Bize Ulaşın" mesajı, soru, şikâyet ya da baskı hatası bildirimi. Bir müşteriye ve isteğe bağlı olarak bir siparişe bağlanabilir. | `tickets` |
| Kampanya | Belirli bir müşteri segmentine belirli bir dönem için hazırlanan e-posta kampanyası. Kaydetmek müşterilere mail göndermez. | `campaigns`, `campaign_events` |
| İletişim izni | Müşterinin e-posta ile pazarlama mesajı almayı kabul edip etmediği (KVKK). | `consents` |
| Etkileşim | Müşteriyle yapılan kayıtlı temas (telefon, mağaza ziyareti, not). | `interactions` |

## 2. Sipariş durum akışı

`beklemede → onaylandi → hazir → teslim_edildi`

- Üretim panosunda sipariş bu dört durumdan herhangi birine alınabilir ya da iptal edilebilir. `iptal` son durumdur, geri alınamaz.
- `teslim_edildi` seçilince teslim anı yazılır; sipariş başka duruma çekilince silinir.
- Siteden gelen sipariş `beklemede` olarak açılır.
- Satışa yalnızca `teslim_edildi` siparişler girer.

## 3. Gerçek ve sentetik kayıtlar

- Siteden, CRM'den ya da asistandan gelen kayıtlar: `is_synthetic = 0`.
- Seed betiğinin ürettiği kayıtlar: `is_synthetic = 1`, ad "Müşteri 0001" biçiminde, e-posta ve telefon boş.
- CRM listelerinde kayıtlar "Gerçek" ya da "Sentetik" rozetiyle ayırt edilir. Üretim panosu ve müşteri listesi bu ayrıma göre filtrelenebilir.
- Seed betiği yeniden çalıştığında gerçek kayıtlara dokunmaz.

## 4. Roller ve erişim

Sistemde seed betiğinin oluşturduğu, rol başına bir tane olmak üzere 4 demo hesap vardır.
Her rol yalnızca kendi ekranlarını ve o ekranların API'sini kullanabilir:

| Rol | Demo hesap | Gördüğü ekranlar |
|---|---|---|
| Stüdyo yöneticisi | `yonetici@dropix.test` | Hepsi |
| Üretim sorumlusu | `uretim@dropix.test` | Bugün |
| Pazarlama sorumlusu | `pazarlama@dropix.test` | Analiz, Segmentler, Kampanyalar |
| Müşteri hizmetleri | `destek@dropix.test` | Müşteriler, Mesajlar |

Kullanıcı hikâyelerinde geçen ihtiyaçlar:

| Rol | Ne görmek ister? |
|---|---|
| Stüdyo yöneticisi | Satış, açık siparişler, bugünkü teslimler, temel KPI'lar |
| Pazarlama sorumlusu | Segmentler, kampanyalar, tekrar gelen müşteriler, iletişim izinleri |
| Tezgâh / müşteri hizmetleri | Müşteri profili, sipariş durumu, gelen mesaj ve şikâyetler |

Giriş yapılmadan hiçbir CRM ekranı ve CRM API'si açılmaz.

## 5. Temel işlemler (CRUD)

| Varlık | Oluştur | Oku | Güncelle | Sil |
|---|---|---|---|---|
| Müşteri | CRM'den, sipariş formundan, bülten formundan, asistandan | Liste, 360° profil | Bilgi, durum | Yok (pasife alınır) |
| Sipariş | Site formundan, asistandan | Üretim panosu, müşteri profili | Durum | Yok (iptal edilir) |
| Destek talebi | İletişim formundan, asistandan (tasarım talebi) | Liste, detay | Durum, sorumlu, öncelik | Yok |
| Not / etkileşim | CRM'den | Profilde | — | — |
| Kampanya | CRM'den, yönetici asistanından (taslak) | Liste, detay | Yalnızca taslak, kampanyaya dönüştürülürken | Yok |

Bütün değişiklikler veritabanına yazılır; sayfa yenilenince kaybolmaz.

## 6. Modüller, kullanıcı hikâyeleri ve kabul kriterleri

"Tezgâh çalışanı" ayrı bir hesap değildir; bu hikâyeler Stüdyo yöneticisi hesabıyla karşılanır.

### 6.1 Bugün ve Analiz
İş problemi: Yönetici işin gidişatını ve bugünkü yükü görmek istiyor.

- Yönetici olarak, seçtiğim dönemin net satışını ve geçerli sipariş sayısını görmek istiyorum; böylece işin gidişatını anlarım.
- Yönetici olarak, bugün yetişmesi gereken ve geciken siparişlerin sayısını görmek istiyorum; böylece günü planlarım.
- Yönetici olarak, seçtiğim dönemi önceki eş uzunluktaki dönemle karşılaştırmak istiyorum; böylece artış ya da düşüşü fark ederim.

Kabul kriterleri:
- Bugün ekranında 6 KPI kartı; Analiz ekranında 5 KPI kartı ve 3 grafik (teslim süresi, ciro ve akademik takvim, ürün karması) vardır. Hepsi veritabanından hesaplanır; sabit sayı yoktur.
- Siteden yeni bir sipariş gelip teslim edildi yapıldığında, sayfa yenilenince seçili dönemin net satışı değişir.
- Satış olmayan dönemde ortalama sipariş ve tekrar satın alma kartları "—" gösterir, grafiklerin altında satış olmadığı yazar.

### 6.2 Müşteriler
İş problemi: Çalışan, bir müşterinin geçmişini hızlıca bulmak istiyor.

- Tezgâh çalışanı olarak, müşteriyi adına, e-postasına ya da telefonuna göre aramak istiyorum.
- Yönetici olarak, müşterileri tipe, kayıt tarihine, duruma ve segmente göre filtreleyip sıralamak istiyorum.
- Tezgâh çalışanı olarak, bir müşterinin bütün siparişlerini, mesajlarını, notlarını ve iletişim iznini tek ekranda (360° profil) görmek istiyorum.
- Yönetici olarak, yeni müşteri eklemek, bilgilerini düzenlemek ve not eklemek istiyorum.

Kabul kriterleri:
- Arama ve filtreler birlikte çalışır; sonuç yoksa boş durum mesajı görünür.
- 360° profil, müşterinin siparişlerini, mesajlarını, notlarını ve kampanyalarını ayrı bölümlerde, en yeni önce gösterir.
- Eklenen müşteri ya da not, sayfa yenilenince yerinde durur.

### 6.3 Sipariş takibi (Bugün ekranındaki üretim panosu)
İş problemi: Stüdyo, siteden ve asistandan gelen işleri kaçırmadan takip etmek istiyor.

- Tezgâh çalışanı olarak, siteden gelen yeni siparişleri hemen görmek istiyorum.
- Üretim sorumlusu olarak, siparişin durumunu beklemede → onaylandı → hazır → teslim edildi ya da iptal olarak değiştirmek istiyorum.
- Üretim sorumlusu olarak, açık siparişleri ve bugün teslim edilenleri durum sütunlarında görmek ve panoyu gerçek ya da sentetik kayıtlara göre filtrelemek istiyorum.

Kabul kriterleri:
- Sitede verilen sipariş, CRM sayfası yenilenince panonun Beklemede sütununda görünür.
- Durum değişikliği kalıcıdır; iptal edilen sipariş panodan çıkar ve bir daha değiştirilemez.
- Sipariş tutarı kalemlerden hesaplanır; iptal sipariş satışa girmez.

### 6.4 Pazarlama (Kampanyalar ekranı)
İş problemi: Pazarlama sorumlusu doğru müşteri grubuna, izni olanlara kampanya yapmak istiyor.

- Pazarlama sorumlusu olarak, bir segment seçip kampanya oluşturmak istiyorum.
- Pazarlama sorumlusu olarak, kampanyanın alıcı listesini, açılma ve siparişe dönüş oranlarını görmek istiyorum.
- Pazarlama sorumlusu olarak, yalnızca iletişim izni veren müşterilerin hedeflendiğinden emin olmak istiyorum.

Kabul kriterleri:
- Kampanya bir segmenti ya da bütün müşterileri hedefler ve kaydedildikten sonra listede durur.
- Kampanyayı kaydetmek müşterilere mail göndermez; yalnızca stüdyonun kendi adresine test maili gönderilebilir. Açılma ve siparişe dönüş bu yüzden yalnızca sentetik kampanyalarda doludur.
- Hedef listesinde izni olmayan müşteri yer almaz.
- Kampanya olaylarının tarihleri kampanya dönemi içindedir.

### 6.5 Destek (Mesajlar ekranı)
İş problemi: Gelen mesaj ve şikâyetler unutulmadan sonuçlandırılmalı.

- Tezgâh çalışanı olarak, "Bize Ulaşın" mesajlarını tek listede görmek istiyorum.
- Tezgâh çalışanı olarak, bir talebe sorumlu atamak ve durumunu açık → işlemde → çözüldü olarak değiştirmek istiyorum.
- Yönetici olarak, baskı hatası şikâyetlerini filtrelemek ve bağlı oldukları siparişin numarasını görmek istiyorum.

Kabul kriterleri:
- İletişim formundan gelen mesaj, CRM sayfası yenilenince `acik` durumuyla listede görünür.
- Sorumlu ve durum değişikliği kalıcıdır; `cozuldu` yapılınca çözüm tarihi yazılır.
- Talep, varsa müşteriye ve siparişe bağlı gösterilir.

### 6.6 Analitik (Segmentler ekranı)
İş problemi: Yönetici, müşterilerin ne kadar sık ve ne kadar harcayarak geri geldiğini anlamak istiyor.

- Pazarlama sorumlusu olarak, müşterileri sipariş davranışına ve RFM puanlarına göre 10 segmente ayrılmış görmek istiyorum.
- Yönetici olarak, ilk sipariş ayına göre müşterilerin sonraki aylarda geri dönme oranını (kohort tablosu) görmek istiyorum.
- Pazarlama sorumlusu olarak, kaybedilmeye yakın üç segmenti ve toplam payını görmek istiyorum.
- Yönetici olarak, bir segment kartından o segmentteki müşterilerin listesine geçmek istiyorum.

Kabul kriterleri:
- Segmentler davranıştan hesaplanır, rastgele etiket değildir.
- Kohort tablosu yalnızca geçerli siparişleri kullanır.
- Tanımlar `kpi-tanimlari.md` dosyasındadır.
