#!/usr/bin/env python3
"""stable-shape-pass: the F3tb shape pass on the stable (note 137, ruling 7), reproducible.

Reads the F3ta seed PNG (objects/stable.png as the seed wrote it, kept as build/stable-f3ta.png
and build/stable-winter-f3ta.png when this script first runs, so a rerun is deterministic) and
redraws at shape level. The PNGs are the source afterwards; stable-seed.py is frozen.

Size change (owner, 2026-12-18: the horse a tad taller, so the opening too): 64 by 70 (from 72),
bottom anchored, anchor (32, 69), footprint 4 by 2 unchanged (rows 38 to 69). The front beam's
underside rises from 35 to 40 px above the ground; the roof's back rise is trimmed by 7 rows so
the bay is the main shape and the roof a lean-to over it.

  1. Roof: a lean-to sloping down toward the viewer. Straight sides leaning in one pixel per
     seven rows, square cut ends (lit cut face left, shade right), the block cut roll with a
     hazel ligger and a scalloped skirt along the high back edge, thatch in overlapping straw
     tufts laid in uneven courses (lit left of each tuft, light butts, a broken shadow under
     them), lighter toward the front eave, straw streaks placed one by one down the fall, a dark
     line over the coop's rounded lip, the lip crisp and square at the ends.
  2. The carved front beam: a lit top arris, grain, a notched foot with rounded drops hanging
     into the dark of the bay, beak ends curled under past the posts with a carved roundel.
  3. The bay rebuilt to the taller opening: the shadow under the roof with rafter feet, the
     limewashed back wall between oak studs, a fieldstone plinth of unequal stones.
  4. Loose straw on the floor: patchy tone, single straws at many angles, a few clumps.
  5. The hay rack (a slatted manger with a rounded hay heap and hanging wisps), the hat on its
     peg and the trough (a dark edged oak box, water top, iron band, feet) redrawn to read at 1x.
  6. Winter from this summer picture: wet thatch, a snow cap with a ragged lower edge in runs
     over a thatch band at the eave, lit snow with a blue grey underside and the shade only at
     the right end, snow on the roll, a snow lip in runs on the eave, the post pads, a drift on
     the plinth ledge, ice in the trough, a little snow blown in at the front corners.

Run from art-source/:  python3 objects/stable-shape-pass.py
"""
import json
import os
import random
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

I = px.INDEX_OF
W, H = 64, 70
ROLL0, ROLL1, SKIRT = 0, 4, 5       # the top roll (row 0 the outline), its scalloped skirt
LIP_T, EAVE = 20, 24                # the front eave lip
BEAM0, BEAM1 = 25, 29               # the carved front beam; BEAM1 its underside row
OPEN0 = 30                          # the open bay's first row
PLATE, WALL0, WALL1 = 37, 38, 45    # wall plate, the limewashed back wall
PLINTH0, PLINTH1 = 46, 51
FLOOR0, GROUND = 52, 69
PL, PR = 2, 58                      # the corner posts' left columns (4 wide)
BX0, BX1 = 6, 57                    # the open bay's columns
TROUGH = (43, 55, 48, 55)           # x0, x1, back rim row, foot row
HORSE_TILE = (1, 1)

SRC = os.path.join(HERE, "stable.png")
SRC_W = os.path.join(HERE, "stable-winter.png")
SEED = os.path.join(HERE, "..", "build", "stable-f3ta.png")
SEED_W = os.path.join(HERE, "..", "build", "stable-winter-f3ta.png")


def c(ramp, s):
    top = max(k for (r, k) in I if r == ramp)
    return I[(ramp, int(min(top, max(0, round(s)))))]


def h2(x, y, salt=0):
    n = (x * 374761393 + y * 668265263 + salt * 2246822519) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536


def noise(cell, salt):
    gw, gh = W // cell + 2, H // cell + 2
    g = np.array([[h2(i, j, salt) for i in range(gw)] for j in range(gh)])
    ys, xs = np.mgrid[0:H, 0:W] / cell
    x0, y0 = xs.astype(int), ys.astype(int)
    fx, fy = xs - x0, ys - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx
    b = g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx
    return a * (1 - fy) + b * fy


