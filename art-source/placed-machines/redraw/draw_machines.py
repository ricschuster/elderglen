"""IR15a: the 25 placed machines of `art/placed/placed-machines.png` redrawn by the icon drawing
rules (note 115). Each picture is both the world object (one tile, drawn from the tile's bottom
centre) and the backpack icon, so it is a solid object seen a little from above (a lit top face
and a front face), lit from the top left in four bands, outlined in the darkest step of its own
material, standing on the bottom row of the cell, about 12 to 14 px wide and 13 to 15 tall.

Materials from the home palette: wood (`siding`, frames in `post`), stone and brick (`stone`,
`roof`), dark iron (`silver`), copper (`amber`), glass (`azure` with a `cream` shine). One bold
silhouette per machine and one detail that names it (the keg's tap, the jar's fruit, the
furnace's glowing mouth...). `machine-ready` is the done mark drawn over a machine on the same
tile: a small gold-starred bubble in the top 6 rows. The tappers are small (about 8 px) and sit
mid cell, as the tree trunk is drawn under them.

Built on the IR5 shape kit through the misc redraw (`shapes`, `box`, `lines_on`, `P`, `R`,
`poly`, `ell`, `I`, `px`).

FROZEN since the shape pass (IR15a2, 2026-12-08, which redrew ten machines here and hand fixed
six with hand_ir15a2.py): the 25 PNGs and their cells in placed-machines.png are the source,
edited with px; --write refuses. Before the freeze, --write wrote
art-source/placed-machines/<name>.png and pasted the 25 cells into art/placed/placed-machines.png
in place (index 0 transparent; placed-machines.json unchanged).

    python3 art-source/placed-machines/redraw/draw_machines.py [--write]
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
from draw_misc import I, P, R, box, ell, lines_on, poly, px, shapes, tube  # noqa: E402

SHEET = os.path.join(ROOT, "art", "placed", "placed-machines.png")
SHEET_JSON = os.path.join(ROOT, "art", "placed", "placed-machines.json")
FROZEN = True  # since the shape pass (IR15a2): the PNGs are the source, edited with px

# ---- materials (ramp, outline, shadow, mid, light, shine) ----
WOOD = R("siding", 1, 2, 3, 4, 5)
PALE = R("siding", 2, 3, 4, 5, 6)
POST = R("post", 0, 1, 2, 3, 4)
IRON = R("silver", 0, 1, 2, 3, 4)
DARK = R("silver", 0, 1, 1, 2, 3)
STONE = R("stone", 0, 1, 2, 3, 4)
DSTONE = R("stone", 0, 1, 1, 2, 3)
BRICK = R("roof", 0, 1, 2, 3, 4)
CLAY = R("wall", 0, 1, 2, 3, 4)
TILE = R("fruit", 0, 1, 2, 3, 4)
COPPER = R("amber", 0, 1, 2, 3, 4)
GLASS = R("azure", 1, 2, 3, 4, 4)
CREAM = R("cream", 0, 2, 3, 4, 4)
SOIL = R("soil", 0, 1, 2, 3, 4)
WICKER = R("thatch", 2, 3, 4, 5, 6)
GOLD = R("gold", 0, 1, 2, 3, 4)
FRUIT = R("fruit", 0, 1, 2, 3, 4)
PAINT = R("sage", 0, 1, 2, 3, 4)
DYE = R("root", 0, 1, 2, 3, 4)


def dot(a, pts, ramp, step):
    for x, y in pts:
        a[y, x] = I(ramp, step)
    return a


def rect(x0, y0, x1, y1):
    return poly((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def flat(shape, ramp, step, **kw):
    return P(shape, ramp, flat=step, **kw)


# ---- the 25 ----

def garden_pot():
    """A terracotta clay pot drawn as a role map: a thick rolled rim seen a little from above round
    dark soil, the sides tapering in to a narrower foot (the crop draws over it)."""
    rows = [
        "", "", "", "", "",
        ".....OOOOOOO....",
        "...OSLLLLLLMDO..",
        "...OLsssusssDO..",
        "...OSLLLLLLMDO..",
        "...OLMMMMMMDDO..",
        "....ODDDDDDDO...",
        "....OLLMMMMDO...",
        ".....OLMMMDO....",
        ".....OMMMDDO....",
        "......OOOOO.....",
    ]
    key = {"O": ("amber", 0), "D": ("amber", 1), "M": ("amber", 2), "L": ("amber", 3), "S": ("amber", 4),
           "s": ("soil", 0), "u": ("soil", 2)}
    a = np.zeros((16, 16), np.uint8)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = I(*key[ch])
    return np.roll(a, 1, axis=0)


def bee_house():
    """A pale wooden hive box on two short legs under a pitched red roof that overhangs it, a dark
    entry slit over a little landing board, and one bee beside it."""
    a = shapes(
        flat(rect(4, 13.5, 5.5, 16), POST, 2), flat(rect(10, 13.5, 11.5, 16), POST, 1),
        *box(3, 7, 9, 6.5, 1.5, ("siding", 2), top=6, front=5, side=4),
        P(poly((1, 9), (7.5, 1.5), (8, 1.5), (8, 9)), TILE, flat=3),
        P(poly((8, 1.5), (8.5, 1.5), (15, 9), (8, 9)), TILE, flat=2),
    )
    lines_on(a, [([(6, 12), (9, 12)], ("siding", 0)), ([(5, 13), (10, 13)], ("siding", 6))])
    dot(a, [(7, 3), (6, 4), (5, 5)], "fruit", 4)
    dot(a, [(14, 11)], "gold", 4)
    dot(a, [(15, 11)], "silver", 0)
    return a


def cask():
    """A barrel lying on its side on a little post cradle: a bulging body lit along its top, iron
    hoops round it and a ringed round head at the left end."""
    a = shapes(
        flat(rect(3, 12, 6, 16), POST, 2), flat(rect(10, 12, 13, 16), POST, 1),
        P(ell(9, 8.5, 6.3, 4.6), WOOD),
        P(ell(3.6, 8.5, 2.3, 4.2), PALE),
    )
    for x in (7, 11):
        for y in range(4, 14):
            if a[y, x] and a[y, x] != I("siding", 1):
                a[y, x] = I("silver", 3 if y < 7 else 2 if y < 10 else 1)
    dot(a, [(3, 7), (3, 8), (3, 9), (4, 8)], "siding", 3)
    dot(a, [(3, 6)], "siding", 6)
    return a


def charcoal_kiln():
    """A dark stone dome on a stone ring, a stub vent on top, a red glow in its arched mouth."""
    a = shapes(
        flat(rect(7, 1, 10, 4), DSTONE, 2),
        P(ell(8, 12.5, 6.6, 9.3), DSTONE, clip=(0, 0, 16, 13)),
        P(rect(1.5, 12, 14.5, 16), STONE, bands=(0.7, 0.2, -0.2)),
        P(poly((5.5, 16), (5.5, 11), (8, 8.5), (10.5, 11), (10.5, 16)), R("wall", 0, 1, 2, 3, 4)),
    )
    dot(a, [(7, 1), (8, 1)], "stone", 3)
    dot(a, [(7, 12), (8, 12), (7, 13), (8, 13)], "wall", 4)
    dot(a, [(8, 11), (7, 14), (8, 14)], "wall", 3)
    lines_on(a, [([(3, 7), (5, 7)], ("stone", 0)), ([(10, 5), (12, 5)], ("stone", 0)),
                 ([(11, 9), (13, 9)], ("stone", 0))])
    return a


def cheese_press():
    """A post frame with a crossbeam, an iron screw and T handle on top, and a pale cheese wheel
    under the press plate."""
    a = shapes(
        flat(rect(2, 3, 4, 15), POST, 3), flat(rect(12, 3, 14, 15), POST, 1),
        P(rect(1, 3, 15, 5.5), POST, bands=(0.6, 0.1, -0.4)),
        P(rect(1, 13.5, 15, 16), POST, bands=(0.6, 0.1, -0.4)),
        P(rect(7, 0.5, 9, 8.5), IRON),
        P(rect(4, 0, 12, 1.6), IRON),
        P(rect(4, 8, 12, 9.6), IRON),
        P(ell(8, 11.6, 4.8, 2.3), CREAM),
    )
    for y in (5, 7):
        dot(a, [(7, y)], "silver", 1)
    dot(a, [(7, 6), (7, 4)], "silver", 4)
    dot(a, [(5, 11)], "cream", 4)
    return a


def crystalarium():
    """A glass dome on a dark iron base, a purple crystal standing inside, a white shine."""
    a = shapes(
        *box(2, 11, 11, 3.5, 1.5, ("silver", 0), top=3, front=2, side=1),
        P(ell(8, 11.5, 5.4, 9.5), GLASS, clip=(0, 0, 16, 12), bands=(0.7, 0.25, -0.2)),
    )
    for x, y0 in ((7, 5), (8, 4), (9, 6)):
        for y in range(y0, 11):
            a[y, x] = I("root", 4 if x == 7 else 3 if x == 8 else 2)
    dot(a, [(8, 4)], "root", 5)
    dot(a, [(6, 10), (10, 10)], "root", 1)
    dot(a, [(5, 4), (4, 6), (4, 7)], "cream", 4)
    return a


def dehydrator():
    """A tall slatted wooden cabinet on feet, open racks of round orange and red fruit slices."""
    a = shapes(
        flat(rect(3, 14, 5, 16), POST, 1), flat(rect(11, 14, 13, 16), POST, 1),
        *box(2, 1, 10, 12.5, 2, ("siding", 1), top=5, front=4, side=2),
    )
    for y in range(4, 12):
        for x in range(3, 12):
            a[y, x] = I("siding", 1)
    for y in (6, 9, 12):
        lines_on(a, [([(3, y), (11, y)], ("siding", 5))])
    for row, y in enumerate((4, 7, 10)):
        for col, x in enumerate((3, 6, 9)):
            hue = "amber" if (row + col) % 2 == 0 else "fruit"
            dot(a, [(x, y)], hue, 4)
            dot(a, [(x + 1, y), (x, y + 1)], hue, 3)
            dot(a, [(x + 1, y + 1)], hue, 2)
    dot(a, [(2, 4), (2, 5)], "siding", 6)
    return a


def dye_vat():
    """A round wooden tub (a top ellipse, two iron bands curving round its front), brimming with
    bright blue dye, a gold cloth dipped over the rim."""
    a = shapes(
        P(poly((1.5, 7.5), (14.5, 7.5), (13.5, 14), (2.5, 14)), WOOD),
        P(ell(8, 13.6, 5.6, 2.2), WOOD, clip=(0, 13, 16, 16)),
        P(ell(8, 7.2, 7, 2.8), PALE, bands=(0.6, 0.2, -0.2)),
        P(ell(8, 7.3, 5.4, 1.7), R("azure", 1, 2, 3, 4, 4), outline=False, bands=(0.6, 0.2, -0.6)),
    )
    for base in (10, 13):
        for x in range(1, 15):
            y = base + round(1.2 * (1 - ((x - 7.5) / 6.5) ** 2))
            if 0 <= y < 16 and a[y, x] and a[y, x] != I("siding", 1):
                a[y, x] = I("silver", 3 if x < 6 else 2 if x < 11 else 1)
    dot(a, [(5, 7), (6, 7)], "azure", 4)
    for y in range(6, 12):
        dot(a, [(10, y)], "gold", 4 if y < 8 else 3)
        dot(a, [(11, y)], "gold", 2)
    dot(a, [(10, 12), (11, 12)], "azure", 2)
    dot(a, [(12, 7), (12, 8), (12, 9), (12, 10), (12, 11)], "gold", 0)
    return a


def furnace():
    """A tall brick stack on a stone base, a stub chimney, an orange glowing mouth with a gold
    heart."""
    a = shapes(
        flat(rect(9, 0, 12, 3), STONE, 2),
        *box(2, 2, 10, 13, 2, ("roof", 0), top=4, front=3, side=1),
        P(rect(1.5, 12.5, 14.5, 16), STONE, bands=(0.7, 0.2, -0.2)),
        P(poly((4, 12.5), (4, 9), (5.5, 7.5), (8.5, 7.5), (10, 9), (10, 12.5)), R("wall", 0, 1, 3, 4, 5)),
    )
    for y in (6, 9):
        lines_on(a, [([(3, y), (11, y)], ("roof", 2))])
    dot(a, [(5, 5), (9, 5), (3, 8), (11, 8)], "roof", 2)
    dot(a, [(6, 10), (7, 10), (8, 10), (7, 11)], "gold", 4)
    dot(a, [(9, 1), (10, 1)], "stone", 3)
    return a


def geode_crusher():
    """An iron hopper on a squat iron body, two rows of pale steel jaws biting at the front."""
    a = shapes(
        *box(2.5, 8, 10, 6.5, 1.5, ("silver", 0), top=3, front=2, side=1),
        P(poly((1, 1.5), (15, 1.5), (12, 8.5), (4, 8.5)), IRON, bands=(0.5, 0.1, -0.3)),
        flat(rect(3, 1.5, 13, 3), DARK, 1, outline=False),
        flat(rect(4.5, 10, 10.5, 13.5), DARK, 0, outline=False),
    )
    dot(a, [(4, 10), (6, 10), (8, 10), (10, 10)], "silver", 4)
    dot(a, [(5, 10), (7, 10), (9, 10)], "silver", 3)
    dot(a, [(5, 13), (7, 13), (9, 13)], "silver", 3)
    dot(a, [(4, 13), (6, 13), (8, 13), (10, 13)], "silver", 2)
    dot(a, [(7, 11), (7, 12)], "root", 3)
    return a


def keg():
    """An upright banded barrel: a lit lid, a bulging body with plank lines, two iron bands and a
    lit copper tap at the front."""
    a = shapes(
        P(poly((3, 3), (13, 3), (14.5, 7), (14.5, 12), (13, 16), (3, 16), (1.5, 12), (1.5, 7)), WOOD,
          bands=(0.75, 0.3, -0.25)),
        P(ell(8, 3.2, 5, 2.2), PALE, bands=(0.5, 0.0, -0.5)),
    )
    for y in (6, 13):
        for x in range(1, 15):
            if a[y, x] and a[y, x] != I("siding", 1):
                a[y, x] = I("silver", 4 if x < 4 else 3 if x < 8 else 2 if x < 12 else 1)
    lines_on(a, [([(4, 7), (4, 12)], ("siding", 2)), ([(11, 7), (11, 12)], ("siding", 2))])
    dot(a, [(6, 9)], "amber", 0)
    dot(a, [(7, 9), (8, 8)], "amber", 4)
    dot(a, [(8, 9), (9, 9)], "amber", 3)
    dot(a, [(7, 8)], "amber", 1)
    dot(a, [(9, 10)], "amber", 2)
    dot(a, [(9, 11)], "amber", 1)
    dot(a, [(7, 10), (8, 10)], "siding", 1)
    return a


def loom():
    """An upright post frame with a top beam, red and blue warp threads, woven cloth rolling onto
    the lower beam."""
    a = shapes(
        flat(rect(2, 1, 4, 16), POST, 3), flat(rect(12, 1, 14, 16), POST, 1),
        P(rect(1, 1, 15, 3.5), POST, bands=(0.6, 0.1, -0.4)),
        P(rect(4, 7, 12, 11), R("cloth", 1, 2, 3, 4, 5), bands=(0.6, 0.2, -0.3)),
        P(rect(1, 10.5, 15, 13), POST, bands=(0.6, 0.1, -0.4)),
    )
    for x in range(4, 12):
        c = ("azure", 3) if x % 2 == 0 else ("gold", 3)
        lines_on(a, [([(x, 4), (x, 6)], c)])
    dot(a, [(5, 8), (7, 8), (9, 8)], "cloth", 5)
    dot(a, [(4, 15), (13, 15)], "post", 0)
    return a


def mayonnaise_machine():
    """An upright sage-painted churn: a slightly tapered barrel body with a lid and knob, a crank
    handle on its right side and a white egg mark on the front."""
    a = shapes(
        P(poly((3.5, 5), (11.5, 5), (12.5, 15.5), (2.5, 15.5)), PAINT, bands=(0.75, 0.3, -0.25)),
        P(ell(7.5, 5, 4.6, 1.8), PAINT, bands=(0.4, -0.1, -0.6)),
        P(rect(6.5, 1.5, 8.5, 4.5), POST),
        P(rect(12, 8, 15, 9.8), IRON),
        P(rect(13.5, 3, 15.5, 9.5), IRON),
        P(rect(13, 2, 16, 4), POST),
    )
    for y in (7, 14):
        for x in range(2, 13):
            if a[y, x] and a[y, x] != I("sage", 0):
                a[y, x] = I("sage", 1)
    egg = shapes(P(ell(7.3, 10.6, 2.5, 3.0), CREAM))
    a[egg > 0] = egg[egg > 0]
    dot(a, [(6, 9)], "cream", 4)
    return a


def oil_maker():
    """A stone block press with a wooden lever on a post on top, one gold drip from a copper spout
    falling into a small cup at the front."""
    a = shapes(
        *box(1.5, 6.5, 11, 6.5, 2, ("stone", 0), top=4, front=3, side=1),
        P(rect(9.5, 2.5, 11.5, 7.5), POST),
        P(poly((1, 6.5), (14.5, 1), (15, 3), (1.5, 8.2)), PALE, bands=(0.3, -0.1, -0.5)),
        P(rect(6, 9.5, 9.5, 11), COPPER),
        P(poly((4.5, 12.5), (10.5, 12.5), (10, 16), (5, 16)), CREAM),
    )
    dot(a, [(8, 11), (8, 12)], "gold", 4)
    dot(a, [(6, 13), (7, 13), (9, 13)], "gold", 3)
    dot(a, [(8, 13)], "gold", 4)
    dot(a, [(6, 9)], "amber", 4)
    return a


def preserves_jar():
    """A big glass jar, red fruit preserve inside, a cream cloth lid tied on with red string."""
    a = shapes(
        P(poly((4.5, 3), (11.5, 3), (13.5, 6), (13.5, 14), (12, 16), (4, 16), (2.5, 14), (2.5, 6)), GLASS,
          bands=(0.8, 0.3, -0.3)),
        P(poly((3.5, 8), (12.5, 8), (12.5, 14), (11.5, 15), (4.5, 15), (3.5, 14)), FRUIT, outline=False),
        P(ell(8, 2.6, 4.6, 2.2), CREAM),
    )
    lines_on(a, [([(4, 4), (12, 4)], ("cloth", 2))])
    dot(a, [(4, 7), (4, 8), (4, 9), (4, 10), (5, 6)], "cream", 4)
    dot(a, [(6, 9), (9, 11)], "fruit", 4)
    dot(a, [(3, 5)], "cloth", 3)
    return a


def machine_ready():
    """The done mark: a round cream bubble with a gold four-point star, in the top 6 rows only."""
    a = shapes(P(ell(8, 3, 3.9, 3.05), CREAM, bands=(0.6, 0.1, -0.5)))
    dot(a, [(8, 1), (7, 2), (8, 2), (9, 2), (6, 3), (7, 3), (8, 3), (9, 3), (10, 3), (7, 4), (8, 4),
            (9, 4)], "gold", 3)
    dot(a, [(8, 2), (7, 3), (8, 3)], "gold", 4)
    dot(a, [(9, 4), (10, 3), (8, 1)], "gold", 2)
    dot(a, [(8, 4)], "gold", 1)
    a[6:] = 0
    return a


def recycler():
    """A dark iron bin with a lid lip, a green turning arrow on its front."""
    a = shapes(
        P(poly((2.5, 5), (13.5, 5), (13, 16), (3, 16)), DARK, bands=(0.6, 0.2, -0.2)),
        P(rect(1.5, 3, 14.5, 5.5), IRON, bands=(0.5, 0.0, -0.4)),
    )
    ring = [(6, 8), (7, 8), (8, 8), (9, 9), (9, 10), (9, 11), (8, 12), (7, 12), (6, 12), (5, 11),
            (5, 10)]
    dot(a, ring, "crop", 5)
    dot(a, [(5, 9), (4, 10), (6, 9), (4, 9)], "crop", 5)
    dot(a, [(10, 10), (8, 9)], "crop", 4)
    return a


def seed_maker():
    """A wooden box under a wide copper hopper full of green seeds, a tray of seeds at the front."""
    a = shapes(
        *box(2, 8, 10, 6.5, 2, ("siding", 1), top=5, front=4, side=2),
        P(poly((0.5, 1.5), (15.5, 1.5), (10.5, 8.5), (5.5, 8.5)), COPPER, bands=(0.5, 0.1, -0.3)),
        flat(ell(8, 2.6, 6.2, 1.5), R("soil", 0, 0, 0, 0, 0), 1, outline=False),
        P(rect(4, 12, 10, 14.5), POST),
    )
    dot(a, [(4, 2), (6, 3), (8, 2), (10, 3), (12, 2), (7, 2), (11, 2)], "crop", 5)
    dot(a, [(5, 2), (9, 3), (11, 3)], "crop", 3)
    dot(a, [(5, 12), (7, 12), (9, 12), (6, 13), (8, 13)], "crop", 5)
    dot(a, [(6, 12), (8, 12)], "crop", 3)
    return a


def worm_bin():
    """A low wide plank crate full of dark soil, a pink worm curling on top."""
    a = shapes(
        *box(1, 8, 12, 6, 2.5, ("siding", 1), top=5, front=4, side=2),
        flat(poly((2.5, 9), (4, 7.5), (13, 7.5), (12, 9)), SOIL, 1, outline=False),
    )
    lines_on(a, [([(2, 12), (12, 12)], ("siding", 2))])
    dot(a, [(5, 8), (6, 7), (7, 7), (8, 8), (9, 8)], "skin", 4)
    dot(a, [(10, 7)], "skin", 3)
    dot(a, [(11, 8), (4, 7)], "soil", 3)
    return a


def shellfish_pot(ready=False):
    """A rounded wicker trap cage of crossed light and dark strands, a dark funnel ring on its left
    end, a red and cream cork float tied to it by a short rope; ready, a red claw pokes out of the
    top."""
    a = shapes(
        P(poly((4, 7.5), (14, 7.5), (15.5, 9.5), (15.5, 14), (14, 16), (4, 16), (2.5, 14), (2.5, 9.5)),
          WICKER, bands=(0.6, 0.2, -0.3)),
    )
    for y in range(8, 15):
        for x in range(3, 15):
            if a[y, x] and a[y, x] != I("thatch", 2):
                lit = 1 if (x + y) < 20 else 0
                if (x + y) % 3 == 0 or (x - y) % 3 == 0:
                    a[y, x] = I("thatch", 3 + lit)
                else:
                    a[y, x] = I("thatch", 5 + lit)
    ring = shapes(P(ell(5.5, 11.5, 2.3, 2.3), R("thatch", 1, 2, 2, 2, 2), flat=1))
    a[ring > 0] = ring[ring > 0]
    dot(a, [(5, 11), (6, 11), (5, 12), (6, 12)], "thatch", 0)
    float_ = shapes(P(ell(3.5, 3.6, 2.9, 2.6), R("cloth", 1, 2, 3, 4, 5)))
    a[float_ > 0] = float_[float_ > 0]
    dot(a, [(1, 4), (2, 4), (3, 4), (4, 4), (5, 4)], "cream", 4)
    dot(a, [(4, 4), (5, 4)], "cream", 3)
    dot(a, [(5, 6), (6, 7)], "linen", 2)
    if ready:
        dot(a, [(10, 2), (12, 2), (10, 3), (12, 3), (10, 4), (11, 4), (12, 4), (11, 5), (11, 6)], "fruit", 3)
        dot(a, [(10, 2), (10, 3)], "fruit", 4)
        dot(a, [(9, 2), (9, 3), (13, 2), (13, 3), (9, 4), (13, 4), (10, 5), (12, 5), (10, 6), (12, 6)],
            "fruit", 0)
        dot(a, [(10, 1), (12, 1)], "fruit", 0)
        a[2:4, 11] = 0
    return a


def sprinkler():
    """A short copper stem in a soil mound, a round copper head with one nozzle."""
    a = shapes(
        P(ell(8, 15, 4, 1.6), SOIL, clip=(0, 0, 16, 16)),
        P(rect(7, 8, 9, 15), COPPER),
        P(ell(8, 8, 3.2, 1.7), COPPER, bands=(0.5, 0.0, -0.4)),
        P(rect(7, 4.5, 9, 7), COPPER),
    )
    dot(a, [(7, 5)], "amber", 4)
    dot(a, [(8, 4), (7, 3)], "azure", 4)
    return a


def quality_sprinkler():
    """A bigger iron sprinkler: a thick stem in a wide mound, a wide head with four nozzles."""
    a = shapes(
        P(ell(8, 15, 6, 1.9), SOIL, clip=(0, 0, 16, 16)),
        P(rect(6.5, 7, 9.5, 15), IRON),
        P(ell(8, 7, 6.2, 2.2), IRON, bands=(0.5, 0.0, -0.4)),
        P(rect(1.5, 3, 4, 6), IRON), P(rect(12, 3, 14.5, 6), IRON),
        P(rect(5, 2, 7, 5.5), IRON), P(rect(9, 2, 11, 5.5), IRON),
    )
    dot(a, [(2, 3), (5, 2), (9, 2), (12, 3)], "azure", 4)
    dot(a, [(4, 6), (6, 6)], "silver", 4)
    return a


def tapper(heavy=False):
    """A spout and a hanging bucket on a trunk (the tree is drawn under it): small with a lit
    copper spout and a pale bucket, or bigger and iron banded for the heavy tapper; an amber drip
    from the spout."""
    if heavy:
        a = shapes(
            P(rect(6, 3.5, 11, 5.5), IRON),
            P(poly((3.5, 6.5), (12.5, 6.5), (12, 14), (4, 14)), WOOD),
            P(ell(8, 6.8, 4.5, 1.4), PALE, bands=(0.5, 0.0, -0.4)),
        )
        for y in (8, 12):
            for x in range(3, 13):
                if a[y, x] and a[y, x] != I("siding", 1):
                    a[y, x] = I("silver", 3 if x < 6 else 2 if x < 10 else 1)
        dot(a, [(10, 6)], "amber", 3)
        dot(a, [(10, 5)], "amber", 4)
    else:
        a = shapes(
            P(rect(6.5, 4, 11.5, 6), COPPER),
            P(poly((4.5, 7), (11.5, 7), (11, 14), (5, 14)), PALE),
            P(ell(8, 7.3, 3.6, 1.2), R("siding", 3, 5, 6, 7, 7), bands=(0.5, 0.0, -0.4)),
        )
        lines_on(a, [([(5, 11), (10, 11)], ("silver", 2))])
        dot(a, [(7, 4), (8, 4)], "amber", 4)
        dot(a, [(9, 4)], "cream", 4)
        dot(a, [(10, 7)], "amber", 4)
    return a


DRAW = {
    "garden-pot-placed": garden_pot,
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
    "machine-ready": machine_ready,
    "machine-recycler": recycler,
    "machine-seed-maker": seed_maker,
    "machine-worm-bin": worm_bin,
    "shellfish-pot": shellfish_pot,
    "shellfish-pot-ready": lambda: shellfish_pot(ready=True),
    "sprinkler-quality-sprinkler": quality_sprinkler,
    "sprinkler-sprinkler": sprinkler,
    "tapper-on-tree": tapper,
    "tapper-on-tree-heavy": lambda: tapper(heavy=True),
}


def build():
    return {n: np.asarray(f(), np.uint8) for n, f in DRAW.items()}


def paste(built):
    """Write the built cells into art/placed/placed-machines.png in place on the `home` palette."""
    sys.exit("retired since IR15b1: placed-machines.png is an 8 cell strip and the 17 machines are in "
             "placed-machines-tall.png (draw_machines_tall.py); this 25 cell paste would break both")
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
        sys.exit("FROZEN since the shape pass (IR15a2): the 25 PNGs and their cells in "
                 "placed-machines.png are the source, edited with px; --write refuses")
    built = build()
    with open(SHEET_JSON) as f:
        assert sorted(built) == sorted(json.load(f)["names"])
    if "--write" in sys.argv:
        for n, a in built.items():
            px.write_indexed(a, os.path.join(OUT, n + ".png"))
        paste(built)
        print("wrote", len(built), "machines; pasted into placed-machines.png")
    else:
        print("built", len(built), "(no --write)")
