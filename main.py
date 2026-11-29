#!/usr/bin/env python3
"""THE WORLD TODAY - front page of world news, Sunday 29 November 2026.

Self-contained, Python standard library only. Renders a 1024x1024 PNG
newspaper front page with an embedded 5x7 bitmap font. No Pillow, no
system fonts, no network access. Output is deterministic: running the
program twice produces byte-identical PNG files.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (252, 250, 244)
INK = (22, 22, 22)
RED = (158, 28, 28)
SLATE = (38, 48, 66)
SKY = (52, 68, 96)
GREY = (96, 94, 86)
ORANGE = (214, 110, 40)
YELLOW = (240, 200, 80)
CREAM = (235, 232, 222)
DARK = (24, 30, 44)

# ---------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits ('1' = ink).
FONT = {
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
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
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '>': ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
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
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
}


def text_w(s, scale):
    """Pixel width of a string at the given scale."""
    return len(s) * 6 * scale


def wrap(s, max_w, scale):
    """Break a string into lines that fit max_w pixels at scale."""
    words = s.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


class Canvas:
    """RGB canvas backed by a bytearray."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def _row(self, y, x0, x1, color):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, x0)
        x1 = min(self.w - 1, x1)
        if x0 > x1:
            return
        i = (y * self.w + x0) * 3
        n = x1 - x0 + 1
        self.px[i:i + 3 * n] = bytes(color) * n

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            self._row(yy, x, x + w - 1, color)

    def circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(r * r - dy * dy))
            self._row(cy + dy, cx - dx, cx + dx, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            g = FONT.get(ch)
            if g is None:
                g = FONT[" "]
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def centered(self, y, s, scale, color):
        w = text_w(s, scale) - scale
        x = (self.w - w) // 2
        self.text(x, y, s, scale, color)
        return 7 * scale

    def wrapped(self, x, y, max_w, s, scale, color, lh=None):
        if lh is None:
            lh = 7 * scale + 4
        lines = wrap(s, max_w, scale)
        for ln in lines:
            self.text(x, y, ln, scale, color)
            y += lh
        return y, len(lines)


# ---------------------------------------------------------------- png
def encode_png(w, h, px):
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xffffffff)
        return out

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- stories
# All six stories are from Saturday 28 November 2026.
LEAD_KICKER = "UKRAINE"
LEAD_HEADLINE = "Russia launches 162 drones in one night as Ukraine downs 141"
LEAD_SUMMARY = (
    "Kyiv says its air defences shot down or jammed 141 of 162 drones in a "
    "single night, while Moscow claims 1,246 Ukrainian drones downed, "
    "including more than 400 headed for the capital. Twelve people were "
    "killed in the exchanges. The figures could not be independently verified."
)

# (kicker, headline, summary)
STORIES_LEFT = [
    ("RIYADH",
     "Saudi defences stop Houthi missile aimed at Riyadh",
     "The cruise missile is the third weapon fired at Saudi Arabia in "
     "72 hours, as Houthi attacks on the kingdom go on."),
    ("ISRAEL",
     "Netanyahu offers rival's rival the top job in unity bid",
     "The prime minister proposes that Eizenkot lead first, warning of "
     "an existential danger facing the country."),
    ("TAIWAN",
     "Taiwan votes in local polls and nuclear referendum",
     "Voters choose local leaders and vote on scrapping the nuclear-free "
     "policy, as China sends 33 warplanes and eight warships around "
     "the island."),
]

STORIES_RIGHT = [
    ("USA",
     "Regulators shut United Fidelity in biggest US bank failure in three years",
     "The Indiana lender, holding 6 billion dollars, is closed by "
     "regulators. First Citizens Bank will take over its assets and deposits."),
    ("AFGHANISTAN",
     "Blast near Afghan school kills seven pupils",
     "A mining explosives store beside a secondary school in Asadabad, "
     "Kunar province, explodes, killing seven students and injuring "
     "as many as 99."),
]

NUMBERS = [
    "162 drones launched at Ukraine",
    "141 drones downed or jammed",
    "33 warplanes around Taiwan",
    "6 billion dollars in failed bank",
    "99 hurt in Afghan school blast",
]


