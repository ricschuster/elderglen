#!/usr/bin/env python3
"""long-table-wing-seed: the Long Table's west granary wing (note 126, LT2).

Writes objects/long-table-wing-{ruined,restored}.png and their winter siblings, 80 by 112,
drawn in the Long Table's own kit (the shape pass helpers of long-table-shape-pass.py: rough
big blocks, stepped buttress, keystone, spread ivy, cut-block rubble; the hall's hip roof tiles).

The wing is a lower granary: wall 55 px, red tile roof (ridge 34 above the eave), a wide plank
loading door at cart height, two small high slit vents, a hoist beam and pulley under the
eave. The picture runs 22 px under the hall's west end so its roof meets the hall wall below
the corbel and the hall's west buttress is the joint. Anchor (80, 111): the bottom right,
which stands on the hall picture's pixel column 22 (hall left edge + 22), the same foot row.
Wall to wall the wing is 64 px (4 tiles); hall plus wing read about 20 tiles.
Ruined: the roof mostly fallen (bare rafters and ridge beam, fallen tiles), the door hanging
from one hinge, blocks and tiles on the ground, ivy. Restored: whole roof, the door shut and
barred, two sacks. Winter: drifted snow as the hall's (solid drift, white top row, soft
blue-shadow edge). Run from art-source/:
    python3 objects/long-table-wing-seed.py
Not frozen until LT2b: it overwrites the PNGs.
"""
import importlib.util
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402

_spec = importlib.util.spec_from_file_location("ltsp", os.path.join(HERE, "long-table-shape-pass.py"))
sp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sp)

FROZEN = False
I = px.INDEX_OF
RA, ST = sp.RA, sp.ST
W, H = 80, 112
RIDGE, EAVE = 22, 56
WT, BASE = EAVE + 1, H - 1
DOOR = (24, 49)  # door opening x range


def hole(x, y):
    """The collapsed roof: everything right of a ragged line, the left corner stands."""
    xl = 27 + 5 * math.sin(y * 0.33) + (y % 4) - (y - RIDGE) * 0.12
    return y > RIDGE + 5 and x > xl and not (y > EAVE - 6 and x > 66)


def door(c, ruined):
    x0, x1 = DOOR
    top = BASE - 38
    # relieving lintel: one long dressed block over the opening and the frame posts
    c.rect(x0 - 5, top - 8, x1 + 5, top - 2, "stone", 1)
    c.rect(x0 - 4, top - 7, x1 + 4, top - 3, "stone", 3)
    c.rect(x0 - 4, top - 7, x1 + 4, top - 7, "stone", 4)
    c.rect(x0 - 4, top - 4, x1 + 4, top - 3, "stone", 2)
    sp.LEDGES.append((x0 - 4, x1 + 4, top - 8, 2))
    for xx in (x0 - 3, x1 + 1):  # jamb posts
        c.rect(xx, top - 1, xx + 2, BASE, "post", 3)
        c.rect(xx, top - 1, xx, BASE, "post", 4)
        c.rect(xx + 2, top - 1, xx + 2, BASE, "post", 1)
    c.rect(x0 - 3, top - 1, x1 + 3, top - 1, "post", 1)
    c.rect(x0, top, x1, BASE, "stone", 0)
    c.rect(x0, top, x1, top + 1, "stone", 1)
    if not ruined:
        c.planks(x0, top, x1, BASE, "post", 3, 4, 1, pitch=5, vertical=True)
        for yy in (top + 7, BASE - 9):  # cross battens
            c.rect(x0, yy, x1, yy + 3, "post", 2)
            c.rect(x0, yy, x1, yy, "post", 3)
            c.rect(x0, yy + 3, x1, yy + 3, "post", 1)
        c.line(x0 + 1, BASE - 8, x1 - 1, top + 8, "post", 1)  # diagonal brace
        c.line(x0 + 1, BASE - 9, x1 - 1, top + 7, "post", 4)
        c.rect(x0, top + 8, x0 + 6, top + 9, "stone", 0)  # strap hinges
        c.rect(x1 - 6, top + 8, x1, top + 9, "stone", 0)
        c.rect(x0, BASE - 7, x0 + 6, BASE - 6, "stone", 0)
        c.rect(x1 - 6, BASE - 7, x1, BASE - 6, "stone", 0)
        c.rect(x0 + 11, top + 20, x0 + 13, top + 22, "stone", 1)  # the bar's iron staple
        c.rect(x0 + 11, top + 14, x1 - 11, top + 15, "post", 1)  # a bar across both leaves
        c.rect(x0 + 11, top + 13, x1 - 11, top + 13, "post", 3)
        c.rect(x0 + 12, BASE, x1 - 12, BASE, "stone", 3)  # the sill
    else:
        # the left leaf is gone; the right leaf hangs from its top hinge, its foot swung out
        for y in range(top, BASE - 2):
            t = (y - top) / (BASE - 2 - top)
            xa = int(x1 - 12 - 9 * t)
            xb = int(x1 - 9 * t)
            for xx in range(xa, xb + 1):
                u = xx - xa
                s = 1 if u in (0, 4, 9) else (4 if u == 1 else 3)
                c.put(xx, y, "post", s)
        c.rect(x1 - 12, top + 7, x1 - 3, top + 8, "post", 2)
        c.rect(x1 - 1, top + 8, x1, top + 9, "stone", 0)
        # a plank and the stump of the other hinge
        c.line(x0 + 2, BASE - 1, x0 + 15, BASE - 5, "post", 3)
        c.line(x0 + 2, BASE - 2, x0 + 15, BASE - 6, "post", 4)
        c.line(x0 + 2, BASE, x0 + 15, BASE - 4, "post", 1)
        c.rect(x0, top + 8, x0 + 2, top + 9, "stone", 0)


