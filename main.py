#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - front page for Friday 4 December 2026.

Draws one 1024x1024 PNG summarising the day's world news, stdlib only,
fully deterministic (same bytes on every run). Writes to
$MAKEFUN_OUTPUT_DIR/entry.png (or ./entry.png as a fallback).
Layout (fresh design for v3): navy masthead with story count, KPI number
strip, three lead boxes, a 3x3 grid of story boxes, a world map band, and
a numbered MORE ON 4 DECEMBER list - 32 sourced stories in total.
"""
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (244, 238, 221)
INK = (26, 26, 26)
NAVY = (20, 38, 77)
NAVY2 = (28, 52, 102)
RED = (179, 32, 44)
GOLD = (212, 160, 32)
TEAL = (18, 110, 105)
GREEN = (46, 110, 58)
SKY = (168, 200, 222)
SEA = (120, 170, 205)
SAND = (226, 205, 160)
GREY = (120, 120, 118)
WHITE = (255, 255, 255)
CREAM2 = (238, 230, 205)


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = c[0]
                self.px[i + 1] = c[1]
                self.px[i + 2] = c[2]

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                    self.set(xx, yy, c)

    def tri(self, ax, ay, bx, by, cx, cy, c):
        # Simple scanline triangle fill.
        ys = sorted([(ax, ay), (bx, by), (cx, cy)], key=lambda p: p[1])
        (x0, y0), (x1, y1), (x2, y2) = ys
        if y0 == y2:
            return
        for y in range(y0, y2 + 1):
            xa = x0 + (x2 - x0) * (y - y0) / max(1, (y2 - y0))
            if y < y1:
                xb = x0 + (x1 - x0) * (y - y0) / max(1, (y1 - y0))
            else:
                xb = x1 + (x2 - x1) * (y - y1) / max(1, (y2 - y1))
            lo = int(min(xa, xb))
            hi = int(max(xa, xb))
            for x in range(lo, hi + 1):
                self.set(x, y, c)


def png_bytes(cv):
    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- font
# Hand-drawn 5x7 pixel glyphs, one row per string, '#' = on.
GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, color):
    s = s.upper()
    cx = x
    for ch in s:
        g = GLYPHS.get(ch, GLYPHS[" "])
        for r in range(7):
            row = g[r]
            for cc in range(5):
                if row[cc] == "1":
                    cv.rect(cx + cc * scale, y + r * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def draw_text_center(cv, cx, y, s, scale, color):
    x = cx - text_w(s, scale) // 2
    draw_text(cv, x, y, s, scale, color)
    return x


def wrap_lines(s, max_chars):
    words = s.split()
    lines = []
    cur = ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > max_chars:
            lines.append(cur)
            cur = w
        elif cur:
            cur = cur + " " + w
        else:
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(cv, x, y, s, scale, color, max_chars, leading=None):
    if leading is None:
        leading = 9 * scale
    yy = y
    for ln in wrap_lines(s, max_chars):
        draw_text(cv, x, yy, ln, scale, color)
        yy += leading
    return yy


# ---------------------------------------------------------------- scenes
def scene_kyiv(cv, x, y, w, h):
    # Night sky over the Oazis mall: dark blue, lit windows, smoke,
    # flags at half-mast, candles in front.
    cv.rect(x, y, w, h, (16, 24, 54))
    for sx, sy in ((12, 8), (w - 18, 14), (w // 2, 6), (30, 20), (w - 40, 26)):
        cv.set(x + sx, y + sy, (200, 200, 170))
    cv.rect(x + 6, y + h - 58, 26, 58, (10, 16, 38))
    cv.rect(x + 36, y + h - 44, 22, 44, (12, 20, 44))
    for wx in range(10, 30, 6):
        for wy in range(h - 52, h - 8, 9):
            cv.rect(x + wx, y + wy, 3, 4, GOLD)
    for wx in range(40, 56, 6):
        for wy in range(h - 38, h - 8, 9):
            cv.rect(x + wx, y + wy, 3, 4, GOLD)
    mx = x + w // 2 - 52
    cv.rect(mx, y + h - 46, 104, 46, (216, 208, 186))
    cv.rect(mx, y + h - 52, 104, 6, (30, 30, 30))
    for bx in range(mx + 8, mx + 100, 16):
        cv.rect(bx, y + h - 38, 10, 12, (40, 40, 40))
        cv.line(bx, y + h - 38, bx + 10, y + h - 26, (40, 40, 40))
        cv.line(bx + 10, y + h - 38, bx, y + h - 26, (40, 40, 40))
    draw_text(cv, mx + 22, y + h - 50, "OASIS", 1, INK)
    cv.disc(mx + 30, y + h - 62, 5, (230, 120, 40))
    cv.disc(mx + 34, y + h - 70, 7, (150, 150, 150))
    cv.disc(mx + 70, y + h - 64, 6, (230, 120, 40))
    cv.disc(mx + 74, y + h - 72, 8, (150, 150, 150))
    cv.rect(x + w - 46, y + h - 52, 34, 52, (14, 22, 46))
    cv.rect(x + w - 40, y + h - 46, 8, 8, (200, 40, 40))
    cv.vline(x + w - 16, y + 8, 26, WHITE, 2)
    cv.rect(x + w - 16, y + 10, 14, 8, (200, 40, 40))
    cv.vline(x + w - 34, y + 14, 20, WHITE, 2)
    cv.rect(x + w - 34, y + 16, 12, 7, (30, 90, 180))
    for cxp in range(x + 8, x + w - 8, 14):
        cv.rect(cxp, y + h - 6, 4, 5, GOLD)
        cv.set(cxp + 1, y + h - 9, GOLD)
        cv.set(cxp + 2, y + h - 9, GOLD)


def scene_hormuz(cv, x, y, w, h):
    # Strait at dusk: tanker, sea mine, smoke column.
    cv.rect(x, y, w, h, (232, 170, 90))
    cv.rect(x, y, w, h // 2, (250, 200, 120))
    cv.disc(x + w - 26, y + 16, 10, (255, 220, 130))
    cv.rect(x, y + h // 2, w, h - h // 2, SEA)
    for wy in range(y + h // 2 + 6, y + h - 4, 8):
        cv.hline(x + 4, wy, w - 8, (200, 225, 240), 2)
    tx = x + w // 2 - 58
    cv.rect(tx, y + h - 42, 116, 18, (30, 30, 30))
    cv.rect(tx + 80, y + h - 58, 22, 16, (30, 30, 30))
    cv.rect(tx + 10, y + h - 36, 10, 8, (200, 200, 200))
    cv.rect(tx + 30, y + h - 36, 10, 8, (200, 200, 200))
    cv.rect(tx + 50, y + h - 36, 10, 8, (200, 200, 200))
    cv.disc(tx + 128, y + h - 30, 6, (20, 20, 20))
    for dx, dy in ((-8, 0), (8, 0), (0, -8), (0, 8), (-6, -6), (6, 6), (-6, 6), (6, -6)):
        cv.line(tx + 128, y + h - 30, tx + 128 + dx * 2, y + h - 30 + dy * 2, (20, 20, 20))
    cv.disc(tx + 118, y + h - 52, 6, (230, 120, 40))
    cv.disc(tx + 122, y + h - 62, 9, (120, 120, 120))
    cv.disc(tx + 114, y + h - 70, 7, (150, 150, 150))


def scene_kim(cv, x, y, w, h):
    # Armoured train crossing a bridge toward a Beijing skyline.
    cv.rect(x, y, w, h, (250, 214, 150))
    cv.disc(x + w - 24, y + 14, 9, (255, 210, 110))
    cv.rect(x + 8, y + h - 66, 18, 66, (90, 90, 95))
    cv.rect(x + 30, y + h - 52, 16, 52, (110, 110, 115))
    cv.rect(x + 50, y + h - 74, 20, 74, (80, 80, 88))
    cv.tri(x + 50, y + h - 84, x + 50, y + h - 74, x + 70, y + h - 74, (80, 80, 88))
    cv.rect(x + w - 58, y + h - 60, 20, 60, (100, 100, 105))
    cv.rect(x + w - 34, y + h - 44, 16, 44, (90, 90, 95))
    for wx in range(12, 66, 8):
        cv.rect(x + wx, y + h - 56, 4, 5, GOLD)
    cv.rect(x, y + h - 26, w, 26, (60, 90, 60))
    cv.rect(x, y + h - 34, w, 8, (40, 40, 40))
    tx = x + 14
    cv.rect(tx, y + h - 30, 150, 16, (178, 30, 30))
    for i in range(5):
        cv.rect(tx + 6 + i * 30, y + h - 26, 20, 8, (255, 240, 200))
    cv.disc(tx + 158, y + h - 22, 4, (40, 40, 40))


def scene_gaza(cv, x, y, w, h):
    cv.rect(x, y, w, h, SAND)
    cv.disc(x + w - 22, y + 14, 9, (255, 205, 100))
    for tx in (10, 52, 94):
        cv.tri(x + tx, y + h - 34, x + tx + 16, y + h - 34, x + tx + 8, y + h - 62, (240, 235, 220))
        cv.tri(x + tx + 2, y + h - 34, x + tx + 8, y + h - 34, x + tx + 8, y + h - 62, (210, 200, 185))
    cv.rect(x + w - 40, y + h - 56, 30, 18, (240, 240, 235))
    cv.rect(x + w - 40, y + h - 56, 30, 4, (0, 120, 60))
    cv.vline(x + 14, y + 8, 22, (90, 70, 50), 2)
    cv.rect(x + 16, y + 10, 20, 6, (0, 120, 60))
    cv.rect(x + 16, y + 16, 20, 6, WHITE)
    cv.rect(x + 16, y + 22, 20, 6, (0, 0, 0))
    cv.rect(x, y + h - 8, w, 8, (190, 165, 120))


def scene_papua(cv, x, y, w, h):
    cv.rect(x, y, w, h, (200, 225, 240))
    cv.disc(x + 20, y + 14, 9, (255, 210, 110))
    cv.tri(x + 4, y + h - 8, x + w // 2, y + h - 8, x + w // 4, y + 18, (60, 120, 70))
    cv.tri(x + w // 2 - 6, y + h - 8, x + w - 4, y + h - 8, x + w * 3 // 4, y + 26, (46, 100, 58))
    cv.tri(x + w // 4 - 12, y + 30, x + w // 4 + 12, y + 30, x + w // 4, y + 18, WHITE)
    hx = x + w - 52
    cv.rect(hx, y + h - 30, 34, 22, (140, 100, 60))
    cv.tri(hx - 4, y + h - 30, hx + 38, y + h - 30, hx + 17, y + h - 48, (110, 70, 40))
    cv.rect(hx + 14, y + h - 18, 8, 10, (60, 40, 20))


def scene_climate(cv, x, y, w, h):
    cv.rect(x, y, w, h, (255, 220, 130))
    cv.disc(x + w // 2, y + 26, 16, (255, 140, 40))
    for a in range(0, 360, 45):
        import math
        dx = int(22 * math.cos(math.radians(a)))
        dy = int(22 * math.sin(math.radians(a)))
        cv.line(x + w // 2, y + 26, x + w // 2 + dx, y + 26 + dy, (255, 140, 40))
    for wy in range(y + h - 34, y + h - 4, 8):
        cv.hline(x + 6, wy, w - 12, SEA, 3)
    cv.rect(x + w - 34, y + 10, 8, h - 44, WHITE)
    cv.rect(x + w - 34, y + h - 30, 8, 12, RED)
    cv.disc(x + w - 30, y + h - 22, 6, RED)


def scene_india(cv, x, y, w, h):
    cv.rect(x, y, w, h, (250, 235, 200))
    cv.rect(x + 14, y + h - 34, w - 28, 10, (120, 90, 60))
    for cx in range(x + 22, x + w - 22, 22):
        cv.rect(cx, y + h - 62, 8, 28, (150, 115, 75))
    cv.tri(x + 10, y + h - 62, x + w - 10, y + h - 62, x + w // 2, y + h - 82, (170, 135, 90))
    cv.disc(x + w // 2, y + h - 76, 4, GOLD)
    cv.vline(x + w - 24, y + 8, 26, (90, 70, 50), 2)
    cv.rect(x + w - 22, y + 10, 22, 6, (255, 140, 40))
    cv.rect(x + w - 22, y + 16, 22, 6, WHITE)
    cv.rect(x + w - 22, y + 22, 22, 6, (20, 130, 60))


def scene_turkey(cv, x, y, w, h):
    cv.rect(x, y, w, h, (225, 225, 220))
    cv.disc(x + w - 22, y + 14, 9, (255, 205, 100))
    for bx, bh in ((8, 52), (46, 66), (86, 46)):
        cv.rect(x + bx, y + h - bh, 32, bh, (120, 110, 100))
        for wy in range(y + h - bh + 8, y + h - 8, 12):
            for wx in range(x + bx + 5, x + bx + 27, 9):
                cv.rect(wx, wy, 4, 5, GOLD)
        cv.line(x + bx + 4, y + h - bh + 6, x + bx + 14, y + h - bh + 18, (60, 40, 30))
        cv.line(x + bx + 14, y + h - bh + 18, x + bx + 10, y + h - bh + 30, (60, 40, 30))
        cv.line(x + bx + 10, y + h - bh + 30, x + bx + 22, y + h - bh + 42, (60, 40, 30))


def scene_nepal(cv, x, y, w, h):
    cv.rect(x, y, w, h, (190, 215, 235))
    cv.tri(x + 2, y + h - 8, x + w // 2 + 10, y + h - 8, x + w // 4, y + 8, (90, 110, 140))
    cv.tri(x + w // 3, y + h - 8, x + w - 2, y + h - 8, x + w * 2 // 3, y + 16, (70, 95, 125))
    cv.tri(x + w // 4 - 14, y + 22, x + w // 4 + 14, y + 22, x + w // 4, y + 8, WHITE)
    cv.tri(x + w * 2 // 3 - 12, y + 28, x + w * 2 // 3 + 12, y + 28, x + w * 2 // 3, y + 16, WHITE)
    cv.rect(x + w - 46, y + h - 26, 34, 18, (150, 60, 60))
    cv.rect(x + w - 46, y + h - 26, 34, 4, GOLD)


def scene_usa(cv, x, y, w, h):
    cv.rect(x, y, w, h, (235, 240, 245))
    base = y + h - 10
    bars = [14, 22, 18, 30, 38]
    for i, bh in enumerate(bars):
        bx = x + 12 + i * 24
        cv.rect(bx, base - bh, 16, bh, NAVY2 if i < 4 else GOLD)
    cv.line(x + 8, base - 44, x + w - 10, base - 52, RED)
    cv.tri(x + w - 14, base - 56, x + w - 14, base - 48, x + w - 6, base - 52, RED)
    draw_text(cv, x + 10, y + 6, "JOBS", 1, NAVY)


def scene_italy(cv, x, y, w, h):
    cv.rect(x, y, w, h, (240, 235, 220))
    cv.rect(x, y + h - 30, w, 30, (150, 150, 145))
    cv.hline(x, y + h - 30, w, (60, 60, 60), 2)
    cv.rect(x + 10, y + h - 52, 96, 20, (20, 90, 60))
    for i in range(4):
        cv.rect(x + 16 + i * 22, y + h - 48, 12, 10, (200, 225, 240))
    for sx, sy in ((x + 116, y + 12),):
        cv.vline(sx, sy, 18, (90, 70, 50), 2)
        cv.rect(sx + 2, sy, 26, 12, WHITE)
        draw_text(cv, sx + 4, sy + 2, "24H", 1, RED)


def scene_bitcoin(cv, x, y, w, h):
    cv.rect(x, y, w, h, (30, 30, 40))
    cv.disc(x + w // 2 - 26, y + h // 2 - 4, 24, GOLD)
    draw_text(cv, x + w // 2 - 38, y + h // 2 - 16, "B", 3, (120, 80, 0))
    pts = [(x + 8, y + 14), (x + 34, y + 26), (x + 58, y + 22), (x + 84, y + 40), (x + 108, y + 52)]
    for (px0, py0), (px1, py1) in zip(pts, pts[1:]):
        cv.line(px0, py0, px1, py1, RED)
    cv.tri(x + 104, y + 48, x + 112, y + 48, x + 108, y + 58, RED)


# ---------------------------------------------------------------- boxes
def lead_box(cv, x, y, w, h, scene, tag, tag_c, headline, body):
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, h, INK)  # placeholder border overwritten below
    cv.rect(x + 1, y + 1, w - 2, h - 2, WHITE)
    scene(cv, x + 3, y + 3, w - 6, 88)
    cv.rect(x + 3, y + 94, 64, 14, tag_c)
    draw_text(cv, x + 7, y + 97, tag, 1, WHITE)
    yy = draw_wrapped(cv, x + 8, y + 112, headline, 2, INK, 13, leading=17)
    draw_wrapped(cv, x + 8, yy + 2, body, 1, (70, 70, 70), 26, leading=9)


def grid_box(cv, x, y, w, h, scene, tag, tag_c, headline, body):
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x + 1, y + 1, w - 2, h - 2, WHITE)
    scene(cv, x + 3, y + 3, w - 6, 52)
    cv.rect(x + 3, y + 58, 52, 12, tag_c)
    draw_text(cv, x + 6, y + 60, tag, 1, WHITE)
    yy = draw_wrapped(cv, x + 6, y + 74, headline, 1, INK, 19, leading=10)
    draw_wrapped(cv, x + 6, yy + 1, body, 1, (70, 70, 70), 24, leading=9)


# ---------------------------------------------------------------- map band
def draw_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, (200, 218, 232))
    # Simplified continents as flat blobs.
    cv.rect(x + 30, y + 34, 66, 40, (130, 150, 165))
    cv.rect(x + 100, y + 26, 52, 30, (130, 150, 165))
    cv.rect(x + 156, y + 30, 30, 22, (130, 150, 165))
    cv.rect(x + 420, y + 18, 150, 52, (130, 150, 165))
    cv.rect(x + 574, y + 30, 90, 44, (130, 150, 165))
    cv.rect(x + 668, y + 44, 60, 30, (130, 150, 165))
    cv.rect(x + 760, y + 60, 70, 34, (130, 150, 165))
    cv.rect(x + 850, y + 30, 110, 40, (130, 150, 165))
    cv.rect(x + 850, y + 74, 60, 26, (130, 150, 165))
    dots = [
        # (name, dx, dy, label_dx, label_dy): label staggered above/below
        # the dot so neighbouring city names never collide.
        ("KYIV", 520, 28, 7, -11),
        ("HORMUZ", 565, 44, 7, -11),
        ("GAZA", 510, 60, 7, 5),
        ("BEIJING", 710, 32, 7, -11),
        ("DELHI", 625, 52, 7, 5),
        ("KATHMANDU", 655, 40, 7, -11),
        ("PAPUA", 880, 66, 7, -11),
        ("ANKARA", 495, 52, -52, 5),
        ("ROME", 455, 40, 7, -11),
        ("WASHINGTON", 110, 40, 7, -3),
    ]
    for name, dx, dy, ldx, ldy in dots:
        cv.disc(x + dx, y + dy, 4, RED)
        cv.disc(x + dx, y + dy, 2, WHITE)
        draw_text(cv, x + dx + ldx, y + dy + ldy, name, 1, INK)


def main():
    cv = Canvas(W, H, PAPER)

    # Masthead.
    cv.rect(0, 0, W, 60, NAVY)
    cv.rect(0, 60, W, 3, RED)
    draw_text(cv, 16, 10, "THE WORLD IN ONE DAY", 4, WHITE)
    draw_text(cv, 16, 42, "32 SOURCED STORIES - 6 CONTINENTS - 9 REGIONS", 1, GOLD)
    draw_text(cv, W - 16 - text_w("FRIDAY 4 DECEMBER 2026", 2), 12,
              "FRIDAY 4 DECEMBER 2026", 2, WHITE)
    draw_text(cv, W - 16 - text_w("ALL STORIES DATED 3-4 DEC 2026", 1), 40,
              "ALL STORIES DATED 3-4 DEC 2026", 1, GOLD)

    # KPI strip.
    kpis = [
        ("25", "KYIV MOURNS"),
        ("500", "GAZA TROOPS"),
        ("112BN", "EUR WEATHER BILL"),
        ("$52K", "BITCOIN 2-YR LOW"),
        ("86K", "US JOBS DUE"),
        ("24H", "ITALY STRIKE"),
    ]
    cw = W // 6
    for i, (num, lab) in enumerate(kpis):
        x0 = i * cw
        cv.rect(x0, 63, cw, 44, CREAM2 if i % 2 == 0 else PAPER)
        if i:
            cv.vline(x0, 63, 44, GREY, 1)
        draw_text_center(cv, x0 + cw // 2, 68, num, 3, NAVY)
        draw_text_center(cv, x0 + cw // 2, 92, lab, 1, INK)
    cv.hline(0, 107, W, INK, 2)

    # Three lead boxes.
    ly, lh, lw = 112, 196, 328
    lead_box(cv, 8, ly, lw, lh, scene_kyiv, "KYIV", RED,
             "KYIV MOURNS ITS DEAD",
             "DAY OF MOURNING AS OASIS MALL HIT KILLS 4. 13 DEAD IN 2 DAYS.")
    lead_box(cv, 348, ly, lw, lh, scene_hormuz, "HORMUZ", TEAL,
             "TEHRAN CLAIMS TANKER HIT A SEA MINE",
             "5 TANKERS HIT MINES IN 3 DAYS. STRAIT SHUT.")
    lead_box(cv, 688, ly, lw, lh, scene_kim, "CHINA", NAVY2,
             "KIM RETURNS HOME FROM BEIJING",
             "FIRST STATE VISIT BY ARMOURED TRAIN.")

    # 3x3 grid of story boxes.
    gy = 316
    gw, gh = 328, 128
    gx = [8, 348, 688]
    rows = [
        (scene_gaza, "GAZA", TEAL, "500 TROOPS FOR GAZA IN 60 DAYS",
         "FIRST TROOPS TO RAFAH. MOROCCO JOINS FORCE."),
        (scene_papua, "PAPUA", GREEN, "AT LEAST 38 DEAD IN PAPUA",
         "80 HURT. 9,172 FLEE HOMES AFTER PROTESTS."),
        (scene_climate, "CLIMATE", (200, 120, 20), "EU WEATHER BILL: 112BN EUR",
         "50,000 HEAT DEATHS. EL NINO STRONGEST ON RECORD."),
        (scene_india, "INDIA", (20, 130, 60), "INDIA PASSES 3 LANDMARK BILLS",
         "33% OF SEATS FOR WOMEN. 132ND AMENDMENT."),
        (scene_turkey, "TURKEY", (150, 120, 40), "QUAKE 5.5 SHAKES TURKEY",
         "CORUM TREMOR FELT IN ANKARA. DEPTH 12 KM."),
        (scene_nepal, "NEPAL", (150, 60, 60), "NEPAL TOLL JUMPS TO 5,366",
         "3,915 MISSING DECLARED DEAD AFTER FLOODS."),
        (scene_usa, "USA", NAVY2, "US JOBS REPORT DUE TODAY",
         "86K EXPECTED. JOBLESS 4.1%. FED NEXT."),
        (scene_italy, "ITALY", (20, 90, 60), "ITALY STOPS FOR 24 HOURS",
         "GENERAL STRIKE. RAIL, FLIGHTS, 11 CITIES."),
        (scene_bitcoin, "MARKETS", GOLD, "BITCOIN SINKS TO 2-YEAR LOW",
         "$52K, DOWN 11%. NSA WARNS ON ENCRYPTION."),
    ]
    for i, (sc, tag, tc, hl, bd) in enumerate(rows):
        grid_box(cv, gx[i % 3], gy + (i // 3) * (gh + 6), gw, gh,
                 sc, tag, tc, hl, bd)

    # Map band.
    my = gy + 3 * (gh + 6) + 4
    cv.rect(8, my, W - 16, 16, NAVY)
    draw_text(cv, 14, my + 4, "WHERE IT HAPPENED", 1, WHITE)
    draw_text(cv, W - 14 - text_w("FRIDAY 4 DECEMBER 2026", 1), my + 4,
              "FRIDAY 4 DECEMBER 2026", 1, GOLD)
    draw_map(cv, 8, my + 16, W - 16, 92)

    # Numbered list: MORE ON 4 DECEMBER.
    ly2 = my + 16 + 92 + 6
    cv.rect(8, ly2, W - 16, 16, RED)
    draw_text(cv, 14, ly2 + 4, "MORE ON 4 DECEMBER", 1, WHITE)
    draw_text(cv, W - 14 - text_w("20 MORE STORIES", 1), ly2 + 4,
              "20 MORE STORIES", 1, WHITE)
    items = [
        "KIM KEON HEE GETS 5 YEARS. TOTAL 9",
        "HUANG GRILLED BY US SENATE",
        "EU ACCUSES META OF SCAM ADS",
        "RIYADH MISSILE DEBRIS INJURES 4",
        "UAE QUITS SUDAN QUAD",
        "GUKESH DRAWS GAME 7",
        "ADB GIVES ASIA $350M",
        "NIKKEI 61,767, UP 0.22%",
        "24 KILLED ACROSS UKRAINE WEDNESDAY",
        "ZELENSKYY SEEKS AIR DEFENCES",
        "UN SEEKS $2.8BN FOR HORN OF AFRICA",
        "OASIS MALL SITS ABOVE METRO STATION",
        "KYIV FLAGS AT HALF-MAST",
        "BITCOIN DOWN FROM $97K IN JANUARY",
        "ITALY MARCHES IN 11 CITIES",
        "EU FOOD PRICES UP 0.8 POINTS",
        "HEAT KILLED 50,000 IN EUROPE",
        "EL NINO TO LAST INTO 2027",
        "KIM IN CUSTODY SINCE AUG 2025",
        "FRANCE HARDEST HIT: 29BN EUR",
    ]
    col_w = (W - 16) // 2
    for i, it in enumerate(items):
        col = i // 10
        row = i % 10
        xx = 14 + col * col_w
        yy = ly2 + 22 + row * 11
        draw_text(cv, xx, yy, "%02d" % (i + 1), 1, RED)
        draw_text(cv, xx + 20, yy, it, 1, INK)

    # Footer.
    fy = ly2 + 22 + 10 * 11 + 8
    cv.rect(0, fy, W, H - fy, NAVY)
    draw_text_center(cv, W // 2, fy + 6,
                     "FRIDAY 4 DECEMBER 2026 - THE WORLD IN ONE DAY", 1, WHITE)
    draw_text_center(cv, W // 2, fy + 17,
                     "ALL STORIES DATED 3-4 DECEMBER 2026", 1, GOLD)

    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "."
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes(cv))
    print("wrote %s (%dx%d)" % (path, W, H))


if __name__ == "__main__":
    main()
