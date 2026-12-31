#!/usr/bin/env python3
"""outfit-seed: the villagers' garments of note 121 (apron, overalls, vest, dress neckline).

Writes art-source/people/walk/<body>/outfit-<name>.png (the 64 by 108 layout of body.png) for
the pairs in OUTFITS (export_glimpse.py). Each cell is a frame 0 design, moved by the walk
bob of that cell's shirt and clipped to its shirt and trousers, so it stays in register.
Cloth is on the cloth ramp (recoloured to `outfitColour`); buttons and the pendant are fixed.
Also writes the overalls cut sheet, and for every body the small accessories of SMALL (cut
down from the shared acc sheets).
Re-running overwrites the sheets, so a hand pass must be made here.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

WALK = os.path.join(HERE, "walk")
C = {k: px.INDEX_OF[("cloth", k)] for k in range(6)}
LINE, HEM, BASE, LIGHT = C[1], C[2], C[3], C[4]


def rows(a, b):
    return range(a, b + 1)


def panel(cells, x0, x1, y0, y1, hem=True):
    """A filled piece: darker side edges and bottom row."""
    for y in rows(y0, y1):
        for x in rows(x0, x1):
            cells[(x, y)] = HEM if x in (x0, x1) else BASE
            if hem and y == y1:
                cells[(x, y)] = LINE


def put(cells, pts, v):
    for p in pts:
        cells[p] = v


def apron(row, bib_top, waist, hem):
    """Front bib and skirt, crossed straps and a tie behind, a front strip from the side."""
    c = {}
    if row == "down":
        put(c, [(x, y) for x in (5, 10) for y in rows(22, bib_top - 1)], BASE)
        panel(c, 5, 10, bib_top, waist - 1, hem=False)
        put(c, [(x, bib_top) for x in rows(6, 9)], LIGHT)
        panel(c, 4, 11, waist, hem)
        put(c, [(x, waist) for x in rows(4, 11)], HEM)
    elif row == "up":
        put(c, [(5, 22), (10, 22), (6, 23), (9, 23), (7, 24), (8, 24)], BASE)
        put(c, [(x, waist) for x in rows(4, 11)], BASE)
        put(c, [(7, waist + 1), (8, waist + 1)], HEM)
    else:
        for y in rows(bib_top, hem):
            c[("front", y, 0)] = LINE if y == hem else HEM
            c[("front", y, 1)] = LINE if y == hem else BASE
            if y >= waist:
                c[("front", y, 2)] = LINE if y == hem else BASE
        put(c, [(x, waist) for x in rows(4, 11)], HEM)
    return c


def legs(row, shirt, trousers, f):
    """Overall trousers for one cell: hips without the body's skirt flare, then two legs."""
    at = (slice(0, 36), slice(f * 16, f * 16 + 16))
    cloth, low = shirt[at], trousers[at]
    stand = shirt[:36, :16] if row != "right" else shirt[:, f * 0:16]
    waist = 26 + top(cloth) - top(stand)
    fill = np.zeros_like(cloth)
    feet = [int(x) for x in np.nonzero(low[32])[0]]
    if row == "right":
        cols = feet or list(range(5, 11))
        spread = min(cols) < 5 or max(cols) > 10
        for y in range(waist, 30):
            fill[y, 5:11] = BASE
        for x in (range(4, 12) if spread else range(5, 11)):
            if not (spread and x in (7, 8)):
                fill[30, x] = BASE
        fill[31, cols] = BASE
    else:
        for y in range(waist, 29):
            fill[y, 4:12] = BASE
        fill[29, 3:13] = BASE
        for y in (30, 31):
            fill[y, 3:7] = fill[y, 9:13] = BASE
        fill[29, 7:9] = HEM
    fill[32, feet] = BASE
    # darker outer edges, a waist seam
    edge = fill != 0
    edge[:, 1:-1] &= ~((fill[:, :-2] != 0) & (fill[:, 2:] != 0))
    fill[edge] = HEM
    fill[waist][fill[waist] == BASE] = HEM
    # everything else of the body's lower garment is cut away
    cut = np.where((np.arange(36)[:, None] > waist) & (fill == 0) & ((cloth | low) != 0), C[0], 0)
    return fill, cut.astype(cloth.dtype)


def overalls(row):
    """Bib and straps with a yellow button each."""
    c = {}
    button = px.INDEX_OF[("gold", 3)]
    if row == "down":
        put(c, [(x, y) for x in (5, 10) for y in (22, 23)], BASE)
        panel(c, 5, 10, 24, 25, hem=False)
        put(c, [(5, 24), (10, 24)], button)
    elif row == "up":
        put(c, [(5, 22), (10, 22), (6, 23), (9, 23), (7, 24), (8, 24)], BASE)
        panel(c, 5, 10, 25, 25, hem=False)
    else:
        for y in rows(24, 25):
            c[("front", y, 0)] = HEM
            c[("front", y, 1)] = BASE
        put(c, [(8, 23), (9, 23)], BASE)
    return c


def vest(row):
    """A waistcoat over the shirt: open at the front, whole behind."""
    c = {}
    if row == "down":
        panel(c, 4, 6, 22, 27)
        panel(c, 9, 11, 22, 27)
    elif row == "up":
        panel(c, 4, 11, 22, 27)
    else:
        for y in rows(22, 27):
            for n in (0, 1):
                c[("front", y, n)] = LINE if y == 27 else BASE
                c[("back", y, n)] = LINE if y == 27 else HEM if n == 0 else BASE
    return c


