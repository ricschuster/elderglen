#!/usr/bin/env python3
"""hatter-seed: the Brimmer hatter's shop (note 126, HT1).

Writes objects/hatter.png and objects/hatter-winter.png (160 by 168). The drawing is the owner's
MB3 hatter3() (scripts/art/mock_buildings.py), copied here and compacted to the 10 tile lot
(note 127: 18, 52, door tile (23, 59)): a turf burrow mound with two round windows and a chimney,
a shingle eave, a painted facade of wide bright boards (a different colour in each bay) between
two posts, a striped awning, a hat window with a shelf and four hat stands, a front door with
flower boxes, hat pegs, two hats on posts and the top hat bracket sign. The mock was 176 wide with
the door at x 110 to 129; here the door is at x 78 to 97 (centre 88), so the facade is
rearranged, nothing is scaled: the facade runs 3 to 156 (was 8 to 167), the hat window is at 11
to 68 (was 24 to 100) with four shelf hats (were six) and the four stands at 21, 34, 47, 60 (were
38, 54, 70, 86), the pegs are at x 102 and 112 (were 134 and 144), the two hats on posts at 122
and 133 (were 150 and 156), the sign at x 154 (was 166), the flower boxes over the door at 80 (was
112) and under the window at 13 (was 26). The mound, its windows and the chimney are unchanged.
Winter sibling: snow on the mound top and chimney cap, the eave, the top hat sign and the hats
on posts and pegs; no speckle.
Anchor: the door's foot step (88, 167); door tile (23, 59), lot x 18, y 52, 10 by 8 tiles.

The seed of the shape pass (HT1b). Run from art-source/:
    python3 objects/hatter-seed.py
Once HT1b has run, set FROZEN = True: the PNGs are then the source and this script refuses to
write over them unless --force.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402

FROZEN = True  # HT1b ran: the PNGs are the source (use --force to reseed)
NAMES = ("hatter",)
I = px.INDEX_OF

for _n in NAMES:
    for _s in (".png", "-winter.png"):
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")

LEDGE = {"hair", "cloth", "azure", "sage", "linen", "gold", "roof", "post"}


def hatter():
    C = mb.C
    c = C(160, 168, 32)
    mb.mound(c, 88, 62, 6, 46, 76, 118, footing=False)
    for wx in (44, 132):
        mb.window_round(c, wx, 89)
        mb.paint_frame(c, wx, 89, 5, "cloth", 0)
    mb.window_round(c, 88, 62, r=4)
    mb.paint_frame(c, 88, 62, 4, "gold", 0)
    mb.chimney(c, 112, 3, 40)
    x0, x1 = 3, 156
    mb.shingles(c, x0 - 3, x1 + 3, 100, 114, "roof", 5, 4, 3)
    c.rect(x0 - 3, 115, x1 + 3, 116, "root", 2)
    c.rect(x0 - 3, 115, x1 + 3, 115, "root", 4)
    # painted facade: wide bright boards, a different colour in each bay
    bays = [("azure", 3), ("cloth", 3), ("gold", 3), ("sage", 3), ("cloth", 3), ("azure", 3), ("gold", 3)]
    bw = (x1 - x0 + 1) // len(bays) + 1
    for y in range(117, 168):
        for x in range(x0, x1 + 1):
            r, s = bays[min((x - x0) // bw, len(bays) - 1)]
            u = (x - x0) % bw
            ss = s + 1 if u < 2 else s - 1 if u == bw - 1 else s
            if y < 121:
                ss = s - 1
            c.put(x, y, r, max(1, min(ss, 4)))
    for px_ in (x0, x1 - 5):
        c.rect(px_, 117, px_ + 5, 167, "root", 3)
        c.rect(px_, 117, px_, 167, "root", 4)
        c.rect(px_ + 5, 117, px_ + 5, 167, "root", 1)
    mb.awning(c, x0 + 6, x1 - 6, 120, 9, [("cloth", 3), ("linen", 3)])
    # the hat window, left of the door
    wl, wr = 11, 68
    c.box(wl, 138, wr, 164, ("root", 3), ("root", 1), ("root", 4))
    gl, gr = wl + 3, wr - 3
    c.rect(gl, 141, gr, 160, "glass", 1)
    for y in range(141, 161, 3):
        for x in range(gl, gr + 1):
            if (x + y) % 6 == 0:
                c.put(x, y, "glass", 2)
    c.rect(gl, 150, gr, 150, "post", 3)  # a shelf: hats on two levels
    kinds = [("round", ("cloth", 3), ("cloth", 4)), ("top", ("hair", 2), ("hair", 3)),
             ("wide", ("azure", 3), ("azure", 4)), ("toque", ("linen", 3), ("linen", 4))]
    for k, (kind, body, hi) in enumerate(kinds):
        mb.hat(c, 22 + k * 12, 149, 9, body, hi, kind, ("gold", 3))
    c.rect(gl, 160, gr, 161, "post", 3)
    stands = [(21, "round", ("cloth", 3), ("cloth", 4)), (34, "top", ("hair", 2), ("hair", 3)),
              (47, "wide", ("azure", 3), ("azure", 4)), (60, "toque", ("linen", 3), ("linen", 4))]
    for sx, kind, body, hi in stands:
        c.rect(sx, 154, sx, 159, "stone", 2)
        c.rect(sx - 3, 159, sx + 3, 159, "stone", 1)
        mb.hat(c, sx, 154, 11, body, hi, kind, ("gold", 3))
    c.rect(wl + 2, 162, wr + 0, 166, "root", 2)
    c.rect(wr, 141, wr, 160, "root", 3)
    mb.front_door(c, 78, 166, 20, 30, ("root", 3), ("root", 4), ("root", 1))
    mb.bracket_sign(c, 154, 133, "top", ("hair", 2), ("hair", 3), 20, ("gold", 3))
    for k, col in enumerate((3, 4, 2, 1)):
        mb.hat_peg(c, 102 + (k % 2) * 10, 144 + (k // 2) * 14, col)
    c.rect(122, 156, 122, 166, "post", 2)
    mb.hat(c, 122, 156, 11, ("gold", 3), ("gold", 4), "wide", ("cloth", 3))
    c.rect(133, 160, 133, 166, "post", 2)
    mb.hat(c, 133, 160, 9, ("sage", 3), ("sage", 4), "round")
    mb.flower_boxes(c, 13, 162, 36, [("cloth", 4), ("gold", 3), ("linen", 4), ("azure", 3)])
    mb.flower_boxes(c, 80, 140, 16, [("cloth", 4), ("gold", 3)])  # over the door
    c.outline()
    return c.a.copy()


def snow(a):
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    S7, S5 = I[("lawn", 7)], I[("lawn", 5)]
    top = {}
    for x in range(w):
        for y in range(h):
            if a[y, x]:
                top[x] = y
                break
    # the mound (and chimney cap): a cap from each column's top edge, thick on the crown
    for x in range(w):
        y0 = top.get(x)
        if y0 is None or y0 > 70:
            continue
        depth = int(round(2 + 5 * max(0.0, 1 - (y0 - 6) / 40)))
        depth += (x * 5) % 3 - 1
        if 110 <= x <= 122 and y0 < 50:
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
    # the eave: the shingle top band under the turf lip
    for x in range(w):
        for y in (100, 101):
            if ramp(x, y) in ("roof", "post"):
                out[y, x] = S7 if y == 100 else S5
    return out


a = hatter()
px.write_indexed(a, os.path.join(HERE, "hatter.png"))
px.write_indexed(snow(a), os.path.join(HERE, "hatter-winter.png"))
print("wrote hatter and hatter-winter", a.shape)
