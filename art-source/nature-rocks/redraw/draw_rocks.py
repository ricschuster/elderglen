"""IR14a: the 11 mine rock nodes of `art/nature/nature-rocks.png` redrawn by the icon drawing rules
(note 115), as world objects on a dark cave floor: a solid lump seen a little from above (a lit top
face and a front face), lit from the top left in four bands of the farm's `stone` ramp, outlined in
the ramp's darkest step, sitting on the bottom of the cell. Each ore node is the shared body plus
its ore set into the faces as two to four nuggets, veins or crystals, lit like the body.

Three body variants (`ROUND`, `WIDE`, `TALL`, hand maps since the shape pass IR14a2: asymmetric
lumps with a big lit top left face, a notch or ledge, the shadow mass at the bottom right) so a mine
floor does not look stamped; each node keeps one. Hard rock (`shoal`, a cool blue grey block), the
geode (a bumpy `timber` crust with a jagged crack) and quartz (three thick `glass` points) have
their own shapes. Built on the IR5 shape kit helpers through the misc redraw (`I`, `px`).

FROZEN since the shape pass (IR14a2, 2026-12-08): the 11 PNGs (`art-source/nature-rocks/<key>.png`)
and their cells in `nature-rocks.png` are the source, edited with px; --write refuses. The script
stays as the record of how they were built. Before the freeze, --write wrote
art-source/nature-rocks/<key>.png and pasted the 11 cells into art/nature/nature-rocks.png in place
(other cells and nature-rocks.json unchanged).

    python3 art-source/nature-rocks/redraw/draw_rocks.py [--write]
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "icons-misc", "redraw"))
from draw_misc import I, px  # noqa: E402

SHEET = os.path.join(ROOT, "art", "nature", "nature-rocks.png")
SHEET_JSON = os.path.join(ROOT, "art", "nature", "nature-rocks.json")
FROZEN = True  # since the shape pass (IR14a2): the PNGs are the source


# ---- helpers ----

def edge_of(m):
    """Pixels of mask m with a 4-neighbour outside m (the outline ring)."""
    e = np.zeros_like(m)
    for y in range(16):
        for x in range(16):
            if m[y, x]:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if not (0 <= xx < 16 and 0 <= yy < 16) or not m[yy, xx]:
                        e[y, x] = True
                        break
    return e


def ore(a, pts, ramp, steps=(0, 1, 2, 3, 4), rim=True, shine=True):
    """Set a lit nugget or vein (a pixel set) into a face: light on its top row, mid inside, shadow
    on its bottom right, one shine on its top left pixel, and its own darkest step on the rock just
    below and right of it (the socket)."""
    o, d, m_, li, sh = steps
    s = set(pts)
    for x, y in s:
        st = m_
        if (x, y - 1) not in s:
            st = li
        if (x + 1, y) not in s and (x, y + 1) not in s:
            st = d
        a[y, x] = I(ramp, st)
    if shine:
        x, y = min(s, key=lambda p: (p[0] + p[1], p[1]))
        a[y, x] = I(ramp, sh)
    if rim:
        for x, y in s:
            for q in ((x + 1, y), (x, y + 1), (x + 1, y + 1)):
                if q not in s and a[q[1], q[0]] != 0 and a[q[1], q[0]] not in RIM_SKIP:
                    a[q[1], q[0]] = I(ramp, o)
    return a


def blob(x, y, w=2, h=2):
    return [(x + i, y + j) for i in range(w) for j in range(h)]


def crystal(a, x0, y_base, w, h, ramp, steps):
    """A pointed crystal: columns x0..x0+w-1 rising to a point, the left half lit, the right half in
    shadow, a shine down its lit ridge, outlined in its own darkest step."""
    o, d, m_, li, sh = steps
    mid = (w - 1) / 2
    m = np.zeros((16, 16), bool)
    for i in range(w):
        top = y_base - h + 1 + round(abs(i - mid) * 1.6)
        for y in range(max(top, 0), y_base + 1):
            m[y, x0 + i] = True
    e = edge_of(m)
    for y in range(16):
        for x in range(16):
            if m[y, x]:
                i = x - x0
                if e[y, x]:
                    a[y, x] = I(ramp, o)
                elif i < mid - 0.6:
                    a[y, x] = I(ramp, li)
                elif i <= mid + 0.1:
                    a[y, x] = I(ramp, sh)
                else:
                    a[y, x] = I(ramp, d if i > mid + 1 else m_)
    return a


def put(a, pts, c):
    for x, y in pts:
        a[y, x] = I(*c)
    return a


def sparkle(a, x, y, c=("silver", 5)):
    put(a, [(x, y)], c)
    return a


RIM_SKIP = set()

# ---- the bodies (IR14a2: hand maps) ----
# Keys: o outline, d shadow, m mid, l light, L top light, w glint. `KEYS` maps them to a ramp's
# steps; a darker body passes another key map. Each body is an asymmetric lump: a big lit top left
# face, a crease or notch between two shoulders, front faces falling to the shadow at the bottom
# right, a flat contact row.

STONE = {"o": ("stone", 0), "d": ("stone", 1), "m": ("stone", 2), "l": ("stone", 3),
         "L": ("stone", 4), "w": ("cream", 4)}
DIM = {"o": ("stone", 0), "d": ("stone", 1), "m": ("stone", 1), "l": ("stone", 2),
       "L": ("stone", 3), "w": ("stone", 4)}

# a round lump: a high left shoulder, a notch, a lower right shoulder (stone, gold, coal)
ROUND = [
    "................",
    "................",
    "................",
    "....oooooo......",
    "...oLLLLLLoo....",
    "..oLwLLLLLlmoo..",
    "..owLLLLLLlmLlo.",
    ".oLLLLLLLllmllo.",
    ".oLLLLLLllmmlllo",
    ".olLLLLlllmmllmo",
    ".ollLLlllmmlmmmo",
    ".olllllmmmdmmmdo",
    ".ommlllmmmddmmdo",
    ".ommmmmmmdddmddo",
    "..oddmmmddddddo.",
    "...ooooooooooo..",
]
# a wide lump: a high main mass right of centre and a low lump on the left (copper, Hearthsilver,
# gem)
WIDE = [
    "................",
    "................",
    "................",
    "................",
    "........ooooo...",
    "......ooLLLLLo..",
    ".....oLwLLLLLlo.",
    "...ooLwLLLLLlllo",
    "..oLLmLLLLLllllo",
    ".oLwlmlLLLlllmmo",
    ".oLlllmlllllmmmo",
    ".olllmmmllmmmmdo",
    ".ommmmmmmmmmmddo",
    ".ommmmdmmmmmdddo",
    ".odmmmddmmmddddo",
    "..ooooooooooooo.",
]
# a tall lump leaning left, with a ledge on its right side (iron, diamond)
TALL = [
    "................",
    "................",
    ".....oooo.......",
    "....oLLLLoo.....",
    "...oLwLLLLlo....",
    "...owLLLLLlmo...",
    "..oLLLLLLllmo...",
    "..oLLLLLlllmoo..",
    "..oLLLLlllmmLlo.",
    ".olLLLllllmlllo.",
    ".ollLllllmmllmo.",
    ".olllllmmmmlmmo.",
    ".ommllmmmmdmmdo.",
    ".ommmmmmmddmddo.",
    "..oddmmmdddddo..",
    "...ooooooooooo..",
]


def draw_map(rows, keys, a=None):
    a = np.zeros((16, 16), np.uint8) if a is None else a
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in keys:
                a[y, x] = I(*keys[ch])
    return a


def body(rows, keys=STONE):
    """Draw a body map; the outline drops to the light step on the top left edge, where the lit
    face meets the floor."""
    a = draw_map(rows, keys)
    for y in range(1, 15):
        for x in range(1, 15):
            if rows[y][x] == "o" and rows[y + 1][x + 1] in "Lw" and (
                    rows[y - 1][x] == "." or rows[y][x - 1] == "."):
                a[y, x] = I(*keys["l"])
    return a


def crack(a, pts, c=("stone", 0)):
    for x, y in pts:
        a[y, x] = I(*c)
    return a


def chunk(a, pts, glint=True):
    """A glossy black coal chunk: near black, a cool lit top edge, a bright glint on its top left."""
    s = set(pts)
    for x, y in s:
        a[y, x] = I("stone", 0)
        if (x, y - 1) not in s:
            a[y, x] = I("silver", 1)
    if glint:
        x, y = min(s, key=lambda p: (p[0] + p[1], p[1]))
        a[y, x] = I("linen", 4)
        a[y, x + 1] = I("silver", 4)
    return a


def blotch(a, pts, front=False):
    """A rusty iron blotch: red brown, a lit top edge, one warm light pixel, a dark socket."""
    s = set(pts)
    for x, y in s:
        st = 2 if front else 3
        if (x, y - 1) not in s:
            st += 1
        if (x + 1, y) not in s and (x, y + 1) not in s:
            st = 1
        a[y, x] = I("hair", st)
    x, y = min(s, key=lambda p: (p[0] + p[1], p[1]))
    a[y, x] = I("hair", 5)
    for x, y in s:
        for q in ((x + 1, y + 1), (x, y + 1)):
            if q not in s and a[q[1], q[0]] not in (0, I("stone", 0)):
                a[q[1], q[0]] = I("hair", 0)
    return a


# ---- the 11 nodes ----

def rock_stone():
    """The plain body: a round lump, one hairline crack and a chip on its front."""
    a = body(ROUND)
    crack(a, [(6, 6), (7, 7), (7, 8)], ("stone", 2))
    crack(a, [(4, 12), (5, 13)], ("stone", 1))
    return a


def rock_copper():
    """The wide body with three orange copper nuggets and a green verdigris bloom on one."""
    a = body(WIDE)
    ore(a, blob(8, 7, 3, 2) + [(9, 6)], "amber")
    ore(a, blob(2, 10, 2, 2), "amber")
    ore(a, blob(9, 11, 3, 2), "amber", (0, 1, 2, 3, 3))
    put(a, [(12, 9), (13, 9)], ("sage", 3))
    put(a, [(13, 10)], ("sage", 2))
    return a


def rock_iron():
    """The tall body with three rusty red brown iron blotches set in its faces."""
    a = body(TALL)
    blotch(a, [(5, 5), (6, 5), (7, 5), (5, 6), (6, 6), (6, 7)])
    blotch(a, [(9, 9), (10, 9), (8, 10), (9, 10), (10, 10)], front=True)
    blotch(a, [(3, 11), (4, 11), (4, 12), (5, 12)], front=True)
    return a


def rock_gold():
    """The round body with three bright gold nuggets, the top one glinting."""
    a = body(ROUND)
    ore(a, blob(4, 6, 3, 2), "gold")
    ore(a, blob(11, 8, 2, 2), "gold")
    ore(a, blob(6, 11, 2, 2) + [(8, 12)], "gold", (0, 1, 2, 3, 3))
    put(a, [(4, 5)], ("cream", 4))
    return a


def fleck(a, x, y):
    """A Hearthsilver crystal fleck: a small lit diamond of azure."""
    put(a, [(x, y - 1), (x - 1, y)], ("azure", 4))
    put(a, [(x, y), (x + 1, y - 1)], ("azure", 3))
    put(a, [(x + 1, y), (x, y + 1)], ("azure", 2))
    put(a, [(x + 2, y), (x + 1, y + 1)], ("azure", 1))
    put(a, [(x + 1, y + 2), (x + 2, y + 1)], ("azure", 0))
    return a


def rock_hearthsilver():
    """The wide body with three blue Hearthsilver crystal flecks."""
    a = body(WIDE)
    fleck(a, 8, 7)
    fleck(a, 3, 10)
    fleck(a, 10, 11)
    return a


def rock_coal():
    """The round body with big glossy black coal chunks, each with a bright glint."""
    a = body(ROUND)
    chunk(a, [(5, 6), (6, 6), (4, 7), (5, 7), (6, 7), (7, 7), (3, 8), (4, 8), (5, 8), (6, 8), (4, 9)])
    chunk(a, [(11, 9), (12, 9), (10, 10), (11, 10), (12, 10), (13, 10), (11, 11), (12, 11)])
    chunk(a, [(4, 12), (5, 12), (6, 12), (5, 13)])
    return a


def rock_diamond():
    """A dim tall body with one big white diamond set in its face and a bright cross glint."""
    a = body(TALL, DIM)
    gem = [(6, 6), (7, 6), (5, 7), (6, 7), (7, 7), (8, 7), (4, 8), (5, 8), (6, 8), (7, 8), (8, 8),
           (9, 8), (5, 9), (6, 9), (7, 9), (8, 9), (6, 10), (7, 10)]
    put(a, gem, ("glass", 3))
    put(a, [(6, 6), (5, 7), (6, 7), (4, 8), (5, 8)], ("linen", 4))
    put(a, [(7, 6), (8, 7), (9, 8)], ("glass", 2))
    put(a, [(8, 9), (7, 10)], ("glass", 1))
    put(a, [(9, 9), (8, 10), (7, 11), (6, 11)], ("glass", 0))
    put(a, [(10, 3), (9, 4), (10, 4), (11, 4), (10, 5)], ("linen", 4))
    put(a, [(10, 4)], ("azure", 4))
    sparkle(a, 11, 12, ("azure", 4))
    return a


def rock_gem():
    """The wide body with a red gem crystal point breaking out of its top right."""
    a = body(WIDE)
    crystal(a, 9, 9, 5, 9, "cloth", (0, 1, 2, 4, 5))
    ore(a, blob(3, 11, 2, 2), "cloth", (0, 1, 2, 4, 5))
    return a


GEODE = [
    "................",
    "................",
    "................",
    "......oo.ooo....",
    "....ooLLoLLLoo..",
    "...oLwLLLLLLlo..",
    "..oLwLLLLLLLllo.",
    ".oLLLLLLLLLllllo",
    ".olLLLLLLllllmmo",
    ".olllllllllllmmo",
    "oollllllllllmmdo",
    ".ommlllllllmmmdo",
    ".ommmmmmmmmmmddo",
    ".ommmmmmmmmddddo",
    "..odmmmmddddddo.",
    "...oooooooooooo.",
]
TIMBER = {"o": ("timber", 0), "d": ("timber", 1), "m": ("timber", 2), "l": ("timber", 3),
          "L": ("timber", 4), "w": ("cream", 4)}


def rock_geode():
    """A round, bumpy brown grey crust split by a jagged crack; purple crystal glints inside it."""
    a = draw_map(GEODE, TIMBER)
    # the crack: per column the top and bottom row of the opening (top == bottom: a hairline)
    gap = {2: (9, 9), 3: (10, 10), 4: (9, 10), 5: (9, 11), 6: (10, 11), 7: (9, 11), 8: (8, 10),
           9: (9, 10), 10: (9, 11), 11: (10, 11), 12: (9, 10), 13: (10, 10), 14: (11, 11)}
    for x, (t, b) in gap.items():
        if t == b or x in (4, 12):
            a[t:b + 1, x] = I("timber", 0)
            continue
        a[t, x] = I("timber", 0)
        a[t + 1:b + 1, x] = I("root", 2)
        if a[b + 1, x] != I("timber", 0):
            a[b + 1, x] = I("timber", 4)
    put(a, [(5, 10), (7, 10), (10, 10)], ("root", 4))
    put(a, [(9, 10), (6, 11)], ("root", 3))
    put(a, [(7, 10)], ("root", 5))
    put(a, [(10, 10)], ("linen", 4))
    return a


SHOAL = {"o": ("silver", 0), "d": ("shoal", 0), "m": ("shoal", 1), "l": ("shoal", 2),
         "L": ("shoal", 3), "w": ("shoal", 4)}
HARD = [
    "................",
    "................",
    "..ooooooo.......",
    ".owwLLLLLoo.....",
    ".owLLLLLLLLooo..",
    "oLLLLLLLLLlmmmo.",
    "olLLLLLLLllmmmdo",
    "ollllllllllmmmdo",
    "olllllllllmmmmdo",
    "olllllllllmmmddo",
    "ommlllllllmmmddo",
    "ommmlllllmmmmddo",
    "ommmmmlllmmmdddo",
    "ommmmmmmmmmddddo",
    "odmmmmmmmmdddddo",
    ".ooooooooooooooo",
]


def rock_hard():
    """A bigger, darker, blocky rock in a cool blue grey: a lit top face, a dark right face with a
    broken top corner, split by jagged cracks with a lit lip (it takes more hits)."""
    a = draw_map(HARD, SHOAL)
    main = [(7, 3), (7, 4), (6, 5), (7, 6), (7, 7), (6, 8), (5, 9), (6, 10), (6, 11), (5, 12), (5, 13)]
    crack(a, [(x - 1, y) for x, y in main], ("shoal", 4))
    crack(a, main, ("silver", 0))
    crack(a, [(12, 5), (12, 6), (11, 7)], ("silver", 0))
    crack(a, [(11, 5), (11, 6), (10, 7)], ("shoal", 3))
    return a


def point(a, tip, base, half, ramp="glass", steps=(0, 1, 2, 3), glint=("linen", 4)):
    """A thick crystal point from `tip` (x, y) down to `base` (x, y), `half` px either side of its
    centre line at the base; the left half lit, the right half in shadow, a glint near the tip,
    outlined in its ramp's darkest step. Drawn over `a` (later points cover earlier ones)."""
    o, d, m_, li = steps
    (tx, ty), (bx, by) = tip, base
    m = np.zeros((16, 16), bool)
    cen = {}
    for y in range(ty, by + 1):
        t = (y - ty) / max(by - ty, 1)
        c = tx + (bx - tx) * t
        w = 0.5 + (half + 0.5) * min(1.0, t * 3)
        cen[y] = c
        for x in range(16):
            if abs(x + 0.5 - (c + 0.5)) <= w:
                m[y, x] = True
    e = edge_of(m)
    for y in range(16):
        for x in range(16):
            if m[y, x]:
                if e[y, x]:
                    a[y, x] = I(ramp, o)
                elif x <= cen[y]:
                    a[y, x] = I(ramp, li)
                else:
                    a[y, x] = I(ramp, m_ if x <= cen[y] + 1 else d)
    for y in range(ty, by + 1):
        if not e[y, round(cen[y])]:
            a[y, round(cen[y])] = I(*glint)
            break
    return a