def dress(row):
    """The neckline of a dress (the shirt and trousers colours make the dress itself)."""
    c = {}
    green, dark = px.INDEX_OF[("leaf", 3)], px.INDEX_OF[("leaf", 2)]
    if row == "down":
        put(c, [(5, 16), (10, 16), (6, 17), (9, 17)], BASE)
        put(c, [(7, 18), (8, 18)], green)
        put(c, [(7, 19), (8, 19)], dark)
    elif row == "right":
        c[("front", 16, 0)] = BASE
        c[("front", 17, 0)] = BASE
    return c


DESIGNS = {
    ("halfling-f", "apron"): lambda r: apron(r, 24, 26, 30),
    ("halfling-m", "apron"): lambda r: apron(r, 24, 27, 31),
    ("dwarf-f", "apron"): lambda r: apron(r, 24, 27, 30),
    ("halfling-f", "overalls"): overalls,
    ("dwarf-m", "vest"): vest,
    ("elf-f", "dress"): dress,
}


def top(cell):
    return int(np.nonzero(cell.any(axis=1))[0][0])


def sheet(body, design):
    shirt = px.read_indexed(os.path.join(WALK, body, "shirt.png"))
    legs = px.read_indexed(os.path.join(WALK, body, "trousers.png"))
    out = np.zeros_like(shirt)
    for r, row in enumerate(("down", "right", "up")):
        base = top(shirt[r * 36:r * 36 + 36, 0:16])
        cells = design(row)
        for f in range(4):
            at = (slice(r * 36, r * 36 + 36), slice(f * 16, f * 16 + 16))
            cloth, mask = shirt[at], (shirt[at] != 0) | (legs[at] != 0)
            dy = top(cloth) - base
            for key, v in cells.items():
                if len(key) == 3:  # counted in from the front or back edge of the row
                    side, y, n = key
                    xs = np.nonzero(mask[y + dy])[0]
                    if n >= len(xs):
                        continue
                    x, y = int(xs[-1 - n] if side == "front" else xs[n]), y + dy
                else:
                    x, y = key[0], key[1] + dy
                if y < 36 and mask[y, x]:
                    out[at][y, x] = v
    return out


def overalls_sheets(body):
    """The overalls with trouser legs, and the cut sheet drawn (erasing) before them."""
    shirt = px.read_indexed(os.path.join(WALK, body, "shirt.png"))
    low = px.read_indexed(os.path.join(WALK, body, "trousers.png"))
    out, cut = sheet(body, overalls), np.zeros_like(shirt)
    for r, row in enumerate(("down", "right", "up")):
        band = slice(r * 36, r * 36 + 36)
        for f in range(4):
            at = (band, slice(f * 16, f * 16 + 16))
            fill, cut[at] = legs(row, shirt[band], low[band], f)
            out[at] = np.where(fill != 0, fill, out[at])
    return out, cut


# Smaller accessories, cut down from the shared ones, for every body.
def small(body, source, keep):
    a = px.read_indexed(os.path.join(WALK, body, f"acc-{source}.png"))
    out = np.zeros_like(a)
    for r in range(3):
        for f in range(4):
            at = (slice(r * 36, r * 36 + 36), slice(f * 16, f * 16 + 16))
            ys, xs = np.nonzero(a[at])
            if len(ys) == 0:
                continue
            for y, x in keep(r, [(int(y), int(x)) for y, x in zip(ys, xs)]):
                out[at][y, x] = a[at][y, x]
    return out


def stud(r, pts):
    """One pixel at each ear; nothing from behind."""
    if r == 2:
        return []
    sides = [[p for p in pts if p[1] < 8], [p for p in pts if p[1] >= 8]]
    return [min(s) for s in sides if s]


def few_freckles(r, pts):
    """Two freckles from the front, two from the side."""
    lowest = sorted(pts, key=lambda p: (-p[0], -p[1]))
    if r:
        return lowest[:2]
    y = sorted(y for y, _ in pts)[len(pts) // 2]
    cheek = [p for p in pts if p[0] == y]
    return [min(cheek, key=lambda p: p[1]), max(cheek, key=lambda p: p[1])]


def thin(r, pts):
    """Sideburns one pixel wide: the column of each side nearest the ear."""
    if r:
        x0 = min(x for _, x in pts)
        return [p for p in pts if p[1] == x0]
    lo = min(x for _, x in pts)
    hi = max(x for _, x in pts)
    return [p for p in pts if p[1] in (lo, hi)]


SMALL = {"earring-stud": ("earring", stud), "freckles-few": ("freckles", few_freckles),
         "sideburns-thin": ("sideburns", thin)}
BODIES = [f"{p}-{s}" for p in ("human", "elf", "wizard", "halfling", "dwarf") for s in "mf"]
BODIES += ["halfling-child-m", "halfling-child-f"]


if __name__ == "__main__":
    for body in BODIES:
        for name, (source, keep) in SMALL.items():
            px.write_indexed(small(body, source, keep), os.path.join(WALK, body, f"acc-{name}.png"))
    for (body, name), design in DESIGNS.items():
        path = os.path.join(WALK, body, f"outfit-{name}.png")
        if name == "overalls":
            pic, cut = overalls_sheets(body)
            px.write_indexed(cut, os.path.join(WALK, body, "outfit-overalls-cut.png"))
        else:
            pic = sheet(body, design)
        px.write_indexed(pic, path)
        print("wrote", os.path.relpath(path, HERE))
