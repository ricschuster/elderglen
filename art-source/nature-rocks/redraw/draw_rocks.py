"""IR14a: the 11 mine rock nodes of `art/nature/nature-rocks.png` redrawn by the icon drawing rules
(note 115), as world objects on a dark cave floor: a solid lump seen a little from above (a lit top
face and a front face), lit from the top left in four bands of the farm's `stone` ramp, outlined in
the ramp's darkest step, sitting on the bottom of the cell. Each ore node is the shared body plus
its ore set into the faces as two to four nuggets, veins or crystals, lit like the body.

Three body variants (`BODIES`: a round lump, a wide lump, a tall lump with a small front lump) so a
mine floor does not look stamped; each node keeps one. Hard rock, the geode and quartz have their own
shapes. Built on the IR5 shape kit helpers through the misc redraw (`I`, `px`, `lines_on`).

--write writes art-source/nature-rocks/<key>.png and pastes the 11 cells into
art/nature/nature-rocks.png in place (other cells and nature-rocks.json unchanged).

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
FROZEN = False  # set True once the shape pass (IR14a2) has hand edited the PNGs


# ---- helpers ----

def inside(pts, x, y):
    """Point in polygon (pixel centre x + 0.5, y + 0.5)."""
    c, n = False, len(pts)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            c = not c
    return c


def mask_of(pts):
    return np.array([[inside(pts, x + 0.5, y + 0.5) for x in range(16)] for y in range(16)])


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


def lump(a, pts, lip, crease, ramp="stone", steps=(0, 1, 2, 3, 4)):
    """A rock lump seen a little from above. `pts` is the silhouette; above the line `lip`
    ((x0, y0), (x1, y1)) is the lit top face (light, a shine on its top left rim, mid where it rolls
    off on the right); below it the front face, mid left of `crease(y)` and shadow right of it, a
    shadow row on the ground. Outline in the ramp's darkest step. Drawn over `a`."""
    o, d, m_, li, sh = steps
    m = mask_of(pts)
    e = edge_of(m)
    xs = [p[0] for p in pts]
    cx = (min(xs) + max(xs)) / 2
    (lx0, ly0), (lx1, ly1) = lip
    for y in range(16):
        for x in range(16):
            if not m[y, x]:
                continue
            if e[y, x]:
                a[y, x] = I(ramp, o)
                continue
            ly = ly0 + (ly1 - ly0) * (x + 0.5 - lx0) / (lx1 - lx0)
            if y + 0.5 < ly:
                s = li
                up = not m[y - 1, x] or e[y - 1, x]
                left = not m[y, x - 1] or e[y, x - 1]
                if (up or left) and x < cx + 1:
                    s = sh
                right = not m[y, x + 1] or e[y, x + 1]
                if right or x > cx + (max(xs) - cx) * 0.55 and up:
                    s = m_
            else:
                s = m_ if x + 0.5 < crease(y) else d
                if not m[y + 1, x] or e[y + 1, x]:
                    s = d
            a[y, x] = I(ramp, s)
    return a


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


def band(p0, p1, t=2):
    """A vein: a line from p0 to p1, t pixels tall."""
    (x0, y0), (x1, y1) = p0, p1
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    out = []
    for i in range(n + 1):
        x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
        out += [(x, y + k) for k in range(t)]
    return list(dict.fromkeys(out))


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

# ---- the bodies ----

ROUND = dict(pts=[(2, 15.9), (1, 11), (1.6, 7.6), (4, 5.2), (8, 4.2), (12, 5), (14.6, 7.8), (15, 12),
                  (14, 15.9)],
             lip=((1, 10.2), (15, 9.2)), crease=lambda y: 10.5 - (y - 10) * 0.4)
WIDE = dict(pts=[(1.5, 15.9), (0.5, 12), (1.6, 8.4), (5, 6.2), (9.5, 5.6), (13.2, 6.6), (15.6, 9.6),
                 (15.6, 13.4), (14.5, 15.9)],
            lip=((0, 11.2), (16, 10.2)), crease=lambda y: 11.5 - (y - 11) * 0.5)
TALL = dict(pts=[(2.2, 15.9), (1, 12.6), (2, 8.4), (4.4, 5), (7.6, 3.4), (11, 3.8), (13.6, 6.4),
                 (14.8, 10.4), (14.4, 15.9)],
            lip=((1, 10), (15, 8.6)), crease=lambda y: 10 - (y - 9) * 0.35)


def body(b, ramp="stone", steps=(0, 1, 2, 3, 4)):
    a = np.zeros((16, 16), np.uint8)
    return lump(a, b["pts"], b["lip"], b["crease"], ramp, steps)


DARK = (0, 0, 1, 2, 3)  # a darker rock: the same ramp one step down, outline kept


def crack(a, pts, c=("stone", 0)):
    for x, y in pts:
        a[y, x] = I(*c)
    return a


# ---- the 11 nodes ----

def rock_stone():
    """The plain body: a round lump, one hairline crack and a chip on its top face."""
    a = body(ROUND)
    crack(a, [(9, 6), (9, 7), (10, 8)])
    put(a, [(10, 7)], ("stone", 4))
    crack(a, [(5, 12), (6, 13)], ("stone", 1))
    return a


def rock_copper():
    """The wide body with three orange copper nuggets and a green verdigris bloom on one."""
    a = body(WIDE)
    ore(a, blob(4, 8, 3, 2), "amber")
    ore(a, blob(10, 7, 2, 2), "amber")
    ore(a, blob(7, 12, 3, 2), "amber")
    put(a, [(12, 8)], ("sage", 3))
    put(a, [(3, 9), (3, 10)], ("sage", 2))
    put(a, [(3, 9)], ("sage", 3))
    return a


