#!/usr/bin/env python3
"""greenhouse-v2-shape-pass: the F4b shape pass on the greenhouse (note 137, rulings 3 and 8).

Reads the F4a seed pictures at commit d68123ed with `git show` (so a rerun never applies the pass
twice; no file in build/ is needed) and writes objects/greenhouse-v2.png, -winter, -ruin and
-ruin-winter and objects/greenhouse-v2-spec.json. greenhouse-v2-seed.py is frozen: the PNGs are
the source from here on. Size 96 by 112, anchor (48, 111), footprint 6 by 4 (rows 48 to 111),
door bay x 32 to 47 (leaves x 33 to 46, rows 75 to 108) unchanged.

From the seed the stone base (rows 99 to 111) is kept in both states and, in the ruin, the back
base wall and the side walls' tops; the rest above the base is redrawn at shape level:

  1. The entrance: the seed's tiny wheel window in the gable and the door's small arch are gone.
     A big half wheel fanlight stands over the door, centred on it (x 39.5), springing from the
     transom (row 74) with its crown under the tie beam (row 62) and a keystone into the beam:
     a double rim, a middle ring, a hub and five radiating bars. The door's jambs run up into it, so door and fanlight read as one entrance; the
     plain bays lose their arched heads (a straight top light with a mullion), so the fanlight is
     the one curve of the front. Small brackets under the tie beam at the posts.
  2. Depth: the roof planes are glass seen from above, a step lighter than the upright gable
     (sky reflected): the left plane lit (glass 3 at the back to glass 2 at the eave), the
     right in shade. Thin glazing bars down the slope, purlins running back, a ridge with a
     beaded cresting, a big ball finial at the front peak and a knob at the back peak, a thin
     back barge, gutters on the side eaves, and the back tie beam seen faintly through the roof.
  3. The step: a worn stone slab (lit top with a worn dip, a front face, chipped ends). The door's
     kick panels are a raised iron panel each instead of the riveted grid that read as a drain.
  4. Glass: the cottage windows' ramp (glass 0 to 3). Sky reflection in the upper panes, darker
     low down, darkest where the plants stand behind it; a few glints placed by hand. Plants
     redrawn by hand: two citrus trees in tubs, bean canes with flowers, ferns and seed trays.
  5. Ruin: the same frame as the repaired house with breaks spread over it (a snapped purlin
     hanging on the left plane, a sagging rafter and a missing back barge length on the right,
     the right barge cracked, a gable post gone, the fanlight's right quarter and two bars gone
     with one hanging loose, the transom snapped in the 1st bay, the 5th bay's sash gone, a bent
     post, a slight tie beam sag), rust on some bars. The back frame (tie beam, transom, posts)
     seen through it. The floor redrawn: bare earth, a few old flags of their own shapes, a heap
     of fallen stones under the back wall's gap, single fallen stones, a glazed sash lying flat
     with glass shards, weeds and grass. Vines from four roots, woody and 2 px thick at the base,
     climbing beside the posts and running along the tie beam and the transom, a few tendrils
     hanging. The broken places of the front base show the floor behind a jagged top.
  6. Winter from these summer pictures, snow only on top faces: the roof panes (lit left, shade
     right, a soft lip at each pane's front, a ragged melt at the eave where the house is warm),
     the barge, the tie beam, the finials, the base ledge (banked in runs), the step; in the
     ruin the floor (stones show their front faces, weeds and the sash's bars poke through),
     the back wall and side tops, and each horizontal or sloping bar's top. Vines bare.

Run from art-source/:  python3 objects/greenhouse-v2-shape-pass.py
"""
import io
import json
import math
import os
import random
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

REV = "d68123ed"
STEM = "greenhouse-v2"
I = px.INDEX_OF
W, H = 96, 112

GROUND, FOOT0, BASE0 = 111, 48, 99
EAVE0, EAVE1 = 59, 61
TRANS, RAIL = 74, 86
PEAK, D = 33, 32
POSTS = [(0, 1), (15, 16), (31, 32), (47, 48), (63, 64), (79, 80), (94, 95)]
BAYS = [(a[1] + 1, b[0] - 1) for a, b in zip(POSTS, POSTS[1:])]
DOORBAY = 2
DOOR0, DOOR1, STEP0 = 75, 108, 109
BACK0, BACK1 = 68, 79
FX, FR = 39.5, 12.5               # the fanlight's centre column and radius (springs at TRANS)


def c(ramp, s):
    top = max(k for (r, k) in I if r == ramp)
    return I[(ramp, int(min(top, max(0, s))))]


def seed(name):
    raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/{name}"], cwd=HERE,
                         check=True, capture_output=True).stdout
    return px.read_indexed(io.BytesIO(raw))


def ye(x):
    xx = x if x < 48 else 95 - x
    return int(round(EAVE0 - (EAVE0 - PEAK) * (xx + 0.5) / 48))


def yb(x):
    return ye(x) - D


def ramp(v):
    return px.RAMP_OF[v] if v else None


def step_of(v):
    return px.STEP_OF[v] if v else None


def put(img, x, y, col):
    if 0 <= x < W and 0 <= y < H:
        img[y, x] = col


def line(x0, y0, x1, y1):
    """Bresenham points from (x0, y0) to (x1, y1)."""
    pts = []
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            return pts
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fdist(x, y):
    return math.hypot(x - FX, y - TRANS)


def in_fan(x, y):
    return y < TRANS and fdist(x, y) < FR + 0.5


