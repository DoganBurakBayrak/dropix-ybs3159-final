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
5. Sunucuyu başlatın:
   ```
   python app.py
   ```
6. Tarayıcıda açın: site `http://localhost:5000`, CRM `http://localhost:5000/admin`.
