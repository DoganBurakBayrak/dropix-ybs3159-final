# Dropix Asistan · CO-STAR istemleri

Asistan için kullanılan istemlerin kopyası (kaynak: docs/istem-kitapcigi.md).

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

Aşamalar (her aşama sonunda çalıştır, test et ve kısa rapor ver):
- B1: Çekirdek + bilgi dosyası + istemler + müşteri endpoint'i + sipariş talebi yazma.
- B2: Sitedeki buton ve sohbet penceresi.
- B3: Yönetici endpoint'i + CRM'deki Asistan + kampanya taslağı.
- B4: Tkinter masaüstü uygulaması + .ico + .exe paketleme.

**T — Tone (Üslup):** Deneyimli bir yapay zekâ uygulama geliştiricisi gibi; güvenli, sade, kısa yorumlu kod.

**A — Audience (Kitle):** REFRESH'in müşterileri, stüdyo yöneticisi ve projeyi değerlendirecek hoca.

**R — Response (Çıktı):** Kodu doğrudan yaz. Tanımları ve mimariyi docs/mimari.md'ye ekle.

**Kabul kriterleri:** Asistan fiyatları veritabanından doğru söylüyor; bilmediği şeyi uydurmuyor; müşteri modunda CRM verisi vermiyor; onaylı sipariş talebi CRM'de "asistan" kaynağıyla görünüyor; yönetici asistanı CRM özetini ve segment kampanya metnini üretiyor, taslak Kampanyalar ekranında görünüyor; yetkisiz rol 403 alıyor; anahtar kodda, repoda, logda ve yanıtlarda yok; masaüstü uygulaması kendi simgesiyle açılıyor; sunucu kapalıyken anlaşılır mesaj veriyor.

