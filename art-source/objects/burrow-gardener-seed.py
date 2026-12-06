#!/usr/bin/env python3
"""burrow-gardener-seed: the Brimmer gardener's burrow (note 126, BG1).

Writes objects/burrow-gardener.png and objects/burrow-gardener-winter.png (96 by 86). The drawing
is the owner's MB3 gardener3() (scripts/art/mock_buildings.py), copied here and compacted to the
6 by 5 tile lot (note 127: 66, 24, door tile (69, 28)). The mock was 112 wide with the door at
x 56 already; its mound was 100 wide (half 50), so the mound is narrower (half 39, 17 to 95),
the windows at 28 and 86 (were 22 and 90), the chimney at 82 (was 86), the roof-garden rows
across 22 to 90 (were 20 to 94). The mock's vegetable patch (rows 90 to 102) and two long cold
frames (rows 84 to 96, 18 wide) lay below the door row, which the foot row would cut, so the
patch moves to the left of the mound as three short beds (rows 66 to 84, x 1 to 14), and the
cold frames are two 14 wide frames on the soil face either side of the door (x 34 to 47 and
65 to 78, rows 76 to 84). The stepping stones are dropped. Nothing is scaled.
Winter sibling: snow on the mound top, the chimney cap, the cold frame lids, the peg and the
bed edges; no speckle.
Anchor: the door's foot step (56, 85); door tile (69, 28), lot x 66, y 24, 6 by 5 tiles.

The seed of the shape pass (BG1b). Run from art-source/:
    python3 objects/burrow-gardener-seed.py
BG1b has run and set FROZEN = True: the PNGs are then the source and this script refuses to
write over them unless --force.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import numpy as np  # noqa: E402
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402

FROZEN = True  # the BG2 shape pass has run; the PNGs are the source
NAMES = ("burrow-gardener",)
I = px.INDEX_OF

for _n in NAMES:
    for _s in (".png", "-winter.png"):
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")

LEDGE = {"post", "glass", "crop"}
W, H = 96, 86  # the drawing
OUT_W, OUT_H = 128, 128  # BG2: the written picture (the drawing is padded to it at (16, 42))
FRAMES = (34, 65)


def gardener():
    C = mb.C
    c = C(W, H, 41)
    mb.mound(c, 56, 39, 12, 46, 62, 84)
    # roof garden: tilled rows and a few flowers on top of the mound
    for k, y in enumerate((20, 27, 34, 41)):
        for x in range(22, 91):
            if c.ramp_at(x, y) == "turf" and c.ramp_at(x, y + 2) == "turf":
                c.put(x, y, "soil", 3)
                c.put(x, y + 1, "soil", 3)
                c.put(x, y + 2, "soil", 1)
                if x % 5 == k % 5:
                    c.put(x, y - 2, "crop", 4)
                    c.put(x, y - 1, "crop", 3)
                    c.put(x + 1, y - 1, "crop", 4)
                if x % 9 == 4 and k % 2:
                    c.put(x, y - 2, "bloom", 1 + (x // 9) % 2)
    mb.chimney(c, 82, 4, 34, w=8)
    mb.window_round(c, 28, 72, flower_box=[("cloth", 4), ("gold", 3), ("linen", 4)])
    mb.window_round(c, 86, 72, flower_box=[("azure", 3), ("cloth", 4), ("gold", 3)])
    mb.door_round(c, 56, 84, ("cloth", 3), ("cloth", 4), ("cloth", 1))
    mb.hat_peg(c, 70, 66, 2)
    for k in range(3):  # the vegetable patch, left of the mound
        y = 70 + k * 5
        c.rect(1, y, 14, y + 2, "soil", 3)
        c.rect(1, y + 2, 14, y + 2, "soil", 1)
        for x in range(3, 14, 5):
            c.put(x, y - 1, "crop", 4)
            c.put(x + 1, y - 1, "crop", 3)
            c.put(x, y, "crop", 2)
    for fx in FRAMES:  # two cold frames: a low box under a slanted pane
        c.rect(fx, 77, fx + 13, 84, "post", 3)
        c.rect(fx, 84, fx + 13, 84, "post", 1)
        for k in range(4):
            c.rect(fx + 1, 74 + k, fx + 12, 74 + k, "glass", 1 + (k % 2))
        c.rect(fx, 73, fx + 13, 73, "post", 4)
        c.rect(fx + 1, 78, fx + 12, 82, "glass", 1)
        c.rect(fx + 1, 78, fx + 12, 78, "glass", 3)
        c.rect(fx + 6, 78, fx + 6, 82, "post", 3)
    c.outline()
    return c.a.copy()


def snow(a):
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    S7, S5 = I[("lawn", 7)], I[("lawn", 5)]
    # the mound and the chimney cap: a cap from each column's top edge in the house (x 16 to 96)
    for x in range(16, 96):
        y0 = next((y for y in range(h) if a[y, x] and px.RAMP_OF[a[y, x]] != "wool"), None)
        if y0 is None or y0 > 64:
            continue
        depth = int(round(2 + 3 * max(0.0, 1 - (y0 - 6) / 40))) + (x * 5) % 3 - 1
        if 77 <= x <= 87 and y0 < 40:
            depth = 3  # the chimney's cap
        for d in range(1, depth + 1):
            y = y0 + d
            if y >= h or ramp(x, y) is None:
                break
            out[y, x] = S7 if d < depth else S5
        out[y0, x] = S7
    # the cold frame lids, the peg and the bed edges: a hat on each open ledge off the mound
    for y in range(1, h):
        x = 0
        while x < w:
            if ramp(x, y) in LEDGE and ramp(x, y - 1) is None and (x < 17 or 33 < x < 49 or 64 < x < 80):
                x1 = x
                while x1 + 1 < w and ramp(x1 + 1, y) in LEDGE and ramp(x1 + 1, y - 1) is None:
                    x1 += 1
                for xx in range(x, x1 + 1):
                    out[y - 1, xx] = S7
                    out[y, xx] = S5
                x = x1
            x += 1
    return out


def pad(a):
    """BG2: the 96 by 86 seed drawing sits at (16, 42) of the 128 by 128 canvas (door x 72, foot row 127)."""
    out = np.zeros((OUT_H, OUT_W), a.dtype)
    out[OUT_H - H :, 16:112] = a
    return out


a = gardener()
px.write_indexed(pad(a), os.path.join(HERE, "burrow-gardener.png"))
px.write_indexed(pad(snow(a)), os.path.join(HERE, "burrow-gardener-winter.png"))
print("wrote burrow-gardener and burrow-gardener-winter", a.shape)
