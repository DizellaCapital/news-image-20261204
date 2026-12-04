#!/usr/bin/env python3
"""THE WORLD TODAY - front page for Friday 4 December 2026.

Draws a one-page newspaper front page (1024x1024 PNG) summing up the
world's news of 4 December 2026, using only the Python standard library.
Writes exactly one file: $MAKEFUN_OUTPUT_DIR/entry.png.

Layout: navy masthead, drawn Kyiv lead scene, giant lead headline,
two-line deck, six story boxes, an ALSO strip, footer. Every fact on
the page was verified from live news sources on 4 December 2026.
Deterministic: same bytes on every run.
"""

import hashlib
import os
import struct
import sys
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 227)
INK = (22, 22, 22)
NAVY = (18, 32, 62)
NAVY2 = (26, 46, 88)
NAVY3 = (42, 66, 104)
RED = (176, 30, 30)
GOLD = (214, 164, 32)
WHITE = (255, 255, 255)
GREY = (96, 92, 84)
LIGHT = (216, 210, 196)
BORDER = (198, 188, 168)
SMOKE = (150, 148, 140)
FIRE = (232, 110, 30)
DARKBLD = (16, 27, 48)

# 5x7 bitmap font, uppercase + digits + punctuation. Rows are strings
# of '1' (filled) and '0' (empty), top to bottom.
FONT = {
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


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def line(self, x0, y0, x1, y1, c, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for ty in range(thick):
                for tx in range(thick):
                    self.set(x0 + tx, y0 + ty, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def poly(self, pts, c):
        # scanline fill
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self.set(x, y, c)

    def text_width(self, s, scale):
        return sum((6 if ch != ' ' else 6) * scale for ch in s) - scale

    def glyph(self, x, y, ch, scale, c):
        rows = FONT.get(ch)
        if rows is None:
            return
        for r, row in enumerate(rows):
            for col, bit in enumerate(row):
                if bit == '1':
                    self.rect(x + col * scale, y + r * scale, scale, scale, c)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            self.glyph(cx, y, ch, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, cx, y, s, scale, c):
        w = self.text_width(s, scale)
        return self.text(cx - w // 2, y, s, scale, c)

    def wrap(self, s, scale, max_w):
        lines = []
        for raw in s.split('\n'):
            words = raw.split(' ')
            cur = ''
            for word in words:
                trial = (cur + ' ' + word).strip()
                if self.text_width(trial, scale) <= max_w or not cur:
                    cur = trial
                else:
                    lines.append(cur)
                    cur = word
            if cur:
                lines.append(cur)
        return lines


def draw_masthead(cv):
    cv.rect(0, 0, W, 112, NAVY)
    cv.text_center(W // 2, 10, "THE WORLD TODAY", 9, WHITE)
    cv.text_center(W // 2, 82, "FRIDAY 4 DECEMBER 2026", 3, GOLD)
    cv.rect(0, 112, W, 6, RED)


def draw_lead_scene(cv):
    x0, y0, w, h = 24, 128, 976, 180
    # dusk sky bands
    cv.rect(x0, y0, w, 60, NAVY)
    cv.rect(x0, y0 + 60, w, 60, NAVY2)
    cv.rect(x0, y0 + 120, w, 60, NAVY3)
    # stars
    for sx, sy in [(80, 146), (180, 140), (300, 154), (700, 144), (820, 150),
                   (920, 138), (60, 186), (940, 196), (420, 144), (560, 152)]:
        cv.rect(sx, sy, 3, 3, WHITE)
    # far skyline silhouettes with lit windows
    for bx, bw, bh in [(40, 70, 90), (130, 56, 115), (205, 80, 75),
                       (700, 64, 105), (790, 76, 85), (890, 60, 115)]:
        cv.rect(x0 + bx, y0 + h - bh - 8, bw, bh, DARKBLD)
        for wy in range(y0 + h - bh + 6, y0 + h - 12, 16):
            for wx in range(x0 + bx + 8, x0 + bx + bw - 8, 16):
                if (wx * 7 + wy * 13) % 5 < 2:
                    cv.rect(wx, wy, 4, 5, GOLD)
    # damaged shopping mall, centre
    mx, my, mw, mh = 300, 210, 420, 90
    cv.rect(mx, my, mw, mh, LIGHT)
    # broken roofline: jagged dark slabs
    cv.poly([(mx, my), (mx + 90, my - 18), (mx + 150, my + 2),
             (mx + 210, my - 20), (mx + 290, my - 4), (mx + 350, my - 16),
             (mx + mw, my), (mx + mw, my + 14), (mx, my + 14)], (38, 38, 38))
    # fire glow at two roof breaks
    cv.poly([(mx + 96, my - 16), (mx + 118, my - 38), (mx + 140, my - 16)], FIRE)
    cv.poly([(mx + 216, my - 18), (mx + 238, my - 40), (mx + 260, my - 18)], FIRE)
    cv.circle(mx + 118, my - 28, 6, (255, 190, 60))
    cv.circle(mx + 238, my - 30, 6, (255, 190, 60))
    # smoke plumes
    for cx, cy, r in [(mx + 118, my - 46, 12), (mx + 132, my - 60, 14),
                      (mx + 238, my - 48, 11), (mx + 252, my - 62, 13),
                      (mx + 150, my - 68, 9)]:
        cv.circle(cx, cy, r, SMOKE)
        cv.circle(cx - 3, cy - 3, r - 5, (170, 168, 160))
    # mall sign band
    cv.rect(mx, my + 18, mw, 20, NAVY)
    cv.text(mx + 14, my + 22, "SHOPPING MALL", 2, WHITE)
    # shattered shopfront windows
    for wx in range(mx + 14, mx + mw - 30, 52):
        cv.rect(wx, my + 46, 38, 30, (30, 30, 34))
        cv.line(wx, my + 46, wx + 38, my + 76, (120, 120, 120), 1)
        cv.line(wx + 38, my + 46, wx, my + 76, (120, 120, 120), 1)
    # debris on the ground
    for dx, dy, dw in [(mx + 20, my + mh - 6, 26), (mx + 120, my + mh - 5, 34),
                       (mx + 260, my + mh - 8, 22), (mx + 350, my + mh - 5, 30)]:
        cv.poly([(dx, my + mh), (dx + dw // 2, dy - 9), (dx + dw, my + mh)], (90, 86, 78))
    # street
    cv.rect(x0, y0 + h - 8, w, 8, (24, 24, 24))
    # rescue figures, right side
    for fx, helmet in [(760, FIRE), (820, FIRE), (880, RED)]:
        cv.circle(fx + 8, 266, 6, (232, 195, 158))          # head
        cv.poly([(fx + 2, 261), (fx + 14, 261), (fx + 14, 266), (fx + 2, 266)], helmet)  # helmet
        cv.rect(fx, 274, 16, 22, (232, 110, 30))             # hi-vis body
        cv.rect(fx - 2, 296, 5, 8, INK)                      # legs
        cv.rect(fx + 13, 296, 5, 8, INK)
    # stretcher carried by two figures
    cv.rect(742, 290, 66, 4, (200, 60, 40))
    cv.rect(742, 284, 66, 4, (200, 60, 40))
    # first-aid post sign
    cv.rect(920, 222, 44, 44, WHITE)
    cv.rect(938, 229, 10, 30, RED)
    cv.rect(927, 240, 32, 10, RED)
    # caption chip
    cv.rect(x0 + 12, y0 + h - 28, 170, 22, (12, 20, 38))
    cv.text(x0 + 22, y0 + h - 23, "OBOLON, KYIV", 2, WHITE)


def draw_headline(cv):
    cv.text_center(W // 2, 318, "KYIV MALL HIT", 10, INK)
    cv.text_center(W // 2, 394, "- 4 KILLED", 10, RED)
    cv.text_center(W // 2, 474, "RUSSIAN STRIKE HITS A SHOPPING CENTRE IN OBOLON", 3, INK)
    deck2 = ("THIRD STRAIGHT DAY OF DAYTIME ATTACKS. 4 KILLED, 12 WOUNDED, "
             "20 IN HOSPITAL.")
    lines = cv.wrap(deck2, 3, 976)
    y = 500
    for ln in lines:
        cv.text_center(W // 2, y, ln, 3, GREY)
        y += 26
    cv.rect(24, 558, 976, 3, INK)


def box(cv, x, y, w, h, color, kicker, head, body):
    head = head.upper()
    body = body.upper()
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, h, BORDER)  # border frame via outline trick below
    cv.rect(x + 1, y + 1, w - 2, h - 2, WHITE)
    cv.rect(x, y, w, 26, color)
    cv.text(x + 10, y + 6, kicker, 2, WHITE)
    lines = cv.wrap(head, 3, w - 20)
    yy = y + 34
    for ln in lines:
        cv.text(x + 10, yy, ln, 3, INK)
        yy += 24
    blines = cv.wrap(body, 2, w - 20)
    for ln in blines:
        cv.text(x + 10, yy + 2, ln, 2, GREY)
        yy += 17


def draw_grid(cv):
    bw, bh, gap = 312, 150, 20
    x0, y0 = 24, 570
    boxes = [
        ((18, 32, 62), "GAZA - MIDDLE EAST", "500 TROOPS FOR GAZA IN 60 DAYS",
         "Jeffers: first troops to Rafah. Deals with Morocco, Kosovo, Albania."),
        ((140, 40, 40), "INDONESIA", "AT LEAST 38 DEAD IN PAPUA",
         "Violence after independence protests. 80 hurt, 9,172 flee homes."),
        ((190, 110, 20), "CLIMATE", "STRONGEST EL NINO ON RECORD",
         "Peak in Dec-Jan. Seas 3.8C above normal. Nov first month past 2C."),
        ((30, 110, 70), "INDIA", "INDIA PASSES 3 LANDMARK BILLS",
         "Women's reservation bill passes. 33% of seats for women."),
        ((20, 120, 120), "TURKEY", "QUAKE 5.5 SHAKES TURKEY",
         "Corum tremor felt in Ankara. Depth 12 km. Aftershock 3.8. No casualties."),
        ((120, 110, 30), "AFRICA", "UN SEEKS $2.8BN TO FIGHT FAMINE",
         "Guterres: famine signs flashing red in Sudan, South Sudan, Somalia."),
    ]
    for i, (color, kicker, head, body) in enumerate(boxes):
        bx = x0 + (i % 3) * (bw + gap)
        by = y0 + (i // 3) * (bh + gap)
        box(cv, bx, by, bw, bh, color, kicker, head, body)


def draw_also(cv):
    y = 894
    cv.rect(24, y, 976, 56, NAVY)
    cv.text(40, y + 8, "ALSO", 3, GOLD)
    line1 = "NEPAL TOLL 5,366 * 24 KILLED ACROSS UKRAINE * GUKESH DRAWS GAME 7"
    line2 = "EU ACCUSES META * RIYADH DEBRIS INJURES 4 * NIKKEI 61,767 +0.22%"
    cv.text(140, y + 8, line1, 2, WHITE)
    cv.text(140, y + 30, line2, 2, WHITE)


def draw_footer(cv):
    cv.text_center(W // 2, 962, "THE WORLD TODAY - FRIDAY 4 DECEMBER 2026 - ONE DAY, ONE PAGE", 2, GREY)


def build_png():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_lead_scene(cv)
    draw_headline(cv)
    draw_grid(cv)
    draw_also(cv)
    draw_footer(cv)
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(cv.px[y * W * 3:(y + 1) * W * 3])

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = build_png()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes) sha256=%s" % (
        path, len(data), hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()
