#!/usr/bin/env python3
"""Draws the front page for Friday 27 November 2026.

Pure Python standard library. A hand-built 5x7 bitmap font renders every
letter; the PNG encoder is written by hand (zlib + struct only). Running
this script twice produces byte-identical output: no time, no randomness,
no network, no external assets.
"""
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 231)   # newsprint cream
INK = (18, 18, 18)       # near-black ink
RED = (166, 25, 46)       # masthead red
GREY = (96, 92, 82)       # muted grey
WHITE = (255, 255, 255)
SKY = (208, 226, 238)     # pale blue for the hero art
SKY_DARK = (150, 178, 198)
ORANGE = (214, 110, 30)   # blast orange
BLUE = (38, 84, 160)      # flag blue
YELLOW = (240, 200, 40)   # flag yellow
GREEN = (46, 120, 70)

# 5x7 bitmap font, one glyph per character: 7 rows of 5 bits.
# Lowercase letters sit on rows 1-5, ascenders reach row 0, descenders row 6.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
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
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "01110", "00001", "01111", "10001", "01111", "00000"),
    "b": ("10000", "10000", "10110", "11001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01101", "10011", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "10110", "11001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00100", "00000", "00100", "00100", "00100", "10100", "01000"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "10110", "11001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "10110", "11001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01101", "10011", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11110", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "00000", "01100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "01100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "•": ("00000", "00000", "00000", "01100", "01100", "00000", "00000"),
}


