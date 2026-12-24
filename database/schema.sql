-- Dropix · Ortak veritabanı şeması (SQLite)
-- Web sitesi, CRM ve yapay zekâ asistanı bu şemayı paylaşır.
-- Her açılışta güvenle yeniden uygulanabilir (IF NOT EXISTS / INSERT OR IGNORE).
-- Kurallar: tarihler ISO 8601 metin ("YYYY-MM-DD" ya da "YYYY-MM-DD HH:MM:SS"),
-- para tutarları kuruş cinsinden tamsayı, KPI'lar saklanmaz (sorguyla hesaplanır).

PRAGMA foreign_keys = ON;

-- Müşteriler: siteden gelen gerçek kişiler (is_synthetic = 0) ve sentetik kayıtlar (1)
CREATE TABLE IF NOT EXISTS customers (
    customer_id          INTEGER PRIMARY KEY,
    created_at           TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    customer_type        TEXT    NOT NULL DEFAULT 'bireysel'
                         CHECK (customer_type IN ('ogrenci', 'kulup', 'esnaf', 'bireysel')),  -- bireysel = ekranda "Diğer"
    acquisition_channel  TEXT    NOT NULL DEFAULT 'web'
                         CHECK (acquisition_channel IN ('instagram', 'kampus', 'tavsiye', 'web', 'magaza')),
    display_name         TEXT    NOT NULL,
    email                TEXT,
    phone                TEXT,
    status               TEXT    NOT NULL DEFAULT 'aktif'
                         CHECK (status IN ('aktif', 'pasif')),
    is_synthetic         INTEGER NOT NULL DEFAULT 0 CHECK (is_synthetic IN (0, 1))
);
-- Aynı e-postayla gelen kişi aynı müşteriye bağlanır (e-posta küçük harfle saklanır)
CREATE UNIQUE INDEX IF NOT EXISTS ux_customers_email ON customers(email) WHERE email IS NOT NULL;

-- Ürün ve hizmet kataloğu
CREATE TABLE IF NOT EXISTS products (
    product_id           INTEGER PRIMARY KEY,
    product_name         TEXT    NOT NULL UNIQUE,
    category             TEXT    NOT NULL
                         CHECK (category IN ('tekstil', 'hediyelik', 'kagit_baski', 'hizmet')),
    current_price_kurus  INTEGER NOT NULL CHECK (current_price_kurus > 0),
    min_quantity         INTEGER NOT NULL DEFAULT 1 CHECK (min_quantity >= 1),
    active               INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1))
);

-- Siparişler (tasarım randevusu da sipariş olarak açılır); toplam tutar kalemlerden hesaplanır
CREATE TABLE IF NOT EXISTS orders (
    order_id             INTEGER PRIMARY KEY,
    customer_id          INTEGER NOT NULL REFERENCES customers(customer_id),
    order_date           TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    due_date             TEXT,
    appointment_time     TEXT,
    order_status         TEXT    NOT NULL DEFAULT 'beklemede'
                         CHECK (order_status IN ('beklemede', 'onaylandi', 'hazir', 'teslim_edildi', 'iptal')),
    sales_channel        TEXT    NOT NULL DEFAULT 'web_form'
                         CHECK (sales_channel IN ('web_form', 'magaza', 'asistan', 'telefon')),
    design_note          TEXT,
    delivered_at         TEXT,               -- teslim anı; yalnızca teslim_edildi siparişte dolu
    is_synthetic         INTEGER NOT NULL DEFAULT 0 CHECK (is_synthetic IN (0, 1)),
    CHECK (due_date IS NULL OR due_date >= substr(order_date, 1, 10)),
    CHECK ((order_status = 'teslim_edildi') = (delivered_at IS NOT NULL)),
    CHECK (delivered_at IS NULL OR delivered_at >= order_date)
);
CREATE INDEX IF NOT EXISTS ix_orders_customer ON orders(customer_id);
CREATE INDEX IF NOT EXISTS ix_orders_date     ON orders(order_date);
CREATE INDEX IF NOT EXISTS ix_orders_status   ON orders(order_status);

