#!/usr/bin/env python3
"""farmstead-seed: the Brimmer forest farmstead (note 138, O3 key frame).

Owner 2026-12-19: the round home door is the shop door; the map door moves to it; the byre is always
open, scenery. Writes, all 144 px (9 tiles) wide and 112 px tall (the 80 px lot plus 32 px for the
turf bank and the chimney), anchored at the bottom edge:
  objects/farmstead.png and farmstead-winter.png: a long low Brimmer farm burrow. A plain turf
    bank (the approved burrow recipe without the crop rows: dark soil face with stones, tufts),
    one round window, a chimney with smoke, a rounded hay rick and an oak fence at the right, and
    in the middle the timber byre front (limewash cob, oak framing, barn thatch) with its stable
    door always open: upper leaves folded flat on the wall, dark inside with hay and a cow's head,
    the closed lower leaf and its oak ledge. The byre is scenery, with no overlay. The picture
    has NO shop door: the round door is the overlay. Winter: turf turns to the needle ramp (as the
    approved winters) with snow on the bank, thatch, soil lip, rick and ledges.
  objects/farmstead-door-shut.png and farmstead-door-open.png (144 by 112, transparent except the
    door; note 139): the red round Brimmer door centred on x 24 (door body x 14 to 34, frame 11 to 37), foot row 110,
    centred on the 2nd tile column (picture x 16 to 31), the new map door tile. Shut = round red plank door with hinge
    bands and a ring; open = ajar: dark doorway with a glow, the leaf swung in as a narrow slab at
    the hinge side, the hat peg and hat on the wall beside it.
  objects/farmstead-props.png (64 by 32): the put-out props, three separate sprites, bottom
    aligned, each in its own cell (x, y, w, h): sign board on a post (0, 0, 24, 32), hay bale
    (24, 0, 24, 32), milk churn (48, 0, 16, 32). Set out in front only while the counter serves.
Draw order in game: building, then the door overlay (shut when closed, open when the door or the
counter is open), then the props when the counter serves.
Anchor: the round door's foot (24, 110). The map door tile moves to the 2nd tile column (lot x 92
to 100, y 18 to 22, 9 by 5 tiles). Door at Brimmer person height: 25 tall.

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
DX, DB, R = 24, 110, 10      # the round door: centre x, foot row, radius
WX0, WX1 = 48, 96           # byre wall
OX0, OX1 = 59, 84          # byre opening
OY0, OY1 = 84, 109
LEDGE_Y = 98                 # top of the closed lower leaf, the counter ledge
BCX = 72                    # byre centre x


def thatch_roof(c, cx, top, eave, h0, h1):
    """The barn's thatch: mid steps with combed vertical strokes, a thick banded rounded eave."""
    for y in range(top, eave + 1):
        t = (y - top) / (eave - top)
        x0, x1 = int(cx - h0 - (h1 - h0) * t), int(cx + h0 + (h1 - h0) * t)
        if y > eave - 5:  # the eave rolls in at both ends
            r = eave - y
            x0, x1 = x0 + (4 - r if r < 3 else 0), x1 - (4 - r if r < 3 else 0)
        for x in range(x0, x1 + 1):
            s = 5 if t < 0.3 else 4
            k = (x * 7 + (y // 7) * 3) % 5
            if k == 0:
                s = 6 if t < 0.5 else 5
            elif k == 3 and (y + x) % 7 < 5:
                s = 3
            if y > eave - 8:
                s = 3 if (x + y) % 3 else 2
            if y > eave - 4:
                s = 2 if y < eave else 1
            if x <= x0 + 1:
                s = min(6, s + 1)
            if x >= x1 - 1:
                s = max(1, s - 1)
            c.put(x, y, "thatch", s)
    c.rect(cx - h0 - 3, top - 2, cx + h0 + 3, top, "post", 3)  # ridge board
    c.rect(cx - h0 - 3, top - 2, cx + h0 + 3, top - 2, "post", 4)
    c.rect(cx - h0 - 3, top, cx + h0 + 3, top, "post", 1)


def cow_head(c, x, y):
    """A cow looking out over the ledge: pale head, brown patch, ears, a pink muzzle."""
    c.rect(x + 1, y, x + 8, y + 7, "limewash", 4)
    c.rect(x, y + 1, x, y + 5, "limewash", 3)
    c.rect(x + 9, y + 1, x + 9, y + 5, "limewash", 3)
    c.rect(x + 1, y, x + 4, y + 2, "post", 3)
    c.rect(x - 2, y + 1, x, y + 2, "post", 2)
    c.rect(x + 9, y + 1, x + 11, y + 2, "post", 2)
    c.rect(x + 2, y + 5, x + 7, y + 8, "bloom", 1)
    c.put(x + 3, y + 3, "post", 0)
    c.put(x + 6, y + 3, "post", 0)
    c.put(x + 3, y + 7, "post", 0)
    c.put(x + 6, y + 7, "post", 0)
    c.rect(x + 1, y - 2, x + 1, y - 1, "limewash", 3)
    c.rect(x + 8, y - 2, x + 8, y - 1, "limewash", 3)


def building():
    c = mb.C(W, H, 42)
    mb.mound(c, 72, 68, 36, 58, 66, 110)
    r = np.random.default_rng(9)
    for y in range(c.h):
        for x in range(c.w):
            if c.ramp_at(x, y) == "dirt":
                c.put(x, y, "soil", int(px.STEP_OF[c.a[y, x]]))
            elif c.ramp_at(x, y) == "bloom":
                c.put(x, y, "turf", 4)
    for _ in range(70):  # stones in the soil face
        x, y = int(r.integers(10, 134)), int(r.integers(69, 104))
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
    mb.chimney(c, 20, 20, 52, w=10, smoke=False)
    smoke(c, 25, 18)
    mb.window_round(c, 128, 70)
    # the byre front: limewash cob and oak framing, always open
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
    c.rect(OX0, OY0, OX1, OY1, "void", 0)  # the dark byre inside
    for k in range(26):  # hay on the floor
        c.put(OX0 + (k * 7) % 26, OY1 - (k * 3) % 5, "gold", 2 if k % 3 else 3)
    c.rect(OX0, OY1 - 1, OX1, OY1, "gold", 1)
    c.rect(OX0, LEDGE_Y + 3, OX1, OY1 - 2, "post", 3)  # the closed lower leaf
    for x in range(OX0, OX1 + 1, 5):
        c.rect(x, LEDGE_Y + 3, x, OY1 - 2, "post", 1)
    c.rect(OX0 - 2, LEDGE_Y, OX1 + 2, LEDGE_Y, "post", 4)  # the counter ledge
    c.rect(OX0 - 2, LEDGE_Y + 1, OX1 + 2, LEDGE_Y + 1, "post", 3)
    c.rect(OX0 - 2, LEDGE_Y + 2, OX1 + 2, LEDGE_Y + 2, "post", 1)
    cow_head(c, OX0 + 7, 89)
    c.rect(OX1 - 7, 88, OX1 - 2, 92, "gold", 3)  # a wisp of hay in a rack
    for lx0, lx1 in ((WX0 + 4, OX0 - 5), (OX1 + 5, WX1 - 3)):  # the upper leaves folded back on the wall
        leaf_planks(c, lx0, 82, lx1, 96)
        c.rect(lx0, 82, lx1, 82, "post", 1)
        c.rect(lx0, 96, lx1, 96, "post", 1)
        c.rect(lx0, 82, lx0, 96, "post", 1)
        c.rect(lx1, 82, lx1, 96, "post", 1)
        strap(c, lx0, lx1, 86)
        strap(c, lx0, lx1, 91)
    thatch_roof(c, BCX, 46, 70, 12, 28)
    # the rounded hay rick: a domed top under a thatch cap, rope ties, straw strokes
    cxr, rx = 118, 13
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
    for fx0, fx1, posts in ((0, 8, (1,)), (136, 143, (137, 141))):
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


def doorway(c, cx, base):
    """The frame of mb.door_round with a dark opening and a warm glow low inside."""
    cy = base - 14
    top = cy - R
    ins = lambda x, y, rr: abs(x - cx) <= rr and (y >= cy or (x - cx) ** 2 + (y - cy) ** 2 <= rr * rr + rr * 0.6)
    for y in range(top - 3, base + 1):
        for x in range(cx - R - 3, cx + R + 4):
            if ins(x, y, R + 2):
                c.put(x, y, "timber", 0)
            if ins(x, y, R + 1):
                c.put(x, y, "timber", 2 if x > cx - R else 3)
    for y in range(top, base + 1):
        for x in range(cx - R, cx + R + 1):
            if ins(x, y, R):
                c.put(x, y, "void", 0)
                d = abs(x - cx - 3) / 10.0 + (base - y) / 16.0
                if d < 0.7 and (d < 0.45 or (x + y) % 2 == 0):
                    c.put(x, y, "amber", 1 if d > 0.3 else 2)
    c.rect(cx - R - 2, base + 1, cx + R + 2, base + 1, "stone", 3)


def overlay_shut():
    c = mb.C(W, H, 5)
    mb.door_round(c, DX, DB, ("cloth", 2), ("cloth", 3), ("cloth", 1))
    return c.a.copy()


def overlay_open():
    c = mb.C(W, H, 6)
    doorway(c, DX, DB)
    cy = DB - 14
    x0 = DX - R  # the leaf swung in: a narrow slab at the hinge side, edge on
    for y in range(cy - R + 2, DB + 1):
        for x in range(x0, x0 + 6):
            if (x - DX) ** 2 + (y - cy) ** 2 <= R * R + R * 0.6 or y >= cy:
                k = x - x0
                c.put(x, y, "cloth", 1 if k == 5 else 3 if k == 0 else 2)
    for yy in (cy - 4, cy + 7):
        c.rect(x0, yy, x0 + 5, yy, "stone", 1)
        c.rect(x0, yy + 1, x0 + 5, yy + 1, "stone", 0)
    c.rect(x0 + 2, cy - 1, x0 + 3, cy, "stone", 4)
    mb.hat_peg(c, DX + R + 5, DB - 26, 2)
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
