"""FW (note 130, "The other four styles"): the wizard furniture style set, first draw.

Wizard homes: deep blue and violet cloth with a few small stars, muted polished brass, glass,
stacks of books, walnut frames, odd slightly tilted shapes (a leaning shelf, a crooked chair
back) and a glass orb's soft cyan light. Same view, outline and picture sizes as the other
sets (note 130 sizing table).

Seed script, the same method as FB (`../brimmer/hand_fb.py`, whose shader is reused here with
wizard materials swapped in): grids in MATERIAL letters, a small shader picks each pixel's
step (rounded, lit from the top left).

Materials: deep blue cloth W, violet cloth P, night blue backdrop D, walnut N, muted brass X
and M (two letters so touching brass parts keep their own rim), cyan glass Y, dull glass V,
book covers R (madder) G (green) T (teal) C (cream), shoal stone S. Direct colours: stars
a (bright) and b (pale), orb glow f h i j k (pale cyan to deep), brass rivet q, fire & ^ * %.

    python3 art-source/furniture/wizard/hand_fw.py [--review] [--force]

Frozen since the FWb shape pass: the PNGs are the source and the script refuses to overwrite
an existing PNG unless given `--force` (which redraws the seed over the hand pass).
`--review` renders `art-source/build/review/fwb-room.png` from the PNGs on disk.
"""
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "furniture", "brimmer"))
import hand_fb as fb  # noqa: E402  (shader, canvas helpers and the review shadows)
from hand_fb import I, ramp, canvas, text, ellipse, px  # noqa: E402

fb.FAM.clear()
fb.FAM.update({
    "W": (ramp("azure", 0, 3), 1),
    "D": (ramp("azure", 0, 3), 0),
    "P": (ramp("root", 1, 4), 1),
    "N": (ramp("soil", 1, 4), 2),
    "X": (ramp("gold", 0, 3), 1),
    "M": (ramp("gold", 0, 3), 1),
    "Y": (ramp("water", 3, 7), 2),
    "V": (ramp("glass", 0, 3), 1),
    "R": (ramp("cloth", 0, 4), 1),
    "G": (ramp("crop", 1, 5), 1),
    "T": (ramp("sage", 0, 4), 2),
    "C": (ramp("cream", 1, 4), 2),
    "S": (ramp("shoal", 0, 4), 2),
})
fb.KEY.update({
    "a": ("bloom", 2), "b": ("gold", 3), "q": ("gold", 3),
    "f": ("water", 7), "h": ("water", 6), "i": ("water", 5), "j": ("water", 4),
    "k": ("water", 3),
})
fb.SHINE = set("XMYV")
shade = fb.shade
GLOW = set("fhijk")


def box(g, x0, y0, x1, y1, ch, o="O"):
    for y in range(max(0, y0), min(len(g) - 1, y1) + 1):
        for x in range(max(0, x0), min(len(g[0]) - 1, x1) + 1):
            g[y][x] = o if (y in (y0, y1) or x in (x0, x1)) else ch


def fill(g, x0, y0, x1, y1, ch):
    for y in range(max(0, y0), min(len(g) - 1, y1) + 1):
        for x in range(max(0, x0), min(len(g[0]) - 1, x1) + 1):
            g[y][x] = ch


def put(g, pts, ch):
    for x, y in pts:
        if 0 <= y < len(g) and 0 <= x < len(g[0]):
            g[y][x] = ch


def line(g, x0, y0, x1, y1, ch):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        put(g, [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n))], ch)


def shear(g, k):
    """Lean a grid: the top row moves right by k pixels, the bottom row stays."""
    h = len(g)
    out = canvas(len(g[0]), h)
    for y in range(h):
        s = round(k * (h - 1 - y) / (h - 1))
        for x, c in enumerate(g[y]):
            if c != "." and 0 <= x + s < len(g[0]):
                out[y][x + s] = c
    return out


