#!/usr/bin/env python3
"""quarry-tent-seed: the note 138 O5 seed of Marl's tent (the stonekeeper dwarf) in the Quarry.

A dwarf's tent: a heavy oiled canvas ridge tent (the cream ramp, not limewash) pitched over a low
dry stone wall, the gable end to the front with the entrance in it (flaps tied back, the inside
dark), seen in the game's top-down view so both roof planes show above the front gable (the left
lit, the right in shade). The canvas sits on shear poles crossed at each end of the ridge, a hem
pegged down to the wall, seams, patches and oil stains darker towards the foot. In front: a stack
of dressed blocks on the left tile with the pick leaning on it, a stone ringed fire on the right
tile. No door overlays and no props (note 139: the quarry dwarf keeps counter hours with no door
lock), so the picture shows the entrance as it always is.

Canvas 48 by 64 (the Quarry footprint x 10 to 12, y 7 to 9, 3 by 3 tiles, plus one tile of
overhang upward), bottom anchored: row 63 is the foot line. Door object `tent` at (11, 9), the
middle tile column (picture x 16 to 31), door centre x 24, the opening 11 px wide from row 31 to its foot on row 62.
Helpers: mock_buildings.C (imported, not changed). Run from the repo root:
    python3 art-source/objects/quarry-tent-seed.py
"""
import math
import os
import sys

import numpy as np

FROZEN = False

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402

I = px.INDEX_OF
RA = np.array([px.RAMP_OF[i] if i else "" for i in range(len(px.TOKENS))], dtype=object)
W, H = 48, 64
FOOT = 63  # the foot line (outline)
WT = 52  # the wall's top row; the canvas hem lies on it
CX = 24  # door centre and ridge
AP = 26  # the front gable's apex row
DK = 22  # the tent's depth, drawn as an upward shift (the back gable's apex is AP - DK)
EL, ER = 1, 46  # the eaves' columns
SL = (WT - AP) / (CX - EL)  # rake slope, rows per column
DOOR_TOP, DOOR_HW = 31, 5  # the entrance: a slit from row 31 widening to 11 px at the wall
S7, S6, S5 = I[("lawn", 7)], I[("lawn", 6)], I[("lawn", 5)]


def rake(x):
    """The front rake's row at column x."""
    return AP + abs(x - CX) * SL


def door_hw(y):
    if y < DOOR_TOP:
        return -1
    return min(DOOR_HW, (y - DOOR_TOP) * 0.5)


# ---- the canvas -------------------------------------------------------------------------------
def canvas(c, rng):
    """Both roof planes and the front gable. Returns masks: the left plane, the right plane,
    the gable."""
    left = np.zeros((H, W), bool)
    right = np.zeros((H, W), bool)
    gable = np.zeros((H, W), bool)
    stains = [(9, 47, 3.5), (37, 45, 3), (31, 49, 2.5), (14, 10 + 34, 2)]
    for y in range(0, WT + 3):
        for x in range(EL, ER + 1):
            yf = rake(x)
            if yf - DK <= y < yf and y < WT + 1:
                # a roof plane: d is the distance back from the front rake (0 to DK)
                d = yf - y
                s_slope = abs(x - CX) / (CX - EL)  # 0 at the ridge, 1 at the eave
                if x < CX:
                    s = 4 if s_slope > 0.15 else 3
                    if int(d) in (7, 15):  # seams running down the slope
                        s = 3
                    elif int(d) in (6, 14):
                        s = 4 if s_slope < 0.6 else 3
                    if 0.45 < s_slope < 0.75 and (x + y) % 2 == 0 and s == 4:
                        s = 3  # the canvas sags between ridge and eave
                    c.put(x, y, "cream", s)
                    left[y, x] = True
                elif x > CX:
                    s = 2
                    if int(d) in (7, 15):
                        s = 1
                    if 0.45 < s_slope < 0.75 and (x + y) % 2 == 0:
                        s = 1
                    c.put(x, y, "cream", s)
                    right[y, x] = True
                else:
                    c.put(x, y, "cream", 4)  # the ridge's lit fold
                    left[y, x] = True
            elif y >= yf and y <= WT + hem_drop(x):
                s = 3
                if (x - CX) % 8 == 0 and x != CX:
                    s = 2  # vertical seams on the gable
                if y > WT - 5 and (x * 3 + y) % 3 == 0:
                    s = 2  # oil and dirt darker towards the foot
                if y > WT - 2:
                    s = 2
                for sx, sy, r in stains:
                    if math.hypot((x - sx) / 1.4, y - sy) < r and rng.random() < 0.8:
                        s = 2
                c.put(x, y, "cream", s)
                gable[y, x] = True
    # the folds at the rakes: a lit lip on the plane side, a shadow under it on the gable
    for x in range(EL, ER + 1):
        yf = int(math.floor(rake(x)))
        if x < CX:
            c.put(x, yf - 1, "cream", 4)
            c.put(x, yf, "cream", 1)
        elif x > CX:
            c.put(x, yf - 1, "cream", 2)
            c.put(x, yf, "cream", 1)
    # the back rake: the canvas lip seen against the sky
    for x in range(EL, ER + 1):
        yb = int(math.ceil(rake(x) - DK))
        c.put(x, yb, "cream", 4 if x <= CX else 3)
    # patches with stitched edges
    for (x0, y0, w, h, ramp_s, edge) in ((32, 18, 5, 4, 3, 1), (6, 39, 5, 4, 4, 2)):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                if left[y, x] or right[y, x] or gable[y, x]:
                    on_edge = x in (x0, x0 + w - 1) or y in (y0, y0 + h - 1)
                    c.put(x, y, "cream", edge if on_edge and (x + y) % 2 == 0 else ramp_s)
    return left, right, gable


