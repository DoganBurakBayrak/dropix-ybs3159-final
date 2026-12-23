"""dropix.ico üretici: damla ve piksel simgesini (icon.svg, favicon.svg) yalnızca standart kütüphaneyle çizer.

Renkler website/css/tokens.css'ten. Zemin beyaz ve yuvarlatılmış: lacivert kareler koyu görev çubuğunda da görünür.
32 px ve altında sade sürüm (az ve büyük kare) kullanılır. 256 px PNG, diğer boyutlar BMP olarak saklanır.
Çalıştırma: python ai-app/assets/make_icon.py
"""
import struct
import sys
import zlib
from functools import lru_cache
from pathlib import Path

for _s in (sys.stdout, sys.stderr): _s.reconfigure(encoding="utf-8", errors="replace") if hasattr(_s, "reconfigure") else None  # Windows konsolunda Türkçe karakter ve simgeler çökmesin

ORANGE = (0xFF, 0x6B, 0x2C)   # --color-accent
NAVY = (0x1A, 0x2B, 0x4C)     # --color-navy
WHITE = (0xFF, 0xFF, 0xFF)    # --color-white
SIZES = (16, 24, 32, 48, 64, 128, 256)
OUT = Path(__file__).resolve().parent / "dropix.ico"

# SVG'lerle aynı 120×120 koordinatlar. Kareler: (x, y, kenar)
PIXELS = [(63, 28, 12), (63, 43, 12), (63, 58, 12), (63, 73, 12), (63, 88, 12), (78, 58, 12), (78, 73, 12), (78, 88, 9), (94, 66, 8), (82, 44, 7)]
PIXELS_SIMPLE = [(64, 40, 20), (64, 64, 20), (64, 88, 20), (88, 64, 14)]
PLATE_RADIUS = 24


@lru_cache(maxsize=None)
def drop_left(y):
    """Damlanın y yüksekliğindeki sol sınırı: üstte Bézier eğrisi, altta 34 birimlik çember."""
    if y >= 74:
        return 60 - max(34 ** 2 - (y - 74) ** 2, 0) ** 0.5
    lo, hi = 0.0, 1.0
    for _ in range(25):   # eğride y sürekli arttığı için ikiye bölerek aranır
        t = (lo + hi) / 2
        cy = 10 * (1 - t) ** 3 + 114 * (1 - t) ** 2 * t + 162 * (1 - t) * t ** 2 + 74 * t ** 3
        lo, hi = (t, hi) if cy < y else (lo, t)
    return 60 * (1 - t) ** 3 + 126 * (1 - t) ** 2 * t + 78 * (1 - t) * t ** 2 + 26 * t ** 3


def color_at(x, y, size):
    x, y = x * 120, y * 120
    if 10 <= y <= 108 and drop_left(y) <= x <= 60:
        return ORANGE
    if any(px <= x <= px + s and py <= y <= py + s for px, py, s in (PIXELS_SIMPLE if size <= 32 else PIXELS)):
        return NAVY
    dx = max(PLATE_RADIUS - x, 0, x - (120 - PLATE_RADIUS))
    dy = max(PLATE_RADIUS - y, 0, y - (120 - PLATE_RADIUS))
    return WHITE if dx * dx + dy * dy <= PLATE_RADIUS ** 2 else None


def render(size):
    """Her pikseli n×n örnekle çizer (kenar yumuşatma). Satırlar yukarıdan aşağı RGBA."""
    n = 4 if size <= 48 else 3
    rows = []
    for py in range(size):
        row = bytearray()
        for px in range(size):
            r = g = b = a = 0
            for sy in range(n):
                for sx in range(n):
                    c = color_at((px + (sx + 0.5) / n) / size, (py + (sy + 0.5) / n) / size, size)
                    if c:
                        r, g, b, a = r + c[0], g + c[1], b + c[2], a + 1
            row += bytes((r // a, g // a, b // a, 255 * a // (n * n))) if a else bytes(4)
        rows.append(bytes(row))
    return rows


def png(size, rows):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    raw = b"".join(b"\x00" + r for r in rows)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def bmp(size, rows):
    """ICO içi BMP: başlıkta yükseklik ×2, satırlar aşağıdan yukarı BGRA, ardından boş AND maskesi."""
    header = struct.pack("<IiiHHIIiiII", 40, size, size * 2, 1, 32, 0, 0, 0, 0, 0, 0)
    pixels = b"".join(bytes(v for i in range(0, len(r), 4) for v in (r[i + 2], r[i + 1], r[i], r[i + 3]))
                      for r in reversed(rows))
    mask = bytes(((size + 31) // 32) * 4 * size)
    return header + pixels + mask


def main():
    images = [png(s, render(s)) if s >= 256 else bmp(s, render(s)) for s in SIZES]
    offset = 6 + 16 * len(images)
    out = struct.pack("<HHH", 0, 1, len(images))
    for s, img in zip(SIZES, images):
        out += struct.pack("<BBBBHHII", s % 256, s % 256, 0, 0, 1, 32, len(img), offset)
        offset += len(img)
    OUT.write_bytes(out + b"".join(images))
    print("dropix.ico oluşturuldu:", ", ".join(f"{s} px" for s in SIZES))


if __name__ == "__main__":
    main()