**Sonuç notu:** `gemini-2.5-flash` 404 verdi, `gemini-3.5-flash` zaman aşımına düştü; varsayılan model `gemini-3.5-flash-lite` oldu (`.env`'deki `GEMINI_MODEL` ile değiştirilebilir). 10 otomatik test sahte Gemini ile geçti; 5 gerçek denemenin sonucu İstem 14-R1'de.

---

## İSTEM 14-R1 · B1 planının onayı ve değişiklikler
**Parça:** Yapay zekâ uygulaması · **Araç:** Claude Code · **Tarih:** 18.12.2026

B1 planındaki değişiklikler:
1. Saat sorulsun. Müşteri tipi varsayılan olmasın; asistan "öğrenci, kulüp, esnaf ya da kendin için mi?" diye sorsun, cevap yoksa "Diğer" olsun.
2. Onayı model vermesin: Asistan sipariş özetini ve toplam fiyatı gösterdiğinde sohbet penceresinde bir KVKK onay kutucuğu ve "Onayla" butonu çıksın. siparis_kaydet yalnızca kullanıcı kutucuğu işaretleyip butona bastığında, bekleyen sipariş kimliğiyle back-end'e gelen istekte çalışsın; modelin kendisi kaydı tetikleyemesin. B1'de bunun back-end tarafını kur, butonun arayüzü B2'de gelsin.
3. Doğrulama fonksiyonunu ortak hale getirdikten sonra sitedeki sipariş formunu yeniden test et; eskisi gibi çalıştığını raporla.
4. Gerçek Gemini ile 5 deneme yap: fiyat, saat, bilmediği bir soru (uydurmamalı), müşteri modundan CRM verisi isteme (reddetmeli), onaylı sipariş. Her denemenin sonucunu kısaca raporla. Denemelerde yalnızca sahte değerler kullan.
5. pip install google-genai komutunu yalnızca projenin .venv ortamında çalıştır, global kurulum yapma.

**Kabul kriterleri:** Kayıt aracının modelde olmadığı ve siparişin yalnızca KVKK onaylı ayrı istekle kaydedildiği otomatik testlerle doğrulandı; ortak doğrulamadan sonra site formu 7 durumda aynı sonucu veriyor; 5 gerçek Gemini denemesinin sonucu sonuç notunda.

**Sonuç notu:** Kayıt aracı modele verilmedi, sipariş yalnızca KVKK onaylı ayrı istekle kaydediliyor; ortak doğrulamadan sonra site formu 7 durumda aynı sonucu verdi. Deneme 5a'da asistan KVKK onayını sorduğu mesajda kişisel bilgileri de istedi; istem sıkılaştırıldı, yeniden denenmedi.

---

## İSTEM 14-R2 · B1 düzeltmeleri ve B2 ek şartları
**Parça:** Yapay zekâ uygulaması · **Araç:** Claude Code · **Tarih:** 18.12.2026

B1 düzeltmeleri:
1. Bilgi dosyasındaki iade kuralı şöyle değişsin: "Kişiye özel ürünlerde cayma hakkı yoktur. Ürün hatalıysa yasal hakların saklıdır; baskı hatası bizden kaynaklıysa ücretsiz yeniden basarız." Dosya formatı kuralı (PNG, JPG, PDF) kalsın.
2. Hız sınırı kalsın. Model değişikliği (gemini-3.5-flash-lite ve nedeni) İstem 14'ün sonuç notuna yazılsın.
3. B2'ye başlansın. B2'de ayrıca:
   - Yanıt beklenirken sohbet penceresinde "yazıyor..." göstergesi olsun; 30 saniyeyi geçerse "Asistan şu an yanıt veremiyor, lütfen tekrar dene ya da bize ulaş." mesajı çıksın.
   - Sipariş özeti geldiğinde KVKK kutucuğu ve "Onayla" butonu pencerede görünsün; kutucuk işaretlenmeden buton pasif kalsın.
   - B2 bittiğinde gerçek Gemini ile 1 deneme yapılsın: KVKK sırası. Asistan ad, telefon ve e-postayı istemeden önce yalnızca onay sormalı; onay gelmeden kişisel bilgi istememeli. Sonuç raporlansın.

**Kabul kriterleri:** Bilgi dosyasındaki iade kuralı istenen metinle aynı; gerçek Gemini denemesinde asistan ad, telefon ve e-postayı istemeden önce yalnızca KVKK onayı soruyor.

**Sonuç notu:** İade kuralı istenen metinle değiştirildi; "REFRESH Asistan" butonu ve sohbet penceresi 7 sayfanın hepsine eklendi. KVKK sırası denemesi ilk çalıştırmada Gemini 5xx verdiği için tekrarlandı; asistan önce yalnızca onay sordu, kişisel bilgileri onaydan sonraki mesajda istedi.

---

## İSTEM 14-R3 · Sohbet penceresi: KVKK metni, sohbeti temizleme, özet kartının korunması ve otomatik tekrar
**Parça:** Yapay zekâ uygulaması (site) · **Araç:** Claude Code · **Tarih:** 18.12.2026

**C — Context (Bağlam):** B2'de sitedeki REFRESH Asistan penceresi kuruldu. Sohbet tarayıcı sekmesinde (sessionStorage) tutuluyor. KVKK aydınlatma metninde asistandan ve Gemini'den söz edilmiyor. Sayfa değişince sipariş özeti kartı kayboluyor. Gemini zaman zaman 5xx ya da zaman aşımı veriyor.

**O — Objective (Amaç):** KVKK metnini asistanın gerçek veri akışıyla uyumlu hâle getirmek, kullanıcıya sohbeti silme imkânı vermek, sipariş özetini sayfa geçişlerinde korumak ve geçici Gemini hatalarını tek bir otomatik tekrarla karşılamak.

**S — Style (Biçim):**
1. kvkk.html'ye REFRESH Asistan için kısa bir paragraf: asistana yazılan mesajlar yanıt üretmek için Google Gemini'ye (yurt dışındaki bir yapay zekâ hizmeti) iletilir; ad, telefon ve e-posta yalnızca onay verildikten sonra ve yalnızca sipariş için istenir; sohbetler sunucuda saklanmaz, yalnızca onaylanan sipariş kaydedilir; sohbet sekme kapanınca silinen tarayıcı oturum hafızasında tutulur. Sade ve kısa.
2. sessionStorage kalsın. Pencereye "Sohbeti temizle" butonu eklensin; basınca sohbet ve bekleyen taslak kimliği sekmeden silinsin.
3. Özet kartı sayfa değişince kaybolmasın: bekleyen taslağın kimliği sessionStorage'da tutulsun; sayfa açılınca taslak sunucuda hâlâ geçerliyse kart geri gelsin, süresi dolmuşsa "Özetin süresi doldu, asistandan yeniden isteyebilirsin" yazsın.
4. Gemini 5xx ya da zaman aşımı verirse back-end bir kez otomatik tekrar denesin; yine olmazsa genel hata mesajını versin. Bu tekrar hız sınırı sayacına iki kez yazılmasın.
5. Değişiklikler kitapçığa ayrı bir istem olarak C·O·S·T·A·R formatında eklensin.

**T — Tone (Üslup):** Deneyimli bir yapay zekâ uygulama geliştiricisi gibi; gizlilik metni sade, kod kısa ve güvenli.

**A — Audience (Kitle):** Sitedeki müşteriler, stüdyo yöneticisi ve projeyi değerlendirecek hoca.

**R — Response (Çıktı):** Değişiklikleri yap, test et ve raporla. B3'e başlanmayacak.

Ek:
6. Güvenlik: /api/assistant/customer/pending ve /confirm taslağı kimliğiyle okuyor. Taslak kimliği rastgele ve tahmin edilemez değilse (ör. artan sayı) secrets.token_urlsafe ile üretilsin. Bir taslağı yalnızca onu oluşturan tarayıcı oturumu okuyabilsin ve onaylayabilsin; başka oturumdan gelen istek, taslak varmış gibi bilgi vermeden "bulunamadı" dönsün. Test edilsin.
7. Fiyat hatası: "Hediye için fiyatı en ucuz olan ürün" sorusuna asistan "En ucuz ürünümüz 180 TL kupa" dedi; oysa sticker seti 90 TL ve A3 poster 120 TL daha ucuz. Müşteri sistem istemi düzeltilsin: "en ucuz", "en pahalı" gibi karşılaştırmalarda bütün ürünlere baksın; bir kategoriyle sınırlıyorsa bunu açıkça söylesin (ör. "hediyelik ürünlerde en ucuzu..."); hediye sorularında sticker, poster gibi uygun ürünleri de değerlendirsin. Gerektiğinde fiyat karşılaştırmasını model değil back-end yapsın (ör. fiyata göre sıralı ürün listesi). Gerçek Gemini ile aynı soru bir kez daha denensin.
8. Penceredeki Gemini dipnotu kalsın.
9. B3'e başlanmasın.

**Kabul kriterleri:** kvkk.html asistanın veri akışını doğru anlatıyor ve "üçüncü kişilere verilmez" cümlesiyle çelişmiyor; "Sohbeti temizle" sohbeti ve taslak kimliğini siliyor; sayfa değişince geçerli özet kartı geri geliyor, süresi dolmuşsa uyarı çıkıyor; 5xx ya da zaman aşımında tam bir kez tekrar deneniyor, ikincisinde genel mesaj dönüyor; hız sayacı istek başına bir kez artıyor; başka oturum taslağı okuyamıyor ve onaylayamıyor, yanıtı "yok" durumundan ayırt edilemiyor; "en ucuz" sorusu bütün ürünlere göre doğru yanıtlanıyor.

**Sonuç notu:** Fiyat hatasının nedeni ürün listesinin modele kimlik sırasıyla verilmesiydi; liste veritabanında fiyata göre sıralanıp kategorisiyle verildi, gerçek denemede en ucuz ürün 90 TL sticker seti olarak söylendi. Taslak kimliği oturuma bağlandı, başka oturum taslağı okuyamıyor ve onaylayamıyor (aynı 404); 16 otomatik test geçti.

---

## İSTEM 14-R4 · B3: Yönetici asistanı, CRM'deki Asistan ve kampanya taslağı
**Parça:** Yapay zekâ uygulaması (CRM) · **Araç:** Claude Code · **Tarih:** 18.12.2026

**C — Context (Bağlam):** Müşteri asistanının son yanıtı fazla resmîydi ("baktığımızda", "setidir"). CRM'deki "Asistan" butonu henüz bir işe yaramıyor. Kampanyalar tablosunda durum ve metin alanı yok. CRM verisi gerçek kişi bilgisi içerebilir.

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

**R — Response (Çıktı):** Bitince raporla; B4'e başlama.

**Kabul kriterleri:** Yönetici ve pazarlama 200, üretim ve destek (ve bu rollere "rol olarak görüntüle") 403, giriş yoksa 401 alıyor; Gemini'ye giden istemde ve mesajlarda müşteri adı, telefon, e-posta ve not yok; yanıttaki sayılar özetle aynı, aykırı sayıda uyarı çıkıyor; taslak yalnızca butonla, "taslak" durumunda ve alıcı listesi olmadan kaydediliyor ve Kampanyalar ekranında görünüyor; belirli müşteri sorusunda bilgi verilmiyor.

**Sonuç notu:** Y2 denemesinde model kampanya aracını çağırmadı, metni sohbete yazdı ve olmayan bir vaat ekledi ("kahve içmeye uğra"); istem sıkılaştırıldı, yeniden denenmedi (çözüm İstem 14-R5'te). Y1'de bütün rakamlar back-end özetiyle aynıydı, Y3'te müşterinin telefonu verilmedi; 22 otomatik test geçti.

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
7. Müşteri asistanındaki "Genel olarak baktığımızda" kalıbı için yeni deneme yapılmasın.

**T — Tone (Üslup):** Deneyimli bir yapay zekâ uygulama geliştiricisi gibi; modele güvenmek yerine kuralı back-end'de uygulayan, sade kod.

**A — Audience (Kitle):** Stüdyo yöneticisi, pazarlama sorumlusu ve projeyi değerlendirecek hoca.

**R — Response (Çıktı):** B4'e başlama.

**Kabul kriterleri:** Sohbette araç yok; kampanya metni yalnızca "Kampanya metni yaz" bölümünden JSON olarak üretiliyor ve Gemini'ye yalnızca seçilen segmentin toplu değerleri, ürün listesi ve bilgi dosyası gidiyor; metin düzenlenebiliyor; yasak vaat, indirim oranı ya da kaynakta olmayan fiyat içeren metin kaydedilmiyor; taslak yalnızca butonla, alıcı listesi olmadan kaydediliyor ve Kampanyalar ekranında görünüyor; check_data mantık kontrollerinin hepsi geçiyor.

**Sonuç notu:** Kampanya metni JSON çıktılı ayrı bir "Kampanya metni yaz" bölümüne taşındı, back-end `%`, bilinmeyen vaat ve kaynakta olmayan sayıları reddediyor; şema sütunlarının `FLASK_DEBUG=1` ile kod değişince yeniden başlayan sunucunun açılışta `init_db()` çalıştırmasından geldiği doğrulandı. Gerçek denemede Soğuyan için SMS ve e-posta uydurma vaat olmadan üretildi, iki taslak Kampanyalar'da göründü; check_data 21/21, 24 otomatik test geçti.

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

**R — Response (Çıktı):** Kodu doğrudan yaz. docs/mimari.md'yi güncelle.

**Kabul kriterleri:** Uygulama .pyw ile terminal penceresi açmadan açılıyor; pencerede ve görev çubuğunda refresh simgesi görünüyor; iki sekme de çalışıyor; sipariş onayı ve kampanya taslağı butonla çalışıyor; sunucu kapalıyken anlaşılır mesaj ve "Tekrar dene" var; kısayol betiği .venv yoksa da çalışıyor; README güncel.

**Sonuç notu:** Masaüstü uygulaması (`ai-app/src/refresh_asistan.pyw`, F5 simgesi 16/32/48/256 px, kısayol betiği `ai-app/kisayol_olustur.py`) iki sekmeyle çalışıyor; iki sekmenin ayrı, yalnızca bellekte duran oturumu var, böylece yönetici girişi müşterinin bekleyen özetini silmiyor. 41 otomatik test geçti; arayüz üzerinden yapılan iki gerçek Gemini denemesi (fiyat sorusu ve "Bu hafta nasıl geçti?") doğru yanıt verdi.

---

## İSTEM 14-R7 · B4 onayı, veri yenileme ve "bu hafta" özetinin doğrulanması
**Parça:** Yapay zekâ uygulaması (CRM verisi) · **Araç:** Claude Code · **Tarih:** 19.12.2026

1. Seed'i tarih vermeden (--end kullanmadan) yeniden çalıştır; gerçek veritabanındaki deneme kayıtlarının silinmesi sorun değil. Ardından check_data.py'yi çalıştır ve sonucu raporla.
2. Yönetici asistanına giden "bu hafta" özetindeki değerleri (net satış, geçen haftaya göre değişim, tekrar eden müşteri oranı) back-end'den doğrudan hesaplayıp tablo olarak göster. Tekrar eden müşteri oranı yine %0 çıkıyorsa tanımında ya da hesabında hata var demektir; nedenini bul, düzelt, kpi-tanimlari.md'yi güncelle.
3. .gitignore'daki artık gereksiz PyInstaller satırlarını kaldır.
Test et. Gerçek Gemini denemesi yapma.

**Kabul kriterleri:** check_data mantık 21/21 PASS, gerçekçilik 4/4; "bu hafta" değerleri back-end'den doğrudan hesaplanıp tabloda gösterildi; .gitignore'da PyInstaller satırı yok; 43 otomatik test geçiyor.

**Sonuç notu:** Seed yeniden üretildi (mantık 21/21, gerçekçilik 4/4); tekrar eden müşteri oranı %4,0 çıktı, önceki %0 verinin eski bir tarihte bitmesinden kaynaklanıyordu. Yönetici özetindeki satır "geri dönen müşteri oranı" oldu (bu hafta %94,0), deneme kayıtları silindi, PyInstaller satırları .gitignore'dan kaldırıldı; 43 otomatik test geçti.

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

**R — Response (Çıktı):** Kodu doğrudan yaz. docs/mimari.md'yi gerekiyorsa güncelle.

**Kabul kriterleri:** Telifli karakter isteğinde asistan basamayacağımızı söyleyip özgün tasarım öneriyor; asistan tarih biçimi istemiyor; "yarın" gibi ifadeler doğru tarihe çevriliyor; Pazar ve geçmiş tarih anlaşılır biçimde reddediliyor; özetteki tarih okunur.

**Sonuç notu:** Telif kuralı bilgi dosyasına ve müşteri istemine eklendi, tarihleri `ai-app/src/refresh_ai/dates.py` çeviriyor; ilk gerçek denemede asistan özgün tasarım önerdi ama yanıtı istemdeki örneğe çok yakındı. İsteme örnekleri kelimesi kelimesine tekrarlamama kuralı eklendi; anime karakteri denemesinde kural korundu, yanıt örnekten farklıydı.

---

## İSTEM 23 · Marka adının ve logonun Dropix olarak yenilenmesi
**Parça:** Site, CRM, yapay zekâ uygulaması ve belgeler · **Araç:** Claude Code · **Tarih:** 23.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):**
Start-up'ın adı REFRESH'ten Dropix'e değişti. Dropix, "drop" (damla, bırakmak) ve "pixel" kelimelerinden türedi: müşteri fikrini bırakır, stüdyo onu dijital tasarıma ve baskıya dönüştürür. Eski logodaki F5 tuşunun yerini, sol yarısı mürekkep damlası, sağ yarısı piksel olan yeni bir simge alıyor. Site, CRM, asistan, masaüstü uygulaması ve belgeler hâlâ eski adı ve logoyu kullanıyor. İş modeli, ürünler, fiyatlar ve renkler aynı.

**O — Objective (Amaç):**
1. Logo: Aşağıdaki simgeyi temel alarak website/assets/brand/ altında yeni logoyu oluştur: simge ve yanında küçük harfle "dropix" yazısı. Şu sürümler olsun: açık zemin, koyu zemin (pikseller beyaz), yalnızca simge ve 32 px ve altı için daha az ve daha büyük kareli sade sürüm. Şekil ve oranlar korunur, renkler projenin mevcut turuncu ve lacivert token'larından alınır.
   ```svg
   <svg viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg"><path d="M60 10 C42 38 26 54 26 74 A34 34 0 0 0 60 108 Z" fill="#ff6b2c"/><g fill="#1b2a4e"><rect x="63" y="28" width="12" height="12"/><rect x="63" y="43" width="12" height="12"/><rect x="63" y="58" width="12" height="12"/><rect x="63" y="73" width="12" height="12"/><rect x="63" y="88" width="12" height="12"/><rect x="78" y="58" width="12" height="12"/><rect x="78" y="73" width="12" height="12"/><rect x="78" y="88" width="9" height="9"/><rect x="94" y="66" width="8" height="8"/><rect x="82" y="44" width="7" height="7"/></g></svg>
   ```
2. Logoyu site üst menüsünde, footer'da, favicon'da, CRM'de, giriş ekranında, README'de ve masaüstü uygulamasında kullan. Masaüstü simgesini (.ico) 16–256 px boyutlarında yeniden üret. Kullanılmayan eski logo ve F5 parçalarını kaldır.
3. Ad: Kullanıcının gördüğü her yerde Dropix yazsın: sayfa başlıkları ve açıklamaları, metinler, alt metinler, CRM, asistanın adı ve yanıtları, bilgi dosyası, istem dosyaları, mail konusu ve gönderen adı, masaüstü penceresi ve kısayol adı, README ve docs.
4. Eski ada bağlı söz oyunlarını (F5, yenilemek) Dropix'in anlamına göre yeniden yaz. Footer sloganı: "Fikrini bırak, aynı gün teslim al." Hero başlığı "Fikrini anlat, aynı gün üretelim." aynı kalsın.
5. Kod: Adında "refresh" geçen marka kaynaklı dosya, paket ve modülleri dropix olarak yeniden adlandır, bütün bağlantıları güncelle. "Yenileme" anlamındaki refresh fonksiyon, olay ve değişkenlerine dokunma.
6. Demo hesapların alan adı @dropix.test olsun; seed, testler ve README aynı değerleri kullansın.
7. docs/istem-kitapcigi.md'deki önceki istemler yazıldıkları adla kalsın.

**S — Style (Biçim):**
Mevcut tasarım dili, renkler, yazı tipleri ve sayfa düzeni korunur. Logo düz renkli SVG olur; gölge, geçiş ve yeni kütüphane kullanılmaz.

**T — Tone (Üslup):**
Deneyimli bir marka tasarımcısı ve full stack geliştirici gibi davran. Arayüz metinleri kısa, samimi ve Türkçe olsun.

**A — Audience (Kitle):**
Bandırma'daki öğrenciler, kulüpler ve esnaf; CRM'i kullanan stüdyo çalışanları.

**R — Response (Çıktı):**
- Yeni logo dosyaları ve kullanıldıkları yerler.
- Değişen ve yeniden adlandırılan dosyaların listesi.
- Yeniden yazılan metinler (önce/sonra).
- Eski adın kaldığı yerler ve nedeni.
- İçinde eski ad, logo ya da F5 görünen görsellerin listesi.
- check_data.py ve testlerin sonucu.

**Kabul kriterleri:** 72 otomatik test geçti; check_data.py mantık 23/23, gerçekçilik 4/4. Büyük/küçük harf duyarsız aramada eski ad yalnızca önceki istem kayıtlarında ve Chart.js'in kendi kodunda kaldı. Yeni logo ve .ico boyutları çizdirilen önizlemede görüldü; site, CRM ve masaüstü penceresi ekranda açılarak kontrol edilmedi.

**Sonuç notu:** Ad ve logo site, CRM, asistan, masaüstü uygulaması ve belgelerde Dropix oldu; lacivert pikseller koyu zeminde kaybolduğu için .ico ve favicon'a beyaz zemin eklendi. README ekran görüntüleri henüz eski adı ve logoyu gösteriyor.

---

## İSTEM 24 · Sıkça Sorulan Sorular bölümü ve marka düzeltmeleri
**Parça:** Web sitesi ve CRM · **Araç:** Claude Code · **Tarih:** 23.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):**
Dropix sitesinde ziyaretçilerin teslim, ödeme, tasarım ve iade gibi konularda en çok sorduğu soruları toplu yanıtlayan bir bölüm yok; bilgiler sayfalara ve asistanın bilgi dosyasına dağılmış durumda. Ayrıca marka yenilemesinden sonra bazı görsel pürüzler kaldı: tarayıcı sekmesinde eski simge görünebiliyor, ana sayfa hero görselinde beyaz geçiş geniş ekranda belirgin bir dikey çizgiyle bitiyor, CRM Bugün ekranındaki KPI kartları satırı doldurmuyor.

