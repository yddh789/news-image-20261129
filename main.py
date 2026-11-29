#!/usr/bin/env python3
"""THE WORLD TODAY -- Sunday 29 November 2026.

A 1024x1024 newspaper front page drawn with the Python standard library
only. Every letter is drawn from an embedded 5x7 bitmap font and the PNG
is encoded by hand (zlib + struct). No Pillow, no system fonts, no network
access. Running it twice produces byte-identical output.

    python3 main.py
    -> output/29-nov-2026-news.png

All six stories are from Saturday 28 November 2026.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# ------------------------------------------------------------------ font ---
# 5x7 bitmap font. Each glyph is 7 rows of 5 cells; '#' is ink, '.' blank.
# Only the characters the page needs are defined; anything else draws as
# a blank space.
FONT = {
    'A': (" .###. ",
          " #...# ",
          " #...# ",
          " ##### ",
          " #...# ",
          " #...# ",
          " #...# "),
    'B': (" ####. ",
          " #...# ",
          " #...# ",
          " ####. ",
          " #...# ",
          " #...# ",
          " ####. "),
    'C': (" .#### ",
          " #.... ",
          " #.... ",
          " #.... ",
          " #.... ",
          " #.... ",
          " .#### "),
    'D': (" ####. ",
          " #...# ",
          " #...# ",
          " #...# ",
          " #...# ",
          " #...# ",
          " ####. "),
    'E': (" ##### ",
          " #.... ",
          " #.... ",
          " ####. ",
          " #.... ",
          " #.... ",
          " ##### "),
    'F': (" ##### ",
          " #.... ",
          " #.... ",
          " ####. ",
          " #.... ",
          " #.... ",
          " #.... "),
    'G': (" .#### ",
          " #.... ",
          " #.... ",
          " #.### ",
          " #...# ",
          " #...# ",
          " .###. "),
    'H': (" #...# ",
          " #...# ",
          " #...# ",
          " ##### ",
          " #...# ",
          " #...# ",
          " #...# "),
    'I': (" .###. ",
          " ..#.. ",
          " ..#.. ",
          " ..#.. ",
          " ..#.. ",
          " ..#.. ",
          " .###. "),
    'J': (" ..### ",
          " ...#. ",
          " ...#. ",
          " ...#. ",
          " ...#. ",
          " #..#. ",
          " .##.. "),
    'K': (" #...# ",
          " #..#. ",
          " #.#.. ",
          " ##... ",
          " #.#.. ",
          " #..#. ",
          " #...# "),
    'L': (" #.... ",
          " #.... ",
          " #.... ",
          " #.... ",
          " #.... ",
          " #.... ",
          " ##### "),
    'M': (" #...# ",
          " ##.## ",
          " #.#.# ",
          " #.#.# ",
          " #...# ",
          " #...# ",
          " #...# "),
    'N': (" #...# ",
          " ##..# ",
          " #.#.# ",
          " #..## ",
          " #...# ",
          " #...# ",
          " #...# "),
    'O': (" .###. ",
          " #...# ",
          " #...# ",
          " #...# ",
          " #...# ",
          " #...# ",
          " .###. "),
    'P': (" ####. ",
          " #...# ",
          " #...# ",
          " ####. ",
          " #.... ",
          " #.... ",
          " #.... "),
    'Q': (" .###. ",
          " #...# ",
          " #...# ",
          " #...# ",
          " #.#.# ",
          " #..#. ",
          " .##.# "),
    'R': (" ####. ",
          " #...# ",
          " #...# ",
          " ####. ",
          " #.#.. ",
          " #..#. ",
          " #...# "),
    'S': (" .#### ",
          " #.... ",
          " #.... ",
          " .###. ",
          " ....# ",
          " ....# ",
          " ####. "),
    'T': (" ##### ",
          " ..#.. ",
          " ..#.. ",
          " ..#.. ",
          " ..#.. ",
          " ..#.. ",
          " ..#.. "),
    'U': (" #...# ",
          " #...# ",
          " #...# ",
          " #...# ",
          " #...# ",
          " #...# ",
          " .###. "),
    'V': (" #...# ",
          " #...# ",
          " #...# ",
          " #...# ",
          " #...# ",
          " .#.#. ",
          " ..#.. "),
    'W': (" #...# ",
          " #...# ",
          " #...# ",
          " #.#.# ",
          " #.#.# ",
          " ##.## ",
          " #...# "),
    'X': (" #...# ",
          " #...# ",
          " .#.#. ",
          " ..#.. ",
          " .#.#. ",
          " #...# ",
          " #...# "),
    'Y': (" #...# ",
          " #...# ",
          " .#.#. ",
          " ..#.. ",
          " ..#.. ",
          " ..#.. ",
          " ..#.. "),
    'Z': (" ##### ",
          " ....# ",
          " ...#. ",
          " ..#.. ",
          " .#... ",
          " #.... ",
          " ##### "),
    '0': (" .###. ",
          " #..## ",
          " #.#.# ",
          " ##..# ",
          " #...# ",
          " #...# ",
          " .###. "),
    '1': (" ..#.. ",
          " .##.. ",
          " ..#.. ",
          " ..#.. ",
          " ..#.. ",
          " ..#.. ",
          " .###. "),
    '2': (" .###. ",
          " #...# ",
          " ....# ",
          " ...#. ",
          " ..#.. ",
          " .#... ",
          " ##### "),
    '3': (" ####. ",
          " ....# ",
          " ....# ",
          " .###. ",
          " ....# ",
          " ....# ",
          " ####. "),
    '4': (" ...#. ",
          " ..##. ",
          " .#.#. ",
          " #..#. ",
          " ##### ",
          " ...#. ",
          " ...#. "),
    '5': (" ##### ",
          " #.... ",
          " ####. ",
          " ....# ",
          " ....# ",
          " #...# ",
          " .###. "),
    '6': (" .###. ",
          " #.... ",
          " #.... ",
          " ####. ",
          " #...# ",
          " #...# ",
          " .###. "),
    '7': (" ##### ",
          " ....# ",
          " ...#. ",
          " ...#. ",
          " ..#.. ",
          " ..#.. ",
          " ..#.. "),
    '8': (" .###. ",
          " #...# ",
          " #...# ",
          " .###. ",
          " #...# ",
          " #...# ",
          " .###. "),
    '9': (" .###. ",
          " #...# ",
          " #...# ",
          " .#### ",
          " ....# ",
          " ....# ",
          " .###. "),
    ' ': (" ..... ",
          " ..... ",
          " ..... ",
          " ..... ",
          " ..... ",
          " ..... ",
          " ..... "),
    '.': (" ..... ",
          " ..... ",
          " ..... ",
          " ..... ",
          " ..... ",
          " ..... ",
          " .##.. "),
    ',': (" ..... ",
          " ..... ",
          " ..... ",
          " ..... ",
          " ..... ",
          " .##.. ",
          " .#... "),
    ':': (" ..... ",
          " .##.. ",
          " .##.. ",
          " ..... ",
          " .##.. ",
          " .##.. ",
          " ..... "),
    ';': (" ..... ",
          " .##.. ",
          " .##.. ",
          " ..... ",
          " .##.. ",
          " .##.. ",
          " .#... "),
    '-': (" ..... ",
          " ..... ",
          " ..... ",
          " .###. ",
          " ..... ",
          " ..... ",
          " ..... "),
    '/': (" ....# ",
          " ....# ",
          " ...#. ",
          " ..#.. ",
          " .#... ",
          " #.... ",
          " #.... "),
    '(': (" ...## ",
          " ..#.. ",
          " .#... ",
          " .#... ",
          " .#... ",
          " ..#.. ",
          " ...## "),
    ')': (" ##... ",
          " ..#.. ",
          " ...#. ",
          " ...#. ",
          " ...#. ",
          " ..#.. ",
          " ##... "),
    "'": (" ..#.. ",
          " ..#.. ",
          " .#... ",
          " ..... ",
          " ..... ",
          " ..... ",
          " ..... "),
    '"': (" .#.#. ",
          " .#.#. ",
          " ..... ",
          " ..... ",
          " ..... ",
          " ..... ",
          " ..... "),
    '%': (" ##..# ",
          " ##.#. ",
          " ...#. ",
          " ..#.. ",
          " .#... ",
          " #.##. ",
          " #..## "),
    '+': (" ..... ",
          " ..#.. ",
          " ..#.. ",
          " .###. ",
          " ..#.. ",
          " ..#.. ",
          " ..... "),
    '=': (" ..... ",
          " ..... ",
          " .###. ",
          " ..... ",
          " .###. ",
          " ..... ",
          " ..... "),
    '!': (" ..#.. ",
          " ..#.. ",
          " ..#.. ",
          " ..#.. ",
          " ..#.. ",
          " ..... ",
          " ..#.. "),
    '?': (" .###. ",
          " #...# ",
          " ....# ",
          " ...#. ",
          " ..#.. ",
          " ..... ",
          " ..#.. "),
    '$': (" ..#.. ",
          " .#### ",
          " #.#.. ",
          " .###. ",
          " ..#.# ",
          " ####. ",
          " ..#.. "),
    '&': (" .##.. ",
          " #..#. ",
          " #.#.. ",
          " .#... ",
          " #.#.# ",
          " #..#. ",
          " .##.# "),
}

# Strip the padding spaces I typed for readability: glyphs are 5 wide.
FONT = {ch: tuple(row.strip()[:5].ljust(5, '.') for row in rows)
        for ch, rows in FONT.items()}

# ---------------------------------------------------------------- canvas ---
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
INK = (30, 30, 30)
GREY = (110, 110, 110)
RULE = (60, 60, 60)
NIGHT = (12, 18, 52)
NIGHT_DEEP = (6, 9, 28)
MOON = (235, 228, 190)
STAR = (220, 225, 255)
WINDOW = (255, 205, 90)
BEAM = (90, 115, 190)
RED = (200, 40, 40)


class Canvas:
    """An RGB canvas backed by a flat bytearray."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def hline(self, x, y, w, color, thick=1):
        self.fill_rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.fill_rect(x, y, thick, h, color)

    def rect(self, x, y, w, h, color, thick=1):
        self.hline(x, y, w, color, thick)
        self.hline(x, y + h - thick, w, color, thick)
        self.vline(x, y, h, color, thick)
        self.vline(x + w - thick, y, h, color, thick)

    def line(self, x0, y0, x1, y1, color):
        """Bresenham line, deterministic."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            half = int(math.sqrt(max(0, r * r - (yy - cy) ** 2)))
            self.hline(cx - half, yy, half * 2 + 1, color)


# -------------------------------------------------------------------- text ---
def text_width(text, scale):
    """Pixel width of text drawn at the given scale (6 px per glyph)."""
    return len(text) * 6 * scale


def draw_text(cv, x, y, text, scale, color):
    """Draw upper-case text; glyphs are 5x7 cells scaled by `scale`."""
    cx = x
    for ch in text.upper():
        glyph = FONT.get(ch, FONT[' '])
        for row, line in enumerate(glyph):
            for col, cell in enumerate(line):
                if cell == '#':
                    cv.fill_rect(cx + col * scale, y + row * scale,
                                 scale, scale, color)
        cx += 6 * scale
    return cx


def draw_text_centered(cv, cx, y, text, scale, color):
    draw_text(cv, cx - text_width(text, scale) // 2, y, text, scale, color)


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, text, scale, max_width, color, leading):
    """Draw a wrapped paragraph; returns the y just below the last line."""
    for line in wrap_text(text, scale, max_width):
        draw_text(cv, x, y, line, scale, color)
        y += leading
    return y


# --------------------------------------------------------------------- png ---
def _chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    out += struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    return out


def save_png(path, cv):
    """Encode the canvas as an RGB PNG (filter 0 on every scanline)."""
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n"
           + _chunk(b"IHDR", ihdr)
           + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ------------------------------------------------------------- illustration --
def _lcg(seed):
    """Tiny deterministic pseudo-random generator (fixed seed, no `random`)."""
    state = seed & 0x7fffffff
    while True:
        state = (1103515245 * state + 12345) & 0x7fffffff
        yield state


def draw_kyiv_night(cv, x, y, w, h):
    """Night sky over Kyiv: stars, moon, skyline, drones, searchlights."""
    cv.fill_rect(x, y, w, h, NIGHT)
    # Stars: fixed-seed LCG so the picture is identical on every run.
    rnd = _lcg(20261128)
    for _ in range(110):
        sx = x + next(rnd) % (w - 4) + 2
        sy = y + next(rnd) % int(h * 0.62) + 2
        bright = next(rnd) % 3
        if bright == 0:
            cv.fill_rect(sx, sy, 2, 2, STAR)
        else:
            cv.set(sx, sy, STAR)
    # Moon, upper right.
    cv.disc(x + w - 95, y + 42, 26, MOON)
    cv.disc(x + w - 104, y + 36, 22, NIGHT)  # bite taken out: crescent
    # Searchlight beams rising from the rooftops, each from its own base.
    base_y = y + h - 34
    for base_x, tip_x, tip_y in ((x + 150, x + 110, y + 18),
                                 (x + 430, x + 470, y + 8),
                                 (x + 700, x + 660, y + 26)):
        cv.line(base_x, base_y, tip_x, tip_y, BEAM)
        cv.line(base_x + 1, base_y, tip_x + 1, tip_y, BEAM)
    # Skyline silhouettes along the bottom, with lit windows.
    rnd = _lcg(1129)
    bx = x
    while bx < x + w - 30:
        bw = 34 + next(rnd) % 46
        bh = 26 + next(rnd) % 58
        cv.fill_rect(bx, base_y - bh, bw, bh + 34, NIGHT_DEEP)
        for wy in range(base_y - bh + 6, base_y - 4, 11):
            for wx in range(bx + 5, bx + bw - 5, 12):
                if next(rnd) % 3 == 0:
                    cv.fill_rect(wx, wy, 3, 4, WINDOW)
        bx += bw + 4
    # Drones: small bright dots with short trails, one red navigation light.
    drones = [(x + 120, y + 52), (x + 260, y + 34), (x + 380, y + 66),
              (x + 540, y + 30), (x + 660, y + 58), (x + 790, y + 40)]
    for dx, dy in drones:
        cv.line(dx - 14, dy + 3, dx, dy, STAR)
        cv.fill_rect(dx, dy, 3, 3, WHITE)
    cv.fill_rect(drones[2][0] + 5, drones[2][1], 2, 2, RED)
    # Flak bursts: small plus-shaped sparkles where air defences fired.
    for bx, by in ((x + 200, y + 44), (x + 480, y + 72),
                   (x + 610, y + 26), (x + 830, y + 84)):
        cv.hline(bx - 4, by, 9, (255, 220, 130))
        cv.vline(bx, by - 4, 9, (255, 220, 130))
        cv.set(bx - 3, by - 3, (255, 220, 130))
        cv.set(bx + 3, by - 3, (255, 220, 130))
        cv.set(bx - 3, by + 3, (255, 220, 130))
        cv.set(bx + 3, by + 3, (255, 220, 130))
    # Tracer fire climbing from the rooftops toward the drones.
    for tx, ty in ((x + 210, y + 96), (x + 470, y + 100),
                   (x + 640, y + 92)):
        cv.line(tx, base_y, tx + 6, ty, (255, 180, 80))
        cv.line(tx + 2, base_y, tx + 8, ty, (255, 180, 80))
    # Caption inside the picture, bottom left.
    draw_text(cv, x + 10, y + h - 20, "KYIV UNDER A NIGHT SKY",
              1, (200, 205, 235))


# ------------------------------------------------------------------- layout --
MX = 36                      # left/right margin
CW = W - 2 * MX              # content width: 952

STORIES = [
    ("RIYADH", "MISSILE AT RIYADH DOWNED",
     "SAUDI DEFENCES SHOT DOWN A HOUTHI CRUISE MISSILE AIMED AT RIYADH, "
     "THE THIRD ATTACK ON THE KINGDOM IN 72 HOURS."),
    ("ISRAEL", "EIZENKOT TO LEAD FIRST",
     "NETANYAHU PROPOSED EIZENKOT LEAD A UNITY GOVERNMENT FIRST, "
     "CITING EXISTENTIAL DANGER."),
    ("TAIWAN", "TAIWAN VOTES, JETS CIRCLE",
     "VOTERS IN 22 COUNTIES AND CITIES VOTED IN LOCAL ELECTIONS AND A "
     "NUCLEAR REFERENDUM AS 33 WARPLANES CIRCLED."),
    ("USA", "A $6BN BANK FAILURE",
     "REGULATORS CLOSED UNITED FIDELITY BANK OF INDIANA, WITH $6 BILLION "
     "IN ASSETS. FIRST CITIZENS WILL TAKE OVER."),
    ("AFGHANISTAN", "SCHOOL BLAST KILLS SEVEN",
     "AN EXPLOSIVES STORE BESIDE A SCHOOL IN ASADABAD, KUNAR, EXPLODED, "
     "KILLING SEVEN PUPILS AND INJURING 99."),
]

LEAD_BODY = ("RUSSIA LAUNCHED 162 DRONES AT UKRAINE IN A SINGLE NIGHT; "
             "KYIV SAID 141 WERE SHOT DOWN OR JAMMED. MOSCOW CLAIMED "
             "1,246 UKRAINIAN DRONES DOWNED, A FIGURE NOT INDEPENDENTLY "
             "VERIFIED. TWELVE PEOPLE WERE KILLED.")

NUMBERS = [
    ("162", "DRONES LAUNCHED"),
    ("141", "SHOT DOWN"),
    ("33", "WARPLANES"),
    ("7", "PUPILS KILLED"),
]

FOOTER = ("SOURCES: UKRAINIAN AIR FORCE AND RUSSIAN DEFENCE MINISTRY "
          "STATEMENTS, SAUDI DEFENCE STATEMENTS, ISRAELI PRESS, TAIWAN "
          "ELECTION AUTHORITIES AND DEFENCE MINISTRY, US REGULATORS AND "
          "THE FDIC, AND LOCAL OFFICIALS IN KUNAR, VIA WIRE REPORTS. ALL "
          "STORIES FROM SATURDAY 28 NOVEMBER 2026.")


def draw_column_story(cv, x, y, w, kicker, headline, body):
    """One small story: kicker, headline, wrapped body. Returns next y."""
    draw_text(cv, x, y, kicker, 2, RED)
    y += 18
    y = draw_para(cv, x, y, headline, 3, w, INK, 26)
    y += 4
    y = draw_para(cv, x, y, body, 2, w, INK, 18)
    return y


def build_page():
    cv = Canvas(W, H, WHITE)

    # Masthead.
    draw_text_centered(cv, W // 2, 26, "THE WORLD TODAY", 7, INK)
    cv.hline(MX, 88, CW, RULE, 3)
    draw_text_centered(cv, W // 2, 98, "SUNDAY 29 NOVEMBER 2026", 2, INK)
    cv.hline(MX, 122, CW, RULE, 2)

    # Lead story.
    draw_text(cv, MX, 134, "UKRAINE", 2, RED)
    draw_text(cv, MX, 152, "162 DRONES IN ONE NIGHT", 4, INK)
    draw_text(cv, MX, 188,
              "KYIV SAYS 141 SHOT DOWN OR JAMMED AS 12 ARE KILLED", 2, GREY)
    draw_kyiv_night(cv, MX, 212, CW, 170)
    y = draw_para(cv, MX, 394, LEAD_BODY, 2, CW, INK, 20)
    cv.hline(MX, 486, CW, RULE, 2)

    # Two columns: three stories left, two right.
    col_w = (CW - 20) // 2
    left_x = MX
    right_x = MX + col_w + 20
    y = 500
    for kicker, headline, body in STORIES[:3]:
        y = draw_column_story(cv, left_x, y, col_w, kicker, headline, body)
        y += 14
    y = 500
    for kicker, headline, body in STORIES[3:]:
        y = draw_column_story(cv, right_x, y, col_w, kicker, headline, body)
        y += 14

    # The day in numbers.
    box_y = 868
    cv.rect(MX, box_y, CW, 92, RULE, 2)
    draw_text_centered(cv, W // 2, box_y + 8, "THE DAY IN NUMBERS", 2, INK)
    seg = CW // 4
    for i, (num, label) in enumerate(NUMBERS):
        cx = MX + seg * i + seg // 2
        draw_text_centered(cv, cx, box_y + 30, num, 4, RED)
        draw_text_centered(cv, cx, box_y + 66, label, 2, INK)
        if i:
            cv.vline(MX + seg * i, box_y + 28, 56, GREY, 1)

    # Footer source line.
    draw_para(cv, MX, 974, FOOTER, 1, CW, GREY, 11)
    return cv


def main():
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "29-nov-2026-news.png")
    cv = build_page()
    size = save_png(out_path, cv)
    print("wrote %s (%d bytes, %dx%d)" % (out_path, size, W, H))


if __name__ == "__main__":
    main()
