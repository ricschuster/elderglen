"""barn-seed: the base barn (note 137, F2ba), a timber byre in the base coop's family.

Writes objects/barn.png and objects/barn-winter.png (112 by 128). A long timber byre seen from
its eave side, in the cottage's and the base coop's materials (note 137 ruling 1, proposal 2):
a fieldstone plinth, limewashed wattle and daub between an oak frame (corner posts, a wall
plate, a mid rail and a brace in each bay), a big hipped thatch roof with rounded hips, a block
cut ridge with hazel liggers and the coop's verge lip along the eave. Over the doors a front
cross gable in the coop's form: a steep thatched gable, a carved bargeboard with a pendant, a
round vent in the limewash. The Brimmer carpenter's hand: the bargeboard, the round vent, a hat
peg with a hat by the doors. A pair of oak plank doors, ledged and braced, wide enough for a cow
and taller than a person, under the cross gable; a stone threshold. Left bay: two byre vent
slits. Right bay: a small shuttered window. Light from the upper left, as the cottage.
Winter sibling: snow as shape on the main roof and ridge, the cross gable's planes, the verge
tops, the plinth ledge and the sills; the roof keeps its colour.

Room for the later tiers in the same body: the big barn puts a loft door and a hoist beam in
the cross gable (the vent's place, x 48 to 63, rows 50 to 78); the deluxe adds a second door in
the right bay (the window's place, x 82 to 101) and a stone end wall in the left bay (x 4 to 37).

Footprint 7 by 4 tiles (src/core/animals.ts): the bottom 64 rows (64 to 127) are 112 wide, the
roof rises above them to row 8. Anchor bottom centre (56, 127). Door opening x 44 to 67, rows
82 to 123 (24 by 42, two leaves of 12; the door tile (3, 3) is x 48 to 63 of the bottom row,
inside the opening), threshold rows 124 to 127. Numbers for the game in objects/barn-spec.json.

The seed of the shape pass (F2bb). Run from art-source/:
    python3 objects/barn-seed.py
Structure pass only: masses, ramps, materials, silhouette. Once F2bb has run, set FROZEN = True:
the PNGs are then the source and this script refuses to write over them unless --force.
"""
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402

FROZEN = False
NAMES = ("barn",)
I = px.INDEX_OF

for _n in NAMES:
    for _s in (".png", "-winter.png"):
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")

W, H = 112, 128
rng = random.Random(1372)


def c(ramp, s):
    top = max(k for (r, k) in I if r == ramp)
    return I[(ramp, int(min(top, max(0, s))))]


def h2(x, y, salt=0):
    """A stable hash in [0, 1)."""
    n = (x * 374761393 + y * 668265263 + salt * 2246822519) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536


def noise(w, h, cell, salt):
    """Smooth value noise in [0, 1] (the coop's), used only for broad shading."""
    gw, gh = w // cell + 2, h // cell + 2
    g = np.array([[h2(i, j, salt) for i in range(gw)] for j in range(gh)])
    ys, xs = np.mgrid[0:h, 0:w] / cell
    x0, y0 = xs.astype(int), ys.astype(int)
    fx, fy = xs - x0, ys - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx
    b = g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx
    return a * (1 - fy) + b * fy


def flat(v):
    """Round to a step, no dither (structure pass)."""
    return int(round(v))


# ---------------------------------------------------------------- geometry
RIDGE_Y = 14                # the main roof's ridge line (top of the thatch plane)
EAVE = 79                   # the main eave lip's underside at the bays
LIP = 6                     # the lip's thickness (rows)
HIP = 22                    # how far the ridge ends sit in from the eave ends
WL, WR = 4, 107             # the front wall's columns
PLATE = 80                  # the wall plate (rows 80 and 81), the doors' lintel
MID = 100                   # the mid rail
FOOT = 123                  # the wall's foot row
PLINTH = 117                # the plinth's top row (the ledge)
DX0, DX1, DY0 = 44, 67, 82  # the door opening (two leaves)
GC, GHW = 56, 25            # the cross gable's centre column and half width (verge x 31 to 81)
G_EAVE, G_APEX = 82, 44     # the cross gable verge's underside at its ends and at the apex
G_DEPTH = 14                # how far the cross gable's planes run back to the main thatch
G_VERGE = 6
GL, GR = 36, 76             # the cross gable's wall columns (posts)
VENT = (GC, 64, 5)          # the round vent: centre and radius (the big tier's loft door spot)
PEG = (37, 90)              # the hat peg
WIN = (84, 90, 99, 101)     # the right bay's shuttered window opening x0, y0, x1, y1
SLITS = (14, 24)            # the left bay's vent slits (columns), rows 88 to 98