# ---------------------------------------------------------------- drawing
def draw_scene(cv, x, y, w, h):
    """Night sky over Kyiv: stars, skyline, drones, one burst."""
    cv.rect(x, y, w, h, SLATE)
    stars = [(40, 18), (120, 30), (210, 14), (300, 26), (420, 12),
             (520, 28), (640, 16), (760, 30), (860, 14), (920, 26),
             (60, 60), (180, 70), (700, 64), (840, 58), (470, 48)]
    for sx, sy in stars:
        cv.rect(x + sx, y + sy, 2, 2, CREAM)
    buildings = [(0, 70, 60), (80, 55, 40), (150, 60, 80), (230, 45, 50),
                 (300, 70, 90), (390, 50, 55), (460, 65, 75), (550, 55, 45),
                 (620, 60, 85), (710, 48, 50), (780, 62, 70), (860, 55, 55)]
    for bx, bw, bh in buildings:
        cv.rect(x + bx, y + h - bh, bw, bh, DARK)
    # explosion burst
    cv.circle(x + 700, y + 55, 26, ORANGE)
    cv.circle(x + 700, y + 55, 14, YELLOW)
    cv.circle(x + 700, y + 55, 6, (255, 240, 200))
    # drones
    for dx, dy in [(200, 40), (330, 70), (520, 30)]:
        cv.rect(x + dx, y + dy, 18, 4, CREAM)
        cv.rect(x + dx - 2, y + dy - 4, 6, 2, CREAM)
        cv.rect(x + dx + 14, y + dy - 4, 6, 2, CREAM)
        cv.rect(x + dx - 2, y + dy + 6, 6, 2, CREAM)
        cv.rect(x + dx + 14, y + dy + 6, 6, 2, CREAM)


def draw_story(cv, x, y, w, story):
    kicker, headline, summary = story
    cv.text(x, y, kicker, 2, RED)
    y += 14 + 4
    y, _ = cv.wrapped(x, y, w, headline, 2, INK, lh=18)
    y += 4
    y, _ = cv.wrapped(x, y, w, summary, 2, INK, lh=18)
    return y


def draw_numbers(cv, x, y, w):
    h = 8 + 14 + 6 + 5 * 18 + 10
    cv.rect(x, y, w, 1, INK)
    cv.rect(x, y + h - 1, w, 1, INK)
    cv.rect(x, y, 1, h, INK)
    cv.rect(x + w - 1, y, 1, h, INK)
    yy = y + 8
    cv.text(x + 10, yy, "THE DAY IN NUMBERS", 2, RED)
    yy += 14 + 6
    for item in NUMBERS:
        cv.text(x + 10, yy, item, 2, INK)
        yy += 18
    return y + h


def build():
    cv = Canvas(W, H, PAPER)
    M = 36
    CW = W - 2 * M
    y = 30
    # masthead
    cv.centered(y, "THE WORLD TODAY", 8, INK)
    y += 56 + 10
    # date line
    cv.centered(y, "Sunday 29 November 2026", 2, RED)
    y += 14 + 10
    # rules
    cv.rect(M, y, CW, 3, INK)
    y += 3 + 3
    cv.rect(M, y, CW, 1, INK)
    y += 1 + 14
    # lead story
    cv.text(M, y, LEAD_KICKER, 2, RED)
    y += 14 + 8
    y, _ = cv.wrapped(M, y, CW, LEAD_HEADLINE, 4, INK, lh=32)
    y += 8
    y, _ = cv.wrapped(M, y, CW, LEAD_SUMMARY, 2, INK, lh=18)
    y += 12
    # illustration
    band_h = 150
    draw_scene(cv, M, y, CW, band_h)
    y += band_h + 6
    cv.text(M, y, "Night sky over Kyiv as air defences engage incoming drones.",
            1, GREY)
    y += 11 + 12
    # section header
    cv.rect(M, y, CW, 2, INK)
    y += 2 + 8
    cv.text(M, y, "MORE WORLD NEWS", 3, INK)
    y += 21 + 12
    # two columns of stories
    col_w = (CW - 24) // 2
    left_x = M
    right_x = M + col_w + 24
    y0 = y
    yl = y0
    for story in STORIES_LEFT:
        yl = draw_story(cv, left_x, yl, col_w, story)
        yl += 14
    yr = y0
    for story in STORIES_RIGHT:
        yr = draw_story(cv, right_x, yr, col_w, story)
        yr += 14
    yr = draw_numbers(cv, right_x, yr, col_w)
    # footer
    y = H - 44
    cv.rect(M, y, CW, 1, GREY)
    y += 8
    cv.centered(y, "Compiled from wire reports. Figures as reported on "
                "Saturday 28 November 2026.", 1, GREY)
    return cv


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.path.join(here, "output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "29-nov-2026-news.png")
    cv = build()
    data = encode_png(W, H, cv.px)
    with open(out_path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (out_path, len(data), W, H))


if __name__ == "__main__":
    main()