-- Sipariş kalemleri: satış anındaki fiyat saklanır; ücretsiz yeniden basım gelir üretmez
CREATE TABLE IF NOT EXISTS order_items (
    order_item_id             INTEGER PRIMARY KEY,
    order_id                  INTEGER NOT NULL REFERENCES orders(order_id),
    product_id                INTEGER NOT NULL REFERENCES products(product_id),
    quantity                  INTEGER NOT NULL CHECK (quantity >= 1),
    unit_price_at_sale_kurus  INTEGER NOT NULL CHECK (unit_price_at_sale_kurus >= 0),
    discount_kurus            INTEGER NOT NULL DEFAULT 0
                              CHECK (discount_kurus >= 0 AND discount_kurus <= quantity * unit_price_at_sale_kurus),
    is_free_reprint           INTEGER NOT NULL DEFAULT 0 CHECK (is_free_reprint IN (0, 1))
);
CREATE INDEX IF NOT EXISTS ix_order_items_order ON order_items(order_id);

-- Müşteriyle kayıtlı temaslar (telefon, mağaza ziyareti, CRM notu)
CREATE TABLE IF NOT EXISTS interactions (
    interaction_id       INTEGER PRIMARY KEY,
    customer_id          INTEGER NOT NULL REFERENCES customers(customer_id),
    interaction_date     TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    channel              TEXT    NOT NULL
                         CHECK (channel IN ('telefon', 'magaza', 'eposta', 'instagram', 'crm_notu')),
    interaction_type     TEXT    NOT NULL
                         CHECK (interaction_type IN ('bilgi', 'takip', 'not', 'sikayet')),
    notes                TEXT
);
CREATE INDEX IF NOT EXISTS ix_interactions_customer ON interactions(customer_id);

-- Destek talepleri: "Bize Ulaşın" mesajları, sorular, şikâyetler, baskı hataları
CREATE TABLE IF NOT EXISTS tickets (
    ticket_id            INTEGER PRIMARY KEY,
    customer_id          INTEGER REFERENCES customers(customer_id),
    related_order_id     INTEGER REFERENCES orders(order_id),
    source               TEXT    NOT NULL
                         CHECK (source IN ('iletisim_formu', 'magaza', 'asistan')),
    sender_name          TEXT,
    sender_email         TEXT,
    subject              TEXT    NOT NULL,
    message              TEXT    NOT NULL,
    category             TEXT    NOT NULL DEFAULT 'soru'
                         CHECK (category IN ('soru', 'sikayet', 'baski_hatasi', 'teklif')),
    priority             TEXT    NOT NULL DEFAULT 'normal'
                         CHECK (priority IN ('dusuk', 'normal', 'yuksek')),
    status               TEXT    NOT NULL DEFAULT 'acik'
                         CHECK (status IN ('acik', 'islemde', 'cozuldu')),
    assigned_to          TEXT,
    created_at           TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    resolved_at          TEXT,
    is_synthetic         INTEGER NOT NULL DEFAULT 0 CHECK (is_synthetic IN (0, 1)),
    CHECK (resolved_at IS NULL OR resolved_at >= created_at)
);
CREATE INDEX IF NOT EXISTS ix_tickets_status   ON tickets(status);
CREATE INDEX IF NOT EXISTS ix_tickets_customer ON tickets(customer_id);

-- CRM'den mesajlara e-postayla verilen yanıtlar (yalnızca gerçek mesajlar); alıcı adresi mesajın kendi kaydındadır
CREATE TABLE IF NOT EXISTS ticket_replies (
    reply_id             INTEGER PRIMARY KEY,
    ticket_id            INTEGER NOT NULL REFERENCES tickets(ticket_id),
    subject              TEXT    NOT NULL,
    body                 TEXT    NOT NULL,
    sender_role          TEXT    NOT NULL CHECK (sender_role IN ('yonetici', 'destek')),
    created_at           TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    result               TEXT    NOT NULL DEFAULT 'gonderiliyor'   -- sunucu gönderim sırasında kapanırsa böyle kalır
                         CHECK (result IN ('gonderiliyor', 'gonderildi', 'gonderilemedi'))
);
CREATE INDEX IF NOT EXISTS ix_ticket_replies_ticket ON ticket_replies(ticket_id);