def rock_iron():
    """The tall body crossed by two rusty red brown streaks of iron, lit along their top edges."""
    a = body(TALL)
    ore(a, band((3, 8), (9, 6)), "hair", (0, 1, 2, 3, 4))
    ore(a, band((5, 12), (12, 10)), "hair", (0, 1, 2, 3, 4))
    put(a, [(11, 5)], ("hair", 3))
    return a


def rock_gold():
    """The round body with three bright gold nuggets, the top one glinting."""
    a = body(ROUND)
    ore(a, blob(4, 7, 3, 2), "gold")
    ore(a, blob(10, 8, 2, 2), "gold")
    ore(a, blob(6, 11, 2, 2) + [(8, 12)], "gold")
    put(a, [(4, 5), (3, 6), (5, 6)], ("cream", 4))
    put(a, [(4, 6)], ("gold", 4))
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
    fleck(a, 4, 8)
    fleck(a, 10, 7)
    fleck(a, 7, 11)
    return a


def rock_coal():
    """A darker round body with black glossy coal seams, a cold glint on each."""
    a = body(ROUND, steps=DARK)
    ore(a, band((3, 7), (8, 6)) + blob(9, 6, 2, 2), "sage", (0, 0, 0, 1, 3), rim=False)
    ore(a, band((4, 11), (11, 10)), "sage", (0, 0, 0, 1, 3), rim=False)
    put(a, [(4, 7), (6, 11)], ("silver", 4))
    return a


def rock_diamond():
    """A dark tall body with one white diamond set in its face, sparkling."""
    a = body(TALL, steps=DARK)
    gem = [(7, 7), (6, 8), (7, 8), (8, 8), (5, 9), (6, 9), (7, 9), (8, 9), (9, 9), (6, 10), (7, 10),
           (8, 10), (7, 11)]
    put(a, gem, ("glass", 3))
    put(a, [(6, 8), (5, 9), (6, 9), (7, 7), (7, 8)], ("silver", 5))
    put(a, [(8, 10), (9, 9), (7, 11)], ("glass", 2))
    put(a, [(7, 12), (8, 11), (9, 10), (10, 9)], ("glass", 0))
    sparkle(a, 4, 6)
    sparkle(a, 11, 12)
    sparkle(a, 11, 5, ("glass", 3))
    return a


def rock_gem():
    """The wide body with a red gem crystal point breaking out of its top right."""
    a = body(WIDE)
    crystal(a, 8, 9, 5, 8, "cloth", (0, 1, 2, 4, 5))
    ore(a, blob(4, 11, 2, 2), "cloth", (0, 1, 2, 4, 5))
    return a


def rock_geode():
    """A round, lumpy geode with a cracked crust; purple crystal shows in the crack."""
    a = np.zeros((16, 16), np.uint8)
    lump(a, [(3, 15.9), (1.4, 12.6), (1.6, 8.6), (4, 5.6), (8, 4.6), (12, 5.6), (14.4, 8.6),
             (14.6, 12.6), (13, 15.9)], ((1, 9.6), (15, 9.6)), lambda y: 9.5 - (y - 10) * 0.5)
    hole = [(x, y) for y in range(8, 13) for x in range(4, 12)
            if (x - 7.5) ** 2 / 12 + (y - 10.2) ** 2 / 4.2 <= 1]
    put(a, hole, ("root", 1))
    put(a, [(5, 10), (6, 9), (7, 9), (8, 10), (10, 9), (6, 11), (9, 11)], ("root", 3))
    put(a, [(6, 10), (7, 10), (10, 10), (9, 10)], ("root", 4))
    put(a, [(7, 10), (10, 10)], ("root", 5))
    rim = set()
    for x, y in hole:
        for q in ((x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1)):
            if q not in hole:
                rim.add(q)
    for x, y in rim:
        if a[y, x] != I("stone", 0):
            a[y, x] = I("stone", 0) if y >= 10 else I("stone", 1)
    put(a, [(4, 8), (5, 7), (11, 8)], ("stone", 4))
    crack(a, [(12, 7), (13, 6)])
    return a


def rock_hard():
    """A bigger, darker, blocky rock in a cool grey, split by two dark cracks (it takes more hits)."""
    a = np.zeros((16, 16), np.uint8)
    lump(a, [(0.6, 15.9), (0.4, 7), (2.6, 3.2), (11.4, 2.4), (15.5, 5), (15.6, 15.9)],
         ((0, 7.4), (16, 6.2)), lambda y: 10.5 - (y - 7) * 0.1, "wool", (0, 0, 1, 2, 3))
    crack(a, [(5, 4), (5, 5), (6, 6), (6, 7), (5, 8), (5, 9), (6, 10), (6, 11), (6, 12)], ("wool", 0))
    put(a, [(4, 6), (4, 7), (4, 8)], ("wool", 2))
    crack(a, [(12, 9), (11, 10), (11, 11), (12, 12), (12, 13)], ("silver", 0))
    crack(a, [(10, 4), (11, 5)], ("wool", 1))
    return a


def rock_quartz():
    """A cluster of three pale clear quartz points rising from a small rock base."""
    a = np.zeros((16, 16), np.uint8)
    crystal(a, 1, 12, 5, 9, "glass", (0, 1, 2, 2, 3))
    crystal(a, 10, 12, 5, 8, "glass", (0, 1, 2, 2, 3))
    crystal(a, 5, 12, 5, 12, "glass", (0, 1, 2, 2, 3))
    lump(a, [(1.5, 15.9), (1, 13), (3, 11.4), (13, 11.4), (15, 13), (14.5, 15.9)],
         ((0, 12.6), (16, 12.6)), lambda y: 9, "stone")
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
