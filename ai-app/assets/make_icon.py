"""refresh.ico üretici: sitedeki 3D F5 tuşunu (logo.svg) yalnızca standart kütüphaneyle çizer.

Renkler website/css/tokens.css'ten: turuncu --color-accent, koyu kenar ve gölge --color-black.
İçinde 16, 32, 48 (BMP) ve 256 px (PNG) boyutları var. Çalıştırma: python ai-app/assets/make_icon.py
"""
import math
import struct
import sys
import zlib
from pathlib import Path

for _s in (sys.stdout, sys.stderr): _s.reconfigure(encoding="utf-8", errors="replace") if hasattr(_s, "reconfigure") else None  # Windows konsolunda Türkçe karakter ve simgeler çökmesin

ORANGE = (0xFF, 0x6B, 0x2C)   # --color-accent
DARK = (0x0E, 0x0E, 0x10)     # --color-black
SIZES = (16, 32, 48, 256)
OUT = Path(__file__).resolve().parent / "refresh.ico"

# Çizim 0–1 koordinatlarında: tuşun üst yüzü, altında 0.12 aşağı kaymış koyu gölge (3D görünüm)
FACE = (0.06, 0.08, 0.94, 0.80)
SHADOW = (0.06, 0.20, 0.94, 0.92)
RADIUS = 0.18
TOP, MID, BOT = 0.27, 0.43, 0.61                 # F5 yazısının satır çizgileri
F_LINES = [((0.25, TOP), (0.25, BOT)), ((0.25, TOP), (0.43, TOP)), ((0.25, MID), (0.40, MID))]
FIVE_LINES = [((0.56, TOP), (0.76, TOP)), ((0.56, TOP), (0.56, MID)),
              ((0.56, MID), (0.67, MID)), ((0.55, BOT), (0.67, BOT))]
ARC = (0.67, (MID + BOT) / 2, (BOT - MID) / 2)   # 5'in göbeği: sağ yarım çember


def in_round_rect(x, y, box, r, inset=0.0):
    x0, y0, x1, y1 = box[0] + inset, box[1] + inset, box[2] - inset, box[3] - inset
    r = max(r - inset, 0)
    dx = max(x0 + r - x, 0, x - (x1 - r))
    dy = max(y0 + r - y, 0, y - (y1 - r))
    return x0 <= x <= x1 and y0 <= y <= y1 and dx * dx + dy * dy <= r * r


def seg_dist(x, y, a, b):
    (ax, ay), (bx, by) = a, b
    vx, vy = bx - ax, by - ay
    t = max(0, min(1, ((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy)))
    return math.hypot(x - ax - t * vx, y - ay - t * vy)


def in_glyph(x, y, half):
    if any(seg_dist(x, y, a, b) <= half for a, b in F_LINES + FIVE_LINES):
        return True
    cx, cy, r = ARC
    return x >= cx and abs(math.hypot(x - cx, y - cy) - r) <= half


def color_at(x, y, size):
    stroke = max(0.045, 1.0 / size)      # küçük boyutta kenar en az 1 piksel
    half = max(0.05, 0.7 / size)         # yazı kalınlığının yarısı
    if in_glyph(x, y, half) and in_round_rect(x, y, FACE, RADIUS):
        return DARK
    if in_round_rect(x, y, FACE, RADIUS, stroke):
        return ORANGE
    if in_round_rect(x, y, FACE, RADIUS) or in_round_rect(x, y, SHADOW, RADIUS):
        return DARK
    return None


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
    print("refresh.ico oluşturuldu:", ", ".join(f"{s} px" for s in SIZES))


if __name__ == "__main__":
    main()