**O — Objective (Amaç):**
1. Ana sayfaya, footer'dan önce "Sıkça sorulan sorular" bölümü ekle (id="sss"). 8 soru, açılır kapanır biçimde olsun: aynı gün teslim ve 16:00 kuralı, çalışma günleri ve saatleri, tasarımı olmayan müşteri, kendi dosyasını getirme, toplu ve kulüp siparişi, telifli karakter ve logolar, iade ve hatalı baskı, sipariş verme ve teslim alma.
2. Yanıtlar yalnızca ai-app/knowledge/dropix-bilgi.md ve ürün kataloğundaki bilgilere dayansın; yeni kural, fiyat ya da vaat eklenmesin. Bilgi dosyasında karşılığı olmayan soru yerine, karşılığı olan başka bir soru seçilsin.
3. Bölümün altında "Sorunun yanıtı yok mu?" satırı ile asistanı açan bir düğme ve İletişim sayfasına bağlantı olsun. Footer'a 7 sayfada "SSS" bağlantısı eklensin.
4. Bölüm klavyeyle kullanılabilsin, JavaScript kapalıyken de açılsın, 390 ve 320 px genişlikte taşmasın.
5. Sekme simgesi: favicon bağlantılarına sürüm parametresi ekle ki tarayıcılar yeni simgeyi yüklesin.
6. Hero görseli: Beyaz geçiş her ekran genişliğinde yumuşak bitsin, dikey çizgi görünmesin. Başlık ve metnin okunabilirliği korunsun.
7. CRM Bugün ekranındaki KPI kartları satırı eşit paylaşsın; değerler kartın dışına taşmasın.
8. Site sayfa başlığında, footer'da ve README'nin ilk satırında tanım "Dropix Baskı Stüdyosu" olsun; logo "dropix" kalsın. README'nin başında bunun bir ders projesi olduğu tek cümleyle yazsın.
9. Logo yazısı, yazı tipi bulunmayan cihazlarda da çizim alanından taşmasın.
10. SSS'deki teslim saati, çalışma günleri ve iade bilgisinin bilgi dosyasıyla aynı olduğunu denetleyen bir otomatik test ekle.

