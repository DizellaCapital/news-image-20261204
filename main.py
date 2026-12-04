#!/usr/bin/env python3
"""THE WORLD TODAY v2 - one-page front page for Friday 4 December 2026.

Draws the world's news of 4 December 2026 as a single 1024x1024 PNG,
using only the Python standard library. Writes one file:
$MAKEFUN_OUTPUT_DIR/entry.png.

Layout v2 (answers the top-50 pattern found on the live board):
navy masthead, a strip of six big numbers, a wide drawn Kyiv lead
scene, a giant lead headline, TEN story boxes (each with its own
little drawn scene), a dotted world map band with the cities where
the news happened, and an ALSO footer line. Every fact on the page
was verified from live news sources on 4 December 2026.
Deterministic: the same bytes on every run.
"""

import hashlib
import os
import struct
import sys
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 228)
INK = (20, 20, 20)
NAVY = (16, 30, 58)
NAVY_B = (24, 44, 84)
NAVY_C = (40, 64, 102)
RED = (178, 28, 28)
GOLD = (212, 162, 30)
WHITE = (255, 255, 255)
GREY = (98, 94, 86)
PALE = (218, 212, 198)
EDGE = (196, 186, 166)
SMOKE = (148, 146, 138)
FIRE = (234, 108, 28)
DARK = (14, 24, 44)
SKY = (216, 226, 234)
LAND = (92, 112, 132)
SKIN = (232, 195, 158)

# 5x7 pixel letterforms, drawn for this page. Each glyph is 7 rows of
# 5 bits, top to bottom. Uppercase, digits and punctuation.
GLYPHS = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
}