def hem_drop(x):
    """The hem hangs over the wall's top, dipping between the pegs."""
    pegs = (3, 11, 36, 44)
    d = min(abs(x - p) for p in pegs)
    return 1 + (1 if d >= 3 else 0)


def hem(c):
    for x in range(EL, ER + 1):
        if abs(x - CX) <= DOOR_HW + 1:
            continue
        y = WT + hem_drop(x)
        c.put(x, y, "cream", 1)
    for p in (3, 11, 36, 44):  # rope loops to a stone peg on the wall
        c.put(p, WT + 1, "post", 1)
        c.put(p, WT + 2, "post", 2)
        c.put(p, WT + 3, "post", 1)
        c.put(p - 1, WT + 4, "stone", 1)
        c.put(p, WT + 4, "stone", 3)
        c.put(p + 1, WT + 4, "stone", 1)


def shear_poles(c, ax, ay, s_hi=3, s_lo=1, n=4):
    """Two poles crossed over the ridge's end, with a lashing."""
    for k in range(n + 1):
        c.put(ax - k, ay - k, "timber", s_hi)
        c.put(ax + k, ay - k, "timber", s_lo + 1)
    c.put(ax - n - 1, ay - n - 1, "timber", s_lo)
    c.put(ax + n + 1, ay - n - 1, "timber", s_lo)
    c.put(ax, ay, "post", 1)  # the lashing
    c.put(ax, ay + 1, "post", 2)


def entrance(c):
    """The slit with its flaps tied back, the dark inside, a dressed threshold stone."""
    for y in range(DOOR_TOP, FOOT):
        hw = door_hw(y)
        if hw < 0:
            continue
        x0, x1 = int(round(CX - hw)), int(round(CX + hw))
        for x in range(x0, x1 + 1):
            c.put(x, y, "void", 0)
        if y > DOOR_TOP + 4 and y < WT:
            # the tied back flaps: a triangle each side, the left catching light
            fw = int(min(4, (y - DOOR_TOP - 4) * 0.35 + 1)) if y < WT - 8 else max(1, int((WT - y) * 0.5))
            for k in range(1, fw + 1):
                c.put(x0 - k, y, "cream", 4 if k < fw else 2)
                c.put(x1 + k, y, "cream", 2 if k < fw else 1)
        elif y <= DOOR_TOP + 4:
            c.put(x0 - 1, y, "cream", 1)  # the slit's seam above the flaps
            c.put(x1 + 1, y, "cream", 1)
    for side in (-1, 1):  # ties across the flaps
        x = CX + side * (DOOR_HW + 2)
        c.put(x, WT - 9, "post", 1)
        c.put(x + side, WT - 9, "post", 2)
        c.put(x + side, WT - 8, "post", 1)
    # the far end of the inside: the back gable's glow of canvas through the dark
    for y in range(DOOR_TOP + 6, DOOR_TOP + 12):
        c.put(CX, y, "post", 0)
    for x in range(CX - DOOR_HW - 1, CX + DOOR_HW + 2):  # the threshold stone
        c.put(x, FOOT - 2, "stone", 4 if x < CX + 3 else 3)
        c.put(x, FOOT - 1, "stone", 2)
    c.put(CX - 1, FOOT - 1, "stone", 1)  # a carved mark
    c.put(CX + 1, FOOT - 1, "stone", 1)