**S — Style (Biçim):**
Mevcut tasarım dili, token'lar ve bileşenler kullanılır; yeni kütüphane eklenmez. Açılır kapanır yapı için yerel HTML details/summary kullanılır.

**T — Tone (Üslup):**
Deneyimli bir UX yazarı ve front-end geliştirici gibi davran. Yanıtlar 1–3 cümle, samimi ve net Türkçe olsun.

**A — Audience (Kitle):**
Bandırma'da ilk kez sipariş verecek öğrenciler, kulüpler ve esnaf.

**R — Response (Çıktı):**
- 8 soru ve yanıtın tam metni, her birinin dayandığı bilgi satırı.
- Değişen dosyalar ve her madde için bir satırlık açıklama.
- Erişilebilirlik ve genişlik kontrolünün yöntemi.
- Testlerin ve check_data.py'nin sonucu.

**Kabul kriterleri:** 79 otomatik test geçti (7'si yeni: SSS–bilgi dosyası eşleşmesi, bağlantılar, footer); check_data.py mantık 23/23, gerçekçilik 4/4. Tarayıcıda açılmadı: hero geçişi 320–2560 px arası 9 genişlikte görsel üzerinde hesaplanıp önizlendi, KPI değerlerinin karta sığdığı yazı genişliği ölçülerek, SSS'nin klavye ve 390 / 320 px uyumu kod incelemesi ve kelime genişliği hesabıyla kontrol edildi.

**Sonuç notu:** Hero'daki çizginin nedeni geçişin kendisi değil, altından görünen duvar köşesiydi; ilk düzeltme 1024 px'te ve telefonda ürünleri fazla kapattığı için beyaz alan köşenin konumuna göre hesaplandı. SSS'nin 8 yanıtı bilgi dosyasına ve ürün kataloğuna dayanıyor; bilgi dosyasında karşılığı olmayan ödeme konusu eklenmedi.

---

## İSTEM 25 · Kampanyaların yalnızca e-posta kanalına geçirilmesi ve test maili
**Parça:** CRM, veritabanı ve yapay zekâ asistanı · **Araç:** Claude Code · **Tarih:** 23.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):**
Dropix CRM'inde kampanyalar e-posta ya da SMS kanalıyla kaydedilebiliyor. Stüdyonun SMS altyapısı yok ve SMS kullanılmayacak; bu seçenek arayüzde, müşteri izinlerinde, kampanya metriklerinde ve sentetik veride gereksiz ayrımlar yaratıyor. Kampanyayı hazırlayan kişi, mailin nasıl görüneceğini gerçek bir gelen kutusunda da denetleyemiyor.