def rs(img, x, y):
    v = img[y, x]
    return (px.RAMP_OF[v], px.STEP_OF[v]) if v else (None, 0)


def declump(img, mask):
    out = img.copy()
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            if not mask[y, x]:
                continue
            nb = [img[y + dy, x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if mask[y + dy, x + dx]]
            if len(nb) >= 3 and img[y, x] not in nb:
                out[y, x] = max(set(nb), key=nb.count)
    img[:] = out


def inset(y):
    """The roof side's inset at row y: a straight lean, 2 at the back top, 0 from row 13."""
    return 2 if y < 6 else 1 if y < 13 else 0


# ================================================================= roof
def roof(img, rng):
    roofm = np.zeros((H, W), bool)
    plane = np.zeros((H, W), bool)
    for y in range(ROLL0, EAVE + 1):
        i = inset(y)
        if y == ROLL0:
            i += 1                                       # the roll's top corners cut one pixel
        roofm[y, i:W - i] = True
        if SKIRT <= y < LIP_T:
            plane[y, i + 1:W - 1 - i] = True
    # tufts in uneven courses: each course a row of butts, each tuft its own width and drop
    courses, y = [], SKIRT + 2
    while y < LIP_T - 1:
        courses.append(y)
        y += rng.choice((3, 3, 4, 4, 5))
    courses[-1] = min(courses[-1], LIP_T - 2)
    tuft_id = np.full((H, W), -1, int)
    tufts = []
    for ci, yb in enumerate(courses):
        x = -rng.randint(0, 5)
        while x < W:
            w = rng.randint(4, 8)
            tufts.append(dict(x0=x, x1=x + w - 1, yb=min(LIP_T - 2, yb + rng.choice((-1, 0, 0, 1))), ci=ci))
            x += w
    for y in range(SKIRT, LIP_T):
        for x in range(W):
            best = None
            for k, t in enumerate(tufts):
                if t["x0"] <= x <= t["x1"] and t["yb"] >= y and (best is None or t["yb"] < tufts[best]["yb"]):
                    best = k
            tuft_id[y, x] = best if best is not None else -1
    n9 = noise(9, 411) - 0.5
    for y in range(SKIRT, LIP_T):
        u = (y - SKIRT) / (LIP_T - 1 - SKIRT)
        for x in range(W):
            if not plane[y, x]:
                continue
            v = 2.9 + 2.1 * u + 0.6 * n9[y, x]
            v -= 1.1 * max(0.0, (x - 50) / 12)               # the right end in shade
            v += 0.4 * max(0.0, (10 - x) / 10)
            img[y, x] = c("thatch", max(2.0, min(5.2, v)))
    declump(img, plane)
    # the tufts: each butt a light run over its left two thirds, the shadow it casts a dark run
    # under its right half on the course below; courses uneven, tufts of their own widths
    for t in tufts:
        yb = t["yb"]
        if yb < SKIRT + 2 or yb >= LIP_T - 2:
            continue
        w = t["x1"] - t["x0"] + 1
        for x in range(t["x0"], t["x1"] + 1):
            if not (0 <= x < W) or not plane[yb, x]:
                continue
            k = x - t["x0"]
            if 0 < k <= (2 * w) // 3:
                img[yb, x] = c("thatch", min(6, rs(img, x, yb)[1] + 1))
            if k >= w // 2 and plane[yb + 1, x]:
                img[yb + 1, x] = c("thatch", max(1, rs(img, x, yb + 1)[1] - 1))
    # straw streaks one by one down the fall: dark at the back, lit toward the front eave
    placed = []
    for _ in range(600):
        if len(placed) >= 40:
            break
        x, y = rng.randint(4, W - 5), rng.randint(SKIRT + 2, LIP_T - 5)
        if any(abs(x - a) < 3 and abs(y - b) < 5 for a, b in placed):
            continue
        placed.append((x, y))
        dark = rng.random() < (0.75 if y < 11 else 0.3)
        for t in range(rng.randint(3, 5)):
            yy = y + t
            if yy >= LIP_T - 1 or not plane[yy, x]:
                break
            s = rs(img, x, yy)[1]
            img[yy, x] = c("thatch", s - 1 if dark else min(6, s + 1))
    for x in range(W):
        if plane[LIP_T - 1, x]:
            img[LIP_T - 1, x] = c("thatch", 2 if x < W - 14 else 1)   # the dark line over the lip
    # the square cut ends: a lit cut face left, shade right
    for y in range(SKIRT, LIP_T - 1):
        i = inset(y)
        img[y, i + 1] = c("thatch", 5 if h2(1, y, 413) < 0.8 else 4)
        img[y, W - 2 - i] = c("thatch", 1 if h2(2, y, 414) < 0.8 else 2)
    # the top roll: a block cut band, a hazel ligger, a scalloped skirt
    for y in range(ROLL0 + 1, ROLL1 + 1):
        i = inset(y)
        for x in range(i, W - i):
            s = 6 if y <= 2 else 5
            if x > W - 9:
                s -= 1
            img[y, x] = c("thatch", s)
        img[y, i + 1] = c("thatch", 6 if y <= 2 else 5)
        img[y, W - 2 - i] = c("thatch", 3)
    for x in range(4, W - 4):
        img[3, x] = c("bark", 3 if (x * 5) % 7 else 2)
    for x in range(3, W - 3):
        k = (x - 3) % 6
        if k in (1, 2, 3, 4):
            img[SKIRT, x] = c("thatch", 5 if x < W - 9 else 4)
            if k in (2, 3):
                img[SKIRT + 1, x] = c("thatch", 2)
        else:
            img[SKIRT, x] = c("thatch", 2)
    # the eave lip: the coop's rounded roll, lit on top, butt ends below, square ends
    pts = {LIP_T: 6, LIP_T + 1: 6, LIP_T + 2: 5, LIP_T + 3: 3}
    for x in range(W):
        sh = -1 if x > W - 14 else 0
        for y, s in pts.items():
            if y == LIP_T + 3 and h2(x, 0, 415) < 0.3:
                s = 2                                        # cut straw ends
            if y == LIP_T + 1 and h2(x, 1, 416) < 0.12:
                s = 7
            img[y, x] = c("thatch", s + (sh if y > LIP_T else 0))
    for y in range(LIP_T, EAVE):
        img[y, 1] = c("thatch", 4)
        img[y, W - 2] = c("thatch", 2)
    # outline
    pad = np.pad(roofm, 1)
    edge = roofm & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    for y, x in zip(*np.nonzero(edge)):
        img[y, x] = c(px.RAMP_OF[img[y, x]] if img[y, x] else "thatch", 0)
    img[EAVE, :] = c("thatch", 0)
    return roofm, plane


# ================================================================= the bay
def bay(img, rng):
    for y in range(OPEN0, GROUND + 1):
        img[y, BX0:BX1 + 1] = 0
    # the shadow under the roof, rafter feet
    for y in range(OPEN0, PLATE):
        for x in range(BX0, BX1 + 1):
            img[y, x] = c("void", 0) if y < OPEN0 + 3 else c("siding", 0)
    for x in range(BX0 + 4, BX1, 8):
        for y in range(OPEN0 + 3, PLATE):
            img[y, x] = c("siding", 1)
    img[PLATE, BX0:BX1 + 1] = c("siding", 2)
    for x in range(BX0, BX1 + 1, 5):
        img[PLATE, x] = c("siding", 1)
    # the back wall: limewash in shade, lighter to the left, a shadow under the plate
    n = noise(6, 421)
    for y in range(WALL0, WALL1 + 1):
        for x in range(BX0, BX1 + 1):
            v = (2 if x < 30 else 1) + (1 if n[y, x] > 0.72 and x < 30 else 0)
            if y == WALL0:
                v = 0
            img[y, x] = c("limewash", v)
    for sx in (BX0 + 2, 37, BX1 - 2):
        for y in range(WALL0, WALL1 + 1):
            img[y, sx] = c("siding", 2)
            img[y, sx + 1] = c("siding", 1)
    # the plinth: unequal fieldstones in two rough courses, a lit ledge
    x = BX0
    for (y0, y1) in ((PLINTH0 + 1, PLINTH0 + 2), (PLINTH0 + 3, PLINTH1)):
        x = BX0 - rng.randint(0, 3)
        while x <= BX1:
            w = rng.randint(4, 8)
            tone = rng.choice((1, 1, 2, 2, 1))
            for yy in range(y0, y1 + 1):
                for xx in range(max(BX0, x), min(BX1, x + w - 1) + 1):
                    s = tone if xx < 30 else tone - 0.6
                    if yy == y0 and xx > x:
                        s += 0.7
                    img[yy, xx] = c("stone", s)
            for yy in range(y0, y1 + 1):
                if BX0 <= x + w - 1 <= BX1:
                    img[yy, x + w - 1] = c("stone", 0)
            x += w
        img[y1, BX0:BX1 + 1] = np.where(np.array([h2(xx, y1, 422) < 0.7 for xx in range(BX0, BX1 + 1)]),
                                        c("stone", 0), img[y1, BX0:BX1 + 1])
    for x in range(BX0, BX1 + 1):
        img[PLINTH0, x] = c("stone", (3 if x < 30 else 2) + (1 if h2(x, 3, 423) < 0.15 and x < 30 else 0))
    # the side walls' thickness
    for y in range(OPEN0, GROUND + 1):
        for x in (BX0, BX1):
            if PLINTH0 <= y <= PLINTH1:
                img[y, x] = c("stone", 1 if x == BX0 else 0)
            elif WALL0 <= y < PLINTH0:
                img[y, x] = c("siding", 1)


def floor(img, rng):
    """Loose straw: patchy tone, single straws at many angles, a few clumps."""
    m = np.zeros((H, W), bool)
    m[FLOOR0:GROUND, BX0:BX1 + 1] = True
    n5, n11 = noise(5, 431) - 0.5, noise(11, 432) - 0.5
    for y, x in zip(*np.nonzero(m)):
        t = (y - FLOOR0) / (GROUND - 1 - FLOOR0)
        v = 0.8 + 2.0 * t + 0.7 * n5[y, x] + 0.9 * n11[y, x] - 0.5 * (x > 44)
        if y == FLOOR0:
            v -= 0.8                                          # under the plinth
        img[y, x] = c("thatch", max(0, min(3.4, v)))
    declump(img, m)
    dirs = ((1, 0), (2, 1), (1, 1), (1, 2), (-1, 2), (-1, 1), (-2, 1), (3, 1), (-3, 1))
    placed = []
    for _ in range(900):
        if len(placed) >= 70:
            break
        x, y = rng.randint(BX0 + 2, BX1 - 2), rng.randint(FLOOR0 + 1, GROUND - 1)
        if any(abs(x - a) < 3 and abs(y - b) < 2 for a, b in placed):
            continue
        placed.append((x, y))
        dx, dy = rng.choice(dirs)
        ln = rng.randint(2, 4)
        t = (y - FLOOR0) / (GROUND - FLOOR0)
        lit = rng.random() < 0.45 + 0.4 * t
        for k in range(ln):
            xx = x + round(dx * k / max(abs(dx), abs(dy)))
            yy = y + round(dy * k / max(abs(dx), abs(dy)))
            if not (0 <= xx < W and 0 <= yy < H) or not m[yy, xx]:
                break
            s = rs(img, xx, yy)[1]
            img[yy, xx] = c("thatch", min(5, s + 2) if lit else max(0, s - 1))
    # the threshold: trodden earth in uneven bits
    for x in range(BX0, BX1 + 1):
        img[GROUND, x] = c("dirt", 1 if h2(x, 7, 433) < 0.3 else 2)


def rack(img):
    """A slatted oak manger on the back wall, a rounded hay heap over it, wisps hanging."""
    x0, x1, yt, yb = 13, 35, 40, 45
    heap = {}
    for x in range(x0 + 1, x1):
        d = abs(x - (x0 + x1) / 2) / ((x1 - x0) / 2)
        heap[x] = yt - 1 - int(round(4 * (1 - d * d))) + (1 if h2(x, 1, 441) < 0.2 else 0)
    for x, top in heap.items():
        for y in range(top, yt):
            s = 4 if y > top else 5
            if x > x1 - 6:
                s -= 1
            if y > top and h2(x, y, 442) < 0.22:
                s += 1
            img[y, x] = c("thatch", s)
        img[top - 1, x] = c("thatch", 0) if top - 1 >= OPEN0 else img[top - 1, x]
    for (x, y) in ((x0 + 3, heap[x0 + 3] - 2), (x0 + 11, heap[x0 + 11] - 2), (x1 - 6, heap[x1 - 6] - 2)):
        img[y, x] = c("thatch", 4)                            # loose straws sticking up
    for y in range(yt + 1, yb):                               # hay inside, dim between slats
        for x in range(x0 + 1, x1):
            img[y, x] = c("thatch", 2 if y < yb - 1 else 1)
    for x in range(x0, x1 + 1):
        img[yt, x] = c("siding", 5)
        img[yb, x] = c("siding", 2)
    img[yt - 1, x0] = img[yt - 1, x1] = c("siding", 0)
    for x in range(x0 + 3, x1 - 1, 4):
        for y in range(yt + 1, yb):
            img[y, x] = c("siding", 4)
            img[y, x + 1] = c("siding", 1)
    for y in range(yt - 1, yb + 2):
        img[y, x0] = c("siding", 4)
        img[y, x1] = c("siding", 1)
    img[yb + 1, x0 + 1:x1] = c("limewash", 0)                 # its shadow on the wall
    for x, ln in ((x0 + 5, 2), (x0 + 9, 1), (x0 + 15, 2), (x1 - 4, 1)):   # wisps hanging down
        for k in range(ln):
            img[yb + 1 + k, x] = c("thatch", 3)


def hat(img):
    """A round crowned hat hung on a peg between the studs."""
    cx = 45
    img[WALL0 + 2, cx + 3:cx + 6] = c("siding", 3)            # the peg, sticking out right
    img[WALL0 + 1, cx + 4] = c("siding", 5)
    for (y, xa, xb) in ((WALL0 + 1, cx - 2, cx + 1), (WALL0 + 2, cx - 3, cx + 2), (WALL0 + 3, cx - 3, cx + 2)):
        for x in range(xa, xb + 1):
            img[y, x] = c("cloth", 3 if x < cx - 1 else 2 if x < cx + 1 else 1)
        img[y, xa - 1] = c("cloth", 0)
        img[y, xb + 1] = c("cloth", 0)
    img[WALL0, cx - 2:cx + 2] = c("cloth", 0)
    img[WALL0 + 1, cx - 3] = img[WALL0 + 1, cx + 2] = c("cloth", 0)
    img[WALL0 + 4, cx - 3:cx + 3] = c("linen", 3)             # the band
    img[WALL0 + 4, cx - 4] = img[WALL0 + 4, cx + 3] = c("cloth", 0)
    for x in range(cx - 6, cx + 6):                           # the brim
        img[WALL0 + 5, x] = c("cloth", 2 if x < cx else 1)
    img[WALL0 + 5, cx - 7] = img[WALL0 + 5, cx + 6] = c("cloth", 0)
    img[WALL0 + 6, cx - 6:cx + 6] = c("cloth", 0)
    img[WALL0 + 7, cx - 5:cx + 6] = c("limewash", 0)          # its shadow on the wall


def trough(img):
    x0, x1, ry, fy = TROUGH
    front = ry + 3                                            # the front rim row
    for y in range(ry - 1, fy + 1):
        for x in range(x0, x1 + 1):
            img[y, x] = c("siding", 0)
    for x in range(x0 + 1, x1):
        img[ry, x] = c("siding", 3)                           # the far rim
        img[ry + 1, x] = c("water", 4 if x < x0 + 6 else 3)
        img[ry + 2, x] = c("water", 3 if x < x0 + 6 else 2)
        img[front, x] = c("siding", 5 if x < x1 - 3 else 4)   # the lit front rim
        for y in range(front + 1, fy - 1):
            img[y, x] = c("siding", 3 if x < x0 + 5 else 2)
    img[ry + 1, x0 + 2:x0 + 4] = c("water", 6)                # a glint
    img[ry + 1, x0 + 1] = img[ry + 2, x0 + 1] = c("siding", 4)
    img[ry + 1, x1 - 1] = img[ry + 2, x1 - 1] = c("siding", 2)
    img[front + 2, x0 + 1:x1] = c("bark", 1)                   # the iron band
    img[front + 2, x0 + 3] = img[front + 2, x1 - 3] = c("stone", 3)   # its rivets
    for x in range(x0 + 1, x1):                               # the feet, a gap between
        img[fy - 1, x] = c("siding", 2) if x in (x0 + 1, x0 + 2, x1 - 2, x1 - 1) else c("void", 0)
        img[fy, x] = c("siding", 0) if x in (x0 + 1, x0 + 2, x1 - 2, x1 - 1) else img[fy, x]
    for x in range(x0 + 3, x1 - 2):
        img[fy, x] = c("thatch", 0)
    for x in range(x0 + 1, x1 + 2):                           # its shadow on the straw
        img[fy + 1, x] = c("thatch", 0)


def frame(img):
    def oak_v(x0, x1, y0, y1):
        for y in range(y0, y1 + 1):
            img[y, x0] = c("siding", 5)
            for x in range(x0 + 1, x1):
                img[y, x] = c("siding", 3 if (y // 5 + x) % 4 else 2)
            img[y, x1] = c("siding", 1)
        img[y0:y1 + 1, x0 - 1 if x0 > 0 else x0] = img[y0:y1 + 1, x0 - 1 if x0 > 0 else x0]

    def brace(x0, y0, n, d):
        for k in range(n):
            x, y = x0 + d * k, y0 + k
            img[y, x] = c("siding", 3)
            img[y, x - d] = c("siding", 4 if d > 0 else 2)
            img[y + 1, x] = c("siding", 0)

    for y in range(BEAM1, GROUND - 3):
        img[y, PL - 1] = c("siding", 0)
        img[y, PR + 4] = c("siding", 0)
    oak_v(PL, PL + 3, BEAM1, GROUND - 4)
    oak_v(PR, PR + 3, BEAM1, GROUND - 4)
    brace(PL + 4, OPEN0, 6, 1)
    brace(PR - 1, OPEN0, 6, -1)
    for (x0, x1) in ((PL - 1, PL + 4), (PR - 1, PR + 4)):
        for y in range(GROUND - 3, GROUND + 1):
            for x in range(x0, x1 + 1):
                s = 4 if y == GROUND - 3 else 3 if x < x0 + 3 else 2
                if x in (x0, x1) or y == GROUND:
                    s = 0
                img[y, x] = c("stone", s)
        img[GROUND - 3, x0] = img[GROUND - 3, x1] = 0
    # the carved beam
    for x in range(W):
        img[BEAM0, x] = c("siding", 6 if x < 52 else 5)
        img[BEAM0 + 1, x] = c("siding", 4)
        img[BEAM0 + 2, x] = c("siding", 3 if h2(x, 2, 451) < 0.85 else 2)
        img[BEAM0 + 3, x] = c("siding", 2)
        img[BEAM1, x] = c("siding", 0)
    # notched foot with rounded drops hanging into the bay, every six pixels between the braces
    for x0 in range(PL + 9, PR - 6, 6):
        img[BEAM0 + 3, x0 - 1] = c("siding", 0)               # the notch between drops
        img[BEAM1, x0 + 1:x0 + 3] = c("siding", 3)
        img[BEAM1 + 1, x0 + 1] = c("siding", 3)
        img[BEAM1 + 1, x0 + 2] = c("siding", 1)
        img[BEAM1 + 2, x0 + 1:x0 + 3] = c("siding", 0)
    # the beak ends, curled under past the posts, a carved roundel over each post
    for (xe, xi, side) in ((0, 1, -1), (W - 1, W - 2, 1)):
        img[BEAM1, xe] = 0
        img[BEAM1 - 1, xe] = c("siding", 0)
        img[BEAM1, xi] = c("siding", 0)
        img[BEAM0, xe] = c("siding", 0)
    for (rx, lit) in ((PL + 1, True), (PR + 1, False)):
        img[BEAM0 + 1, rx:rx + 2] = c("siding", 1)
        img[BEAM0 + 2, rx - 1 if lit else rx + 2] = c("siding", 1)
        img[BEAM0 + 2, rx:rx + 2] = c("siding", 6 if lit else 5)
        img[BEAM0 + 3, rx:rx + 2] = c("siding", 1)


# ================================================================= winter
def winter(a, roofm, plane):
    out = a.copy()
    for y, x in zip(*np.nonzero(roofm)):
        r, s = rs(a, x, y)
        if r == "thatch" and s >= 5:
            out[y, x] = c("thatch", 4)                         # wet thatch
    # the snow's lower edge per column, ragged in runs of two to four columns
    edge, x = {}, 0
    while x < W:
        run = 2 + int(3 * h2(x, 2, 461))
        e = 14 + int(3 * h2(x, 3, 462))
        for xx in range(x, min(W, x + run)):
            edge[xx] = e
        x += run
    snow = np.zeros((H, W), bool)
    for y in range(1, LIP_T - 2):
        for x in range(W):
            if roofm[y, x] and a[y, x] and rs(a, x, y)[1] > 0 and y <= edge[x]:
                i = inset(y)
                if x <= i or x >= W - 1 - i:
                    continue
                snow[y, x] = True
    for y, x in zip(*np.nonzero(snow)):
        below = not snow[y + 1, x]
        v = 7 if y < 9 else 6
        if x > W - 8:
            v = 5
        if x > W - 4:
            v = 4
        if below:
            v = 2 if h2(x, 4, 463) < 0.6 else 1                # the blue grey underside
        elif not snow[y + 2, x]:
            v = min(v, 5)
        out[y, x] = c("lawn", v)
        if below and rs(out, x, y + 1)[0] == "thatch":
            out[y + 1, x] = c("thatch", max(1, rs(out, x, y + 1)[1] - 1))
    # the roll: snow on its top, the ligger in bits, the skirt showing through
    for x in range(3, W - 3):
        if h2(x, 5, 464) < 0.4:
            out[3, x] = a[3, x]
        out[SKIRT, x] = c("lawn", 4) if (x - 3) % 6 in (1, 2, 3, 4) else c("lawn", 2)
    # lumps on the blanket
    for lx, ly in ((9, 8), (30, 10), (44, 7)):
        for dx, dy, v in ((1, 0, 7), (2, 0, 7), (3, 0, 7), (0, 1, 4), (4, 1, 4), (1, 2, 3), (2, 2, 3), (3, 2, 3)):
            if snow[ly + dy, lx + dx] and snow[ly + dy + 1, lx + dx]:
                out[ly + dy, lx + dx] = c("lawn", v)
    # a snow lip in runs on the eave's top
    x = 1
    while x < W - 1:
        run = 3 + int(5 * h2(x, 6, 465))
        if h2(x, 7, 466) < 0.7:
            for xx in range(x, min(W - 1, x + run)):
                out[LIP_T, xx] = c("lawn", 7 if xx < W - 12 else 5)
                out[LIP_T - 1, xx] = c("lawn", 6 if xx < W - 12 else 4)
        x += run + 1
    # the post pads, a drift on the plinth ledge, ice on the trough
    for (x0, x1) in ((PL - 1, PL + 4), (PR - 1, PR + 4)):
        for xx in range(x0 + 1, x1):
            out[GROUND - 3, xx] = c("lawn", 7 if x0 < 30 else 6)
        out[GROUND - 4, x0 + 1:x1] = c("lawn", 7 if x0 < 30 else 5)
    for x in range(BX0 + 1, BX0 + 8):
        out[PLINTH0, x] = c("lawn", 6)
    x0, x1, ry, _ = TROUGH
    for x in range(x0 + 1, x1):
        out[ry + 1, x] = c("water", 6 if x < x0 + 6 else 5)
        out[ry + 2, x] = c("water", 5 if x < x0 + 6 else 4)
    out[ry, x0 + 1:x0 + 4] = c("lawn", 7)
    out[ry + 3, x0 + 1:x1] = np.where(np.array([h2(xx, 8, 467) < 0.7 for xx in range(x0 + 1, x1)]),
                                      c("lawn", 7), out[ry + 3, x0 + 1:x1])
    # a little snow blown in at the front corners
    for (xs, ys) in ((7, 67), (8, 67), (9, 68), (7, 68), (8, 68), (55, 68), (56, 68), (56, 67), (10, 68)):
        out[ys, xs] = c("lawn", 6 if xs < 30 else 5)
    return out


def main():
    os.makedirs(os.path.dirname(SEED), exist_ok=True)
    if not os.path.exists(SEED):
        shutil.copy(SRC, SEED)
        shutil.copy(SRC_W, SEED_W)
    rng = random.Random(3117)
    img = np.zeros((H, W), np.uint8)
    roofm, plane = roof(img, rng)
    bay(img, rng)
    floor(img, rng)
    rack(img)
    hat(img)
    trough(img)
    frame(img)
    px.write_indexed(img, SRC)
    px.write_indexed(winter(img, roofm, plane), SRC_W)
    spec_path = os.path.join(HERE, "stable-spec.json")
    spec = json.load(open(spec_path))
    spec.update({
        "comment": "Stable (note 137, F3ta seed, F3tb shape pass, ruling 7), objects/stable.png and "
        "stable-winter.png; the PNGs are the source (stable-shape-pass.py reproduces F3tb, "
        "stable-seed.py is frozen). An open fronted oak post shelter under a thatched lean-to roof "
        "sloping down to the front, on a fieldstone plinth along the back and sides; a hay rack, a "
        "hat peg and a trough inside. One state, no door. All numbers in the picture's pixels. The "
        "bottom 32 rows (38 to 69) are the 4 by 2 tile footprint, 64 wide; the roof rises above it "
        "to row 0, 70 px above the ground. Anchor bottom centre. No overhang past the footprint's "
        "width. The open bay (between the corner posts, under the beam) is open to the ground: the "
        "horse stands inside on horseTile, the front row's 2nd tile (x 16 to 31 of rows 54 to 69), "
        "the game's FOOTPRINTS.stable.doorX. Blocking: today all 8 footprint tiles block; at F6 the "
        "horse's waiting spot moves from in front of the stable to horseTile and that tile stops "
        "blocking (the back row, the corner tiles with the posts and the trough's tile stay solid). "
        "The eave beam's underside (beamUnderside, its bottom row) is 40 px above the ground; its "
        "carved drops hang 2 px lower.",
        "width": W,
        "height": H,
        "anchor": {"x": W // 2, "y": GROUND},
        "solid": {"x": 0, "y": H - 32, "w": W, "h": 32},
        "openBay": {"x": BX0, "y": OPEN0, "w": BX1 - BX0 + 1, "h": GROUND - OPEN0 + 1},
        "beamUnderside": BEAM1,
    })
    with open(spec_path, "w") as f:
        json.dump(spec, f, indent=2)
        f.write("\n")
    print("wrote stable, stable-winter and stable-spec.json", img.shape)


if __name__ == "__main__":
    main()
