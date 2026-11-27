"""Sum up 26 November 2026 world news in one image.

Pure-stdlib Python 3.13 program. It draws a newspaper front page
(1024x1024 PNG) with the day's six biggest stories, verified against
multiple news sources for 26 November 2026, and writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Stories pictured (all first reported / happened 26 Nov 2026):
  1. Cairo fuel-tanker explosion kills 31 (Egypt)
  2. US proposes new tariffs on 14 economies (trade)
  3. Storm postpones the 100th Macy's Thanksgiving parade (USA)
  4. Houthi projectile hits Jazan refinery, 1 killed (Saudi Arabia)
  5. Russian missile/drone strikes hit Kyiv and Kharkiv (Ukraine)
  6. Sea mines hit two oil tankers near Oman (Strait of Hormuz)
Footer ticker: Dow tops 50,000; ECB names de Cos; UK migration
lowest since 1997; NATO AWACS over Poland; Guinea-Bissau vote
delayed; 13 dead in an Indonesia mine flood.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs, drawn by hand for this entry. '#' is ink, '.' is
# blank. Only the characters the page needs are defined.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".....", ".##..", ".#..."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "*": (".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
}

# ---------------------------------------------------------------- canvas
PAPER = (247, 243, 234)
INK = (22, 22, 22)
NAVY = (22, 35, 63)
RED = (179, 32, 44)
WHITE = (255, 255, 255)


class Canvas:
    """An RGB framebuffer with small drawing helpers."""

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
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def hline(self, x, y, w, color):
        self.fill_rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.fill_rect(x, y, 1, h, color)

    def line(self, x0, y0, x1, y1, color):
        """Bresenham line, 1px wide."""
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

    def thick_line(self, x0, y0, x1, y1, color, t=3):
        for oy in range(-(t // 2), t // 2 + 1):
            for ox in range(-(t // 2), t // 2 + 1):
                self.line(x0 + ox, y0 + oy, x1 + ox, y1 + oy, color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0:
                    self.set(xx, yy, color)

    def triangle(self, ax, ay, bx, by, cx, cy, color):
        """Scanline-filled triangle."""
        pts = sorted(((ax, ay), (bx, by), (cx, cy)), key=lambda p: p[1])
        (x0, y0), (x1, y1), (x2, y2) = pts
        for y in range(y0, y2 + 1):
            xs = []
            for (px, py), (qx, qy) in (((x0, y0), (x1, y1)),
                                       ((x1, y1), (x2, y2)),
                                       ((x0, y0), (x2, y2))):
                if py == qy:
                    continue
                if min(py, qy) <= y <= max(py, qy):
                    xs.append(px + (qx - px) * (y - py) / (qy - py))
            if len(xs) >= 2:
                self.hline(int(min(xs)), y, int(max(xs)) - int(min(xs)) + 1,
                           color)


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, text, color, scale):
    """Draw text with the 5x7 font; returns the width in pixels."""
    text = text.upper()
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "#":
                    cv.fill_rect(cx + col * scale, y + row * scale,
                                 scale, scale, color)
        cx += 6 * scale
    return cx - x - scale


def wrap_text(text, max_chars):
    """Greedy word wrap; returns a list of lines."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_text_block(cv, x, y, text, color, scale, max_chars, line_gap):
    lines = wrap_text(text, max_chars)
    for i, line in enumerate(lines):
        draw_text(cv, x, y + i * (7 * scale + line_gap), line, color, scale)
    return len(lines)


# ------------------------------------------------------------------- png
def write_png(path, cv):
    """Write the framebuffer as a deterministic RGB PNG (stdlib only)."""
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# ------------------------------------------------------------------- icons
GREY = (120, 120, 120)
SMOKE = (150, 150, 155)
ORANGE = (255, 120, 0)
YELLOW = (255, 200, 0)
FLAME_RED = (220, 60, 30)
SEA = (40, 110, 170)
DARK = (40, 45, 60)


def icon_tanker(cv, ix, iy):
    cv.circle(ix + 42, iy + 18, 12, SMOKE)
    cv.circle(ix + 70, iy + 8, 14, SMOKE)
    cv.circle(ix + 98, iy + 20, 11, SMOKE)
    cv.triangle(ix + 22, iy + 66, ix + 34, iy + 34, ix + 46, iy + 66, ORANGE)
    cv.triangle(ix + 44, iy + 66, ix + 56, iy + 40, ix + 68, iy + 66, YELLOW)
    cv.triangle(ix + 66, iy + 66, ix + 78, iy + 36, ix + 90, iy + 66, ORANGE)
    cv.fill_rect(ix + 8, iy + 70, 100, 42, (200, 80, 20))
    cv.ellipse(ix + 8, iy + 91, 8, 21, (200, 80, 20))
    cv.fill_rect(ix + 108, iy + 82, 30, 30, (180, 60, 20))
    cv.fill_rect(ix + 116, iy + 88, 14, 12, (180, 220, 240))
    cv.circle(ix + 30, iy + 118, 10, INK)
    cv.circle(ix + 90, iy + 118, 10, INK)
    cv.circle(ix + 124, iy + 118, 10, INK)
    cv.circle(ix + 30, iy + 118, 4, WHITE)
    cv.circle(ix + 90, iy + 118, 4, WHITE)
    cv.circle(ix + 124, iy + 118, 4, WHITE)
    cv.hline(ix, iy + 132, 144, (150, 140, 120))


