#!/usr/bin/env python3
"""The World Today - Friday 4 December 2026, one front-page image.

Pure standard library, deterministic, no network. Draws a 1024x1024
newspaper front page with a built-in 5x7 pixel font and writes a PNG
to $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
"""
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 231)
INK = (24, 30, 46)
RED = (178, 34, 52)
TEAL = (13, 110, 110)
GOLD = (184, 134, 11)
GREY = (90, 96, 110)
WHITE = (255, 255, 255)
BAND = (24, 30, 46)
CARD = (255, 253, 247)
LINE = (200, 192, 172)

# 5x7 glyphs, rows top to bottom, '#' = ink. Uppercase + digits + punct.
GLYPHS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "%": ["##..#", "##.#.", "...#.", "..#..", ".#...", ".#.##", "#..##"],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "..##.", "..#..", ".....", "..#.."],
    "(": ["...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"],
    ")": ["##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."],
    "&": [".#...", "#.#..", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def frame(self, x, y, w, h, c, t=2):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, c, t=3):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if (r - t) * (r - t) <= d <= r * r:
                    self.set(xx, yy, c)

    def line(self, x0, y0, x1, y1, c, t=3):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.rect(x - t // 2, y - t // 2, t, t, c)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s.upper():
            g = GLYPHS.get(ch, GLYPHS[" "])
            for gy, row in enumerate(g):
                for gx, cell in enumerate(row):
                    if cell == "#":
                        self.rect(cx + gx * scale, y + gy * scale, scale, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale

    def text_c(self, cx, y, s, scale, c):
        self.text(cx - self.text_w(s, scale) // 2, y, s, scale, c)

    def wrap(self, x, y, s, scale, c, max_w, leading=None):
        if leading is None:
            leading = 9 * scale
        words = s.split()
        cur = ""
        yy = y
        for wd in words:
            trial = (cur + " " + wd).strip()
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                self.text(x, yy, cur, scale, c)
                yy += leading
                cur = wd
        if cur:
            self.text(x, yy, cur, scale, c)
            yy += leading
        return yy

    def to_png(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]
        comp = zlib.compress(bytes(raw), 9)

        def chunk(tag, data):
            body = tag + data
            return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", comp) + chunk(b"IEND", b"")


def icon_chip(cv, x, y, s):
    cv.frame(x, y, s, s, TEAL, 4)
    cv.rect(x + s // 4, y + s // 4, s // 2, s // 2, TEAL)
    for i in range(4):
        p = x + 6 + i * (s - 12) // 3
        cv.rect(p, y - 10, 4, 10, TEAL)
        cv.rect(p, y + s, 4, 10, TEAL)
        q = y + 6 + i * (s - 12) // 3
        cv.rect(x - 10, q, 10, 4, TEAL)
        cv.rect(x + s, q, 10, 4, TEAL)


def icon_flame(cv, x, y, s):
    # damaged building: grey block, lit windows, flame on the roof
    cv.rect(x, y + s // 2, s, s // 2, GREY)
    for i in range(3):
        cv.rect(x + 8 + i * (s // 3), y + s // 2 + 8, 10, 12, PAPER)
    cx = x + s // 2
    for dy in range(0, s // 2, 3):
        half = max(2, (s // 4) - dy // 2)
        cv.rect(cx - half, y + s // 2 - dy, half * 2, 3, RED if dy > 8 else GOLD)
    cv.disc(cx, y + s // 2 - 4, 5, GOLD)


def icon_wave(cv, x, y, s):
    # sun over three solid wave bands
    cv.disc(x + s - 14, y + 12, 10, GOLD)
    for r in range(3):
        yy = y + 20 + r * 12
        xx = x
        while xx < x + s - 8:
            cv.rect(xx, yy, 10, 4, TEAL)
            cv.rect(xx + 10, yy + 4, 8, 4, TEAL)
            xx += 18


def icon_coin(cv, x, y, s):
    cv.ring(x + s // 3, y + s // 2, s // 3, GOLD, 4)
    cv.text(x + s // 3 - 5, y + s // 2 - 7, "$", 2, GOLD)
    cv.line(x + s // 2, y + 8, x + s - 6, y + s - 10, RED, 4)
    cv.line(x + s - 16, y + s - 10, x + s - 6, y + s - 10, RED, 4)
    cv.line(x + s - 6, y + s - 20, x + s - 6, y + s - 10, RED, 4)


def icon_plane(cv, x, y, s):
    cv.line(x + 4, y + s - 8, x + s - 6, y + 10, INK, 4)
    cv.line(x + s - 6, y + 10, x + s - 22, y + 14, INK, 4)
    cv.line(x + s - 6, y + 10, x + s - 10, y + 26, INK, 4)
    cv.line(x + 14, y + s - 18, x + 10, y + s - 4, INK, 4)
    cv.disc(x + 8, y + s - 6, 4, RED)


def story_card(cv, x, y, w, h, kicker, title, body, extra, stat, accent, icon):
    cv.rect(x, y, w, h, CARD)
    cv.frame(x, y, w, h, LINE, 2)
    cv.rect(x, y, w, 8, accent)
    cv.text(x + 16, y + 18, kicker, 2, accent)
    icon(cv, x + w - 76, y + 20, 52)
    yy = cv.wrap(x + 16, y + 44, title, 3, INK, w - 110)
    yy = cv.wrap(x + 16, yy + 4, body, 2, INK, w - 32)
    yy = cv.wrap(x + 16, yy + 2, extra, 2, GREY, w - 32)
    cv.rect(x + 16, y + h - 44, w - 32, 2, LINE)
    cv.text(x + 16, y + h - 36, stat, 2, accent)


def build():
    cv = Canvas(W, H, PAPER)
    cv.frame(10, 10, W - 20, H - 20, INK, 3)
    # Masthead with date badge
    cv.text_c(W // 2, 30, "THE WORLD TODAY", 7, INK)
    cv.rect(40, 92, W - 80, 3, INK)
    badge_w = cv.text_w("FRIDAY 4 DECEMBER 2026", 4) + 48
    cv.rect(W // 2 - badge_w // 2, 100, badge_w, 44, RED)
    cv.text_c(W // 2, 108, "FRIDAY 4 DECEMBER 2026", 4, WHITE)
    cv.text_c(W // 2, 152, "WORLD NEWS IN ONE IMAGE - FIVE STORIES", 2, GREY)
    cv.rect(40, 172, W - 80, 2, LINE)

    # Headline band
    hx, hy, hw, hh = 40, 186, W - 80, 224
    cv.rect(hx, hy, hw, hh, BAND)
    cv.text(hx + 20, hy + 16, "HEADLINE - WASHINGTON", 2, GOLD)
    icon_chip(cv, hx + hw - 120, hy + 30, 84)
    yy = cv.wrap(hx + 20, hy + 46, "NVIDIA BOSS GRILLED: CHIPS SMUGGLED TO CHINA", 4, WHITE, hw - 170)
    yy = cv.wrap(hx + 20, yy + 8,
                 "CEO Jensen Huang tells Senate Banking panel Dec 3 that computers with Nvidia chips are being smuggled to China, denies knowing sales. Bipartisan rebuke; subpoena threat for Lutnick Dec 17.",
                 2, WHITE, hw - 170)
    cv.text(hx + 20, hy + hh - 30, "SHARES -3.6% PREMARKET", 2, GOLD)

    # 2x2 grid
    gx, gy, gw, gh, gap = 40, 424, (W - 80 - 14) // 2, 252, 14
    story_card(cv, gx, gy, gw, gh, "KYIV - WAR", "MALL HIT: 4 DEAD ON 3RD DAY",
               "Russian strike on Oasis centre, Obolon, Dec 3. 26 hurt, police say. Germany summons envoy after embassy damaged.",
               "Wed: 24-25 killed across Ukraine.",
               "DEC 4: DAY OF MOURNING", RED, icon_flame)
    story_card(cv, gx + gw + gap, gy, gw, gh, "CLIMATE - UN WMO", "STRONGEST EL NINO EVER",
               "Strongest since records began in 1950. Peaks Dec-Jan, Pacific +3.6C, lasts into 2027, WMO warns Dec 3.",
               "Heat and rain effects linger long after it fades.",
               "NEAR-100% TO MAR 2027", TEAL, icon_wave)
    story_card(cv, gx, gy + gh + gap, gw, gh, "MARKETS - CRYPTO", "BITCOIN AT 2-YEAR LOW",
               "Falls to about $51,000 Dec 3 after NSA warns AI + quantum may threaten encryption. Tech giants urge post-quantum shift.",
               "Officials: no immediate widespread threat. Security stocks rose.",
               "$51K - LOWEST IN 2 YEARS", GOLD, icon_coin)
    story_card(cv, gx + gw + gap, gy + gh + gap, gw, gh, "VENEZUELA - POLITICS", "GONZALEZ FLIES HOME",
               "Opposition figure leaves Madrid Dec 3, ends 2+ years exile in Spain. Fled Sep 2024 after post-election warrant.",
               "Says he returns to build lasting democracy after disputed 2024 vote.",
               "'LET HIM COME' - MINISTER", INK, icon_plane)

    # Footer
    fy = gy + 2 * gh + gap + 16
    cv.rect(40, fy, W - 80, 2, LINE)
    cv.text_c(W // 2, fy + 10, "SOURCES: REUTERS - AP - WMO - UPI - REPORTED 3-4 DEC 2026", 2, GREY)
    cv.text_c(W // 2, fy + 32, "ONE DAY, ONE IMAGE - MAKE.FUN NEWS-IMAGE-20261204", 2, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = build().to_png()
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