def rot_ellipse(g, cx, cy, rx, ry, ang, ch):
    h, w = len(g), len(g[0])
    ca, sa = math.cos(ang), math.sin(ang)
    inside = np.zeros((h, w), bool)
    for y in range(h):
        for x in range(w):
            u = (x - cx) * ca + (y - cy) * sa
            v = -(x - cx) * sa + (y - cy) * ca
            inside[y, x] = (u / rx) ** 2 + (v / ry) ** 2 <= 1.0
    for y in range(h):
        for x in range(w):
            if inside[y, x]:
                edge = any(not (0 <= y + dy < h and 0 <= x + dx < w and inside[y + dy, x + dx])
                           for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)))
                g[y][x] = "O" if edge else ch


def orb(g, cx, cy, r, lit):
    """A glass orb: dull clear glass, or cyan glow brightest just up and left of the middle."""
    h, w = len(g), len(g[0])
    inside = {(x, y) for y in range(h) for x in range(w) if math.hypot(x - cx, y - cy) <= r}
    for x, y in inside:
        edge = any((x + dx, y + dy) not in inside for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            g[y][x] = "O"
        elif lit:
            dd = math.hypot(x - (cx - r * 0.15), y - (cy - r * 0.15)) / r
            g[y][x] = "f" if dd < 0.3 else "h" if dd < 0.55 else "i" if dd < 0.8 else "j"
        else:
            g[y][x] = "V"
    if r >= 3:
        put(g, [(round(cx - r * 0.45), round(cy - r * 0.45))], "f")
        put(g, [(round(cx + 1), round(cy + 1))], "a" if lit else "b")


def fire(g, x0, y0, x1, y1, seed=0.0):
    w, hgt = x1 - x0 + 1, y1 - y0 + 1
    for xi in range(w):
        mid = 1 - abs(xi - (w - 1) / 2) / (w / 2) * 0.6
        top = y1 - int(hgt * (0.3 + 0.7 * (0.5 + 0.5 * math.sin(xi * 1.3 + seed)) * mid))
        for y in range(top, y1 + 1):
            d = min(y - top, xi, w - 1 - xi, y1 - y + 2)
            g[y][x0 + xi] = "&" if d <= 0 else "^" if d == 1 else "*" if d <= 3 else "%"


# ---------------------------------------------------------------- starry chair, 16x32
def chair(turn):
    g = canvas(16, 32)
    if turn == 0:      # front: a tall crooked back with a starry cloth panel
        for y in range(3, 20):
            s = (19 - y) // 8
            x0, x1 = 2 + s, 13 + s
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or y in (3, 19):
                    g[y][x] = "O"
                elif x <= x0 + 1 or x >= x1 - 1 or y <= 5 or y >= 18:
                    g[y][x] = "N"
                else:
                    g[y][x] = "P"
        put(g, [(8, 9), (11, 12)], "b")
        put(g, [(6, 14), (10, 7)], "a")
        box(g, 7, 1, 9, 3, "X")
        box(g, 1, 20, 14, 24, "W")                 # deep blue cushion
        put(g, [(4, 22), (10, 21), (12, 23)], "b")
        box(g, 1, 25, 14, 27, "N")
    elif turn == 1:    # facing left: the back on the right, leaning
        for y in range(3, 25):
            s = (19 - y) // 9
            x0 = 9 + max(0, s)
            for x in range(x0, x0 + 5):
                g[y][x] = "O" if x in (x0, x0 + 4) or y == 3 else ("N" if x < x0 + 3 else "P")
        box(g, 9, 1, 11, 3, "X")
        box(g, 1, 20, 12, 24, "W")
        put(g, [(4, 22), (8, 21)], "b")
        box(g, 1, 25, 12, 27, "N")
    else:              # facing up: the cloth back of the crooked back
        for y in range(3, 24):
            s = (19 - y) // 8 if y < 20 else 0
            x0, x1 = 2 + s, 13 + s
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or y in (3, 23):
                    g[y][x] = "O"
                elif x <= x0 + 1 or x >= x1 - 1 or y <= 4:
                    g[y][x] = "N"
                else:
                    g[y][x] = "W"
        put(g, [(7, 8), (10, 12), (5, 16), (9, 19)], "b")
        put(g, [(6, 11), (11, 17)], "a")
        box(g, 7, 1, 9, 3, "X")
        box(g, 1, 24, 14, 27, "N")
    for x0 in (2, 11):
        box(g, x0, 28, x0 + 2, 29, "N")
        box(g, x0 - 1, 30, x0 + 3, 31, "X")
    return text(g)


# ---------------------------------------------------------------- brass-legged table, 32x48
def table(turn):
    g = canvas(32, 48)
    for x0 in (3, 24):                               # brass legs with a ball foot
        box(g, x0, 38, x0 + 4, 47, "X")
        g[40][x0 + 2] = "q"
    box(g, 0, 12, 31, 35, "W")                       # the cloth top
    for x in range(0, 32):
        g[12][x] = "O" if x in (0, 31) else "X"       # brass edge trim
    if turn == 0:
        fill(g, 12, 14, 19, 33, "P")                  # a violet runner down the middle
        put(g, [(15, 18), (17, 27), (13, 30), (16, 23)], "b")
        put(g, [(14, 21)], "a")
        box(g, 3, 15, 10, 19, "R")                    # a tilted stack of books
        box(g, 4, 20, 11, 23, "T")
        box(g, 3, 24, 10, 27, "C")
        orb(g, 25.5, 21, 3.5, False)                  # an orb on a brass stand
        box(g, 23, 25, 28, 27, "X")
    else:
        fill(g, 2, 20, 29, 26, "P")                   # a runner along the table
        put(g, [(6, 22), (10, 24), (21, 22), (25, 24)], "b")
        box(g, 3, 15, 9, 18, "G")
        box(g, 4, 28, 12, 31, "R")
        rot_ellipse(g, 17.5, 23, 6, 4, 0.0, "M")       # a brass astrolabe
        rot_ellipse(g, 17.5, 23, 3.4, 2, 0.0, "P")
        put(g, [(17, 23)], "a")
        box(g, 24, 28, 30, 31, "T")
    for x in range(1, 31):                            # the cloth's scalloped front edge
        d = 36 + (2 if x % 4 in (1, 2) else 0)
        for y in range(36, d + 1):
            g[y][x] = "W"
        g[d + 1][x] = "O"
    fill(g, 0, 35, 31, 35, "O")
    return text(g)


# ---------------------------------------------------------------- star canopy bed, 48x48 or 32x64
def bed(w, h):
    g = canvas(w, h)
    for x0 in (0, w - 4):                              # back posts, brass ball finials
        box(g, x0, 3, x0 + 3, 24, "N")
        box(g, x0, 0, x0 + 3, 3, "X")
    box(g, 4, 14, w - 5, 24, "P")                      # headboard in violet cloth
    put(g, [(w // 2, 18), (w // 2 - 6, 20), (w // 2 + 7, 17)], "b")
    pw = (w - 12) // 2
    box(g, 6, 22, 6 + pw, 29, "C")                     # two pillows
    box(g, w - 7 - pw, 22, w - 7, 29, "C")
    box(g, 4, 29, w - 5, h - 8, "W")                   # the starry blanket
    fill(g, 5, 31, w - 6, 32, "P")                     # a violet turned-down fold
    for k, (fx, fy) in enumerate(((8, 38), (20, 36), (30, 42), (12, 46), (38, 40), (25, 50),
                                  (36, 33), (10, 55))):
        if fx < w - 6 and fy < h - 10:
            put(g, [(fx, fy)], "a" if k % 3 == 0 else "b")
    box(g, 4, h - 9, w - 5, h - 1, "N")                # the low foot board
    for x0 in (0, w - 4):                              # front posts
        box(g, x0, h - 19, x0 + 3, h - 1, "N")
        box(g, x0, h - 22, x0 + 3, h - 18, "X")
    box(g, 0, 0, w - 1, 8, "P")                        # the canopy valance, scalloped
    for x in range(1, w - 1):
        d = 8 + (2 if x % 6 in (2, 3, 4) else 0)
        for y in range(8, d + 1):
            g[y][x] = "P"
        g[d + 1][x] = "O"
    for x in range(4, w - 4, 7):
        put(g, [(x, 4)], "b")
    put(g, [(w // 2, 6)], "a")
    for x0, sgn in ((4, 1), (w - 5, -1)):              # drapes tied back at each side
        for y in range(10, 28):
            ww = max(1, 5 - (y - 10) // 4)
            for k in range(ww):
                g[y][x0 + sgn * k] = "P" if k < ww - 1 else "O"
    return text(g)


# ---------------------------------------------------------------- star-chart rug
def rug(w, h):
    g = canvas(w, h)
    cx, cy = (w - 1) / 2, (h - 1) / 2
    R = min(w, h) * 0.34
    for y in range(h):
        for x in range(w):
            d = min(x, y, w - 1 - x, h - 1 - y)
            r = math.hypot(x - cx, y - cy)
            th = math.atan2(y - cy, x - cx)
            if d == 0:
                g[y][x] = "O"
            elif d <= 2:
                g[y][x] = "P"
            elif d == 3:
                g[y][x] = "X"
            elif abs(r - R) < 0.9:
                g[y][x] = "M"
            elif r < R:
                f = abs(math.cos(4 * th)) ** 3
                g[y][x] = "C" if r < 2.5 + (R - 2) * f else "P"
            else:
                g[y][x] = "W"
    for (x, y) in ((8, 8), (14, 38), (50, 9), (56, 36), (6, 24), (58, 22), (22, 6), (42, 42),
                   (12, 14), (53, 31)):
        if x < w - 5 and y < h - 5 and g[y][x] == "W":
            g[y][x] = "b"
    return text(g)


# ---------------------------------------------------------------- glass orb lamp, 16x32
def orb_lamp(lit):
    g = canvas(16, 32)
    orb(g, 7.5, 12, 6.2, lit)
    for x, y in ((3, 17), (12, 17), (4, 18), (11, 18)):   # brass claws
        g[y][x] = "X"
    box(g, 4, 19, 11, 21, "X")
    for y in range(22, 27):                                # a twisted stem
        g[y][7 + (1 if y % 2 else 0)] = "X"
        g[y][8 + (1 if y % 2 else 0)] = "O"
    box(g, 7, 22, 8, 26, "M")
    box(g, 5, 26, 10, 27, "X")
    box(g, 2, 28, 13, 31, "M")
    put(g, [(4, 29), (11, 29)], "q")
    return text(g)


# ---------------------------------------------------------------- stained-glass window, 16x32
def window():
    g = canvas(16, 32)
    cx = 7.5
    for y in range(2, 30):
        for x in range(1, 15):
            if y < 9 and math.hypot(x - cx, y - 9) > 6.7:
                continue
            g[y][x] = "N"
    for y in range(4, 28):
        for x in range(3, 13):
            if y < 9 and math.hypot(x - cx, y - 9) > 4.8:
                continue
            band = (y - 4) // 6
            side = 0 if x < 8 else 1
            g[y][x] = "WPY"[(band + side) % 3] if y < 9 or True else "W"
    for y in range(4, 28):                                 # brass lead lines
        for x in (7, 8):
            if g[y][x] != ".":
                g[y][x] = "X"
    for y in (10, 16, 22):
        for x in range(3, 13):
            if g[y][x] != ".":
                g[y][x] = "X"
    put(g, [(5, 7), (10, 13), (5, 19), (10, 25), (11, 8)], "b")
    put(g, [(5, 13), (10, 19)], "a")
    box(g, 0, 27, 15, 30, "N")
    return text(g)


# ---------------------------------------------------------------- star map, 16x32
def star_map():
    g = canvas(16, 32)
    for y in range(4, 28):
        s = round((15 - y) / 10)
        x0, x1 = 2 + s, 13 + s
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (4, 27):
                g[y][x] = "O"
            elif x == x0 + 1 or x == x1 - 1 or y in (5, 26):
                g[y][x] = "M"
            else:
                g[y][x] = "W"
    pts = [(5, 9), (8, 12), (7, 17), (10, 20), (6, 22)]
    for (a, b) in zip(pts, pts[1:]):
        line(g, a[0], a[1], b[0], b[1], "P")
    for k, (x, y) in enumerate(pts):
        put(g, [(x, y)], "a" if k % 2 == 0 else "b")
    put(g, [(11, 8), (10, 8), (11, 9)], "b")                 # a crescent
    put(g, [(4, 15), (11, 14), (9, 24)], "b")
    put(g, [(7, 0), (7, 1), (7, 2), (8, 3)], "O")            # the cord and nail
    put(g, [(7, 2)], "X")
    return text(g)


# ---------------------------------------------------------------- tall leaning book shelf, 32x48
def book(g, x, yb, w, h, ch, lean=0):
    for r in range(h):
        s = round(lean * (h - 1 - r) / max(1, h - 1))
        for c in range(w):
            if 0 <= x + s + c < len(g[0]):
                g[yb - h + 1 + r][x + s + c] = ch


def shelf():
    g = canvas(32, 48)
    fill(g, 3, 5, 26, 45, "`")
    for x0 in (0, 26):
        box(g, x0, 1, x0 + 3, 47, "N")
    box(g, 0, 1, 29, 5, "N")
    put(g, [(14, 3), (15, 3)], "b")
    for yb in (15, 29, 43):
        box(g, 3, yb + 1, 26, yb + 3 if yb < 43 else 47, "N")
    book(g, 5, 15, 3, 10, "R")
    book(g, 8, 15, 2, 9, "W")
    book(g, 10, 15, 3, 11, "T")
    book(g, 13, 15, 2, 8, "X")
    book(g, 15, 15, 3, 10, "P")
    book(g, 18, 15, 3, 9, "C", 2)
    put(g, [(6, 8), (11, 7), (16, 8)], "b")
    ellipse(g, 23.5, 11.5, 2.4, 3.0, "Y")                      # a bottle of cyan potion
    box(g, 22, 8, 25, 9, "N")
    fill(g, 5, 27, 17, 29, "R")                                # a flat stack of books
    fill(g, 6, 24, 15, 26, "X")
    fill(g, 5, 21, 16, 23, "W")
    fill(g, 6, 18, 14, 20, "P")
    orb(g, 21.5, 26, 2.8, False)
    box(g, 20, 28, 23, 29, "X")
    for k, c in enumerate("CCCXC"):                            # rolled scrolls
        book(g, 5 + k * 2, 43, 2, 9, c)
    box(g, 17, 38, 24, 40, "X")                                # a brass telescope lying down
    box(g, 14, 39, 17, 40, "M")
    put(g, [(19, 39), (22, 39)], "q")
    return text(shear(g, 2))


# ---------------------------------------------------------------- glow-bloom plant, 16x32
def plant():
    g = canvas(16, 32)
    for x0, y0, x1, y1 in ((8, 20, 8, 13), (8, 20, 5, 14), (8, 20, 11, 15)):   # stems
        line(g, x0, y0, x1, y1, "T")
    line(g, 5, 14, 3, 10, "T")
    line(g, 3, 10, 4, 7, "T")
    line(g, 8, 13, 9, 9, "T")
    line(g, 11, 15, 13, 11, "T")
    line(g, 13, 11, 12, 8, "T")
    rot_ellipse(g, 4, 16, 4.6, 2.6, -0.7, "T")                 # curling leaves
    rot_ellipse(g, 12, 17, 4.6, 2.6, 0.7, "T")
    rot_ellipse(g, 7, 11, 3.6, 2.2, 0.9, "T")
    rot_ellipse(g, 11, 12, 3.2, 2.0, -0.9, "T")
    for cx, cy in ((4, 5), (9, 7), (12, 5)):                    # pale cyan bulbs
        orb(g, cx, cy, 2.4, True)
    put(g, [(2, 14), (14, 14)], "T")
    box(g, 3, 20, 12, 22, "X")                                  # brass rim
    for y in range(23, 32):
        x0 = 4 + (y - 23) // 5
        for x in range(x0, 16 - x0):
            g[y][x] = "O" if y == 31 or x in (x0, 15 - x0) else "W"
    put(g, [(6, 26), (9, 28), (10, 25)], "b")
    fill(g, 5, 29, 10, 29, "P")
    return text(g)


# ---------------------------------------------------------------- brass hearth, 32x48
def hearth(lit):
    g = canvas(32, 48)
    box(g, 11, 0, 20, 11, "X")                                   # brass chimney pipe
    for y in range(11, 18):                                      # the flared hood
        k = (y - 10)
        box(g, 11 - k, y, 20 + k, y, "X", "X")
        g[y][max(0, 11 - k)] = "O"
        g[y][min(31, 20 + k)] = "O"
    box(g, 4, 17, 27, 18, "X")
    put(g, [(13, 3), (18, 3), (13, 8), (18, 8), (7, 15), (24, 15)], "q")
    box(g, 0, 18, 31, 22, "N")                                   # walnut mantel
    orb(g, 3, 15, 2.6, lit)                                      # an orb on the mantel
    box(g, 27, 12, 31, 14, "R")
    box(g, 28, 15, 31, 17, "T")
    for y in range(23, 44):                                      # tiled surround
        for x in range(0, 32):
            g[y][x] = "O" if x in (0, 31) else ("W" if (x // 5 + y // 5) % 2 else "P")
    put(g, [(3, 27), (28, 33), (4, 38), (27, 26)], "b")
    box(g, 7, 27, 24, 40, "#")                                   # the firebox
    for x, y in ((7, 27), (24, 27), (8, 27), (23, 27)):
        g[y][x] = "O"
    if lit:
        fire(g, 8, 29, 23, 40, 0.8)
    else:
        fill(g, 8, 38, 23, 40, "~")
        for x in (10, 14, 19, 22):
            g[38][x] = "`"
        box(g, 9, 36, 22, 38, "N")
    for x in range(6, 26, 4):                                    # a brass fender rail
        box(g, x, 40, x + 1, 43, "X")
    box(g, 5, 40, 26, 41, "M")
    box(g, 0, 43, 31, 47, "S")
    return text(g)


# ---------------------------------------------------------------- wizard wall lamp, 16x32
def wall_lamp(lit):
    g = canvas(16, 32)
    box(g, 4, 1, 11, 8, "X")                                     # brass backplate
    put(g, [(7, 4), (8, 4), (7, 3), (8, 5)], "b")
    box(g, 7, 8, 8, 11, "M")
    orb(g, 7.5, 15, 4.2, lit)
    for x, y in ((3, 18), (12, 18), (4, 19), (11, 19)):
        g[y][x] = "X"
    box(g, 4, 20, 11, 22, "X")
    put(g, [(7, 24), (8, 24), (7, 25)], "b")
    line(g, 7, 22, 7, 23, "O")
    return text(g)


# ---------------------------------------------------------------- write
def pieces():
    out = {}
    for t in range(3):
        out[f"starry-chair-{t}"] = shade(chair(t))
    for t in range(2):
        out[f"brass-table-{t}"] = shade(table(t))
    out["canopy-bed-0"] = shade(bed(48, 48))
    out["canopy-bed-1"] = shade(bed(32, 64))
    out["star-rug-0"] = shade(rug(64, 48))
    out["star-rug-1"] = np.ascontiguousarray(np.rot90(shade(rug(64, 48)), -1))
    for n, f in (("glass-orb-lamp", orb_lamp), ("wizard-wall-lamp", wall_lamp),
                 ("brass-hearth", hearth)):
        out[f"{n}-0"] = shade(f(False))
        out[f"{n}-0-lit"] = shade(f(True))
    out["glass-window-0"] = shade(window())
    out["star-painting-0"] = shade(star_map())
    out["book-shelf-0"] = shade(shelf())
    out["glow-plant-0"] = shade(plant())
    return out


REVIEW = os.path.join(ROOT, "art-source", "build", "review", "fwb-room.png")
WARM, CYAN = (200, 100, 50), (60, 170, 200)
LIGHTS = (  # (lit picture, its x, its top, glow centre in the room, radius, glow colour)
    ("brass-hearth-0-lit", 8, 0, (24, 36), 64, WARM),
    ("brass-hearth-0-lit", 8, 0, (11, 15), 30, CYAN),
    ("wizard-wall-lamp-0-lit", 104, 0, (112, 15), 44, CYAN),
    ("glass-orb-lamp-0-lit", 150, 24, (158, 36), 66, CYAN),
)


def room(built, lit):
    import review_shadow as rs
    pal = px.variant_palette("home")
    rgba = {n: Image.fromarray(px.to_rgba(a, pal), "RGBA") for n, a in built.items()}

    def col(r, s):
        return tuple(pal[I(r, s)])
    W, H = 14 * 16, 8 * 16
    out = Image.new("RGBA", (W, H))
    for y in range(H):
        for x in range(W):
            if y < 30:   # a calm dusky plaster wall over a walnut wainscot
                c = col("wool", 1) if y < 20 else col("soil", 2)
                if y == 20:
                    c = col("soil", 3)
                elif y > 20 and x % 16 == 15:
                    c = col("soil", 1)
            elif y < 32:
                c = col("soil", 0)
            else:
                fy = y - 32
                seam = fy % 8 == 7
                c = col("soil", 1) if seam else col("soil", 2 if (x // 32 + fy // 8) % 2 else 3)
            out.putpixel((x, y), (*c, 255))
    sfx = "-lit" if lit else ""

    def pic(n):
        return rgba.get(n + sfx, rgba[n])
    out.alpha_composite(rgba["star-rug-0"], (56, 70))
    for n, c in (("glass-window-0", 3), ("star-painting-0", 7), ("wizard-wall-lamp-0", 13),
                 ("glass-window-0", 9)):
        out.alpha_composite(pic(n), (c * 8 + (0 if n != "wizard-wall-lamp-0" else 0), 0))
    human = fb.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-short-front"])
    brim = fb.person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt",
                                    "boots", "hair-curls-short-front"])
    flip = rgba["starry-chair-1"].transpose(Image.FLIP_LEFT_RIGHT)
    stand = [("brass-hearth-0", 8, 48), ("book-shelf-0", 128, 48), ("glow-plant-0", 174, 50),
             ("glass-orb-lamp-0", 150, 56), ("canopy-bed-0", 170, 112),
             ("brass-table-0", 72, 112), ("starry-chair-0", 80, 78),
             (flip, 56, 104), ("starry-chair-1", 104, 104), ("starry-chair-2", 30, 84),
             (human, 4, 124), (brim, 22, 124)]
    for n, x, ground in sorted(stand, key=lambda t: t[2]):
        im = n if isinstance(n, Image.Image) else pic(n)
        people = n is human or n is brim
        size = rs.figure_size() if people else rs.prop_size(im.width)
        rs.under(out, x + im.width / 2, ground, size, "dirt", 1)
        out.alpha_composite(im, (x, ground - im.height))
    if not lit:
        return out
    a = np.array(out).astype(float)
    flame = np.zeros(a.shape[:2], bool)
    keep = {I(*fb.KEY[c]) for c in set(fb.FLAME) | GLOW | {"a"}}
    for n, x, top, _c, _r, _k in LIGHTS:
        m = np.isin(built[n], list(keep))
        hh, ww = m.shape
        flame[top:top + hh, x:x + ww] |= m[:max(0, min(hh, H - top)), :max(0, min(ww, W - x))]
    a[..., :3] *= np.array([0.30, 0.30, 0.45])
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    for _n, _x, _t, (cx, cy), r, colr in LIGHTS:
        gl = np.clip(1 - np.hypot(xx - cx, (yy - cy) * 1.3) / r, 0, 1) ** 1.5
        a[..., :3] += gl[..., None] * np.array(colr) * 0.9
    a[..., :3] = np.clip(a[..., :3], 0, 255)
    orig = np.array(out)
    a[flame] = orig[flame]
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def review(built):
    pal = px.variant_palette("home")
    unlit, lit = room(built, False), room(built, True)
    k, pad = 3, 12

    def big(im, z):
        return im.resize((im.width * z, im.height * z), Image.NEAREST)
    top = [big(unlit, k), big(lit, k)]
    ims = [Image.fromarray(px.to_rgba(a, pal), "RGBA") for a in built.values()]
    half = len(ims) // 2 + 1
    strips = []
    for part in (ims[:half], ims[half:]):
        sw = sum(i.width * 2 + 8 for i in part) + 8
        s = Image.new("RGBA", (sw, 2 * 64 + 16), (214, 200, 172, 255))
        x = 8
        for i in part:
            s.alpha_composite(big(i, 2), (x, s.height - 8 - i.height * 2))
            x += i.width * 2 + 8
        strips.append([s])
    rows = [top] + strips
    w = max(sum(p.width + pad for p in r) + pad for r in rows)
    h = sum(max(p.height for p in r) + pad for r in rows) + pad
    out = Image.new("RGBA", (w, h), (50, 46, 44, 255))
    y = pad
    for r in rows:
        x = pad
        for p in r:
            out.alpha_composite(p, (x, y))
            x += p.width + pad
        y += max(p.height for p in r) + pad
    os.makedirs(os.path.dirname(REVIEW), exist_ok=True)
    out.save(REVIEW)


NAMES = tuple(
    [f"starry-chair-{t}" for t in range(3)] + [f"brass-table-{t}" for t in range(2)]
    + [f"canopy-bed-{t}" for t in range(2)] + [f"star-rug-{t}" for t in range(2)]
    + ["glass-orb-lamp-0", "glass-orb-lamp-0-lit", "glass-window-0", "star-painting-0",
       "book-shelf-0", "glow-plant-0", "brass-hearth-0", "brass-hearth-0-lit",
       "wizard-wall-lamp-0", "wizard-wall-lamp-0-lit"])


def main():
    paths = {n: os.path.join(HERE, n + ".png") for n in NAMES}
    existing = [n for n, p in paths.items() if os.path.exists(p)]
    if existing and "--force" not in sys.argv:
        print("frozen: the PNGs are the source since the FWb shape pass; not overwriting",
              len(existing), "pictures (--force redraws the seed)")
    else:
        built = pieces()
        assert set(built) == set(NAMES), set(built) ^ set(NAMES)
        for n, a in built.items():
            px.write_indexed(a, paths[n])
        print("wrote", len(built))
    if "--review" in sys.argv:
        review({n: px.read_indexed(p) for n, p in paths.items()})
        print("review", REVIEW)


if __name__ == "__main__":
    main()
