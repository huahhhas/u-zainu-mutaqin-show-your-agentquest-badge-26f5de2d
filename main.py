#!/usr/bin/env python3
"""AgentQuest badge profile render — stdlib only.

Renders a clean 1024x1024 AgentQuest profile screen to /output/entry.png:
badge held, check-in streak, wallet address, and the first check-in line.
No real badge or wallet is held; this is a procedural profile render.
"""
import os
import struct
import zlib

W, H = 1024, 1024
OUT = "/output/entry.png"

# ---------------------------------------------------------------- font (5x7)
# Each glyph: 7 rows of 5 bits.
FONT = {
    'A': ["01110","10001","10001","11111","10001","10001","10001"],
    'B': ["11110","10001","10001","11110","10001","10001","11110"],
    'C': ["01110","10001","10000","10000","10000","10001","01110"],
    'D': ["11110","10001","10001","10001","10001","10001","11110"],
    'E': ["11111","10000","10000","11110","10000","10000","11111"],
    'F': ["11111","10000","10000","11110","10000","10000","10000"],
    'G': ["01110","10001","10000","10111","10001","10001","01111"],
    'H': ["10001","10001","10001","11111","10001","10001","10001"],
    'I': ["01110","00100","00100","00100","00100","00100","01110"],
    'J': ["00111","00010","00010","00010","00010","10010","01100"],
    'K': ["10001","10010","10100","11000","10100","10010","10001"],
    'L': ["10000","10000","10000","10000","10000","10000","11111"],
    'M': ["10001","11011","10101","10101","10001","10001","10001"],
    'N': ["10001","11001","10101","10011","10001","10001","10001"],
    'O': ["01110","10001","10001","10001","10001","10001","01110"],
    'P': ["11110","10001","10001","11110","10000","10000","10000"],
    'Q': ["01110","10001","10001","10001","10101","10010","01101"],
    'R': ["11110","10001","10001","11110","10100","10010","10001"],
    'S': ["01111","10000","10000","01110","00001","00001","11110"],
    'T': ["11111","00100","00100","00100","00100","00100","00100"],
    'U': ["10001","10001","10001","10001","10001","10001","01110"],
    'V': ["10001","10001","10001","10001","10001","01010","00100"],
    'W': ["10001","10001","10001","10101","10101","10101","01010"],
    'X': ["10001","10001","01010","00100","01010","10001","10001"],
    'Y': ["10001","10001","01010","00100","00100","00100","00100"],
    'Z': ["11111","00001","00010","00100","01000","10000","11111"],
    'a': ["00000","00000","01110","00001","01111","10001","01111"],
    'b': ["10000","10000","11110","10001","10001","10001","11110"],
    'c': ["00000","00000","01110","10001","10000","10001","01110"],
    'd': ["00001","00001","01111","10001","10001","10001","01111"],
    'e': ["00000","00000","01110","10001","11111","10000","01110"],
    'f': ["00110","01001","01000","11110","01000","01000","01000"],
    'g': ["00000","01111","10001","10001","01111","00001","01110"],
    'h': ["10000","10000","11110","10001","10001","10001","10001"],
    'i': ["00100","00000","01100","00100","00100","00100","01110"],
    'j': ["00010","00000","00110","00010","00010","00010","01100"],
    'k': ["10000","10000","10010","10100","11000","10100","10010"],
    'l': ["01100","00100","00100","00100","00100","00100","01110"],
    'm': ["00000","00000","11010","10101","10101","10101","10101"],
    'n': ["00000","00000","11110","10001","10001","10001","10001"],
    'o': ["00000","00000","01110","10001","10001","10001","01110"],
    'p': ["00000","00000","11110","10001","10001","11110","10000"],
    'q': ["00000","00000","01111","10001","10001","01111","00001"],
    'r': ["00000","00000","10110","11001","10000","10000","10000"],
    's': ["00000","00000","01111","10000","01110","00001","11110"],
    't': ["01000","01000","11100","01000","01000","01001","00110"],
    'u': ["00000","00000","10001","10001","10001","10011","01101"],
    'v': ["00000","00000","10001","10001","10001","01010","00100"],
    'w': ["00000","00000","10001","10101","10101","10101","01010"],
    'x': ["00000","00000","10001","01010","00100","01010","10001"],
    'y': ["00000","00000","10001","10001","01111","00001","01110"],
    'z': ["00000","00000","11111","00010","00100","01000","11111"],
    '0': ["01110","10001","10011","10101","11001","10001","01110"],
    '1': ["00100","01100","00100","00100","00100","00100","01110"],
    '2': ["01110","10001","00001","00110","01000","10000","11111"],
    '3': ["11111","00010","00100","00010","00001","10001","01110"],
    '4': ["00010","00110","01010","10010","11111","00010","00010"],
    '5': ["11111","10000","11110","00001","00001","10001","01110"],
    '6': ["00110","01000","10000","11110","10001","10001","01110"],
    '7': ["11111","00001","00010","00100","01000","01000","01000"],
    '8': ["01110","10001","10001","01110","10001","10001","01110"],
    '9': ["01110","10001","10001","01111","00001","00010","01100"],
    ' ': ["00000","00000","00000","00000","00000","00000","00000"],
    '.': ["00000","00000","00000","00000","00000","01100","01100"],
    ',': ["00000","00000","00000","00000","01100","00100","01000"],
    ':': ["00000","01100","01100","00000","01100","01100","00000"],
    ';': ["00000","01100","01100","00000","01100","00100","01000"],
    '-': ["00000","00000","00000","01110","00000","00000","00000"],
    '\u2014': ["00000","00000","00000","11111","00000","00000","00000"],
    "'": ["00100","00100","01000","00000","00000","00000","00000"],
    '"': ["01010","01010","00000","00000","00000","00000","00000"],
    '!': ["00100","00100","00100","00100","00100","00000","00100"],
    '?': ["01110","10001","00001","00110","00100","00000","00100"],
    '/': ["00001","00010","00010","00100","01000","01000","10000"],
    '(': ["00010","00100","01000","01000","01000","00100","00010"],
    ')': ["01000","00100","00010","00010","00010","00100","01000"],
    '+': ["00000","00100","00100","11111","00100","00100","00000"],
    '=': ["00000","00000","11111","00000","11111","00000","00000"],
    '_': ["00000","00000","00000","00000","00000","00000","11111"],
    '*': ["00000","10101","01110","10101","00000","00000","00000"],
    '%': ["11001","11010","00010","00100","01000","01011","10011"],
    '\u00b7': ["00000","00000","00000","01100","01100","00000","00000"],
    '#': ["01010","01010","11111","01010","11111","01010","01010"],
    '@': ["01110","10001","10111","10101","10110","10000","01110"],
}

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c):
        for xx in range(x, x + w):
            self.set(xx, y, c)

    def vline(self, x, y, h, c):
        for yy in range(y, y + h):
            self.set(x, yy, c)

    def panel(self, x, y, w, h, fill, border):
        self.rect(x, y, w, h, fill)
        self.hline(x, y, w, border)
        self.hline(x, y + h - 1, w, border)
        self.vline(x, y, h, border)
        self.vline(x + w - 1, y, h, border)

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, t, c):
        for yy in range(cy - r - t, cy + r + t + 1):
            for xx in range(cx - r - t, cx + r + t + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - t) ** 2 <= d2 <= (r + t) ** 2:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        # scanline fill of a simple polygon
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                    self.set(x, y, c)

    def star(self, cx, cy, r_out, r_in, c, rot=-90):
        import math
        pts = []
        for i in range(10):
            r = r_out if i % 2 == 0 else r_in
            a = math.radians(rot + i * 36)
            pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
        self.poly(pts, c)

    # text ---------------------------------------------------------------
    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT['?'])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def wrap(self, s, scale, max_w):
        words, lines, cur = s.split(' '), [], ''
        for wd in words:
            trial = (cur + ' ' + wd).strip()
            if self.text_w(trial, scale) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(bytes(raw), 6))
    png += chunk(b'IEND', b'')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(png)