def hip_x(y):
    """The main roof's left outline column at row y (rounded hip); the right mirrors it."""
    t = min(1.0, max(0.0, (y - RIDGE_Y) / (EAVE - RIDGE_Y)))
    return HIP * (1 - t) ** 2.2 + 1.5 * t * (1 - t)   # rounded shoulders, as the cottage


def g_rake(x):
    """The cross gable verge's underside row at column x."""
    return G_EAVE - (G_EAVE - G_APEX) * (1 - abs(x + 0.5 - GC) / GHW)


main = np.zeros((H, W), bool)      # the main thatch (plane and lip)
mlip = np.zeros((H, W), bool)
for y in range(RIDGE_Y - 6, EAVE + 1):
    xl = hip_x(y)
    for x in range(W):
        if xl <= x + 0.5 <= W - xl:
            main[y, x] = True
            if y > EAVE - LIP:
                mlip[y, x] = True
# round the lip's ends and the ridge band's ends
for x in (0, W - 1):
    main[EAVE, x] = mlip[EAVE, x] = False
for y in range(RIDGE_Y - 6, RIDGE_Y):
    inset = HIP + 2 + (RIDGE_Y - y) // 2
    main[y, :inset] = False
    main[y, W - inset:] = False

groof = np.zeros((H, W), bool)     # the cross gable's thatch
gverge = np.zeros((H, W), bool)
gplane = np.zeros((H, W), bool)
for x in range(GC - GHW, GC + GHW + 1):
    yb = int(round(g_rake(x)))
    for y in range(max(0, yb - G_VERGE - G_DEPTH), yb + 1):
        groof[y, x] = True
        (gverge if y > yb - G_VERGE else gplane)[y, x] = True
for x in (GC - GHW, GC + GHW):
    yb = int(round(g_rake(x)))
    groof[yb, x] = gverge[yb, x] = False

gable = np.zeros((H, W), bool)
for x in range(GL, GR + 1):
    for y in range(int(round(g_rake(x))) + 1, PLATE):
        gable[y, x] = True
gable &= ~groof
wall = np.zeros((H, W), bool)
wall[PLATE + 2:FOOT + 1, WL:WR + 1] = True


class Canvas:
    """An adapter so mock_buildings' hat() can draw into the array."""

    def __init__(self, img):
        self.a = img

    def put(self, x, y, r, s):
        if 0 <= x < W and 0 <= y < H:
            self.a[y, x] = c(r, s)