**O — Objective (Amaç):**
1. SMS'i ürünün tamamından kaldır: kampanya oluşturma ve listeleme, kanal seçimi ve sütunu, müşteri profili ve formlardaki SMS izni, asistanın kampanya metni aracı, bilgi ve istem dosyaları, KPI tanımları, ER diyagramı ve belgeler. Tek kanal e-posta olduğu için gereksiz kalan kanal seçimleri de kalksın. Telefon numarası sipariş onayı için kullanılmaya devam etsin.
2. Veritabanı şeması ve seed buna göre güncellensin. Sentetik SMS kampanyaları e-posta kampanyası olsun; açılma ve siparişe dönüş olayları diğer e-posta kampanyalarıyla aynı kurallarla üretilsin.
3. Metrikler tek tanıma insin: açılma = kampanyayı açan / gönderilen alıcı; siparişe dönüş = kampanyayı açıp kampanya döneminde sipariş veren / gönderilen alıcı. Kampanyalar ekranı, müşteri profili, docs/kpi-tanimlari.md ve check_data.py aynı tanımı kullansın.
4. Kampanya alıcıları yalnızca e-posta izni olan müşterilerden oluşsun.
5. Kampanya ayrıntısına "Kendime test maili gönder" düğmesi ekle:
   - Mail yalnızca sunucu ayarlarındaki stüdyo adresine gider. İstek alıcı adresi kabul etmez, arayüzde alıcı alanı bulunmaz.
   - Göndermeden önce konu ve metni gösteren bir onay penceresi açılır.
   - Konu "[Test]" ile başlar, gönderen adı "Dropix"tir. Mail sade HTML ve düz metin sürümü içerir; dış görsel ve izleme kodu içermez.
   - Düğmeyi yalnızca yönetici ve pazarlama rolleri kullanabilir; bu kural sunucuda da denetlenir. Arka arkaya gönderim sınırlandırılır.
   - Sonuç arayüzde açıkça gösterilir; hata olursa otomatik yeniden denenmez.
   - Test maili kampanya metriklerine yazılmaz.