# ---- the dry stone wall ----------------------------------------------------------------------
def wall(c, rng):
    """Flat fieldstones in rough courses, no mortar: dark gaps, lit tops."""
    y = WT + 1
    heights = (3, 3, 4)
    k = 0
    while y < FOOT:
        ch = min(heights[k % 3], FOOT - y)
        x = -int(rng.integers(0, 5))
        while x < W:
            bw = int(rng.integers(4, 9))
            base = int(rng.choice((2, 2, 3, 3, 1)))
            for yy in range(y, y + ch):
                for xx in range(max(0, x), min(W, x + bw)):
                    if abs(xx - CX) <= DOOR_HW:
                        continue
                    if xx == x or yy == y + ch - 1:
                        s = 0 if (xx + yy) % 3 == 0 else 1
                    elif yy == y:
                        s = min(4, base + 1)
                    else:
                        s = base
                    if xx < 8 and s >= 2:
                        s = min(4, s + (1 if yy == y else 0))
                    c.put(xx, yy, "stone", s)
            x += bw
        y += ch
        k += 1
    for x in range(W):  # moss in a few chinks at the foot
        if rng.random() < 0.12 and abs(x - CX) > DOOR_HW + 1:
            c.put(x, FOOT - 1, "leaf", 3)


# ---- the props in front: blocks, pick, fire --------------------------------------------------
def block(c, x0, y0, w, h, tone=3):
    """A dressed block: a front face, a lit top, a side face in shade, tool marks."""
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            s = tone
            if y < y0 + 2:
                s = 4
            elif x >= x0 + w - 2:
                s = 2
            c.put(x, y, "stone", s)
    for k in range(2, w - 3, 3):  # chisel marks
        c.put(x0 + k, y0 + 3, "stone", tone - 1)
        c.put(x0 + k + 1, y0 + 4, "stone", tone - 1)
    for x in range(x0, x0 + w):
        c.put(x, y0 + h - 1, "stone", 1)
    for y in range(y0, y0 + h):
        c.put(x0, y, "stone", 2 if y > y0 + 1 else 3)


def blocks_and_pick(c):
    tops = []
    block(c, 1, 56, 8, 7)
    block(c, 9, 57, 7, 6, tone=3)
    block(c, 3, 49, 8, 7, tone=3)
    tops += [(1, 56, 8), (9, 57, 7), (3, 49, 8)]
    # the pick leaning on the stack: an ash haft, an iron head
    for k in range(25):
        x = round(17 - k * 0.16)
        y = 61 - k
        c.put(x, y, "timber", 3)
        c.put(x + 1, y, "timber", 1)
    hy = 36
    for x in range(8, 22):
        bend = int(round(0.06 * (x - 15) ** 2))
        c.put(x, hy + bend - 1, "stone", 2 if x < 15 else 1)
        c.put(x, hy + bend, "stone", 1)
    c.put(7, hy + 4, "stone", 1)
    c.put(22, hy + 4, "stone", 0)
    c.put(15, hy - 2, "stone", 3)
    c.put(14, hy - 2, "stone", 3)
    tops.append((8, hy - 1, 14))
    return tops


