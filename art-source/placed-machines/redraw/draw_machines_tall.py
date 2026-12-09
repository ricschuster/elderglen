"""IR15b2 (note 115): the 17 placed machines redrawn at person height, 16 wide by 32 tall, for
`art/placed/placed-machines-tall.png` (cell [16, 32], names and order from
`placed-machines-tall.json`, which never changes). Owner ruling 2026-12-08: a machine is about as
tall as a person on a one tile footprint, standing from the tile's bottom centre.

Each machine grows from its 16x16 design in `art-source/placed-machines/machine-*.png` (the same
silhouette idea, colours and naming detail), drawn new at the bigger size: about 14 to 16 px wide
and 24 to 30 px tall (the bee house, worm bin and cask lower), a flat foot on the bottom row, seen
a little from above (a top face 2 to 4 px deep over a tall front face), with one more readable
part in the extra height (the keg's lid and tap, the furnace's chimney, the loom's cloth roll...).

Finish, as the item icons (note 115, IR15a4): a near white shine down to the darkest outline step;
the lit face on the top two steps of its ramp, the shade two or more steps darker; a 1 px rim light
inside the outline on the top and left edges; rounded outer corners; the outline the material's
darkest step; one crisp `cream` 4 shine per machine. Materials: wood on `hair`, iron on the bright
`silver` steps, brick on `fruit`, stone on `stone` (outlined on its warm step 1), glass `azure`,
copper `amber`, the hive `cream`.

The kit: parts are filled with shaded steps (`block` a lit top face over a front face shaded left
to right, `cyl` a round body with a gradient across it and an optional bulge, `spans` any outline
given row by row), then `finish` rounds the corners, outlines the silhouette in each part's own
darkest step and lays the rim light; details drawn after `finish` keep their own colours.

`--write` writes art-source/placed-machines/tall/<name>.png and pastes the 17 cells into
art/placed/placed-machines-tall.png in place (index 0 transparent). FROZEN after the hand pass
(hand_ir15b2.py): the 17 PNGs are then the source, edited with px, and --write refuses.

    python3 art-source/placed-machines/redraw/draw_machines_tall.py [--write]
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402

OUT = os.path.join(ROOT, "art-source", "placed-machines", "tall")
SHEET = os.path.join(ROOT, "art", "placed", "placed-machines-tall.png")
SHEET_JSON = os.path.join(ROOT, "art", "placed", "placed-machines-tall.json")
W, H = 16, 32
FROZEN = True  # since the IR15b2 hand pass: the 17 PNGs in tall/ are the source, edited with px

NAME = {v: k for k, v in px.INDEX_OF.items()}
TOP = {}
for (_r, _s) in px.INDEX_OF:
    TOP[_r] = max(TOP.get(_r, 0), _s)
# the outline step per ramp (the darkest, except stone's cool near black: its warm step 1)
OUTLINE = {"stone": 1}


def I(ramp, step):
    return px.INDEX_OF[(ramp, max(0, min(TOP[ramp], step)))]


def new():
    return np.zeros((H, W), np.uint8)


# ---- filling parts ----

def box_steps(n, top):
    """Front face steps across n columns, lit from the left: the lit face on the top two steps,
    the shade two and three steps down on the right."""
    out = []
    for i in range(n):
        t = (i + 0.5) / n
        out.append(top - 1 if t < 0.6 else top - 2 if t < 0.8 else top - 3)
    return out


def round_steps(n, top):
    """Steps across a round body n columns wide: a bright band left of centre, falling to deep
    shade on the right (five steps)."""
    out = []
    for i in range(n):
        t = (i + 0.5) / n
        out.append(top - 1 if t < 0.16 else top if t < 0.4 else top - 1 if t < 0.58
                   else top - 2 if t < 0.76 else top - 3 if t < 0.9 else top - 4)
    return [max(1, s) for s in out]


def row(a, y, x0, x1, ramp, steps):
    for i, x in enumerate(range(x0, x1 + 1)):
        if 0 <= x < W and 0 <= y < H:
            a[y, x] = I(ramp, steps[i] if isinstance(steps, list) else steps)


def fill(a, x0, y0, x1, y1, ramp, step):
    for y in range(y0, y1 + 1):
        row(a, y, x0, x1, ramp, step)


def block(a, x0, y0, x1, y1, ramp, depth=2, top=None, kind=box_steps):
    """A block seen a little from above: `depth` rows of lit top face, then the front face shaded
    across (`kind` box_steps or round_steps), down to y1."""
    t = TOP[ramp] if top is None else top
    n = x1 - x0 + 1
    for y in range(y0, y0 + depth):
        row(a, y, x0, x1, ramp, t)
    for y in range(y0 + depth, y1 + 1):
        row(a, y, x0, x1, ramp, kind(n, t))


def spans(a, rows, ramp, top=None, kind=round_steps, y0=0):
    """A shape given row by row as (x0, x1) from y0, each row shaded across its own width."""
    t = TOP[ramp] if top is None else top
    for k, s in enumerate(rows):
        if s:
            x0, x1 = s
            row(a, y0 + k, x0, x1, ramp, kind(x1 - x0 + 1, t))


def cyl(a, x0, x1, y0, y1, ramp, top=None, bulge=0.0, kind=round_steps):
    """A round body standing upright, widest at mid height by `bulge` px each side."""
    rows = []
    for y in range(y0, y1 + 1):
        t = (y - y0 + 0.5) / (y1 - y0 + 1)
        b = int(round(bulge * math.sin(math.pi * t)))
        rows.append((x0 - b, x1 + b))
    spans(a, rows, ramp, top, kind, y0)


def ellipse(a, cx, cy, rx, ry, ramp, step):
    for y in range(H):
        for x in range(W):
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1:
                a[y, x] = I(ramp, step)


def line(a, pts, ramp, step):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            a[round(y0 + (y1 - y0) * i / n), round(x0 + (x1 - x0) * i / n)] = I(ramp, step)


def dots(a, pts, ramp, step):
    for x, y in pts:
        a[y, x] = I(ramp, step)


def grid(a, x0, y0, rows, key):
    """A small hand map at (x0, y0): '.' keeps what is under it, each letter a (ramp, step)."""
    for dy, r in enumerate(rows):
        for dx, ch in enumerate(r):
            if ch != ".":
                a[y0 + dy, x0 + dx] = 0 if key[ch] is None else I(*key[ch])


def shift(a, ramp_from, ramp_to=None, d=0, box=None):
    """Move the pixels of one ramp inside box (x0, y0, x1, y1) by d steps (or onto another ramp)."""
    x0, y0, x1, y1 = box or (0, 0, W - 1, H - 1)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if a[y, x]:
                r, s = NAME[a[y, x]]
                if r == ramp_from:
                    a[y, x] = I(ramp_to or r, s + d)


# ---- the finish ----

def filled(a, x, y):
    if y >= H:
        return True  # the foot stays flat on the cell's bottom
    return 0 <= x < W and y >= 0 and a[y, x] > 0


def finish(a, rounded=True, rim=True, keep=()):
    """Round the convex corners, outline the silhouette in each part's darkest step, then lift the
    face pixel just inside the outline on the top and left edges one step (the rim light)."""
    if rounded:
        clear = []
        for y in range(H):
            for x in range(W):
                if not a[y, x] or (x, y) in keep:
                    continue
                for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                    if (not filled(a, x + dx, y) and not filled(a, x, y + dy)
                            and filled(a, x - dx, y) and filled(a, x - 2 * dx, y)
                            and filled(a, x, y - dy) and filled(a, x, y - 2 * dy)):
                        clear.append((x, y))
        for x, y in clear:
            a[y, x] = 0
    edge = np.zeros((H, W), bool)
    for y in range(H):
        for x in range(W):
            if a[y, x] and any(not filled(a, x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                edge[y, x] = True
    if rim:
        lift = []
        for y in range(H):
            for x in range(W):
                if a[y, x] and not edge[y, x] and ((y > 0 and edge[y - 1, x]) or (x > 0 and edge[y, x - 1])):
                    lift.append((x, y))
        for x, y in lift:
            r, s = NAME[a[y, x]]
            a[y, x] = I(r, s + 1)
    for y in range(H):
        for x in range(W):
            if edge[y, x]:
                r, _ = NAME[a[y, x]]
                a[y, x] = I(r, OUTLINE.get(r, 0))
    return a


def legs(a, xs, y0, y1, ramp="hair"):
    """Two px legs after the finish: a lit left column, a shade right one, an outlined foot."""
    for x in xs:
        for y in range(y0, y1 + 1):
            a[y, x] = I(ramp, 3)
            a[y, x + 1] = I(ramp, 1)
        a[y1, x] = I(ramp, 0)
        a[y1, x + 1] = I(ramp, 0)


SHINE = ("cream", 4)


def shine(a, *pts):
    dots(a, pts, *SHINE)


# ---- the 17 ----

def bee_house():
    """A pale hive box on two legs under an overhanging red gable roof, a dark entry slit over a
    landing board, one bee."""
    a = new()
    block(a, 2, 17, 13, 27, "cream", depth=1)
    roof = []
    for k in range(10):  # apex y 8 to eaves y 17
        h = 1 + k * 7 // 9 if k < 9 else 8
        roof.append((7 - h, 8 + h))
    for k, (x0, x1) in enumerate(roof):
        y = 8 + k
        mid = (x0 + x1) // 2
        row(a, y, x0, mid, "fruit", 4 if k < 3 else 3)
        row(a, y, mid + 1, x1, "fruit", 2)
    finish(a)
    legs(a, (3, 11), 28, 31)
    # ridge cap and roof courses
    line(a, [(7, 9), (7, 16)], "fruit", 4)
    line(a, [(1, 16), (14, 16)], "fruit", 1)
    line(a, [(4, 13), (11, 13)], "fruit", 2)
    # the hive frames, the slit and the landing board
    line(a, [(3, 21), (12, 21)], "cream", 2)
    line(a, [(5, 24), (10, 24)], "hair", 0)
    line(a, [(4, 25), (11, 25)], "cream", 4)
    dots(a, [(12, 22), (12, 23), (12, 24)], "cream", 1)
    # one bee by the roof
    dots(a, [(14, 19)], "gold", 4)
    dots(a, [(15, 19)], "silver", 0)
    dots(a, [(14, 18)], "azure", 4)
    shine(a, (6, 10))
    return a


def cask():
    """A barrel lying on its side on a post cradle: the body lit along its top, iron hoops, the
    ringed round head at the left, a bung on top."""
    a = new()
    for x in range(1, 16):
        t = (x - 0.5) / 15
        b = int(round(2 * math.sin(math.pi * t)))
        y0, y1 = 17 - b, 25 + b
        n = y1 - y0 + 1
        st = round_steps(n, 5)
        for i, y in enumerate(range(y0, y1 + 1)):
            a[y, x] = I("hair", st[i])
    # the head: a round end on the left, paler
    for y in range(15, 28):
        for x in range(0, 5):
            if ((x + 0.5 - 2.6) / 2.6) ** 2 + ((y + 0.5 - 21.5) / 6.2) ** 2 <= 1:
                a[y, x] = I("hair", 4 if y < 21 else 3)
    fill(a, 3, 27, 5, 31, "hair", 3)
    fill(a, 11, 27, 13, 31, "hair", 2)
    line(a, [(2, 28), (6, 28)], "hair", 2)
    line(a, [(10, 28), (14, 28)], "hair", 2)
    finish(a)
    # hoops
    for x in (7, 12):
        for y in range(15, 30):
            if a[y, x] and NAME[a[y, x]][0] == "hair" and NAME[a[y, x]][1] > 0:
                a[y, x] = I("silver", 5 if y < 19 else 4 if y < 23 else 2)
    # head rings and the bung
    dots(a, [(2, 19), (2, 20), (2, 21), (2, 22), (2, 23)], "hair", 2)
    dots(a, [(3, 21), (3, 22)], "hair", 5)
    dots(a, [(10, 16), (10, 17)], "hair", 1)
    # stave seams on the lit top
    line(a, [(5, 18), (6, 18)], "hair", 3)
    line(a, [(8, 18), (11, 18)], "hair", 3)
    line(a, [(13, 18), (14, 18)], "hair", 3)
    line(a, [(8, 24), (11, 24)], "hair", 1)
    shine(a, (5, 17))
    return a


def charcoal_kiln():
    """A smooth stone beehive dome on a stone ring, an iron vent pipe on top and one glowing
    arched mouth."""
    a = new()
    dome = []
    for y in range(10, 27):
        t = (y - 9.5) / 9.0
        hw = 7.0 * math.sqrt(max(0, 1 - max(0.0, 1 - t) ** 2)) if t < 1 else 7.0
        dome.append((int(round(7.5 - hw)), int(round(7.5 + hw)) - 1))
    fill(a, 9, 4, 12, 12, "silver", 4)
    fill(a, 11, 4, 12, 12, "silver", 2)
    fill(a, 8, 3, 13, 4, "silver", 5)
    spans(a, dome, "stone", y0=10)
    block(a, 0, 27, 15, 31, "stone", depth=1, top=4)
    finish(a)
    # the pipe: a dark mouth on top, a lit left edge
    line(a, [(9, 3), (12, 3)], "silver", 1)
    line(a, [(9, 5), (9, 8)], "silver", 5)
    # stone courses on the dome
    line(a, [(3, 15), (12, 15)], "stone", 2)
    line(a, [(1, 20), (14, 20)], "stone", 2)
    dots(a, [(7, 12), (5, 17), (10, 17), (4, 23), (12, 23)], "stone", 2)
    line(a, [(1, 28), (14, 28)], "stone", 2)
    dots(a, [(5, 30), (10, 30)], "stone", 2)
    # the glowing arched mouth
    grid(a, 4, 19, [
        "..OOOO..",
        ".OaggaO.",
        "OagwwgaO",
        "OagwwgaO",
        "OaggggaO",
        "OaaggaaO",
        "OaaaaaaO",
        "OOOOOOOO",
    ], {"O": ("stone", 1), "a": ("amber", 2), "g": ("gold", 3), "w": ("gold", 4)})
    dots(a, [(5, 27), (6, 27), (9, 27), (10, 27)], "amber", 3)
    shine(a, (4, 12))
    return a


def cheese_press():
    """A wooden press frame on a plank base, a tall iron screw with a T handle over the press
    plate, a pale cheese wheel under it."""
    a = new()
    block(a, 0, 26, 15, 31, "hair", depth=2)
    fill(a, 0, 8, 2, 26, "hair", 4)
    fill(a, 2, 8, 2, 26, "hair", 2)
    fill(a, 13, 8, 15, 26, "hair", 3)
    fill(a, 15, 8, 15, 26, "hair", 1)
    block(a, 0, 7, 15, 10, "hair", depth=1)
    fill(a, 6, 3, 9, 16, "silver", 4)
    fill(a, 3, 2, 12, 4, "silver", 5)
    block(a, 3, 15, 12, 17, "hair", depth=1)
    spans(a, [(5, 10), (4, 11)] + [(3, 12)] * 5 + [(4, 11)], "gold", y0=18)
    finish(a)
    # the screw: a lit left side, thread marks
    line(a, [(7, 5), (7, 14)], "silver", 5)
    line(a, [(8, 5), (8, 14)], "silver", 3)
    for y in (5, 7, 12, 14):
        dots(a, [(7, y), (8, y)], "silver", 2)
    line(a, [(4, 3), (11, 3)], "silver", 4)
    # the frame's grain and the press plate seam
    line(a, [(1, 11), (1, 25)], "hair", 3)
    line(a, [(14, 11), (14, 25)], "hair", 2)
    line(a, [(1, 9), (14, 9)], "hair", 3)
    line(a, [(4, 17), (11, 17)], "hair", 2)
    # the cheese wheel: a pale top seen from above, a rind round the side
    grid(a, 4, 18, [
        ".OOOOOO.",
        "OwwssssO",
        "OsssssLO",
        "ODDDDDDO",
    ], {"O": ("gold", 1), "w": ("cream", 4), "s": ("cream", 3), "L": ("cream", 2), "D": ("gold", 2)})
    dots(a, [(6, 23), (9, 24)], "gold", 2)
    line(a, [(1, 28), (14, 28)], "hair", 3)
    shine(a, (5, 19))
    return a


def crystalarium():
    """A glass dome on an iron base with a big purple crystal standing clear inside."""
    a = new()
    dome = []
    for y in range(4, 25):
        t = (y - 3.5) / 6.5
        hw = 6.5 * math.sqrt(max(0, 1 - max(0, 1 - t) ** 2)) if t < 1 else 6.5
        dome.append((int(round(7.5 - hw)), int(round(7.5 + hw)) - 1))
    spans(a, dome, "azure", y0=4)
    block(a, 0, 24, 15, 31, "silver", depth=2)
    finish(a)
    # the glass: clear, pale inside, a darker right edge
    for y in range(6, 24):
        for x in range(3, 13):
            if a[y, x] and NAME[a[y, x]][0] == "azure" and NAME[a[y, x]][1] > 0:
                a[y, x] = I("azure", 4 if x < 8 else 3 if x < 11 else 2)
    # the crystal: a tall faceted gem on a stub
    grid(a, 4, 8, [
        "...OO...",
        "..OsLO..",
        "..OsLDO.",
        ".OsLLDO.",
        ".OsLLDO.",
        ".OsLLDO.",
        ".OLLLDO.",
        ".OLLDDO.",
        ".OLLDDO.",
        ".OLDDDO.",
        ".OLDDDOO",
        "OsLDDDDO",
        "OLLDDDDO",
        "OOOOOOOO",
    ], {"O": ("root", 1), "D": ("root", 2), "L": ("root", 4), "s": ("root", 5)})
    line(a, [(3, 22), (12, 22)], "silver", 3)
    line(a, [(3, 23), (12, 23)], "silver", 1)
    line(a, [(2, 28), (13, 28)], "silver", 2)
    dots(a, [(4, 29), (11, 29)], "silver", 5)
    shine(a, (5, 6), (4, 7), (3, 9))
    return a


def dehydrator():
    """A tall wooden cabinet with a dark window of fruit slices on three racks and a lit top."""
    a = new()
    block(a, 1, 3, 14, 29, "hair", depth=3)
    fill(a, 1, 30, 3, 31, "hair", 2)
    fill(a, 12, 30, 14, 31, "hair", 1)
    finish(a)
    # the window and racks
    fill(a, 3, 8, 12, 25, "hair", 0)
    fill(a, 4, 9, 11, 24, "hair", 1)
    for y in (14, 19, 24):
        line(a, [(4, y), (11, y)], "silver", 3)
    slices = {"A": ("amber", 4), "a": ("amber", 3), "R": ("fruit", 3), "r": ("fruit", 2),
              "G": ("gold", 4), "g": ("gold", 3)}
    for y, kinds in ((10, "AR"), (15, "GA"), (20, "RG")):
        for k, ch in enumerate(kinds):
            grid(a, 4 + 4 * k, y, [".XX.", "XxxX", "XxxX"], {"X": slices[ch], "x": slices[ch.lower()]})
    # the vent slots on top and a latch
    line(a, [(4, 4), (11, 4)], "hair", 3)
    dots(a, [(13, 16), (13, 17)], "gold", 4)
    line(a, [(2, 27), (13, 27)], "hair", 3)
    shine(a, (2, 3))
    return a


def dye_vat():
    """A wide wooden tub of purple dye, iron banded, a stirring paddle standing in it and a dyed
    blue cloth hung over the rim."""
    a = new()
    tub = []
    for y in range(14, 32):
        t = (y - 14) / 17
        inset = int(round(2 * t))
        tub.append((inset, 15 - inset))
    spans(a, tub, "hair", y0=14)
    finish(a)
    # the rim and the dye inside
    row(a, 14, 1, 14, "hair", 5)
    fill(a, 2, 15, 13, 16, "root", 3)
    line(a, [(2, 15), (6, 15)], "root", 4)
    line(a, [(1, 17), (14, 17)], "hair", 2)
    # iron bands, lit on the left
    for y in (19, 28):
        st = round_steps(14, 5)
        for i, x in enumerate(range(1, 15)):
            if a[y, x]:
                a[y, x] = I("silver", st[i])
    # stave seams
    for x in (4, 8, 11):
        line(a, [(x, 20), (x, 27)], "hair", 2)
    # the paddle: a 2 px handle leaning from the dye up to the right
    for k, y in enumerate(range(4, 16)):
        x = 11 - (k // 4)
        a[y, x] = I("hair", 4)
        a[y, x + 1] = I("hair", 2)
    dots(a, [(11, 3), (12, 3)], "hair", 0)
    dots(a, [(11, 15), (12, 15), (10, 15)], "root", 1)
    # the blue cloth over the left rim
    grid(a, 0, 13, [
        "OOOO",
        "OLLDO",
        "OLMDO",
        ".OLDO",
        ".OLDO",
        ".OMDO",
        "..OO.",
    ], {"O": ("azure", 0), "L": ("azure", 4), "M": ("azure", 3), "D": ("azure", 2)})
    shine(a, (3, 15))
    return a


def furnace():
    """A brick furnace with a lit top, a brick chimney rising at the back right and one glowing
    arched mouth over a stone foot."""
    a = new()
    block(a, 9, 2, 13, 11, "fruit", depth=1)
    block(a, 1, 10, 14, 28, "fruit", depth=3)
    block(a, 0, 28, 15, 31, "stone", depth=1, top=4)
    finish(a)
    line(a, [(10, 2), (12, 2)], "fruit", 0)
    # mortar courses, staggered
    for y in range(15, 28, 3):
        line(a, [(2, y), (13, y)], "fruit", 1)
        off = 0 if (y // 3) % 2 else 2
        for x in range(2 + off, 14, 4):
            dots(a, [(x, y + 1)], "fruit", 1)
    for y in (5, 8):
        line(a, [(10, y), (12, y)], "fruit", 1)
    # the mouth
    grid(a, 4, 19, [
        "..OOOO..",
        ".OaggaO.",
        "OagwwgaO",
        "OagwwgaO",
        "OaggggaO",
        "OaaaaaaO",
        "OOOOOOOO",
    ], {"O": ("hair", 0), "a": ("amber", 2), "g": ("gold", 3), "w": ("gold", 4)})
    line(a, [(1, 29), (14, 29)], "stone", 2)
    shine(a, (2, 11))
    return a


def geode_crusher():
    """An iron hopper over a box with one dark slot of pale teeth (the jaws), a geode in the
    hopper, two feet."""
    a = new()
    hop = []
    for k, y in enumerate(range(4, 14)):
        inset = k * 5 // 9
        hop.append((inset, 15 - inset))
    spans(a, hop, "silver", y0=4)
    block(a, 2, 13, 13, 28, "silver", depth=1, kind=box_steps)
    fill(a, 2, 29, 5, 31, "silver", 3)
    fill(a, 10, 29, 13, 31, "silver", 2)
    finish(a)
    # the hopper's dark mouth with a geode
    row(a, 4, 1, 14, "silver", 5)
    fill(a, 2, 5, 13, 6, "silver", 1)
    grid(a, 5, 3, [
        ".OOOO.",
        "OsLLMO",
        "OLrrDO",
    ], {"O": ("stone", 1), "s": ("stone", 4), "L": ("stone", 3), "M": ("stone", 2),
        "D": ("stone", 2), "r": ("root", 4)})
    # the jaws
    grid(a, 3, 17, [
        "OOOOOOOOOO",
        "OTtTtTtTtO",
        "OddddddddO",
        "OddddddddO",
        "OddddddddO",
        "OtTtTtTtTO",
        "OOOOOOOOOO",
    ], {"O": ("silver", 0), "T": ("stone", 4), "t": ("stone", 3), "d": ("silver", 0)})
    # bolts
    dots(a, [(4, 15), (11, 15), (4, 26), (11, 26)], "silver", 5)
    shine(a, (2, 5))
    return a


def keg():
    """An upright bulging barrel: a lidded top seen from above, close stave grain, two lit iron
    bands and a brass tap low on the front."""
    a = new()
    cyl(a, 2, 13, 7, 31, "hair", bulge=1.6)
    finish(a)
    # the lid: an ellipse seen from above
    grid(a, 2, 5, [
        "..OOOOOOOO..",
        ".OSSSSSLLMO.",
        "OSSLLLLLMMDO",
        "OLMMMMMMMDDO",
        ".ODDDDDDDDO.",
    ], {"O": ("hair", 0), "S": ("hair", 5), "L": ("hair", 4), "M": ("hair", 3), "D": ("hair", 2)})
    dots(a, [(7, 6), (8, 6)], "hair", 1)
    # stave seams on the lit half
    for x in (4, 7, 10):
        for y in range(10, 30):
            if a[y, x] and NAME[a[y, x]][1] >= 3:
                a[y, x] = I("hair", NAME[a[y, x]][1] - 1)
    # bands
    for y in (12, 27):
        xs = [x for x in range(W) if a[y, x] and NAME[a[y, x]][1] > 0]
        st = round_steps(len(xs), 5)
        for i, x in enumerate(xs):
            a[y, x] = I("silver", st[i])
    # the tap: a brass spout with a handle on top
    grid(a, 8, 18, [
        "OO..",
        "ShO.",
        "OSGgO",
        "OGggO",
        ".OgO.",
        "..O..",
    ], {"O": ("gold", 0), "S": ("gold", 4), "h": ("gold", 3), "G": ("gold", 3), "g": ("gold", 2)})
    shine(a, (3, 7))
    return a


def loom():
    """A wooden loom frame, blue warp threads over a woven red cloth, the cloth roll at the
    front beam."""
    a = new()
    fill(a, 0, 3, 2, 31, "hair", 4)
    fill(a, 13, 3, 15, 31, "hair", 3)
    block(a, 0, 2, 15, 5, "hair", depth=1)
    block(a, 0, 25, 15, 27, "hair", depth=1)
    finish(a)
    line(a, [(1, 6), (1, 30)], "hair", 4)
    line(a, [(14, 6), (14, 30)], "hair", 2)
    line(a, [(2, 30), (13, 30)], "hair", 0)
    # warp threads, pale and blue
    for x in range(3, 13):
        st = ("linen", 4) if x % 2 else ("azure", 3)
        line(a, [(x, 6), (x, 13)], *st)
    line(a, [(3, 9), (12, 9)], "hair", 2)
    # the woven cloth
    for y in range(14, 20):
        for x in range(3, 13):
            a[y, x] = I("cloth", 4 if (x + y) % 2 == 0 and x < 9 else 3 if x < 11 else 2)
    line(a, [(3, 17), (12, 17)], "gold", 3)
    # the cloth roll: a horizontal cylinder
    for y, s in ((20, 1), (21, 5), (22, 4), (23, 3), (24, 1)):
        line(a, [(3, y), (12, y)], "cloth", s)
    dots(a, [(2, 21), (2, 22), (2, 23)], "hair", 2)
    shine(a, (1, 3))
    return a


def mayonnaise_machine():
    """A sage painted churn with a domed lid and knob, iron bands, a white egg on the front and
    a crank on the right."""
    a = new()
    cyl(a, 1, 12, 11, 31, "sage", bulge=0.0)
    spans(a, [(5, 8), (3, 10), (2, 11)], "sage", y0=8)
    fill(a, 6, 6, 7, 7, "silver", 4)
    finish(a)
    for y in (12, 29):
        xs = [x for x in range(W) if a[y, x] and NAME[a[y, x]][1] > 0 or (a[y, x] and NAME[a[y, x]][0] == "sage")]
        xs = [x for x in xs if 1 < x < 12]
        st = round_steps(len(xs), 5)
        for i, x in enumerate(xs):
            a[y, x] = I("silver", st[i])
    # the egg
    grid(a, 4, 16, [
        ".OO.",
        "OwwO",
        "OwsLO",
        "OwsLO",
        "OssLO",
        ".OLO.",
        "..O..",
    ], {"O": ("cream", 1), "w": ("cream", 4), "s": ("cream", 3), "L": ("cream", 2)})
    # the crank: an arm out to the right, a handle down
    grid(a, 12, 13, [
        "OOO.",
        "SSSO",
        "OOSO",
        "..SO",
        "..SO",
        ".OrO",
        ".OrO",
        "..O.",
    ], {"O": ("silver", 0), "S": ("silver", 4), "r": ("fruit", 3)})
    shine(a, (3, 13))
    return a


def oil_maker():
    """A grey millstone on a wooden base, an iron axle with a cross handle on top, a spout
    dripping gold into a cup on the ground."""
    a = new()
    block(a, 0, 21, 11, 31, "hair", depth=1)
    spans(a, [(3, 9), (1, 11), (0, 12), (0, 12), (1, 11), (0, 12), (0, 12), (0, 12), (1, 11)],
          "stone", y0=12)
    fill(a, 5, 5, 7, 13, "silver", 4)
    fill(a, 2, 4, 11, 5, "silver", 5)
    finish(a)
    line(a, [(7, 6), (7, 12)], "silver", 2)
    # the millstone: a lit top face round the axle, a shaded rim below
    grid(a, 1, 13, [
        ".sLLLLLLLM.",
        "sLLLLLLLMMM",
        ".LLLLLLMMM.",
        "..DDDDDDD..",
    ], {"s": ("stone", 4), "L": ("stone", 4), "M": ("stone", 3), "D": ("stone", 2)})
    dots(a, [(5, 13), (7, 13)], "stone", 1)
    dots(a, [(5, 14), (6, 14), (7, 14)], "stone", 1)
    line(a, [(2, 18), (10, 18)], "stone", 2)
    # the base's plank seam
    line(a, [(1, 26), (10, 26)], "hair", 2)
    # the spout and the gold drip into the cup
    grid(a, 11, 22, [
        "OOO.",
        "SSgO",
        "OOOg",
        "...g",
    ], {"O": ("silver", 0), "S": ("silver", 4), "g": ("gold", 4)})
    grid(a, 11, 26, [
        "OOOOO",
        "OgggO",
        "OwssO",
        "OwsLO",
        ".OLO.",
        "OOOOO",
    ], {"O": ("cream", 0), "g": ("gold", 3), "w": ("cream", 4), "s": ("cream", 3), "L": ("cream", 2)})
    a[30, 11] = 0
    a[30, 15] = 0
    a[31, 11] = 0
    a[31, 15] = 0
    a[30, 12] = I("cream", 0)
    a[30, 14] = I("cream", 0)
    a[31, 12] = 0
    a[31, 14] = 0
    a[31, 13] = I("cream", 0)
    a[30, 13] = I("cream", 2)
    shine(a, (2, 13))
    return a


def preserves_jar():
    """A tall glass jar of red fruit, round shoulders, a cream cloth lid tied with string."""
    a = new()
    rows = [(4, 11), (4, 11), (3, 12), (2, 13)] + [(1, 14)] * 16 + [(2, 13), (3, 12)]
    spans(a, rows, "azure", y0=10)
    finish(a)
    # the fruit inside
    for y in range(14, 30):
        xs = [x for x in range(W) if a[y, x] and NAME[a[y, x]][1] > 0]
        xs = xs[1:-1] if len(xs) > 2 else xs
        st = round_steps(len(xs), 4)
        for i, x in enumerate(xs):
            a[y, x] = I("fruit", st[i] if y > 14 else 3)
    for x, y in ((4, 17), (9, 19), (6, 23), (11, 24), (4, 27), (8, 27)):
        dots(a, [(x, y)], "fruit", 4)
        dots(a, [(x + 1, y + 1)], "fruit", 1)
    # glass over the fruit at the shoulders
    line(a, [(5, 12), (10, 12)], "azure", 4)
    line(a, [(3, 13), (12, 13)], "azure", 3)
    # the cloth lid over the neck, tied
    grid(a, 2, 5, [
        "...OOOOOO...",
        "..OwwwssLO..",
        ".OwwssssLLO.",
        "OwsssssLLLDO",
        "OOrrrrrrrrOO",
        ".OsLsLsLsLO.",
        "..O.O.O.O...",
    ], {"O": ("linen", 0), "w": ("linen", 4), "s": ("linen", 3), "L": ("linen", 2),
        "D": ("linen", 1), "r": ("hair", 2)})
    a[11, 3] = 0
    a[11, 12] = 0
    # the glass shine down the left
    line(a, [(3, 15), (3, 20)], "azure", 4)
    shine(a, (3, 14), (3, 15))
    return a


def recycler():
    """A tall iron bin wider at the top, a rolled rim over a dark mouth, two bands and a green
    round arrow mark on the front."""
    a = new()
    rows = [(1, 14)] * 3 + [(2, 13)] * 9 + [(3, 12)] * 12
    spans(a, rows, "silver", kind=box_steps, y0=8)
    fill(a, 3, 29, 5, 31, "silver", 3)
    fill(a, 10, 29, 12, 31, "silver", 2)
    finish(a)
    # the rim and mouth
    row(a, 8, 2, 13, "silver", 5)
    line(a, [(2, 9), (13, 9)], "silver", 1)
    line(a, [(2, 10), (13, 10)], "silver", 3)
    for y in (13, 27):
        line(a, [(3, y), (12, y)], "silver", 2)
    # the arrow loop
    grid(a, 4, 15, [
        "..OOO...",
        ".OLLLOO.",
        "OLO..OLO",
        "OLO..LLLO",
        "OLO...LO",
        ".OLLLO..",
        "..OOO...",
        "........",
    ], {"O": ("leaf", 1), "L": ("leaf", 5)})
    shine(a, (3, 9))
    return a


def seed_maker():
    """A copper hopper full of green seeds over a wooden box with a seed drawer."""
    a = new()
    hop = []
    for k, y in enumerate(range(6, 16)):
        inset = 1 + k * 4 // 9
        hop.append((inset, 15 - inset))
    spans(a, hop, "amber", y0=6)
    block(a, 1, 16, 14, 31, "hair", depth=2)
    finish(a)
    # the seeds heaped in the hopper's mouth
    grid(a, 1, 4, [
        "....OOOOO.....",
        "..OOgGgGgOO...",
        "OOgGggGgggGgOO",
        "OLLLLLLLLLMMDO",
    ], {"O": ("leaf", 1), "g": ("leaf", 4), "G": ("leaf", 6), "L": ("amber", 4), "M": ("amber", 3),
        "D": ("amber", 2)})
    a[7, 1] = I("amber", 0)
    a[7, 14] = I("amber", 0)
    line(a, [(4, 11), (11, 11)], "amber", 2)
    # the drawer with a seed mark and a pull
    fill(a, 3, 21, 12, 27, "hair", 0)
    fill(a, 4, 22, 11, 26, "hair", 3)
    line(a, [(4, 22), (11, 22)], "hair", 4)
    grid(a, 6, 23, [".G..", "gGg.", ".g.."], {"G": ("leaf", 5), "g": ("leaf", 3)})
    dots(a, [(9, 24), (10, 24)], "gold", 4)
    line(a, [(2, 29), (13, 29)], "hair", 2)
    shine(a, (2, 6))
    return a


def worm_bin():
    """A low wooden crate of slats heaped with dark soil, a pink worm on top."""
    a = new()
    ellipse(a, 8, 19.5, 6.5, 3.2, "soil", 3)
    block(a, 0, 19, 15, 31, "hair", depth=2)
    finish(a)
    # the soil heap shading
    for y in range(16, 21):
        for x in range(W):
            if a[y, x] and NAME[a[y, x]][0] == "soil" and NAME[a[y, x]][1] > 0:
                a[y, x] = I("soil", 4 if x < 7 and y < 19 else 3 if x < 11 else 2)
    line(a, [(1, 21), (14, 21)], "hair", 0)
    # slats with dark gaps
    for y in (25, 28):
        line(a, [(1, y), (14, y)], "hair", 1)
    for x in (5, 10):
        line(a, [(x, 22), (x, 30)], "hair", 2)
    # the worm
    grid(a, 4, 15, [
        ".OO....",
        "OppO.O.",
        "OpPpOpO",
        ".OOpPpO",
        "...OOO.",
    ], {"O": ("linen", 0), "p": ("linen", 2), "P": ("linen", 3)})
    dots(a, [(2, 17)], "soil", 4)
    shine(a, (1, 20))
    return a


DRAW = {
    "machine-bee-house": bee_house,
    "machine-cask": cask,
    "machine-charcoal-kiln": charcoal_kiln,
    "machine-cheese-press": cheese_press,
    "machine-crystalarium": crystalarium,
    "machine-dehydrator": dehydrator,
    "machine-dye-vat": dye_vat,
    "machine-furnace": furnace,
    "machine-geode-crusher": geode_crusher,
    "machine-keg": keg,
    "machine-loom": loom,
    "machine-mayonnaise-machine": mayonnaise_machine,
    "machine-oil-maker": oil_maker,
    "machine-preserves-jar": preserves_jar,
    "machine-recycler": recycler,
    "machine-seed-maker": seed_maker,
    "machine-worm-bin": worm_bin,
}


def build():
    return {n: np.asarray(f(), np.uint8) for n, f in DRAW.items()}


def paste(built):
    """Write the 17 cells into art/placed/placed-machines-tall.png in place on the `home` palette."""
    with open(SHEET_JSON) as f:
        meta = json.load(f)
    cw, ch = meta["cell"]
    names = meta["names"]
    pal = px.variant_palette("home")
    sheet = np.array(Image.open(SHEET).convert("RGBA"))
    cols = sheet.shape[1] // cw
    for n, a in built.items():
        k = names.index(n)
        x, y = (k % cols) * cw, (k // cols) * ch
        sheet[y:y + ch, x:x + cw] = px.to_rgba(a, pal)
    Image.fromarray(sheet, "RGBA").save(SHEET, optimize=False)


if __name__ == "__main__":
    if "--write" in sys.argv and FROZEN:
        sys.exit("FROZEN since the IR15b2 hand pass: the 17 PNGs in art-source/placed-machines/tall/ "
                 "are the source, edited with px; --write refuses")
    built = build()
    with open(SHEET_JSON) as f:
        assert sorted(built) == sorted(json.load(f)["names"])
    if "--write" in sys.argv:
        os.makedirs(OUT, exist_ok=True)
        for n, a in built.items():
            px.write_indexed(a, os.path.join(OUT, n + ".png"))
        paste(built)
        print("wrote", len(built), "machines; pasted into placed-machines-tall.png")
    else:
        print("built", len(built), "(no --write)")