6. Kampanyayı kaydetmek ya da başlatmak müşterilere mail göndermez; arayüz bunu kısa bir notla belirtsin.
7. Otomatik testler ekle: SMS kanalı reddediliyor; test maili yalnızca stüdyo adresine gidiyor; istekteki alıcı bilgisi yok sayılıyor ya da reddediliyor; yetkisiz rol gönderemiyor; kampanya kaydetmek mail göndermiyor.

**S — Style (Biçim):**
Mevcut mimari, mail servisi, tasarım dili ve bileşenler kullanılır; yeni kütüphane eklenmez.

**T — Tone (Üslup):**
Deneyimli bir CRM ürün geliştiricisi ve back-end mühendisi gibi davran. Arayüz metinleri kısa ve net Türkçe olsun.

**A — Audience (Kitle):**
CRM'de kampanya hazırlayan stüdyo yöneticisi ve pazarlama sorumlusu.

**R — Response (Çıktı):**
- SMS'in kaldırıldığı yerlerin listesi ve kalan eşleşmeler.
- Şema, seed ve metrik değişikliklerinin özeti.
- Test mailinin örnek konusu ve metni.
- Değişen dosyalar.
- Testlerin ve check_data.py'nin sonucu.

**Kabul kriterleri:** 94 otomatik test geçti (15'i yeni; mail gönderimi testlerde sahte); check_data.py mantık 23/23, gerçekçilik 4/4. SMS kanalı ve istekteki alıcı bilgisi 400 ile reddediliyor, üretim ve destek rolleri 403 alıyor, kampanya kaydetmek mail göndermiyor. İlk test maili gelen kutusuna ulaştı; Kampanyalar listesi, Yeni kampanya formu ve taslak ekranı tarayıcıda görüldü.

**Sonuç notu:** Kampanyalar tek kanala ve tek metrik tanımına indi; test mailinin her kampanyada kullanılabilmesi için "Yeni kampanya" formuna zorunlu konu ve metin alanı, sentetik kampanyalara da bilgi dosyasına dayanan metinler eklendi. İlk test maili gelen kutusuna ulaştı.

---

## İSTEM 26 · CRM'den mesaja yanıt ve asistan taslağını kampanyaya dönüştürme
**Parça:** CRM, veritabanı ve yapay zekâ asistanı · **Araç:** Claude Code · **Tarih:** 24.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):**
İletişim formundan gelen mesajlar Dropix CRM'inin Mesajlar ekranına düşüyor, ama stüdyo çalışanı mesajı buradan yanıtlayamıyor. Ayrıca asistanın hazırladığı kampanya taslağı kampanyaya dönüştürülemiyor ve asistan, seçilen hedefe uymayan ifadeler yazabiliyor (ör. "Tüm müşteriler" için "bir süredir uğramadığını fark ettik").

**O — Objective (Amaç):**
1. Mesaj ayrıntısı: Mesajlar listesindeki her mesaj kendi ayrıntı ekranında açılsın; mesajın tamamı, gönderen, durum, sorumlu ve yanıt geçmişi görünsün. "Yanıtla" düğmesi yalnızca bu ekranda bulunsun.
2. Hazır kalıplar: "Mesajını aldık", "Fiyat ve teklif", "Tasarım dosyası iste", "Sipariş hakkında arayacağız", "Baskı hatası". Metinler yalnızca bilgi dosyasına ve ürün kataloğuna dayansın. Gönderenin adı otomatik yazılsın; konu ve metin gönderilmeden önce düzenlenebilsin.
3. Gönderim:
   - Alıcı, sunucuda mesaj kaydından alınır; arayüzden ya da istekten değiştirilemez.
   - Onay penceresi alıcıyı, konuyu ve metni gösterir; mail yalnızca bu onaydan sonra gönderilir. Otomatik, zamanlanmış ya da toplu yanıt yoktur; asistan mail gönderemez.
   - Yalnızca gerçek mesajlar yanıtlanabilir. Sentetik kayıtlarda ve .test uzantılı adreslerde düğme kapalıdır, sunucu da reddeder.
   - Yalnızca yönetici ve destek rolleri gönderebilir; kural sunucuda denetlenir. Aynı onay iki kez gönderim yapmaz, arka arkaya gönderim sınırlandırılır.
   - Konu "Dropix · Yanıt" ile başlar ve mesaj numarasını içerir; mail düz metin ve sade HTML sürümü taşır, dış görsel ve izleme kodu içermez.
