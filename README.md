# REFRESH · YBS3159 Final Projesi

Bandırma'da yapay zekâ destekli tasarım ve aynı gün baskı stüdyosu için web sitesi, CRM ve yapay zekâ asistanı.

> Proje geliştirme aşamasında; bu README parçalar tamamlandıkça güncellenecek.

## Kurulum ve çalıştırma

1. `.env.example` dosyasını kopyalayıp `.env` yapın; `SECRET_KEY` satırına rastgele uzun bir metin yazın.
   Gmail ve Gemini alanları boş kalabilir; o özellikler atlanır, site ve CRM yine çalışır.
2. Python 3 kurulu olmalı. Proje klasöründe sanal ortam oluşturun ve etkinleştirin:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   ```
3. Bağımlılıkları kurun:
   ```
   pip install -r requirements.txt
   ```
4. Sentetik CRM verisini üretin (sabit seed; siteden gelen gerçek kayıtlara dokunmaz):
   ```
   python database/seed/seed.py
   ```
   Bitiş tarihini kaydırmak için: `python database/seed/seed.py --end 2026-12-19`

   Bu adım CRM demo yönetici hesabını da oluşturur.

   Veri kalitesini denetlemek için (19 kontrol, PASS / FAIL):
   ```
   python database/check_data.py
   ```
5. Sunucuyu başlatın:
   ```
   python app.py
   ```
6. Tarayıcıda açın: site `http://localhost:5000`, CRM `http://localhost:5000/admin`.

## CRM demo hesabı

Yalnızca demo hesap; gerçek bir şifre değildir, seed betiği oluşturur.

- E-posta: `demo@refresh.test`
- Şifre: `demo1234`
