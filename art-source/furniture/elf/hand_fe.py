"""FE (note 130, "The other four styles"): the elf furniture style, the healer's people, whose
houses grow rather than are built.

Seed script. Parts are laid as masks (tubes along branch paths, ellipses, rectangles), each
filled with one material's ramp by `part`: the rim becomes the warm dark outline, the inner
pixels are shaded as a bevel lit from the top left (light rim top and left, shadow rim bottom
and right). Grain, veins, weave, leaves and small things are then laid by rule or as hand drawn
character grids (`put`). After the first write the PNGs are the source (the shape pass edits
them).

Materials: grown ash on `cream` 1 to 4 with `bark` 6 as its base tone and `timber` 1 as the
deepest shadow; living leaves on `leaf`; the bed cover and rug field on `crop`; cushions and
closed moonpetals on `sage`; reed on `thatch`; grown stone on `shoal`; birch sheets on
`limewash`; bark paper on `bark`; moonpetal glow on `water` 5 to 7, `shingle` 7 and `linen` 4;
fire on `wall`.

    python3 art-source/furniture/elf/hand_fe.py [--review] [--force]

Frozen since the FEb shape pass: the PNGs are the source and the script refuses to overwrite
an existing PNG unless given `--force` (which redraws the seed over the hand pass).
`--review` renders `art-source/build/review/feb-room.png` from the PNGs on disk.
"""
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
sys.path.insert(0, os.path.join(ROOT, "art-source", "placed-machines", "redraw"))
import px  # noqa: E402

KEY = {
    "O": ("timber", 0),                                            # warm dark outline
    "0": ("timber", 1), "1": ("cream", 1), "2": ("cream", 2),      # ash: deep, shadow, shade
    "3": ("bark", 6), "4": ("cream", 3), "5": ("cream", 4),        # ash: base, lit, highlight
    "L": ("leaf", 1), "a": ("leaf", 2), "b": ("leaf", 3), "c": ("leaf", 4),   # living leaves
    "d": ("leaf", 5), "e": ("leaf", 6),
    "f": ("crop", 1), "h": ("crop", 2), "i": ("crop", 3), "j": ("crop", 4),   # leaf green cloth
    "k": ("crop", 5),
    "s": ("sage", 1), "t": ("sage", 2), "u": ("sage", 3), "v": ("sage", 4),   # silver green
    "T": ("linen", 3),
    "P": ("thatch", 3), "6": ("thatch", 4), "7": ("thatch", 5), "8": ("thatch", 6),  # reed
    "9": ("thatch", 7),
    "q": ("silver", 1), "r": ("silver", 2), "w": ("silver", 3), "x": ("silver", 4),  # stone
    "J": ("silver", 5), "#": ("stone", 0),
    "K": ("meadow", 3), "M": ("meadow", 4), "I": ("meadow", 5), "+": ("meadow", 6),  # moss
    "D": ("glass", 1), "F": ("glass", 2), "E": ("glass", 3),
    "y": ("fruit", 1), "R": ("fruit", 2), "U": ("fruit", 3),
    "l": ("azure", 1), "H": ("azure", 2), "z": ("azure", 3), "Z": ("azure", 4),
    "o": ("needle", 2), "p": ("needle", 4), "S": ("needle", 6),
    "B": ("limewash", 5), "C": ("limewash", 4), "V": ("limewash", 2),
    "m": ("bark", 3), "n": ("bark", 4), "N": ("bark", 5), "A": ("bark", 6),
    "{": ("blossom", 1), "}": ("blossom", 2), "!": ("bloom", 2), "g": ("gold", 2),
    "Y": ("water", 5), "Q": ("water", 6), "W": ("water", 7),
    "X": ("linen", 4), "G": ("shingle", 7),
    "&": ("wall", 2), "^": ("wall", 3), "~": ("wall", 4), "*": ("wall", 5),
}
GLOW = set("YQWXG")
FLAME = set("&^~*") | GLOW

WOOD = ("1", "2", "3", "4", "5")       # shadow, shade, base, lit, highlight
DWOOD = ("0", "1", "2", "3", "4")      # ash in shade (far legs)
LEAFT = ("a", "b", "c", "d", "e")
COVER = ("f", "h", "i", "j", "k")
SAGE = ("s", "t", "u", "v", "T")
PETAL = ("t", "u", "v", "T", "T")
MOSS = ("a", "b", "K", "M", "I")
SHEET = ("V", "C", "C", "B", "B")
REED = ("P", "6", "7", "8", "9")
STONE = ("q", "r", "w", "x", "J")
BARKP = ("m", "n", "N", "A", "4")


def I(ramp, step):
    return px.INDEX_OF[(ramp, step)]


# ---------------------------------------------------------------- masks and parts
def blank(w, h):
    return np.full((h, w), ".", dtype="<U1")


def grid_xy(w, h):
    return np.mgrid[0:h, 0:w]


def tube(w, h, pts, r):
    """Pixels within r of the path (pixel centres at integer coordinates)."""
    yy, xx = grid_xy(w, h)
    m = np.zeros((h, w), bool)
    if len(pts) == 1:
        pts = pts * 2
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy or 1e-9
        t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / L2, 0, 1)
        d = np.hypot(xx - (x0 + t * dx), yy - (y0 + t * dy))
        m |= d <= r
    return m


def taper(w, h, pts, r0, r1):
    """A tube whose radius runs from r0 at the first point to r1 at the last."""
    m = np.zeros((h, w), bool)
    segs = list(zip(pts, pts[1:]))
    lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs]
    tot = sum(lens) or 1
    acc = 0
    for (a, b), ln in zip(segs, lens):
        n = max(2, int(ln * 2))
        for i in range(n + 1):
            f = i / n
            x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
            r = r0 + (r1 - r0) * (acc + ln * f) / tot
            m |= tube(w, h, [(x, y)], r)
        acc += ln
    return m


def ell(w, h, cx, cy, rx, ry):
    yy, xx = grid_xy(w, h)
    return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0


def rect(w, h, x0, y0, x1, y1):
    m = np.zeros((h, w), bool)
    m[y0:y1 + 1, x0:x1 + 1] = True
    return m


def profile(w, h, y0, halves, cx):
    """Rows from y0 with the given half widths about cx (a leaf or arch shape)."""
    m = np.zeros((h, w), bool)
    xs = np.arange(w)
    for i, hw in enumerate(halves):
        if 0 <= y0 + i < h:
            m[y0 + i] = np.abs(xs - cx) <= hw - 0.5
    return m