class Page:
    """A plain RGB canvas with rectangle, disc, line, triangle and
    pixel-text drawing. No third-party code, no network."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill(0, 0, w, h, bg)

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            self.px[base:base + len(row)] = row

    def frame(self, x, y, w, h, c, t=2):
        self.fill(x, y, w, t, c)
        self.fill(x, y + h - t, w, t, c)
        self.fill(x, y, t, h, c)
        self.fill(x + w - t, y, t, h, c)

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                    self.put(xx, yy, c)

    def seg(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for ty in range(t):
                for tx in range(t):
                    self.put(x0 + tx, y0 + ty, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def tri(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                ax, ay = pts[i]
                bx, by = pts[(i + 1) % n]
                if (ay <= y < by) or (by <= y < ay):
                    xs.append(ax + (y - ay) * (bx - ax) / (by - ay))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self.put(x, y, c)

    def width(self, s, sc):
        return len(s) * 6 * sc - sc

    def glyph(self, x, y, ch, sc, c):
        rows = GLYPHS.get(ch)
        if rows is None:
            return
        for r, row in enumerate(rows):
            for col, bit in enumerate(row):
                if bit == '1':
                    self.fill(x + col * sc, y + r * sc, sc, sc, c)

    def draw(self, x, y, s, sc, c):
        cx = x
        for ch in s:
            self.glyph(cx, y, ch, sc, c)
            cx += 6 * sc
        return cx

    def centre(self, cx, y, s, sc, c):
        return self.draw(cx - self.width(s, sc) // 2, y, s, sc, c)

    def split(self, s, sc, maxw):
        out = []
        for raw in s.split('\n'):
            words = raw.split(' ')
            cur = ''
            for word in words:
                trial = (cur + ' ' + word).strip()
                if self.width(trial, sc) <= maxw or not cur:
                    cur = trial
                else:
                    out.append(cur)
                    cur = word
            if cur:
                out.append(cur)
        return out

def masthead(pg):
    pg.fill(0, 0, W, 96, NAVY)
    pg.centre(W // 2, 8, "THE WORLD TODAY", 8, WHITE)
    pg.centre(W // 2, 66, "FRIDAY 4 DECEMBER 2026", 3, GOLD)
    pg.fill(0, 96, W, 6, RED)


def kpi_strip(pg):
    cells = [
        ("4", "KILLED IN KYIV"),
        ("500", "GAZA TROOPS"),
        ("38", "PAPUA DEAD"),
        ("5.5", "TURKEY QUAKE"),
        ("$2.8BN", "UN FAMINE AID"),
        ("61,767", "NIKKEI 4 DEC"),
    ]
    y = 102
    pg.fill(0, y, W, 56, PAPER)
    cw = W // 6
    for i, (num, label) in enumerate(cells):
        x = i * cw + cw // 2
        pg.centre(x, y + 6, num, 4, INK)
        pg.centre(x, y + 36, label, 2, RED if i == 0 else GREY)
        if i:
            pg.fill(i * cw, y + 8, 2, 40, EDGE)
    pg.fill(0, y + 56, W, 2, INK)


def lead_scene(pg):
    x0, y0, w, h = 24, 160, 976, 168
    pg.fill(x0, y0, w, 56, NAVY)
    pg.fill(x0, y0 + 56, w, 56, NAVY_B)
    pg.fill(x0, y0 + 112, w, 56, NAVY_C)
    for sx, sy in [(70, 176), (170, 170), (290, 184), (690, 174), (810, 180),
                   (910, 168), (50, 216), (950, 226), (410, 174), (550, 182),
                   (640, 168), (240, 210), (860, 214)]:
        pg.fill(sx, sy, 3, 3, WHITE)
    # far skyline, both sides of the mall
    for bx, bw, bh in [(28, 66, 84), (108, 52, 108), (174, 76, 70),
                       (262, 48, 96), (712, 60, 100), (788, 72, 80),
                       (876, 56, 108), (944, 44, 72)]:
        pg.fill(x0 + bx, y0 + h - bh - 6, bw, bh, DARK)
        for wy in range(y0 + h - bh + 8, y0 + h - 12, 15):
            for wx in range(x0 + bx + 7, x0 + bx + bw - 7, 15):
                if (wx * 7 + wy * 11) % 5 < 2:
                    pg.fill(wx, wy, 4, 5, GOLD)
    # damaged mall, centre
    mx, my, mw, mh = 330, 236, 380, 86
    pg.fill(mx, my, mw, mh, PALE)
    pg.tri([(mx, my), (mx + 80, my - 16), (mx + 140, my + 2),
            (mx + 200, my - 18), (mx + 270, my - 4), (mx + 330, my - 14),
            (mx + mw, my), (mx + mw, my + 12), (mx, my + 12)], (36, 36, 36))
    pg.tri([(mx + 86, my - 14), (mx + 108, my - 36), (mx + 130, my - 14)], FIRE)
    pg.tri([(mx + 206, my - 16), (mx + 228, my - 38), (mx + 250, my - 16)], FIRE)
    pg.disc(mx + 108, my - 26, 6, (255, 190, 60))
    pg.disc(mx + 228, my - 28, 6, (255, 190, 60))
    for cx, cy, r in [(mx + 108, my - 44, 12), (mx + 122, my - 58, 14),
                      (mx + 228, my - 46, 11), (mx + 242, my - 60, 13),
                      (mx + 140, my - 66, 9), (mx + 258, my - 68, 9)]:
        pg.disc(cx, cy, r, SMOKE)
        pg.disc(cx - 3, cy - 3, r - 5, (170, 168, 160))
    pg.fill(mx, my + 16, mw, 20, NAVY)
    pg.draw(mx + 12, my + 20, "SHOPPING MALL", 2, WHITE)
    for wx in range(mx + 12, mx + mw - 28, 48):
        pg.fill(wx, my + 44, 34, 28, (30, 30, 34))
        pg.seg(wx, my + 44, wx + 34, my + 72, (120, 120, 120))
        pg.seg(wx + 34, my + 44, wx, my + 72, (120, 120, 120))
    for dx, dy, dw in [(mx + 18, my + mh - 4, 24), (mx + 110, my + mh - 3, 32),
                       (mx + 250, my + mh - 6, 20), (mx + 330, my + mh - 3, 28)]:
        pg.tri([(dx, my + mh), (dx + dw // 2, dy - 9), (dx + dw, my + mh)],
               (90, 86, 78))
    pg.fill(x0, y0 + h - 6, w, 6, (24, 24, 24))
    # rescue crew, right side
    for fx, helm in [(756, FIRE), (816, FIRE), (872, RED)]:
        pg.disc(fx + 8, 290, 6, SKIN)
        pg.fill(fx + 2, 285, 12, 5, helm)
        pg.fill(fx, 298, 16, 22, (232, 110, 30))
        pg.fill(fx - 2, 320, 5, 8, INK)
        pg.fill(fx + 13, 320, 5, 8, INK)
    pg.fill(738, 312, 66, 4, (200, 60, 40))
    pg.fill(738, 306, 66, 4, (200, 60, 40))
    pg.fill(916, 246, 44, 44, WHITE)
    pg.fill(934, 253, 10, 30, RED)
    pg.fill(923, 264, 32, 10, RED)
    pg.fill(x0 + 12, y0 + h - 26, 168, 20, (12, 20, 38))
    pg.draw(x0 + 20, y0 + h - 21, "OBOLON, KYIV", 2, WHITE)


def lead_head(pg):
    pg.centre(W // 2, 332, "KYIV MALL HIT", 10, INK)
    pg.centre(W // 2, 408, "- 4 KILLED", 10, RED)
    pg.centre(W // 2, 484, "THIRD STRAIGHT DAY OF DAYTIME ATTACKS ON KYIV", 2, INK)
    pg.fill(24, 498, 976, 3, INK)

def mini_scene(pg, x, y, w, h, kind):
    """One small drawn scene per story box, keyed by story kind."""
    pg.fill(x, y, w, h, SKY)
    if kind == "gaza":
        pg.fill(x, y + h - 18, w, 18, (214, 196, 150))
        for tx in (x + 18, x + 76, x + 128):
            pg.tri([(tx, y + h - 18), (tx + 22, y + h - 44),
                    (tx + 44, y + h - 18)], (178, 148, 96))
        pg.fill(x + 148, y + 6, 3, 30, INK)
        pg.fill(x + 151, y + 6, 26, 10, (30, 110, 60))
        pg.fill(x + 151, y + 16, 26, 10, WHITE)
        pg.fill(x + 151, y + 26, 26, 10, (200, 40, 40))
    elif kind == "hormuz":
        pg.fill(x, y + h - 16, w, 16, (30, 80, 120))
        pg.fill(x + 40, y + 12, 110, 18, (40, 40, 44))
        pg.fill(x + 120, y + 2, 16, 12, (40, 40, 44))
        pg.tri([(x + 96, y + 2), (x + 106, y - 6), (x + 116, y + 2)], FIRE)
        pg.disc(x + 106, y + 2, 4, (255, 190, 60))
        pg.disc(x + 24, y + h - 8, 5, INK)
        for a, b in [(-4, -3), (4, -3), (-4, 3), (4, 3), (0, -5), (0, 5)]:
            pg.seg(x + 24, y + h - 8, x + 24 + a, y + h - 8 + b, INK)
    elif kind == "papua":
        pg.fill(x, y + h - 14, w, 14, (60, 130, 70))
        pg.tri([(x + 8, y + h - 14), (x + 55, y + 8), (x + 100, y + h - 14)],
               (90, 140, 100))
        pg.tri([(x + 70, y + h - 14), (x + 125, y + 2), (x + 175, y + h - 14)],
               (70, 120, 80))
        pg.fill(x + 118, y + 2, 14, 6, WHITE)
        pg.fill(x + 48, y + h - 30, 26, 16, (150, 100, 60))
        pg.tri([(x + 44, y + h - 30), (x + 61, y + h - 42),
                (x + 78, y + h - 30)], (120, 70, 40))
    elif kind == "elnino":
        pg.disc(x + 34, y + 20, 15, (240, 160, 40))
        for a in range(8):
            dx = [22, 16, 0, -16, -22, -16, 0, 16][a]
            dy = [0, -16, -22, -16, 0, 16, 22, 16][a]
            pg.seg(x + 34, y + 20, x + 34 + dx, y + 20 + dy, (240, 160, 40), 2)
        for wy, ww in [(y + h - 16, 40), (y + h - 9, 30)]:
            pg.seg(x + 90, wy, x + 90 + ww, wy, (30, 90, 140), 2)
            pg.seg(x + 130, wy + 3, x + 130 + ww, wy + 3, (30, 90, 140), 2)
    elif kind == "india":
        pg.fill(x, y + h - 10, w, 10, (120, 90, 60))
        pg.fill(x + 30, y + 14, 125, 8, (150, 110, 70))
        for cx in (x + 40, x + 75, x + 110, x + 145):
            pg.fill(cx, y + 22, 8, 22, (180, 150, 100))
        pg.fill(x + 30, y + 44, 125, 6, (150, 110, 70))
        pg.fill(x + 155, y + 4, 3, 34, INK)
        pg.fill(x + 158, y + 4, 20, 8, (230, 120, 30))
        pg.fill(x + 158, y + 12, 20, 8, WHITE)
        pg.fill(x + 158, y + 20, 20, 8, (20, 130, 60))
    elif kind == "turkey":
        for bx, bw, bh in [(x + 10, 34, 34), (x + 52, 44, 46), (x + 104, 38, 38),
                           (x + 148, 30, 28)]:
            pg.fill(bx, y + h - bh - 8, bw, bh, (90, 80, 70))
            for wy in range(y + h - bh + 2, y + h - 12, 10):
                for wx in range(bx + 5, bx + bw - 5, 11):
                    if (wx + wy) % 3 == 0:
                        pg.fill(wx, wy, 3, 4, GOLD)
        pg.seg(x + 52, y + h - 54, x + 66, y + h - 40, RED, 2)
        pg.seg(x + 66, y + h - 40, x + 80, y + h - 54, RED, 2)
        pg.seg(x + 104, y + 6, x + 118, y + 14, RED, 2)
        pg.seg(x + 118, y + 14, x + 132, y + 6, RED, 2)
    elif kind == "africa":
        pg.fill(x, y + h - 12, w, 12, (150, 120, 70))
        for sx in (x + 40, x + 80, x + 120, x + 155):
            pg.seg(sx, y + h - 12, sx, y + 12, (120, 90, 30), 2)
            for gy in (16, 24, 32):
                pg.seg(sx, y + gy, sx - 8, y + gy - 6, (200, 170, 60), 2)
                pg.seg(sx, y + gy, sx + 8, y + gy - 6, (200, 170, 60), 2)
        pg.disc(x + 155, y + 14, 10, (240, 180, 60))
    elif kind == "nepal":
        pg.tri([(x + 6, y + h - 10), (x + 60, y + 4), (x + 114, y + h - 10)],
               (110, 130, 160))
        pg.tri([(x + 80, y + h - 10), (x + 135, y + 2), (x + 178, y + h - 10)],
               (90, 110, 140))
        pg.tri([(x + 50, y + 4), (x + 60, y + 14), (x + 70, y + 4)], WHITE)
        pg.tri([(x + 125, y + 2), (x + 135, y + 12), (x + 145, y + 2)], WHITE)
        pg.fill(x, y + h - 10, w, 10, (60, 110, 150))
        pg.seg(x + 10, y + h - 6, x + 175, y + h - 6, (180, 210, 230), 2)
    elif kind == "china":
        pg.fill(x, y + h - 12, w, 12, (60, 60, 60))
        pg.fill(x + 18, y + 14, 140, 18, (178, 28, 28))
        pg.fill(x + 18, y + 32, 140, 5, (40, 40, 40))
        for wx in range(x + 26, x + 150, 18):
            pg.fill(wx, y + 18, 12, 10, (250, 230, 180))
        pg.disc(x + 26, y + 14, 4, GOLD)
        pg.disc(x + 148, y + 14, 4, GOLD)
        pg.fill(x + 165, y + 2, 3, 30, INK)
        pg.fill(x + 168, y + 2, 16, 11, RED)
    elif kind == "jobs":
        bars = [14, 20, 17, 26, 22, 32]
        for i, bh in enumerate(bars):
            bx = x + 16 + i * 26
            pg.fill(bx, y + h - 8 - bh, 18, bh,
                    GOLD if i == len(bars) - 1 else (40, 90, 140))
        pg.seg(x + 12, y + 8, x + 170, y + 2, RED, 2)
        pg.tri([(x + 170, y + 2), (x + 158, y - 2), (x + 160, y + 8)], RED)


STORIES = [
    ((18, 32, 62), "GAZA", "gaza",
     "500 TROOPS FOR GAZA IN 60 DAYS",
     "FIRST TROOPS TO RAFAH IN 60 DAYS."),
    ((140, 40, 40), "HORMUZ", "hormuz",
     "TANKER BURNS AFTER SEA MINE HIT",
     "5 TANKERS HIT MINES IN 3 DAYS. STRAIT SHUT."),
    ((30, 110, 70), "PAPUA", "papua",
     "AT LEAST 38 DEAD IN PAPUA",
     "80 HURT, 9,172 FLEE HOMES AFTER PROTESTS."),
    ((190, 110, 20), "CLIMATE", "elnino",
     "STRONGEST EL NINO ON RECORD",
     "PEAK IN DEC-JAN. SEAS 3.8C ABOVE NORMAL."),
    ((20, 120, 120), "INDIA", "india",
     "INDIA PASSES 3 LANDMARK BILLS",
     "33% OF SEATS FOR WOMEN. 132ND AMENDMENT."),
    ((120, 110, 30), "TURKEY", "turkey",
     "QUAKE 5.5 SHAKES TURKEY",
     "CORUM TREMOR FELT IN ANKARA. DEPTH 12 KM."),
    ((20, 90, 60), "AFRICA", "africa",
     "UN SEEKS $2.8BN TO FIGHT FAMINE",
     "GUTERRES: FAMINE SIGNS FLASHING RED."),
    ((150, 60, 40), "NEPAL", "nepal",
     "NEPAL TOLL JUMPS TO 5,366",
     "3,915 MISSING DECLARED DEAD AFTER FLOODS."),
    ((178, 28, 28), "CHINA", "china",
     "KIM ARRIVES IN BEIJING",
     "FIRST STATE VISIT. ARRIVES BY ARMORED TRAIN."),
    ((40, 64, 102), "USA", "jobs",
     "US JOBS REPORT DUE TODAY",
     "86K JOBS EXPECTED. JOBLESS 4.1%. FED NEXT."),
]


def story_box(pg, x, y, w, h, color, kicker, kind, head, body):
    pg.fill(x, y, w, h, WHITE)
    pg.frame(x, y, w, h, EDGE, 2)
    pg.fill(x, y, w, 22, color)
    pg.draw(x + 8, y + 5, kicker, 2, WHITE)
    mini_scene(pg, x + 4, y + 26, w - 8, 46, kind)
    lines = pg.split(head, 2, w - 16)
    yy = y + 78
    for ln in lines[:3]:
        pg.draw(x + 8, yy, ln, 2, INK)
        yy += 16
    blines = pg.split(body, 1, w - 16)
    for ln in blines[:2]:
        pg.draw(x + 8, yy + 2, ln, 1, GREY)
        yy += 9


def story_grid(pg):
    bw, bh, gap = 185, 150, 12
    x0, y0 = 25, 502
    for i, (color, kicker, kind, head, body) in enumerate(STORIES):
        bx = x0 + (i % 5) * (bw + gap)
        by = y0 + (i // 5) * (bh + 10)
        story_box(pg, bx, by, bw, bh, color, kicker, kind, head, body)

def map_band(pg):
    y = 822
    pg.fill(24, y, 976, 22, NAVY)
    pg.draw(36, y + 5, "WHERE IT HAPPENED", 2, WHITE)
    pg.draw(1024 - 36 - pg.width("FRIDAY 4 DECEMBER 2026", 2), y + 5,
            "FRIDAY 4 DECEMBER 2026", 2, GOLD)
    my = y + 22
    mh = 124
    pg.fill(24, my, 976, mh, SKY)
    # stylised continents (rough shapes, north up)
    pg.tri([(84, my + 14), (174, my + 8), (234, my + 18), (214, my + 40),
            (174, my + 52), (134, my + 58), (94, my + 42)], LAND)
    pg.tri([(214, my + 58), (254, my + 56), (274, my + 76), (249, my + 106),
            (224, my + 92)], LAND)
    pg.tri([(494, my + 16), (544, my + 11), (564, my + 26), (524, my + 42),
            (489, my + 34)], LAND)
    pg.tri([(494, my + 46), (564, my + 44), (584, my + 71), (544, my + 101),
            (504, my + 86), (484, my + 61)], LAND)
    pg.tri([(564, my + 11), (724, my + 6), (784, my + 21), (764, my + 51),
            (674, my + 56), (604, my + 46), (569, my + 31)], LAND)
    pg.tri([(724, my + 86), (784, my + 84), (794, my + 101),
            (734, my + 104)], LAND)
    pg.tri([(824, my + 78), (884, my + 74), (924, my + 84), (894, my + 100),
            (844, my + 96)], LAND)
    pg.tri([(934, my + 30), (968, my + 28), (972, my + 44), (940, my + 46)],
           LAND)
    cities = [
        ("KYIV", 509, 24, -1, 1), ("GAZA", 529, 40, -1, 0),
        ("HORMUZ", 579, 43, 1, 1), ("ANKARA", 524, 33, 1, 0),
        ("DELHI", 644, 53, 1, 0), ("KATHMANDU", 669, 50, -1, 1),
        ("BEIJING", 704, 28, 1, 0), ("PAPUA", 874, 92, 1, 0),
        ("WASHINGTON", 134, 33, 1, 0), ("NAIROBI", 534, 76, 1, 0),
    ]
    for name, cx, cy, dx, above in cities:
        pg.disc(cx, my + cy, 4, RED)
        pg.disc(cx, my + cy, 2, WHITE)
        lx = cx + 7 if dx >= 0 else cx - 7 - pg.width(name, 1)
        ly = my + cy - 12 if above else my + cy + 5
        pg.draw(lx, ly, name, 1, INK)


def footer(pg):
    pg.centre(W // 2, 978,
              "ALSO: UAE QUITS SUDAN QUAD * EU ACCUSES META", 2, GREY)
    pg.centre(W // 2, 998,
              "RIYADH DEBRIS INJURES 4 * GUKESH DRAWS GAME 7 * ADB $350M", 2, GREY)


def render():
    pg = Page(W, H, PAPER)
    masthead(pg)
    kpi_strip(pg)
    lead_scene(pg)
    lead_head(pg)
    story_grid(pg)
    map_band(pg)
    footer(pg)
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw.extend(pg.px[yy * W * 3:(yy + 1) * W * 3])

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = render()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes) sha256=%s" % (
        path, len(data), hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()