def icon_ship(cv, ix, iy):
    cv.fill_rect(ix + 22, iy + 64, 26, 24, (200, 60, 40))
    cv.fill_rect(ix + 50, iy + 64, 26, 24, (40, 140, 60))
    cv.fill_rect(ix + 78, iy + 64, 26, 24, (220, 180, 40))
    cv.fill_rect(ix + 36, iy + 40, 26, 24, (60, 90, 160))
    cv.fill_rect(ix + 64, iy + 40, 26, 24, (200, 120, 40))
    cv.fill_rect(ix + 108, iy + 58, 18, 30, WHITE)
    cv.fill_rect(ix + 112, iy + 62, 10, 6, (180, 220, 240))
    cv.fill_rect(ix + 10, iy + 88, 120, 22, (30, 60, 110))
    cv.triangle(ix + 130, iy + 88, ix + 148, iy + 99, ix + 130, iy + 110,
                (30, 60, 110))
    cv.hline(ix + 4, iy + 122, 140, SEA)
    cv.hline(ix + 14, iy + 134, 120, SEA)


def icon_parade(cv, ix, iy):
    cv.ellipse(ix + 96, iy + 18, 26, 13, SMOKE)
    cv.ellipse(ix + 118, iy + 12, 20, 11, (160, 160, 168))
    cv.ellipse(ix + 76, iy + 24, 18, 10, SMOKE)
    for dx in (86, 100, 114, 128):
        cv.vline(ix + dx, iy + 32, 10, SEA)
    cv.thick_line(ix + 128, iy + 44, ix + 120, iy + 56, YELLOW, 3)
    cv.thick_line(ix + 120, iy + 56, ix + 128, iy + 68, YELLOW, 3)
    cv.ellipse(ix + 56, iy + 82, 42, 46, (200, 40, 60))
    cv.vline(ix + 38, iy + 40, 84, (160, 30, 45))
    cv.vline(ix + 74, iy + 40, 84, (160, 30, 45))
    cv.line(ix + 34, iy + 122, ix + 56, iy + 140, INK)
    cv.line(ix + 78, iy + 122, ix + 56, iy + 140, INK)
    cv.fill_rect(ix + 46, iy + 140, 20, 14, (120, 80, 40))


def icon_refinery(cv, ix, iy):
    cv.triangle(ix + 104, iy + 52, ix + 116, iy + 18, ix + 128, iy + 52,
                YELLOW)
    cv.triangle(ix + 98, iy + 52, ix + 116, iy + 30, ix + 134, iy + 52,
                ORANGE)
    cv.circle(ix + 116, iy + 44, 10, YELLOW)
    cv.fill_rect(ix + 12, iy + 60, 26, 70, (90, 90, 100))
    cv.fill_rect(ix + 44, iy + 44, 26, 86, (110, 110, 120))
    cv.fill_rect(ix + 76, iy + 70, 26, 60, (80, 80, 90))
    cv.ellipse(ix + 25, iy + 60, 13, 6, (90, 90, 100))
    cv.ellipse(ix + 57, iy + 44, 13, 6, (110, 110, 120))
    cv.ellipse(ix + 89, iy + 70, 13, 6, (80, 80, 90))
    cv.triangle(ix + 52, iy + 44, ix + 57, iy + 30, ix + 62, iy + 44, ORANGE)
    cv.hline(ix + 8, iy + 100, 100, DARK)
    cv.hline(ix, iy + 132, 144, (150, 140, 120))


def icon_city(cv, ix, iy):
    cv.circle(ix + 96, iy + 30, 8, SMOKE)
    cv.circle(ix + 82, iy + 42, 10, SMOKE)
    cv.fill_rect(ix + 10, iy + 60, 34, 70, (70, 80, 100))
    cv.fill_rect(ix + 50, iy + 40, 34, 90, (90, 95, 115))
    for wy in (52, 66, 80, 94, 108):
        for wx in (18, 28, 58, 68):
            cv.fill_rect(ix + wx, iy + wy, 5, 6, (255, 220, 120))
    cv.thick_line(ix + 128, iy + 8, ix + 84, iy + 52, (110, 110, 115), 3)
    cv.triangle(ix + 84, iy + 52, ix + 76, iy + 44, ix + 92, iy + 44,
                FLAME_RED)
    cv.circle(ix + 30, iy + 122, 16, ORANGE)
    cv.circle(ix + 30, iy + 122, 9, YELLOW)
    cv.hline(ix, iy + 132, 144, (150, 140, 120))


