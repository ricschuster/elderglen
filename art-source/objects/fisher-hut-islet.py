#!/usr/bin/env python3
"""fisher-hut-islet: the burrow's turf shoulders run down into the lake at both ends (note 138).

The hut is out in the lake, so the mound stands on its own small islet: the picture is widened by
16 pixels a side (144 to 176, the door stays in the middle) and a turf shoulder, an earth face, a
stone foot, a dark waterline and a few reeds are drawn behind the timber front. Only empty pixels
are painted, so the approved hut is untouched. The door overlays and props keep their size; the
lit panes are widened with the picture. Run
once, from art-source/: python3 objects/fisher-hut-islet.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

I = px.INDEX_OF
H, PAD, W = 144, 16, 176

# The left shoulder as (x, y) knots: its top edge and its foot in the water.
TOPS = ((3, 114), (5, 104), (8, 95), (12, 87), (16, 81), (19, 78), (23, 73), (28, 69), (36, 68))
FEET = ((3, 121), (6, 126), (10, 129), (15, 128), (20, 131), (27, 132), (36, 131))
# Stones at the foot: (x, y, rx, ry), y up from the foot line.
STONES_L = ((7, 3, 3, 2), (13, 3, 2, 2), (20, 2, 3, 2), (29, 3, 3, 2))
STONES_R = ((6, 2, 2, 2), (13, 3, 4, 2), (23, 3, 2, 2), (30, 2, 3, 2))
# Reeds: (x, foot under the waterline, height).
REEDS_L = ((4, 3, 11), (7, 4, 15), (10, 3, 9), (24, 3, 8))
REEDS_R = ((3, 2, 9), (9, 4, 13), (12, 3, 16), (15, 3, 8))


def knots(pts, x):
    return int(round(np.interp(x, [p[0] for p in pts], [p[1] for p in pts])))


def shoulder(winter, right):
    """One shoulder on an empty canvas, drawn as the left one; the right one is mirrored."""
    a = np.zeros((H, W), np.uint8)
    rng = np.random.default_rng(138 + int(right))
    jag = rng.integers(-1, 2, W)

    def put(x, y, r, s):
        xx = W - 1 - x if right else x
        if 0 <= xx < W and 0 <= y < H:
            a[y, xx] = I[(r, s)]

    # The light comes from the upper left: the left shoulder is lit, the right one in shade.
    shade = 1 if right else 0
    turf = "needle" if winter else "leaf"
    x0, x1 = TOPS[0][0], TOPS[-1][0]
    for x in range(x0, x1 + 1):
        top = knots(TOPS, x) + (int(rng.integers(0, 2)) if x > x0 + 1 else 0)
        foot = knots(FEET, x)
        # The earth and stone foot stays low: turf comes down to about ten pixels over the water.
        lip = max(top + 4, foot - 11 + int(2 * np.sin(x * 0.7 + right)) + int(jag[x]))
        for y in range(top, foot + 1):
            if y < lip:
                clump = np.sin(x * 0.55 + y * 0.2 + right) + np.sin(y * 0.45 - x * 0.25)
                s = (4 if y - top < 5 else 3) - shade - (clump < -0.9) + (clump > 1.2)
                if rng.random() < 0.16:
                    s += 1 if rng.random() < 0.5 else -1
                s = max(2, min(5, s))
                if y == top:
                    s = 1
                if winter and y - top in (1, 2, 3, 4):
                    put(x, y, "lawn", 7 - shade - (y - top > 2))
                elif winter and y == top:
                    put(x, y, "lawn", 5)
                else:
                    put(x, y, turf, s)
            else:
                k = y - lip
                s = 1 if k < 2 else 3 - shade
                if k >= 2 and (k % 5 == 3 or rng.random() < 0.08):
                    s = 2 - shade
                elif k >= 2 and rng.random() < 0.07:
                    s = 4 - shade
                if y >= foot - 1:
                    s = 1  # the wet earth at the water
                put(x, y, "soil", max(1, s))
        for k in range(int(rng.integers(0, 3))):
            put(x, lip + k, turf, 2)  # turf blades over the earth
        if x % 3 == 0 and not winter:
            put(x, top - 1, "leaf", 3 - shade)
        put(x, foot + 1, "azure", 3)  # the dark waterline
        if rng.random() < 0.6:
            put(x, foot + 2, "water", 5 if x % 5 else 6)
    put(x0 - 1, knots(FEET, x0), "water", 5)
    put(x0 - 2, knots(FEET, x0) + 1, "water", 4)
    for sx, up, rx, ry in STONES_R if right else STONES_L:
        cy = knots(FEET, sx) - up
        for y in range(cy - ry, cy + ry + 1):
            for x in range(sx - rx, sx + rx + 1):
                d = ((x - sx) / (rx + 0.4)) ** 2 + ((y - cy) / (ry + 0.4)) ** 2
                if d > 1:
                    continue
                s = 3 - shade
                if (x - sx) / rx + (y - cy) / ry < -0.6:
                    s = 4 - shade
                elif d > 0.55 and (y > cy or x > sx):
                    s = 1
                put(x, y, "stone", s)
        if winter:
            for x in range(sx - rx + 1, sx + rx):
                put(x, cy - ry, "lawn", 6)
    for n, (sx, down, tall) in enumerate(REEDS_R if right else REEDS_L):
        foot = knots(FEET, sx) + down
        stem = ("thatch", 3) if winter else ("lawn", 4 if n % 2 else 3)
        for k in range(tall):
            put(sx + (1 if k > tall * 0.7 and n % 2 else 0), foot - k, *stem)
        if tall > 10:
            for k in range(3):
                put(sx + (1 if n % 2 else 0), foot - tall + k, "thatch" if winter else "post", 2 if winter else 4)
        else:
            put(sx - 1, foot - tall + 3, *stem)
        put(sx - 1, foot + 1, "water", 4)
        put(sx + 1, foot + 1, "water", 5)
    return a


def widen(name, winter):
    path = os.path.join(HERE, name)
    old = px.read_indexed(path)
    if old.shape[1] == W:
        sys.exit(f"{name} has its islet already")
    out = np.zeros((H, W), np.uint8)
    out[:, PAD : PAD + old.shape[1]] = old
    for right in (False, True):
        s = shoulder(winter, right)
        out = np.where(out == 0, s, out)
    px.write_indexed(out, path)


# The lit panes share the picture's anchor, so they widen with it, with nothing drawn.
lit = os.path.join(HERE, "fisher-hut-lit.png")
panes = px.read_indexed(lit)
if panes.shape[1] != W:
    px.write_indexed(np.pad(panes, ((0, 0), (PAD, PAD))), lit)
widen("fisher-hut.png", False)
widen("fisher-hut-winter.png", True)