-- Asistandan gönderilen tasarım talepleri: mesajın doğrulanmış tasarım alanları (listeler: backend/services/design.py).
-- Burada kaydı olan mesaj CRM'de "Tasarım talebi" kategorisinde görünür.
CREATE TABLE IF NOT EXISTS design_requests (
    ticket_id            INTEGER PRIMARY KEY REFERENCES tickets(ticket_id),
    product_id           INTEGER NOT NULL REFERENCES products(product_id),
    product_color        TEXT    NOT NULL,
    print_text           TEXT    NOT NULL DEFAULT '' CHECK (length(print_text) <= 40),
    text_color           TEXT    NOT NULL,
    symbol               TEXT    NOT NULL,
    symbol_color         TEXT    NOT NULL,
    position             TEXT    NOT NULL,
    style                TEXT    NOT NULL,
    note                 TEXT    NOT NULL DEFAULT '' CHECK (length(note) <= 500)
);

-- Pazarlama kampanyaları (bir segmente yönelik; tek kanal e-posta)
CREATE TABLE IF NOT EXISTS campaigns (
    campaign_id          INTEGER PRIMARY KEY,
    campaign_name        TEXT    NOT NULL,
    target_segment       TEXT    NOT NULL,
    start_date           TEXT    NOT NULL,
    end_date             TEXT    NOT NULL,
    budget_kurus         INTEGER NOT NULL DEFAULT 0 CHECK (budget_kurus >= 0),
    is_synthetic         INTEGER NOT NULL DEFAULT 0 CHECK (is_synthetic IN (0, 1)),
    status               TEXT    NOT NULL DEFAULT 'aktif' CHECK (status IN ('taslak', 'aktif')),  -- taslak: alıcı listesi yok
    email_subject        TEXT,               -- kampanya mailinin konusu ve metni
    email_text           TEXT,
    CHECK (end_date >= start_date)
);

-- Kampanya olayları: hangi müşteriye gönderildi, açıldı mı, siparişe döndü mü
CREATE TABLE IF NOT EXISTS campaign_events (
    event_id             INTEGER PRIMARY KEY,
    campaign_id          INTEGER NOT NULL REFERENCES campaigns(campaign_id),
    customer_id          INTEGER NOT NULL REFERENCES customers(customer_id),
    event_date           TEXT    NOT NULL,
    event_type           TEXT    NOT NULL
                         CHECK (event_type IN ('gonderildi', 'acildi', 'siparise_dondu'))
);
CREATE INDEX IF NOT EXISTS ix_campaign_events_campaign ON campaign_events(campaign_id);

-- E-posta izinleri (KVKK): her müşteri için tek kayıt
CREATE TABLE IF NOT EXISTS consents (
    consent_id           INTEGER PRIMARY KEY,
    customer_id          INTEGER NOT NULL UNIQUE REFERENCES customers(customer_id),
    permission_status    TEXT    NOT NULL CHECK (permission_status IN ('verildi', 'geri_alindi')),
    source               TEXT    NOT NULL DEFAULT 'web'
                         CHECK (source IN ('web', 'magaza', 'asistan')),
    updated_at           TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);

-- CRM yönetici hesapları (şifre yalnızca hash olarak saklanır)
CREATE TABLE IF NOT EXISTS admin_users (
    admin_id             INTEGER PRIMARY KEY,
    email                TEXT    NOT NULL UNIQUE,
    password_hash        TEXT    NOT NULL,
    role                 TEXT    NOT NULL DEFAULT 'yonetici',
    created_at           TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);

-- Ürün kataloğu (fiyatlar kuruş cinsinden)
INSERT OR IGNORE INTO products (product_id, product_name, category, current_price_kurus, min_quantity) VALUES
    (1,  'Tişört baskı',                      'tekstil',     35000, 1),
    (2,  'Hoodie baskı',                      'tekstil',     65000, 1),
    (3,  'Kulüp toplu tişört (adet)',         'tekstil',     28000, 10),
    (4,  'Kupa',                              'hediyelik',   18000, 1),
    (5,  'Kanvas tablo 30x40',                'hediyelik',   45000, 1),
    (6,  'Poster A3',                         'kagit_baski', 12000, 1),
    (7,  'Poster A2',                         'kagit_baski', 20000, 1),
    (8,  'Sticker seti (20 adet)',            'kagit_baski',  9000, 1),
    (9,  'Fotoğraf restorasyonu + baskı',     'hizmet',      25000, 1),
    (10, 'Yapay zekâ tasarım seansı (30 dk)', 'hizmet',      15000, 1);
