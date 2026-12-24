# Dropix · Varlık-İlişki (ER) Diyagramı

Kaynak şema: [`schema.sql`](schema.sql). Web sitesi, CRM ve yapay zekâ asistanı bu tek veritabanını kullanır.

```mermaid
erDiagram
    customers ||--o{ orders : "verir"
    orders ||--|{ order_items : "içerir"
    products ||--o{ order_items : "satılır"
    customers ||--o{ interactions : "temas"
    customers |o--o{ tickets : "açar"
    orders |o--o{ tickets : "ilgili"
    tickets ||--o{ ticket_replies : "yanıtlanır"
    tickets ||--o| design_requests : "tasarımı"
    products ||--o{ design_requests : "tasarlanır"
    campaigns ||--o{ campaign_events : "üretir"
    customers ||--o{ campaign_events : "hedeflenir"
    customers ||--o{ consents : "izin verir"

    customers {
        int customer_id PK
        text created_at
        text customer_type
        text acquisition_channel
        text display_name
        text email "benzersiz, boş olabilir"
        text phone
        text status
        int is_synthetic
    }
    products {
        int product_id PK
        text product_name
        text category
        int current_price_kurus
        int min_quantity
        int active
    }
    orders {
        int order_id PK
        int customer_id FK
        text order_date
        text due_date
        text appointment_time
        text order_status
        text sales_channel
        text design_note
        int is_synthetic
    }
    order_items {
        int order_item_id PK
        int order_id FK
        int product_id FK
        int quantity
        int unit_price_at_sale_kurus
        int discount_kurus
        int is_free_reprint
    }
    interactions {
        int interaction_id PK
        int customer_id FK
        text interaction_date
        text channel
        text interaction_type
        text notes
    }
    tickets {
        int ticket_id PK
        int customer_id FK "boş olabilir"
        int related_order_id FK "boş olabilir"
        text source
        text subject
        text message
        text category
        text priority
        text status
        text assigned_to
        text created_at
        text resolved_at
        int is_synthetic
    }
    ticket_replies {
        int reply_id PK
        int ticket_id FK
        text subject
        text body
        text sender_role
        text created_at
        text result
    }
    design_requests {
        int ticket_id PK, FK
        int product_id FK
        text product_color
        text print_text
        text text_color
        text symbol
        text symbol_color
        text position
        text style
        text note
    }
    campaigns {
        int campaign_id PK
        text campaign_name
        text target_segment
        text start_date
        text end_date
        int budget_kurus
        text status
        text email_subject
        text email_text
    }
    campaign_events {
        int event_id PK
        int campaign_id FK
        int customer_id FK
        text event_date
        text event_type
    }
    consents {
        int consent_id PK
        int customer_id FK
        text permission_status
        text source
        text updated_at
    }
    admin_users {
        int admin_id PK
        text email
        text password_hash
        text role
        text created_at
    }
```

## Kısa açıklama

- Bir müşterinin çok siparişi, bir siparişin çok kalemi olabilir. Sipariş tutarı kalemlerden hesaplanır, tabloda saklanmaz.
- "Bize Ulaşın" mesajları `tickets` tablosuna `source = iletisim_formu` olarak düşer. Mesajı gönderen kişi henüz müşteri değilse `customer_id` boş kalır.
- `design_requests`, asistandan gönderilen tasarım talebinin alanlarını tutar; ad ve e-posta `tickets` kaydındadır. Bu kaydı olan mesaj CRM'de "Tasarım talebi" kategorisinde görünür.
- `ticket_replies`, CRM'den e-postayla verilen yanıtları tutar; alıcı adresi burada tekrarlanmaz. "Yanıtlandı" etiketi saklanmaz, başarılı yanıt kaydından hesaplanır.
- Gerçek kayıtlar (`is_synthetic = 0`) ile sentetik kayıtlar (`is_synthetic = 1`) aynı tablolarda durur ve bu alanla ayrılır.
- `admin_users` diğer tablolardan bağımsızdır; yalnızca CRM girişi için kullanılır.
