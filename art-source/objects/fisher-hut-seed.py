#!/usr/bin/env python3
"""fisher-hut-seed: the Brimmer fisher's hut at the water on the Delta map (note 138, O3 key frame).

Writes, all 144 px (9 tiles) wide and 144 px tall (16 rows of overhang above the 128 px lot for the
dome, chimney and smoke), anchored at the bottom edge:
  objects/fisher-hut.png and fisher-hut-winter.png: a low plank shopfront standing on tall dark
    stilts in the water (red tile eave, a fish-trade goods window either side of the door, a
    landing, a plank stair down the middle column), a net on two poles and a wicker eel trap at the
    left, a plank jetty with a trap at the right, reed clumps, and the domed turf burrow in the
    bank behind (the approved gardener mound, plain turf, soil face with stones, stone footing)
    with a round window and a smoking chimney. The door is an open dark doorway with a warm glow
    here; the door overlays cover it. Winter: the turf becomes the dark teal winter grass (needle
    ramp, same steps), snow on the dome, along the top of the soil face, on the tile eave, chimney
    cap, ledges and jetty, an ice edge on the water.
  objects/fisher-hut-door-shut.png and fisher-hut-door-open.png (144 by 144, transparent except the
    door; note 139): shut = the round plank door with iron hinges and ring (note 126 DR1, 21 by 25),
    open = the door ajar, its leaf swung in (narrow slab at the hinge side), the dark doorway
    beside it, and the hat peg with a hat hung out beside the door (the Brimmer sign of open).
  objects/fisher-hut-props.png (56 by 32): the put-out props, three separate sprites, bottom
    aligned, each in its own cell (x, y, w, h): sign board with a fish (0, 0, 16, 32), rack of rods
    (16, 0, 16, 32), fish bucket and crate (32, 16, 24, 16). Set out on the landing only while the
    counter serves (note 139 settled details 1 and 3); none covers a window or the door. Feet on
    the landing, picture row 129: sign cell at x 92, rack at x 45 (the gaps beside the door), bucket
    at x 26 under the left window sill.
Draw order in game: building, then a door overlay (shut when closed, open when the door or the
counter is open), then the props when the counter serves.
Anchor: the door's foot (72, 129), the middle column. Door tile (44, 40) on the Delta map, the 5th
tile from the left (picture x 64 to 79), last tile row; lot x 40 to 48, y 34 to 40, 9 by 7 tiles.

The seed of the shape pass (O3), now frozen (fisher-hut-shape-pass.py is the pass). Run from art-source/:
    python3 objects/fisher-hut-seed.py
Once the shape pass has run, set FROZEN = True: the PNGs are then the source and this script
refuses to write over them unless --force.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402
from mock_other_buildings import burrow_mound, reeds, smoke  # noqa: E402

FROZEN = True
NAMES = ("fisher-hut",)
SUFFIXES = (".png", "-winter.png", "-door-shut.png", "-door-open.png", "-props.png")
I = px.INDEX_OF

for _n in NAMES:
    for _s in SUFFIXES:
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")

W, H = 144, 144
OY = 16                   # overhang rows added above the 128 px drawing
DX, DB = 72, 113          # door centre x and foot row (drawing rows; picture row = + OY)
R = 10                    # door radius, as mb.door_round
WALL0, WALL1 = 86, 113    # plank wall rows
SX0, SX1 = 6, 127         # frontage extent
WATER0 = 115              # first water row
WALK = (60, 84)           # the plank stair, the middle column
SOIL_FACE = 60


def pad(a):
    return np.vstack([np.zeros((OY, a.shape[1]), a.dtype), a])


def doorway(c, cx, base):
    """The frame of mb.door_round with a dark opening and a soft warm fill low inside."""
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
                d = (base - y) / 14.0 + 0.15 * abs(x - cx) / R
                if d < 0.45:
                    c.put(x, y, "amber", 2)
                elif d < 0.7 and (x + y) % 2 == 0:
                    c.put(x, y, "amber", 1)
    c.rect(cx - R - 2, base + 1, cx + R + 2, base + 2, "stone", 3)
    c.rect(cx - R - 2, base + 3, cx + R + 2, base + 3, "stone", 1)


def fish_goods(c, x0, y0, x1, y1):
    """A window of fish-trade goods: hanging fish, floats, a coil of line, lures."""
    c.rect(x0, y0, x1, y1, "glass", 1)
    for y in range(y0, y1 + 1, 3):
        for x in range(x0, x1 + 1):
            if (x + y) % 5 == 0:
                c.put(x, y, "glass", 2)
    for k, fx in enumerate((x0 + 3, x0 + 8, x0 + 13)):  # hanging fish on strings
        c.rect(fx + 1, y0, fx + 1, y0 + 1, "linen", 3)
        c.rect(fx, y0 + 2, fx + 2, y0 + 6, "azure", 3 if k % 2 == 0 else 2)
        c.rect(fx, y0 + 2, fx, y0 + 5, "azure", 4)
        c.rect(fx + 1, y0 + 6, fx + 1, y0 + 7, "azure", 2)
        c.put(fx + 1, y0 + 3, "cream", 4)
        c.put(fx + 1, y0 + 5, "cream", 3)
    for lx in (x1 - 2, x1):  # lures
        c.rect(lx, y0, lx, y0 + 1, "linen", 3)
        c.rect(lx - 0, y0 + 2, lx, y0 + 4, "gold", 4)
    c.rect(x0, y1 - 1, x1, y1 - 1, "post", 3)  # the shelf
    c.rect(x0, y1, x1, y1, "post", 1)
    c.disc(x0 + 2, y1 - 3, 1.6, "fruit", 3)    # floats
    c.disc(x0 + 6, y1 - 3, 1.6, "cream", 4)
    c.disc(x0 + 10, y1 - 3, 1.6, "fruit", 3)
    for yy in range(y1 - 6, y1 - 1):           # a coil of line
        for xx in range(x0 + 13, x0 + 19):
            if (xx - x0 - 15.5) ** 2 + (yy - y1 + 3.5) ** 2 <= 6.5 and (xx + yy) % 2 == 0:
                c.put(xx, yy, "thatch", 4)


def wicker_trap(c, x, yb, w=9):
    """A domed round wicker eel trap standing on a deck."""
    cx = x + w // 2
    c.disc(cx, yb - 5, w / 2, "thatch", 4)
    c.rect(x, yb - 5, x + w - 1, yb, "thatch", 3)
    for yy in range(yb - 9, yb + 1):
        for xx in range(x, x + w):
            if c.ramp_at(xx, yy) == "thatch" and (xx + yy) % 3 == 0:
                c.put(xx, yy, "thatch", 1)
            elif c.ramp_at(xx, yy) == "thatch" and (xx - yy) % 3 == 0:
                c.put(xx, yy, "thatch", 5)
    c.rect(x, yb - 1, x + w - 1, yb, "thatch", 1)
    c.rect(cx, yb - 6, cx, yb - 3, "thatch", 0)  # the mouth


def building():
    c = mb.C(144, 128, 41)
    mb.mound(c, 72, 66, 8, 46, SOIL_FACE, 114)
    turf_to_leaf = {1: 1, 2: 2, 3: 3, 4: 3, 5: 4, 6: 4, 7: 4}
    r = np.random.default_rng(3)
    for y in range(c.h):
        for x in range(c.w):
            rp = c.ramp_at(x, y)
            if rp == "dirt":
                c.put(x, y, "soil", int(px.STEP_OF[c.a[y, x]]))
            elif rp == "turf":
                c.put(x, y, "leaf", turf_to_leaf[int(px.STEP_OF[c.a[y, x]])])
            elif rp == "bloom":
                c.put(x, y, "leaf", 4)
    for _ in range(50):  # stones in the soil face
        x, y = int(r.integers(14, 130)), int(r.integers(SOIL_FACE + 3, 108))
        if c.ramp_at(x, y) == "soil" and c.ramp_at(x + 3, y) == "soil":
            k = float(r.choice([1.5, 2, 2.5]))
            c.disc(x, y, k, "stone", 3)
            c.put(x - 1, y - 1, "stone", 4)
            c.rect(int(x - k), int(y + k), int(x + k), int(y + k), "stone", 1)
    for _ in range(40):  # tufts of long grass on the dome
        x, y = int(r.integers(14, 130)), int(r.integers(12, SOIL_FACE - 4))
        if c.ramp_at(x, y) == "leaf" and c.ramp_at(x, y - 2) == "leaf":
            c.put(x, y - 1, "leaf", 5)
            c.put(x + 1, y - 2, "leaf", 5)
            c.put(x - 1, y - 1, "leaf", 4)
    mb.chimney(c, 100, 3, 44, w=12, smoke=False)
    mb.window_round(c, 30, 67, r=4)
    # the water, then the plank frontage on stilts
    for y in range(WATER0, 128):
        for x in range(144):
            if WALK[0] - 1 <= x <= WALK[1] + 1:
                continue
            s = 3 if y == WATER0 else 4
            if (x + y * 5) % 11 in (0, 1, 2):
                s = 6
            if y == 127 and x % 3:
                s = 3
            c.put(x, y, "water", s)
    c.planks(SX0, WALL0, SX1, WALL1, "post", 3, 4, 2, pitch=5, vertical=True)
    c.rect(SX0 - 2, WALL1 + 1, SX1 + 2, WALL1 + 2, "post", 4)   # the landing edge
    c.rect(SX0 - 2, WALL1 + 3, SX1 + 2, WALL1 + 3, "post", 1)
    mb.shingles(c, 2, 131, 75, 85, "roof", 4, 3, 2)
    c.rect(2, 86, 131, 86, "post", 0)
    for sx in (10, 28, 50, 90, 108, 120):  # tall stilts standing in the water
        c.rect(sx, WALL1 + 4, sx + 3, 127, "post", 2)
        c.rect(sx, WALL1 + 4, sx, 127, "post", 3)
        c.rect(sx + 3, WALL1 + 4, sx + 3, 127, "post", 0)
        c.rect(sx - 1, 121, sx + 4, 121, "water", 5)  # the water line on the post
        c.rect(sx - 1, 122, sx + 4, 122, "water", 5)
    for k, (sx0, sx1) in enumerate(((59, 85), (60, 84), (61, 83), (62, 82))):  # the stair down
        y0 = 114 + 4 * k
        c.rect(sx0, y0, sx1, y0 + 2, "post", 4 if k % 2 == 0 else 3)
        c.rect(sx0, y0 + 3, sx1, y0 + 3, "post", 1)
    for wx0, wx1 in ((24, 44), (107, 125)):  # two goods windows
        c.rect(wx0 - 2, 88, wx1 + 2, 89, "post", 4)
        c.rect(wx0 - 2, 90, wx0 - 2, 102, "post", 4)
        c.rect(wx1 + 2, 90, wx1 + 2, 102, "post", 2)
        c.rect(wx0 - 2, 101, wx1 + 2, 103, "post", 4)
        c.rect(wx0 - 2, 103, wx1 + 2, 103, "post", 1)
        fish_goods(c, wx0, 90, wx1, 100)
    doorway(c, DX, DB)
    # a net drying on two poles at the left, in front of the wall
    for y in range(79, 103):
        for x in range(5, 17):
            if x % 4 == 0 or y % 4 == 0:
                c.put(x, y, "cream", 3 if (x + y) % 2 else 2)
    for x in range(5, 17):
        if x % 3 == 0:
            c.disc(x, 79, 1.3, "fruit", 3)  # cork floats
        if x % 4 == 1:
            c.put(x, 103, "stone", 3)       # lead weights
    for sx in (3, 17):
        c.rect(sx, 76, sx + 1, 113, "post", 3)
        c.rect(sx, 76, sx, 113, "post", 4)
        c.rect(sx + 1, 76, sx + 1, 113, "post", 1)
    wicker_trap(c, 6, 113)
    # the plank jetty going out to the right, with a trap
    c.rect(128, 113, 143, 115, "post", 3)
    c.rect(128, 113, 143, 113, "post", 4)
    c.rect(128, 116, 143, 116, "post", 1)
    for x in range(131, 143, 4):
        c.rect(x, 113, x, 115, "post", 1)
    for sx in (131, 139):
        c.rect(sx, 117, sx + 2, 127, "post", 2)
        c.rect(sx, 117, sx, 127, "post", 3)
        c.rect(sx - 1, 121, sx + 3, 121, "water", 5)
    wicker_trap(c, 132, 112)
    for cx in (3, 24, 41, 100, 117, 140):  # reed clumps
        reeds(c, cx - 3, cx + 3, 127, 4, cx)
    c.outline()
    return c.a.copy()


def overlay_shut():
    c = mb.C(144, 128, 5)
    mb.door_round(c, DX, DB, ("cloth", 3), ("cloth", 4), ("cloth", 1))
    return c.a.copy()


def overlay_open():
    c = mb.C(144, 128, 6)
    doorway(c, DX, DB)
    cy = DB - 14
    x0 = DX - R   # the leaf swung in: a narrow slab at the hinge side, edge on
    for y in range(cy - R + 2, DB + 1):
        for x in range(x0, x0 + 6):
            if (x - DX) ** 2 + (y - cy) ** 2 <= R * R + R * 0.6 or y >= cy:
                k = x - x0
                c.put(x, y, "cloth", 1 if k == 5 else 4 if k == 0 else 3)
    for yy in (cy - 4, cy + 7):
        c.rect(x0, yy, x0 + 5, yy, "stone", 1)
        c.rect(x0, yy + 1, x0 + 5, yy + 1, "stone", 0)
    c.rect(x0 + 2, cy - 1, x0 + 3, cy, "stone", 4)
    mb.hat_peg(c, DX + R + 5, DB - 26, 2)
    return c.a.copy()


def props():
    out = np.zeros((32, 56), np.uint8)
    s = mb.C(16, 32, 11)  # sign board on a post, with a fish
    s.rect(6, 13, 7, 31, "post", 2)
    s.rect(6, 13, 6, 31, "post", 3)
    s.box(1, 2, 12, 14, ("post", 3), ("post", 1), ("post", 4))
    s.disc(6, 8, 2.8, "azure", 3)
    s.rect(3, 7, 8, 8, "azure", 3)
    s.rect(9, 5, 10, 11, "azure", 2)
    s.put(4, 7, "cream", 4)
    s.rect(6, 0, 7, 1, "stone", 1)
    s.outline()
    out[:, 0:16] = s.a
    k = mb.C(16, 32, 13)  # a rack of rods
    k.rect(2, 28, 3, 31, "post", 2)
    k.rect(12, 28, 13, 31, "post", 2)
    k.rect(1, 24, 14, 26, "post", 3)
    k.rect(1, 24, 14, 24, "post", 4)
    k.rect(1, 27, 14, 27, "post", 1)
    for i, rx in enumerate((4, 7, 10, 13)):
        k.line(rx, 25, rx - 2 + i, 2 + i, "post", 2)
        k.line(rx + 1, 25, rx - 1 + i, 2 + i, "post", 3)
        k.put(rx - 2 + i, 2 + i, "gold", 3)
    k.line(4, 3, 4, 11, "linen", 3)
    k.outline()
    out[:, 16:32] = k.a
    b = mb.C(24, 16, 12)  # a bucket of fish beside a crate
    b.rect(2, 6, 9, 15, "post", 3)
    b.rect(2, 6, 2, 15, "post", 4)
    b.rect(9, 6, 9, 15, "post", 1)
    b.rect(2, 8, 9, 8, "stone", 2)
    b.rect(2, 12, 9, 12, "stone", 2)
    b.rect(3, 5, 8, 5, "azure", 2)
    for fx, col in ((3, 3), (6, 4)):
        b.rect(fx, 3, fx + 1, 5, "azure", col)
        b.put(fx, 2, "cream", 3)
    mb.crate(b, 12, 8, 10, 8)
    b.outline()
    out[16:32, 32:56] = b.a
    return out


def snow(a):
    h, w = a.shape
    out = a.copy()
    S7, S5 = I[("lawn", 7)], I[("lawn", 5)]
    for y in range(h):  # the winter grass: the approved winters turn leaf into needle, same step
        for x in range(w):
            if a[y, x] and px.RAMP_OF[a[y, x]] == "leaf":
                out[y, x] = I[("needle", min(6, int(px.STEP_OF[a[y, x]])))]
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    for x in range(w):  # the dome: a cap from each column's top edge
        y0 = next((y for y in range(h) if ramp(x, y) in ("leaf", "stone") and ramp(x, y - 1) is None), None)
        if y0 is None or y0 > 62:
            continue
        depth = int(round(3 + 4 * max(0.0, 1 - (y0 - 8) / 40))) + (x * 5) % 3 - 1
        if 99 <= x <= 112 and y0 < 14:
            depth = 3  # the chimney cap
        for d in range(depth):
            y = y0 + d
            if ramp(x, y) in ("leaf", "stone"):
                out[y, x] = S7 if d < depth - 1 else S5
    for x in range(w):  # a ledge of snow along the top of the soil face
        for y in range(40, h):
            if ramp(x, y) == "leaf" and ramp(x, y + 1) == "soil":
                for d in range(3):
                    if ramp(x, y - d) == "leaf":
                        out[y - d, x] = S7 if d else S5
                out[y + 1, x] = S5 if (x * 3) % 4 else out[y + 1, x]
                break
    for x in range(w):  # the tile eave: a drift along its top
        for y in range(70, 90):
            if ramp(x, y) == "roof" and ramp(x, y - 1) != "roof":
                for d in range(3):
                    if ramp(x, y + d) == "roof":
                        out[y + d, x] = S7 if d < 2 else S5
                break
    for y in range(1, h):  # open ledges: net poles, jetty, traps, stair, chimney cap
        x = 0
        while x < w:
            if ramp(x, y) in ("post", "thatch", "stone") and ramp(x, y - 1) is None and y > 70:
                x1 = x
                while x1 + 1 < w and ramp(x1 + 1, y) in ("post", "thatch", "stone") and ramp(x1 + 1, y - 1) is None:
                    x1 += 1
                for xx in range(x, x1 + 1):
                    out[y - 1, xx] = S7
                    out[y, xx] = S5
                x = x1
            x += 1
    for x in range(w):  # an ice edge on the water
        if ramp(x, WATER0) == "water" and ramp(x, WATER0 - 1) is None and x % 5 < 3:
            out[WATER0, x] = S5
            out[WATER0 + 1, x] = I[("water", 6)]
    return out


def with_smoke(a, x=106, y=2, n=5):
    c = mb.C(a.shape[1], a.shape[0], 1)
    c.a = a.copy()
    smoke(c, x, y, n)
    return c.a


a = building()
fa = lambda arr: with_smoke(pad(arr), 106, OY + 1, 5)
px.write_indexed(fa(a), os.path.join(HERE, "fisher-hut.png"))
px.write_indexed(fa(snow(a)), os.path.join(HERE, "fisher-hut-winter.png"))
px.write_indexed(pad(overlay_shut()), os.path.join(HERE, "fisher-hut-door-shut.png"))
px.write_indexed(pad(overlay_open()), os.path.join(HERE, "fisher-hut-door-open.png"))
px.write_indexed(props(), os.path.join(HERE, "fisher-hut-props.png"))
print("wrote fisher-hut, -winter, -door-shut, -door-open, -props", pad(a).shape)
