#!/usr/bin/env python3
"""library-seed: the dwarf library (note 126, LB1).

Writes objects/library.png and objects/library-winter.png (160 by 176, the owner's MB2b L1: a steep
stone-flag pitched roof with a carved ring-window gable toward the street, a heavy round-arched
door with bronze bands under a carved lintel, two small deep windows, a chimney, the lit lamp
post; no battlements, towers or flat roof line). The drawing is scripts/art/mock_buildings.py
library_l1(), copied here and compacted to the 10 tile lot (160 px): the mock's wall and roof were
160 and 168 wide about the door at x 88, so the roof's slope run is 68 per side (was 80) and the
wall 17 to 159 (was 8 to 167), the windows move in to 42 and 134 (were 40 and 140), the eave and
string course follow; nothing is scaled. The door stays at x 88, so the left 17 columns are empty.
Winter sibling: a thick snow ridge and a drift on the flags of both slopes, the finial, the chimney
cap, the gable ring's top, the lintel, the window sills, the lamp top; no scattered speckle.
Anchor: the door's foot (88, 175); door tile (22, 28), lot x 17, y 21, 10 by 8 tiles.

The seed of the shape pass (LB1b). Run from art-source/:
    python3 objects/library-seed.py
Once LB1b has run, set FROZEN = True: the PNGs are then the source and this script refuses to
write over them unless --force.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402

FROZEN = False
NAMES = ("library",)
I = px.INDEX_OF

for _n in NAMES:
    for _s in (".png", "-winter.png"):
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")

LEDGE = {"stone", "gold"}


def library():
    C, ashlar, chimney, deep_window = mb.C, mb.ashlar, mb.chimney, mb.deep_window
    W, H = 176, 176
    c = C(W, H, 62)
    chimney(c, 114, 2, 56, w=13, smoke=False, cap_extra=2)
    peak, eave = 6, 80
    HW = 68  # slope run per side (the mock's was 80)
    g = C(W, H, 63)
    ashlar(g, 20, peak, 156, eave, ch=5, bw=12, tone=1)
    inside = np.zeros((H, W), bool)
    for y in range(peak, eave + 1):
        half = 3 + (y - peak) / (eave - peak) * HW
        inside[y, int(88 - half):int(88 + half) + 1] = True
        bw_ = 13
        for x in range(int(88 - half), int(88 - half) + bw_):
            row, v = (y - peak) // 6, (y - peak) % 6
            u = (x + (6 if row % 2 else 0)) % 12
            s = 2 if (v == 5 or u == 0) else 4 if v == 0 else 3
            if x < int(88 - half) + 2:
                s = 4 if v else 5
            g.put(x, y, "roof", min(s + 1, 5))
        for x in range(int(88 + half) - bw_ + 1, int(88 + half) + 1):
            row, v = (y - peak) // 6, (y - peak) % 6
            u = (x + (6 if row % 2 else 0)) % 12
            s = 2 if (v == 5 or u == 0) else 3 if v == 0 else 2
            if x > int(88 + half) - 2:
                s = 1
            g.put(x, y, "roof", s)
    g.disc(88, 52, 11, "stone", 1)
    g.disc(88, 52, 9.6, "stone", 4)
    g.disc(88, 52, 7.4, "wall", 0)
    g.disc(90, 54, 5.4, "glass", 2)
    g.rect(88, 43, 88, 61, "stone", 3)
    g.rect(79, 52, 97, 52, "stone", 3)
    for k in range(0, 360, 45):
        a = math.radians(k)
        g.put(int(88 + 13.2 * math.cos(a)), int(52 + 13.2 * math.sin(a)), "stone", 1)
    for y in range(peak, eave + 1):
        for x in range(W):
            if inside[y, x] and g.a[y, x]:
                c.a[y, x] = g.a[y, x]
    c.rect(86, peak - 4, 90, peak - 1, "stone", 3)
    c.rect(87, peak - 6, 89, peak - 5, "stone", 4)
    # string course and the wall: 17 to 159 about the door
    c.rect(17, eave + 1, 159, eave + 3, "stone", 4)
    c.rect(17, eave + 4, 159, eave + 4, "stone", 1)
    ashlar(c, 20, eave + 5, 156, 175, ch=4, bw=10)
    for px_ in (20, 143):
        ashlar(c, px_, eave + 5, px_ + 13, 175, ch=8, bw=14, tone=3)
        c.rect(px_ - 1, eave + 5, px_ + 14, eave + 6, "stone", 4)
    ashlar(c, 20, 164, 156, 175, ch=6, bw=20, tone=1)
    c.rect(20, 163, 156, 163, "stone", 4)
    for wx in (42, 134):
        deep_window(c, wx, 108, 128)
    mb.kingdom_arch(c, 88, 166, 16, 44, strap=("gold", 2), strap_lo=("gold", 1), pull=("gold", 4))
    c.rect(54, 108, 122, 116, "stone", 3)
    c.rect(54, 108, 122, 108, "stone", 4)
    c.rect(54, 116, 122, 116, "stone", 1)
    c.rect(54, 108, 54, 116, "stone", 1)
    c.rect(122, 108, 122, 116, "stone", 1)
    mb.meander(c, 58, 120, 111, 114)
    for k, (w, y) in enumerate(((20, 167), (24, 169), (28, 172))):
        c.rect(88 - w, y, 88 + w, y + 1, "stone", 4)
        c.rect(88 - w, y + 2, 88 + w, y + (2 if k < 2 else 3), "stone", 2)
    mb.lamp_post(c, 122, 140)
    c.outline()
    return c.a[:, :160].copy()


def snow(a):
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    # steep flag roof: a cap from each column's top edge, thick toward the ridge, with a ragged
    # lower border and a drift along the eaves
    for x in range(w):
        for y in range(h):
            if ramp(x, y) == "roof" and ramp(x, y - 1) != "roof":
                depth = 4 + ((x * 5) % 3) + (5 if y < 40 else 2 if y < 60 else 0)
                for d in range(depth):
                    if ramp(x, y + d) != "roof":
                        break
                    out[y + d, x] = I[("lawn", 7 if d < depth - 1 else 5)]
    for x in range(w):  # eave drift: the bottom rows of each slope
        for y in range(70, 82):
            if ramp(x, y) == "roof" and ramp(x, y + 1) != "roof":
                for d in range(3):
                    if ramp(x, y - d) == "roof":
                        out[y - d, x] = I[("lawn", 7 if d else 5)]
    # ledges with open air above: finial, chimney cap, string course ends, lamp top
    for y in range(1, h):
        x = 0
        while x < w:
            if ramp(x, y) in LEDGE and ramp(x, y - 1) is None:
                x1 = x
                while x1 + 1 < w and ramp(x1 + 1, y) in LEDGE and ramp(x1 + 1, y - 1) is None:
                    x1 += 1
                if x1 - x >= 2:
                    for xx in range(x, x1 + 1):
                        out[y - 1, xx] = I[("lawn", 7)]
                        if ramp(xx, y) == "stone":
                            out[y, xx] = I[("lawn", 5)]
                x = x1
            x += 1
    for x in range(83, 94):  # the gable ring's top
        out[40, x] = I[("lawn", 7)]
        out[41, x] = I[("lawn", 5)]
    for x in range(55, 122):  # the carved lintel
        out[107, x] = I[("lawn", 7)]
        out[108, x] = I[("lawn", 5)]
    for cx in (42, 134):  # the window sills
        for x in range(cx - 11, cx + 12):
            out[131, x] = I[("lawn", 7)]
            out[132, x] = I[("lawn", 5)]
    return out


a = library()
px.write_indexed(a, os.path.join(HERE, "library.png"))
px.write_indexed(snow(a), os.path.join(HERE, "library-winter.png"))
print("wrote library and library-winter", a.shape)