def rock_quartz():
    """A cluster of three pale clear quartz points, each two or more px thick, from a stone base."""
    a = np.zeros((16, 16), np.uint8)
    point(a, (2, 4), (5, 13), 2)
    point(a, (13, 5), (10, 13), 2)
    point(a, (8, 1), (8, 13), 2)
    draw_map(["................"] * 11 + [
        "..oooo....ooo...",
        ".oLLLLooooLllo..",
        ".olLLLLLlllmmdo.",
        ".ommmmmmmmmddddo",
        "..oooooooooooooo",
    ], STONE, a)
    return a


DRAW = {
    "rock-coal": rock_coal,
    "rock-copper": rock_copper,
    "rock-diamond": rock_diamond,
    "rock-gem": rock_gem,
    "rock-geode": rock_geode,
    "rock-gold": rock_gold,
    "rock-hard": rock_hard,
    "rock-hearthsilver": rock_hearthsilver,
    "rock-iron": rock_iron,
    "rock-quartz": rock_quartz,
    "rock-stone": rock_stone,
}


def build():
    return {n: np.asarray(f(), np.uint8) for n, f in DRAW.items()}


def paste(built):
    """Write the built cells into art/nature/nature-rocks.png in place on the `home` palette."""
    with open(SHEET_JSON) as f:
        names = json.load(f)["names"]
    pal = px.variant_palette("home")
    sheet = np.array(Image.open(SHEET).convert("RGBA"))
    cols = sheet.shape[1] // 16
    for n, a in built.items():
        k = names.index(n)
        x, y = (k % cols) * 16, (k // cols) * 16
        sheet[y:y + 16, x:x + 16] = px.to_rgba(a, pal)
    Image.fromarray(sheet, "RGBA").save(SHEET, optimize=False)


if __name__ == "__main__":
    if "--write" in sys.argv and FROZEN:
        sys.exit("FROZEN since the shape pass (IR14a2): the 11 PNGs and their cells in "
                 "nature-rocks.png are the source, edited with px; --write refuses")
    built = build()
    if "--write" in sys.argv:
        for n, a in built.items():
            px.write_indexed(a, os.path.join(OUT, n + ".png"))
        paste(built)
        print("wrote", len(built), "rocks; pasted into nature-rocks.png")
    else:
        print("built", len(built), "(no --write)")
