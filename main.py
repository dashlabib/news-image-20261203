#!/usr/bin/env python3
"""THE WORLD IN ONE IMAGE - a newspaper front page summing up 3 December 2026.

Deterministic, stdlib-only (struct, zlib, math, os, sys). Running twice
produces byte-identical output. Draws a 1024x1024 PNG newspaper front page.
"""

import math
import os
import struct
import sys
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (26, 26, 26)
RED = (178, 34, 34)
NAVY = (27, 58, 107)
GOLD = (201, 162, 39)
LIGHT = (232, 226, 210)
GREY = (120, 116, 104)

FONT = {
 'A': ("01110","10001","10001","11111","10001","10001","10001"),
 'B': ("11110","10001","10001","11110","10001","10001","11110"),
 'C': ("01110","10001","10000","10000","10000","10001","01110"),
 'D': ("11110","10001","10001","10001","10001","10001","11110"),
 'E': ("11111","10000","10000","11110","10000","10000","11111"),
 'F': ("11111","10000","10000","11110","10000","10000","10000"),
 'G': ("01110","10001","10000","10111","10001","10001","01111"),
 'H': ("10001","10001","10001","11111","10001","10001","10001"),
 'I': ("01110","00100","00100","00100","00100","00100","01110"),
 'J': ("00111","00010","00010","00010","00010","10010","01100"),
 'K': ("10001","10010","10100","11000","10100","10010","10001"),
 'L': ("10000","10000","10000","10000","10000","10000","11111"),
 'M': ("10001","11011","10101","10101","10001","10001","10001"),
 'N': ("10001","11001","10101","10011","10001","10001","10001"),
 'O': ("01110","10001","10001","10001","10001","10001","01110"),
 'P': ("11110","10001","10001","11110","10000","10000","10000"),
 'Q': ("01110","10001","10001","10001","10101","10010","01101"),
 'R': ("11110","10001","10001","11110","10100","10010","10001"),
 'S': ("01111","10000","10000","01110","00001","00001","11110"),
 'T': ("11111","00100","00100","00100","00100","00100","00100"),
 'U': ("10001","10001","10001","10001","10001","10001","01110"),
 'V': ("10001","10001","10001","10001","10001","01010","00100"),
 'W': ("10001","10001","10001","10101","10101","11011","10001"),
 'X': ("10001","10001","01010","00100","01010","10001","10001"),
 'Y': ("10001","10001","01010","00100","00100","00100","00100"),
 'Z': ("11111","00001","00010","00100","01000","10000","11111"),
 '0': ("01110","10001","10011","10101","11001","10001","01110"),
 '1': ("00100","01100","00100","00100","00100","00100","01110"),
 '2': ("01110","10001","00001","00110","01000","10000","11111"),
 '3': ("11111","00010","00100","00010","00001","10001","01110"),
 '4': ("00010","00110","01010","10010","11111","00010","00010"),
 '5': ("11111","10000","11110","00001","00001","10001","01110"),
 '6': ("00110","01000","10000","11110","10001","10001","01110"),
 '7': ("11111","00001","00010","00100","01000","01000","01000"),
 '8': ("01110","10001","10001","01110","10001","10001","01110"),
 '9': ("01110","10001","10001","01111","00001","00010","01100"),
 '.': ("00000","00000","00000","00000","00000","01100","01100"),
 ',': ("00000","00000","00000","00000","01100","00100","01000"),
 ':': ("00000","01100","01100","00000","01100","01100","00000"),
 ';': ("00000","01100","01100","00000","01100","00100","01000"),
 '!': ("00100","00100","00100","00100","00100","00000","00100"),
 '?': ("01110","10001","00001","00110","00100","00000","00100"),
 '-': ("00000","00000","00000","01110","00000","00000","00000"),
 "'": ("00100","00100","01000","00000","00000","00000","00000"),
 '"': ("01010","01010","00000","00000","00000","00000","00000"),
 '/': ("00001","00010","00010","00100","01000","01000","10000"),
 '(': ("00010","00100","01000","01000","01000","00100","00010"),
 ')': ("01000","00100","00010","00010","00010","00100","01000"),
 '%': ("11001","11010","00010","00100","01000","01011","10011"),
 '&': ("01100","10010","10100","01000","10101","10010","01101"),
 '+': ("00000","00100","00100","11111","00100","00100","00000"),
 ' ': ("00000","00000","00000","00000","00000","00000","00000"),
}


