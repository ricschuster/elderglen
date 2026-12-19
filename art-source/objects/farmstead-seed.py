#!/usr/bin/env python3
"""farmstead-seed: the Brimmer forest farmstead (note 138, O3 key frame).

Owner 2026-12-19: the red round home door is the shop door (map door (90, 22)); the byre is always
open, scenery; and the lot is much bigger, 16 by 8 tiles (Forest x 86 to 101, y 15 to 22). Writes,
all 256 px (16 tiles) wide and 160 px tall (the 128 px lot plus 32 px for the turf bank, chimney
and the byre roof), anchored at the bottom edge:
  objects/farmstead.png and farmstead-winter.png: left, about 7 tiles, a tall turf bank burrow (the
    hatter's dome and the approved burrow recipe: dark soil face with stones, tufts), two round
    windows with stone rings, a chimney with smoke; right, about 9 tiles, the byre: barn thatch
    roof with thick rounded eaves, limewash cob, oak frame, two open round arched bays (dark
    inside with hay; a cow's head looks out of the left bay over its oak ledge; the right bay is
    stacked with hay), a loft hatch, a water trough between the bays, a rounded hay rick at the right end. The byre is scenery, no overlay. The picture has NO shop door: the
    round door is the overlay. Winter: turf turns to the needle ramp (as the approved winters)
    with snow on the bank, thatch, soil lip, rick and ledges.
  objects/farmstead-door-shut.png and farmstead-door-open.png (256 by 160, transparent except the
    door; note 139): the red round Brimmer door centred on x 72 (body x 62 to 82, frame 59 to 85),
    foot row 158, on the 5th tile column (picture x 64 to 79), the map door (90, 22). Shut = round
    red plank door with hinge bands and a ring; open = ajar: dark doorway with a soft warm fill
    low in it, the leaf swung in as a narrow slab at the hinge side, the hat peg and hat beside it.
  objects/farmstead-props.png (64 by 32): the put-out props, three separate sprites, bottom
    aligned, each in its own cell (x, y, w, h): sign board on a post (0, 0, 24, 32), hay bale
    (24, 0, 24, 32), milk churn (48, 0, 16, 32). Set out beside the red door while the counter serves
    (the review sets them on the landing, clear of door, windows and bays).
Draw order in game: building, then the door overlay (shut when closed, open when the door or the
counter is open), then the props when the counter serves.
Anchor: the round door's foot (72, 158). Door at Brimmer person height: 25 tall.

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

W, H = 256, 160
DX, DB, R = 72, 158, 10     # the round door: centre x, foot row, radius
WX0, WX1 = 118, 246         # byre wall
BCX = 182                   # byre centre x
BAYS = ((130, 168), (196, 232))   # the two open arched bays (x0, x1)
BAY_TOP, BAY_BASE = 126, 153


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


def arch_bay(c, x0, x1, hay):
    """An open round arched bay: oak frame, dark inside, hay on the floor."""
    cx, hw = (x0 + x1) // 2, (x1 - x0) // 2
    cy = BAY_TOP + hw
    inside = lambda x, y, k: abs(x - cx) <= hw + k and (y >= cy or (x - cx) ** 2 + (y - cy) ** 2 <= (hw + k) ** 2)
    for y in range(BAY_TOP - 5, 158):
        for x in range(x0 - 5, x1 + 6):
            if inside(x, y, 4):
                c.put(x, y, "post", 3 if x > cx - hw else 4)
            if inside(x, y, 3) and not inside(x, y, 2):
                c.put(x, y, "post", 1 if x >= cx + hw else 3)
    for y in range(BAY_TOP, BAY_BASE + 1):
        for x in range(x0 - 1, x1 + 2):
            if inside(x, y, 0):
                c.put(x, y, "void", 0)
    for k in range(hay):  # loose hay on the floor
        c.put(x0 + (k * 7) % (x1 - x0), BAY_BASE - (k * 3) % 5, "gold", 2 if k % 3 else 3)
    c.rect(x0, BAY_BASE - 1, x1, BAY_BASE, "gold", 1)
    c.rect(x0 - 1, 154, x1 + 1, 154, "stone", 2)


def trough(c, x0, x1, y):
    c.rect(x0, y, x1, y + 8, "post", 3)
    c.rect(x0, y, x1, y, "post", 4)
    c.rect(x0 + 2, y + 1, x1 - 2, y + 3, "water", 2)
    c.rect(x0 + 2, y + 1, x1 - 2, y + 1, "water", 4)
    c.rect(x0, y + 8, x1, y + 8, "post", 1)
    for x in (x0, x1 - 1):
        c.rect(x, y, x + 1, y + 11, "post", 2)
        c.rect(x, y + 9, x + 1, y + 11, "post", 1)


def hay_rick(c, cxr, rx, base, top):
    for y in range(top, base + 1):
        if y < base - 26:
            hw = int(rx * math.sqrt(max(0.0, 1 - ((base - 26 - y) / 12.0) ** 2)))
        else:
            hw = rx + (1 if y % 9 == 0 else 0)
        for x in range(cxr - hw, cxr + hw + 1):
            s = 2
            if (x + y * 2) % 5 < 2:
                s = 3 if x < cxr + 3 else 1
            if x > cxr + hw - 4:
                s = 1
            if y < top + 6:  # the thatched cap
                c.put(x, y, "thatch", 4 if (x + y) % 3 else 3 if x > cxr else 5)
            else:
                c.put(x, y, "gold", s)
    for ry in (base - 15, base - 7):
        c.rect(cxr - rx, ry, cxr + rx, ry, "post", 2)
        c.rect(cxr - rx, ry + 1, cxr + rx, ry + 1, "post", 1)
    c.rect(cxr - rx - 1, base - 1, cxr + rx + 1, base, "post", 1)


def building():
    c = mb.C(W, H, 42)
    mb.mound(c, 62, 58, 30, 84, 100, 158)
    r = np.random.default_rng(9)
    for y in range(c.h):
        for x in range(c.w):
            if c.ramp_at(x, y) == "dirt":
                c.put(x, y, "soil", int(px.STEP_OF[c.a[y, x]]))
            elif c.ramp_at(x, y) == "bloom":
                c.put(x, y, "turf", 4)
    for _ in range(110):  # stones in the soil face
        x, y = int(r.integers(8, 118)), int(r.integers(102, 152))
        if c.ramp_at(x, y) == "soil" and c.ramp_at(x + 3, y) == "soil":
            k = float(r.choice([1.5, 2, 2.5]))
            c.disc(x, y, k, "stone", 3)
            c.put(x - 1, y - 1, "stone", 4)
            c.rect(int(x - k), int(y + k), int(x + k), int(y + k), "stone", 1)
    for _ in range(80):  # grass tufts on the bank
        x, y = int(r.integers(8, 116)), int(r.integers(44, 94))
        if c.ramp_at(x, y) == "turf" and c.ramp_at(x, y + 3) == "turf":
            c.put(x, y, "turf", 6)
            c.put(x + 1, y + 1, "turf", 5)
            c.put(x - 1, y + 1, "turf", 5)
            c.put(x, y + 1, "turf", 6)
    mb.chimney(c, 32, 16, 64, w=10, smoke=False)
    smoke(c, 37, 14)
    mb.window_round(c, 28, 122, 6)
    mb.window_round(c, 102, 118, 6)
    # the byre front: limewash cob and oak framing, always open
    c.rect(WX0, 108, WX1, 157, "limewash", 4)
    for x in range(WX0, WX1 + 1):
        for y in range(108, 158):
            if (x * 3 + y) % 7 == 0:
                c.put(x, y, "limewash", 3)
            if x > WX1 - 6 and (x + y) % 2 == 0:
                c.put(x, y, "limewash", 3)
    for x in (WX0, WX1 - 1):  # corner posts
        c.rect(x, 108, x + 1, 157, "post", 2)
        c.rect(x, 108, x, 157, "post", 3)
    c.rect(WX0, 114, WX1 + 1, 115, "post", 2)  # tie beam
    c.rect(WX0, 114, WX1 + 1, 114, "post", 3)
    c.masonry(WX0 - 1, 154, WX1 + 2, 157, ch=3)  # plinth
    arch_bay(c, BAYS[0][0], BAYS[0][1], 30)
    arch_bay(c, BAYS[1][0], BAYS[1][1], 22)
    # left bay: the closed lower leaf, its ledge, a cow looking out
    lx0, lx1 = BAYS[0]
    c.rect(lx0, 143, lx1, 152, "post", 3)
    for x in range(lx0, lx1 + 1, 5):
        c.rect(x, 143, x, 152, "post", 1)
    c.rect(lx0 - 2, 140, lx1 + 2, 140, "post", 4)
    c.rect(lx0 - 2, 141, lx1 + 2, 141, "post", 3)
    c.rect(lx0 - 2, 142, lx1 + 2, 142, "post", 1)
    cow_head(c, (lx0 + lx1) // 2 - 5, 129)
    # right bay: hay stacked high, bales
    rx0, rx1 = BAYS[1]
    for (bx, by, bw, bh) in ((rx0 + 1, 140, 16, 12), (rx0 + 17, 143, 14, 9), (rx0 + 6, 129, 15, 11)):
        c.box(bx, by, bx + bw, by + bh, ("gold", 2), ("gold", 1), ("gold", 3))
        for k in range(18):
            c.put(bx + 1 + (k * 5) % (bw - 1), by + 1 + (k * 3) % (bh - 1), "gold", 3)
        c.rect(bx + 4, by, bx + 4, by + bh, "post", 2)
        c.rect(bx + 10, by, bx + 10, by + bh, "post", 2)
    # the middle panel: a loft hatch above the trough
    c.rect(BCX - 7, 118, BCX + 6, 128, "post", 3)
    c.rect(BCX - 5, 120, BCX + 4, 128, "void", 0)
    c.rect(BCX - 5, 126, BCX + 4, 128, "gold", 2)
    c.rect(BCX - 7, 118, BCX + 6, 118, "post", 4)
    trough(c, BCX - 13, BCX + 13, 143)
    thatch_roof(c, BCX, 62, 108, 22, 69)
    hay_rick(c, 245, 10, 158, 130)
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
        if y0 is None or y0 > 130:
            continue
        thatch = ramp(x, y0) == "thatch"
        depth = (4 if thatch else int(round(2 + 3 * max(0.0, 1 - (y0 - 20) / 70)))) + (x * 5) % 3 - 1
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
            if ramp(x, y) in ("post", "stone", "gold") and ramp(x, y - 1) is None and y > 60:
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
