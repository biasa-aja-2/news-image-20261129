"""The World in One Day - Sunday, 29 November 2026.

A one-page newspaper drawn entirely in pure Python (stdlib only):
a 1024x1024 front page summing up the day's world news. No image
files, no network, no fonts on disk - every glyph is drawn from a
hand-made 5x7 dot font and every picture is painted with rectangles,
lines, circles and triangles. The output is deterministic: running
twice writes byte-identical PNGs.
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 230)
INK = (24, 22, 18)
RED = (168, 35, 26)
NAVY = (30, 58, 92)
TEAL = (15, 118, 110)
GOLD = (176, 132, 20)
GREY = (110, 104, 92)
LIGHT = (232, 226, 212)
SKY = (178, 208, 224)
SUN = (232, 164, 32)

# ---------------------------------------------------------------- font
# Each glyph is 7 rows of 5 dots, written as seven 5-char strings
# joined with "|". "#" is a filled dot, "." is blank.

FONT_RAW = {
    "A": ".###.|#...#|#...#|#####|#...#|#...#|#...#",
    "B": "####.|#...#|#...#|####.|#...#|#...#|####.",
    "C": ".####|#....|#....|#....|#....|#....|.####",
    "D": "####.|#...#|#...#|#...#|#...#|#...#|####.",
    "E": "#####|#....|#....|####.|#....|#....|#####",
    "F": "#####|#....|#....|####.|#....|#....|#....",
    "G": ".####|#....|#....|#.###|#...#|#...#|.###.",
    "H": "#...#|#...#|#...#|#####|#...#|#...#|#...#",
    "I": "#####|..#..|..#..|..#..|..#..|..#..|#####",
    "J": "..###|...#.|...#.|...#.|...#.|#..#.|.##..",
    "K": "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#",
    "L": "#....|#....|#....|#....|#....|#....|#####",
    "M": "#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#",
    "N": "#...#|##..#|##..#|#.#.#|#..##|#..##|#...#",
    "O": ".###.|#...#|#...#|#...#|#...#|#...#|.###.",
    "P": "####.|#...#|#...#|####.|#....|#....|#....",
    "Q": ".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#",
    "R": "####.|#...#|#...#|####.|#.#..|#..#.|#...#",
    "S": ".####|#....|#....|.###.|....#|....#|####.",
    "T": "#####|..#..|..#..|..#..|..#..|..#..|..#..",
    "U": "#...#|#...#|#...#|#...#|#...#|#...#|.###.",
    "V": "#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
    "W": "#...#|#...#|#...#|#.#.#|#.#.#|##.##|#...#",
    "X": "#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#",
    "Y": "#...#|#...#|.#.#.|..#..|..#..|..#..|..#..",
    "Z": "#####|....#|...#.|..#..|.#...|#....|#####",
    "a": ".....|.....|.###.|....#|.####|#...#|.###.",
    "b": "#....|#....|####.|#...#|#...#|#...#|####.",
    "c": ".....|.....|.####|#....|#....|#....|.####",
    "d": "....#|....#|.####|#...#|#...#|#...#|.####",
    "e": ".....|.....|.###.|#...#|#####|#....|.###.",
    "f": "..##.|.#...|.#...|####.|.#...|.#...|.#...",
    "g": ".....|.....|.####|#...#|#...#|.####|....#|.###.",
    "h": "#....|#....|####.|#...#|#...#|#...#|#...#",
    "i": "..#..|.....|.##..|..#..|..#..|..#..|.###.",
    "j": "...#.|.....|..##.|...#.|...#.|...#.|.##..",
    "k": "#....|#....|#..#.|#.#..|##...|#.#..|#..#.",
    "l": ".##..|..#..|..#..|..#..|..#..|..#..|.###.",
    "m": ".....|.....|##.#.|#.#.#|#.#.#|#.#.#|#.#.#",
    "n": ".....|.....|####.|#...#|#...#|#...#|#...#",
    "o": ".....|.....|.###.|#...#|#...#|#...#|.###.",
    "p": ".....|.....|####.|#...#|#...#|####.|#....|#....",
    "q": ".....|.....|.####|#...#|#...#|.####|....#|....#",
    "r": ".....|.....|#.##.|##..#|#....|#....|#....",
    "s": ".....|.....|.####|#....|.###.|....#|####.",
    "t": ".#...|.#...|####.|.#...|.#...|.#...|..##.",
    "u": ".....|.....|#...#|#...#|#...#|#...#|.###.",
    "v": ".....|.....|#...#|#...#|#...#|.#.#.|..#..",
    "w": ".....|.....|#...#|#.#.#|#.#.#|#.#.#|.#.#.",
    "x": ".....|.....|#...#|.#.#.|..#..|.#.#.|#...#",
    "y": ".....|.....|#...#|#...#|#...#|.####|....#|.###.",
    "z": ".....|.....|#####|...#.|..#..|.#...|#####",
    "0": ".###.|#..##|#.#.#|##..#|#...#|#...#|.###.",
    "1": "..#..|.##..|..#..|..#..|..#..|..#..|.###.",
    "2": ".###.|#...#|....#|...#.|..#..|.#...|#####",
    "3": "####.|....#|....#|.###.|....#|....#|####.",
    "4": "...#.|..##.|.#.#.|#..#.|#####|...#.|...#.",
    "5": "#####|#....|####.|....#|....#|#...#|.###.",
    "6": ".###.|#....|#....|####.|#...#|#...#|.###.",
    "7": "#####|....#|...#.|...#.|..#..|..#..|..#..",
    "8": ".###.|#...#|#...#|.###.|#...#|#...#|.###.",
    "9": ".###.|#...#|#...#|.####|....#|....#|.###.",
    " ": ".....|.....|.....|.....|.....|.....|.....",
    ".": ".....|.....|.....|.....|.....|.....|.##..",
    ",": ".....|.....|.....|.....|.##..|.##..|.#...",
    "!": "..#..|..#..|..#..|..#..|..#..|.....|..#..",
    "?": ".###.|#...#|....#|...#.|..#..|.....|..#..",
    ":": ".....|.##..|.##..|.....|.##..|.##..|.....",
    ";": ".....|.##..|.##..|.....|.##..|.##..|.#...",
    "'": "..#..|..#..|..#..|.....|.....|.....|.....",
    '"': ".#.#.|.#.#.|.#.#.|.....|.....|.....|.....",
    "(": "...##|..#..|.#...|.#...|.#...|..#..|...##",
    ")": "##...|..#..|...#.|...#.|...#.|..#..|##...",
    "-": ".....|.....|.....|.###.|.....|.....|.....",
    "/": "....#|....#|...#.|..#..|.#...|#....|#....",
    "&": ".###.|#...#|#.#..|.#...|#.#.#|#..#.|.##.#",
    "%": "##..#|##.#.|...#.|..#..|.#...|#.##.|#..##",
    "+": ".....|..#..|..#..|.###.|..#..|..#..|.....",
    "=": ".....|.....|.###.|.....|.###.|.....|.....",
    "*": ".....|.#.#.|.###.|#####|.###.|.#.#.|.....",
    "_": ".....|.....|.....|.....|.....|.....|#####",
    "$": "..#..|.####|#.#..|.###.|..#.#|####.|..#..",
    "#": ".#.#.|.#.#.|#####|.#.#.|#####|.#.#.|.#.#.",
    "@": ".###.|#...#|#.###|#.#.#|#.###|#....|.###.",
    "<": "...#.|..#..|.#...|#....|.#...|..#..|...#.",
    ">": ".#...|..#..|...#.|....#|...#.|..#..|.#...",
    "|": "..#..|..#..|..#..|..#..|..#..|..#..|..#..",
}

GLYPHS = {ch: tuple(rows.split("|")) for ch, rows in FONT_RAW.items()}


def glyph_width(text, scale):
    """Pixel width of text at a scale (advance 6*scale per char)."""
    return len(text) * 6 * scale - scale


# ---------------------------------------------------------------- sheet
class Sheet:
    """A 1024x1024 RGB pixel buffer with tiny drawing verbs."""

    def __init__(self):
        self.buf = bytearray(PAPER * W * H)

    def dot(self, x, y, col):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.buf[i:i + 3] = bytes(col)

    def bar(self, x, y, w, h, col):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(W, x + w), min(H, y + h)
        row = bytes(col) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * W + x0) * 3
            self.buf[i:i + len(row)] = row

    def frame(self, x, y, w, h, col, t=1):
        self.bar(x, y, w, t, col)
        self.bar(x, y + h - t, w, t, col)
        self.bar(x, y, t, h, col)
        self.bar(x + w - t, y, t, h, col)

    def seg(self, x0, y0, x1, y1, col):
        """Bresenham line."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.dot(x0, y0, col)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def orb(self, cx, cy, r, col):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.dot(xx, yy, col)

    def wedge(self, ax, ay, bx, by, cx, cy, col):
        """Filled triangle, scanline fill."""
        pts = sorted([(ax, ay), (bx, by), (cx, cy)], key=lambda p: p[1])
        (x0, y0), (x1, y1), (x2, y2) = pts
        if y0 == y2:
            return
        def edge(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)
        for y in range(y0, y2 + 1):
            if y < y1:
                xa = edge(x0, y0, x1, y1, y)
                xb = edge(x0, y0, x2, y2, y)
            else:
                xa = edge(x1, y1, x2, y2, y)
                xb = edge(x0, y0, x2, y2, y)
            lo, hi = sorted([int(round(xa)), int(round(xb))])
            for xx in range(lo, hi + 1):
                self.dot(xx, y, col)

    def mark(self, ch, x, y, scale, col, bold=False):
        rows = GLYPHS.get(ch)
        if rows is None:
            rows = GLYPHS["?"]
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "#":
                    self.bar(x + rx * scale, y + ry * scale,
                             scale, scale, col)
                    if bold and scale >= 2:
                        self.bar(x + rx * scale + 1, y + ry * scale,
                                 scale - 1, scale, col)

    def sput(self, text, x, y, scale, col, bold=False):
        """Draw one line of text; return its pixel width."""
        cx = x
        for ch in text:
            self.mark(ch, cx, y, scale, col, bold)
            cx += 6 * scale
        return cx - x - scale

    def middle(self, text, cx, y, scale, col, bold=False):
        self.sput(text, cx - glyph_width(text, scale) // 2, y, scale, col, bold)

    def para(self, text, x, y, width, scale, col, pitch=None, bold=False):
        """Word-wrap text into lines; return y after the last line."""
        if pitch is None:
            pitch = 7 * scale + 2
        words = text.split(" ")
        lines = []
        cur = ""
        for wd in words:
            trial = wd if not cur else cur + " " + wd
            if glyph_width(trial, scale) <= width or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        for ln in lines:
            self.sput(ln, x, y, scale, col, bold)
            y += pitch
        return y


# ---------------------------------------------------------------- png
def save_png(sheet, path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        i = y * W * 3
        raw += sheet.buf[i:i + W * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    outdir = os.path.dirname(path)
    if outdir:
        os.makedirs(outdir, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


# ------------------------------------------------------- illustrations
# Every column carries a picture. Each scene is painted inside a
# box (x, y, w, h) with flat shapes: sky, ground, buildings, people,
# bursts, flags. Nothing is loaded from disk.

def scene_spain(sh, x, y, w, h):
    """Ballot box, Spanish flag and a queue of voters."""
    sh.bar(x, y, w, h, SKY)
    sh.bar(x, y + h - 26, w, 26, (198, 188, 164))
    # sun
    sh.orb(x + w - 42, y + 26, 15, SUN)
    # Spanish flag on a pole
    sh.bar(x + 22, y + 14, 3, h - 40, INK)
    sh.bar(x + 25, y + 16, 74, 10, RED)
    sh.bar(x + 25, y + 26, 74, 10, (247, 203, 32))
    sh.bar(x + 25, y + 36, 74, 10, RED)
    # ballot box
    bx, by = x + 130, y + h - 96
    sh.bar(bx, by, 110, 66, NAVY)
    sh.bar(bx, by, 110, 12, (240, 240, 235))
    sh.bar(bx + 44, by + 3, 22, 6, INK)
    sh.bar(bx + 8, by + 24, 94, 6, (240, 240, 235))
    sh.sput("VOTA", bx + 34, by + 38, 2, (240, 240, 235), bold=True)
    # ballot slip going in
    sh.bar(bx + 48, by - 16, 14, 16, PAPER)
    sh.frame(bx + 48, by - 16, 14, 16, INK)
    # voters: heads and shoulders
    for i, vx in enumerate([x + 268, x + 300, x + 332]):
        sh.orb(vx, y + h - 58, 9, (224, 178, 138) if i % 2 == 0 else (140, 96, 60))
        sh.bar(vx - 12, y + h - 50, 24, 24, [RED, NAVY, TEAL][i])
    # parliament dome in the distance
    sh.bar(x + 300, y + 62, 60, 30, (214, 204, 182))
    sh.orb(x + 330, y + 62, 18, (214, 204, 182))


def scene_myanmar(sh, x, y, w, h):
    """Pagoda under a smoke sky, blast burst, broken roof. Fits a 56px band."""
    import math
    sh.bar(x, y, w, h, (232, 190, 150))
    sh.bar(x, y + h - 8, w, 8, (120, 92, 66))
    # pagoda
    sh.bar(x + 24, y + h - 26, 44, 18, (196, 148, 60))
    sh.wedge(x + 18, y + h - 26, x + 74, y + h - 26, x + 46, y + h - 40,
             (168, 110, 40))
    sh.bar(x + 44, y + h - 48, 4, 8, (168, 110, 40))
    sh.bar(x + 32, y + h - 22, 7, 5, INK)
    sh.bar(x + 53, y + h - 22, 7, 5, INK)
    sh.bar(x + 32, y + h - 13, 7, 5, INK)
    sh.bar(x + 53, y + h - 13, 7, 5, INK)
    # blast burst
    cx, cy = x + w - 64, y + 24
    for ang in range(0, 360, 30):
        r = 18
        ex = cx + int(r * math.cos(math.radians(ang)))
        ey = cy + int(r * math.sin(math.radians(ang)))
        sh.seg(cx, cy, ex, ey, RED)
    sh.orb(cx, cy, 9, (247, 203, 32))
    sh.orb(cx, cy, 5, RED)
    # smoke
    for sx, sy, sr in [(x + w - 108, y + 12, 6), (x + w - 96, y + 7, 7),
                       (x + w - 84, y + 12, 5)]:
        sh.orb(sx, sy, sr, (96, 90, 84))
    # fallen roof beam
    sh.seg(x + 110, y + h - 8, x + 150, y + h - 20, INK)
    sh.seg(x + 130, y + h - 8, x + 168, y + h - 18, INK)


def scene_ukraine(sh, x, y, w, h):
    """Drone in a night sky over a city. Fits a 56px band."""
    sh.bar(x, y, w, h, (28, 38, 66))
    # stars
    for sx, sy in [(14, 8), (60, 18), (120, 7), (180, 16), (240, 9),
                   (90, 26), (200, 28), (280, 20)]:
        sh.dot(x + sx, y + sy, (240, 240, 220))
        sh.dot(x + sx + 1, y + sy, (240, 240, 220))
    # moon
    sh.orb(x + w - 26, y + 12, 6, (240, 236, 210))
    # city skyline, bottom-anchored
    for bx, bw, bh in [(0, 40, 16), (44, 30, 22), (78, 44, 14),
                       (126, 34, 20), (164, 40, 12), (208, 32, 18),
                       (244, 40, 24), (288, 24, 14)]:
        sh.bar(x + bx, y + h - 6 - bh, bw, bh, (52, 60, 88))
        for wy in range(y + h - 4 - bh, y + h - 8, 7):
            for wx in range(x + bx + 5, x + bx + bw - 3, 10):
                sh.bar(wx, wy, 3, 3, (247, 203, 32))
    sh.bar(x, y + h - 6, w, 6, (20, 26, 44))
    # drone
    dx, dy = x + 150, y + 12
    sh.bar(dx - 11, dy - 2, 22, 4, (200, 200, 195))
    sh.bar(dx - 15, dy - 5, 8, 2, (200, 200, 195))
    sh.bar(dx + 7, dy - 5, 8, 2, (200, 200, 195))
    sh.bar(dx - 2, dy + 2, 4, 5, RED)
    # searchlight beam from the right
    sh.seg(x + w - 8, y + h - 6, x + 196, y + 8, (240, 240, 200))


def scene_israel(sh, x, y, w, h):
    """Two podiums, handshake, Knesset dome. Fits a 56px band."""
    sh.bar(x, y, w, h, (214, 226, 236))
    sh.bar(x, y + h - 6, w, 6, (168, 158, 138))
    # Knesset dome
    sh.bar(x + w // 2 - 40, y + 18, 80, 24, (240, 238, 228))
    sh.orb(x + w // 2, y + 18, 12, (240, 238, 228))
    sh.bar(x + w // 2 - 1, y + 4, 2, 4, GOLD)
    for wx in range(x + w // 2 - 30, x + w // 2 + 30, 12):
        sh.bar(wx, y + 26, 6, 8, NAVY)
    # two podiums
    for px, col in [(x + 24, NAVY), (x + w - 76, RED)]:
        sh.bar(px, y + h - 20, 52, 14, col)
        sh.bar(px - 3, y + h - 23, 58, 3, (240, 240, 235))
    # two speakers: heads and shoulders
    sh.orb(x + 50, y + h - 29, 6, (224, 178, 138))
    sh.bar(x + 40, y + h - 25, 20, 5, NAVY)
    sh.orb(x + w - 50, y + h - 29, 6, (224, 178, 138))
    sh.bar(x + w - 60, y + h - 25, 20, 5, RED)
    # handshake between them
    hx = x + w // 2
    sh.seg(hx - 62, y + h - 27, hx, y + h - 20, INK)
    sh.seg(hx + 62, y + h - 27, hx, y + h - 20, INK)
    sh.orb(hx, y + h - 20, 3, (224, 178, 138))
    # small flags
    sh.bar(x + 10, y + 6, 2, 18, INK)
    sh.bar(x + 12, y + 6, 20, 6, (240, 240, 235))
    sh.bar(x + 12, y + 12, 20, 3, (0, 56, 184))
    sh.bar(x + w - 32, y + 6, 2, 18, INK)
    sh.bar(x + w - 30, y + 6, 20, 6, (240, 240, 235))
    sh.bar(x + w - 30, y + 12, 20, 3, (0, 56, 184))


def scene_quake(sh, x, y, w, h):
    """Cracked street, tilted building, seismograph. Fits a 56px band."""
    sh.bar(x, y, w, h, (226, 214, 188))
    # skyline
    sh.bar(x + 14, y + 22, 48, 24, (120, 110, 96))
    sh.bar(x + 70, y + 12, 44, 34, (96, 104, 128))
    sh.bar(x + 122, y + 26, 52, 20, (140, 120, 100))
    for bx, bw in [(14, 48), (70, 44), (122, 52)]:
        for wy in range(y + 16, y + 40, 10):
            for wx in range(x + bx + 6, x + bx + bw - 4, 12):
                sh.bar(wx, wy, 4, 4, (247, 203, 32))
    # tilted building
    sh.wedge(x + 190, y + h - 10, x + 240, y + h - 10, x + 246, y + 16,
             (168, 90, 60))
    sh.wedge(x + 190, y + h - 10, x + 246, y + 16, x + 200, y + 16,
             (168, 90, 60))
    # ground + crack
    sh.bar(x, y + h - 10, w, 10, (96, 88, 76))
    cx = x + 60
    cy = y + h - 10
    pts = [(cx, cy), (cx + 20, cy + 4), (cx + 8, cy + 8),
           (cx + 34, cy + 10)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        sh.seg(ax, ay, bx, by, INK)
    # seismograph strip
    sh.bar(x + 250, y + 6, 58, 16, PAPER)
    sh.frame(x + 250, y + 6, 58, 16, INK)
    zx = x + 253
    zy = y + 14
    sh.seg(zx, zy, zx + 12, zy, RED)
    sh.seg(zx + 12, zy, zx + 17, zy - 5, RED)
    sh.seg(zx + 17, zy - 5, zx + 22, zy + 5, RED)
    sh.seg(zx + 22, zy + 5, zx + 28, zy - 3, RED)
    sh.seg(zx + 28, zy - 3, zx + 36, zy, RED)
    sh.seg(zx + 36, zy, zx + 52, zy, RED)


def scene_gaza(sh, x, y, w, h):
    """Apartment block at dusk, smoke plume, dove. Fits a 56px band."""
    sh.bar(x, y, w, h, (240, 196, 150))
    sh.orb(x + w - 30, y + 12, 7, SUN)
    # apartment block
    sh.bar(x + 16, y + 20, 96, h - 28, (150, 128, 104))
    for wy in range(y + 26, y + h - 12, 9):
        for wx in range(x + 24, x + 104, 12):
            sh.bar(wx, wy, 6, 5, (247, 203, 32) if (wx + wy) % 24 else (60, 52, 44))
    # damaged corner
    sh.wedge(x + 112, y + 20, x + 112, y + 32, x + 100, y + 20, INK)
    # smoke plume
    for sx, sy, sr in [(x + 150, y + 12, 7), (x + 164, y + 7, 8),
                       (x + 180, y + 12, 6)]:
        sh.orb(sx, sy, sr, (110, 104, 96))
    # second block
    sh.bar(x + 210, y + 28, 70, h - 36, (120, 104, 88))
    for wy in range(y + 32, y + h - 12, 9):
        for wx in range(x + 218, x + 272, 12):
            sh.bar(wx, wy, 6, 5, (247, 203, 32))
    sh.bar(x, y + h - 8, w, 8, (96, 84, 68))
    # dove
    dx, dy = x + 150, y + 36
    sh.orb(dx, dy, 3, PAPER)
    sh.seg(dx - 3, dy - 1, dx - 12, dy - 7, PAPER)
    sh.seg(dx - 3, dy - 1, dx - 10, dy + 4, PAPER)
    sh.seg(dx + 3, dy, dx + 10, dy - 3, PAPER)


def scene_britain(sh, x, y, w, h):
    """Laptop with warning, Big Ben silhouette, padlock. Fits a 56px band."""
    sh.bar(x, y, w, h, (206, 216, 228))
    # Big Ben
    sh.bar(x + 14, y + 10, 20, h - 16, (96, 92, 84))
    sh.wedge(x + 11, y + 10, x + 37, y + 10, x + 24, y + 2, (96, 92, 84))
    sh.orb(x + 24, y + 18, 5, (240, 238, 228))
    # laptop
    lx, ly = x + 64, y + 16
    sh.bar(lx, ly, 96, 26, NAVY)
    sh.frame(lx, ly, 96, 26, INK)
    sh.sput("OFFLINE", lx + 27, ly + 6, 1, (247, 203, 32), bold=True)
    sh.bar(lx + 10, ly + 18, 76, 3, (240, 240, 235))
    sh.bar(lx + 10, ly + 23, 52, 3, (240, 240, 235))
    sh.bar(lx - 6, ly + 26, 108, 4, (60, 60, 60))
    # warning triangle
    tx, ty = x + w - 48, y + 8
    sh.wedge(tx, ty + 18, tx + 22, ty + 18, tx + 11, ty, (247, 203, 32))
    sh.bar(tx + 9, ty + 6, 3, 7, INK)
    sh.bar(tx + 9, ty + 14, 3, 3, INK)
    # padlock
    px, py = x + w - 44, y + h - 18
    sh.bar(px + 4, py - 8, 14, 8, INK)
    sh.bar(px, py, 22, 12, GOLD)


# ------------------------------------------------------------ mini icons
def icon_globe(sh, x, y, s):
    sh.orb(x + s // 2, y + s // 2, s // 2, TEAL)
    sh.orb(x + s // 2, y + s // 2, s // 2 - 2, SKY)
    sh.seg(x + 3, y + s // 2, x + s - 3, y + s // 2, TEAL)
    sh.seg(x + s // 2, y + 2, x + s // 2, y + s - 2, TEAL)
    sh.bar(x + s // 4, y + s // 4, 5, 4, TEAL)
    sh.bar(x + s // 2 + 2, y + s // 2 + 2, 5, 4, TEAL)


def icon_ballot(sh, x, y, s):
    sh.bar(x + 2, y + s // 2, s - 4, s // 2 - 2, NAVY)
    sh.bar(x + 2, y + s // 2, s - 4, 3, PAPER)
    sh.bar(x + s // 2 - 2, y + 2, 4, 8, PAPER)
    sh.seg(x + 4, y + s - 4, x + s // 2, y + s // 2 + 4, RED)
    sh.seg(x + s // 2, y + s // 2 + 4, x + s - 3, y + 3, RED)


def icon_ship(sh, x, y, s):
    sh.wedge(x + 2, y + s - 6, x + s - 2, y + s - 6, x + s // 2, y + s - 14, NAVY)
    sh.bar(x + s // 2 - 1, y + 3, 2, s - 14, INK)
    sh.bar(x + s // 2 + 1, y + 5, 8, 6, RED)
    sh.bar(x, y + s - 4, s, 3, TEAL)


def icon_flask(sh, x, y, s):
    sh.bar(x + s // 2 - 2, y + 2, 4, 6, INK)
    sh.wedge(x + s // 2 - 7, y + s - 2, x + s // 2 + 7, y + s - 2,
             x + s // 2 - 2, y + 8, TEAL)
    sh.bar(x + s // 2 - 5, y + s - 8, 10, 4, (247, 203, 32))


def icon_coin(sh, x, y, s):
    sh.orb(x + s // 2, y + s // 2, s // 2 - 1, GOLD)
    sh.orb(x + s // 2, y + s // 2, s // 2 - 4, (247, 203, 32))
    sh.sput("$", x + s // 2 - 3, y + s // 2 - 4, 1, INK, bold=True)


def icon_cup(sh, x, y, s):
    sh.bar(x + 3, y + 4, s - 6, s - 8, GOLD)
    sh.bar(x + 2, y + 2, s - 4, 4, (247, 203, 32))
    sh.bar(x + s // 2 - 1, y + s - 4, 2, 4, GOLD)
    sh.sput("1", x + s // 2 - 3, y + s // 2 - 3, 1, INK, bold=True)


# ------------------------------------------------------------- content
LEAD_KICKER = "LEAD  |  EUROPE"
LEAD_HEAD = ["SPAIN GOES", "TO THE POLLS"]
LEAD_SUB = "Snap vote puts Sanchez's eight years on the line"
LEAD_BODY = ("Spaniards vote today in a snap election called over a "
             "housing crisis. Polls put the People's Party ahead at 31%, "
             "the Socialists at 29% and Vox at 18%. A PP-Vox pact could "
             "win the 176 seats for a majority - the far right in "
             "national government for the first time since Franco.")

FEATURES = [
    ("MYANMAR", "WEDDING AND SCHOOL HIT IN STRIKES",
     "Air strikes killed dozens in three days: at least 21 dead, five "
     "of them children, at a wedding in Moe Bye, and at least 20 "
     "civilians at a school in Magway. Tolls unverified; the junta "
     "is silent.",
     scene_myanmar),
    ("UKRAINE", "DRONES KILL 10 ACROSS UKRAINE",
     "Russian drone attacks killed at least 10 civilians on Saturday, "
     "seven of them at a business in Nizhyn. Russia said it shot down "
     "1,246 Ukrainian drones overnight, one of its highest counts of "
     "the war.",
     scene_ukraine),
    ("ISRAEL", "NETANYAHU OFFERS RIVAL THE TOP JOB",
     "Netanyahu offered to let rival Gadi Eisenkot serve first as PM "
     "in a rotation unity government. Eisenkot, asked to form a "
     "government after the 27 October vote, invited talks for Sunday.",
     scene_israel),
    ("LOS ANGELES", "CITY SHAKEN BY 5.0 QUAKE",
     "A magnitude 5.0 quake struck off Manhattan Beach on Saturday, "
     "the city's biggest since 2014, with dozens of aftershocks, the "
     "largest 4.5. No major damage or injuries; the pier closed as a "
     "precaution.",
     scene_quake),
    ("GAZA", "HAMAS CHIEF'S SON SURVIVES STRIKE",
     "Hamas said Israel tried to kill Izz al-Din al-Hayya, the last "
     "surviving son of its chief, in a dawn strike on a Gaza City "
     "flat. He and his family survived; Hamas called it 'state "
     "terrorism'.",
     scene_gaza),
    ("BRITAIN", "BENEFITS SYSTEMS DOWN AFTER ATTACK",
     "Britain's pensions department confirmed a deliberate cyber attack "
     "forced its online services offline. Universal Credit, pension "
     "and disability portals are down; payments continue as normal.",
     scene_britain),
]

# (group title, icon, [(headline, detail), ...]) - 24 briefs
BRIEF_GROUPS = [
    ("EUROPE", icon_globe, [
        ("FALKLANDS OIL GOES AHEAD",
         "ITLOS 18-3 rejects bid to halt the Sea Lion field."),
        ("FRANCE IN RECESSION",
         "France in technical recession, revised data show."),
        ("TURKEY WRECKS RIVAL TV",
         "Owner: officials raided and wrecked the channel."),
        ("SERBIA PICKS ITS HOPEFUL",
         "Students pick professor Radomir Saicic, 65, to run."),
    ]),
    ("AMERICAS", icon_ballot, [
        ("COSTA RICA BARS UN ENVOY",
         "Costa Rica held Albanese two nights at its airport."),
        ("MACY'S CENTENARY PARADE",
         "100th parade marches in New York, two days late."),
        ("DUTERTE TRIAL REOPENS",
         "Ex-president's trial revives drug-war memories."),
        ("CANADA PETITIONS US ENVOY",
         "Nearly 290,000 sign petition to oust US ambassador."),
    ]),
    ("MIDDLE EAST", icon_ship, [
        ("YEMEN HIJACK ENDS SAFELY",
         "Armed men board ship, then leave; crew is safe."),
        ("IRAN CLAIMS DRONE DOWNED",
         "Tehran says it downed a drone over Hormuz."),
        ("KUWAIT SUMMONS IRAN ENVOY",
         "Drone killed two Italians; Tehran denies blame."),
        ("LEBANON WANTS UN FORCE ON",
         "Beirut asks UN force to stay past the year-end."),
    ]),
    ("ASIA-PACIFIC", icon_flask, [
        ("AFGHAN BLAST TOLL NOW 10",
         "School blast kills 10, wounds 110, mostly children."),
        ("TAIWAN BOOMS LIKE 1978",
         "Island expects 13.28% growth, fastest since 1978."),
        ("CHINA STOCKS SOAR",
         "Shares soar; Beijing urges funds to steady markets."),
        ("FISHERMEN SENT HOME",
         "South Korea sends fishermen home; one stays."),
    ]),
    ("AFRICA", icon_globe, [
        ("KENYA CULT LEADER GUILTY",
         "Mackenzie guilty over 123 starvation deaths."),
        ("SUDAN FAMINE RISK GROWS",
         "UN warns of famine risk in 13 areas of Sudan."),
        ("AFRICAN CITIES SINKING",
         "Lagos, Alexandria sinking faster than thought."),
        ("14 DIE OFF CANARY ISLANDS",
         "Migrants die off Spain's Canary Islands."),
    ]),
    ("TECH & SPORT", icon_cup, [
        ("OPENAI COUNTER-SUES APPLE",
         "OpenAI counter-sues Apple over trade secrets."),
        ("SPACEX GETS 1M SATELLITES",
         "US clears SpaceX plan for up to 1m satellites."),
        ("MAN UTD SECOND BOTTOM",
         "Brentford batter Pochettino's struggling side."),
        ("ALCARAZ STARS FOR SPAIN",
         "Alcaraz stars as Spain beat GB to reach final."),
    ]),
]

FOOTER = [
    "MARKETS  Gold $3,651.57 (+2.4%) | Brent $95.27 | Bitcoin $59,300 | S&P 500 +1.6%",
    "SPORT  Man Utd beaten by Brentford | Alcaraz stars as Spain reach Davis Cup final",
    "CULTURE  Actor PJ Gallagher dies aged 51 | Wrestler Bronson Reed dies aged 38",
    "THE WORLD IN ONE DAY | Sunday, 29 November 2026 | Reuters, AP, BBC, CNN, AFP",
]


# -------------------------------------------------------------- layout
def masthead(sh):
    sh.bar(8, 8, 1008, 4, RED)
    sh.sput("No. 29", 16, 70, 2, GREY)
    sh.sput("ONE DAY. EVERYWHERE.", 1024 - 16 - glyph_width("ONE DAY. EVERYWHERE.", 2), 70, 2, GREY)
    sh.middle("THE WORLD IN ONE DAY", 512, 18, 6, INK, bold=True)
    sh.middle("SUNDAY, 29 NOVEMBER 2026", 512, 66, 3, RED, bold=True)
    sh.bar(8, 92, 1008, 2, INK)


def lead(sh):
    y0 = 100
    sh.frame(8, y0, 1008, 224, INK, 2)
    sh.bar(10, y0 + 2, 1004, 3, RED)
    sh.sput(LEAD_KICKER, 22, y0 + 14, 2, RED, bold=True)
    yy = y0 + 38
    for ln in LEAD_HEAD:
        sh.sput(ln, 22, yy, 4, INK, bold=True)
        yy += 30
    sh.sput(LEAD_SUB, 22, yy + 6, 2, NAVY, bold=True)
    sh.para(LEAD_BODY, 22, yy + 28, 596, 2, INK, pitch=15)
    scene_spain(sh, 640, y0 + 12, 364, 200)
    sh.frame(640, y0 + 12, 364, 200, INK)


def features(sh):
    for idx, (tag, head, body, scene) in enumerate(FEATURES):
        col = idx % 3
        row = idx // 3
        x = 8 + col * 336
        y = 332 + row * 168
        w, h = 328, 160
        sh.frame(x, y, w, h, INK)
        sh.bar(x + 1, y + 1, w - 2, 2, RED)
        scene(sh, x + 6, y + 6, w - 12, 56)
        sh.frame(x + 6, y + 6, w - 12, 56, INK)
        sh.sput(tag, x + 10, y + 68, 2, RED, bold=True)
        hy = sh.para(head, x + 10, y + 86, w - 20, 2, INK, pitch=15, bold=True)
        sh.para(body, x + 10, hy + 2, w - 20, 1, INK, pitch=9)


def briefs(sh):
    sh.sput("THE DAY IN BRIEF", 8, 676, 2, INK, bold=True)
    sh.bar(8, 694, 1008, 2, INK)
    for idx, (title, icon, items) in enumerate(BRIEF_GROUPS):
        col = idx % 3
        row = idx // 3
        x = 8 + col * 336
        y = 702 + row * 124
        w, h = 328, 118
        sh.frame(x, y, w, h, INK)
        icon(sh, x + 8, y + 6, 20)
        sh.sput(title, x + 34, y + 10, 2, NAVY, bold=True)
        by = y + 28
        for head, detail in items:
            sh.sput(head, x + 10, by, 2, INK, bold=True)
            by += 14
            sh.para(detail, x + 10, by, w - 20, 1, GREY, pitch=8)
            by += 8


def footer(sh):
    y = 956
    sh.bar(8, y, 1008, 2, RED)
    yy = y + 8
    for ln in FOOTER:
        sh.sput(ln, 8, yy, 2, INK)
        yy += 15


def build():
    sh = Sheet()
    masthead(sh)
    lead(sh)
    features(sh)
    briefs(sh)
    footer(sh)
    return sh


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    sh = build()
    save_png(sh, os.path.join(outdir, "entry.png"))


if __name__ == "__main__":
    main()