4. Kayıt: Her yanıtın metni, gönderen rolü, tarihi ve sonucu (gönderildi / gönderilemedi) saklansın. Başarılı yanıttan sonra mesajda "Yanıtlandı" etiketi görünsün, durumu "Açık" ise "İşlemde" olsun. Hata olursa etiket ve durum değişmesin, otomatik yeniden denenmesin.
5. Kampanya taslağı: Asistan taslağının ayrıntısına "Kampanyaya dönüştür" düğmesi ekle. Düğme, Yeni kampanya formunu taslağın adı, hedefi, konusu ve metniyle dolu açsın; kampanya ancak form kaydedilince oluşsun ve müşterilere mail gitmesin.
6. Kampanya metni kuralları: Metin seçilen segmentin tanımına uysun; "uzun süredir uğramadın" gibi ifadeler yalnızca son siparişi eski olan segmentlerde kullanılsın. Çalışma günleri "Pazartesi–Cumartesi" biçiminde yazılsın.
7. Otomatik testler: alıcının istekle değiştirilememesi, sentetik ve .test adreslerin reddi, rol yetkisi, çift gönderimin engellenmesi, hata durumunda kayıt, onaysız gönderim olmaması ve taslağın forma doğru aktarılması.

**S — Style (Biçim):**
Mevcut mimari, mail servisi, tasarım dili ve bileşenler kullanılır; yeni kütüphane eklenmez. Ekranlar 390 px genişlikte de kullanılabilir olur.

**T — Tone (Üslup):**
Deneyimli bir CRM ürün geliştiricisi ve müşteri iletişimi uzmanı gibi davran. Kalıplar kısa, samimi ve net Türkçe olsun.

**A — Audience (Kitle):**
Müşteri mesajlarını yanıtlayan stüdyo yöneticisi ve destek sorumlusu; kampanya hazırlayan pazarlama sorumlusu.

**R — Response (Çıktı):**
- Beş kalıbın tam metni ve dayandığı bilgi satırları.
- Yanıt gönderme akışının ve veri modelinin özeti.
- Örnek yanıt maili (konu ve metin).
- Değişen dosyalar.
- Testlerin ve check_data.py'nin sonucu.

**Kabul kriterleri:** 115 otomatik test geçti (21'i yeni; mail gönderimi ve Gemini testlerde sahte); check_data.py mantık 23/23, gerçekçilik 4/4. İstekteki alıcı bilgisi 400, kullanılmış ya da süresi dolmuş onay 409, yetkisiz rol 403 alıyor; hatalı gönderim kaydediliyor ve mesajın durumu değişmiyor. İlk gerçek yanıt gelen kutusuna ulaştı; Mesajlar ekranı 390 px genişlikte ve taslak ekranı tarayıcıda görüldü.

**Sonuç notu:** Stüdyo çalışanı gerçek mesajları CRM'den onaylı ve kayıtlı biçimde yanıtlayabiliyor, asistan taslağı aynı kayıt üzerinden kampanyaya dönüşüyor. Hedefe uymayan ifadenin nedeni istem dosyasındaki örnek ve her segment için gönderilen ortalama gün bilgisiydi; ikisi de yalnızca son siparişi eski olan segmentlerle sınırlandı.

---

## İSTEM 27 · Asistanda tasarım özeti ve temsili önizleme
**Parça:** Yapay zekâ asistanı, web sitesi, CRM ve veritabanı · **Araç:** Claude Code · **Tarih:** 24.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):**
Dropix Asistan ürün sorularını yanıtlıyor ve sipariş taslağı hazırlıyor, ama müşteri aklındaki tasarımı anlatınca bunu görerek netleştiremiyor. Stüdyoya da yapılandırılmış bir tasarım bilgisi ulaşmıyor. Dropix'in vaadi "Fikrini anlat, aynı gün üretelim" olduğu için bu adım asistanın içinde yer almalı.

**O — Objective (Amaç):**
1. Site asistanına "Tasarımını anlat" akışı ekle. Müşteri fikrini yazar; dil modeli bunu şu alanlara ayırır: ürün, ürün rengi, baskı yazısı, yazı rengi, simge, konum, stil ve stüdyoya not. Eksik önemli bilgi varsa asistan en fazla iki kısa soru sorar.
2. Model yalnızca bu yapılandırılmış alanları üretir; görsel, HTML ya da SVG üretmez. Ürünler katalogdan, renk, simge, konum ve stil sabit listelerden seçilir; sunucu bütün alanları doğrular.
3. Temsili önizleme: Tişört, hoodie, kupa, poster, kanvas ve sticker için projeye özgü sade SVG şablonları çiz. Önizleme, doğrulanmış alanlardan kodla oluşturulsun; yazı güvenli biçimde yerleştirilsin ve ürünün dışına taşmasın.
4. Simgeler özgün ve genel olsun (ör. yıldız, kalp, dalga, çiçek, şimşek, dağ, kahve). Şablonla çizilemeyen istekler uydurulmadan stüdyo notuna yazılsın ve müşteriye söylensin. Bilinen karakter, marka logosu ve takım arması isteklerinde mevcut telif kuralı uygulansın.
5. Müşteri önizlemenin yanındaki alanlardan yazıyı, renkleri, simgeyi ve konumu değiştirebilsin; önizleme yapay zekâya yeniden sorulmadan anında güncellensin.
6. Önizlemede "Temsilidir; son tasarım stüdyoda hazırlanır, renk seçenekleri stüdyoda netleşir." notu görünsün. Fiyat katalogdan gelsin; teslim süresi vaat edilmesin.
7. "Stüdyoya gönder" düğmesine basılınca KVKK onayı ve iletişim bilgileri ayrı bir formda alınsın; bu bilgiler dil modeline gönderilmesin. Talep, müşterinin son onayından sonra CRM'de "Tasarım talebi" kategorisinde mesaj olarak oluşsun. Model kendi başına kayıt oluşturamasın.
8. CRM mesaj ayrıntısında tasarım özeti ve aynı önizleme görünsün; mevcut "Yanıtla" özelliği bu taleplerde de çalışsın, "Tasarım talebini aldık" kalıbı eklensin. Stüdyo bildirim mailinde özet düz metin olarak yer alsın.
9. Masaüstü asistanı aynı isteklerde tasarım özetini metin olarak göstersin ve önizleme için siteye yönlendirsin.
10. Otomatik testler: geçersiz alanların reddi, HTML ve SVG enjeksiyonunun engellenmesi, uzun yazının sığması, telif kuralı, onaysız kayıt oluşmaması, iletişim bilgisinin modele gitmemesi, başka oturumun taslağa erişememesi ve talebin CRM'de görünmesi.

