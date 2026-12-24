"""Mesaj yanıtı için hazır kalıplar. Metinler yalnızca bilgi dosyasına (ai-app/knowledge/dropix-bilgi.md)
ve ürün kataloğuna (products) dayanır; konu ve metin gönderilmeden önce düzenlenebilir."""

SIGNATURE = "Dropix Baskı Stüdyosu"
HOURS = "Pazartesi–Cumartesi 10:00–20:00 açığız"

# anahtar: (ad ve konu, metin, yalnızca ekranda görünen not)
TEMPLATES = {
    "tasarim": ("Tasarım talebini aldık", f"""Tasarım talebini aldık, teşekkürler. Önizleme temsilidir; son tasarımı stüdyoda birlikte hazırlarız, renk seçenekleri de stüdyoda netleşir.

{HOURS}, Pazar kapalıyız.""", ""),
    "alindi": ("Mesajını aldık", f"""Mesajını aldık, teşekkürler. İnceleyip sana dönüş yapacağız.

{HOURS}, Pazar kapalıyız.""", ""),
    "fiyat": ("Fiyat ve teklif", """Fiyatlarımız şöyle:

{prices}

Kulüp toplu tişörtü en az 10 adetle verilir. Kesin fiyatı ve teslim saatini siparişini onaylarken telefonda netleştiririz.""",
              "İlgisiz ürünleri göndermeden önce silebilirsin."),
    "dosya": ("Tasarım dosyası iste", """Baskı için tasarım dosyan varsa stüdyoya gelirken PNG, JPG ya da PDF olarak getirebilirsin. Baskının net çıkması için yüksek çözünürlüklü olması iyi olur.

Dosyan yoksa sorun değil; fikrini anlatman yeterli, stüdyoda birlikte tasarlarız. Tasarım seansının fiyatı Ürünler sayfamızda.""", ""),
    "arama": ("Sipariş hakkında arayacağız", """Siparişinle ilgili seni telefonla arayacağız. Kesin fiyatı ve teslim saatini bu görüşmede netleştiririz.""",
              "İletişim formu telefon numarası istemez; bu kalıbı yalnızca siparişi olan kişilere gönder."),
    "baski_hatasi": ("Baskı hatası", f"""Baskıdaki sorun için üzgünüz. Hata bizden kaynaklıysa ürünü ücretsiz yeniden basarız; yasal hakların da saklıdır.

Ürünü birlikte inceleyebilmemiz için stüdyoya getirebilirsin. {HOURS}.""", ""),
}


def price_lines(conn):
    """Aktif ürünler ve güncel fiyatlar. Katalogda ayrı birim alanı yok; birim, ürün adında yazdığı gibi kalır."""
    rows = conn.execute("""SELECT product_name, current_price_kurus FROM products
                            WHERE active = 1 ORDER BY product_id""").fetchall()
    return "\n".join(f"- {r['product_name']}: {_tl(r['current_price_kurus'])}" for r in rows)


def _tl(kurus):
    lira, rest = divmod(kurus, 100)
    return f"{lira:,}".replace(",", ".") + (f",{rest:02d}" if rest else "") + " TL"


def render(conn, name, design_request=False):
    """Kalıplar, gönderenin adı ve güncel fiyatlarla doldurulmuş olarak. "tasarim" yalnızca tasarım taleplerinde."""
    name = " ".join((name or "").split())
    hello, prices = f"Merhaba {name}," if name else "Merhaba,", price_lines(conn)
    return [{"key": key, "label": label, "subject": label, "hint": hint,
             "body": f"{hello}\n\n{text.replace('{prices}', prices)}\n\n{SIGNATURE}"}
            for key, (label, text, hint) in TEMPLATES.items() if design_request or key != "tasarim"]
