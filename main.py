#!/usr/bin/env python3
"""THE WORLD TODAY - Friday 4 December 2026.
Draws a one-page world-news front page as a 1024x1024 PNG, stdlib only.
Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
Deterministic: fixed palette, fixed geometry, no time, no randomness.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---- palette -------------------------------------------------------------
PAPER = (247, 243, 234)
INK = (17, 17, 17)
RED = (200, 16, 46)
DARKRED = (150, 8, 30)
NAVY = (11, 31, 58)
GOLD = (184, 134, 11)
GREEN = (14, 122, 62)
GREY = (110, 108, 100)
LIGHT = (232, 227, 214)
WHITE = (255, 255, 255)
BLUE = (24, 68, 140)

# ---- 5x7 bitmap font (uppercase + digits + punctuation) ------------------
FONT = {
    'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    'D': (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    'E': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    'F': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'J': (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    '0': (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    '1': (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    '2': (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    '3': (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    '4': (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    '5': (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    '6': (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    '7': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    '8': (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    '9': (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ',': (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    '-': (0, 0, 0, 0x1F, 0, 0, 0),
    '%': (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    '$': (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    '(': (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ')': (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    '?': (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    '&': (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    '/': (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    '+': (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    '=': (0, 0, 0x1F, 0, 0x1F, 0, 0),
    ':': (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ';': (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    '"': (0x0A, 0x0A, 0x0A, 0, 0, 0, 0),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        row = bytearray(bg * w)
        self.px = [bytearray(row) for _ in range(h)]

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            r = self.px[y]
            r[x * 3] = c[0]
            r[x * 3 + 1] = c[1]
            r[x * 3 + 2] = c[2]

    def rect(self, x, y, w, h, c):
        for yy in range(max(0, y), min(self.h, y + h)):
            r = self.px[yy]
            for xx in range(max(0, x), min(self.w, x + w)):
                r[xx * 3] = c[0]
                r[xx * 3 + 1] = c[1]
                r[xx * 3 + 2] = c[2]

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                break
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
                    if r * r - 2 * r <= d <= r * r:
                        self.set(xx, yy, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
                cc = 1 - a - b
                if a >= 0 and b >= 0 and cc >= 0:
                    self.set(xx, yy, c)


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, c):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[' '])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    cv.rect(cx + col * scale, y + row * scale, scale, scale, c)
        cx += 6 * scale
    return cx


def draw_text_centered(cv, cx, y, s, scale, c):
    draw_text(cv, cx - text_w(s, scale) // 2, y, s, scale, c)


def wrap(s, scale, max_w):
    """Greedy word wrap; returns list of lines fitting max_w pixels."""
    lines, cur = [], ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, lines, scale, c, leading=None):
    if leading is None:
        leading = 9 * scale
    for ln in lines:
        draw_text(cv, x, y, ln, scale, c)
        y += leading
    return y


def png_bytes(cv):
    raw = bytearray()
    for row in cv.px:
        raw.append(0)
        raw.extend(row)
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ---- page drawing --------------------------------------------------------
M = 28  # margin


def draw_masthead(cv):
    cv.rect(0, 0, W, 92, NAVY)
    cv.rect(0, 92, W, 4, GOLD)
    draw_text_centered(cv, W // 2, 18, "THE WORLD TODAY", 7, WHITE)
    draw_text_centered(cv, W // 2, 71, "ONE IMAGE  -  EVERY STORY THAT MATTERED", 2, GOLD)
    cv.rect(0, 96, W, 40, RED)
    draw_text_centered(cv, W // 2, 106, "FRIDAY, 4 DECEMBER 2026", 3, WHITE)


def draw_chart(cv, x, y, w, h):
    """Bitcoin's plunge through the day: $59,800 -> $52,530, low $50,713."""
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, h, INK)  # placeholder overwritten by inner fill below
    cv.rect(x + 2, y + 2, w - 4, h - 4, (250, 248, 242))
    draw_text(cv, x + 14, y + 12, "BITCOIN  BTC/USD", 2, GREY)
    draw_text(cv, x + 14, y + 34, "$52,530", 5, RED)
    draw_text(cv, x + 14, y + 76, "-11.9% TODAY", 3, RED)
    draw_text(cv, x + 14, y + 100, "LOW $50,713 - 2-YEAR LOW", 2, INK)
    # plot area
    px, py, pw, ph = x + 14, y + 128, w - 28, h - 190
    lo, hi = 50000, 61000
    pts = [(59800, 0.00), (58900, 0.12), (57200, 0.26), (55400, 0.42),
           (53100, 0.60), (50713, 0.78), (52530, 1.00)]
    # gridlines + labels
    for v in (50000, 55000, 60000):
        gy = py + ph - (v - lo) * ph // (hi - lo)
        cv.hline(px, gy, pw, LIGHT, 1)
        draw_text(cv, px, gy - 16, "$%dK" % (v // 1000), 1, GREY)
    cv.rect(px, py, pw, 2, INK)
    cv.rect(px, py + ph, pw, 2, INK)
    cv.rect(px, py, 2, ph, INK)
    cv.rect(px + pw, py, 2, ph, INK)
    # area under the line, pale red
    prev = None
    for val, fx in pts:
        cxp = px + int(fx * pw)
        cyp = py + ph - (val - lo) * ph // (hi - lo)
        if prev is not None:
            cv.line(prev[0], prev[1], cxp, cyp, (240, 190, 195), 1)
        prev = (cxp, cyp)
    prev = None
    for val, fx in pts:
        cxp = px + int(fx * pw)
        cyp = py + ph - (val - lo) * ph // (hi - lo)
        if prev is not None:
            cv.line(prev[0], prev[1], cxp, cyp, RED, 4)
        prev = (cxp, cyp)
    for val, fx in pts:
        cxp = px + int(fx * pw)
        cyp = py + ph - (val - lo) * ph // (hi - lo)
        cv.circle(cxp, cyp, 4, DARKRED)
    # gold counter-panel
    gy = y + h - 52
    cv.rect(x + 14, gy, w - 28, 40, (246, 232, 190))
    draw_text(cv, x + 24, gy + 8, "GOLD  $3,768  +2.4%", 2, GOLD)
    draw_text(cv, x + 24, gy + 24, "SAFE HAVEN SURGES AS CRYPTO SINKS", 1, INK)


def draw_lead(cv):
    y = 152
    draw_text(cv, M, y, "MARKETS IN TURMOIL", 2, RED)
    y += 30
    draw_text(cv, M, y, "BITCOIN", 8, INK)
    y += 58
    draw_text(cv, M, y, "CRASHES", 8, RED)
    y += 58
    draw_text(cv, M, y, "AS QUANTUM ALARM", 4, INK)
    y += 30
    draw_text(cv, M, y, "SHAKES CRYPTO", 4, INK)
    y += 40
    body = [
        "US SECURITY AGENCIES WARN AI",
        "BREAKTHROUGHS THREATEN TODAY'S",
        "ENCRYPTION - AND URGE A RUSH TO",
        "POST-QUANTUM DEFENCES.",
        "CRYPTO LOSES $200BN IN A DAY.",
        "BITCOIN HITS A TWO-YEAR LOW.",
    ]
    yy = draw_para(cv, M, y, body, 2, INK, leading=20)
    return yy


def chip_icon(cv, x, y, s):
    cv.rect(x, y, s, s, NAVY)
    cv.rect(x + s // 4, y + s // 4, s // 2, s // 2, GOLD)
    for i in range(3):
        cv.rect(x + s // 6 + i * s // 3, y - 8, 6, 8, INK)
        cv.rect(x + s // 6 + i * s // 3, y + s, 6, 8, INK)
        cv.rect(x - 8, y + s // 6 + i * s // 3, 8, 6, INK)
        cv.rect(x + s, y + s // 6 + i * s // 3, 8, 6, INK)


def train_icon(cv, x, y, w, h):
    cv.rect(x, y, w, h, RED)
    cv.rect(x + 8, y + 8, w - 16, h // 3, WHITE)
    for i in range(3):
        cv.rect(x + 12 + i * (w // 3), y + 12, w // 5, h // 4, NAVY)
    cv.rect(x, y + h - 10, w, 10, INK)
    for i in range(3):
        cv.circle(x + 18 + i * (w // 3), y + h + 2, 7, INK)
    cv.line(x + w, y + h // 2, x + w + 26, y + h // 2, INK, 3)


def parliament_icon(cv, x, y, w, h):
    cv.triangle(x, y + h // 3, x + w // 2, y, x + w, y + h // 3, NAVY)
    cv.rect(x, y + h // 3, w, 6, NAVY)
    for i in range(4):
        cv.rect(x + 6 + i * (w // 4), y + h // 3 + 6, 8, h * 2 // 3 - 6, NAVY)
    cv.rect(x, y + h - 6, w, 6, NAVY)


def draw_panel(cv, x, y, w, h, kicker, head, body, icon):
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, 4, NAVY)
    if icon is chip_icon:
        chip_icon(cv, x + 14, y + 18, 52)
    elif icon is train_icon:
        train_icon(cv, x + 14, y + 18, 84, 52)
    elif icon is parliament_icon:
        parliament_icon(cv, x + 14, y + 18, 84, 52)
    draw_text(cv, x + 14, y + 82, kicker, 2, RED)
    yy = y + 106
    for ln in wrap(head, 3, w - 28):
        draw_text(cv, x + 14, yy, ln, 3, INK)
        yy += 28
    yy += 6
    draw_para(cv, x + 14, yy, wrap(body, 2, w - 28), 2, (60, 58, 52), leading=20)


def draw_ticker(cv, y):
    cv.rect(0, y, W, 64, NAVY)
    items = [("BTC", "-11.9%", RED), ("GOLD", "+2.4%", GOLD),
             ("S&P 500", "+0.06%", GREEN), ("NIKKEI", "+1.6%", GREEN),
             ("OIL", "-3.2%", RED), ("ETH", "-4.4%", RED)]
    for i, (name, val, col) in enumerate(items):
        x = M + i * 162
        draw_text(cv, x, y + 12, name, 2, WHITE)
        draw_text(cv, x, y + 34, val, 3, col if col != GOLD else (232, 196, 60))
    cv.rect(0, y + 64, W, 3, GOLD)


def draw_also(cv, y):
    draw_text(cv, M, y, "ALSO TODAY", 2, RED)
    lines = [
        "7.5 QUAKE OFF ALASKA - TSUNAMI WARNING; 5.5 QUAKE IN TURKEY.",
        "US JOBS REPORT DUE TODAY, AHEAD OF THE FED DECISION ON 9 DEC.",
        "GUKESH DRAWS GAME 7 AT THE WORLD CHESS CHAMPIONSHIP, GENEVA.",
        "STRONGEST EL NINO EVER RECORDED SET TO PEAK, WARNS THE UN.",
    ]
    yy = y + 24
    for ln in lines:
        draw_text(cv, M + 16, yy, "*", 2, RED)
        yy = draw_para(cv, M + 34, yy, wrap(ln, 2, W - 2 * M - 34), 2, INK, leading=18)
        yy += 2
    return yy


def draw_page(cv):
    cv.rect(0, 0, W, H, PAPER)
    draw_masthead(cv)
    draw_lead(cv)
    draw_chart(cv, 640, 152, 356, 360)
    # three story panels
    py = 528
    pw = (W - 2 * M - 24) // 3
    draw_panel(cv, M, py, pw, 240, "WASHINGTON",
               "HUANG GRILLED IN SENATE",
               "HUANG ADMITS ITS AI CHIPS WERE LIKELY SMUGGLED INTO CHINA.",
               chip_icon)
    draw_panel(cv, M + pw + 12, py, pw, 240, "BEIJING",
               "KIM ARRIVES BY TRAIN",
               "FIRST STATE VISIT TO CHINA IN 15 YEARS, AT XI JINPING'S INVITATION.",
               train_icon)
    draw_panel(cv, M + 2 * pw + 24, py, pw, 240, "NEW DELHI",
               "INDIA PASSES KEY BILLS",
               "WOMEN'S RESERVATION AND DELIMITATION BILLS PASS.",
               parliament_icon)
    draw_ticker(cv, 780)
    draw_also(cv, 860)
    cv.hline(M, 976, W - 2 * M, INK, 2)
    draw_text_centered(cv, W // 2, 986, "THE WORLD TODAY  -  FRIDAY 4 DECEMBER 2026", 1, GREY)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = Canvas(W, H, PAPER)
    draw_page(cv)
    data = png_bytes(cv)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()
