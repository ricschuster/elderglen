#!/usr/bin/env python3
"""smithy-seed: the Brimmer smithy (note 126, SM1).

Writes objects/smithy.png and objects/smithy-winter.png (160 by 168). The drawing is the owner's
MB3 smithy3() (scripts/art/mock_buildings.py), copied here and compacted to the 10 tile lot
(note 127: 39, 21, door tile (44, 28)): a turf burrow mound with stone patches, two round windows
and a tall chimney with a puff of smoke, a stone shingle eave, a soot stained stone facade between
two posts, an open forge bay (anvil on a stump, a glowing hearth, a dark lintel), a quench trough,
a heap of stones with embers, a front door and the leather cap bracket sign. The mock was 176
wide with the door at x 144 to 157 at the far right; here the door is at x 81 to 94 (centre 88),
so the facade is rearranged, nothing is scaled: the facade runs 3 to 156 (was 8 to 167), the
bay is at 11 to 76 (was 34 to 118) with the anvil at 17 (was 52) and the hearth at 38 to 72 (was
78 to 112), the trough is at 102 to 120 (was 122 to 140), the stone heap at 132 to 146 (was 12 to
26), the peg at x 100 (was 124), the sign at x 154 (was 164). The mound is centred on 88 with a
half width of 68 (was 80, which would pass the 160 picture); its windows, the chimney and the
smoke are unchanged.
Winter sibling: snow on the mound top, the chimney cap, the eave, the cap sign, the stone heap
and the trough rim; no speckle.
Anchor: the door's foot step (88, 167); door tile (44, 28), lot x 39, y 21, 10 by 8 tiles.

The seed of the shape pass (SM1b). Run from art-source/:
    python3 objects/smithy-seed.py
Once SM1b has run, set FROZEN = True: the PNGs are then the source and this script refuses to
write over them unless --force.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402

FROZEN = True  # SM1b (smithy-shape-pass.py) redrew it; the PNGs are the source now
NAMES = ("smithy",)
I = px.INDEX_OF

for _n in NAMES:
    for _s in (".png", "-winter.png"):
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")

LEDGE = {"hair", "cloth", "azure", "sage", "linen", "gold", "roof", "post"}


def smithy():
    C, np, math = mb.C, mb.np, mb.math
    c = C(160, 168, 33)
    mb.mound(c, 88, 68, 30, 58, 80, 118, footing=False)
    mb.stone_patches(c, 16, 38, 70, seed=7)
    mb.window_round(c, 30, 92)
    mb.window_round(c, 146, 92)
    mb.chimney(c, 66, 22, 56, w=18, smoke=False, cap_extra=2)
    for k in range(6):
        c.put(75 + int(math.sin(k * 1.3) * 3), 18 - k * 2, "wool", 3 if k < 4 else 2)
        c.put(76 + int(math.sin(k * 1.3) * 3), 18 - k * 2, "wool", 2)
    x0, x1 = 3, 156
    for y in range(102, 116):  # the stone shingle eave
        for x in range(x0 - 3, x1 + 4):
            k = (y - 102) // 4
            s = 3 if (x + k * 5) % 12 else 1
            if (y - 102) % 4 == 0:
                s = 4
            elif (y - 102) % 4 == 3:
                s = 2
            c.put(x, y, "stone", s)
    c.rect(x0 - 3, 116, x1 + 3, 116, "stone", 0)
    c.masonry(x0, 117, x1, 167, ch=5)
    for px_ in (x0, x1 - 5):
        c.rect(px_, 117, px_ + 5, 167, "stone", 2)
        c.rect(px_, 117, px_, 167, "stone", 4)
    c.rect(x0, 117, x1, 119, "stone", 1)
    # the forge bay, left of the door
    bl, br = 11, 76
    c.rect(bl, 126, br, 131, "post", 2)
    c.rect(bl, 126, br, 126, "post", 4)
    c.rect(bl, 131, br, 131, "post", 0)
    c.rect(bl + 3, 132, br - 3, 167, "wall", 0)
    for y in range(132, 168):
        for x in range(bl + 3, br - 2):
            if (x + y) % 4 == 0:
                c.put(x, y, "soil", 0)
    c.rect(38, 140, 72, 167, "stone", 1)
    c.rect(40, 142, 70, 167, "stone", 2)
    c.rect(44, 152, 66, 163, "wall", 1)
    for y in range(152, 164):
        for x in range(44, 67):
            d = abs(x - 55) / 11 + (163 - y) / 14
            s = 5 if d < 0.35 else 4 if d < 0.65 else 3 if d < 0.9 else 2
            if (x + y) % 5 == 0 and s > 2:
                s -= 1
            c.put(x, y, "wall", s)
    for y in range(160, 168):
        for x in range(bl + 3, br - 2):
            if (x + y) % 2 == 0:
                c.put(x, y, "amber", 1)
    # soot: dark streaks rising from the bay and the door over the stone
    r = np.random.default_rng(3)
    for sx in list(range(bl, br + 1, 3)) + list(range(98, 122, 3)):
        bay = bl <= sx <= br
        n = int(r.integers(4, 13)) if bay else int(r.integers(3, 8))
        top = 125 - n if bay else 140 - n
        for yy in range(max(117, top), 126 if bay else 142):
            if c.ramp_at(sx, yy) == "stone":
                c.put(sx, yy, "stone", 0 if (yy - top) % 3 else 1)
    for sx in range(78, 98, 2):
        for yy in range(126, 126 + int(r.integers(2, 9))):
            if c.ramp_at(sx, yy) == "stone":
                c.put(sx, yy, "stone", 1)
    mb.anvil(c, 17, 148)
    c.box(102, 148, 120, 166, ("post", 3), ("post", 1), ("post", 4))  # the quench trough
    c.rect(104, 150, 118, 154, "water", 3)
    c.rect(104, 150, 118, 150, "water", 5)
    for yy in (158, 163):
        c.rect(102, yy, 120, yy, "stone", 1)
    mb.front_door(c, 81, 166, 14, 26, ("post", 2), ("post", 3), ("post", 1), glass_top=False)
    for (ox, oy, k) in HEAP:
        c.disc(ox, oy, k, "stone", 2)
        c.disc(ox - 1, oy - 1, k - 2, "stone", 3)
        c.put(ox - 2, oy - 2, "stone", 4)
    for (ox, oy) in ((134, 162), (143, 161), (139, 156)):
        c.rect(ox, oy, ox + 1, oy + 1, "amber", 3)
    mb.bracket_sign(c, 154, 128, "cap", ("post", 3), ("post", 4), 14, ("stone", 1))
    mb.hat_peg(c, 100, 128, 2)
    c.outline()
    return c.a.copy()


HEAP = ((132, 160, 5), (140, 163, 4), (136, 154, 4), (146, 160, 3))


def snow(a):
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    S7, S5 = I[("lawn", 7)], I[("lawn", 5)]
    top = {}
    for x in range(w):
        for y in range(h):
            if a[y, x] and px.RAMP_OF[a[y, x]] != "wool":
                top[x] = y
                break
    # the mound (and chimney cap): a cap from each column's top edge, thick on the crown
    for x in range(w):
        y0 = top.get(x)
        if y0 is None or y0 > 70:
            continue
        depth = int(round(2 + 5 * max(0.0, 1 - (y0 - 6) / 40)))
        depth += (x * 5) % 3 - 1
        if 64 <= x <= 85 and y0 < 50:
            depth = 3  # the chimney's cap
        for d in range(1, depth + 1):
            y = y0 + d
            if y >= h or ramp(x, y) is None:
                break
            out[y, x] = S7 if d < depth else S5
        out[y0, x] = S7
    # ledges with open air above: the sign's hat, the hats on posts and pegs
    for y in range(1, h):
        x = 0
        while x < w:
            if ramp(x, y) in LEDGE and ramp(x, y - 1) is None:
                x1 = x
                while x1 + 1 < w and ramp(x1 + 1, y) in LEDGE and ramp(x1 + 1, y - 1) is None:
                    x1 += 1
                for xx in range(x, x1 + 1):
                    out[y - 1, xx] = S7
                    out[y, xx] = S5
                x = x1
            x += 1
    # the eave: the stone shingle top band under the turf lip
    for x in range(w):
        for y in (102, 103):
            if ramp(x, y) == "stone" and ramp(x, y - 1) != "stone":
                out[y, x] = S7 if y == 102 else S5
                out[y + 1, x] = S5 if y == 102 else out[y + 1, x]
    # the stone heap and the trough rim
    for (ox, oy, k) in HEAP:
        for y in range(oy - k, oy):
            for x in range(ox - k, ox + k + 1):
                if ramp(x, y) == "stone" and (x - ox) ** 2 + (y - oy) ** 2 <= k * k and y < oy - k * 0.2:
                    out[y, x] = S7 if y < oy - k * 0.5 else S5
    for x in range(103, 120):
        out[147, x] = S7
        out[148, x] = S5
    return out


a = smithy()
px.write_indexed(a, os.path.join(HERE, "smithy.png"))
px.write_indexed(snow(a), os.path.join(HERE, "smithy-winter.png"))
print("wrote smithy and smithy-winter", a.shape)