def build():
    img = np.zeros((H, W), np.uint8)
    bulge = noise(W, H, 13, 3) - 0.5

    # ------------------------------------------------------------ the main roof: thatch plane
    for y in range(H):
        for x in range(W):
            if not main[y, x] or mlip[y, x]:
                continue
            t = (y - RIDGE_Y) / (EAVE - LIP - RIDGE_Y)     # 0 at the ridge, 1 at the lip
            v = 4.2 - 1.6 * max(0.0, t)                    # lit near the ridge, darker down
            xl = hip_x(y)
            if x + 0.5 < xl + 10:                          # the left hip faces the light
                v += 0.8
            if x + 0.5 > W - xl - 12:                      # the right hip turns away
                v -= 1.2
            img[y, x] = c("thatch", flat(v))
    # straw courses: hand listed streaks down the slope (shape pass places the real ones)
    for sx in range(5, W - 4, 7):
        for y in range(RIDGE_Y + 3, EAVE - LIP):
            if main[y, sx] and not mlip[y, sx] and (y + sx) % 11 < 7:
                img[y, sx] = c("thatch", px.STEP_OF[img[y, sx]] - 1)
    # the ridge: a block cut band with two hazel liggers and spar pegs, a scalloped skirt
    rx0, rx1 = HIP + 2, W - HIP - 3
    for y in range(RIDGE_Y - 6, RIDGE_Y + 3):
        for x in range(rx0 - 3, rx1 + 4):
            if not main[y, x]:
                continue
            s = 6 if y < RIDGE_Y - 2 else 5
            if x > rx1 - 6:
                s -= 1
            img[y, x] = c("thatch", s)
    for ly in (RIDGE_Y - 3, RIDGE_Y + 1):
        for x in range(rx0, rx1 + 1):
            if main[ly, x]:
                img[ly, x] = c("bark", 3 if x % 3 else 2)
        for x in range(rx0 + 2, rx1, 6):
            img[ly - 1, x] = c("bark", 4)
    for x in range(rx0 - 2, rx1 + 3):
        if (x - rx0) % 6 in (2, 3) and main[RIDGE_Y + 3, x]:
            img[RIDGE_Y + 3, x] = c("thatch", 2)
    # moss low on the shaded hip
    for mx, my, r in ((100, 64, 1.8), (14, 58, 1.4), (88, 40, 1.3)):
        for y in range(int(my - r), int(my + r) + 1):
            for x in range(int(mx - r * 1.6), int(mx + r * 1.6) + 1):
                if 0 <= x < W and main[y, x] and not mlip[y, x]:
                    e = ((x - mx) / (r * 1.6)) ** 2 + ((y - my) / r) ** 2
                    if e < 0.8:
                        img[y, x] = c("leaf", 3 if y < my and x < mx else 2)
    # the eave lip: a thick rounded edge of cut straw, lit on top (the coop's verge lip)
    for x in range(W):
        col = np.nonzero(mlip[:, x])[0]
        if not len(col):
            continue
        bottom = col.max()
        sh = -1 if x > W - 22 else (1 if x < 14 else 0)
        for d, s in ((0, 0), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6)):
            y = bottom - d
            if mlip[y, x]:
                img[y, x] = c("thatch", s + (sh if d > 0 else 0))
        if (x * 7) % 5 == 1:
            img[bottom - 2, x] = c("thatch", 2 + sh)  # butt ends

    # ------------------------------------------------------------ limewash: bays and gable
    for y in range(H):
        for x in range(W):
            if not (gable[y, x] or wall[y, x]):
                continue
            v = 5.0 + 1.6 * (bulge[y, max(0, x - 2)] - bulge[y, min(W - 1, x + 2)])
            v -= 0.8 * (x - WL) / (WR - WL)
            if x - WL < 2:
                v += 0.6
            img[y, x] = c("limewash", flat(v))
    # the eave's shadow on the bays, the cross gable verge's shadow on its gable
    for x in range(WL, WR + 1):
        for d, s in ((0, 1), (1, 1), (2, 2), (3, 3)):
            y = PLATE + 2 + d
            if s == 3 and px.STEP_OF[img[y, x]] < 4:
                continue
            img[y, x] = c("limewash", s)
    for x in range(GL, GR + 1):
        yb = int(round(g_rake(x)))
        for d, s in ((1, 1), (2, 1), (3, 1), (4, 2), (5, 3)):
            y = yb + d
            if gable[y, x]:
                img[y, x] = c("limewash", s)

    # ------------------------------------------------------------ the oak frame
    def oak_v(x0, x1, y0, y1):
        for y in range(y0, y1 + 1):
            img[y, x0] = c("siding", 5)
            for x in range(x0 + 1, x1):
                img[y, x] = c("siding", 3 if (y // 5 + x) % 4 else 2)
            img[y, x1] = c("siding", 1)

    def oak_h(x0, x1, y0, y1):
        for x in range(x0, x1 + 1):
            img[y0, x] = c("siding", 5)
            for y in range(y0 + 1, y1):
                img[y, x] = c("siding", 3)
            img[y1, x] = c("siding", 1)
            if y1 - y0 >= 2 and x % 9 == 4:
                img[y0 + 1, x] = c("siding", 2)

    def brace(x0, y0, n, d):
        """A diagonal oak brace from (x0, y0), n steps, d = +1 down right, -1 down left."""
        for k in range(n):
            x, y = x0 + d * k, y0 + k
            img[y, x] = c("siding", 3)
            img[y, x - d] = c("siding", 4 if d > 0 else 2)
            img[y + 1, x] = c("siding", 1)

    oak_h(WL + 1, GL - 1, MID, MID + 2)          # mid rails in the bays
    oak_h(GR + 1, WR - 1, MID, MID + 2)
    brace(WL + 3, PLATE + 3, 15, 1)              # braces from the corner posts
    brace(WR - 3, PLATE + 3, 15, -1)
    oak_v(WL - 1, WL + 2, PLATE, PLINTH - 2)     # corner posts
    oak_v(WR - 2, WR + 1, PLATE, PLINTH - 2)
    oak_v(GL - 1, GL + 2, PLATE - 4, PLINTH - 2)   # the cross gable's posts, the door jambs' frame
    oak_v(GR - 2, GR + 1, PLATE - 4, PLINTH - 2)
    oak_h(WL - 2, WR + 2, PLATE - 1, PLATE + 2)  # wall plate, ends proud
    oak_h(WL - 1, WR + 1, PLINTH - 2, PLINTH - 1)  # sole plate on the plinth
    for x in (WL + 1, GL, GL + 1, DX0 - 1, DX1 + 1, GR - 1, WR - 1):
        img[PLATE, x] = c("siding", 6)           # the carpenter's peg heads

    # ------------------------------------------------------------ the plinth
    stones = np.zeros((H, W), int)
    sid, y0 = 1, PLINTH
    while y0 <= FOOT:
        x = WL - 2 - rng.randint(0, 3)
        hgt = rng.choice((2, 3, 3))
        while x <= WR + 2:
            n = rng.randint(3, 7)
            for yy in range(y0, min(FOOT + 1, y0 + hgt)):
                for xx in range(max(WL - 2, x), min(WR + 2, x + n) + 1):
                    stones[yy, xx] = sid
            sid += 1
            x += n + 1
        y0 += hgt + 1
    for y in range(PLINTH, FOOT + 1):
        for x in range(WL - 2, WR + 3):
            sv = stones[y, x]
            if sv == 0:
                s_ = 1
            else:
                s_ = 3
                if stones[y - 1, x] != sv:
                    s_ = 4
                elif y < H - 1 and (stones[y + 1, x] != sv or stones[y, x + 1] != sv):
                    s_ = 2
                if x >= WR - 2 and s_ > 1:
                    s_ -= 1
            img[y, x] = c("stone", s_)
        img[y, WL - 2] = c("stone", 0)
        img[y, WR + 2] = c("stone", 0)
    img[PLINTH, WL - 2:WR + 3] = c("stone", 4)  # the ledge catches the light

    # ------------------------------------------------------------ the doors: two ledged leaves
    for y in range(DY0, FOOT + 1):
        img[y, DX0 - 2] = c("siding", 5)
        img[y, DX0 - 1] = c("siding", 2)
        img[y, DX1 + 1] = c("siding", 3)
        img[y, DX1 + 2] = c("siding", 1)
    mid = (DX0 + DX1 + 1) // 2                     # the meeting stiles at 55 | 56
    for y in range(DY0, FOOT + 1):
        for x in range(DX0, DX1 + 1):
            k = (x - DX0) % 4
            s = 3 if k in (1, 2) else 4 if k == 3 else 1
            if y < DY0 + 2:
                s -= 1                              # under the lintel
            if x == DX0:
                s = 0
            if x == mid - 1:
                s = 2
            if x == mid:
                s = 0
            if x >= mid:
                s = max(0, s - 1)                   # the right leaf a step darker
            img[y, x] = c("siding", s)
    for (lx0, lx1, d) in ((DX0 + 1, mid - 2, 1), (mid + 1, DX1 - 1, -1)):
        for ry in (DY0 + 6, MID, FOOT - 6):          # three ledges per leaf
            img[ry, lx0:lx1 + 1] = c("siding", 5)
            img[ry + 1, lx0:lx1 + 1] = c("siding", 3)
            img[ry + 2, lx0:lx1 + 1] = c("siding", 1)
        for (ya, yb) in ((DY0 + 9, MID - 1), (MID + 3, FOOT - 7)):   # braces, rising to the hinge side
            n = yb - ya
            for k in range(n):
                x = (lx0 if d > 0 else lx1) + d * int(k * (lx1 - lx0) / n)
                y = yb - k
                img[y, x] = c("siding", 4)
                img[y, x + d] = c("siding", 2)
    for hy in (DY0 + 7, FOOT - 5):                  # strap hinges on the outer edges
        for (x0, d) in ((DX0, 1), (DX1, -1)):
            for k in range(9):
                img[hy, x0 + d * k] = c("stone", 1)
                img[hy - 1, x0 + d * k] = c("stone", 3)
            img[hy, x0 + d * 9] = c("stone", 0)
    for y in (MID - 6, MID - 5):                    # a wooden latch bar across the meeting
        img[y, mid - 3:mid + 3] = c("siding", 6 if y == MID - 6 else 2)
    for y in range(FOOT + 1, H):                    # the stone threshold, flush for the cows
        for x in range(DX0 - 2, DX1 + 3):
            s = 4 if y == FOOT + 1 else 3 if y < H - 1 else 1
            if (x - DX0) % 6 == 5 and y > FOOT + 1:
                s = 2
            if x >= DX1 + 1:
                s -= 1
            img[y, x] = c("stone", s)

    # ------------------------------------------------------------ the hat peg and hat
    pxx, pyy = PEG
    mb.hat(Canvas(img), pxx + 2, pyy + 6, 7, ("cloth", 2), ("cloth", 3), "round", ("linen", 3))
    img[pyy, pxx:pxx + 3] = c("siding", 1)
    img[pyy - 1, pxx:pxx + 2] = c("siding", 4)

    # ------------------------------------------------------------ the left bay's vent slits
    for sx in SLITS:
        for y in range(88, 99):
            img[y, sx - 1] = c("siding", 4)
            img[y, sx] = c("void", 0)
            img[y, sx + 1] = c("void", 0)
            img[y, sx + 2] = c("siding", 2)
        img[87, sx - 1:sx + 3] = c("siding", 5)
        img[99, sx - 1:sx + 3] = c("siding", 4)

    # ------------------------------------------------------------ the right bay's window
    x0, y0, x1, y1 = WIN
    for y in range(y0 - 1, y1 + 2):
        for x in range(x0 - 1, x1 + 2):
            edge = x in (x0 - 1, x1 + 1) or y in (y0 - 1, y1 + 1)
            img[y, x] = c("siding", 5 if (x == x0 - 1 or y == y0 - 1) else 1) if edge else c("void", 0)
    for y in range(y0, y1 + 1):                     # two shutter leaves folded open, one bar
        img[y, (x0 + x1) // 2] = c("siding", 3)
    img[(y0 + y1) // 2, x0:x1 + 1] = c("siding", 3)
    for y in range(y0, y1 + 1):
        for x in range(x0 - 5, x0 - 1):
            img[y, x] = c("siding", 4 if x == x0 - 5 else 3 if (x - x0) % 2 else 2)
        for x in range(x1 + 2, x1 + 6):
            img[y, x] = c("siding", 3 if x == x1 + 2 else 2 if (x - x1) % 2 else 1)
    img[y1 + 2, x0 - 1:x1 + 2] = c("siding", 4)     # the sill

    # ------------------------------------------------------------ the cross gable: planes
    for y in range(H):
        for x in range(W):
            if not gplane[y, x]:
                continue
            v = 4.4 if x < GC else 2.8
            if abs(x + 0.5 - GC) / GHW > 0.8:
                v -= 1.0
            img[y, x] = c("thatch", flat(v))
    # where the planes meet the main thatch: a dark valley line along their top
    for x in range(GC - GHW, GC + GHW + 1):
        col = np.nonzero(groof[:, x])[0]
        if len(col):
            img[col.min(), x] = c("thatch", 1)
    # the gable's ridge: a short block cut band running back from the apex
    gr_top = int(round(g_rake(GC))) - G_VERGE - G_DEPTH
    gr_bot = int(round(g_rake(GC))) - G_VERGE
    for y in range(gr_top, gr_bot + 1):
        for x in range(GC - 4, GC + 4):
            if groof[y, x]:
                img[y, x] = c("thatch", 6 if x < GC else 5)
        img[y, GC - 2] = c("bark", 3 if y % 3 else 2)
        img[y, GC + 1] = c("bark", 2 if y % 3 else 1)
    # the verge lip
    for x in range(GC - GHW, GC + GHW + 1):
        col = np.nonzero(gverge[:, x])[0]
        if not len(col):
            continue
        bottom = col.max()
        sh = -1 if x >= GC + 8 else 0
        for d, s in ((0, 0), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6)):
            y = bottom - d
            if gverge[y, x]:
                img[y, x] = c("thatch", s + (sh if d > 0 else 0))
    # the carved bargeboard with drops, and the pendant at the apex
    for x in range(GL - 1, GR + 2):
        yb = int(round(g_rake(x)))
        for t, s in ((1, 4), (2, 2)):
            img[yb + t, x] = c("siding", s if x < GC else s - 1)
        if x % 4 == 0:
            img[yb + 3, x] = c("siding", 2 if x < GC else 1)
    ay = int(round(g_rake(GC)))
    for y in range(ay + 1, ay + 9):
        img[y, GC - 1] = c("siding", 4)
        img[y, GC] = c("siding", 2)
    img[ay + 9, GC - 1:GC + 1] = c("siding", 1)
    img[ay + 6, GC - 2] = c("siding", 3)
    img[ay + 6, GC + 1] = c("siding", 1)
    # the tie beam across the gable foot (the lintel over the doors, proud of the plate)
    oak_h(GL - 1, GR + 1, PLATE - 3, PLATE + 1)

    # ------------------------------------------------------------ the round vent
    vx, vy, vr = VENT
    for y in range(vy - vr - 1, vy + vr + 2):
        for x in range(vx - vr - 1, vx + vr + 2):
            d = np.hypot(x - vx, y - vy)
            if d <= vr - 1.2:
                img[y, x] = c("void", 0)
            elif d <= vr + 0.5:
                img[y, x] = c("siding", 4 if (x - vx) + (y - vy) < 0 else 2)
    for y in range(vy - vr + 1, vy + vr):           # louvre bars across
        if (y - vy) % 2 == 0:
            img[y, vx - vr + 1:vx + vr] = c("siding", 3)

    # ------------------------------------------------------------ outline
    op = img > 0
    pad = np.pad(op, 1)
    edge = op & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    for y, x in zip(*np.nonzero(edge)):
        img[y, x] = c(px.RAMP_OF[img[y, x]], 0)
    for x in range(W):                               # dark line under each lip
        for m in (mlip, gverge):
            col = np.nonzero(m[:, x])[0]
            if len(col) and (m is gverge or not (GC - GHW <= x <= GC + GHW)):
                img[col.max(), x] = c("thatch", 0)
    return img


def snow(a):
    """Snow as shape: a blanket on the main roof above a band of eave thatch (lawn 7 lit, 5 on
    the right hip), a lip on the eave and verge tops, the cross gable's planes covered, caps on
    the ridge, the plinth ledge, the sills and the vent slits' heads. Lawn is white in
    home-winter. The thatch's own colour is untouched where it shows."""
    out = a.copy()
    step = lambda x, y: px.STEP_OF[a[y, x]] if a[y, x] else 0
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < H and 0 <= x < W and a[y, x] else None
    for y in range(H):
        for x in range(W):
            if step(x, y) == 0 or ramp(x, y) not in ("thatch", "leaf", "bark"):
                continue
            if main[y, x] and not mlip[y, x] and not groof[y, x]:
                band = EAVE - LIP - 6 - (2 if (x // 5) % 3 == 0 else 0)
                if y > band:
                    continue
                xl = hip_x(y)
                v = 5 if x + 0.5 > W - xl - 12 else 7
                if x + 0.5 < xl + 1.5 or x + 0.5 > W - xl - 1.5:
                    continue                          # the hip edge keeps a thatch rim
                out[y, x] = c("lawn", v)
            elif gplane[y, x]:
                dist = abs(x + 0.5 - GC) / GHW
                if dist > 0.88:
                    continue
                out[y, x] = c("lawn", 7 if x < GC else 5)
    for m, x0, x1 in ((mlip, 0, W - 1), (gverge, GC - GHW, GC + GHW)):
        for x in range(x0, x1 + 1):
            col = np.nonzero(m[:, x])[0]
            if not len(col) or (m is mlip and GC - GHW <= x <= GC + GHW):
                continue
            t = col.min()
            for d in range(2 + (1 if x % 5 == 2 else 0)):
                if m[t + d, x] and step(x, t + d) > 0:
                    out[t + d, x] = c("lawn", 7 if d == 0 else 5)
    # shade lines so the masses read under snow: the ridge's skirt, the cross gable's valley
    for x in range(W):
        if main[RIDGE_Y + 3, x] and px.RAMP_OF[out[RIDGE_Y + 3, x]] == "lawn":
            out[RIDGE_Y + 3, x] = c("lawn", 5)
        col = np.nonzero(groof[:, x])[0]
        if len(col):
            out[col.min(), x] = c("lawn", 4)
            if col.min() + 1 < H and px.RAMP_OF[out[col.min() + 1, x]] == "lawn" and x >= GC:
                out[col.min() + 1, x] = c("lawn", 5)
    # caps: the plinth ledge, the window sill, the slit heads, the tie beam
    for y in range(1, H):
        for x in range(W):
            r = ramp(x, y)
            if r is None or ramp(x, y - 1) == r:
                continue
            capped = (r == "stone" and y == PLINTH and not DX0 - 2 <= x <= DX1 + 2) \
                or (r == "siding" and y in (WIN[3] + 2, 87))
            if capped:
                out[y, x] = c("lawn", 7)
    return out


a = build()
px.write_indexed(a, os.path.join(HERE, "barn.png"))
px.write_indexed(snow(a), os.path.join(HERE, "barn-winter.png"))
print("wrote barn and barn-winter", a.shape)
