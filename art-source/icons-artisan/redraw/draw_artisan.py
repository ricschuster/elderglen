"""IR7: the 43 artisan icons redrawn by the icon drawing rules (note 115).

- Artisan goods (11) and green tea: each its own silhouette. Maps in `maps_artisan.py`; the round
  bodies (mead jug, oil cruet) on the IR5 shape kit (`draw_goods.draw_shapes`); the cheese wheel
  from its geometry here.
- Dried goods (21): one shared form, three dried pieces threaded on a twine that runs from the
  bottom left to a hanging loop at the top right. The piece is a stamp by kind (a fruit ring, a
  melon wedge, a shrivelled berry, a rose hip, a pepper pod, a mushroom slice in three cap shapes),
  coloured per fruit from `DRIED`.
- Dyes (9): one shared form, a squat inkwell bottle of dye with a cork, a drip down its side and
  a small puddle at its foot, coloured from `DYES`.

Writes art-source/icons-artisan/icon-*.png only with --write; the old `artisan-seed.py` stays
frozen and is never run.

    python3 art-source/icons-artisan/redraw/draw_artisan.py [--write]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "icons-fish-goods", "redraw"))
sys.path.insert(0, HERE)
import draw_goods as dg  # noqa: E402
import maps_artisan as M  # noqa: E402
from draw_goods import I, px  # noqa: E402


def amap(rows, leg, a=None):
    """Paint a role map over `a` (a new clear icon if None); '.' keeps what is under it."""
    a = np.zeros((16, 16), np.uint8) if a is None else a
    assert len(rows) == 16
    for y, row in enumerate(rows):
        assert len(row) == 16, (y, row)
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = I(*leg[ch])
    return a


def stamp(a, x0, y0, rows, leg):
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            x, y = x0 + i, y0 + j
            if ch != "." and 0 <= x < 16 and 0 <= y < 16:
                a[y, x] = 0 if leg[ch] is None else I(*leg[ch])
    return a


def ell(cx, cy, rx, ry, ang=0.0):
    return ("ell", cx, cy, rx, ry, ang)


def dots(a, pts):
    for x, y, c in pts:
        a[y, x] = 0 if c is None else I(*c)
    return a


# ---- goods drawn on the shape kit ----

def mead():
    """A squat stoneware jug: amber glaze over the shoulder, cream below, cork, loop handle, a
    gold drip of mead from the lip."""
    amb = ("amber", 0, 1, 2, 3, 4)
    a = dg.draw_shapes(dict(parts=[
        dict(shape=("tube", [(9.0, 5.0, 1.1), (13.0, 6.2, 1.1), (13.0, 9.8, 1.1), (10.5, 11.5, 1.1)]), ramp=amb),
        dict(shape=ell(7.0, 10.8, 5.8, 4.7), ramp=("cream", 1, 2, 3, 4, 4), clip=(0, 9.2, 16, 16)),
        dict(shape=ell(7.0, 10.8, 5.8, 4.7), ramp=amb, clip=(0, 0, 16, 9.2), seam=False),
        dict(shape=("poly", [(4.6, 3.0), (9.4, 3.0), (9.6, 7.0), (4.4, 7.0)]), ramp=amb),
        dict(shape=ell(7.0, 3.0, 3.0, 1.2), ramp=amb),
        dict(shape=("poly", [(5.5, 0.0), (8.5, 0.0), (8.5, 2.6), (5.5, 2.6)]), ramp=("bark", 1, 2, 3, 4, 5)),
    ]))
    # glaze edge: a dripping lower line of amber over the cream
    return dots(a, [(4, 9, ("amber", 2)), (4, 10, ("amber", 1)), (8, 9, ("amber", 2)), (8, 10, ("amber", 1)),
                    (3, 7, ("cream", 4)), (3, 8, ("amber", 4)),
                    (9, 3, ("gold", 4)), (10, 4, ("gold", 3)), (10, 5, ("gold", 3)), (10, 6, ("gold", 4))])


def oil():
    """A slim oil cruet: a pear body of golden green oil, a long neck, a pouring lip and a glass
    handle; a near white glint on the lit side."""
    oilr = ("meadow", 0, 3, 4, 5, 7)
    a = dg.draw_shapes(dict(parts=[
        dict(shape=("tube", [(8.2, 4.5, 0.95), (11.6, 5.5, 0.95), (11.8, 8.8, 0.95), (10.4, 10.6, 0.95)]),
             ramp=("glass", 0, 1, 2, 3, 3)),
        dict(shape=ell(7.0, 11.4, 5.0, 4.3), ramp=oilr),
        dict(shape=("tube", [(7.0, 8.0, 1.5), (7.0, 3.0, 1.05)]), ramp=oilr),
        dict(shape=("poly", [(4.6, 0.8), (8.6, 0.8), (8.6, 2.6), (5.6, 2.6)]), ramp=oilr),
    ]))
    return dots(a, [(4, 9, ("cream", 4)), (3, 10, ("meadow", 7)), (6, 4, ("meadow", 7)), (6, 5, ("meadow", 6))])


def cheese():
    """A cheese wheel seen from above with a wedge cut from its front right: amber rind on the
    top and side, the pale paste with holes on the two cut faces."""
    cx, cy, rx, ry, H = 7.5, 6.2, 6.8, 3.4, 5.0
    t1, t2 = math.radians(8), math.radians(72)  # the cut spans these angles (y down)
    a = np.zeros((16, 16), np.uint8)
    role = np.zeros((16, 16), int)  # 1 top, 2 side, 3 back cut face, 4 left cut face

    def in_cut(dx, dy):
        th = math.atan2(dy / ry * rx, dx)
        return t1 <= th <= t2

    for y in range(16):
        for x in range(16):
            px_, py_ = x + 0.5, y + 0.5
            dx, dy = px_ - cx, py_ - cy
            if (dx / rx) ** 2 + (dy / ry) ** 2 <= 1 and not in_cut(dx, dy):
                role[y, x] = 1
                continue
            for h in np.linspace(0, H, 21):
                ddy = py_ - h - cy
                if (dx / rx) ** 2 + (ddy / ry) ** 2 <= 1 and not in_cut(dx, ddy) and ddy > -0.2:
                    role[y, x] = 2
                    break
    # the cut faces: vertical planes from the centre out along t1 (seen through the notch) and t2
    for k, t in ((3, t1), (4, t2)):
        for r in np.linspace(0, 1, 40):
            for h in np.linspace(0, H, 30):
                x = int(cx + r * rx * math.cos(t))
                y = int(cy + r * ry * math.sin(t) + h)
                if 0 <= x < 16 and 0 <= y < 16 and role[y, x] in (0, 2, 3):
                    role[y, x] = k
    lit = {1: [("gold", 4), ("gold", 3), ("gold", 3), ("gold", 2)],
           2: [("amber", 3), ("amber", 2), ("amber", 2), ("amber", 1)],
           3: [("bloom", 2), ("gold", 4), ("gold", 4), ("gold", 3)],
           4: [("gold", 3), ("gold", 3), ("gold", 2), ("gold", 2)]}
    for y in range(16):
        for x in range(16):
            k = role[y, x]
            if k:
                s = (x / 15 + y / 15) / 2
                a[y, x] = I(*lit[k][min(3, int(s * 4.2))])
    # outline: silhouette in amber 0; a dark seam where the top meets the side and the cut faces
    out = a.copy()
    for y in range(16):
        for x in range(16):
            k = role[y, x]
            if not k:
                continue
            for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + ddx, y + ddy
                if not (0 <= xx < 16 and 0 <= yy < 16) or role[yy, xx] == 0:
                    out[y, x] = I("amber", 0)
                    break
                if k == 2 and role[yy, xx] == 1 and ddy == -1:
                    out[y, x] = I("amber", 1)
    # holes on the cut faces
    for x, y in ((11, 9), (13, 10), (9, 11), (12, 12), (8, 8)):
        if role[y, x] in (3, 4) and out[y, x] != I("amber", 0):
            out[y, x] = I("gold", 1)
    return out


# ---- dried goods: three pieces on a twine ----

RING = [  # a dried fruit ring: rind (R), flesh (f), core (c), wrinkle (w)
    ".OOOOO.",
    "OLLRRMO",
    "OLffwDO",
    "ORfcfDO",
    "ORwffDO",
    "OMDDDDO",
    ".OOOOO.",
]
WEDGE = [  # a dried melon wedge: flesh up, rind below
    ".......",
    "OO.....",
    "OfOO...",
    "OffwOO.",
    "OfcffwO",
    ".ORRRDO",
    "..OOOO.",
]
BERRY = [  # a shrivelled berry
    ".OOO.",
    "OSLMO",
    "OLwDO",
    "OMDDO",
    ".OOO.",
]
HIP = [  # a dried rose hip: oval, dark calyx tip at the bottom
    ".OOO.",
    "OSLMO",
    "OLMDO",
    "OLwDO",
    "OMDDO",
    ".OcO.",
]
POD = [  # a dried pepper pod hanging from its green cap
    ".ss.",
    "OccO",
    "OLMO",
    "OSDO",
    "OLwO",
    "OMDO",
    ".OD.",
    ".OO.",
]
CAPS = {
    "dome": [
        ".OOOOO.",
        "OLLRMDO",
        "OffffwO",
        ".OOfwO.",
        "..OfwO.",
        "..OfwO.",
        "..OOO..",
    ],
    "funnel": [
        "OOOOOOO",
        "OLLRMDO",
        ".OffwO.",
        ".OffwO.",
        "..OfO..",
        "..OfO..",
        "..OOO..",
    ],
    "tall": [
        "..OOO..",
        ".OLMDO.",
        ".OwLwO.",
        "OLMwMDO",
        "OwLMwDO",
        ".OffwO.",
        ".OOOOO.",
    ],
}

# name: (kind, skin ramp, (outline, shadow, mid, light, shine) steps, flesh (ramp, light, dark),
#        core (ramp, step) or None)
DRIED = {
    "apple": ("ring", "fruit", (0, 1, 2, 3, 4), ("cream", 4, 3), ("bark", 3)),
    "apricot": ("ring", "wall", (0, 2, 3, 4, 5), ("amber", 4, 3), ("wall", 2)),
    "orange": ("ring", "amber", (0, 2, 3, 4, 4), ("gold", 4, 3), ("cream", 4)),
    "peach": ("ring", "skin", (1, 2, 3, 4, 5), ("gold", 4, 3), ("fruit", 2)),
    "melon": ("wedge", "crop", (0, 1, 2, 3, 4), ("meadow", 6, 5), ("crop", 1)),
    "tomato": ("ring", "fruit", (0, 1, 2, 3, 4), ("fruit", 3, 2), ("gold", 3)),
    "crab-apple": ("ring", "gold", (0, 1, 2, 3, 4), ("cream", 4, 3), ("amber", 1)),
    "pomegranate": ("ring", "cloth", (0, 1, 2, 3, 4), ("fruit", 4, 3), ("cloth", 1)),
    "wild-plum": ("ring", "root", (0, 1, 2, 3, 4), ("gold", 3, 2), ("bark", 2)),
    "cherry": ("berry", "fruit", (0, 1, 2, 3, 4), ("fruit", 1, 1), ("crop", 3)),
    "cranberry": ("berry", "cloth", (0, 1, 2, 3, 4), ("cloth", 1, 1), None),
    "grape": ("berry", "root", (0, 1, 2, 3, 4), ("root", 1, 1), None),
    "bramble-berry": ("berry", "paint", (0, 1, 2, 3, 5), ("paint", 1, 1), None),
    "spice-berry": ("berry", "fruit", (0, 2, 3, 4, 4), ("fruit", 2, 2), ("crop", 4)),
    "salmonberry": ("berry", "amber", (0, 2, 3, 4, 4), ("amber", 2, 2), None),
    "rose-hip": ("hip", "amber", (0, 1, 2, 3, 4), ("amber", 1, 1), ("bark", 1)),
    "hot-pepper": ("pod", "fruit", (0, 1, 2, 3, 4), ("fruit", 1, 1), ("crop", 3)),
    "cave-mushroom": ("dome", "shoal", (0, 1, 2, 3, 4), ("cream", 4, 3), None),
    "chanterelle": ("funnel", "amber", (0, 2, 3, 4, 4), ("gold", 4, 3), None),
    "field-mushroom": ("dome", "cream", (1, 2, 3, 4, 4), ("linen", 3, 2), None),
    "morel": ("tall", "bark", (0, 2, 3, 4, 5), ("cream", 4, 3), None),
    "snowcap": ("dome", "silver", (0, 2, 3, 4, 5), ("cream", 3, 2), None),
}
TWINE = ("thatch", 4)
TWINE_DK = ("thatch", 2)


def twine(a):
    """The shared base: a twine from the bottom left corner to a hanging loop at the top right."""
    for i in range(16):
        x, y = i, 15 - i
        if 0 <= y < 16:
            a[y, x] = I(*TWINE)
    for x, y in ((13, 0), (14, 0), (15, 1), (15, 2), (14, 3)):
        a[y, x] = I(*TWINE_DK)
    a[15, 0] = I(*TWINE_DK)
    return a


def dried(name):
    kind, ramp, st, flesh, core = DRIED[name]
    o, d, m, li, sh = st
    leg = {"O": (ramp, o), "D": (ramp, d), "M": (ramp, m), "L": (ramp, li), "S": (ramp, sh), "R": (ramp, m),
           "f": (flesh[0], flesh[1]), "w": (flesh[0], flesh[2]), "c": core or (flesh[0], flesh[2]),
           "s": ("crop", 2)}
    a = twine(np.zeros((16, 16), np.uint8))
    if kind in ("ring", "wedge") or kind in CAPS:
        rows = RING if kind == "ring" else WEDGE if kind == "wedge" else CAPS[kind]
        if kind in CAPS:
            leg["R"] = (ramp, li)
        for x0, y0 in ((8, 1), (4, 5), (0, 9)):
            stamp(a, x0, y0, rows, leg)
    elif kind in ("berry", "hip"):
        rows = BERRY if kind == "berry" else HIP
        if kind == "berry":
            leg["w"] = (ramp, d)
        for x0, y0 in ((10, 1), (7, 4), (4, 7), (1, 10)):
            stamp(a, x0, y0, rows, leg)
            if core and kind == "berry":  # a stalk (cherry) or a spot (spice berry)
                a[y0, x0 + 3] = I(*core)
    else:  # pepper pods hanging from the twine
        leg["c"] = ("crop", 3)
        leg["w"] = (ramp, d)
        for x0, y0 in ((10, 1), (6, 5), (2, 8)):
            stamp(a, x0, y0, POD, leg)
    return a


# ---- dyes: a squat inkwell bottle of dye ----

DYES = {  # name: (ramp, outline, shadow, mid, light, shine) as (ramp, step) pairs
    "blue": [("azure", 0), ("azure", 2), ("azure", 3), ("azure", 4), ("cream", 4)],
    "indigo": [("azure", 0), ("azure", 1), ("azure", 1), ("azure", 2), ("azure", 3)],
    "green": [("crop", 0), ("crop", 2), ("crop", 3), ("crop", 4), ("crop", 5)],
    "orange": [("wall", 0), ("wall", 2), ("wall", 3), ("wall", 4), ("wall", 5)],
    "pink": [("root", 1), ("root", 3), ("root", 4), ("root", 5), ("linen", 3)],
    "purple": [("root", 0), ("root", 1), ("root", 2), ("root", 3), ("root", 4)],
    "red": [("cloth", 0), ("cloth", 1), ("cloth", 2), ("cloth", 3), ("cloth", 4)],
    "violet": [("limewash", 0), ("limewash", 1), ("limewash", 2), ("linen", 1), ("linen", 2)],
    "yellow": [("gold", 0), ("gold", 2), ("gold", 3), ("bloom", 2), ("gold", 4)],
}
INKWELL = [
    "................",
    "......kkkk......",
    "......kmlk......",
    "......kdmk......",
    ".....OLSMO......",
    "....OLSLMDO.....",
    "...OLSLLMMDO....",
    "..OLSLLLMMMDO...",
    ".OLSLLLLMMMMDO..",
    ".OLSLLLMMMMDDO..",
    ".OLLLLMMMMMDDO..",
    ".OLLLMMMMMDDDO..",
    ".OMLMMMMMDDDDO..",
    ".OMMMMMMDDDDDO..",
    "..OOOOOOOOOOOOO.",
    "...........OOO..",
]


def dye(name):
    o, d, m, li, sh = DYES[name]
    leg = {"O": o, "D": d, "M": m, "L": li, "S": sh,
           "k": ("bark", 1), "m": ("bark", 3), "l": ("bark", 5), "d": ("bark", 2)}
    a = amap(INKWELL, leg)
    # a drip running from the lip down the right side, and the puddle it made at the foot
    for x, y, c in ((10, 4, m), (11, 5, li), (12, 6, m), (13, 7, m), (14, 8, o), (14, 9, li),
                    (14, 10, m), (14, 11, m), (14, 12, o), (12, 15, m), (13, 15, li), (11, 15, d),
                    (14, 13, li), (15, 14, o), (14, 14, m)):
        a[y, x] = I(*c)
    a[4, 9] = I(*o)
    a[5, 10] = I(*o)
    return dots(a, [(3, 8, ("cream", 4)), (3, 9, sh)])


# ---- build ----

def goods():
    juice = amap(M.JUICE, M.JUICE_LEG)
    stamp(juice, 10, 0, M.WHEEL, M.WHEEL_LEG)
    return {
        "icon-artisan-beer": amap(M.BEER, M.BEER_LEG),
        "icon-artisan-cheese": cheese(),
        "icon-artisan-cloth": amap(M.CLOTH, M.CLOTH_LEG),
        "icon-artisan-honey": amap(M.HONEY, M.HONEY_LEG),
        "icon-artisan-jam": amap(M.JAM, M.JAM_LEG),
        "icon-artisan-juice": juice,
        "icon-artisan-mayonnaise": amap(M.MAYO, M.MAYO_LEG),
        "icon-artisan-mead": mead(),
        "icon-artisan-oil": oil(),
        "icon-artisan-pickles": amap(M.PICKLES, M.PICKLES_LEG),
        "icon-artisan-wine": amap(M.WINE, M.WINE_LEG),
        "icon-good-green-tea": amap(M.TEA, M.TEA_LEG),
    }


def build():
    ic = goods()
    for n in DRIED:
        ic[f"icon-good-{n}-dried"] = dried(n)
    for n in DYES:
        ic[f"icon-good-{n}-dye"] = dye(n)
    return dict(sorted(ic.items()))


if __name__ == "__main__":
    built = build()
    assert len(built) == 43, len(built)
    if "--write" in sys.argv:
        for n, a in built.items():
            px.write_indexed(a, os.path.join(OUT, n + ".png"))
        print("wrote", len(built))
    else:
        print("built", len(built), "(no --write)")