def text_width(text, scale):
    """Width in pixels of text at the given scale (5 px glyph + 1 px gap)."""
    return len(text) * 6 * scale - scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines that fit max_width px."""
    char_w = 6 * scale
    max_chars = max(1, (max_width + scale) // char_w)
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if len(trial) <= max_chars:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


class Canvas:
    def __init__(self, width, height, bg):
        self.w = width
        self.h = height
        self.px = bytearray(bg * (width * height))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def fill_rect(self, x, y, w, h, color):
        for yy in range(max(0, y), min(self.h, y + h)):
            base = (yy * self.w + max(0, x)) * 3
            for xx in range(max(0, x), min(self.w, x + w)):
                self.px[base:base + 3] = bytes(color)
                base += 3

    def rect(self, x, y, w, h, color, thick=1):
        self.fill_rect(x, y, w, thick, color)
        self.fill_rect(x, y + h - thick, w, thick, color)
        self.fill_rect(x, y, thick, h, color)
        self.fill_rect(x + w - thick, y, thick, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = x1 - x0
        dy = y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        for i in range(steps + 1):
            self.set(x0 + round(dx * i / steps), y0 + round(dy * i / steps), color)

    def fill_circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def circle(self, cx, cy, r, color, thick=1):
        for a in range(360):
            rad = math.radians(a)
            for t in range(thick):
                self.set(cx + round((r - t) * math.cos(rad)),
                         cy + round((r - t) * math.sin(rad)), color)

    def text(self, x, y, s, color, scale=1):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[' '])
            for row in range(7):
                for col in range(5):
                    if glyph[row][col] == '1':
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += 6 * scale
        return cx

    def text_centred(self, cx, y, s, color, scale=1):
        self.text(cx - text_width(s, scale) // 2, y, s, color, scale)


def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def save_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter 0: none
        raw += canvas.px[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- pictograms

def pic_train_flags(c, x, y):
    """Train + two flags: Kim's arrival in Beijing."""
    c.fill_rect(x, y + 34, 150, 14, NAVY)          # rail
    c.fill_rect(x + 8, y + 4, 12, 30, RED)        # flag pole 1
    c.fill_rect(x + 20, y + 4, 26, 14, RED)       # flag 1
    c.fill_rect(x + 118, y + 4, 12, 30, NAVY)     # flag pole 2
    c.fill_rect(x + 130, y + 4, 26, 14, NAVY)     # flag 2
    c.fill_rect(x + 30, y + 18, 90, 26, INK)      # train body
    c.fill_rect(x + 34, y + 22, 16, 10, PAPER)    # windows
    c.fill_rect(x + 56, y + 22, 16, 10, PAPER)
    c.fill_rect(x + 78, y + 22, 16, 10, PAPER)
    c.fill_rect(x + 100, y + 22, 16, 10, PAPER)
    c.fill_circle(x + 46, y + 48, 7, INK)
    c.fill_circle(x + 104, y + 48, 7, INK)


def pic_parliament(c, x, y):
    """Parliament building with dome and columns."""
    c.fill_rect(x + 55, y + 2, 50, 16, GOLD)      # dome
    c.fill_circle(x + 80, y + 14, 25, GOLD)
    c.fill_rect(x + 30, y + 22, 100, 6, NAVY)     # roofline
    for i in range(5):
        c.fill_rect(x + 34 + i * 20, y + 28, 8, 26, NAVY)  # columns
    c.fill_rect(x + 26, y + 54, 108, 6, NAVY)     # base
    c.fill_rect(x + 76, y + 38, 8, 16, PAPER)     # door


def pic_courthouse(c, x, y):
    """Courthouse / document with a seal."""
    c.fill_rect(x + 40, y + 2, 80, 56, PAPER)     # document
    c.rect(x + 40, y + 2, 80, 56, INK, 2)
    c.fill_rect(x + 50, y + 10, 60, 4, INK)
    c.fill_rect(x + 50, y + 20, 60, 4, INK)
    c.fill_rect(x + 50, y + 30, 44, 4, INK)
    c.fill_circle(x + 100, y + 48, 10, RED)       # seal
    c.fill_circle(x + 100, y + 48, 5, GOLD)
    c.fill_rect(x + 20, y + 58, 120, 4, NAVY)     # desk line


def pic_boat_waves(c, x, y):
    """Boat on waves."""
    c.line(x + 30, y + 18, x + 130, y + 18, NAVY)  # horizon
    c.fill_rect(x + 66, y + 20, 28, 14, INK)      # hull
    c.fill_rect(x + 76, y + 6, 4, 16, INK)        # mast
    c.fill_rect(x + 80, y + 8, 20, 12, RED)       # sail
    for wy in (44, 52):
        for wx in range(x + 20, x + 140, 24):
            c.line(wx, y + wy, wx + 12, y + wy, NAVY)
            c.line(wx + 4, y + wy - 3, wx + 12, y + wy - 3, NAVY)


def pic_explosion_skyline(c, x, y):
    """Explosion flames over a city skyline."""
    for bx, bh in ((30, 26), (52, 36), (76, 22), (98, 32), (122, 26)):
        c.fill_rect(x + bx, y + 58 - bh, 20, bh, NAVY)
    c.fill_circle(x + 80, y + 22, 16, RED)
    c.fill_circle(x + 66, y + 26, 10, GOLD)
    c.fill_circle(x + 94, y + 26, 10, GOLD)
    c.fill_circle(x + 80, y + 12, 8, GOLD)
    c.line(x + 58, y + 34, x + 48, y + 46, RED)
    c.line(x + 102, y + 34, x + 112, y + 46, RED)