class Canvas:
    """An RGB pixel buffer with tiny drawing primitives."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.pix = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.pix[i], self.pix[i + 1], self.pix[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def border(self, x, y, w, h, c, t=2):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(t):
                for b in range(t):
                    self.set(x0 + a, y0 + b, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, c)
                else:
                    if abs(d - r * r) <= r:
                        self.set(xx, yy, c)

    # ---- text ----
    def text_w(self, s, scale):
        return len(s) * 6 * scale

    def text(self, s, x, y, scale, c):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def center(self, s, y, scale, c, cx=512):
        self.text(s, cx - self.text_w(s, scale) // 2, y, scale, c)

    def wrap(self, s, scale, maxw):
        """Greedy word wrap; returns a list of lines that fit maxw pixels."""
        lines = []
        for para in s.split("\n"):
            words = para.split(" ")
            cur = ""
            for word in words:
                trial = word if not cur else cur + " " + word
                if self.text_w(trial, scale) <= maxw:
                    cur = trial
                else:
                    if cur:
                        lines.append(cur)
                    # hard-split a word that is too long on its own
                    while self.text_w(word, scale) > maxw:
                        n = maxw // (6 * scale)
                        lines.append(word[:n])
                        word = word[n:]
                    cur = word
            if cur:
                lines.append(cur)
        return lines

    def para(self, s, x, y, scale, c, maxw, leading=None):
        if leading is None:
            leading = 7 * scale + 4
        for line in self.wrap(s, scale, maxw):
            self.text(line, x, y, scale, c)
            y += leading
        return y

    # ---- png ----
    def png_bytes(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.pix[y * stride:(y + 1) * stride]

        def chunk(kind, data):
            out = struct.pack(">I", len(data)) + kind + data
            out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
            return out

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n"
                + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
                + chunk(b"IEND", b""))


# ---------------------------------------------------------------------------
# Small pictograms, all drawn with the primitives above.
# ---------------------------------------------------------------------------

def draw_blast(cv, cx, cy, r, c1, c2):
    """Starburst: alternating long/short spikes plus a filled core."""
    import math
    for k in range(16):
        ang = k * math.pi / 8
        long = (k % 2 == 0)
        rr = r if long else int(r * 0.55)
        cv.line(cx, cy, cx + int(rr * math.cos(ang)),
                cy + int(rr * math.sin(ang)), c1, 3)
    cv.circle(cx, cy, int(r * 0.45), c2)


def draw_drone(cv, x, y, s, c):
    """Top-down quadcopter silhouette: body, four arms, four rotors."""
    bx, by = x + 3 * s, y + 2 * s
    cv.rect(bx, by, 4 * s, 2 * s, c)
    cv.circle(bx + 2 * s, by + s, s, c)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        cv.line(bx + 2 * s, by + s, bx + 2 * s + sx * 3 * s,
                by + s + sy * 2 * s, c, 2)
        rx = bx + 2 * s + sx * 3 * s
        ry = by + s + sy * 2 * s
        cv.line(rx - 2 * s, ry, rx + 2 * s, ry, c, 2)


def draw_flag_ua(cv, x, y, w, h):
    cv.rect(x, y, w, h // 2, BLUE)
    cv.rect(x, y + h // 2, w, h - h // 2, YELLOW)
    cv.border(x, y, w, h, INK, 1)


def draw_board(cv, x, y, cell):
    """4x4 chessboard with a white knight block on it."""
    for r in range(4):
        for col in range(4):
            if (r + col) % 2 == 0:
                cv.rect(x + col * cell, y + r * cell, cell, cell, INK)
    cv.border(x, y, 4 * cell, 4 * cell, INK, 2)
    # a knight-ish block: an L with a head
    kx, ky = x + cell, y + cell
    cv.rect(kx, ky, cell, 2 * cell, WHITE)
    cv.rect(kx, ky, 2 * cell, cell, WHITE)
    cv.rect(kx + cell // 2, ky - cell // 2, cell // 2, cell // 2, WHITE)
    cv.border(kx, ky, 2 * cell, 2 * cell, INK, 1)


def draw_virus(cv, cx, cy, r, c):
    import math
    for k in range(10):
        ang = k * math.pi / 5
        cv.line(cx, cy,
                cx + int((r + 7) * math.cos(ang)),
                cy + int((r + 7) * math.sin(ang)), c, 2)
        cv.circle(cx + int((r + 7) * math.cos(ang)),
                  cy + int((r + 7) * math.sin(ang)), 3, c)
    cv.circle(cx, cy, r, c)
    cv.circle(cx - r // 3, cy - r // 4, r // 4, WHITE)
    cv.circle(cx + r // 3, cy + r // 4, r // 5, WHITE)


def draw_satellite(cv, x, y, s):
    cv.rect(x + 3 * s, y + 2 * s, 4 * s, 3 * s, INK)
    cv.rect(x, y + 2 * s, 2 * s, 3 * s, BLUE)
    cv.rect(x + 8 * s, y + 2 * s, 2 * s, 3 * s, BLUE)
    cv.line(x + 5 * s, y + 2 * s, x + 6 * s, y, INK, 2)
    cv.circle(x + 6 * s, y, 2, RED)


def draw_bag(cv, x, y, s):
    cv.rect(x + s, y + 2 * s, 6 * s, 6 * s, RED)
    cv.line(x + 2 * s, y + 2 * s, x + 3 * s, y, INK, 2)
    cv.line(x + 6 * s, y + 2 * s, x + 5 * s, y, INK, 2)
    cv.text("%", x + 2 * s, y + 3 * s, 2, WHITE)


def draw_chart(cv, x, y, w, h):
    cv.line(x, y + h, x + w, y + h, INK, 2)
    cv.line(x, y + h, x, y, INK, 2)
    pts = [(x + 4, y + h - 8), (x + w // 3, y + h - 18),
           (x + 2 * w // 3, y + 14), (x + w - 4, y + 4)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], RED, 3)
    hx, hy = pts[-1]
    cv.line(hx, hy, hx - 8, hy + 2, RED, 2)
    cv.line(hx, hy, hx - 2, hy + 8, RED, 2)


def draw_skyline(cv, x, y, w, h, c):
    """Simple ruined skyline: uneven blocks with a blast above one."""
    heights = [0.55, 0.8, 0.45, 0.7, 0.6]
    bw = w // len(heights)
    for i, f in enumerate(heights):
        bh = int(h * f)
        cv.rect(x + i * bw + 2, y + h - bh, bw - 4, bh, c)
    draw_blast(cv, x + 2 * bw, y + int(h * 0.15), 12, ORANGE, YELLOW)


# ---------------------------------------------------------------------------
# Page layout: a newspaper front page, 1024 x 1024.
# ---------------------------------------------------------------------------

def draw_panel(cv, x, y, w, h, kicker, headline, body, icon=None):
    cv.rect(x, y, w, h, WHITE)
    cv.border(x, y, w, h, INK, 2)
    pad = 16
    ix = x + w - 62
    iy = y + 12
    if icon:
        icon(cv, ix, iy)
    cv.text(kicker, x + pad, y + 14, 2, RED)
    hy = y + 40
    hw = w - pad * 2 - (70 if icon else 0)
    hy = cv.para(headline, x + pad, hy, 3, INK, hw, leading=25)
    cv.para(body, x + pad, hy + 8, 2, INK, w - pad * 2, leading=18)


def build():
    cv = Canvas(W, H, PAPER)

    # ---- masthead ----
    cv.center("THE WORLD TODAY", 20, 7, INK)
    cv.rect(24, 78, 976, 4, RED)
    cv.center("FRIDAY 27 NOVEMBER 2026", 92, 3, INK)
    cv.center("THE DAY'S NEWS IN ONE IMAGE", 122, 1, GREY)

    # ---- hero: the Gulf crisis ----
    hx, hy, hw, hh = 24, 142, 976, 300
    cv.rect(hx, hy, hw, hh, WHITE)
    cv.border(hx, hy, hw, hh, INK, 3)
    tx = hx + 20
    cv.text("GULF CRISIS", tx, hy + 16, 2, RED)
    cv.para("Iran blames Zelenskyy for\nKuwait drone strike",
            tx, hy + 44, 3, INK, 640, leading=26)
    cv.para("Tehran accuses Kyiv of staging Thursday's drone attack "
            "on Kuwait, which killed two Italian technicians. "
            "Iran denies any role of its own, while Italy blames "
            "Tehran for the strike.",
            tx, hy + 112, 2, INK, 640, leading=19)
    cv.rect(tx, hy + 236, 620, 3, RED)
    cv.text("Two Italians killed on Thursday - Tehran denies role",
            tx, hy + 250, 2, GREY)
    # hero art: drone over a skyline, blast below
    ax, ay, aw, ah = 700, 158, 284, 268
    cv.rect(ax, ay, aw, ah, SKY)
    cv.border(ax, ay, aw, ah, INK, 2)
    draw_skyline(cv, ax + 20, ay + ah - 90, aw - 40, 70, INK)
    draw_drone(cv, ax + 90, ay + 40, 7, INK)
    cv.circle(ax + 40, ay + 36, 14, WHITE)
    cv.circle(ax + 40, ay + 36, 14, INK, fill=False)

    # ---- grid row 1 ----
    draw_panel(cv, 24, 454, 476, 212, "GAZA",
               "Hamas weighs response as 10 die in Gaza strikes",
               "Israeli strikes overnight killed a Hamas-appointed "
               "deputy minister and his wife, medics say. Israel "
               "says it is targeting Hamas officials as the "
               "year-old ceasefire frays.",
               lambda c, x, y: draw_skyline(c, x, y, 48, 40, INK))
    draw_panel(cv, 524, 454, 476, 212, "UKRAINE",
               "Zelensky: US too focused on the Middle East",
               "Ukraine's president tells the BBC that delays to "
               "Patriot missiles are costing lives, and calls "
               "Trump's 'my friend' post about Putin 'very strange'.",
               lambda c, x, y: draw_flag_ua(c, x, y + 6, 48, 32))

    # ---- grid row 2 ----
    draw_panel(cv, 24, 678, 476, 212, "UNITED STATES",
               "Trump orders probe into 'fake' GDP figures",
               "US growth was revised up to 4.3%, but the president "
               "claims the numbers are fake and wants an inquiry "
               "into how they were compiled.",
               lambda c, x, y: draw_chart(c, x, y, 48, 40))
    draw_panel(cv, 524, 678, 476, 212, "CHESS",
               "Gukesh, Sindarov draw 60-move marathon",
               "Game 3 of the world title match in Geneva ends level "
               "after nearly five hours. The match stands at "
               "1.5-1.5; Friday is a rest day.",
               lambda c, x, y: draw_board(c, x, y, 12))

    # ---- bottom strip: three short items ----
    by = 902
    cv.rect(24, by, 976, 78, WHITE)
    cv.border(24, by, 976, 78, INK, 2)
    cols = [
        ("HEALTH", "Ebola in Congo passes 12,000 cases",
         lambda c, x, y: draw_virus(c, x + 18, y + 22, 12, RED)),
        ("SPACE", "Belgium opens new satellite plant",
         lambda c, x, y: draw_satellite(c, x + 2, y + 8, 3)),
        ("SHOPPING", "Black Friday sales begin today",
         lambda c, x, y: draw_bag(c, x + 6, y + 6, 3)),
    ]
    for i, (kick, head, icon) in enumerate(cols):
        cx = 24 + i * 326
        if i:
            cv.line(cx, by + 10, cx, by + 68, GREY, 1)
        icon(cv, cx + 14, by + 8)
        cv.text(kick, cx + 62, by + 12, 2, RED)
        cv.para(head, cx + 62, by + 36, 2, INK, 240, leading=18)

    cv.center("Stories reported on Friday 27 November 2026 (any time zone). "
              "Full sources in SOURCES.md", 992, 1, GREY)
    return cv


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "entry.png")
    data = build().png_bytes()
    with open(out, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (out, len(data)))


if __name__ == "__main__":
    main()