def wing(ruined, winter):
    del sp.LEDGES[:]
    sp.MODE["ivy"] = "bare" if winter else "leafy"
    c = mb.C(W, H, 91 if ruined else 92)
    rng = c.rng
    # roof, with its hole when ruined (dark backing first, tiles over it)
    if ruined:
        for y in range(RIDGE, EAVE + 1):
            for x in range(0, W):
                if hole(x, y):
                    c.put(x, y, "stone", 1 if (y < RIDGE + 8 or hole(x, y - 1) is False) else 0)
    mb.hip_roof(c, RIDGE, EAVE, 20, 79, 1, 79, "roof", hole if ruined else None, seed=5)
    if ruined:
        # bare rafters and purlins in the hole, some snapped; the ridge beam still spans
        for xr in range(34, 80, 8):
            cut = RIDGE + 4 + (xr * 7) % 19
            for y in range(max(cut, RIDGE + 3), EAVE):
                if hole(xr, y) and hole(xr, y - 1):
                    c.put(xr, y, "post", 3)
                    c.put(xr + 1, y, "post", 4 if y % 2 else 3)
                    c.put(xr + 2, y, "post", 1)
        c.rect(24, EAVE - 17, 79, EAVE - 15, "post", 2)
        c.rect(24, EAVE - 17, 79, EAVE - 17, "post", 4)
        c.rect(22, RIDGE - 1, 79, RIDGE + 1, "post", 3)
        c.rect(22, RIDGE - 1, 79, RIDGE - 1, "post", 4)
        c.rect(22, RIDGE + 1, 79, RIDGE + 1, "post", 1)
        for x in range(1, 30):  # moss and weed on the surviving tiles
            for y in range(RIDGE + 6, EAVE):
                if c.ramp_at(x, y) == "roof" and rng.random() < 0.025:
                    c.rect(x, y, x + 2, y + 1, "leaf", 2)
    # the wall: rough blocks, corbel, plinth, as the hall
    sp.masonry(c, 4, WT, 79, BASE, 7)
    c.rect(2, WT, 79, WT + 1, "stone", 4)
    c.rect(2, WT + 2, 79, WT + 4, "stone", 3)
    for x in range(4, 80, 8):
        c.rect(x, WT + 5, x + 3, WT + 6, "stone", 2)
    c.rect(2, WT + 7, 79, WT + 7, "stone", 1)
    c.rect(4, BASE - 9, 79, BASE, "stone", 2)
    c.rect(4, BASE - 9, 79, BASE - 9, "stone", 4)
    sp.masonry(c, 4, BASE - 8, 79, BASE, 6)
    sp.LEDGES.append((2, 79, WT, 2))
    sp.buttress(c, 0, WT + 4, BASE, 10)
    # two small high slit vents (dark, a stone lintel and sill)
    for vx in (13, 60):
        c.rect(vx - 3, WT + 12, vx + 3, WT + 14, "stone", 4)
        c.rect(vx - 3, WT + 12, vx + 3, WT + 12, "stone", 4)
        c.rect(vx - 3, WT + 13, vx + 3, WT + 14, "stone", 1)
        c.rect(vx - 2, WT + 15, vx + 2, WT + 28, "stone", 1)
        c.rect(vx - 1, WT + 15, vx + 1, WT + 28, "stone", 0)
        c.rect(vx - 4, WT + 29, vx + 4, WT + 31, "stone", 3)
        c.rect(vx - 4, WT + 29, vx + 4, WT + 29, "stone", 4)
        c.rect(vx - 4, WT + 31, vx + 4, WT + 31, "stone", 1)
        sp.LEDGES.append((vx - 4, vx + 4, WT + 29, 2))
    door(c, ruined)
    # the hoist: a beam stub under the eave, a strut, a pulley wheel and a rope
    bx0, bx1 = 30, 55
    c.rect(bx0, WT + 9, bx1, WT + 12, "post", 3)
    c.rect(bx0, WT + 9, bx1, WT + 9, "post", 4)
    c.rect(bx0, WT + 12, bx1, WT + 12, "post", 1)
    c.rect(bx1 + 1, WT + 9, bx1 + 2, WT + 12, "post", 0)
    c.line(bx0 + 4, WT + 13, bx0 + 11, WT + 20, "post", 2)
    c.line(bx0 + 4, WT + 14, bx0 + 11, WT + 21, "post", 1)
    sp.LEDGES.append((bx0, bx1, WT + 9, 2))
    c.ring(bx1 - 4, WT + 17, 4, "stone", 1)
    c.disc(bx1 - 4, WT + 17, 2, "stone", 3)
    c.rect(bx1 - 4, WT + 13, bx1 - 4, WT + 13, "stone", 1)
    if not ruined:
        c.rect(bx1 - 8, WT + 17, bx1 - 8, BASE - 28, "linen", 3)
        c.rect(bx1 - 9, BASE - 27, bx1 - 7, BASE - 26, "stone", 1)
        for (sx, sy, sw, sh) in ((55, BASE - 14, 10, 14), (61, BASE - 19, 9, 13)):
            mb.sack(c, sx, sy, sw, sh, "cream", 3)
            sp.LEDGES.append((sx + 2, sx + sw - 3, sy, 1))
        for (lx, ly) in ((10, 77), (18, 94)):
            pass
    else:
        c.rect(bx1 - 8, WT + 17, bx1 - 8, WT + 28, "linen", 2)  # a frayed rope end
        for (hx, hy) in ((9, 90), (66, 92)):  # wall holes
            c.rect(hx, hy, hx + 6, hy + 4, "stone", 0)
            c.rect(hx, hy, hx + 6, hy, "stone", 1)
            c.rect(hx - 1, hy - 1, hx + 7, hy - 1, "stone", 1)
        for (sx, sy) in ((38, WT + 34), (7, WT + 30)):  # cracks
            c.line(sx, sy, sx + 4, sy + 14, "stone", 1)
        for x in range(4, 30, 3):  # weed on the corbel
            c.put(x, WT - 1 - int(rng.integers(0, 3)), "leaf", int(rng.choice([3, 4, 5])))
        for iv, a0, a1, sd in ((8, 66, 106, 21), (52, 70, 108, 22)):
            sp.ivy(c, iv, a0, a1, sd, width=4, sway=5)
        # blocks and fallen tiles and a beam on the ground
        for (x, yb, w, h, cr) in ((5, BASE, 13, 7, 0), (14, BASE, 12, 6, 1), (9, BASE - 6, 9, 5, 0),
                                  (53, BASE, 14, 6, 0), (62, BASE, 10, 7, 1), (58, BASE - 6, 9, 5, 0)):
            sp.block(c, x, yb, w, h, bool(cr))
        for (rx, ry) in ((20, BASE - 1), (33, BASE - 2), (46, BASE - 1), (28, BASE - 6), (50, BASE - 7)):
            c.rect(rx, ry, rx + 6, ry + 2, "roof", 2)
            c.rect(rx, ry, rx + 6, ry, "roof", 3)
        c.line(34, BASE - 5, 55, BASE - 12, "post", 3)
        c.line(34, BASE - 4, 55, BASE - 11, "post", 2)
        c.line(34, BASE - 6, 55, BASE - 13, "post", 4)
    c.outline()
    a = c.a
    return snow(a, ruined) if winter else a


