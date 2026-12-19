#!/usr/bin/env python3
"""farmstead-seed: the Brimmer forest farmstead (note 138, O3 key frame).

Writes, all 144 px (9 tiles) wide and 112 px tall (the 80 px lot plus 32 px for the turf bank and
the chimney), anchored at the bottom edge:
  objects/farmstead.png and farmstead-winter.png: a long Brimmer farm burrow. The approved
    burrow recipe (turf bank, dark soil face set with stones, roof garden rows, round windows,
    chimney with smoke) with a timber byre front pushed out of its middle: limewash cob and oak
    framing under a thatch pent roof as the note 137 barn, a loft hatch with hay, and one wide
    byre door that IS the animal shop counter. The byre door covers the map door tile (5th tile
    from the left, picture x 64 to 79; opening x 59 to 85, centred on x 72). A round red home
    door (decoration, the used door is the byre's) stands at the left, a hay rick and a crate at
    the right, oak paddock fence ends at both edges. Winter: snow on the bank, thatch, chimney
    cap, ledges and rick, no speckle.
  objects/farmstead-door-shut.png and farmstead-door-open.png (144 by 112, transparent except the
    door; note 139): shut = the stable door closed, two upper leaves and a lower leaf with iron
    straps and a latch; open = the two upper leaves swung back flat against the wall either side,
    the lower leaf closed and its oak ledge the counter, the dark byre inside.
  objects/farmstead-props.png (64 by 32): the put-out props, three separate sprites, bottom
    aligned, each in its own cell (x, y, w, h): sign board on a post (0, 0, 24, 32), hay bale
    (24, 0, 24, 32), milk churn (48, 0, 16, 32). Set out in front only while the counter serves.
Draw order in game: building, then a door overlay (shut when closed, open when the door or the
counter is open), then the props when the counter serves.
Anchor: the byre door's foot (72, 111). Door tile (96, 22) on the Forest map, lot x 92 to 100,
y 18 to 22, 9 by 5 tiles. Doors at Brimmer person height: the opening is 27 wide, 26 tall.

The seed of the shape pass (O3). Run from art-source/:
    python3 objects/farmstead-seed.py
Once the shape pass has run, set FROZEN = True: the PNGs are then the source and this script
refuses to write over them unless --force.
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
from mock_other_buildings import burrow_mound, smoke  # noqa: E402

FROZEN = False
NAMES = ("farmstead",)
SUFFIXES = (".png", "-winter.png", "-door-shut.png", "-door-open.png", "-props.png")
I = px.INDEX_OF

for _n in NAMES:
    for _s in SUFFIXES:
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")

W, H = 144, 112
CX = 72
WX0, WX1 = 44, 100            # byre wall
OX0, OX1 = 59, 85            # door opening
OY0, OY1 = 84, 109           # opening rows (26 tall)
LEDGE_Y = 98                 # top of the lower leaf, the counter
MIDY = 91                    # upper leaves end / counter window


def thatch_roof(c):
    """The barn's thatch: mid steps with combed vertical strokes, a thick banded rounded eave."""
    TOP, EAVE = 40, 70
    for y in range(TOP, EAVE + 1):
        t = (y - TOP) / (EAVE - TOP)
        x0, x1 = int(57 - 21 * t), int(87 + 21 * t)
        if y > EAVE - 5:  # the eave rolls in at both ends
            r = {0: 0, 1: 1, 2: 2, 3: 3, 4: 4}[EAVE - y]
            x0, x1 = x0 + (4 - r if r < 3 else 0), x1 - (4 - r if r < 3 else 0)
        for x in range(x0, x1 + 1):
            s = 5 if t < 0.3 else 4
            k = (x * 7 + (y // 7) * 3) % 5
            if k == 0:
                s = 6 if t < 0.5 else 5
            elif k == 3 and (y + x) % 7 < 5:
                s = 3
            if y > EAVE - 8:
                s = 3 if (x + y) % 3 else 2
            if y > EAVE - 4:
                s = 2 if y < EAVE else 1
            if x <= x0 + 1:
                s = min(6, s + 1)
            if x >= x1 - 1:
                s = max(1, s - 1)
            c.put(x, y, "thatch", s)
    c.rect(54, TOP - 2, 90, TOP, "post", 3)  # ridge board
    c.rect(54, TOP - 2, 90, TOP - 2, "post", 4)
    c.rect(54, TOP, 90, TOP, "post", 1)
    for x in range(54, 91, 6):
        c.rect(x, TOP - 4, x + 1, TOP - 3, "post", 2)  # crossed ridge ends


def building():
    c = mb.C(W, H, 42)
    mb.mound(c, CX, 68, 36, 58, 66, 104)
    r = np.random.default_rng(9)
    for y in range(c.h):
        for x in range(c.w):
            if c.ramp_at(x, y) == "dirt":
                c.put(x, y, "soil", int(px.STEP_OF[c.a[y, x]]))
            elif c.ramp_at(x, y) == "bloom":
                c.put(x, y, "turf", 4)
    for _ in range(60):  # stones in the soil face
        x, y = int(r.integers(10, 134)), int(r.integers(69, 99))
        if c.ramp_at(x, y) == "soil" and c.ramp_at(x + 3, y) == "soil":
            k = float(r.choice([1.5, 2, 2.5]))
            c.disc(x, y, k, "stone", 3)
            c.put(x - 1, y - 1, "stone", 4)
            c.rect(int(x - k), int(y + k), int(x + k), int(y + k), "stone", 1)
    for _ in range(45):  # grass tufts on the bank
        x, y = int(r.integers(8, 136)), int(r.integers(38, 62))
        if c.ramp_at(x, y) == "turf" and c.ramp_at(x, y + 3) == "turf":
            c.put(x, y, "turf", 6)
            c.put(x + 1, y + 1, "turf", 5)
            c.put(x - 1, y + 1, "turf", 5)
            c.put(x, y + 1, "turf", 6)
    mb.chimney(c, 30, 20, 52, w=10, smoke=False)
    smoke(c, 35, 18)
    mb.window_round(c, 128, 76)
    mb.door_round(c, 20, 104, ("cloth", 2), ("cloth", 3), ("cloth", 1))
    # the byre front: limewash cob and oak framing
    c.rect(WX0, 70, WX1, 111, "limewash", 4)
    for x in range(WX0, WX1 + 1):
        for y in range(70, 112):
            if (x * 3 + y) % 7 == 0:
                c.put(x, y, "limewash", 3)
            if x > WX1 - 6 and (x + y) % 2 == 0:
                c.put(x, y, "limewash", 3)
    for x in (WX0, WX1 - 1):  # corner posts
        c.rect(x, 70, x + 1, 111, "post", 2)
        c.rect(x, 70, x, 111, "post", 3)
    c.rect(WX0, 76, WX1 + 1, 77, "post", 2)  # tie beam
    c.rect(WX0, 76, WX1 + 1, 76, "post", 3)
    c.rect(OX0 - 4, 79, OX1 + 4, 83, "post", 3)  # lintel
    c.rect(OX0 - 4, 79, OX1 + 4, 79, "post", 4)
    c.rect(OX0 - 4, 83, OX1 + 4, 83, "post", 1)
    for x in (OX0 - 4, OX1 + 1):  # door posts
        c.rect(x, 79, x + 3, 111, "post", 3)
        c.rect(x, 79, x, 111, "post", 4)
        c.rect(x + 3, 79, x + 3, 111, "post", 1)
    c.masonry(WX0 - 1, 108, WX1 + 2, 111, ch=3)  # plinth
    # the dark byre inside the opening
    c.rect(OX0, OY0, OX1, OY1, "void", 0)
    for k in range(8):
        c.put(OX0 + 2 + (k * 7) % 24, OY1 - (k * 3) % 2, "gold", 1)
    thatch_roof(c)
    # the rounded hay rick: a domed top under a thatch cap, rope ties, straw strokes
    cxr, rx = 119, 13
    for y in range(84, 111):
        if y < 96:
            hw = int(rx * math.sqrt(max(0.0, 1 - ((96 - y) / 12.0) ** 2)))
        else:
            hw = rx + (1 if y % 9 == 0 else 0)
        for x in range(cxr - hw, cxr + hw + 1):
            s = 2
            if (x + y * 2) % 5 < 2:
                s = 3 if x < cxr + 3 else 1
            if x > cxr + hw - 4:
                s = 1
            if y < 90:  # the thatched cap
                c.put(x, y, "thatch", 4 if (x + y) % 3 else 3 if x > cxr else 5)
            else:
                c.put(x, y, "gold", s)
    for ry in (95, 103):
        c.rect(cxr - rx, ry, cxr + rx, ry, "post", 2)
        c.rect(cxr - rx, ry + 1, cxr + rx, ry + 1, "post", 1)
    c.rect(cxr - rx - 1, 110, cxr + rx + 1, 111, "post", 1)
    # paddock fence: oak posts with two rails, ending at both edges
    for fx0, fx1, posts in ((0, 6, (1,)), (134, 143, (136, 141))):
        for ry in (97, 104):
            c.rect(fx0, ry, fx1, ry + 2, "post", 3)
            c.rect(fx0, ry, fx1, ry, "post", 4)
            c.rect(fx0, ry + 2, fx1, ry + 2, "post", 1)
        for x in posts:
            c.rect(x, 93, x + 2, 111, "post", 3)
            c.rect(x, 93, x, 111, "post", 4)
            c.rect(x + 2, 93, x + 2, 111, "post", 1)
            c.rect(x, 92, x + 2, 92, "post", 4)
    c.outline()
    return c.a.copy()


def leaf_planks(c, x0, y0, x1, y1):
    for x in range(x0, x1 + 1):
        k = (x - x0) % 5
        for y in range(y0, y1 + 1):
            c.put(x, y, "post", 1 if k == 4 else 4 if k == 0 else 3)


def strap(c, x0, x1, y):
    c.rect(x0, y, x1, y + 1, "stone", 1)
    c.rect(x0, y + 2, x1, y + 2, "stone", 0)
    for x in range(x0 + 2, x1, 6):
        c.put(x, y, "stone", 3)


def lower_leaf(c):
    leaf_planks(c, OX0, LEDGE_Y + 3, OX1, OY1)
    c.rect(OX0 - 2, LEDGE_Y, OX1 + 2, LEDGE_Y, "post", 4)  # the counter ledge, proud of the jambs
    c.rect(OX0 - 2, LEDGE_Y + 1, OX1 + 2, LEDGE_Y + 1, "post", 3)
    c.rect(OX0 - 2, LEDGE_Y + 2, OX1 + 2, LEDGE_Y + 2, "post", 1)
    strap(c, OX0, CX - 3, 102)
    strap(c, OX0, CX - 3, 106)
    c.rect(CX, LEDGE_Y + 3, CX, OY1, "post", 0)


def overlay_shut():
    c = mb.C(W, H, 5)
    leaf_planks(c, OX0, OY0, OX1, LEDGE_Y - 1)
    c.rect(CX - 1, OY0, CX, LEDGE_Y - 1, "post", 0)  # seam between the upper leaves
    c.rect(OX0, OY0, OX1, OY0, "post", 1)
    strap(c, OX0, CX - 4, 87)
    strap(c, CX + 3, OX1, 87)
    strap(c, OX0, CX - 4, 93)
    strap(c, CX + 3, OX1, 93)
    lower_leaf(c)
    c.rect(CX + 2, 94, CX + 4, 98, "stone", 1)  # latch
    c.rect(CX + 3, 95, CX + 3, 97, "stone", 4)
    return c.a.copy()


def overlay_open():
    c = mb.C(W, H, 6)
    lower_leaf(c)
    for lx0, lx1 in ((WX0 + 1, OX0 - 5), (OX1 + 5, WX1 - 1)):  # upper leaves folded flat on the wall
        leaf_planks(c, lx0, 81, lx1, 97)
        c.rect(lx0, 81, lx1, 81, "post", 1)
        c.rect(lx0, 97, lx1, 97, "post", 1)
        c.rect(lx0, 81, lx0, 97, "post", 1)
        c.rect(lx1, 81, lx1, 97, "post", 1)
        strap(c, lx0, lx1, 85)
        strap(c, lx0, lx1, 91)
    return c.a.copy()


def props():
    out = np.zeros((32, 64), np.uint8)
    s = mb.C(24, 32, 11)  # sign board: a hanging board on a post, a wheat ear
    s.rect(11, 15, 12, 31, "post", 2)
    s.rect(11, 15, 11, 31, "post", 3)
    s.box(1, 3, 22, 16, ("limewash", 4), ("post", 1), ("post", 4))
    s.rect(11, 6, 12, 13, "gold", 2)
    for k in range(3):
        s.put(10, 7 + k * 2, "gold", 3)
        s.put(13, 8 + k * 2, "gold", 3)
    s.rect(11, 1, 12, 2, "post", 1)
    s.outline()
    out[:, 0:24] = s.a
    b = mb.C(24, 32, 12)  # hay bale with twine
    b.box(2, 18, 21, 31, ("gold", 2), ("gold", 1), ("gold", 3))
    for k in range(50):
        b.put(3 + (k * 7) % 18, 19 + (k * 5) % 12, "gold", 2 if k % 3 else 3)
    b.rect(8, 18, 8, 31, "post", 2)
    b.rect(15, 18, 15, 31, "post", 2)
    b.rect(2, 31, 21, 31, "gold", 1)
    b.outline()
    out[:, 24:48] = b.a
    m = mb.C(16, 32, 13)  # milk churn
    m.rect(4, 12, 11, 31, "stone", 3)
    m.rect(4, 12, 5, 31, "stone", 4)
    m.rect(10, 12, 11, 31, "stone", 2)
    m.rect(5, 8, 10, 11, "stone", 3)
    m.rect(3, 7, 12, 7, "stone", 4)
    m.rect(5, 5, 10, 6, "stone", 2)
    m.rect(7, 3, 8, 4, "stone", 4)
    m.rect(4, 18, 11, 18, "stone", 1)
    m.rect(4, 25, 11, 25, "stone", 1)
    m.rect(1, 12, 3, 14, "stone", 2)
    m.rect(12, 12, 14, 14, "stone", 2)
    m.rect(4, 31, 11, 31, "stone", 1)
    m.outline()
    out[:, 48:64] = m.a
    return out


def snow(a):
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    S7, S5 = I[("lawn", 7)], I[("lawn", 5)]
    for y in range(h):  # the turf turns dark teal winter grass (approved winters: turf n to needle n)
        for x in range(w):
            if ramp(x, y) == "turf":
                out[y, x] = I[("needle", int(px.STEP_OF[a[y, x]]))]
    for x in range(w):  # the bank, thatch and chimney cap: a cap from each column's top edge
        y0 = next((y for y in range(h) if a[y, x] and ramp(x, y) not in ("wool", "post", "gold", "limewash")), None)
        if y0 is None or y0 > 80:
            continue
        thatch = ramp(x, y0) == "thatch"
        depth = (4 if thatch else int(round(2 + 3 * max(0.0, 1 - (y0 - 10) / 40)))) + (x * 5) % 3 - 1
        for d in range(1, depth + 1):
            y = y0 + d
            if y >= h or ramp(x, y) not in ("turf", "thatch", "stone", "soil"):
                break
            out[y, x] = S7 if d < depth else S5
        out[y0, x] = S7
    for x in range(w):  # a snow ledge on the soil face's top lip
        for y in range(1, h):
            if ramp(x, y) == "soil" and ramp(x, y - 1) == "turf":
                for d in range(2):
                    if ramp(x, y + d) == "soil":
                        out[y + d, x] = S7 if d == 0 else S5
                break
    for x in range(w):  # the byre's thatch
        for y in range(1, h):
            if ramp(x, y) == "thatch" and ramp(x, y - 1) != "thatch":
                depth = 4 + (x * 3) % 2
                for d in range(depth):
                    if ramp(x, y + d) == "thatch":
                        out[y + d, x] = S7 if d < depth - 1 else S5
                break
    for y in range(1, h):  # open ledges: lintel, plinth, fence rails, rick, door step
        x = 0
        while x < w:
            if ramp(x, y) in ("post", "stone", "gold") and ramp(x, y - 1) is None and y > 40:
                x1 = x
                while x1 + 1 < w and ramp(x1 + 1, y) in ("post", "stone", "gold") and ramp(x1 + 1, y - 1) is None:
                    x1 += 1
                for xx in range(x, x1 + 1):
                    out[y - 1, xx] = S7
                    out[y, xx] = S5
                x = x1
            x += 1
    return out


a = building()
px.write_indexed(a, os.path.join(HERE, "farmstead.png"))
px.write_indexed(snow(a), os.path.join(HERE, "farmstead-winter.png"))
px.write_indexed(overlay_shut(), os.path.join(HERE, "farmstead-door-shut.png"))
px.write_indexed(overlay_open(), os.path.join(HERE, "farmstead-door-open.png"))
px.write_indexed(props(), os.path.join(HERE, "farmstead-props.png"))
print("wrote farmstead, -winter, -door-shut, -door-open, -props", a.shape)
