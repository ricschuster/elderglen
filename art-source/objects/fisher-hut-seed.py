#!/usr/bin/env python3
"""fisher-hut-seed: the Brimmer fisher's hut at the water on the Delta map (note 138, O3 key frame).

Writes, all 144 px (9 tiles) wide and 128 px tall, anchored at the bottom edge:
  objects/fisher-hut.png and fisher-hut-winter.png: a low plank shopfront on short stilts over
    reeds (red tile eave, a goods window either side of the door, a landing with steps down to the
    reeds), a net drying on poles at the left, eel traps and a small jetty at the right, and the
    turf-roofed burrow in the bank behind (the approved gardener mound recipe: turf top with crop
    rows, dark soil face set with stones, stone footing) with a round window and a smoking
    chimney. The door is an open doorway in this picture (dark, warm inside); the door overlays
    cover it. Winter: snow on the turf, the tile eave, chimney cap, jetty and net poles, no speckle.
  objects/fisher-hut-door-shut.png and fisher-hut-door-open.png (144 by 128, transparent except the
    door; note 139): shut = the round plank door with iron hinges and ring (note 126 DR1, 21 by 25),
    open = the door ajar, its leaf swung in (narrow slab at the hinge side), the dark doorway
    beside it, and the hat peg with a hat hung out beside the door (the Brimmer sign of open).
  objects/fisher-hut-props.png (72 by 32): the put-out props, three separate sprites, bottom
    aligned, each in its own cell (x, y, w, h): sign board with a fish (0, 0, 24, 32), fish bucket
    and crate (24, 0, 24, 32), rack of rods (48, 0, 24, 32). Set out on the landing and jetty only
    while the counter serves (note 139 settled details 1 and 3); their feet stand at y 119, the
    landing edge.
Draw order in game: building, then a door overlay (shut when closed, open when the door or the
counter is open), then the props when the counter serves.
Anchor: the door's foot (72, 118), the middle column. Door tile (44, 40) on the Delta map, the 5th
tile from the left (picture x 64 to 79), last tile row; lot x 40 to 48, y 34 to 40, 9 by 7 tiles.

The seed of the shape pass (O3). Run from art-source/:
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

FROZEN = False
NAMES = ("fisher-hut",)
SUFFIXES = (".png", "-winter.png", "-door-shut.png", "-door-open.png", "-props.png")
I = px.INDEX_OF

for _n in NAMES:
    for _s in SUFFIXES:
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")

W, H = 144, 128
DX, DB = 72, 118          # door centre x and foot row
R = 10                    # door radius, as mb.door_round
WALL0, WALL1 = 90, 118    # plank wall rows
SX0, SX1 = 6, 127         # frontage extent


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
    c.rect(cx - R - 2, base + 1, cx + R + 2, base + 2, "stone", 3)
    c.rect(cx - R - 2, base + 3, cx + R + 2, base + 3, "stone", 1)


def building():
    c = mb.C(W, H, 41)
    burrow_mound(c, 72, 70, 26, 52, 64, 120)
    mb.chimney(c, 100, 12, 56, w=12, smoke=False)
    smoke(c, 106, 9, 5)
    mb.window_round(c, 30, 70)
    # the plank frontage
    c.planks(SX0, WALL0, SX1, WALL1, "post", 3, 4, 2, pitch=5, vertical=True)
    c.rect(SX0 - 2, WALL1 + 1, SX1 + 2, WALL1 + 3, "post", 4)   # the landing edge
    c.rect(SX0 - 2, WALL1 + 3, SX1 + 2, WALL1 + 3, "post", 1)
    c.rect(SX0 - 2, WALL1 + 4, SX1 + 2, WALL1 + 4, "post", 0)
    mb.shingles(c, 2, 131, 79, 90, "roof", 4, 3, 2)
    c.rect(2, 91, 131, 91, "post", 0)
    for sx in (10, 34, 54, 90, 110):  # short stilts under the landing
        c.rect(sx, WALL1 + 5, sx + 3, 127, "post", 2)
        c.rect(sx, WALL1 + 5, sx, 127, "post", 3)
    for k, (sx0, sx1) in enumerate(((62, 82), (64, 80), (66, 78))):  # steps down to the reeds
        c.rect(sx0, 121 + 2 * k + 1, sx1, 122 + 2 * k + 1, "post", 4 if k % 2 == 0 else 3)
        c.rect(sx0, 122 + 2 * k + 1, sx1, 122 + 2 * k + 1, "post", 1)
    for wx0 in (24, 94):  # two goods windows
        c.rect(wx0 - 3, 95, wx0 + 29, 96, "post", 4)
        c.rect(wx0 - 3, 96, wx0 - 3, 113, "post", 4)
        c.rect(wx0 + 29, 96, wx0 + 29, 113, "post", 2)
        c.rect(wx0 - 3, 113, wx0 + 29, 115, "post", 4)
        c.rect(wx0 - 3, 115, wx0 + 29, 115, "post", 1)
        mb.bay_goods(c, wx0, 97, wx0 + 26, 112)
        c.rect(wx0 - 3, 94, wx0 + 29, 94, "post", 0)
    doorway(c, DX, DB)
    # a net drying on two poles at the left, in front of the wall
    for sx in (3, 20):
        c.rect(sx, 82, sx + 1, 120, "post", 3)
        c.rect(sx, 82, sx, 120, "post", 4)
    for y in range(86, 108):
        for x in range(5, 20):
            if (x + y) % 3 == 0 or (x - y) % 4 == 0:
                c.put(x, y, "linen", 3 if y < 98 else 2)
    # the jetty at the right, with its piles, and eel traps
    c.rect(128, 119, 143, 122, "post", 3)
    c.rect(128, 119, 143, 119, "post", 4)
    c.rect(128, 123, 143, 123, "post", 1)
    for sx in (131, 140):
        c.rect(sx, 124, sx + 2, 127, "post", 2)
    for tx in (126, 136):
        c.disc(tx + 4, 113, 4, "thatch", 4)
        c.rect(tx, 113, tx + 8, 118, "thatch", 3)
        c.rect(tx, 115, tx + 8, 115, "thatch", 1)
        c.rect(tx, 118, tx + 8, 118, "thatch", 1)
        c.rect(tx + 4, 112, tx + 4, 118, "thatch", 1)
    for x in range(0, W):  # water in the gaps between the stilts
        for y in (126, 127):
            if c.ramp_at(x, y) is None:
                c.put(x, y, "wet", 2 if (x + y) % 3 else 3)
    reeds(c, 0, W, 127, 34, 5)
    c.outline()
    return c.a.copy()


def overlay_shut():
    c = mb.C(W, H, 5)
    mb.door_round(c, DX, DB, ("cloth", 3), ("cloth", 4), ("cloth", 1))
    return c.a.copy()


def overlay_open():
    c = mb.C(W, H, 6)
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
    out = np.zeros((32, 72), np.uint8)
    s = mb.C(24, 32, 11)  # sign board on a post, with a fish
    s.rect(11, 15, 12, 31, "post", 2)
    s.rect(11, 15, 11, 31, "post", 3)
    s.box(1, 2, 22, 16, ("post", 3), ("post", 1), ("post", 4))
    s.disc(10, 9, 3.5, "azure", 3)
    s.rect(6, 8, 13, 9, "azure", 3)
    s.rect(13, 6, 17, 12, "azure", 2)
    s.put(7, 8, "cream", 4)
    s.rect(11, 0, 12, 1, "stone", 1)
    s.outline()
    out[:, 0:24] = s.a
    b = mb.C(24, 32, 12)  # a bucket of fish beside a crate of eels
    b.rect(2, 22, 11, 30, "post", 3)
    b.rect(2, 22, 2, 30, "post", 4)
    b.rect(11, 22, 11, 30, "post", 1)
    b.rect(2, 24, 11, 24, "stone", 2)
    b.rect(2, 28, 11, 28, "stone", 2)
    b.rect(3, 21, 10, 21, "azure", 2)
    for fx, col in ((3, 3), (6, 4), (8, 3)):
        b.rect(fx, 19, fx + 2, 21, "azure", col)
        b.put(fx + 1, 18, "azure", col)
        b.put(fx, 18, "cream", 3)
    b.line(3, 22, 10, 17, "stone", 2)
    mb.crate(b, 13, 23, 10, 8)
    b.rect(14, 22, 21, 22, "wet", 3)
    b.outline()
    out[:, 24:48] = b.a
    k = mb.C(24, 32, 13)  # a rack of rods
    k.rect(3, 28, 5, 31, "post", 2)
    k.rect(18, 28, 20, 31, "post", 2)
    k.rect(2, 24, 21, 26, "post", 3)
    k.rect(2, 24, 21, 24, "post", 4)
    k.rect(2, 27, 21, 27, "post", 1)
    for i, rx in enumerate((6, 10, 14, 18)):
        k.line(rx, 25, rx - 3 + i, 2 + i, "post", 2)
        k.line(rx + 1, 25, rx - 2 + i, 2 + i, "post", 3)
        k.put(rx - 3 + i, 2 + i, "gold", 3)
    k.line(8, 3, 8, 12, "linen", 3)
    k.outline()
    out[:, 48:72] = k.a
    return out


def snow(a):
    h, w = a.shape
    out = a.copy()
    S7, S5 = I[("lawn", 7)], I[("lawn", 5)]
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    for x in range(w):  # the mound: a cap from each column's top edge
        y0 = next((y for y in range(h) if ramp(x, y) in ("turf", "stone") and ramp(x, y - 1) is None), None)
        if y0 is None or y0 > 62:
            continue
        depth = int(round(3 + 4 * max(0.0, 1 - (y0 - 26) / 40))) + (x * 5) % 3 - 1
        if 99 <= x <= 112 and y0 < 30:
            depth = 3  # the chimney cap
        for d in range(depth):
            y = y0 + d
            if ramp(x, y) in ("turf", "stone"):
                out[y, x] = S7 if d < depth - 1 else S5
    for x in range(w):  # the tile eave: a drift along its top
        for y in range(76, 92):
            if ramp(x, y) == "roof" and ramp(x, y - 1) != "roof":
                for d in range(3):
                    if ramp(x, y + d) == "roof":
                        out[y + d, x] = S7 if d < 2 else S5
                break
    for y in range(1, h):  # open ledges: net poles, jetty, traps, landing steps
        x = 0
        while x < w:
            if ramp(x, y) in ("post", "thatch", "stone") and ramp(x, y - 1) is None and y > 80:
                x1 = x
                while x1 + 1 < w and ramp(x1 + 1, y) in ("post", "thatch", "stone") and ramp(x1 + 1, y - 1) is None:
                    x1 += 1
                for xx in range(x, x1 + 1):
                    out[y - 1, xx] = S7
                    out[y, xx] = S5
                x = x1
            x += 1
    return out


a = building()
px.write_indexed(a, os.path.join(HERE, "fisher-hut.png"))
px.write_indexed(snow(a), os.path.join(HERE, "fisher-hut-winter.png"))
px.write_indexed(overlay_shut(), os.path.join(HERE, "fisher-hut-door-shut.png"))
px.write_indexed(overlay_open(), os.path.join(HERE, "fisher-hut-door-open.png"))
px.write_indexed(props(), os.path.join(HERE, "fisher-hut-props.png"))
print("wrote fisher-hut, -winter, -door-shut, -door-open, -props", a.shape)