def snow(a, ruined):
    """The hall's drifted snow (solid cap, white top row, soft blue-shadow edge), re-fitted."""
    out = a.copy()
    h, w = a.shape
    L = lambda n: I[("lawn", n)]
    yy_, xx_ = np.mgrid[0:h, 0:w]
    roof = (RA[a] == "roof") & (yy_ <= EAVE)
    du = np.zeros((h, w), int)
    dd = np.zeros((h, w), int)
    ds = np.zeros((h, w), int)
    for x in range(w):
        run = 0
        for y in range(h):
            run = run + 1 if roof[y, x] else 0
            du[y, x] = run
        run = 0
        for y in range(h - 1, -1, -1):
            run = run + 1 if roof[y, x] else 0
            dd[y, x] = run
    for y in range(h):
        run = 0
        for x in range(w):
            run = run + 1 if roof[y, x] else 0
            ds[y, x] = run
        run = 0
        for x in range(w - 1, -1, -1):
            run = run + 1 if roof[y, x] else 0
            ds[y, x] = min(ds[y, x], run)
    tt = lambda x: 3 + int(round(1.0 * math.sin(x * 0.27) + 0.7 * math.sin(x * 0.61 + 1)))
    tb = lambda x: 8 + int(round(2 * math.sin(x * 0.19 + 0.7) + math.sin(x * 0.43)))
    cover = np.zeros((h, w), bool)
    for y in range(h):
        for x in range(w):
            edge = ST[a[y, x]] == 0 and any(
                0 <= y + dy < h and 0 <= x + dx < w and a[y + dy, x + dx] == 0 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if roof[y, x] and not edge and (du[y, x] - 2 < tt(x) or dd[y, x] - 1 <= tb(x) or ds[y, x] <= 4):
                cover[y, x] = True
    for y in range(h):
        for x in range(w):
            if not cover[y, x]:
                continue
            lit = x < 56
            above = y > 0 and cover[y - 1, x]
            below = y + 1 < h and cover[y + 1, x]
            below2 = y + 2 < h and cover[y + 2, x]
            if not above:
                s = 7 if lit else 5
            elif not below:
                s = 1
            elif not below2:
                s = 3
            else:
                s = 6 if lit else 4
            out[y, x] = L(s)
    if ruined:
        dark = (RA[a] == "stone") & (ST[a] <= 1) & (yy_ <= EAVE)
        for y in range(2, h - 2):
            for x in range(w):
                if dark[y, x] and roof[y + 1, x]:
                    out[y, x] = L(5)
                    if dark[y - 1, x]:
                        out[y - 1, x] = L(2)
                elif dark[y, x] and roof[y + 2, x]:
                    out[y, x] = L(3)
        tim = (RA[a] == "post") & (yy_ <= EAVE + 1)
        for y in range(1, h):
            for x in range(w):
                if tim[y, x] and not tim[y - 1, x] and ST[a[y, x]] >= 1:
                    out[y, x] = L(7)
                    if (x * 7 + y) % 3 and tim[y + 1, x] and ST[a[y + 1, x]] >= 1:
                        out[y + 1, x] = L(4)
    for (x0, x1, y, rows) in list(sp.LEDGES):
        for k in range(rows):
            for x in range(x0 + (k > 0), x1 + 1 - (k > 0)):
                if 0 <= y + k < h and 0 <= x < w and RA[out[y + k, x]] in ("stone", "post", "cream") and ST[out[y + k, x]] >= 0:
                    out[y + k, x] = L((7, 2)[k] if rows == 2 else 7)
    return out


if __name__ == "__main__":
    for ruined, name in ((True, "long-table-wing-ruined"), (False, "long-table-wing-restored")):
        px.write_indexed(wing(ruined, False), os.path.join(HERE, name + ".png"))
        px.write_indexed(wing(ruined, True), os.path.join(HERE, name + "-winter.png"))
    print("wrote the wing pictures")