def sh(a, dx, dy):
    """a seen from (x+dx, y+dy): False outside the picture."""
    h, w = a.shape
    out = np.zeros_like(a)
    ys0, ys1 = max(0, -dy), h - max(0, dy)
    xs0, xs1 = max(0, -dx), w - max(0, dx)
    out[ys0:ys1, xs0:xs1] = a[ys0 + dy:ys1 + dy, xs0 + dx:xs1 + dx]
    return out


def part(g, m, t, outline=True):
    """Fill mask m on g: an outline rim, then a top left lit bevel in tones t."""
    sd, sha, base, lit, hi = t
    inner = m & sh(m, 1, 0) & sh(m, -1, 0) & sh(m, 0, 1) & sh(m, 0, -1) if outline else m
    lx, uy = ~sh(inner, -1, 0), ~sh(inner, 0, -1)
    rx, dy = ~sh(inner, 1, 0), ~sh(inner, 0, 1)
    L, R = lx | uy, rx | dy
    R2 = ~sh(inner, 2, 0) | ~sh(inner, 0, 2) | ~sh(inner, 1, 1)
    tone = np.full(m.shape, base, dtype="<U1")
    tone[R2] = sha
    tone[R & ~L] = sd
    tone[L & ~R] = lit
    tone[lx & uy & ~R] = hi
    tone[L & R] = lit
    tone[(rx & lx) & dy] = sha
    ys, xs = np.nonzero(inner)
    if len(xs) > 30:  # big forms turn away from the light towards the bottom right
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]]
        pdiag = ((xx - x0) / max(1, x1 - x0) + (yy - y0) / max(1, y1 - y0)) / 2
        tone[(pdiag > 0.74) & (tone == base)] = sha
    g[m & ~inner] = "O"
    g[inner] = tone[inner]
    return inner


def put(g, small, x0, y0):
    for dy, line in enumerate(small):
        for dx, ch in enumerate(line.replace("|", "")):
            if ch != "." and 0 <= y0 + dy < g.shape[0] and 0 <= x0 + dx < g.shape[1]:
                g[y0 + dy, x0 + dx] = ch


def dots(g, pts):
    for x, y, ch in pts:
        g[y, x] = ch


def subst(g, box, mapping):
    """Recolour inside box (x0, y0, x1, y1 inclusive) by a char map (the lit copies)."""
    x0, y0, x1, y1 = box
    sub = g[y0:y1 + 1, x0:x1 + 1]
    for a, b in mapping.items():
        sub[sub == a] = b


def grain(g, inner, seed, n, chars=("2",), along="v"):
    """Short grain strokes on the base tone of the ash."""
    rng = np.random.default_rng(seed)
    ys, xs = np.nonzero(inner & (g == "3"))
    if len(xs) == 0:
        return
    for i in rng.choice(len(xs), size=min(n, len(xs)), replace=False):
        x, y = xs[i], ys[i]
        L = int(rng.integers(2, 4))
        for k in range(L):
            yy, xx = (y + k, x) if along == "v" else (y, x + k)
            if yy < g.shape[0] and xx < g.shape[1] and inner[yy, xx] and g[yy, xx] == "3":
                g[yy, xx] = chars[k % len(chars)]