def pic_rain_flood(c, x, y):
    """Rain clouds over flood waves."""
    c.fill_circle(x + 50, y + 18, 16, GREY)
    c.fill_circle(x + 74, y + 14, 18, GREY)
    c.fill_circle(x + 98, y + 18, 16, GREY)
    c.fill_rect(x + 36, y + 18, 76, 12, GREY)
    for rx in range(x + 36, x + 116, 12):
        c.line(rx, y + 34, rx - 4, y + 44, NAVY)
    for wy in (50, 56):
        for wx in range(x + 20, x + 140, 22):
            c.line(wx, y + wy, wx + 12, y + wy, NAVY)


STORIES = [
    ("KIM IN BEIJING", pic_train_flags,
     "Kim Jong Un arrives in Beijing for his first state visit to China "
     "in 15 years. Xi pledges steadfast support and tighter ties."),
    ("INDIA VOTES BIGGER HOUSE", pic_parliament,
     "Lok Sabha passes delimitation and women's reservation bills, "
     "363 votes. Parliament to grow to 850 seats, 33% reserved for women."),
    ("EPSTEIN FILES BILL PASSES", pic_courthouse,
     "US Senate passes a bill letting states and victims sue for the "
     "Epstein files. It now goes to President Trump."),
    ("MAURITANIA BOAT DISASTER", pic_boat_waves,
     "More than 100 migrants die after a boat capsizes off Mauritania, "
     "the latest deadly Atlantic crossing attempt."),
    ("KYIV HIT, BRIDGE TARGETED", pic_explosion_skyline,
     "A Russian attack kills 5 in Kyiv and targets a Dnipro bridge."),
    ("CALIFORNIA FLOODS", pic_rain_flood,
     "Extreme rainfall slams southern California, bringing floods "
     "and mudslides."),
]

TICKER = ("ALSO TODAY: Trump authorizes US military aid to Syria . "
          "Lebanon and Israel hold first direct talks in decades . "
          "US halts immigration applications for 19 nations . "
          "Hong Kong fire toll hits 159 . Roadside bomb kills 3 "
          "schoolchildren in Pakistan . Oxford names 'slopaganda' "
          "word of the year . India-New Zealand Test drawn . "
          "Tributes continue for Buffett, 96, and Caine, 93 . "
          "Haiti opens new public hospital")


def draw_page():
    c = Canvas(W, H, PAPER)
    c.rect(8, 8, W - 16, H - 16, INK, 3)

    # Masthead
    c.text_centred(W // 2, 30, "THE WORLD IN ONE IMAGE", INK, 5)
    c.fill_rect(32, 78, W - 64, 4, RED)
    c.text_centred(W // 2, 92, "THURSDAY 3 DECEMBER 2026", RED, 2)
    c.fill_rect(32, 122, W - 64, 2, INK)

    # Story grid: 2 columns x 3 rows
    gx, gy = 32, 140
    pw = (W - 2 * gx - 16) // 2
    ph = 236
    for i, (headline, pic, body) in enumerate(STORIES):
        px = gx + (i % 2) * (pw + 16)
        py = gy + (i // 2) * (ph + 12)
        c.fill_rect(px, py, pw, ph, (255, 255, 255))
        c.rect(px, py, pw, ph, INK, 2)
        accent = RED if i % 2 == 0 else NAVY
        c.fill_rect(px, py, pw, 6, accent)
        # headline, scale 2, wrapped if needed
        hl_lines = wrap_text(headline, pw - 24, 2)
        hy = py + 16
        for line in hl_lines:
            c.text(px + 12, hy, line, INK, 2)
            hy += 16
        # pictogram centred in its band
        pic(c, px + (pw - 160) // 2, hy + 8)
        # body text, scale 2, up to 4 lines
        by = hy + 8 + 70
        for line in wrap_text(body, pw - 24, 2)[:4]:
            c.text(px + 12, by, line, INK, 2)
            by += 16

    # Footer ticker band
    ty = gy + 3 * ph + 2 * 12 + 12
    th = H - ty - 32
    c.fill_rect(32, ty, W - 64, th, NAVY)
    lines = wrap_text(TICKER, W - 64 - 24, 1)
    ly = ty + (th - len(lines) * 11) // 2
    for line in lines:
        c.text(44, ly, line, (255, 255, 255), 1)
        ly += 11
    return c


def main():
    canvas = draw_page()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        # Grader mode: the repo dir (/bot) is read-only, so write only to
        # the output dir the grader reads.
        os.makedirs(out_dir, exist_ok=True)
        out = os.path.join(out_dir, "entry.png")
        size = save_png(canvas, out)
        os.chmod(out, 0o644)
        print(f"wrote {out} ({size} bytes)")
    else:
        # Local run: write next to this file.
        here = os.path.dirname(os.path.abspath(__file__))
        out = os.path.join(here, "entry.png")
        size = save_png(canvas, out)
        os.chmod(out, 0o644)
        print(f"wrote {out} ({size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