def stamp(img, x0, y0, art, key):
    for j, row in enumerate(art):
        for i, ch in enumerate(row):
            if ch in key:
                put(img, x0 + i, y0 + j, key[ch])


# ---------------------------------------------------------------- the glass (repaired)
# per bay: the row where the sky's reflection gives way to the darker low glass
GABLE_SPLIT = [52, 48, 45, 44, 47, 51]
ROOF_BACK = {0: 0.62, 1: 0.55, 2: 0.48}       # left plane: depth above which glass 3 shows
# the plants' ragged tops per column (x 2 to 93): rows 50 + digit at the back, 76 + digit in front
BACK_TOP = ("55443334566654433223456677765443345556666554432233344566654432234455667"
            "766543334456665543221")
FRONT_TOP = ("87644455678897654322346788876543456789998654334567887654321234567786543"
             "344566788765443345677")


def glass(img):
    # the roof planes, seen from above: lighter than the upright gable
    for x in range(2, 94):
        for y in range(yb(x) + 2, ye(x)):
            t = (ye(x) - y) / D
            if x < 48:
                pane = 0 if x < 17 else (1 if x < 32 else 2)
                img[y, x] = c("glass", 3 if t > ROOF_BACK[pane] else 2)
            else:
                img[y, x] = c("glass", 2 if t > 0.7 else 1)
    # the back tie beam seen faintly through the roof
    for x in range(2, 94):
        y = EAVE0 - D
        if yb(x) + 2 <= y < ye(x):
            img[y, x] = c("glass", max(0, step_of(img[y, x]) - 1))
    # reflections on the left plane (down to the right, the slope's fall) and the right plane
    for (x0, y0, n) in ((5, 33, 4), (20, 22, 5), (36, 12, 3), (9, 44, 2), (25, 40, 3)):
        for k in range(n):
            x, y = x0 + k, y0 + k
            if yb(x) + 2 <= y < ye(x) and x < 47:
                img[y, x] = c("glass", 3)
    for (x0, y0, n) in ((54, 17, 3), (69, 28, 4), (85, 41, 2), (58, 40, 2)):
        for k in range(n):
            x, y = x0 + k, y0 + k
            if yb(x) + 2 <= y < ye(x) and x > 48:
                img[y, x] = c("glass", 2)
    # the gable: the sky seen through the roof above, a darker reflection band below, per pane
    for i, (a, b) in enumerate(BAYS):
        for x in range(a, b + 1):
            for y in range(ye(x) + 3, EAVE0):
                img[y, x] = c("glass", 2 if y < GABLE_SPLIT[i] + (x - a) // 5 else 1)
    for x in range(2, 94):                     # the back wall's transom, faint through it
        y = TRANS - D
        if ye(x) + 3 <= y and img[y, x]:
            img[y, x] = c("glass", step_of(img[y, x]) - 1)
    # the front wall: the upper lights, then the inside
    for x in range(2, 94):
        for y in range(EAVE1 + 1, BASE0):
            if y < TRANS:
                img[y, x] = c("glass", 2 if y < 66 + (x % 16) // 6 else 1)
            elif y < 80:
                img[y, x] = c("glass", 1)
            else:
                img[y, x] = c("sage", 1)
    # the fanlight's glass: bright, the sky in its outer ring
    for x in range(26, 54):
        for y in range(EAVE1 + 1, TRANS):
            if fdist(x, y) < FR - 1.5:
                img[y, x] = c("glass", 3 if fdist(x, y) >= 8 and y < 70 else 2)
    # the back benches' plants, dim through two panes of glass: a ragged top per column
    for x in range(2, 94):
        top = 50 + int(BACK_TOP[x - 2])
        for y in range(top, TRANS):
            if EAVE0 <= y <= EAVE1:
                continue
            if in_fan(x, y) and y < 70:
                continue                       # the fanlight stays clear
            s = 2 if y < top + 2 else 1
            img[y, x] = c("sage", s)
            if y == top and x > 2 and 50 + int(BACK_TOP[x - 3]) > top:
                img[y, x] = c("sage", 3)       # the lit left edge of each crown
    # the front benches' foliage mass: a ragged top per column, lit edges
    for x in range(2, 94):
        top = 76 + int(FRONT_TOP[x - 2])
        for y in range(top, 95):
            s = 2 if y < top + 2 else (1 if y < 91 else 0)
            img[y, x] = c("crop", s)
            if y == top and x > 2 and 76 + int(FRONT_TOP[x - 3]) > top:
                img[y, x] = c("crop", 3)
    for x in range(2, 94):                     # the bench edge inside
        for y in (95, 96, 97, 98):
            img[y, x] = c("sage", 1 if y in (95, 98) else 0)
        if x % 13 == 5:
            img[96, x] = c("sage", 2)


# plants seen through the glass. L lit, M mid, D shade, d dark, F fruit, R flower, T stem, P pot
PKEY = {"L": ("crop", 3), "M": ("crop", 2), "D": ("crop", 1), "d": ("crop", 0),
        "l": ("crop", 4), "F": ("bloom", 1), "R": ("fruit", 3), "T": ("timber", 1),
        "P": ("soil", 3), "p": ("soil", 1), "q": ("soil", 2)}
CITRUS = [
    "    MLLM     ",
    "  MlLLLMM    ",
    " MLLFLLMMD   ",
    " LLLLLMLMDD  ",
    "MLlLLMMFMMD  ",
    "MLLLMMMMMDDd ",
    " MLFMMMDMDDd ",
    " MMMMMDDFDd  ",
    "  DMMDDDDdd  ",
    "   dDDTdd    ",
    "      T      ",
    "      T      ",
    "      T      ",
    "    PPPPp    ",
    "    PqqPp    ",
    "    qPPqp    ",
]
CITRUS2 = [
    "   MLM      ",
    " MLlLLM     ",
    "MLLLFLMD    ",
    "LlLLLMMDd   ",
    "MLLMFMMDD   ",
    " MMMMMDFd   ",
    "  DMDDDd    ",
    "    T       ",
    "    T       ",
    "    T       ",
    "   PPPp     ",
    "   PqPp     ",
    "   qPqp     ",
]
CANES = [
    "T   T  ",
    "TL  TM ",
    "LTM TL ",
    "TLM LT ",
    "RLMTLTD",
    "TLDMTMD",
    "LTRLMTD",
    "MLTDLTR",
    "TMLDMTD",
    "LTDMLTd",
    "MTLDRTD",
    "TLMDLMD",
    "DTMdDTd",
    "PPPPPPp",
    "qPqPqPp",
]
FERN = [
    "  L    M  ",
    " L L  M M ",
    "L LML M MD",
    " LLMLMMDMD",
    "LMLMMMDMDd",
    "MMMDMDDDdd",
    " PPPPPPpp ",
    " qPqqPqpp ",
]
TRAY = [
    " L M L M ",
    "LMLDLMDMD",
    "PPPPPPPPp",
]


def plants(img, winter):
    key = {k: c(*v) for k, v in PKEY.items()}
    for (x, y, art) in ((2, 80, CANES), (7, 87, FERN), (16, 79, CITRUS), (25, 92, TRAY),
                        (49, 87, FERN), (56, 92, TRAY), (66, 82, CITRUS2), (73, 87, FERN),
                        (86, 80, CANES), (79, 92, TRAY)):
        stamp(img, x, y, art, key)
    for x in range(33, 47):                    # the door's bay stays the path in
        for y in range(TRANS + 1, BASE0):
            img[y, x] = c("glass", 0)
    # glints on the front glass, placed by hand: short streaks up to the right
    for (x0, y0, n) in ((4, 79, 3), (19, 77, 2), (52, 92, 3), (67, 90, 2), (84, 78, 3),
                        (11, 55, 3), (57, 50, 2), (84, 56, 2), (22, 66, 2), (62, 68, 2)):
        for k in range(n):
            x, y = x0 + k, y0 - k
            if 2 <= x < 94 and not 33 <= x <= 46:
                img[y, x] = c("glass", 3)


# ---------------------------------------------------------------- the iron frame
def silver(img, x, y, s):
    if 0 <= x < W and 0 <= y < H:
        img[y, x] = c("silver", s)


def frame(img, ruin):
    """The iron frame. Same geometry in both states; the ruin leaves out or bends pieces."""
    I_ = lambda x, y, s: silver(img, x, y, s)   # noqa: E731
    # the back barge (the back gable's edge): thin
    for x in range(W):
        if ruin and 71 <= x <= 79:
            continue
        I_(x, yb(x), 2 if x < 48 else 1)
        I_(x, yb(x) + 1, 0)
    if ruin:
        for (x, y) in ((70, yb(70) + 2), (80, yb(80) + 2), (80, yb(80) + 3)):
            I_(x, y, 0)
    # glazing bars down the slope, every 8 rows (parallel to the barge)
    for x in range(2, 94):
        for k in (1, 2, 3):
            y = ye(x) - 8 * k
            if ruin:
                if k == 2 and 17 <= x <= 30:
                    continue                    # a pane row gone on the left
                if k == 3 and 84 <= x <= 93:
                    continue
                if k == 1 and 65 <= x <= 78:
                    y += int(round(2.4 * math.sin(math.pi * (x - 64) / 15)))   # a bent rafter
            I_(x, y, 1 if x < 48 else 0)
    if ruin:                                    # the snapped rafter's end hanging
        for (x, y) in ((84, ye(84) - 23), (84, ye(84) - 22), (85, ye(84) - 21), (85, ye(84) - 20)):
            I_(x, y, 0)
    # purlins running back (in line with the posts), 1 px
    for (a, b) in ((15, 16), (31, 32), (63, 64), (79, 80)):
        x = a if a < 48 else b
        for y in range(yb(x) + 2, ye(x)):
            if ruin and x == 15 and ye(x) - 17 < y < ye(x) - 7:
                continue                        # snapped: the upper part stays
            I_(x, y, 1 if x < 48 else 0)
    if ruin:                                    # the snapped purlin's lower end hangs
        y0 = ye(15) - 17
        for k, (dx, dy) in enumerate(((0, 1), (1, 2), (1, 3), (2, 4), (2, 5))):
            I_(15 + dx, y0 + dy, 1)
    # the ridge with a beaded cresting
    for y in range(yb(47) + 1, PEAK):
        I_(47, y, 3)
        I_(48, y, 0)
    for y in range(4, PEAK - 2, 3):
        if ruin and 14 <= y <= 20:
            continue
        I_(46, y, 2)
        I_(49, y, 1)
    # the side eaves (gutters) and the corner posts
    for y in range(yb(0), BASE0):
        I_(0, y, 2)
        I_(1, y, 0)
        I_(94, y, 1)
        I_(95, y, 0)
    for y in range(yb(0), EAVE0):               # the gutter's lip
        if not (ruin and 36 <= y <= 41):
            I_(2, y, 1)
            I_(93, y, 0)
    # the front barge: 3 rows (2 in the ruin), lit on the left
    for x in range(W):
        if ruin and 73 <= x <= 77:
            continue
        y = ye(x)
        I_(x, y, 3 if x < 48 else 2)
        I_(x, y + 1, 1)
        I_(x, y + 2, 0)
    if ruin:                                    # the cracked barge's end dropped
        for (x, y) in ((78, ye(78) + 3), (79, ye(79) + 3), (72, ye(72) + 3)):
            I_(x, y, 0)
    # finials: a ball at the front peak, a knob at the back
    fin = [(47, 22, 1), (47, 23, 3), (48, 23, 1), (46, 24, 2), (47, 24, 4), (48, 24, 3),
           (49, 24, 1), (46, 25, 1), (47, 25, 3), (48, 25, 2), (49, 25, 0), (47, 26, 1),
           (48, 26, 0), (46, 29, 2), (47, 29, 4), (48, 29, 2), (49, 29, 0)]
    for y in range(27, PEAK + 1):
        I_(47, y, 3)
        I_(48, y, 1)
    for (x, y, s) in fin:
        if ruin and y < 27:
            continue                            # the ball is gone, the shaft stays
        I_(x, y, s)
    if ruin:
        I_(47, 26, 1)
    I_(47, 0, 3)
    I_(48, 0, 1)
    # the tie beam with rivets (the ruin's right part sags a little)
    for x in range(W):
        sag = int(round(2 * math.sin(math.pi * (x - 68) / 22))) if ruin and 68 <= x <= 90 else 0
        I_(x, EAVE0 + sag, 3 if x < 48 else 2)
        I_(x, EAVE0 + 1 + sag, 1)
        I_(x, EAVE1 + sag, 0)
        if x % 8 == 4 and x not in (36, 44):
            I_(x, EAVE0 + 1 + sag, 3)
    # the gable posts up to the barge
    for (a, b) in POSTS[1:-1]:
        y0 = ye(a) + 3 if (a, b) != (47, 48) else PEAK + 1
        for y in range(y0, EAVE0):
            if ruin and (a, b) == (63, 64) and y < 54:
                continue                        # gone, a stub on the beam
            bend = -((52 - y) // 6) if ruin and (a, b) == (15, 16) and y < 52 else 0
            I_(a + bend, y, 2 if a < 48 else 1)
            I_(b + bend, y, 0)
    # the front wall posts (the jambs stop at the fanlight)
    for (a, b) in POSTS:
        for y in range(EAVE1 + 1, BASE0):
            if in_fan(a, y) or in_fan(b, y):
                continue
            bend = -((86 - y) // 6) if ruin and (a, b) == (79, 80) and y < 86 else 0
            I_(a + bend, y, 2 if a < 90 else 1)
            I_(b + bend, y, 0)
    # brackets under the tie beam at each post, outside the fanlight
    for (a, b) in POSTS:
        for (x, y) in ((a - 2, 62), (a - 1, 62), (a - 1, 63), (b + 1, 62), (b + 2, 62), (b + 1, 63)):
            if 2 <= x <= 93 and not in_fan(x, y) and not (ruin and a in (63, 79)):
                I_(x, y, 1)
    # transom, mullions, rails
    for x in range(2, 94):
        if any(a <= x <= b for (a, b) in POSTS):
            continue
        if ruin and 5 <= x <= 10:
            continue                            # snapped in the 1st bay
        I_(x, TRANS, 1)
    if ruin:
        for (x, y) in ((4, 75), (4, 76), (11, 75), (11, 76), (12, 77)):
            I_(x, y, 1)
    for i, (a, b) in enumerate(BAYS):
        if i == DOORBAY:
            continue
        mx = (a + b) // 2
        if ruin and i == 4:
            continue                            # the 5th bay's sash is gone
        y0 = EAVE1 + 1 if not (ruin and i == 1) else 90
        for y in range(y0, BASE0):
            if not in_fan(mx, y):
                I_(mx, y, 1)
        if not (ruin and i in (0, 5)):
            for x in range(a, b + 1):
                I_(x, RAIL, 1)
    # the fanlight
    rim_gone = (lambda ang: ang < 38) if ruin else (lambda ang: False)
    for y in range(EAVE1 + 1, TRANS):
        for x in range(26, 54):
            d = fdist(x, y)
            ang = math.degrees(math.atan2(TRANS - y, x - FX))
            if FR - 1.5 <= d < FR + 0.5 and not rim_gone(ang):
                I_(x, y, (2 if x < FX else 1) if d >= FR - 0.5 else 0)
            elif 7.0 <= d < 8.0 and not (ruin and ang < 70):
                I_(x, y, 1)
            elif d < 3.0:
                I_(x, y, 2 if (x < FX and d < 2.0) else 1)
    for ang in (30, 60, 90, 120, 150):
        if ruin and ang in (30, 60):
            continue
        r = 3.0
        while r < FR - 1:
            x = int(round(FX + r * math.cos(math.radians(ang)) - 0.01))
            y = int(round(TRANS - r * math.sin(math.radians(ang))))
            I_(x, min(y, TRANS - 1), 0 if ang < 90 else 1)
            r += 0.5
    if ruin:                                    # one bar hanging loose from the hub
        for (x, y) in ((43, 72), (44, 72), (45, 73), (46, 73), (47, 73)):
            I_(x, y, 0)
    for (x, y, s) in ((39, 60, 4), (40, 60, 3), (39, 61, 3), (40, 61, 2), (39, 62, 2),
                      (40, 62, 1), (38, 62, 1), (41, 62, 0)):
        I_(x, y, s)                             # the keystone
    for x in range(26, 54):                     # the transom runs under the fan
        if not any(a <= x <= b for (a, b) in POSTS) or 31 < x < 48:
            I_(x, TRANS, 1)


# ---------------------------------------------------------------- the door and the step
def door(img):
    for y in range(DOOR0, DOOR1 + 1):
        for x in range(33, 47):
            if y < 81:
                s = ("glass", 2)
            elif y < 91:
                s = ("glass", 1)
            else:
                s = ("glass", 0)
            img[y, x] = c(*s)
    for (x0, x1) in ((33, 39), (40, 46)):
        mid = x0 + 3
        for y in range(DOOR0, DOOR1 + 1):
            img[y, x0] = c("silver", 2)
            img[y, x1] = c("silver", 0 if x1 == 46 else 1)
        for y in range(DOOR0 + 1, 97):
            img[y, mid] = c("silver", 1)
        for x in range(x0, x1 + 1):
            img[DOOR0, x] = c("silver", 1)
            img[RAIL, x] = c("silver", 1)
            img[97, x] = c("silver", 0)
            img[98, x] = c("silver", 3)
            img[107, x] = c("silver", 1)
            img[108, x] = c("silver", 0)
        # the raised kick panel
        for y in range(99, 107):
            for x in range(x0 + 1, x1):
                img[y, x] = c("silver", 2)
        for x in range(x0 + 2, x1 - 1):
            img[100, x] = c("silver", 3)
            img[105, x] = c("silver", 1)
        for y in range(100, 106):
            img[y, x0 + 1] = c("silver", 3) if y < 105 else c("silver", 2)
            img[y, x1 - 1] = c("silver", 1)
        for y in range(101, 105):
            for x in range(x0 + 2, x1 - 1):
                img[y, x] = c("silver", 2)
        img[100, x1 - 1] = c("silver", 2)
    for (x, y) in ((34, 80), (35, 79), (41, 83), (42, 82), (43, 81), (44, 92), (45, 91)):
        img[y, x] = c("glass", 3)
    img[91, 38] = c("gold", 3)
    img[92, 38] = c("gold", 1)
    img[91, 41] = c("gold", 2)
    img[92, 41] = c("gold", 1)


STEP_TOP = "..4444434333333444.."      # x 30 to 49: a worn dip in the middle
STEP_MID = "1.3332322222223332.1"
STEP_FACE = "1222222221222222211."


def step(img):
    for i, row in enumerate((STEP_TOP, STEP_MID, STEP_FACE)):
        for k, ch in enumerate(row):
            x = 30 + k
            if ch == ".":
                continue
            s = int(ch)
            if x >= 47 and s > 1:
                s -= 1                          # the right end in shade
            img[STEP0 + i, x] = c("stone", s)
    img[STEP0, 30] = c("stone", 1)
    img[STEP0, 31] = c("stone", 3)
    img[STEP0, 48] = c("stone", 2)


# ---------------------------------------------------------------- repaired
def repaired(seed_img):
    img = np.zeros((H, W), np.uint8)
    img[BASE0:, :] = seed_img[BASE0:, :]
    glass(img)
    plants(img, False)
    frame(img, False)
    door(img)
    for x in range(30, 50):
        for y in range(STEP0, GROUND + 1):
            img[y, x] = seed_img[y, x] if not 31 <= x <= 48 else 0
    step(img)
    return img


# ---------------------------------------------------------------- the ruin
def soil_floor(img):
    """Bare earth between the back wall and the front base, and in the doorway."""
    for x in range(3, 93):
        for y in range(BACK1 + 1, GROUND + 1):
            if y >= BASE0 and not 33 <= x <= 46:
                continue
            img[y, x] = c("post", 2)
    # the back wall's shadow, ragged
    edge = "2232221222332222122232222332122222123222232212222233222122223322212223222322122223222232"
    for x in range(3, 93):
        for y in range(BACK1 + 1, BACK1 + 1 + int(edge[(x - 3) % len(edge)])):
            img[y, x] = c("post", 1)
    # drier lighter earth and damp darker patches, hand placed blobs (x, y, w, h)
    for (x0, y0, w, h, s) in ((5, 88, 7, 2, 3), (30, 84, 9, 2, 3), (40, 95, 6, 2, 3),
                              (66, 83, 5, 1, 3), (80, 91, 8, 2, 3), (14, 95, 4, 1, 1),
                              (56, 95, 6, 2, 1), (86, 84, 4, 2, 1), (35, 104, 5, 2, 3)):
        for y in range(y0, y0 + h):
            for x in range(x0 + (1 if y == y0 else 0), x0 + w - (1 if y == y0 + h - 1 else 0)):
                if img[y, x] and ramp(img[y, x]) == "post":
                    img[y, x] = c("post", s)


# flags: a lit edge, the face, a dark front edge, x a crack
FLAG1 = ["aaaaaa  ",
         "abbbbbba",
         "abbxbbbc",
         "bbbbxbbc",
         " ccccccc"]
FLAG2 = [" aaaa ",
         "abbbba",
         "abxbbc",
         "bbbbbc",
         "ccccc "]
FLAG3 = ["aaaaaaaaa ",
         "abbbbbbbbc",
         "abbbbxxbbc",
         "  bbbbbbbc",
         "   cccccc "]
FLAG4 = ["aaa  ",
         "abba ",
         "bbbbc",
         " ccc "]
# fallen stones: t lit top, s top in shade, f face, g face shade, d dark, h shadow on the ground
STONE1 = [" tts ",
          "ttsss",
          "ffffg",
          "fffgg",
          " hhhh"]
STONE2 = [" ts ",
          "tsss",
          "ffgg",
          " hhh"]
STONE3 = ["  tt  ",
          " tttss",
          "tttsss",
          "ffffgg",
          "fffggd",
          " hhhhh"]
STONE4 = ["ts ",
          "fg ",
          "hh "]
SASH = ["   aaaaaaaaaaaaa",
        "  a.....a.....a ",
        " a.....a.....a  ",
        "aaaaaaaaaaaaaa  "]
WEEDS = [[" l ", "lml", " m "], ["l  l", " ml ", " mm "], ["  l", "lm ", "m  "],
         [" l l ", "lmlm ", " mm  "]]
GRASS = [["g g", "ggg"], ["gg", " g"], [" g ", "ggg"]]

FLAGS = [(5, 82, FLAG1), (40, 86, FLAG3), (13, 90, FLAG2), (52, 82, FLAG4), (76, 87, FLAG1),
         (35, 100, FLAG2), (23, 93, FLAG4)]
STONES = [(19, 80, STONE3), (24, 81, STONE1), (28, 83, STONE2), (16, 84, STONE4),
          (61, 93, STONE1), (70, 92, STONE2), (86, 81, STONE3), (9, 94, STONE2),
          (37, 106, STONE4)]
SHARDS = [(60, 88), (48, 91)]
WEEDS_AT = [(3, 92, 0), (12, 86, 1), (33, 90, 2), (45, 82, 3), (58, 86, 0), (73, 96, 2),
            (84, 88, 1), (91, 85, 0), (44, 101, 2), (38, 95, 3), (64, 81, 1)]
GRASS_AT = [(4, 96, 0), (20, 96, 1), (29, 96, 2), (50, 97, 0), (78, 96, 1), (88, 97, 2),
            (34, 107, 0), (43, 106, 1), (8, 81, 1), (71, 80, 2)]


def rubble(img, winter):
    if winter:
        fkey = {"a": ("lawn", 7), "b": ("lawn", 7), "x": ("lawn", 5), "c": ("lawn", 3)}
        skey = {"t": ("lawn", 7), "s": ("lawn", 3), "f": ("stone", 3), "g": ("stone", 2),
                "d": ("stone", 1), "h": ("lawn", 1)}
    else:
        fkey = {"a": ("stone", 4), "b": ("stone", 3), "x": ("stone", 1), "c": ("stone", 2)}
        skey = {"t": ("stone", 4), "s": ("stone", 3), "f": ("stone", 3), "g": ("stone", 2),
                "d": ("stone", 1), "h": ("post", 1)}
    for (x, y, art) in FLAGS:
        stamp(img, x, y, art, {k: c(*v) for k, v in fkey.items()})
    # the glazed sash lying flat, glass gone but for a corner
    for j, row in enumerate(SASH):
        for i, ch in enumerate(row):
            x, y = 50 + i, 87 + j
            if ch == "a":
                img[y, x] = c("silver", 1 if j < 3 else 0)
                if winter and j < 3 and (i * 7 + j) % 5:
                    img[y, x] = c("lawn", 7 if j else 4)
            elif ch == "." and winter:
                img[y, x] = c("lawn", 7)
    if not winter:
        for (x, y) in ((54, 88), (55, 88), (54, 89)):
            img[y, x] = c("glass", 2)
        for (x, y) in SHARDS:
            img[y, x] = c("glass", 3)
    for (x, y, art) in STONES:
        stamp(img, x, y, art, {k: c(*v) for k, v in skey.items()})
    if winter:
        for (x, y, k) in WEEDS_AT[::2]:
            put(img, x + 1, y, c("leaf", 2))
            put(img, x + 1, y + 1, c("leaf", 1))
        return
    for (x, y, k) in WEEDS_AT:
        stamp(img, x, y, WEEDS[k], {"l": c("leaf", 4), "m": c("leaf", 3)})
    for (x, y, k) in GRASS_AT:
        stamp(img, x, y, GRASS[k], {"g": c("leaf", 2)})


def back_frame(img):
    """The back wall's frame seen through the front: tie beam, transom, posts (darker)."""
    for x in range(3, 93):
        if 42 <= x <= 52:
            continue
        img[EAVE0 - D, x] = c("silver", 1)
        img[EAVE0 - D + 1, x] = c("silver", 0)
        if not 60 <= x <= 70:
            img[TRANS - D, x] = c("silver", 1)
    for (a, b) in POSTS[1:-1]:
        for y in range(yb(a) + 2, BACK0):
            if (a, b) == (31, 32) and 40 <= y < 52:
                continue
            img[y, a] = c("silver", 1)
            img[y, b] = c("silver", 0)


# vines: (root x, root y, hand path of points, woody rows from the root)
VINES = [
    [(3, 98), (3, 92), (2, 86), (3, 79), (2, 72), (3, 66), (4, 63), (10, 63), (16, 64),
     (22, 63)],
    [(10, 63), (10, 68), (9, 71)],
    [(16, 64), (17, 68)],
    [(3, 84), (6, 82), (8, 80), (8, 76)],
    [(62, 98), (62, 93), (61, 87), (62, 80), (61, 74), (62, 66), (63, 63), (70, 64),
     (76, 66), (82, 65)],
    [(70, 64), (70, 69), (71, 72)],
    [(62, 80), (66, 79), (69, 76)],
    [(91, 98), (92, 92), (91, 85), (92, 78), (91, 75), (86, 75), (82, 74)],
    [(86, 75), (86, 80)],
    [(12, 79), (13, 75), (12, 71), (14, 68)],
]
TRUNKS = {0: 12, 4: 12, 7: 9}


def vine_paths():
    out = []
    for v in VINES:
        pts = []
        for (p, q) in zip(v, v[1:]):
            seg = line(*p, *q)
            pts += seg if not pts else seg[1:]
        out.append(pts)
    return out


def vines(img, winter):
    rnd = random.Random(23)
    for n, pts in enumerate(vine_paths()):
        trunk = TRUNKS.get(n, 0)
        for k, (x, y) in enumerate(pts):
            if k < trunk:
                put(img, x, y, c("timber", 2 if winter else 1))
                put(img, x + 1, y, c("timber", 1 if winter else 0))
            else:
                put(img, x, y, c("timber", 1) if winter else c("leaf", 1))
        if winter:
            for k in range(trunk, len(pts), 5):
                x, y = pts[k]
                if rnd.random() < 0.4:
                    put(img, x + 1, y - 1, c("leaf", 3))    # a dead leaf hanging on
            continue
        k = trunk // 2
        while k < len(pts):
            x, y = pts[k]
            side = rnd.choice((-1, 1))
            clump = rnd.choice(((( 0, 0, 3), (side, 0, 4), (side, -1, 3), (0, 1, 2)),
                                ((side, 0, 3), (side * 2, 0, 2), (side, 1, 2)),
                                ((0, -1, 4), (side, -1, 3), (side, 0, 2), (-side, 0, 3)),
                                ((side, 0, 4), (side, 1, 3))))
            for (dx, dy, s) in clump:
                put(img, x + dx, y + dy, c("leaf", s))
            k += rnd.choice((2, 3, 3, 4))


BREAKS = [(7, "122232"), (65, "234444443332"), (88, "11211")]   # x0, depth per column


def ruin(seed_img, winter):
    img = np.zeros((H, W), np.uint8)
    # kept from the seed: the back base wall, the side walls' tops, the front base
    for y in range(BACK0, GROUND + 1):
        for x in range(W):
            v = seed_img[y, x]
            keep = ramp(v) == "stone" and (y < BACK1 + 1 or x <= 2 or x >= 93 or y >= BASE0)
            if keep and not (BASE0 <= y <= DOOR1 and 33 <= x <= 46):
                img[y, x] = v
    # fill the vines' and the floor's leftovers in the kept walls from the stone to the left
    for y in range(BACK0, GROUND + 1):
        for x in range(W):
            wall = y <= BACK1 or x <= 2 or x >= 93 or (y >= BASE0 and not 33 <= x <= 46)
            if wall and img[y, x] == 0 and x > 0 and img[y, x - 1] and not (
                    y <= BACK0 + 4 and 20 <= x <= 28):
                img[y, x] = img[y, x - 1]
    # the front base's broken places: the floor shows behind a jagged top
    soil_floor(img)
    for (x0, depth) in BREAKS:
        for i, ch in enumerate(depth):
            x, d = x0 + i, int(ch)
            for y in range(BASE0, BASE0 + d):
                img[y, x] = c("post", 2 if y > BASE0 else 1)
            img[BASE0 + d, x] = c("stone", 4 if i % 3 else 3)
            img[BASE0 + d + 1, x] = c("stone", 2)
    back_frame(img)
    for y in range(BACK1 + 1, BASE0):          # the side walls' tops run to the front
        for (x, s) in ((0, 4), (1, 3), (2, 2), (93, 2), (94, 3), (95, 2)):
            img[y, x] = c("stone", s)
    rubble(img, winter)
    frame(img, True)
    for x in range(30, 50):
        for y in range(STEP0, GROUND + 1):
            if 31 <= x <= 48:
                img[y, x] = 0
    step(img)
    # rust on the old iron, placed by hand
    for (x, y) in ((16, 70), (16, 71), (32, 88), (64, 93), (95, 80), (1, 66), (48, 66),
                   (20, 59), (21, 59), (58, 61), (80, 98), (15, 92), (88, 74), (0, 90)):
        if ramp(img[y, x]) == "silver":
            img[y, x] = c("bark", 2 if step_of(img[y, x]) <= 1 else 3)
    vines(img, winter)
    return img


# ---------------------------------------------------------------- winter
MELT = "3231223312213232133121322312"   # the eave panes' melt, rows of glass left showing


def snow_repaired(a):
    out = a.copy()
    for x in range(2, 94):
        for y in range(yb(x) + 2, ye(x)):
            if ramp(a[y, x]) == "silver":
                continue
            r = (ye(x) - y)                   # rows behind the barge
            lip = (r % 8 == 1)               # each pane's front edge (just behind a bar)
            if r <= int(MELT[(x // 4) % len(MELT)]):
                continue                     # melted at the eave: glass shows
            if x < 48:
                out[y, x] = c("lawn", 4 if lip else 7)
            else:
                out[y, x] = c("lawn", 1 if lip else 2)
    for x in range(W):
        y = ye(x)
        out[y, x] = c("lawn", 7 if x < 48 else 2)
        if x not in (0, 1, 94, 95):
            out[yb(x) - 1, x] = c("lawn", 7 if x < 48 else 2)
        out[EAVE0 - 1, x] = c("lawn", 7 if x < 84 else 2)
    for y in range(yb(47), PEAK):              # the ridge's lit side snowed over
        out[y, 47] = c("lawn", 7)
    for (x, y, s) in ((47, 21, 7), (46, 23, 7), (47, 22, 7), (48, 22, 3), (46, 28, 7),
                      (47, 28, 7), (48, 28, 3), (47, -1, 7)):
        put(out, x, y, c("lawn", s))
    put(out, 47, 0, c("lawn", 7))
    # the ledge: snow on the coping, banked against the glass in runs (height per column)
    bank = "1122211101222211122111112221111" + "0" * 14 + "11222111122211111222211112221122111"
    for x in range(W):
        if 33 <= x <= 46:
            continue
        if a[BASE0, x]:
            out[BASE0, x] = c("lawn", 7 if x < 86 else 2)
            out[BASE0 + 1, x] = c("lawn", 4 if x < 86 else 1) if x % 9 else out[BASE0 + 1, x]
        h = int(bank[x]) if x < len(bank) else 1
        for y in range(BASE0 - h, BASE0):
            out[y, x] = c("lawn", 4 if x < 86 else 1) if y == BASE0 - h else c("lawn", 7 if x < 86 else 2)
    for x in range(30, 50):                    # the step's top
        for y in (STEP0, STEP0 + 1):
            if a[y, x] and (y == STEP0 or x % 4):
                out[y, x] = c("lawn", 7 if x < 47 else 2)
    return out


def snow_ruin(a):
    out = a.copy()
    for x in range(3, 93):                     # the floor: snow everywhere the earth is
        for y in range(BACK1 + 1, GROUND + 1):
            v = a[y, x]
            if ramp(v) == "post" and not (y >= BASE0 + 6 and not 33 <= x <= 46):
                s = 7
                if y <= BACK1 + 2:
                    s = 1                       # the back wall's shadow
                elif step_of(v) == 1:
                    s = 3 if y < BASE0 else 4
                out[y, x] = c("lawn", s)
    for x in range(W):                         # wall tops
        for y in (BASE0, BACK0):
            if ramp(a[y, x]) == "stone" and step_of(a[y, x]) >= 3:
                out[y, x] = c("lawn", 7 if x < 86 else 2)
        if ramp(a[BACK0 + 1, x]) == "stone" and x % 5:
            out[BACK0 + 1, x] = c("lawn", 4)
    for (x0, depth) in BREAKS:
        for i, ch in enumerate(depth):
            out[BASE0 + int(ch), x0 + i] = c("lawn", 7)
    for y in range(BACK0, BASE0):
        out[y, 0] = c("lawn", 7)
        out[y, 1] = c("lawn", 7)
        out[y, 94] = c("lawn", 2)
    # each horizontal or sloping bar's top: snow where the bar has open air above it
    for y in range(1, BASE0):
        for x in range(W):
            v = a[y, x]
            if ramp(v) != "silver" or step_of(v) < 1:
                continue
            up = a[y - 1, x]
            side = (x > 0 and ramp(a[y, x - 1]) == "silver") or (
                x < W - 1 and ramp(a[y, x + 1]) == "silver")
            vertical = ramp(a[y + 1, x]) == "silver" and ramp(up) == "silver"
            if side and not vertical and ramp(up) in (None, "leaf", "timber"):
                if x % 11 != 7:
                    out[y - 1, x] = c("lawn", 7 if x < 48 else 2)
    for y in range(yb(47) + 1, PEAK):
        out[y, 47] = c("lawn", 7)
    for x in range(30, 50):
        if a[STEP0, x]:
            out[STEP0, x] = c("lawn", 7 if x < 47 else 2)
    return out


# ---------------------------------------------------------------- write
seed_rep, seed_ruin = seed(f"{STEM}.png"), seed(f"{STEM}-ruin.png")
rep = repaired(seed_rep)
r_sum, r_win = ruin(seed_ruin, False), ruin(seed_ruin, True)
for name, im in ((".png", rep), ("-winter.png", snow_repaired(rep)),
                 ("-ruin.png", r_sum), ("-ruin-winter.png", snow_ruin(r_win))):
    px.write_indexed(im, os.path.join(HERE, STEM + name))

spec_path = os.path.join(HERE, STEM + "-spec.json")
raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/{STEM}-spec.json"], cwd=HERE,
                     check=True, capture_output=True).stdout
spec = json.loads(raw)
spec["comment"] = spec["comment"].replace("(note 137, F4a,", "(note 137, F4a seed, F4b shape pass,")
spec["fanWindow"] = {"cx": FX, "springRow": TRANS, "radius": FR, "crownRow": EAVE1 + 1,
                     "note": "a half wheel fanlight over the door, centred on it; the "
                             "gable's wheel window of the seed is gone"}
with open(spec_path, "w") as f:
    json.dump(spec, f, indent=2)

print("wrote", STEM, "summer, winter, ruin, ruin-winter and spec (F4b)")
