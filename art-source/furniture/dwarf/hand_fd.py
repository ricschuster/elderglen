"""FD (note 130, "The other four styles"): the dwarf furniture style set, first draw.

Dwarf homes: dressed grey and slate stone with cut block joints, smithed dark iron with brass
rivets, square and exact shapes, forge red-orange glow, rune plates (angular marks, not
letters). Pieces sit a little lower and wider-looking than the human ones, in the same picture
sizes (note 130 sizing table).

Seed script, the same method as FB (`../brimmer/hand_fb.py`, whose shader is reused here with
dwarf materials swapped in): grids in MATERIAL letters, a small shader picks each pixel's step
(rounded, lit from the top left). Stone blocks alternate four letters (S, Y, U, V) so every
block is its own part and gets its own rim, which reads as a cut joint.

Materials: stone on `stone` (S, U) and slate on `shoal` (Y, V), smithed iron on `silver` (I),
brass on `gold` (X), red wool on `cloth` (W), linen sheet (E) and cream pillow (C), walnut (N),
moss on `leaf` (L). Direct colours: runes and soot, brass rivets (r), pale glowing caps
(q, p, z), forge fire (& ^ * % $ @).

    python3 art-source/furniture/dwarf/hand_fd.py [--review] [--force]

Frozen since the FDb shape pass: the PNGs are the source and the script refuses to overwrite
an existing PNG unless given `--force` (which redraws the seed over the hand pass).
`--review` renders `art-source/build/review/fdb-room.png` from the PNGs on disk.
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
from hand_fb import I, ramp, canvas, stamp, text, fit, ellipse, px  # noqa: E402

fb.FAM.clear()
fb.FAM.update({
    "S": (ramp("stone", 0, 4), 2),
    "U": (ramp("stone", 0, 4), 2),
    "Y": (ramp("shoal", 0, 4), 2),
    "V": (ramp("shoal", 0, 4), 2),
    "I": (ramp("silver", 0, 4), 1),
    "X": (ramp("gold", 0, 4), 2),
    "W": (ramp("cloth", 0, 4), 2),
    "E": (ramp("linen", 1, 4), 2),
    "C": (ramp("cream", 1, 4), 2),
    "N": (ramp("soil", 1, 4), 2),
    "L": (ramp("leaf", 1, 6), 3),
})
fb.KEY.update({"r": ("gold", 3), "q": ("glass", 3), "p": ("glass", 2), "z": ("sage", 4)})
fb.SHINE = set("IX")
shade = fb.shade
FLAME = fb.FLAME

RUNES = [
    ["~..", "~~.", "~.~", "~~.", "~.."],
    ["~.~", "~.~", ".~.", "~.~", "~.~"],
    [".~~", "~..", ".~.", "..~", "~~."],
    ["~~~", ".~.", ".~.", "~~~", "~.."],
]


def rune(g, x, y, k):
    for dy, r in enumerate(RUNES[k % 4]):
        for dx, c in enumerate(r):
            if c == "~":
                g[y + dy][x + dx] = "~"


def box(g, x0, y0, x1, y1, ch, o="O"):
    for y in range(max(0, y0), min(len(g) - 1, y1) + 1):
        for x in range(max(0, x0), min(len(g[0]) - 1, x1) + 1):
            g[y][x] = o if (y in (y0, y1) or x in (x0, x1)) else ch


def fill(g, x0, y0, x1, y1, ch):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            g[y][x] = ch


def blocks(g, x0, y0, x1, y1, bw=6, bh=3):
    for y in range(y0, y1 + 1):
        c = (y - y0) // bh
        off = bw // 2 if c % 2 else 0
        for x in range(x0, x1 + 1):
            g[y][x] = ("SY" if c % 2 == 0 else "UV")[((x - x0 + off) // bw) % 2]


def slab(g, x0, y0, x1, y1, bw=6, bh=3):
    """Dressed stone: cut blocks with a one pixel outline round the whole."""
    blocks(g, x0 + 1, y0 + 1, x1 - 1, y1 - 1, bw, bh)
    for x in range(x0, x1 + 1):
        g[y0][x] = g[y1][x] = "O"
    for y in range(y0, y1 + 1):
        g[y][x0] = g[y][x1] = "O"


def fire(g, x0, y0, x1, y1, seed=0.0):
    w, hgt = x1 - x0 + 1, y1 - y0 + 1
    for xi in range(w):
        mid = 1 - abs(xi - (w - 1) / 2) / (w / 2) * 0.6
        top = y1 - int(hgt * (0.3 + 0.7 * (0.5 + 0.5 * math.sin(xi * 1.3 + seed)) * mid))
        for y in range(top, y1 + 1):
            d = min(y - top, xi, w - 1 - xi, y1 - y + 2)
            g[y][x0 + xi] = "&" if d <= 0 else "^" if d == 1 else "*" if d <= 3 else "%"


# ---------------------------------------------------------------- stone chair, 16x32
def chair(turn):
    g = canvas(16, 32)
    if turn == 0:      # front: a squat back slab with a rune, a wide seat block, iron legs
        slab(g, 2, 8, 13, 21, 5, 3)
        rune(g, 6, 11, 0)
        g[10][3] = g[10][12] = "r"
        slab(g, 1, 24, 14, 28, 7, 3)
        box(g, 1, 20, 14, 24, "U")
    elif turn == 1:    # facing left: the back slab on the right
        slab(g, 1, 24, 14, 28, 7, 3)
        box(g, 1, 20, 14, 24, "U")
        slab(g, 10, 8, 14, 24, 5, 3)
        g[10][12] = "r"
    else:              # facing up: the back of the slab
        box(g, 1, 20, 14, 24, "U")
        slab(g, 2, 8, 13, 28, 5, 3)
        rune(g, 6, 12, 1)
        g[10][3] = g[10][12] = "r"
    for x0 in (2, 10):
        box(g, x0, 28, x0 + 3, 31, "I")
        g[29][x0 + 1] = "r"
    return text(g)


# ---------------------------------------------------------------- slab table, 32x48
def table(turn):
    g = canvas(32, 48)
    for x0 in (3, 22):
        slab(g, x0, 40, x0 + 6, 47, 6, 3)
    slab(g, 0, 36, 31, 42, 8, 3)
    if turn == 0:
        box(g, 0, 12, 31, 36, "S")
        for x in range(3, 29):
            g[14][x] = g[34][x] = "s"
        for y in range(14, 35):
            g[y][3] = g[y][28] = "s"
        for k, x in enumerate((8, 14, 20)):
            rune(g, x, 21, k)
        for x, y in ((4, 15), (27, 15), (4, 33), (27, 33)):
            g[y][x] = "r"
    else:
        box(g, 0, 12, 10, 36, "S")
        box(g, 10, 12, 21, 36, "Y")
        box(g, 21, 12, 31, 36, "S")
        for y in (17, 27):
            box(g, 0, y, 31, y + 3, "I")
            for x in (4, 15, 26):
                g[y + 1][x] = "r"
        rune(g, 14, 31, 3)
    return text(g)


# ---------------------------------------------------------------- stone-frame bed, 32x48
def bed(turn):
    g = canvas(32, 48)
    if turn == 0:      # head at the back (top), the low foot slab at the front
        slab(g, 0, 12, 5, 46, 4, 3)
        slab(g, 26, 12, 31, 46, 4, 3)
        box(g, 5, 13, 26, 40, "E")
        box(g, 7, 17, 14, 25, "C")
        box(g, 17, 17, 24, 25, "C")
        box(g, 5, 27, 26, 41, "W")
        fill(g, 6, 29, 25, 29, "X")
        fill(g, 6, 38, 25, 38, "X")
        for x in range(8, 25, 4):
            g[33][x] = g[34][x + 1] = "w"
        slab(g, 1, 4, 30, 16, 8, 3)
        rune(g, 14, 7, 2)
        g[5][3] = g[5][28] = "r"
        slab(g, 0, 39, 31, 47, 8, 3)
        rune(g, 14, 41, 1)
        g[41][3] = g[41][28] = "r"
    else:              # head at the left, the front rail along the bottom
        box(g, 8, 14, 31, 38, "E")
        box(g, 10, 19, 17, 33, "C")
        box(g, 18, 16, 27, 38, "W")
        for y in range(19, 36, 4):
            fill(g, 19, y, 26, y, "X")
        slab(g, 8, 8, 31, 17, 8, 3)
        slab(g, 26, 12, 31, 44, 6, 3)
        slab(g, 8, 36, 31, 47, 8, 3)
        rune(g, 18, 40, 3)
        slab(g, 0, 4, 9, 44, 5, 3)
        rune(g, 3, 20, 2)
        g[6][2] = g[6][7] = "r"
    return text(g)


# ---------------------------------------------------------------- forge-pattern rug
def rug(w, h):
    g = canvas(w, h)
    cx, cy = (w - 1) / 2, (h - 1) / 2
    for y in range(h):
        for x in range(w):
            d = min(x, y, w - 1 - x, h - 1 - y)
            if d == 0:
                g[y][x] = "O"
            elif d <= 2:
                g[y][x] = "W"
            elif d == 3:
                g[y][x] = "X"
            else:
                m = abs(x - cx) + abs(y - cy) * 1.7
                if m <= 2.5:
                    g[y][x] = "X"
                elif m <= 5.5:
                    g[y][x] = "W"
                elif m <= 6.5:
                    g[y][x] = "X"
                else:
                    g[y][x] = "y" if (x + y) % 8 == 0 or (x - y) % 8 == 0 else "Y"
    return text(g)


# ---------------------------------------------------------------- forge lamp, 16x32
def forge_lamp(lit):
    g = canvas(16, 32)
    box(g, 7, 2, 8, 4, "X")                 # finial
    box(g, 5, 4, 10, 8, "I")                # roof cap
    box(g, 3, 8, 12, 11, "X")               # brass rim
    box(g, 4, 11, 11, 21, "I")              # iron lantern body
    box(g, 3, 20, 12, 24, "X")
    slab(g, 5, 24, 10, 28, 6, 3)            # stone pillar
    slab(g, 2, 28, 13, 31, 6, 2)            # plinth
    for x, y in ((5, 12), (10, 12), (5, 19), (10, 19)):
        g[y][x] = "r"
    if lit:
        fill(g, 7, 13, 8, 18, "*")
        for y in range(13, 19):
            g[y][6] = g[y][9] = "&"
        g[13][7] = g[13][8] = "^"
        g[18][7] = g[18][8] = "%"
        g[12][7] = g[12][8] = "^"
        g[19][7] = g[19][8] = "^"
    else:
        fill(g, 7, 13, 8, 18, "#")
    return text(g)


def wall_lamp(lit):
    g = canvas(16, 32)
    box(g, 5, 2, 10, 16, "I")                # backplate
    for x, y in ((6, 3), (9, 3), (6, 15), (9, 15)):
        g[y][x] = "r"
    box(g, 7, 16, 8, 21, "I")                # bracket
    box(g, 5, 21, 10, 23, "I")
    box(g, 3, 11, 12, 16, "X")               # brass dish
    if lit:
        fire(g, 5, 4, 10, 11, 1.0)
        fill(g, 4, 12, 11, 12, "*")
        fill(g, 4, 13, 11, 13, "%")
    else:
        fill(g, 4, 12, 11, 13, "#")
        g[12][6] = g[12][9] = "~"
    return text(g)


def slit_window():
    g = canvas(16, 32)
    slab(g, 1, 2, 14, 23, 5, 3)
    box(g, 4, 4, 11, 21, "I")
    for y in range(6, 20):
        for x in (7, 8):
            g[y][x] = "?" if y < 11 else "+"
    fill(g, 6, 12, 9, 12, "I")
    fill(g, 6, 13, 9, 13, "r")
    for x, y in ((5, 5), (10, 5), (5, 20), (10, 20)):
        g[y][x] = "r"
    return text(g)


def rune_plate():
    g = canvas(16, 32)
    for x in (4, 11):                        # hanging chains
        fill(g, x, 0, x, 3, "I")
    box(g, 1, 3, 14, 20, "I")
    box(g, 3, 5, 12, 18, "X")
    for k, (x, y) in enumerate(((4, 7), (9, 7), (6, 13))):
        rune(g, x, y, k + 1)
    for x, y in ((2, 4), (13, 4), (2, 19), (13, 19)):
        g[y][x] = "r"
    return text(g)


def iron_shelf():
    g = canvas(32, 32)
    fill(g, 4, 5, 27, 30, "`")
    for x0 in (0, 28):
        box(g, x0, 4, x0 + 3, 31, "I")
        for y in (8, 17, 26):
            g[y][x0 + 1] = "r"
    for y in (11, 21):
        box(g, 3, y, 28, y + 3, "Y")
    box(g, 3, 29, 28, 31, "I")
    box(g, 5, 7, 12, 11, "X")                # ingots on the top board
    box(g, 7, 5, 11, 7, "X")
    box(g, 16, 7, 21, 11, "S")               # an ore lump
    box(g, 23, 8, 26, 11, "V")
    box(g, 6, 15, 10, 21, "N")               # tankards on the middle board
    box(g, 13, 15, 17, 21, "N")
    fill(g, 7, 17, 9, 17, "X")
    fill(g, 14, 17, 16, 17, "X")
    box(g, 20, 17, 26, 21, "S")
    box(g, 5, 25, 12, 29, "S")               # stones and a brass bowl on the bottom
    box(g, 17, 24, 26, 29, "X")
    return text(g)


def moss_plant():
    g = canvas(16, 32)
    ellipse(g, 7.5, 18.0, 6.3, 6.0, "L")
    for x, y in ((4, 14), (8, 13), (11, 15), (6, 17), (10, 18), (3, 18), (7, 20)):
        g[y][x] = "l"
    stamp(g, ["..OOOO..", ".OqqqqO.", "OqqqppqO", "OppppppO", ".OOzzOO.", "...OzO.."], 1, 6)
    stamp(g, [".OOOO.", "OqqpqO", ".OppO.", "..Oz.."], 9, 10)
    stamp(g, ["OOO", "OqO", "OzO"], 6, 4)
    slab(g, 2, 19, 13, 31, 6, 3)             # stone pot, the rim a wider slab
    box(g, 1, 19, 14, 22, "U")
    g[27][3] = "r"
    return text(g)


# ---------------------------------------------------------------- hearths, 32x48
def forge_hearth(lit):
    g = canvas(32, 48)
    slab(g, 10, 0, 21, 12, 6, 3)             # chimney
    box(g, 5, 10, 26, 15, "I")               # iron hood
    box(g, 3, 14, 28, 20, "I")
    for x in (6, 11, 16, 21, 25):
        g[17][x] = "r"
    fill(g, 4, 19, 27, 19, "X")
    slab(g, 0, 20, 31, 47, 8, 4)
    box(g, 7, 28, 24, 41, "#")
    if lit:
        fire(g, 8, 29, 23, 40, 0.4)
    else:
        fill(g, 8, 38, 23, 40, "~")
        for x in (10, 14, 19, 22):
            g[38][x] = "`"
    box(g, 5, 24, 26, 28, "I")               # lintel
    for x in (7, 15, 24):
        g[26][x] = "r"
    box(g, 26, 30, 29, 42, "I")              # a poker hung on the side
    g[32][27] = g[32][28] = "r"
    rune(g, 2, 31, 3)
    slab(g, 0, 42, 31, 47, 16, 3)
    return text(g)


def hearth_screen(lit):
    g = canvas(32, 48)
    slab(g, 5, 0, 26, 12, 7, 3)              # chimney breast
    box(g, 0, 10, 31, 15, "U")               # mantel
    slab(g, 1, 15, 30, 23, 8, 3)             # rune frieze
    for k, x in enumerate((4, 10, 16, 22, 26)):
        rune(g, x, 17, k)
    slab(g, 0, 23, 31, 47, 8, 4)
    box(g, 6, 27, 25, 43, "#")
    if lit:
        fire(g, 7, 28, 24, 42, 2.0)
    else:
        fill(g, 7, 40, 24, 42, "~")
        for x in (9, 13, 18, 22):
            g[40][x] = "`"
    for x in range(9, 24, 3):                # the smithed iron screen
        fill(g, x, 28, x, 42, "I")
    fill(g, 7, 28, 24, 29, "I")
    fill(g, 7, 35, 24, 35, "I")
    for x in range(9, 24, 3):
        g[35][x] = "r"
    slab(g, 0, 43, 31, 47, 16, 2)
    return text(g)


# ---------------------------------------------------------------- write
def pieces():
    out = {}
    for t in range(3):
        out[f"stone-chair-{t}"] = shade(chair(t))
    for t in range(2):
        out[f"slab-table-{t}"] = shade(table(t))
        out[f"stone-bed-{t}"] = shade(bed(t))
    out["forged-rug-0"] = shade(rug(48, 32))
    out["forged-rug-1"] = np.ascontiguousarray(np.rot90(shade(rug(48, 32)), -1))
    for n, f in (("forge-lamp", forge_lamp), ("dwarf-wall-lamp", wall_lamp),
                 ("forge-hearth", forge_hearth), ("stone-hearth-screen", hearth_screen)):
        out[f"{n}-0"] = shade(f(False))
        out[f"{n}-0-lit"] = shade(f(True))
    out["slit-window-0"] = shade(slit_window())
    out["rune-painting-0"] = shade(rune_plate())
    out["iron-shelf-0"] = shade(iron_shelf())
    out["cave-moss-plant-0"] = shade(moss_plant())
    return out


REVIEW = os.path.join(ROOT, "art-source", "build", "review", "fdb-room.png")
LIGHTS = (  # (lit picture, its x, its top, glow centre in the room, radius)
    ("forge-hearth-0-lit", 8, 0, (24, 36), 64),
    ("stone-hearth-screen-0-lit", 48, 0, (64, 36), 64),
    ("forge-lamp-0-lit", 150, 32, (158, 44), 56),
    ("dwarf-wall-lamp-0-lit", 112, 0, (120, 8), 34),
)


def room(built, lit):
    import review_shadow as rs
    pal = px.variant_palette("home")
    rgba = {n: Image.fromarray(px.to_rgba(a, pal), "RGBA") for n, a in built.items()}

    def col(r, s):
        return tuple(pal[I(r, s)])
    W, H = 14 * 16, 8 * 16
    out = Image.new("RGBA", (W, H))
    rng = np.random.default_rng(7)
    for y in range(H):
        for x in range(W):
            if y < 30:
                blk = (y // 8 + (x + (y // 8 % 2) * 8) // 16)
                seam = y % 8 == 7 or (x + (y // 8 % 2) * 8) % 16 == 15
                c = col("stone", 1) if seam else col("stone", 2 if rng.random() > 0.15 else 1)
                if blk % 3 == 0 and not seam:
                    c = col("shoal", 1)
            elif y < 32:
                c = col("stone", 0)
            else:
                fy, fx = y - 32, x
                seam = fy % 16 == 15 or fx % 16 == 15
                c = col("shoal", 1) if seam else col("shoal", 2)
                if not seam and (fx + fy) % 11 == 0:
                    c = col("shoal", 3)
            out.putpixel((x, y), (*c, 255))
    sfx = "-lit" if lit else ""

    def pic(n):
        return rgba.get(n + sfx, rgba[n])
    for n, x, y in (("forged-rug-0", 152, 88), ("forged-rug-1", 56, 72)):
        out.alpha_composite(rgba[n], (x, y))
    for n, c in (("slit-window-0", 3), ("rune-painting-0", 6), ("dwarf-wall-lamp-0", 7),
                 ("slit-window-0", 9), ("rune-painting-0", 12)):
        out.alpha_composite(pic(n), (c * 16, 0))
    human = fb.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-short-front"])
    brim = fb.person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt",
                                    "boots", "hair-curls-short-front"])
    flip = rgba["stone-chair-1"].transpose(Image.FLIP_LEFT_RIGHT)
    stand = [("forge-hearth-0", 8, 48), ("stone-hearth-screen-0", 48, 48),
             ("iron-shelf-0", 88, 48), ("cave-moss-plant-0", 128, 48), ("forge-lamp-0", 150, 64),
             ("stone-bed-0", 180, 80), ("slab-table-0", 80, 112), ("stone-chair-0", 94, 90),
             (flip, 60, 108), ("stone-chair-1", 114, 108), ("stone-chair-2", 98, 124),
             (human, 150, 124), (brim, 180, 124)]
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
    keep = {I(*fb.KEY[c]) for c in FLAME}
    for n, x, top, _c, _r in LIGHTS:
        m = np.isin(built[n], list(keep))
        hh, ww = m.shape
        flame[top:top + hh, x:x + ww] |= m[:max(0, min(hh, H - top)), :max(0, min(ww, W - x))]
    a[..., :3] *= np.array([0.30, 0.30, 0.45])
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    for _n, _x, _t, (cx, cy), r in LIGHTS:
        gl = np.clip(1 - np.hypot(xx - cx, (yy - cy) * 1.3) / r, 0, 1) ** 1.5
        a[..., :3] += gl[..., None] * np.array([200, 100, 50]) * 0.9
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
        sw = sum(i.width * 3 + 8 for i in part) + 8
        s = Image.new("RGBA", (sw, 3 * 48 + 16), (214, 200, 172, 255))
        x = 8
        for i in part:
            s.alpha_composite(big(i, 3), (x, s.height - 8 - i.height * 3))
            x += i.width * 3 + 8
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


NAMES = ("stone-chair-0", "stone-chair-1", "stone-chair-2", "slab-table-0", "stone-bed-0",
         "slab-table-1", "stone-bed-1", "forged-rug-0", "forged-rug-1", "forge-lamp-0",
         "forge-lamp-0-lit", "dwarf-wall-lamp-0", "dwarf-wall-lamp-0-lit", "forge-hearth-0",
         "forge-hearth-0-lit", "stone-hearth-screen-0", "stone-hearth-screen-0-lit",
         "slit-window-0", "rune-painting-0", "iron-shelf-0", "cave-moss-plant-0")


def main():
    paths = {n: os.path.join(HERE, n + ".png") for n in NAMES}
    frozen = [n for n, p in paths.items() if os.path.exists(p)]
    if frozen and "--force" not in sys.argv:
        print("frozen: the PNGs are the source since the FDb shape pass; not overwriting",
              len(frozen), "pictures (--force redraws the seed)")
    else:
        built = pieces()
        for n, a in built.items():
            px.write_indexed(a, paths[n])
        print("wrote", len(built))
    if "--review" in sys.argv:
        review({n: px.read_indexed(p) for n, p in paths.items()})
        print("review", REVIEW)


if __name__ == "__main__":
    main()
