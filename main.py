#!/usr/bin/env python3
"""Sum up 3 December 2026's world news in one image.

A pure-stdlib program: it draws a newspaper front-page poster (1024x1024)
with its own tiny rasterizer and a 5x7 bitmap font, then writes it as a PNG
with a hand-rolled encoder (zlib + struct). No network, no clock, no
randomness, no files read: two runs write byte-identical output.

The news, verified against Dec 3 2026 reporting (Berkshire Hathaway, AP,
Reuters, CNN, WSJ, Manila Times):
  1. Warren Buffett, the "Oracle of Omaha", died Dec 1 aged 96; tributes
     dominated Dec 3 coverage.
  2. Kim Jong Un's first state visit to Beijing: 21-gun salute, talks with
     Xi Jinping, heads home Dec 3.
  3. US Senate unanimously passes the Epstein Files Transparency Act II,
     sending it to President Trump (Dec 2 evening US time).
  4. India's Lok Sabha passes the Delimitation and Women's Reservation
     bills: 850 seats, 33% reserved for women.
  5. A powerful winter storm brings life-threatening floods and mudslides
     to Southern California; Brent crude tops $96 on Strait of Hormuz fears.
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 227)
PANEL = (255, 252, 242)
INK = (20, 33, 61)
INK2 = (28, 48, 90)
RED = (193, 39, 45)
GOLD = (201, 162, 39)
GOLD_D = (176, 138, 28)
TEAL = (27, 122, 110)
SLATE = (96, 116, 145)
SKIN = (233, 191, 150)
HAIR = (242, 242, 240)
WHITE = (255, 255, 255)
CREAM_LINE = (214, 204, 178)
DARK_RED = (140, 28, 34)
STORM = (52, 68, 92)
RAIN = (90, 140, 190)

# ---------------------------------------------------------------- font ----
# 5x7 bitmap font, one glyph = 7 rows of 5 bits, '#' = on.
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
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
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
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}

# Map look-alikes to plain ASCII glyphs so curly quotes/dashes render.
ALIASES = {"\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"',
           "\u2013": "-", "\u2014": "-", "\u00b7": ".", "\u00e9": "E"}


def glyph(ch):
    ch = ALIASES.get(ch, ch)
    return FONT.get(ch.upper(), FONT['?'])


def text_width(text, scale):
    return sum(6 for _ in text) * scale - scale


def draw_text(px, x, y, text, scale, color, align="left"):
    """Draw text; align left/center/right around x. Returns width drawn."""
    w = text_width(text, scale)
    if align == "center":
        x -= w // 2
    elif align == "right":
        x -= w
    cx = x
    for ch in text:
        g = glyph(ch)
        for r in range(7):
            row = g[r]
            for c in range(5):
                if row[c] == '1':
                    for dy in range(scale):
                        for dx in range(scale):
                            set_px(px, cx + c * scale + dx, y + r * scale + dy, color)
        cx += 6 * scale
    return w


def wrap(text, scale, max_w):
    """Greedy word wrap into lines fitting max_w pixels."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------- rasterizer --
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        for i in range(w * h):
            self.px[i * 3:i * 3 + 3] = bytes(bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def get(self, x, y):
        i = (y * self.w + x) * 3
        return tuple(self.px[i:i + 3])


def set_px(cv, x, y, color):
    cv.set(x, y, color)


def rect(cv, x, y, w, h, color):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            cv.set(xx, yy, color)


def frame(cv, x, y, w, h, color, t=2):
    rect(cv, x, y, w, t, color)
    rect(cv, x, y + h - t, w, t, color)
    rect(cv, x, y, t, h, color)
    rect(cv, x + w - t, y, t, h, color)


def hline(cv, x, y, w, color, t=1):
    rect(cv, x, y, w, t, color)


def vline(cv, x, y, h, color, t=1):
    rect(cv, x, y, t, h, color)


def line(cv, x0, y0, x1, y1, color, t=1):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        for a in range(t):
            for b in range(t):
                cv.set(x0 + a, y0 + b, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def disc(cv, cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
        for xx in range(cx - dx, cx + dx + 1):
            cv.set(xx, yy, color)


def ring(cv, cx, cy, r, color, t=2):
    for yy in range(cy - r - t, cy + r + t + 1):
        for xx in range(cx - r - t, cx + r + t + 1):
            d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
            if r - t < d <= r:
                cv.set(xx, yy, color)


def ellipse(cv, cx, cy, rx, ry, color):
    for yy in range(cy - ry, cy + ry + 1):
        if ry == 0:
            continue
        v = 1 - ((yy - cy) / ry) ** 2
        dx = int(rx * (v ** 0.5)) if v > 0 else 0
        for xx in range(cx - dx, cx + dx + 1):
            cv.set(xx, yy, color)


def poly(cv, pts, color):
    """Scanline fill of a simple polygon."""
    ys = [p[1] for p in pts]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                xs.append(x)
        xs.sort()
        for j in range(0, len(xs) - 1, 2):
            for x in range(int(xs[j]), int(xs[j + 1]) + 1):
                cv.set(x, y, color)


def star(cv, cx, cy, r_out, r_in, color, rot=-90):
    import math
    pts = []
    for i in range(10):
        ang = math.radians(rot + i * 36)
        r = r_out if i % 2 == 0 else r_in
        pts.append((int(cx + r * math.cos(ang)), int(cy + r * math.sin(ang))))
    poly(cv, pts, color)


def rounded_rect(cv, x, y, w, h, r, color):
    rect(cv, x + r, y, w - 2 * r, h, color)
    rect(cv, x, y + r, w, h - 2 * r, color)
    for cx, cy in ((x + r, y + r), (x + w - r - 1, y + r),
                   (x + r, y + h - r - 1), (x + w - r - 1, y + h - r - 1)):
        disc(cv, cx, cy, r, color)


# ------------------------------------------------------------------ icons --
def draw_buffett(cv, cx, cy, r):
    """Flat portrait medallion: white-haired investor in a navy suit."""
    disc(cv, cx, cy, r, GOLD)
    disc(cv, cx, cy, r - 6, INK2)
    # shoulders / suit
    poly(cv, [(cx - 78, cy + 92), (cx - 62, cy + 38), (cx - 20, cy + 28),
              (cx + 20, cy + 28), (cx + 62, cy + 38), (cx + 78, cy + 92)], INK)
    # shirt + tie
    poly(cv, [(cx - 14, cy + 30), (cx + 14, cy + 30), (cx + 8, cy + 92),
              (cx - 8, cy + 92)], WHITE)
    poly(cv, [(cx - 7, cy + 34), (cx + 7, cy + 34), (cx + 11, cy + 52),
              (cx, cy + 66), (cx - 11, cy + 52)], RED)
    # head
    disc(cv, cx, cy - 18, 46, SKIN)
    # white hair: cap over the top of the head
    for yy in range(cy - 64, cy - 30):
        dx = int((46 * 46 - (yy - (cy - 18)) ** 2) ** 0.5)
        for xx in range(cx - dx, cx + dx + 1):
            if yy <= cy - 38:
                cv.set(xx, yy, HAIR)
    # ears
    disc(cv, cx - 46, cy - 16, 7, SKIN)
    disc(cv, cx + 46, cy - 16, 7, SKIN)
    # glasses
    ring(cv, cx - 20, cy - 16, 14, INK, 3)
    ring(cv, cx + 20, cy - 16, 14, INK, 3)
    line(cv, cx - 6, cy - 16, cx + 6, cy - 16, INK, 3)
    line(cv, cx - 34, cy - 18, cx - 46, cy - 16, INK, 3)
    line(cv, cx + 34, cy - 18, cx + 46, cy - 16, INK, 3)
    # eyes, nose, smile (ends higher than the middle: a smile, not a frown)
    disc(cv, cx - 20, cy - 16, 3, INK)
    disc(cv, cx + 20, cy - 16, 3, INK)
    line(cv, cx, cy - 10, cx - 2, cy + 2, (200, 150, 110), 2)
    for a in range(-50, 51, 6):
        import math
        x = cx + int(16 * math.sin(math.radians(a)))
        y = cy + 20 - int(6 * (1 - math.cos(math.radians(a))))
        cv.set(x, y, (120, 70, 50))
        cv.set(x + 1, y, (120, 70, 50))


def draw_flags(cv, x, y, w, h):
    """China and North Korea flags side by side, with a red carpet below."""
    fw, fh = w // 2 - 8, h
    # China flag
    rect(cv, x, y, fw, fh, (222, 41, 16))
    star(cv, x + 22, y + 20, 13, 5, (255, 222, 0))
    for sx, sy in ((x + 46, y + 12), (x + 54, y + 22), (x + 52, y + 34), (x + 42, y + 40)):
        star(cv, sx, sy, 5, 2, (255, 222, 0))
    # North Korea flag
    nx = x + fw + 16
    rect(cv, nx, y, fw, 6, (0, 60, 140))
    rect(cv, nx, y + 6, fw, 4, WHITE)
    rect(cv, nx, y + 10, fw, fh - 20, (237, 28, 36))
    rect(cv, nx, y + fh - 10, fw, 4, WHITE)
    rect(cv, nx, y + fh - 6, fw, 6, (0, 60, 140))
    disc(cv, nx + fw // 2, y + fh // 2, 16, WHITE)
    star(cv, nx + fw // 2, y + fh // 2, 13, 5, (237, 28, 36))
    # red carpet
    rect(cv, x, y + fh + 8, w, 8, RED)
    rect(cv, x, y + fh + 16, w, 2, GOLD)


def draw_capitol(cv, cx, base_y, s):
    """US Capitol dome, flat style. s = scale unit in px.
    The colonnade is a solid block with light slits, so the columns read
    against the cream panel (cream columns on cream would vanish)."""
    u = s / 10.0
    # base + steps
    rect(cv, cx - int(52 * u), base_y - int(6 * u), int(104 * u), int(6 * u), INK)
    rect(cv, cx - int(44 * u), base_y - int(12 * u), int(88 * u), int(6 * u), SLATE)
    # colonnade block with slits for columns
    cw, ch = int(62 * u), int(16 * u)
    rect(cv, cx - cw // 2, base_y - int(12 * u) - ch, cw, ch, INK)
    for i in range(-2, 3):
        sx = cx + int(i * 11 * u) - 2
        rect(cv, sx, base_y - int(12 * u) - ch, 4, ch, PANEL)
    # drum + dome
    rect(cv, cx - int(18 * u), base_y - int(12 * u) - ch - int(7 * u),
         int(36 * u), int(7 * u), INK)
    top = base_y - int(12 * u) - ch - int(7 * u)
    for yy in range(top - int(20 * u), top):
        t = (yy - (top - int(20 * u))) / (20 * u)
        half = int(18 * u * (1 - t * t) ** 0.5)
        for xx in range(cx - half, cx + half + 1):
            cv.set(xx, yy, INK)
    # lantern + flag
    rect(cv, cx - 2, top - int(26 * u), 4, int(6 * u), INK)
    vline(cv, cx, top - int(36 * u), int(10 * u), INK, 2)
    poly(cv, [(cx, top - int(36 * u)), (cx + int(11 * u), top - int(33 * u)),
              (cx, top - int(30 * u))], RED)


def draw_parliament(cv, cx, base_y, s):
    """Indian parliament-style pediment building (solid block + slits)."""
    u = s / 10.0
    rect(cv, cx - int(56 * u), base_y - int(8 * u), int(112 * u), int(8 * u), INK)
    rect(cv, cx - int(48 * u), base_y - int(16 * u), int(96 * u), int(8 * u), SLATE)
    # colonnade block with slits for columns
    cw, ch = int(72 * u), int(17 * u)
    rect(cv, cx - cw // 2, base_y - int(16 * u) - ch, cw, ch, INK)
    for i in range(-2, 3):
        sx = cx + int(i * 13 * u) - 2
        rect(cv, sx, base_y - int(16 * u) - ch, 4, ch, PANEL)
    ped_top = base_y - int(16 * u) - ch
    poly(cv, [(cx - int(52 * u), ped_top),
              (cx + int(52 * u), ped_top),
              (cx, ped_top - int(24 * u))], GOLD_D)
    disc(cv, cx, ped_top - int(6 * u), int(7 * u), RED)
    # ballot box with a check
    bx, by = cx - int(84 * u), base_y - int(35 * u)
    rect(cv, bx, by, int(26 * u), int(20 * u), TEAL)
    rect(cv, bx + int(3 * u), by - int(4 * u), int(20 * u), int(4 * u), INK)
    line(cv, bx + int(5 * u), by + int(11 * u), bx + int(10 * u), by + int(16 * u), WHITE, 3)
    line(cv, bx + int(10 * u), by + int(16 * u), bx + int(22 * u), by + int(4 * u), WHITE, 3)


def draw_storm(cv, cx, base_y, s):
    """Storm cloud, rain and flood waves over a rooftop."""
    # rooftop
    poly(cv, [(cx - 58 * s // 10, base_y), (cx, base_y - 26 * s // 10),
              (cx + 58 * s // 10, base_y)], DARK_RED)
    rect(cv, cx - 46 * s // 10, base_y, 92 * s // 10, 12 * s // 10, INK2)
    # cloud
    disc(cv, cx - 34 * s // 10, base_y - 52 * s // 10, 24 * s // 10, STORM)
    disc(cv, cx, base_y - 62 * s // 10, 28 * s // 10, STORM)
    disc(cv, cx + 34 * s // 10, base_y - 52 * s // 10, 24 * s // 10, STORM)
    rect(cv, cx - 58 * s // 10, base_y - 52 * s // 10, 116 * s // 10, 14 * s // 10, STORM)
    # rain
    for i, rx in enumerate(range(-52, 56, 13)):
        line(cv, cx + rx * s // 10, base_y - 34 * s // 10,
             cx + (rx - 6) * s // 10, base_y - 18 * s // 10, RAIN, 2)
    # flood waves
    for wy in (base_y + 18 * s // 10, base_y + 30 * s // 10):
        for wx in range(cx - 58 * s // 10, cx + 58 * s // 10, 16):
            line(cv, wx, wy, wx + 8 * s // 10, wy, TEAL, 2)
            line(cv, wx + 8 * s // 10, wy, wx + 12 * s // 10, wy - 3 * s // 10, TEAL, 2)


def tag(cv, x, y, text, color):
    """Small filled tag chip with white text; returns its width."""
    pad = 10
    w = text_width(text, 2) + pad * 2
    rounded_rect(cv, x, y, w, 26, 4, color)
    draw_text(cv, x + pad, y + 6, text, 2, WHITE)
    return w


# ------------------------------------------------------------------ layout --
def build():
    cv = Canvas(W, H, PAPER)
    # outer double border
    frame(cv, 8, 8, W - 16, H - 16, INK, 3)
    frame(cv, 16, 16, W - 32, H - 32, RED, 1)

    # ---- masthead ----
    draw_text(cv, W // 2, 34, "THE WORLD IN ONE IMAGE", 2, RED, "center")
    draw_text(cv, W // 2, 56, "3 DECEMBER 2026", 7, INK, "center")
    draw_text(cv, W // 2, 112, "THURSDAY'S WORLD NEWS, AT A GLANCE", 2, INK2, "center")
    hline(cv, 32, 140, W - 64, INK, 3)
    hline(cv, 32, 146, W - 64, RED, 1)

    # ---- lead story: Buffett ----
    ly, lh = 158, 236
    rect(cv, 28, ly, W - 56, lh, PANEL)
    frame(cv, 28, ly, W - 56, lh, INK, 2)
    tag(cv, 44, ly + 12, "OBITUARY - THE LEAD STORY", RED)
    draw_text(cv, 44, ly + 52, "ORACLE OF OMAHA", 5, INK)
    draw_text(cv, 44, ly + 92, "DIES AT 96", 5, RED)
    hline(cv, 44, ly + 136, 420, GOLD, 3)
    deck = ["WARREN BUFFETT, 1930-2026.",
            "BERKSHIRE HATHAWAY'S CHAIRMAN",
            "EMERITUS. THE WORLD'S MOST",
            "ADMIRED INVESTOR. TRIBUTES",
            "POUR IN FROM EVERY MARKET."]
    yy = ly + 148
    for ln in deck:
        draw_text(cv, 44, yy, ln, 2, INK2)
        yy += 17
    draw_buffett(cv, 800, ly + 108, 92)
    draw_text(cv, 800, ly + 208, "1930 - 2026", 2, INK, "center")

    # ---- row 2: Beijing | Washington ----
    ry, rh = 410, 258
    pw = (W - 56 - 16) // 2
    # Beijing panel
    bx, by = 28, ry
    rect(cv, bx, by, pw, rh, PANEL)
    frame(cv, bx, by, pw, rh, INK, 2)
    tag(cv, bx + 14, by + 12, "BEIJING", DARK_RED)
    draw_text(cv, bx + 14, by + 50, "XI ROLLS OUT RED", 4, INK)
    draw_text(cv, bx + 14, by + 82, "CARPET FOR KIM", 4, INK)
    hline(cv, bx + 14, by + 118, pw - 28, GOLD, 2)
    draw_text(cv, bx + 14, by + 130, "KIM JONG UN'S FIRST STATE", 2, INK2)
    draw_text(cv, bx + 14, by + 147, "VISIT. TWO DAYS OF TALKS,", 2, INK2)
    draw_text(cv, bx + 14, by + 164, "THEN HOME BY TRAIN.", 2, INK2)
    draw_flags(cv, bx + 14, by + 190, pw - 28, 44)
    # Washington panel
    wx = bx + pw + 16
    rect(cv, wx, by, pw, rh, PANEL)
    frame(cv, wx, by, pw, rh, INK, 2)
    tag(cv, wx + 14, by + 12, "WASHINGTON", INK2)
    draw_text(cv, wx + 14, by + 50, "EPSTEIN BILL", 4, INK)
    draw_text(cv, wx + 14, by + 82, "TO TRUMP", 4, RED)
    hline(cv, wx + 14, by + 118, pw - 28, GOLD, 2)
    draw_text(cv, wx + 14, by + 130, "SENATE SENDS IT", 2, INK2)
    draw_text(cv, wx + 14, by + 147, "UNANIMOUSLY. VICTIMS", 2, INK2)
    draw_text(cv, wx + 14, by + 164, "AND STATES CAN SUE", 2, INK2)
    draw_text(cv, wx + 14, by + 181, "FOR THE FILES.", 2, INK2)
    draw_capitol(cv, wx + pw // 2, by + 252, 7)

    # ---- row 3: New Delhi | California ----
    ry2, rh2 = 684, 258
    # New Delhi panel
    dx, dy = 28, ry2
    rect(cv, dx, dy, pw, rh2, PANEL)
    frame(cv, dx, dy, pw, rh2, INK, 2)
    tag(cv, dx + 14, dy + 12, "NEW DELHI", TEAL)
    draw_text(cv, dx + 14, dy + 50, "INDIA: 850 SEATS,", 4, INK)
    draw_text(cv, dx + 14, dy + 82, "33% FOR WOMEN", 4, INK)
    hline(cv, dx + 14, dy + 118, pw - 28, GOLD, 2)
    draw_text(cv, dx + 14, dy + 130, "LOK SABHA PASSES", 2, INK2)
    draw_text(cv, dx + 14, dy + 147, "DELIMITATION AND WOMEN'S", 2, INK2)
    draw_text(cv, dx + 14, dy + 164, "RESERVATION BILLS.", 2, INK2)
    draw_parliament(cv, dx + pw // 2 + 30, dy + 252, 8)
    # California panel
    cx0 = dx + pw + 16
    rect(cv, cx0, dy, pw, rh2, PANEL)
    frame(cv, cx0, dy, pw, rh2, INK, 2)
    tag(cv, cx0 + 14, dy + 12, "CALIFORNIA - MARKETS", STORM)
    draw_text(cv, cx0 + 14, dy + 50, "STORM FLOODS", 4, INK)
    draw_text(cv, cx0 + 14, dy + 82, "CALIFORNIA", 4, INK)
    hline(cv, cx0 + 14, dy + 118, pw - 28, GOLD, 2)
    draw_text(cv, cx0 + 14, dy + 130, "LIFE-THREATENING RAIN", 2, INK2)
    draw_text(cv, cx0 + 14, dy + 147, "AND MUDSLIDES HIT", 2, INK2)
    draw_text(cv, cx0 + 14, dy + 164, "THE SOUTH. OIL ABOVE $96.", 2, INK2)
    draw_storm(cv, cx0 + pw // 2, dy + 236, 6)

    # ---- footer ----
    hline(cv, 32, 958, W - 64, INK, 2)
    draw_text(cv, W // 2, 970, "DRAWN FROM DEC 3 REPORTS: AP - REUTERS - CNN - WSJ", 2, INK2, "center")
    return cv


# -------------------------------------------------------------------- png --
def png_bytes(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        c += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return c

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + chunk(b"IEND", b""))


def main():
    cv = build()
    data = png_bytes(cv)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), cv.w, cv.h))


if __name__ == "__main__":
    main()