def weave_reed(g, inner, period=4):
    """Reed weave on a reed part: strips over and under, a darker tie every `period`."""
    ys, xs = np.nonzero(inner)
    for y, x in zip(ys, xs):
        cur = g[y, x]
        if cur in ("P", "6"):
            continue
        k = (x + (y // 2) * 2) % period
        if k == 0:
            g[y, x] = "6"
        elif cur == "7":
            g[y, x] = "8" if y % 2 else "7"


# ---------------------------------------------------------------- small hand drawn things
SPROUT = [  # two leaves on a stalk tip
    ".OO...OO.",
    "OedO.OdcO",
    "OdcbOcbaO",
    ".ObaObaO.",
    "..OO4OO..",
]
LEAF_R = [  # a leaf pointing up right
    "..OO",
    ".OeO",
    "OdcO",
    "OcbO",
    "OOO.",
]
LEAF_L = [  # a leaf pointing up left
    "OO..",
    "OeO.",
    "OdcO",
    ".ObO",
    "..OO",
]
LEAF_S = [  # a leaf hanging down right
    "OOO.",
    "OdcO",
    ".ObaO",
    "..OO.",
]
FLOWER = [".}.", "}!}", ".}."]
JAR_A = [  # a glass jar of dried herbs, cork stopper
    ".O7O.",
    "OOOOO",
    "OEFFO",
    "OEpoO",
    "OSpoO",
    "OpooO",
    ".OOO.",
]
JAR_B = [  # a little jar of berries
    ".OO.",
    "OEFO",
    "OURO",
    "ORyO",
    ".OO.",
]
BOOK_UP = [  # a slim blue book with a leaf on its spine
    "OOOO",
    "OzHO",
    "OzHO",
    "OdbO",
    "OzHO",
    "OzlO",
    "OOOO",
]
BOOK_FLAT = [
    "OOOOOOO",
    "OCCCCVO",
    "OOOOOOO",
    "OiiihfO",
    "OOOOOOO",
]
HERBS = [  # a bunch hung upside down
    ".OO.",
    "O98O",
    "OSpO",
    "OpoO",
    "OSoO",
    ".OpO",
    "..O.",
]


# ---------------------------------------------------------------- seats
def leaf_back(g, y0, cx, halves, veins=True):
    """A leaf shaped back of bent branches: the rim, a midrib and two side veins, open
    between them (the floor shows through)."""
    W, H = g.shape[1], g.shape[0]
    m = profile(W, H, y0, halves, cx)
    gap = profile(W, H, y0 + 3, [h - 2.6 for h in halves[3:-3]], cx)
    gap &= ~rect(W, H, int(cx) - 1, 0, int(cx), H - 1)
    if veins:
        for k in range(0, 4):  # side veins rising from the midrib
            vy = y0 + 9 - k
            gap &= ~rect(W, H, int(cx) - 2 - k, vy, int(cx) - 2 - k, vy + 1)
            gap &= ~rect(W, H, int(cx) + 1 + k, vy, int(cx) + 1 + k, vy + 1)
    inner = part(g, m & ~gap, WOOD)
    return inner


def reed_seat(g, x0, y0, x1, y1):
    m = rect(g.shape[1], g.shape[0], x0, y0, x1, y1)
    inner = part(g, m, REED)
    weave_reed(g, inner)


def chair(turn):
    W, H = 16, 32
    g = blank(W, H)
    if turn == 0:
        for x in (5, 10):  # the far legs
            part(g, tube(W, H, [(x, 22), (x, 28)], 1.0), DWOOD)
        leaf_back(g, 3, 7.5, [1, 2, 3, 4, 5, 5.5, 6, 6, 6, 6, 6, 6, 5.5, 5, 5, 5, 4.5],
                  veins=False)
        put(g, SPROUT, 3, 0)
        reed_seat(g, 1, 17, 14, 22)
        part(g, tube(W, H, [(1.5, 23), (14, 23)], 1.0), WOOD)
        part(g, tube(W, H, [(3, 23), (3, 27), (2.5, 31)], 1.5), WOOD)
        part(g, tube(W, H, [(12.5, 23), (12.5, 27), (13, 31)], 1.5), WOOD)
    elif turn == 1:
        part(g, tube(W, H, [(4, 22), (8, 28), (11, 23)], 0.9), DWOOD)  # a curved stretcher
        back = [(11.5, 31), (11, 22), (11, 14), (12.5, 8), (11.5, 4), (9, 2.5), (7, 3.5)]
        inner = part(g, tube(W, H, back, 1.5), WOOD)
        grain(g, inner, 3, 4)
        put(g, LEAF_L, 4, 1)
        put(g, LEAF_R, 12, 9)
        reed_seat(g, 2, 17, 12, 21)
        part(g, tube(W, H, [(2, 22), (12, 22)], 1.0), WOOD)
        part(g, tube(W, H, [(3.5, 22), (3.5, 27), (3, 31)], 1.5), WOOD)
    else:
        for x in (4, 11):
            part(g, tube(W, H, [(x, 20), (x, 26)], 1.0), DWOOD)
        reed_seat(g, 1, 16, 14, 21)
        inner = leaf_back(g, 8, 7.5, [1, 2, 3, 4, 5, 5.5, 6, 6, 6, 6, 6, 6, 5.5, 5, 5, 5, 4.5],
                          veins=False)
        grain(g, inner, 5, 7)
        put(g, SPROUT, 3, 5)
        part(g, tube(W, H, [(3, 24), (3, 28), (2.5, 31)], 1.5), WOOD)
        part(g, tube(W, H, [(12.5, 24), (12.5, 28), (13, 31)], 1.5), WOOD)
    return g


def cushion(g, x0, y0, x1, y1):
    W, H = g.shape[1], g.shape[0]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    m = ell(W, H, cx, cy, (x1 - x0) / 2 + 0.6, (y1 - y0) / 2 + 0.6)
    m &= rect(W, H, x0, y0, x1, y1)
    inner = part(g, m, MOSS)
    # a stitched leaf on each cushion
    ix, iy = int(cx), int(cy)
    for x, y, c in ((ix - 1, iy, "b"), (ix, iy, "a"), (ix + 1, iy, "b"), (ix, iy - 1, "M")):
        if inner[y, x]:
            g[y, x] = c


def bench_back(g, yoff, front):
    """The curved back: an ash rail on top of a woven reed panel, scroll arms at each end."""
    W, H = g.shape[1], g.shape[0]
    xs = np.arange(W)
    top = 7 + yoff + np.round(4 * ((xs - 15.5) / 14) ** 2).astype(int)
    m = np.zeros((H, W), bool)
    for x in range(3, 29):
        m[top[x] + 1:19 + yoff, x] = True
    inner = part(g, m, REED)
    weave_reed(g, inner)
    rail = [(x, 7 + yoff + 4 * ((x - 15.5) / 14) ** 2) for x in range(2, 30, 3)] + [(29, 11 + yoff)]
    ri = part(g, tube(W, H, rail, 1.4), WOOD)
    grain(g, ri, 11, 5, along="h")
    for pts in ([(4, 21 + yoff), (2.5, 16 + yoff), (3, 12 + yoff), (5.5, 11 + yoff)],
                [(27, 21 + yoff), (28.5, 16 + yoff), (28, 12 + yoff), (25.5, 11 + yoff)]):
        part(g, tube(W, H, pts, 1.5), WOOD)
    if front:
        put(g, SPROUT, 11, 1 + yoff)
        put(g, LEAF_L, 0, 8 + yoff)
        put(g, LEAF_R, 28, 8 + yoff)


def bench(turn):
    if turn == 1:
        return bench_side()
    W, H = 32, 32
    g = blank(W, H)
    if turn == 0:
        for x in (8, 23):
            part(g, tube(W, H, [(x, 22), (x, 28)], 1.0), DWOOD)
        bench_back(g, 0, True)
        si = part(g, rect(W, H, 1, 18, 30, 23), WOOD)
        grain(g, si, 13, 5, along="h")
        cushion(g, 3, 13, 15, 21)
        cushion(g, 16, 13, 28, 21)
        part(g, tube(W, H, [(1.5, 24), (29.5, 24)], 1.0), WOOD)
        part(g, tube(W, H, [(4, 26), (15.5, 28.5), (27, 26)], 0.9), WOOD)
        part(g, tube(W, H, [(3.5, 24), (3.5, 28), (3, 31)], 1.5), WOOD)
        part(g, tube(W, H, [(27.5, 24), (27.5, 28), (28, 31)], 1.5), WOOD)
    else:
        for x in (8, 23):
            part(g, tube(W, H, [(x, 19), (x, 25)], 1.0), DWOOD)
        si = part(g, rect(W, H, 1, 14, 30, 19), WOOD)
        cushion(g, 3, 10, 15, 17)
        cushion(g, 16, 10, 28, 17)
        bench_back(g, 5, False)
        put(g, SPROUT, 11, 5)
        part(g, tube(W, H, [(4, 25), (3.5, 28), (3, 31)], 1.5), WOOD)
        part(g, tube(W, H, [(27, 25), (27.5, 28), (28, 31)], 1.5), WOOD)
    return g


def bench_side():
    """Turn 1 (faces left), 16x48: the back runs down the right, seat and cushions on the left."""
    W, H = 16, 48
    g = blank(W, H)
    part(g, tube(W, H, [(12, 38), (12.5, 45)], 1.0), DWOOD)
    back = rect(W, H, 10, 7, 14, 40)
    inner = part(g, back, REED)
    weave_reed(g, inner)
    ri = part(g, tube(W, H, [(13, 6), (13.5, 16), (13, 26), (13.5, 36), (13, 41)], 1.5), WOOD)
    grain(g, ri, 17, 6)
    si = part(g, rect(W, H, 2, 14, 11, 40), WOOD)
    grain(g, si, 19, 6)
    cushion(g, 3, 15, 10, 26)
    cushion(g, 3, 28, 10, 39)
    part(g, tube(W, H, [(2, 41), (12, 41)], 1.0), WOOD)
    for pts in ([(3, 16), (2.5, 12), (5, 10), (8, 11)], [(3, 39), (2.5, 42), (5, 43.5)]):
        part(g, tube(W, H, pts, 1.4), WOOD)
    part(g, tube(W, H, [(3.5, 41), (3.5, 44), (3, 47)], 1.5), WOOD)
    part(g, tube(W, H, [(12, 41), (12.5, 47)], 1.4), WOOD)
    put(g, LEAF_R, 12, 2)
    put(g, LEAF_L, 9, 3)
    return g


# ---------------------------------------------------------------- table and bed
def table(turn):
    W, H = 32, 48
    g = blank(W, H)
    cx = 15.5
    if turn == 0:
        cy, rx, ry, base = 21, 15, 10.5, 32
    else:
        cy, rx, ry, base = 18, 12.5, 14, 33
    for pts in ([(13, 39), (8, 44), (4, 47)], [(18, 39), (23, 44), (27, 47)],
                [(15.5, 40), (15.5, 47)]):
        part(g, taper(W, H, pts, 2.0, 1.3), WOOD)
    ti = part(g, taper(W, H, [(15.5, base - 2), (15, base + 4), (15.5, 41)], 3.2, 3.6), WOOD)
    grain(g, ti, 23, 6)
    put(g, LEAF_R, 19, base + 2)
    part(g, ell(W, H, cx, cy + 3, rx, ry), ("0", "1", "1", "2", "3"))
    top = ell(W, H, cx, cy, rx, ry)
    inner = part(g, top, WOOD)
    yy, xx = grid_xy(W, H)
    # growth rings: the contour lines of a slightly off centre, wobbly distance
    rr = np.hypot((xx - cx - 1.5) / rx, (yy - cy - 1) / ry) + 0.04 * np.sin(xx * 0.9 + yy * 0.5)
    band = np.floor(rr * 4.6).astype(int)
    ring = inner & ((band != sh(band, 1, 0)) | (band != sh(band, 0, 1))) & (rr < 0.88)
    g[ring & (g == "3")] = "2"
    g[ring & (g == "4")] = "3"
    g[ring & (g == "5")] = "4"
    heart = inner & (rr < 0.1)
    g[heart] = "1"
    # a fine crack from the heart, and a sprig grown out of the rim
    for k in range(1, 6):
        x, y = int(cx + k), int(cy + k * 0.4)
        if inner[y, x]:
            g[y, x] = "1"
    put(g, LEAF_S, int(cx + rx - 3), int(cy + 1))
    return g


def bed(turn):
    W, H = 32, 48
    g = blank(W, H)
    if turn == 0:
        # the living headboard: an arch of two branches with a reed panel
        arch = np.zeros((H, W), bool)
        for y in range(4, 17):
            hw = 13 - max(0, 9 - y) ** 2 * 0.35
            arch[y] = np.abs(np.arange(W) - 15.5) <= hw
        pi = part(g, arch, REED)
        weave_reed(g, pi)
        for pts in ([(2.5, 47), (2.5, 20), (3, 10), (6, 5), (11, 3), (15.5, 2.5)],
                    [(29, 47), (29, 20), (28.5, 10), (25.5, 5), (20, 3), (15.5, 2.5)]):
            ii = part(g, tube(W, H, pts, 1.6), WOOD)
            grain(g, ii, 29, 6)
        put(g, SPROUT, 11, 0)
        put(g, LEAF_L, 0, 11)
        put(g, LEAF_R, 28, 13)
        # mattress body, pillow, sheet fold and the leaf green cover
        part(g, rect(W, H, 4, 16, 27, 43), COVER)
        pm = ell(W, H, 15.5, 18.5, 10.5, 3.6) & rect(W, H, 5, 14, 26, 22)
        part(g, pm, SHEET)
        part(g, rect(W, H, 4, 22, 27, 25), SHEET)
        ci = part(g, rect(W, H, 4, 25, 27, 43), COVER)
        for (lx, ly) in ((8, 29), (19, 28), (13, 35), (23, 36), (7, 39)):  # leaf pattern
            for x, y, c in ((lx, ly, "k"), (lx + 1, ly - 1, "k"), (lx + 1, ly, "j"),
                            (lx + 2, ly - 1, "j"), (lx, ly + 1, "h")):
                if ci[y, x] and g[y, x] in "ij":
                    g[y, x] = c
        part(g, tube(W, H, [(3, 41), (15.5, 43), (28.5, 41)], 1.5), WOOD)
    else:
        # head on the left: the arched headboard seen from the side
        part(g, tube(W, H, [(28.5, 47), (28.5, 22), (27.5, 17)], 1.5), WOOD)
        part(g, rect(W, H, 5, 17, 28, 43), COVER)
        pm = ell(W, H, 9.5, 29.5, 3.8, 11) & rect(W, H, 6, 17, 13, 42)
        part(g, pm, SHEET)
        part(g, rect(W, H, 13, 17, 16, 43), SHEET)
        ci = part(g, rect(W, H, 16, 17, 28, 43), COVER)
        for (lx, ly) in ((19, 22), (24, 27), (19, 33), (24, 39)):
            for x, y, c in ((lx, ly, "k"), (lx + 1, ly - 1, "k"), (lx + 1, ly, "j"),
                            (lx + 2, ly - 1, "j"), (lx, ly + 1, "h")):
                if ci[y, x] and g[y, x] in "ij":
                    g[y, x] = c
        hb = tube(W, H, [(3, 47), (3, 20), (3.5, 10), (5, 5), (7, 2.5)], 2.6)
        hi = part(g, hb, WOOD)
        grain(g, hi, 31, 8)
        part(g, tube(W, H, [(4.5, 9), (7.5, 13), (7.5, 18)], 1.1), WOOD)
        put(g, SPROUT, 3, 0)
        put(g, LEAF_R, 7, 12)
        part(g, tube(W, H, [(28.5, 18), (29, 30), (28.5, 47)], 1.5), WOOD)
        part(g, tube(W, H, [(5, 44), (16, 45.5), (28, 44)], 1.1), WOOD)
    return g


# ---------------------------------------------------------------- rug
def rug_letters(w, h):
    """The colour map of the 48x32 leaf rug: reed border, green field, a leaf chain round the
    field and one big leaf in the middle; built as a quarter and mirrored both ways."""
    qw, qh = w // 2, h // 2
    q = [["."] * qw for _ in range(qh)]
    for y in range(qh):
        for x in range(qw):
            if x < 2:
                c = "f" if (y % 2 == 1 or x == 1) and y > 0 else "."
            elif y == 0 or x == 2:
                c = "O"
            elif y == 1 or x == 3:
                c = "B"
            elif y == 2 or x == 4:
                c = "W"
            elif y == 3 or x == 5:
                c = "B"
            elif y == 4 or x == 6:
                c = "g"
            else:
                c = "G"
                # the leaf chain: a vine line with leaves along the top and the ends
                if y == 7 and x >= 9:
                    c = "l"
                if x == 9 and y >= 7:
                    c = "l"
                if y in (6, 8) and x >= 11 and (x - 11) % 6 in (1, 2, 3):
                    c = "L" if (x - 11) % 6 != 3 else "K"
                if y in (5, 9) and x >= 11 and (x - 11) % 6 == 2:
                    c = "L"
                if x in (8, 10) and y >= 10 and (y - 10) % 5 in (0, 1):
                    c = "L"
                # the big middle leaf (mirrored into a lens), veins every three
                u = (qw - 0.5 - x) / 11.0
                if u < 1:
                    half = 5.6 * (1 - u * u)
                    d = (qh - 0.5) - y
                    if d <= half:
                        c = "L"
                        if d > half - 1:
                            c = "g"
                        elif d < 1:
                            c = "l"
                        elif (x + int(d)) % 3 == 0 and d < half - 1.5:
                            c = "K"
            q[y][x] = c
    top = ["".join(r) + "".join(r[::-1]) for r in q]
    return top + top[::-1]


def rug_weave(letters):
    tone = {"B": [("thatch", 6), ("thatch", 5)], "W": [("thatch", 7), ("thatch", 6)],
            "G": [("crop", 2), ("crop", 1)], "g": [("crop", 0), ("crop", 0)],
            "l": [("leaf", 3), ("leaf", 2)], "L": [("leaf", 5), ("leaf", 4)],
            "K": [("leaf", 6), ("leaf", 5)], "f": [("thatch", 6), ("thatch", 7)],
            "O": [("timber", 0), ("timber", 0)]}
    h, w = len(letters), len(letters[0])
    a = np.zeros((h, w), np.uint8)
    for y in range(h):
        for x in range(w):
            ch = letters[y][x]
            if ch == ".":
                continue
            if ch == "f":
                d = 1 if (y % 4 == 1) else 0
            else:
                d = 1 if (y % 3 == 1 and (x + y) % 6 < 2) else 0
            a[y, x] = I(*tone[ch][d])
    return a


def rotate_letters(letters):
    arr = np.array([list(r) for r in letters])
    return ["".join(r) for r in np.rot90(arr, -1)]


# ---------------------------------------------------------------- lamp, shelf, plants
BUD = [  # a closed moonpetal: three petals wrapped round, their edges catching the light
    "....O....",
    "...OTO...",
    "..OTvuO..",
    ".OTvvutO.",
    ".OvTvutO.",
    "OTvvTutsO",
    "OvvuTutsO",
    "OvuutTtsO",
    ".OuutTsO.",
    "..OOOOO..",
]
BUD_LIT = {"T": "X", "v": "X", "u": "W", "t": "G", "s": "Q"}


def bud(g, x0, y0, down=False):
    put(g, BUD[::-1] if down else BUD, x0, y0)


def moon_lamp(lit):
    W, H = 16, 32
    g = blank(W, H)
    for pts in ([(7.5, 27), (4, 30), (2.5, 31)], [(7.5, 27), (11, 30), (12.5, 31)]):
        part(g, taper(W, H, pts, 1.5, 1.0), WOOD)
    part(g, ell(W, H, 7.5, 30, 4.5, 2.2), WOOD)
    si = part(g, tube(W, H, [(7.5, 29), (8, 22), (7, 16), (7.5, 11)], 1.0), WOOD)
    put(g, LEAF_L, 3, 16)
    put(g, LEAF_R, 9, 20)
    bud(g, 3, 1)
    put(g, [".ObOcO.", "..OOO.."], 4, 10)  # the sepals
    if lit:
        subst(g, (3, 1, 11, 9), BUD_LIT)
        dots(g, [(7, 0, "Q"), (8, 1, "W"), (3, 3, "Q"), (12, 4, "G"), (2, 7, "Y"),
                 (13, 8, "Q"), (11, 1, "Y")])
    return g


def shelf():
    W, H = 32, 32
    g = blank(W, H)
    bi = part(g, rect(W, H, 4, 5, 27, 29), ("P", "P", "6", "7", "7"))
    weave_reed(g, bi)
    for x in range(5, 27):  # the back sits in shadow under each board
        for y in (6, 18):
            if bi[y, x]:
                g[y, x] = "P"
    for pts in ([(3, 31), (3, 14), (3.5, 7), (6, 3.5), (11, 2), (14.5, 2.5)],
                [(28.5, 31), (28.5, 13), (28, 7), (25.5, 3.5), (20.5, 2), (16.5, 2.5)]):
        ii = part(g, tube(W, H, pts, 1.6), WOOD)
        grain(g, ii, 37, 5)
    put(g, SPROUT, 11, 0)
    put(g, LEAF_R, 28, 8)
    for y0 in (14, 27):
        si = part(g, rect(W, H, 1, y0, 30, y0 + 4), WOOD)
        grain(g, si, y0, 4, along="h")
    put(g, HERBS, 6, 6)
    put(g, JAR_A, 12, 8)
    put(g, JAR_B, 18, 10)
    put(g, BOOK_UP, 23, 8)
    put(g, BOOK_FLAT, 5, 22)
    put(g, JAR_A, 14, 20)
    put(g, ["..OOO..", ".OcdbO.", "OObcaOO", "O4433O.", ".O321O.", "..OOO.."], 21, 21)
    return g


def fern():
    W, H = 16, 32
    g = blank(W, H)
    fronds = [
        [(6.5, 23), (4, 17), (1.5, 13), (0.5, 11)],
        [(9, 23), (11.5, 17), (14, 13.5), (15, 11.5)],
        [(7, 23), (5.5, 14), (6, 7), (8, 3)],
        [(8.5, 23), (10, 14), (11, 8), (13, 5)],
        [(7, 23), (3.5, 20), (0.5, 20)],
        [(9, 23), (12.5, 21), (15, 21.5)],
    ]
    for i, pts in enumerate(fronds):
        m = taper(W, H, pts, 1.2, 0.6) | taper(W, H, pts[1:], 2.4, 0.7)
        # leaflets: notch the rim every other step along the frond
        yy, xx = grid_xy(W, H)
        dist = np.full((H, W), 1e9)
        along = np.zeros((H, W))
        acc = 0.0
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            dx, dy = x1 - x0, y1 - y0
            ln = math.hypot(dx, dy)
            t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / (ln * ln), 0, 1)
            d = np.hypot(xx - (x0 + t * dx), yy - (y0 + t * dy))
            better = d < dist
            dist[better] = d[better]
            along[better] = acc + t[better] * ln
            acc += ln
        rim = m & ~(sh(m, 1, 0) & sh(m, -1, 0) & sh(m, 0, 1) & sh(m, 0, -1))
        notch = rim & (np.floor(along / 1.6).astype(int) % 2 == 0) & (along > 3) & (dist > 1.2)
        m &= ~notch
        inner = part(g, m, LEAFT)
        stripe = inner & (np.floor(along / 1.6).astype(int) % 2 == 1) & (dist > 0.8)
        g[stripe & (g == "c")] = "b"
        g[stripe & (g == "d")] = "c"
        g[inner & (dist < 0.6)] = "a"
    pot = profile(W, H, 22, [6, 6.5, 6.5, 6.5, 6, 6, 5.5, 5.5, 5, 4.5], 7.5)
    pi = part(g, pot, REED)
    weave_reed(g, pi, 3)
    part(g, tube(W, H, [(1.5, 22.5), (13.5, 22.5)], 1.1), REED)
    return g


def vine():
    W, H = 16, 32
    g = blank(W, H)
    si = part(g, tube(W, H, [(8, 27), (6.5, 21), (9, 14), (6.5, 7), (8.5, 2)], 1.0), WOOD)
    for i, (x, y) in enumerate(((3, 3), (9, 6), (3, 10), (9, 13), (3, 17), (9, 19), (4, 22))):
        put(g, LEAF_L if i % 2 == 0 else LEAF_R, x if i % 2 == 0 else x + 1, y)
    for x, y in ((7, 9), (5, 16), (10, 11), (8, 4)):
        put(g, FLOWER, x - 1, y - 1)
    part(g, ell(W, H, 7.5, 28.5, 6.5, 3.4), WOOD)
    part(g, ell(W, H, 7.5, 26.8, 5.2, 1.6), ("0", "0", "1", "1", "2"))
    put(g, LEAF_S, 9, 25)
    return g


# ---------------------------------------------------------------- hearth
STONES = [(5, 3), (11, 2), (17, 2), (23, 3), (27, 7), (3, 9), (9, 8), (15, 7), (21, 8),
          (26, 13), (4, 15), (10, 14), (16, 13), (22, 14), (28, 19), (3, 21), (8, 20),
          (23, 20), (27, 25), (3, 27), (7, 26), (24, 26), (28, 31), (3, 33), (7, 32),
          (24, 32), (28, 37), (3, 39), (7, 38), (24, 38), (14, 18), (19, 18)]


def hearth(lit):
    W, H = 32, 48
    g = blank(W, H)
    body = ell(W, H, 15.5, 12, 12.5, 13) | rect(W, H, 1, 14, 30, 43)
    inner = part(g, body, STONE)
    yy, xx = grid_xy(W, H)
    pts = np.array(STONES, float)
    d = np.hypot(xx[..., None] - pts[:, 0], (yy[..., None] - pts[:, 1]) * 1.2)
    near = d.argmin(-1)
    edge = (near != sh(near, 1, 0)) | (near != sh(near, 0, 1))
    for y, x in zip(*np.nonzero(inner)):
        cxs, cys = pts[near[y, x]]
        if edge[y, x]:
            g[y, x] = "q"
        elif (x - cxs) + (y - cys) < -2.2:
            g[y, x] = "J" if (x - cxs) + (y - cys) < -3.5 else "x"
        elif (x - cxs) + (y - cys) > 2.2:
            g[y, x] = "r"
        elif g[y, x] not in "qr":
            g[y, x] = "w"
    # moss on the crown
    for x, y in ((9, 2), (10, 2), (12, 1), (13, 1), (19, 1), (20, 2), (22, 3)):
        g[y, x] = "c" if (x + y) % 2 else "b"
    # the opening
    op = (ell(W, H, 15.5, 28, 6.6, 7) | rect(W, H, 9, 28, 22, 41))
    oi = part(g, op, ("#", "#", "#", "#", "#"))
    for y, x in zip(*np.nonzero(oi)):
        if y < 31 and (x * 3 + y * 5) % 11 == 0:
            g[y, x] = "q"
    for pts_ in ([(10, 40), (15, 38.5)], [(21, 40), (16, 38.5)]):
        part(g, tube(W, H, pts_, 1.2), WOOD)
    # roots of pale ash framing the arch and running down the sides
    for pts_ in ([(7.5, 43), (7.5, 30), (9, 23.5), (15.5, 19.5), (22, 23.5), (23.5, 30),
                  (23.5, 43)],):
        ri = part(g, tube(W, H, pts_, 1.5), WOOD)
        grain(g, ri, 41, 6)
    for pts_ in ([(11, 0.5), (6, 5), (3, 13), (2.5, 26), (1.5, 43)],
                 [(20, 0.5), (25, 5), (28, 13), (28.5, 26), (29.5, 43)],
                 [(3, 14), (6, 18), (7.5, 24)], [(28, 14), (25, 18), (23.5, 24)]):
        part(g, taper(W, H, pts_, 1.6, 1.1), WOOD)
    put(g, SPROUT, 11, 15)
    put(g, LEAF_L, 0, 5)
    put(g, LEAF_R, 28, 5)
    # the hearth stone
    hs = part(g, rect(W, H, 0, 42, 31, 47), STONE)
    for x in (7, 16, 24):
        for y in (45, 46):
            if hs[y, x]:
                g[y, x] = "q"
    if lit:
        put(g, [
            "....*.....",
            "...*~...*.",
            "..*~^.*~..",
            "..~^&.~^*.",
            ".*^&^~^&~.",
            ".~&^*~&^~*",
            "*^&~**~&^~",
            "~^~*XX*~^&",
            "&^**..*~^.",
        ], 11, 29)
        for y, x in zip(*np.nonzero(oi)):
            if g[y, x] == "#" and y > 31 and (x + y) % 2 == 0:
                g[y, x] = "&"
    return g


# ---------------------------------------------------------------- wall pieces (top aligned)
def screen_window():
    W, H = 16, 32
    g = blank(W, H)
    halves = [1, 2.5, 4, 5, 6, 6.6, 7, 7] + [7] * 13
    outer = profile(W, H, 1, halves, 7.5)
    part(g, outer, WOOD)
    inner = profile(W, H, 3, [h - 2 for h in halves[:8]] + [5] * 13, 7.5) & rect(W, H, 0, 0, 15, 19)
    ii = part(g, inner, ("H", "z", "z", "Z", "Z"))
    for y, x in zip(*np.nonzero(ii)):  # the woven reed screen, let down below the arch
        if y < 9:
            continue
        if y == 9:
            g[y, x] = "O"
        elif y == 10:
            g[y, x] = "9" if x < 9 else "7"
        elif y == 11:
            g[y, x] = "6"
        elif x % 3 == 0:
            g[y, x] = "6"
        else:
            g[y, x] = ("8" if x < 8 else "7") if (y + (x // 3)) % 2 else "7"
    for x, y in ((5, 6), (6, 5), (9, 7)):  # a few leaves seen through the arch
        g[y, x] = "b"
    g[6, 6] = "c"
    si = part(g, rect(W, H, 0, 19, 15, 22), WOOD)
    put(g, SPROUT, 3, 0)
    for x, y in ((0, 12), (1, 16)):
        put(g, LEAF_L, x, y)
    put(g, LEAF_S, 12, 21)
    return g


def bark_painting():
    W, H = 16, 32
    g = blank(W, H)
    dots(g, [(7, 2, "O"), (8, 2, "O"), (6, 3, "O"), (9, 3, "O"), (5, 4, "O"), (10, 4, "O")])
    sheet = rect(W, H, 2, 6, 13, 21)
    for x, y in ((2, 6), (13, 6), (2, 21), (13, 21), (13, 12), (2, 15), (7, 21), (13, 18)):
        sheet[y, x] = False
    si = part(g, sheet, BARKP)
    for y, x in zip(*np.nonzero(si)):  # bark fibre
        if (x * 7 + y * 3) % 11 == 0 and g[y, x] == "N":
            g[y, x] = "n"
    part(g, tube(W, H, [(1, 5.5), (14, 5.5)], 1.0), WOOD)
    put(g, [  # a painted wren on a leafy sprig
        "...lHH.....",
        "..lzzZO!...",
        ".lzzzzzl...",
        "lllzzzl....",
        "..llll.....",
        "...l..l....",
        "..abaaabba.",
        ".ac.b.cb.c.",
        "..c...b....",
    ], 3, 10)
    return g


def hanging_planter():
    W, H = 16, 32
    g = blank(W, H)
    dots(g, [(7, 0, "O"), (8, 0, "O"), (7, 1, "O"), (8, 1, "O")])
    for k in range(1, 9):
        g[1 + k, 7 - k // 2] = "6"
        g[1 + k, 8 + k // 2] = "6"
    part(g, ell(W, H, 7.5, 9.5, 6, 5) & rect(W, H, 0, 9, 15, 16), WOOD)
    part(g, tube(W, H, [(1.5, 9.5), (13.5, 9.5)], 1.0), WOOD)
    put(g, LEAF_L, 2, 5)
    put(g, LEAF_R, 9, 5)
    put(g, LEAF_R, 5, 4)
    for sx, length in ((2, 11), (12, 8), (5, 5)):  # trailing strands of small leaves
        for k in range(length):
            y = 10 + k
            x = sx + (1 if (k // 3) % 2 else 0)
            if 0 <= y < H and g[y, x] == ".":
                g[y, x] = "a"
            if k % 2 == 0 and y < H:
                for xx, c in ((x - 1, "c"), (x + 1, "d")):
                    if g[y, xx] == ".":
                        g[y, xx] = c
    return g


def wall_lamp(lit):
    W, H = 16, 32
    g = blank(W, H)
    part(g, rect(W, H, 5, 16, 9, 22), WOOD)
    bi = part(g, tube(W, H, [(7, 18), (6, 13), (4.5, 8), (6, 4.5), (9.5, 3.5), (11, 5),
                             (11, 6.5)], 1.3), WOOD)
    grain(g, bi, 43, 3)
    put(g, LEAF_L, 1, 9)
    put(g, LEAF_R, 7, 9)
    put(g, ["OOO", "ObO"], 10, 7)
    bud(g, 7, 8, down=True)
    if lit:
        subst(g, (7, 8, 15, 17), BUD_LIT)
        dots(g, [(12, 17, "Q"), (11, 18, "Y"), (14, 17, "Y"), (8, 15, "Y"), (15, 11, "Q")])
    return g


# ---------------------------------------------------------------- write
def to_idx(g):
    a = np.zeros(g.shape, np.uint8)
    for (y, x), ch in np.ndenumerate(g):
        if ch != ".":
            a[y, x] = I(*KEY[ch])
    return a


def pieces():
    rl = rug_letters(48, 32)
    out = {
        "grown-chair-0": chair(0), "grown-chair-1": chair(1), "grown-chair-2": chair(2),
        "window-bench-0": bench(0), "window-bench-1": bench(1), "window-bench-2": bench(2),
        "curved-table-0": table(0), "curved-table-1": table(1),
        "grown-bed-0": bed(0), "grown-bed-1": bed(1),
        "moonpetal-lamp-0": moon_lamp(False), "moonpetal-lamp-0-lit": moon_lamp(True),
        "curved-shelf-0": shelf(), "potted-fern-0": fern(), "living-vine-0": vine(),
        "grown-hearth-0": hearth(False), "grown-hearth-0-lit": hearth(True),
        "woven-screen-window-0": screen_window(), "bark-painting-0": bark_painting(),
        "hanging-planter-0": hanging_planter(),
        "elf-wall-lamp-0": wall_lamp(False), "elf-wall-lamp-0-lit": wall_lamp(True),
    }
    out = {k: to_idx(v) for k, v in out.items()}
    out["leaf-rug-0"] = rug_weave(rl)
    out["leaf-rug-1"] = rug_weave(rotate_letters(rl))
    return out


REVIEW = os.path.join(ROOT, "art-source", "build", "review", "feb-room.png")
PEOPLE = os.path.join(ROOT, "art", "people")


def person(kind, layers):
    out = Image.new("RGBA", (16, 36))
    for name in layers:
        im = Image.open(os.path.join(PEOPLE, kind, f"people-{kind}-{name}.png")).convert("RGBA")
        out.alpha_composite(im.crop((0, 0, 16, 36)))
    return out


def room(built, lit):
    """A 14 by 8 tile elf room: grown pale timber back wall two tiles high, pale ash floor."""
    import review_shadow as rs
    pal = px.variant_palette("home")
    rgba = {n: Image.fromarray(px.to_rgba(a, pal), "RGBA") for n, a in built.items()}
    col = {k: tuple(pal[I(*v)]) for k, v in KEY.items()}
    W, H = 14 * 16, 8 * 16
    out = Image.new("RGBA", (W, H))
    for y in range(H):
        for x in range(W):
            if y < 2:
                c = col["1"] if y == 1 else col["O"]
            elif y < 30:
                k = x % 12
                c = col["2"] if k == 11 else (col["4"] if k < 2 else col["3"])
                if k not in (0, 11) and (x * 5 + y * 3) % 23 == 0:
                    c = col["2"]
            elif y < 32:
                c = col["2"] if y == 30 else col["1"]
            else:
                fy = y - 32
                board = fy // 5
                seam = fy % 5 == 4 or (x + board * 29) % 52 == 0
                c = col["2"] if seam else (col["4"] if (fy % 5) == 0 else col["3"])
            out.putpixel((x, y), (*c, 255))
    sfx = "-lit" if lit else ""

    def pic(n):
        return rgba.get(n + sfx, rgba[n])
    out.alpha_composite(rgba["leaf-rug-0"], (40, 72))
    out.alpha_composite(rgba["leaf-rug-1"], (192, 72))
    for n, c in (("woven-screen-window-0", 0), ("bark-painting-0", 4), ("elf-wall-lamp-0", 5),
                 ("hanging-planter-0", 9), ("elf-wall-lamp-0", 10),
                 ("woven-screen-window-0", 13)):
        out.alpha_composite(pic(n), (c * 16, 0))
    human = person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                               "hair-short-front"])
    brim = person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt",
                                 "boots", "hair-curls-short-front"])
    stand = [("potted-fern-0", 0, 48), ("grown-hearth-0", 16, 48), ("window-bench-0", 64, 48),
             ("moonpetal-lamp-0", 96, 48), ("curved-shelf-0", 112, 48), ("living-vine-0", 144, 48),
             ("grown-bed-0", 176, 64), ("grown-chair-0", 56, 72), ("curved-table-0", 48, 104),
             ("grown-chair-1", 80, 96), ("grown-chair-2", 56, 120), ("moonpetal-lamp-0", 144, 96),
             ("curved-table-1", 192, 120), ("window-bench-2", 0, 128),
             ("window-bench-1", 160, 128), ("grown-bed-1", 112, 128),
             (human, 96, 112), (brim, 16, 104)]
    for n, x, ground in sorted(stand, key=lambda t: t[2]):
        im = n if isinstance(n, Image.Image) else pic(n)
        size = rs.figure_size() if isinstance(n, Image.Image) else rs.prop_size(im.width)
        rs.under(out, x + im.width / 2, ground, size, "dirt", 1)
        out.alpha_composite(im, (x, ground - im.height))
    if not lit:
        return out
    a = np.array(out).astype(float)
    orig = np.array(out)
    a[..., :3] *= np.array([0.30, 0.30, 0.45])
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    for cx, cy, r, c in ((32, 38, 56, (190, 120, 60)), (104, 24, 64, (90, 160, 140)),
                         (152, 72, 64, (90, 160, 140)), (91, 14, 26, (90, 160, 140)),
                         (171, 14, 26, (90, 160, 140))):
        gl = np.clip(1 - np.hypot(xx - cx, (yy - cy) * 1.3) / r, 0, 1) ** 1.5
        a[..., :3] += gl[..., None] * np.array(c) * 0.9
    a[..., :3] = np.clip(a[..., :3], 0, 255)
    keep = {I(*KEY[c]) for c in FLAME}
    flame = np.zeros(a.shape[:2], bool)
    for n, x, top in (("grown-hearth-0-lit", 16, 0), ("moonpetal-lamp-0-lit", 96, 16),
                      ("moonpetal-lamp-0-lit", 144, 64), ("elf-wall-lamp-0-lit", 80, 0),
                      ("elf-wall-lamp-0-lit", 160, 0)):
        b = built[n]
        flame[top:top + b.shape[0], x:x + b.shape[1]] |= np.isin(b, list(keep))
    a[flame] = orig[flame]
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def review(built):
    pal = px.variant_palette("home")
    unlit, lit = room(built, False), room(built, True)
    k, pad = 3, 12

    def big(im, z):
        return im.resize((im.width * z, im.height * z), Image.NEAREST)
    top = [big(unlit, k), big(lit, k)]
    crop = [big(unlit.crop((0, 0, 128, 96)), 4), big(lit.crop((0, 0, 128, 96)), 4)]
    strip_ims = [Image.fromarray(px.to_rgba(a, pal), "RGBA") for a in built.values()]
    half = (len(strip_ims) + 1) // 2
    strips = []
    for part_ims in (strip_ims[:half], strip_ims[half:]):
        sw = sum(i.width * 3 + 8 for i in part_ims) + 8
        st = Image.new("RGBA", (sw, 3 * 64 + 16), (214, 206, 186, 255))
        x = 8
        for i in part_ims:
            st.alpha_composite(big(i, 3), (x, st.height - 8 - i.height * 3))
            x += i.width * 3 + 8
        strips.append([st])
    rows = [top, crop] + strips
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
    [f"grown-chair-{t}" for t in range(3)] + [f"window-bench-{t}" for t in range(3)]
    + [f"curved-table-{t}" for t in range(2)] + [f"grown-bed-{t}" for t in range(2)]
    + [f"leaf-rug-{t}" for t in range(2)]
    + ["moonpetal-lamp-0", "moonpetal-lamp-0-lit", "curved-shelf-0", "potted-fern-0",
       "living-vine-0", "grown-hearth-0", "grown-hearth-0-lit", "woven-screen-window-0",
       "bark-painting-0", "hanging-planter-0", "elf-wall-lamp-0", "elf-wall-lamp-0-lit"])


def main():
    paths = {n: os.path.join(HERE, n + ".png") for n in NAMES}
    existing = [n for n, p in paths.items() if os.path.exists(p)]
    if existing and "--force" not in sys.argv:
        print("frozen: the PNGs are the source since the FEb shape pass; not overwriting",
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