def icon_mine(cv, ix, iy):
    cv.fill_rect(ix + 8, iy + 92, 110, 20, (20, 40, 70))
    cv.fill_rect(ix + 22, iy + 72, 40, 20, (60, 90, 140))
    cv.fill_rect(ix + 96, iy + 72, 14, 20, (200, 60, 40))
    cv.fill_rect(ix + 66, iy + 80, 24, 12, (30, 60, 110))
    for dx, dy in ((-16, 0), (16, 0), (0, -16), (0, 16),
                   (-11, -11), (11, -11), (-11, 11), (11, 11)):
        cv.thick_line(ix + 118 + dx, iy + 52 + dy, ix + 118, iy + 52, INK, 2)
    cv.circle(ix + 118, iy + 52, 12, INK)
    cv.circle(ix + 118, iy + 52, 5, (90, 90, 90))
    cv.triangle(ix + 84, iy + 66, ix + 92, iy + 44, ix + 100, iy + 66, ORANGE)
    cv.hline(ix + 4, iy + 122, 140, SEA)
    cv.hline(ix + 14, iy + 134, 120, SEA)


PANELS = [
    # (category, header color, icon, headline lines, caption)
    ("EGYPT", (192, 57, 43), icon_tanker,
     ["31 KILLED IN", "CAIRO TANKER FIRE"],
     "Tanker blast on ring road kills 31; 27 cars burn."),
    ("TRADE", (31, 78, 121), icon_ship,
     ["US TARIFFS HIT", "14 NATIONS"],
     "China, EU, Brazil face duties up to 20%."),
    ("UNITED STATES", (14, 124, 123), icon_parade,
     ["STORM HALTS", "MACY'S PARADE"],
     "100th parade moved to Saturday; 900k lose power."),
    ("SAUDI ARABIA", (123, 31, 31), icon_refinery,
     ["HOUTHIS HIT", "JAZAN REFINERY"],
     "One worker killed; plant shut after strike."),
    ("UKRAINE", (44, 74, 107), icon_city,
     ["RUSSIAN STRIKES", "HIT KYIV"],
     "113 drones overnight; 3 killed in Kharkiv."),
    ("STRAIT OF HORMUZ", (20, 90, 90), icon_mine,
     ["MINES HIT TWO", "OIL TANKERS"],
     "Blasts near Oman as Gulf tensions flare."),
]


def draw_panel(cv, x, y, w, h, category, color, icon, headline, caption):
    cv.fill_rect(x, y, w, h, (216, 210, 196))
    cv.fill_rect(x + 2, y + 2, w - 4, h - 4, WHITE)
    cv.fill_rect(x + 2, y + 2, w - 4, 34, color)
    draw_text(cv, x + 14, y + 11, category, WHITE, 2)
    icon(cv, x + 14, y + 44)
    tx = x + 164
    draw_text(cv, tx, y + 52, headline[0], INK, 3)
    draw_text(cv, tx, y + 82, headline[1], INK, 3)
    draw_text_block(cv, tx, y + 126, caption, (70, 70, 70), 2, 25, 6)


def build():
    cv = Canvas(W, H, PAPER)
    # Masthead
    cv.fill_rect(0, 0, W, 118, NAVY)
    title = "THE WORLD IN ONE DAY"
    draw_text(cv, (W - text_width(title, 5)) // 2, 26, title, WHITE, 5)
    sub = "THE DAY'S WORLD NEWS, IN ONE PICTURE"
    draw_text(cv, (W - text_width(sub, 2)) // 2, 88, sub, (200, 205, 220), 2)
    # Date band
    cv.fill_rect(0, 118, W, 78, RED)
    date = "THURSDAY 26 NOVEMBER 2026"
    draw_text(cv, (W - text_width(date, 5)) // 2, 140, date, WHITE, 5)
    # Six story panels, 2 columns x 3 rows
    xs = (16, 520)
    ys = (212, 446, 680)
    for i, (cat, color, icon, headline, caption) in enumerate(PANELS):
        draw_panel(cv, xs[i % 2], ys[i // 2], 488, 218,
                   cat, color, icon, headline, caption)
    # Footer ticker
    cv.fill_rect(0, 914, W, 110, NAVY)
    tick1 = "DOW TOPS 50,000  *  ECB NAMES DE COS  *  UK MIGRATION LOWEST SINCE 1997"
    draw_text(cv, (W - text_width(tick1, 2)) // 2, 930, tick1, WHITE, 2)
    tick2 = "NATO AWACS OVER POLAND  *  GUINEA-BISSAU VOTE DELAYED  *  13 DEAD IN INDONESIA MINE"
    draw_text(cv, (W - text_width(tick2, 2)) // 2, 962, tick2,
              (200, 205, 220), 2)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, build())
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