**S — Style (Biçim):**
Mevcut asistan mimarisi, tasarım dili ve güvenlik kuralları kullanılır; yeni kütüphane ve görsel üretim servisi eklenmez. Önizleme 390 ve 320 px genişlikte ve klavyeyle kullanılabilir olur.

**T — Tone (Üslup):**
Deneyimli bir ürün tasarımcısı ve yapay zekâ mühendisi gibi davran. Asistan kısa, samimi ve net Türkçe konuşsun.

**A — Audience (Kitle):**
Hazır tasarımı olmayan öğrenciler, kulüpler ve esnaf; talebi CRM'den takip eden stüdyo çalışanları.

**R — Response (Çıktı):**
- Akışın ve veri modelinin özeti, modelin çıktı şeması.
- Şablon, renk, simge, konum ve stil listeleri.
- Üç örnek istek ve bunlardan çıkan alanlar (biri çizilemeyen istek, biri telifli istek).
- Değişen dosyalar.
- Testlerin ve check_data.py'nin sonucu.

**Kabul kriterleri:** 142 otomatik test geçti (27'si yeni; Gemini ve mail testlerde sahte); check_data.py mantık 23/23, gerçekçilik 4/4. Geçersiz ya da fazladan alan 400, başka oturumun ve kullanılmış taslağın isteği 404, ikinci özgün tasarım denemesi 409 alıyor; 40 karakterlik yazılar bütün şablon, konum ve stillerde tahmini genişlikle baskı alanına sığıyor. Şablonlar, düzenleme alanları, telifli isteğin tanınması ve talebin CRM'e düşmesi tarayıcıda gerçek Gemini ile görüldü; özgün tasarım adımı İstem 27-R1'de düzeltildi.

**Sonuç notu:** Müşteri fikrini yazıp temsili önizlemede düzenleyebiliyor ve onayıyla talep, özeti ve aynı önizlemesiyle CRM'e düşüyor. Telifli istekte önizleme açılmıyor, müşteriye özgün bir tasarım ya da stüdyoda tasarım seansı seçenekleri sunuluyor.

---

## İSTEM 27-R1 · Telifli istekte özgün tasarım adımının düzeltilmesi
**Parça:** Yapay zekâ asistanı ve web sitesi · **Araç:** Claude Code · **Tarih:** 24.12.2026
**Kullanılan skill:** —

**C — Context (Bağlam):**
"Tasarımını anlat" bölümünde telifli bir istek doğru tanınıyor ve iki seçenek sunuluyor. Ancak üstünde ünlü bir çizgi film karakteri istenen siyah hoodie denemesinde "Özgün bir tasarım yap" seçilince önizleme açılmıyor, "Bu fikri özgün bir tasarıma çeviremedim" yanıtı geliyor. Ayrıca asistanın yanıtı müşterinin mesajının üstünde görünüyor.

**O — Objective (Amaç):**
1. Kök nedeni bul ve düzelt. Özgün tasarım adımında modele giden fikir, ilk adımda telifli olarak işaretlenen ifadelerden arındırılsın; ürün, renk, tema ve duygu bilgisi korunsun.
2. Bu adımda telif denetimi müşterinin ilk cümlesine değil, üretilen alanlara uygulansın: yazı, stüdyo notu ve çizilemeyen istekler işaretlenen ifadeleri ya da bilinen karakter, marka ve takım adlarını içermesin.
3. Model yine de uygun bir sonuç vermezse müşteri boş dönmesin: ilk istekten güvenle alınabilen ürün ve ürün rengiyle, yazısız ve simgesiz bir başlangıç önizlemesi açılsın; "Yazıyı ve simgeyi buradan seçebilirsin." notu ve tasarım seansı düğmesi görünsün. Ek model isteği yapılmasın.
4. Önizlemenin üstünde bunun özgün bir tasarım önerisi olduğu kısaca yazsın; karakter adı tekrar edilmesin ve "benzeri" denmesin.
5. Mesaj sırası düzelsin: önce müşterinin fikri, altında asistanın yanıtı ve seçenekler.
6. Testler: işaretlenen ifadenin ikinci isteğe gitmemesi, sonuçta telifli ifade bulunursa reddi, başarısız sonuçta başlangıç önizlemesinin açılması, ek istek sayısının bir ile sınırlı kalması, mesaj sırası.

**S — Style (Biçim):**
Mevcut asistan mimarisi ve tasarım dili korunur; yeni kütüphane eklenmez.

**T — Tone (Üslup):**
Deneyimli bir yapay zekâ mühendisi gibi davran. Arayüz metinleri kısa, samimi ve net Türkçe olsun.

**A — Audience (Kitle):**
Bilinen bir karakter ya da logo isteyen, ama özgün bir tasarıma da açık müşteriler.

**R — Response (Çıktı):**
- Kök neden (dosya ve satır) ve yapılan düzeltme.
- Aynı türde bir istek için ikinci adımda modele giden metin ve beklenen alanlar.
- Değişen dosyalar.
- Testlerin ve check_data.py'nin sonucu.

**Kabul kriterleri:** 147 otomatik test geçti (6'sı yeni; Gemini testlerde sahte); check_data.py mantık 23/23, gerçekçilik 4/4. İşaretlenen ad ikinci isteğe gitmiyor, üretilen alanlarda bulunursa sonuç reddediliyor ve ek istek yapılmadan başlangıç önizlemesi açılıyor; müşterinin fikri yanıtın üstünde görünüyor. Aynı istek tarayıcıda gerçek Gemini ile denendi; siyah hoodie ve genel bir simgeyle özgün öneri açıldı, mesaj sırası doğru.

**Sonuç notu:** Özgün tasarım adımı, fikri karakter adıyla birlikte yeniden gönderdiği ve denetimi müşterinin isteğine uyguladığı için sonuç reddediliyordu. Artık adlar çıkarılarak gönderiliyor, yalnızca üretilen alanlar denetleniyor ve müşteri her durumda düzenleyebileceği bir önizleme görüyor.