def fire(c):
    cx, cy, rx, ry = 40, 59, 5.5, 2.5
    ring = [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
    back = [(x, y) for x, y in ring if y <= cy]
    front = [(x, y) for x, y in ring if y > cy]
    for x, y in back:
        c.disc(x, y, 1.3, "stone", 2)
    for y in range(int(cy - 1), int(cy + 2)):  # ash bed
        for x in range(int(cx - 4), int(cx + 5)):
            c.put(x, y, "wool", 1)
    c.line(cx - 4, cy, cx + 3, cy - 1, "bark", 2)  # two crossed logs
    c.line(cx - 3, cy - 1, cx + 4, cy + 1, "bark", 1)
    flame = [(0, 0), (-1, 0), (1, 0), (-2, 1), (2, 1), (0, -1), (-1, -1), (1, -2), (0, -2), (0, -3), (1, -4),
             (-1, -3), (0, -5)]
    for dx, dy in flame:
        s = 3 if dy > -2 else 2
        c.put(cx + dx, cy - 2 + dy, "amber", s)
    for dx, dy in ((0, -1), (0, -2), (-1, 0), (1, -1), (0, 0)):
        c.put(cx + dx, cy - 2 + dy, "gold", 4 if dy > -2 else 3)
    for k in range(5):  # a thin wisp of smoke
        c.put(cx + 1 + int(round(math.sin(k * 1.4))), cy - 9 - k * 2, "wool", 3 if k < 3 else 2)
    for x, y in front:
        c.disc(x, y, 1.4, "stone", 3)
        c.put(int(round(x)) - 1, int(round(y)) - 1, "stone", 4)
    return [(int(round(x)) - 1, int(round(y)) - 2, 3) for x, y in ring if abs(x - cx) > 3]


def build():
    rng = np.random.default_rng(1385 + 5)
    c = mb.C(W, H, 1390)
    wall(c, rng)
    left, right, gable = canvas(c, rng)
    hem(c)
    entrance(c)
    c.outline()
    shear_poles(c, CX, int(AP - DK), n=3)
    shear_poles(c, CX, AP)
    tops = blocks_and_pick(c)
    ftops = fire(c)
    # outline the props against empty pixels
    c.outline()
    return c, dict(left=left, right=right, gable=gable, tops=tops, ftops=ftops)


# ---- winter: snow as shape art ---------------------------------------------------------------
def make_winter():
    c, m = build()
    a = c.a
    out = a.copy()
    # the roof planes: snow over the lit plane, thinner and broken on the steep shade plane,
    # a band of canvas left at the front rake where it slides off, streaks where it slipped
    for y in range(H):
        for x in range(W):
            if not (m["left"][y, x] or m["right"][y, x]):
                continue
            if RA[a[y, x]] != "cream":
                continue
            d = rake(x) - y
            if d < 2.0:
                continue
            lit = x <= CX
            slide = (x * 7) % 11 == 0 and d < 7
            if slide:
                continue
            if lit:
                out[y, x] = S7 if d > 3.0 else S6
            elif not ((x * 5) % 9 == 0 and d < 12):  # the steep shade side: streaks slid off
                out[y, x] = S6 if d > 3.0 else S5
    # a drift along the back rake that lifts the silhouette a pixel or two
    for x in range(EL, ER + 1):
        yb = int(math.ceil(rake(x) - DK))
        bump = 1 + (1 if (x * 5) % 7 == 0 else 0)
        for k in range(1, bump + 1):
            if yb - k >= 0:
                out[yb - k, x] = S7 if x <= CX else S6
    # caps on the blocks, the pick head, the ring stones, the threshold's ends, the wall top
    for (x0, y0, w) in m["tops"]:
        for x in range(x0, x0 + w):
            if (x * 3) % 7 == 6:
                continue
            out[y0 - 1, x] = S7
            if RA[out[y0, x]] == "stone":
                out[y0, x] = S5
    for (x0, y0, w) in m["ftops"]:
        for x in range(x0, x0 + w):
            out[y0, x] = S7
    for x in range(0, W):  # snow on the wall's top between the hem's pegs
        if abs(x - CX) > DOOR_HW + 1 and (x * 3) % 8 < 5 and RA[out[WT + 3, x]] == "stone":
            if out[WT + 3, x] != I[("stone", 0)] and x not in (3, 11, 36, 44):
                out[WT + 3, x] = S6
    for x in list(range(CX - 6, CX - 3)) + list(range(CX + 4, CX + 7)):  # the threshold's ends
        out[FOOT - 2, x] = S7 if x < CX else S6
    # outline new snow edges where they meet empty pixels
    add = []
    for y in range(H):
        for x in range(W):
            if out[y, x]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < W and 0 <= yy < H and RA[out[yy, xx]] == "lawn":
                    add.append((x, y))
                    break
    for x, y in add:
        out[y, x] = I[("silver", 1)]
    return out


if __name__ == "__main__":
    if FROZEN:
        sys.exit("quarry-tent-seed is frozen; the PNGs are the source")
    c, _ = build()
    px.write_indexed(c.a, os.path.join(HERE, "quarry-tent.png"))
    px.write_indexed(make_winter(), os.path.join(HERE, "quarry-tent-winter.png"))
    print("wrote quarry-tent and quarry-tent-winter", c.a.shape)