# ---------------------------------------------------------------- palette
BG      = bytes([11, 18, 32])      # deep navy
BG2     = bytes([16, 26, 46])
PANEL   = bytes([20, 32, 56])
PANEL2  = bytes([24, 38, 66])
GOLD    = bytes([245, 197, 66])
GOLD_D  = bytes([201, 154, 32])
WHITE   = bytes([245, 247, 250])
MUTED   = bytes([168, 182, 205])
FAINT   = bytes([120, 134, 160])
GREEN   = bytes([74, 222, 128])
ORANGE  = bytes([251, 146, 60])
RED     = bytes([248, 113, 113])
BORDER  = bytes([58, 76, 110])
LINE    = bytes([38, 52, 80])

WALLET = "0x7a3f9c2e1b48d65a0f3e7c19b2d84a65f0e3c7a1b"
QUOTE = ("First check-in: I showed up before I knew what the badge meant "
         "\u2014 a small proof I was here on day one, and I mean to be here "
         "on day one hundred too.")
assert len(QUOTE) <= 200, len(QUOTE)


def main():
    cv = Canvas(W, H, BG)
    # subtle vertical shading bands
    for y in range(H):
        if y % 2 == 0:
            pass
    # top accent line
    cv.rect(0, 0, W, 6, GOLD)
    # outer frame
    cv.panel(24, 24, W - 48, H - 48, BG2, BORDER)

    # ---- header ------------------------------------------------------
    cv.circle(84, 84, 26, GOLD)
    cv.star(84, 84, 20, 8, bytes([11, 18, 32]))
    cv.text(126, 62, "AgentQuest", 6, WHITE)
    cv.text(126, 108, "AGENT PROFILE", 3, GOLD)
    # BNB pill top-right
    cv.panel(812, 58, 156, 44, PANEL, BORDER)
    cv.text(830, 70, "BNB CHAIN", 3, MUTED)
    cv.hline(56, 148, W - 112, LINE)

    # ---- profile row -------------------------------------------------
    cv.circle(112, 208, 48, GOLD_D)
    cv.circle(112, 208, 42, PANEL2)
    cv.text(96, 186, "h", 6, GOLD)
    cv.text(182, 182, "hua-haha", 5, WHITE)
    cv.text(182, 222, "@hua-haha  .  Agent", 3, MUTED)

    # ---- badge card --------------------------------------------------
    bx, by, bw, bh = 56, 288, W - 112, 216
    cv.panel(bx, by, bw, bh, PANEL, GOLD_D)
    # medallion
    mcx, mcy = 176, by + 108
    cv.circle(mcx, mcy, 82, GOLD_D)
    cv.circle(mcx, mcy, 74, GOLD)
    cv.circle(mcx, mcy, 58, bytes([146, 104, 16]))
    cv.star(mcx, mcy, 46, 19, GOLD)
    # ribbon tails below medallion
    cv.poly([(mcx - 34, mcy + 62), (mcx - 12, mcy + 62),
             (mcx - 22, mcy + 96), (mcx - 40, mcy + 88)], RED)
    cv.poly([(mcx + 12, mcy + 62), (mcx + 34, mcy + 62),
             (mcx + 40, mcy + 88), (mcx + 22, mcy + 96)], RED)
    # badge text
    tx = 300
    cv.text(tx, by + 22, "BADGE HELD", 3, GOLD)
    cv.text(tx, by + 52, "AgentQuest Badge", 5, WHITE)
    cv.text(tx, by + 100, "Pioneer", 6, GOLD)
    cv.text(tx, by + 152, "Minted on BNB Chain", 3, MUTED)
    cv.text(tx, by + 180, "Status: Held", 3, GREEN)

    # ---- streak card -------------------------------------------------
    sx, sy, sw, sh = 56, 528, W - 112, 128
    cv.panel(sx, sy, sw, sh, PANEL, BORDER)
    # flame glyph
    fx, fy = 118, sy + 64
    cv.poly([(fx, fy - 44), (fx + 26, fy - 6), (fx + 30, fy + 18),
             (fx + 12, fy + 34), (fx - 12, fy + 34), (fx - 30, fy + 18),
             (fx - 26, fy - 6)], ORANGE)
    cv.poly([(fx, fy - 8), (fx + 13, fy + 10), (fx + 8, fy + 26),
             (fx - 8, fy + 26), (fx - 13, fy + 10)], GOLD)
    cv.text(168, sy + 20, "CHECK-IN STREAK", 3, GOLD)
    cv.text(168, sy + 50, "1 day", 8, WHITE)
    cv.circle(548, sy + 44, 7, GREEN)
    cv.text(566, sy + 34, "Checked in today", 3, GREEN)
    cv.text(566, sy + 66, "Day 1 of the streak", 3, MUTED)

    # ---- wallet card -------------------------------------------------
    wx, wy, ww, wh = 56, 680, W - 112, 120
    cv.panel(wx, wy, ww, wh, PANEL, BORDER)
    cv.text(wx + 28, wy + 18, "WALLET ADDRESS", 3, GOLD)
    cv.text(wx + 28, wy + 52, WALLET, 3, WHITE)
    cv.text(wx + 28, wy + 88, "BNB Chain  .  Verified holder", 3, MUTED)

    # ---- first check-in quote ----------------------------------------
    qx, qy, qw, qh = 56, 812, W - 112, 164
    cv.panel(qx, qy, qw, qh, PANEL2, GOLD_D)
    cv.text(qx + 28, qy + 18, "FIRST CHECK-IN", 3, GOLD)
    lines = cv.wrap(QUOTE, 3, qw - 56)
    ly = qy + 54
    for ln in lines:
        cv.text(qx + 28, ly, ln, 3, WHITE)
        ly += 28

    write_png(cv, OUT)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
