#!/usr/bin/env python3
"""forge-hut-seed: the dwarf forge hut on the Mountain (note 138, O2 key frame).

Writes, all 160 px (10 tiles) wide:
  objects/forge-hut.png and forge-hut-winter.png (160 by 150): squat rough dwarf masonry set into
    the Mountain slope, turf and rock banked over the back and both sides (rockier and lighter on
    top than the O1 mock), a broad chimney with a glow rising out of the bank, a brass lamp that
    stays lit, and one wide dressed stone arch (voussoirs, carved keystone) with the forge, anvil
    and quench tub glowing inside. The arch IS the door: it covers the door tile. Winter: snow on
    the bank, chimney cap, keystone and ledges, no speckle.
  objects/forge-hut-door-shut.png and forge-hut-door-open.png (160 by 150, transparent except the
    door leaves; note 139): shut = timber double doors in the arch with iron straps and rings,
    open = the leaves swung back flat against the stone either side of the arch.
  objects/forge-hut-props.png (80 by 32): the put-out props, three separate sprites, bottom
    aligned, each in its own cell (x, y, w, h): sign board (0, 0, 24, 32), bench with lamps and
    tools for sale (24, 0, 32, 32), ore crate (56, 0, 24, 32). Set out in front only while the
    counter serves (note 139 settled detail 1 and 3).
Draw order in game: building, then a door overlay (shut when closed, open when the door or the
counter is open), then the props when the counter serves.
Anchor: the door's foot (56, 149), the arch centre. Door tile (18, 46) on the Mountain map, the
4th tile from the left (picture x 48 to 63); lot x 15 to 24, y 40 to 46, 10 by 7 tiles, the
picture overhangs upward only for the chimney.
Winter props: none (they are indoors goods; the shape pass may add a snow cap to the sign).

The seed of the shape pass (O2). Run from art-source/:
    python3 objects/forge-hut-seed.py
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

FROZEN = False
NAMES = ("forge-hut",)
SUFFIXES = (".png", "-winter.png", "-door-shut.png", "-door-open.png", "-props.png")
I = px.INDEX_OF

for _n in NAMES:
    for _s in SUFFIXES:
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")

W, H = 160, 150
ACX, ASPR = 56, 122          # arch centre x, springing line y
ORX, ORY = 34, 24            # outer arch radii
IRX, IRY = 27, 18            # opening radii
FACE = 78                    # top of the masonry face


def arch_in(x, y, rx, ry):
    if y >= ASPR:
        return abs(x - ACX) <= rx
    return ((x - ACX) / rx) ** 2 + ((y - ASPR) / ry) ** 2 <= 1


def brass_lamp(c, x, y):
    """A hanging brass lamp that stays lit: iron bracket, brass frame, amber glass, dithered glow."""
    for yy in range(y - 4, y + 20):
        for xx in range(x - 12, x + 13):
            if (xx - x) ** 2 + (yy - y - 6) ** 2 <= 110 and (xx + yy) % 2 == 0 and c.ramp_at(xx, yy) in ("stone", "turf"):
                c.put(xx, yy, "amber", 1)
    c.rect(x - 6, y - 3, x, y - 3, "stone", 1)
    c.rect(x, y - 3, x, y, "stone", 1)
    c.rect(x - 3, y + 1, x + 3, y + 1, "gold", 2)
    c.rect(x - 2, y, x + 2, y, "gold", 3)
    c.rect(x - 3, y + 2, x + 3, y + 9, "gold", 2)
    c.rect(x - 2, y + 3, x + 2, y + 8, "amber", 3)
    c.rect(x - 1, y + 4, x + 1, y + 7, "gold", 3)
    c.put(x, y + 5, "gold", 4)
    c.rect(x - 3, y + 10, x + 3, y + 10, "gold", 1)
    c.rect(x - 3, y + 2, x - 3, y + 9, "gold", 4)


def building():
    c = mb.C(W, H, 44)
    top = lambda x: int(26 + 0.3 * abs(x - 112) + 3 * math.sin(x * 0.2))
    c.masonry(0, FACE, 159, 149, ch=6)
    mb.chimney(c, 100, 0, 40, w=24, smoke=False, cap_extra=2)
    for x in range(W):  # the slope: a lighter turf mantle over bare rock with strata and boulders
        for y in range(top(x), FACE + 4):
            d = y - top(x)
            if d < 7 + int(2 * math.sin(x * 0.7)):  # turf mantle
                s = 5 if d < 2 else 4 if d < 4 else 3
                if (x + y) % 9 == 0:
                    s = max(s - 1, 2)
                c.put(x, y, "turf", s)
            else:  # rock
                s = 3 if (x * 3 + y) % 8 > 1 else 2
                if (y // 5) % 2 == 0 and (x + y * 2) % 13 == 0:
                    s = 1
                if d % 6 == 0 and (x // 7 + d // 6) % 3:
                    s = 4
                c.put(x, y, "stone", s)
    for x in range(W):  # turf tufts at the chimney's foot
        for y in range(34, 40):
            if 99 <= x <= 125 and y > 35 + (x * 7) % 4:
                c.put(x, y, "turf", 3 if (x + y) % 3 else 4)
    r = np.random.default_rng(5)
    for _ in range(16):  # boulders set in the rock
        x, y = int(r.integers(6, 154)), int(r.integers(40, FACE - 6))
        if c.ramp_at(x, y) == "stone":
            k = float(r.choice([3, 4, 5]))
            c.disc(x, y, k, "stone", 3)
            c.disc(x - 1, y - 1, k - 1.5, "stone", 4)
            c.rect(int(x - k), int(y + k), int(x + k), int(y + k), "stone", 1)
    for x in range(W):  # a ledge where the slope meets the face
        for y in range(FACE - 3, FACE + 3):
            if y > FACE - 3 + int(2 * math.sin(x * 0.3)):
                c.put(x, y, "stone", 2 if (x + y) % 3 else 4)
        c.put(x, FACE + 3, "stone", 1)
    lb = lambda y: 2 + int(4 * (149 - y) / 71)
    rb = lambda y: 9 + int(12 * (149 - y) / 71)
    for y in range(FACE + 4, H):  # banks of bare rock down both sides, turf only at the top
        for x in range(W):
            if x < lb(y) + int(1.5 * math.sin(y * 0.4)) or x > 159 - rb(y) - int(2 * math.sin(y * 0.5 + 1)):
                v = c.rng.random()
                if y < FACE + 10 and v < 0.6:
                    c.put(x, y, "turf", 3)
                else:
                    c.put(x, y, "stone", 2 if v < 0.55 else 3 if v < 0.9 else 4)
    # the dressed arch
    for y in range(ASPR - ORY - 8, H):
        for x in range(0, 120):
            if arch_in(x, y, ORX, ORY) and not arch_in(x, y, IRX, IRY):
                ang = math.atan2(ASPR - y, x - ACX) if y < ASPR else None
                if ang is not None:
                    u = ang / (math.pi / 9)
                    s = 4 if int(u) % 2 else 3
                    if u % 1 < 0.1:
                        s = 1
                else:
                    s = 4 if ((y - ASPR) // 8) % 2 == (x < ACX) else 3
                    if (y - ASPR) % 8 == 7:
                        s = 1
                if y < ASPR and not arch_in(x, y + 1, ORX, ORY):
                    s = 4
                c.put(x, y, "stone", s)
    ky = ASPR - ORY
    c.rect(ACX - 6, ky - 7, ACX + 6, ky + 4, "stone", 4)  # keystone, carved
    c.rect(ACX - 6, ky - 7, ACX - 6, ky + 4, "stone", 1)
    c.rect(ACX + 6, ky - 7, ACX + 6, ky + 4, "stone", 1)
    c.rect(ACX - 6, ky - 7, ACX + 6, ky - 7, "stone", 1)
    for k in range(4):
        c.put(ACX - k, ky - 4 + k, "stone", 0)
        c.put(ACX + k, ky - 4 + k, "stone", 0)
        c.put(ACX - k, ky + 2 - k, "stone", 0)
        c.put(ACX + k, ky + 2 - k, "stone", 0)
    c.rect(ACX - 38, 149, ACX + 38, 149, "stone", 1)  # the step
    c.rect(ACX - 37, 148, ACX + 37, 148, "stone", 4)
    inside = [(x, y) for y in range(ASPR - IRY, H) for x in range(0, 120) if arch_in(x, y, IRX, IRY)]
    for x, y in inside:  # dark inside, back wall and hearth glow
        c.put(x, y, "void", 0)
    for x, y in inside:
        d = abs(x - 42) / 22.0 + (149 - y) / 34.0
        if d < 0.55 or (d < 0.95 and (x + y) % 2 == 0):
            c.put(x, y, "amber", 2 if d < 0.4 else 1)
        elif y > 118 and (x // 6 + y // 6) % 5 == 0:
            c.put(x, y, "stone", 0)
    c.rect(31, 135, 49, 148, "stone", 1)  # the forge hearth
    c.rect(34, 140, 46, 148, "amber", 3)
    c.rect(37, 143, 43, 148, "gold", 3)
    c.rect(30, 128, 50, 134, "stone", 2)
    c.rect(30, 128, 50, 128, "stone", 4)
    mb.anvil(c, 55, 135)
    c.box(72, 138, 82, 148, ("post", 3), ("post", 1), ("post", 4))  # quench tub
    c.rect(74, 140, 80, 142, "water", 3)
    c.rect(74, 140, 80, 140, "water", 5)
    brass_lamp(c, 126, 86)
    c.rect(106, 3, 118, 4, "amber", 1)  # the chimney glow
    c.rect(108, 4, 116, 4, "gold", 2)
    c.outline()
    return c.a.copy(), inside


def overlay_shut(inside):
    c = mb.C(W, H, 5)
    for x, y in inside:
        k = (x - (ACX - IRX)) % 5
        c.put(x, y, "post", 1 if k == 4 else 4 if k == 0 else 3)
        if x in (ACX - 1, ACX):
            c.put(x, y, "post", 0)
    for yy in (ASPR - 12, ASPR + 6, ASPR + 24):
        for x in range(ACX - IRX, ACX + IRX + 1):
            if arch_in(x, yy, IRX, IRY):
                c.put(x, yy, "stone", 1)
                c.put(x, yy + 1, "stone", 3 if x % 4 else 4)
                c.put(x, yy + 2, "stone", 0)
    for x, y in inside:
        if (x - ACX) % 9 == 4 and y % 6 == 3:
            c.put(x, y, "stone", 4)
    inset = set(inside)
    for x, y in inside:  # a dark edge where the leaves meet the jambs
        if (x - 1, y) not in inset or (x + 1, y) not in inset or (x, y - 1) not in inset:
            c.put(x, y, "post", 1)
    c.ring(ACX - 6, 126, 3.5, "stone", 4)
    c.ring(ACX + 6, 126, 3.5, "stone", 4)
    c.rect(ACX - 7, 121, ACX - 5, 122, "stone", 2)
    c.rect(ACX + 5, 121, ACX + 7, 122, "stone", 2)
    return c.a.copy()


def overlay_open():
    c = mb.C(W, H, 6)
    for lx0, lx1 in ((6, 20), (92, 106)):  # leaves flat against the stone either side
        for x in range(lx0, lx1 + 1):
            for y in range(102, 150):
                if (y - 102) + min(x - lx0, lx1 - x) < 3:
                    continue
                k = (x - lx0) % 5
                c.put(x, y, "post", 1 if k == 4 else 4 if k == 0 else 3)
        c.rect(lx0, 148, lx1, 149, "post", 1)
        for x in (lx0, lx1):
            c.rect(x, 105, x, 149, "post", 1)
        c.rect(lx0, 104, lx1, 104, "post", 1)
        for yy in (110, 128, 142):
            c.rect(lx0, yy, lx1, yy + 2, "stone", 1)
            c.rect(lx0, yy, lx1, yy, "stone", 3)
            for x in range(lx0 + 2, lx1, 5):
                c.put(x, yy + 1, "stone", 4)
    c.rect(20, 114, 21, 119, "stone", 0)  # hinges
    c.rect(20, 138, 21, 143, "stone", 0)
    c.rect(91, 114, 92, 119, "stone", 0)
    c.rect(91, 138, 92, 143, "stone", 0)
    return c.a.copy()


def props():
    out = np.zeros((32, 80), np.uint8)
    s = mb.C(24, 32, 11)  # sign board on a post
    s.rect(11, 15, 12, 31, "post", 2)
    s.rect(11, 15, 11, 31, "post", 3)
    s.box(1, 2, 22, 16, ("post", 3), ("post", 1), ("post", 4))
    s.rect(7, 5, 15, 6, "stone", 1)  # an anvil glyph
    s.rect(9, 7, 13, 8, "stone", 1)
    s.rect(8, 9, 14, 11, "stone", 1)
    s.rect(10, 12, 12, 13, "stone", 1)
    s.rect(11, 0, 12, 1, "stone", 1)
    s.outline()
    out[:, 0:24] = s.a
    b = mb.C(32, 32, 12)  # bench with lamps and tools for sale
    b.rect(0, 20, 31, 22, "post", 4)
    b.rect(0, 23, 31, 23, "post", 1)
    for lx in (2, 27):
        b.rect(lx, 24, lx + 1, 31, "post", 2)
    for lx in (3, 11):
        b.rect(lx, 11, lx + 4, 19, "gold", 2)
        b.rect(lx + 1, 13, lx + 3, 17, "amber", 3)
        b.rect(lx + 2, 14, lx + 2, 16, "gold", 3)
        b.rect(lx + 1, 9, lx + 3, 10, "gold", 1)
    b.rect(20, 16, 20, 19, "post", 2)  # a hammer and tongs laid on the bench
    b.rect(18, 13, 22, 15, "stone", 3)
    b.rect(18, 13, 22, 13, "stone", 4)
    b.line(25, 19, 29, 13, "stone", 2)
    b.line(26, 19, 30, 14, "stone", 2)
    b.outline()
    out[:, 24:56] = b.a
    k = mb.C(24, 32, 13)  # an ore crate, heaped
    mb.crate(k, 2, 17, 20, 15)
    for i in range(16):
        k.put(4 + (i * 5) % 16, 14 + (i * 3) % 4, "stone", 3 if i % 2 else 4)
        k.put(5 + (i * 7) % 14, 15 + i % 3, "gold", 2 if i % 4 == 0 else 3)
    k.rect(3, 16, 20, 16, "stone", 2)
    k.outline()
    out[:, 56:80] = k.a
    return out


def snow(a):
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    for x in range(w):  # the bank: a cap from the slope's top edge, ragged underneath
        for y in range(h):
            if ramp(x, y) in ("turf", "stone") and ramp(x, y - 1) is None and 20 < y < FACE:
                depth = 8 + ((x * 5) % 4) + (2 if x % 7 == 0 else 0)
                for d in range(depth):
                    if ramp(x, y + d) in ("turf", "stone"):
                        out[y + d, x] = I[("lawn", 7 if d < depth - 1 else 5)]
    for x in range(w):  # a drift along the rock ledge above the face
        for y in range(FACE - 9, FACE + 3):
            if ramp(x, y) == "stone" and ramp(x, y - 1) == "turf" and (x * 3) % 5 < 3:
                out[y, x] = I[("lawn", 7)]
                out[y + 1, x] = I[("lawn", 5)] if ramp(x, y + 1) == "stone" else out[y + 1, x]
    for y in range(1, h):  # stone ledges with open air above: chimney cap, keystone, step
        x = 0
        while x < w:
            if ramp(x, y) == "stone" and ramp(x, y - 1) is None:
                x1 = x
                while x1 + 1 < w and ramp(x1 + 1, y) == "stone" and ramp(x1 + 1, y - 1) is None:
                    x1 += 1
                if x1 - x >= 2:
                    for xx in range(x, x1 + 1):
                        out[y - 1, xx] = I[("lawn", 7)]
                        out[y, xx] = I[("lawn", 5)]
                x = x1
            x += 1
    ky = ASPR - ORY
    for x in range(ACX - 5, ACX + 6):  # the keystone's top
        out[ky - 8, x] = I[("lawn", 7)]
        out[ky - 7, x] = I[("lawn", 5)]
    for x in range(ACX - ORX + 2, ACX + ORX - 1):  # the step
        if ramp(x, 148) == "stone":
            out[148, x] = I[("lawn", 5)]
    return out


a, inside = building()
px.write_indexed(a, os.path.join(HERE, "forge-hut.png"))
px.write_indexed(snow(a), os.path.join(HERE, "forge-hut-winter.png"))
px.write_indexed(overlay_shut(inside), os.path.join(HERE, "forge-hut-door-shut.png"))
px.write_indexed(overlay_open(), os.path.join(HERE, "forge-hut-door-open.png"))
px.write_indexed(props(), os.path.join(HERE, "forge-hut-props.png"))
print("wrote forge-hut, -winter, -door-shut, -door-open, -props", a.shape)
