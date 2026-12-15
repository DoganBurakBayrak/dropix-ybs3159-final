# REFRESH · YBS3159 Final Projesi

Bandırma'da yapay zekâ destekli tasarım ve aynı gün baskı stüdyosu için web sitesi, CRM ve yapay zekâ asistanı.

> Proje geliştirme aşamasında; bu README parçalar tamamlandıkça güncellenecek.

## Kurulum ve çalıştırma

1. Python 3 kurulu olmalı.
2. Proje klasöründe sanal ortam oluşturun ve etkinleştirin:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   ```
3. Bağımlılıkları kurun:
   ```
   pip install -r requirements.txt
   ```
4. `.env.example` dosyasını `.env` adıyla kopyalayın ve değerleri doldurun.
5. Sentetik CRM verisini üretin (sabit seed; siteden gelen gerçek kayıtlara dokunmaz):
   ```
   python database/seed/seed.py
   ```
   Bitiş tarihini kaydırmak için: `python database/seed/seed.py --end 2026-12-19`

   Veri kalitesini denetlemek için (18 kontrol, PASS / FAIL):
   ```
   python database/check_data.py
   ```
6. Sunucuyu başlatın:
   ```
   python app.py
   ```
7. Tarayıcıda açın: site `http://localhost:5000`, CRM `http://localhost:5000/admin`.
