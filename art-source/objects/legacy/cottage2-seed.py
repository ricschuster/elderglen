# Cottage 2 seed (note 125 step 6, K9, package C1): the structure pass of the bigger tier 0
# cottage, a thatched cob cottage with a roof storey. About 10 tiles wide at the ground and
# 7 deep, taller than the first cottage: the ground floor walls, then a roof storey lit by
# two eyebrow dormers (the cob wall rises into the thatch and the eave sweeps up over each
# upper window), a big rounded hip thatch roof and a fieldstone chimney on the right of the
# ridge. Same materials, ramps and methods as objects/legacy/cottage-seed.py (the first
# cottage, 118 by 70), whose code this follows.
#
# Writes objects/cottage.png (160 by 145, anchor bottom centre (80, 144); the wall's foot on
# row 140, the doorstep's front to row 144), its winter sibling objects/cottage-winter.png
# (snow on the thatch as snow-caps-winter-seed.py does it for the first cottage: a blanket on
# the upper roof, a broken lip at the eaves, a cap on the chimney, the rose bare), and the
# thatch placements in stamps/cottage2-thatch.list (the stamps straw-a, straw-b and
# thatch-butt are the first cottage's, read, not rewritten). The picture's numbers for the
# game (door, panes, smoke, solid part, the tier overlay spots) are in
# objects/cottage2-spec.json, written by hand from the constants below.
# Run once from the repo root: python3 art-source/objects/legacy/cottage2-seed.py --force
# It refuses to write over objects/cottage.png (the PNG is the source once the shape pass
# edits it) unless --force; with --out <path> it writes a trial (and <path>-winter.png).
#
# The tier overlays (note 125 "Step 6 rulings") sit on clean areas this seed leaves free:
# a second chimney on the left of the ridge (x 46 to 56), a window box under the right
# ground window, the dormer glow on the upper windows' panes, a cellar hatch at the wall foot
# left of the door, a stone plinth along the wall foot. Light from the upper left. Structure
# pass only: silhouette, mass shading, courses, eaves, ridge, openings; no single straws.
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.dirname(HERE)
A = os.path.dirname(OBJ)
STAMPS = os.path.join(A, "stamps")
sys.path.insert(0, os.path.join(A, "tools"))
import px  # noqa: E402

I = px.INDEX_OF
FORCE = "--force" in sys.argv
TRIAL = "--out" in sys.argv
OUT = sys.argv[sys.argv.index("--out") + 1] if TRIAL else os.path.join(OBJ, "cottage.png")
W, H = 160, 145
rng = random.Random(1256)


def c(ramp, s):
    top = max(k for (r, k) in I if r == ramp)
    return I[(ramp, int(min(top, max(0, s))))]


def h2(x, y, salt=0):
    """A stable hash in [0, 1)."""
    n = (x * 374761393 + y * 668265263 + salt * 2246822519) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536


def noise(w, h, cell, salt):
    """Smooth value noise in [0, 1], cell px per lattice step."""
    gw, gh = w // cell + 2, h // cell + 2
    g = np.array([[h2(i, j, salt) for i in range(gw)] for j in range(gh)])
    ys, xs = np.mgrid[0:h, 0:w] / cell
    x0, y0 = xs.astype(int), ys.astype(int)
    fx, fy = xs - x0, ys - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx
    b = g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx
    return a * (1 - fy) + b * fy


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32


def q(v, x, y):
    """Quantise a continuous step with a 4 by 4 ordered dither (soft, not speckled)."""
    f = np.floor(v)
    return int(f + (1 if v - f > BAYER[y % 4, x % 4] else 0))


def qs(v, x, y):
    """Like q, but dithers only near the middle of a step (flat walls, less checker)."""
    f = np.floor(v)
    r = v - f
    if r < 0.3:
        return int(f)
    if r > 0.7:
        return int(f) + 1
    return q(v, x, y)


# ---------------------------------------------------------------- geometry
RIDGE_TOP, EAVE = 14, 92          # ridge's top row; the eave's underside row away from the brows
ROOF_L, ROOF_R = 1, 158           # eave corners' outer columns
HIP_IN = 34                       # how far the rounded hips come in at the top
DOOR_C = 80                       # door centre column, the wall's middle
BROWS = ((40, 22, 19), (120, 22, 19))  # eyebrow dormers: centre column, half width, lift
WALL_TOP, WALL_TOP_L, WALL_FOOT_L = 70, 7, 4   # cob batter: thicker at the foot
WALL_TOP_R, WALL_FOOT_R = 152, 155
FOOT = 140                        # the wall's foot row
UPPER = ((33, 80, 47, 89), (113, 80, 127, 89))      # roof storey windows under the brows
GROUND = ((33, 113, 47, 122), (113, 113, 127, 122))  # ground floor windows
DX0, DX1, DY0 = DOOR_C - 9, DOOR_C + 9, 114          # the door opening
CX0, CX1, CY0, CY1 = 100, 112, 0, 30                 # the chimney
SECOND_CHIMNEY = (46, 2, 56, 30)  # kept clean for tier 1's chimney (x0, y0, x1, y1)


def brow_lift(x):
    up = 0.0
    for bc, hw, lift in BROWS:
        t = (x - (bc - hw)) / (2 * hw)
        if 0 < t < 1:
            up += lift * (0.5 - 0.5 * np.cos(2 * np.pi * t)) ** 0.8
    return up


def eave_y(x):
    """The eave's underside row at column x: flat, swept up over each upper window."""
    return EAVE - brow_lift(x)


def roof_side(y):
    """(left, right) edge of the roof at row y: rounded hips, a circle quadrant."""
    t = min(1.0, max(0.0, (y - RIDGE_TOP) / (EAVE - 3 - RIDGE_TOP)))
    inset = HIP_IN * (1 - np.sqrt(max(0.0, 1 - (1 - t) ** 2.2)))
    return ROOF_L + inset, ROOF_R - inset


roof = np.zeros((H, W), bool)
for y in range(RIDGE_TOP, EAVE + 1):
    lo, hi = roof_side(y)
    for x in range(int(np.ceil(lo)), int(np.floor(hi)) + 1):
        if y <= eave_y(x):
            roof[y, x] = True
for (cx, sx) in ((ROOF_L + 3, -1), (ROOF_R - 3, 1)):   # round the eave's bottom corners
    for y in range(EAVE - 3, EAVE + 1):
        for x in range(W):
            if (x - cx) * sx > 0 and (x - cx) ** 2 + (y - (EAVE - 3)) ** 2 > 3.4 ** 2:
                roof[y, x] = False


def wall_side(y):
    t = (y - WALL_TOP) / (FOOT - WALL_TOP)
    b = t ** 1.6
    return WALL_TOP_L + (WALL_FOOT_L - WALL_TOP_L) * b, WALL_TOP_R + (WALL_FOOT_R - WALL_TOP_R) * b


wall = np.zeros((H, W), bool)
for y in range(WALL_TOP, FOOT + 1):
    lo, hi = wall_side(y)
    wall[y, int(round(lo)):int(round(hi)) + 1] = True
wall[FOOT, int(round(wall_side(FOOT)[0]))] = False
wall[FOOT, int(round(wall_side(FOOT)[1]))] = False
wall &= ~roof


def build(winter):
    img = np.zeros((H, W), np.uint8)
    places = []

    # ------------------------------------------------------------ the cob wall
    bulge = noise(W, H, 16, 3) - 0.5
    mott = noise(W, H, 5, 4) - 0.5
    foot_h = 4 + 3 * noise(W, 1, 7, 5)[0]
    for y in range(WALL_TOP, FOOT + 1):
        lo, hi = wall_side(y)
        for x in range(W):
            if not wall[y, x]:
                continue
            u = (x - lo) / (hi - lo)
            v = 5.0 + 3.0 * (bulge[y, x - 2] - bulge[y, min(W - 1, x + 2)]) + 0.35 * mott[y, x]
            dl, dr = x - lo, hi - x
            if dl < 3:
                v += 0.9 - 0.25 * dl
            if dr < 5:
                v -= 1.6 * (1 - dr / 5)
            v -= 0.6 * u
            img[y, x] = c("limewash", qs(v, x, y))
            fh = foot_h[x] + (1.5 if h2(x // 3, 9, 6) > 0.7 else 0)
            dy = FOOT - y
            if dy < fh - 1.2:
                dv = 3.0 + 0.6 * mott[y, x] - (0.9 if dy < 1 else 0) - 0.8 * u - (1 if dr < 3 else 0)
                img[y, x] = c("dirt", qs(dv, x, y))
            elif dy < fh + 0.6 and (x + y) % 2 == 0:
                img[y, x] = c("dirt", 4 if u < 0.7 else 3)

    # the eave's shadow on the wall (before the openings, so the windows stay crisp)
    for x in range(W):
        col = np.nonzero(roof[:, x])[0]
        if not len(col):
            continue
        b = col.max()
        depth = 4 + (1 if x > DOOR_C else 0)
        for d in range(1, depth + 2):
            y = b + d
            if y >= H or not wall[y, x]:
                continue
            if px.RAMP_OF[img[y, x]] != "limewash":
                continue
            if d <= 2:
                img[y, x] = c("limewash", 1)
            elif d <= depth:
                img[y, x] = c("limewash", 2)
            elif (x + y) % 2 == 0:
                img[y, x] = c("limewash", 3)

    # ------------------------------------------------------------ openings
    def reveal(x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                img[y, x] = c("limewash", 2)
        img[y0, x0:x1 + 1] = c("limewash", 0)
        img[y0:y1 + 1, x0] = c("limewash", 0)
        img[y0:y1 + 1, x1] = c("limewash", 0)
        img[y0 + 1:y0 + 3, x0 + 1:x1] = c("limewash", 1)
        img[y0 + 1:y1 + 1, x0 + 1] = c("limewash", 1)
        img[y0 + 1:y1 + 1, x0 + 2] = c("limewash", 2)
        img[y0 + 3:y1 + 1, x1 - 1] = c("limewash", 4)
        return x0 + 3, y0 + 3, x1 - 2, y1

    def window(x0, y0, x1, y1):
        """A deep set window; its lit panes (8 by 4) start at (x0 + 4, y0 + 4)."""
        ix0, iy0, ix1, iy1 = reveal(x0, y0, x1, y1)
        for y in range(iy0, iy1):
            for x in range(ix0, ix1 + 1):
                img[y, x] = c("siding", 2)
        mx, my = (ix0 + ix1) // 2, (iy0 + iy1 - 1) // 2
        for y in range(iy0 + 1, iy1 - 1):
            for x in range(ix0 + 1, ix1):
                if x == mx or y == my:
                    continue
                img[y, x] = c("glass", 0 if y < iy0 + 2 else 1)
        for gx, gy in ((ix0 + 1, iy0 + 2), (mx + 1, iy0 + 2), (ix0 + 2, my + 1), (mx + 2, my + 1)):
            img[gy, gx] = c("glass", 3)
            img[gy + 1, gx + 1] = c("glass", 2)
        img[iy0, ix0:ix1 + 1] = c("siding", 1)
        img[iy0:iy1, ix0] = c("siding", 1)
        img[iy1 - 1, ix0:ix1 + 1] = c("siding", 3)
        img[y1 + 1, x0 - 1:x1 + 2] = c("limewash", 6)
        img[y1 + 1, x1 + 1] = c("limewash", 4)
        img[y1 + 2, x0:x1 + 2] = c("limewash", 2)
        img[y1 + 3, x0 + 1:x1 + 2:2] = c("limewash", 3)

    for wdw in UPPER + GROUND:
        window(*wdw)

    # the door: oak lintel, deep reveal, plank door, strap hinges ending in a leaf, ring pull
    img[DY0 - 3:DY0, DX0 - 3:DX1 + 4] = c("siding", 3)
    img[DY0 - 3, DX0 - 3:DX1 + 4] = c("siding", 5)
    img[DY0 - 1, DX0 - 3:DX1 + 4] = c("siding", 1)
    img[DY0 - 3:DY0, DX0 - 4] = c("siding", 0)
    img[DY0 - 3:DY0, DX1 + 4] = c("siding", 0)
    for x in range(DX0 - 2, DX1 + 4, 7):
        img[DY0 - 2, x] = c("siding", 2)
    ix0, iy0, ix1, iy1 = reveal(DX0, DY0, DX1, FOOT)
    for y in range(iy0, FOOT + 1):
        for x in range(ix0, ix1 + 1):
            k = (x - ix0) % 4
            s = 3 if k in (1, 2) else 4 if k == 3 else 1
            if k == 1 and y % 7 == 3:
                s = 2
            if y < iy0 + 2:
                s -= 1
            if x == ix1:
                s = min(s, 2)
            img[y, x] = c("siding", s)
    for hy in (iy0 + 4, FOOT - 6):
        img[hy, ix0:ix0 + 8] = c("stone", 1)
        img[hy - 1, ix0:ix0 + 7] = c("stone", 3)
        img[hy - 1, ix0 + 8] = c("stone", 1)
        img[hy, ix0 + 8] = c("stone", 3)
        img[hy + 1, ix0 + 8] = c("stone", 1)
        img[hy, ix0 + 9] = c("stone", 0)
        img[hy - 1:hy + 1, ix0 + 1] = c("stone", 4)
        img[hy - 1:hy + 1, ix0 + 5] = c("stone", 4)
    rx, ry = ix1 - 3, (iy0 + FOOT) // 2 + 1
    for dx, dy, s in ((0, -1, 2), (-1, 0, 1), (1, 0, 1), (0, 1, 1), (-1, -1, 0), (1, -1, 0), (0, 0, 3)):
        img[ry + dy, rx + dx] = c("stone", s)
    img[ry, rx] = c("siding", 1)
    img[ry - 2, rx] = c("stone", 4)

    # ------------------------------------------------------------ the roof: thatch
    roof_n = noise(W, H, 11, 11) - 0.5
    for y in range(H):
        for x in range(W):
            if not roof[y, x]:
                continue
            lo, hi = roof_side(y)
            u = (x - (lo + hi) / 2) / ((hi - lo) / 2)
            v = 4.1 - 0.9 * u
            if abs(u) > 0.8:
                v -= 2.2 * (abs(u) - 0.8) / 0.2 * (0.5 if u < 0 else 1)
            top = (y - RIDGE_TOP) / (EAVE - RIDGE_TOP)
            v += 0.5 * (1 - top)
            v += 0.7 * roof_n[y, x]
            # the brows' humps: the thatch faces the light on a brow's left flank
            up = eave_y(x) - y
            if 0 <= up < 16:
                slope = eave_y(x + 1) - eave_y(x - 1)
                v += -0.35 * slope * (1 - up / 16)
            img[y, x] = c("thatch", q(v, x, y))

    # courses: every 7 rows up from the eave lip, bending over the brows and fading upward
    for k in range(1, 11):
        cn = noise(W, 1, 11, 20 + k)[0]
        for x in range(W):
            lift = brow_lift(x) * max(0.0, 1 - 0.19 * k)
            cy = int(round(EAVE - 5 - 7 * k - lift + 1.2 * (cn[x] - 0.5)))
            if cy < RIDGE_TOP + 9 or not roof[cy, x] or h2(x, k, 21) < 0.12:
                continue
            img[cy, x] = c("thatch", px.STEP_OF[img[cy, x]] - 1)
            if roof[cy + 1, x] and h2(x, k, 22) < 0.3:
                img[cy + 1, x] = c("thatch", px.STEP_OF[img[cy + 1, x]] - 1)
            for d in (2, 3):
                if roof[cy - d, x]:
                    img[cy - d, x] = c("thatch", px.STEP_OF[img[cy - d, x]] + (1 if d == 3 or x % 2 else 0))

    # straw stamps fanning out on the hips (the first cottage's stamps)
    straw_a = px.read_indexed(os.path.join(STAMPS, "straw-a.png"))
    straw_b = px.read_indexed(os.path.join(STAMPS, "straw-b.png"))
    straw_c = straw_b[:, ::-1].copy()
    sx0, sy0, sx1, sy1 = SECOND_CHIMNEY
    for y in range(RIDGE_TOP + 9, EAVE - 6, 3):
        for x in range(0, W, 3):
            jx, jy = x + int(3 * h2(x, y, 31)), y + int(3 * h2(x, y, 32))
            if not (0 <= jy < H - 5 and 0 <= jx < W) or not roof[jy, jx] or h2(x, y, 33) < 0.6:
                continue
            lo, hi = roof_side(jy)
            u = (jx - (lo + hi) / 2) / ((hi - lo) / 2)
            name, st = ("straw-a", straw_a) if abs(u) < 0.45 else \
                (("straw-b", straw_b) if u > 0 else ("straw-c", straw_c))
            base = px.STEP_OF[img[min(H - 1, jy + 2), jx]]
            shift = base - 4 + (1 if h2(x, y, 34) > 0.7 else 0)
            px.paste(img, px.shifted_set(st, shift), jx, jy, np.where(roof, img, 0))
            places.append(f"{name}.png {jx} {jy} {shift}")

    # moss: soft clumps low on the shaded right side and at the hips (none on the spots)
    for mx, my, r in ((142, 72, 2.6), (18, 76, 1.8), (150, 54, 2.0), (132, 40, 1.6), (64, 82, 1.5)):
        for y in range(int(my - r), int(my + r) + 1):
            for x in range(int(mx - r * 1.6), int(mx + r * 1.6) + 1):
                if roof[y, x]:
                    e = ((x - mx) / (r * 1.6)) ** 2 + ((y - my) / r) ** 2
                    if e < 1 and (e < 0.55 or h2(x, y, 41) > 0.5):
                        img[y, x] = c("leaf", 3 if y < my - r / 3 and x < mx else 2)

    # the eave lip: a thick rounded edge of cut straw ends, butt ends on its face
    butt = px.read_indexed(os.path.join(STAMPS, "thatch-butt.png"))
    for x in range(W):
        col = np.nonzero(roof[:, x])[0]
        if not len(col):
            continue
        bottom = col.max()
        lo, hi = roof_side(bottom - 2)
        u = (x - (lo + hi) / 2) / ((hi - lo) / 2)
        sh = -1 if u > 0.6 else 0
        for d, s in ((0, 0), (1, 2), (2, 3), (3, 4 + (x % 2)), (4, 5), (5, 6), (6, 5)):
            y = bottom - d
            if roof[y, x]:
                img[y, x] = c("thatch", s + (sh if d > 0 else 0))
        if h2(x, 0, 51) < 0.55 and roof[bottom - 4, x]:
            px.paste(img, px.shifted_set(butt, sh), x, bottom - 4)
            places.append(f"thatch-butt.png {x} {bottom - 4} {sh}")

    # the ridge: newer straw, a scalloped lower edge, hazel liggers held by spar pegs
    RL, RR = int(np.ceil(roof_side(RIDGE_TOP)[0])) + 1, int(np.floor(roof_side(RIDGE_TOP)[1])) - 1
    for x in range(RL, RR + 1):
        t = min(x - RL, RR - x)
        top = RIDGE_TOP - 1 + (2 if t < 2 else 1 if t < 4 else 0)
        k = (x - RL) % 8
        scal = int(round(2.2 * np.sin(np.pi * k / 8)))
        bot = RIDGE_TOP + 7 + scal - (2 if t < 3 else 0)
        for y in range(top, bot + 1):
            s = 6 - (1 if x > DOOR_C else 0) - (1 if y >= bot - 1 else 0) - (2 if y == bot else 0)
            if y == top:
                s = 0
            img[y, x] = c("thatch", s)
        img[RIDGE_TOP + 1, x] = c("thatch", 7 if x < DOOR_C - 10 else 6)
        for ly in (RIDGE_TOP + 2, RIDGE_TOP + 5):
            img[ly, x] = c("bark", 3 if x % 3 else 2)
        if k == 4:
            img[RIDGE_TOP + 3:RIDGE_TOP + 5, x] = c("bark", 4)
        if roof[bot + 1, x]:
            img[bot + 1, x] = c("thatch", 2)

    # the chimney: fieldstone on the front slope by the ridge, a cap slab, a dark flue
    stones = np.zeros((CY1 + 3, CX1 + 2), int)
    sid, y0 = 1, CY0 + 3
    while y0 <= CY1:
        x = CX0 + 1 - rng.randint(0, 2)
        hgt = rng.choice((2, 3, 3, 4))
        while x <= CX1:
            n = rng.randint(2, 5)
            hh = max(2, hgt + rng.choice((-1, 0, 0, 1)))
            for yy_ in range(y0, min(CY1 + 1, y0 + hh)):
                for xx_ in range(max(CX0, x), min(CX1, x + n) + 1):
                    stones[yy_, xx_] = sid
            for yy_, xx_ in ((y0, x), (y0, x + n), (y0 + hh - 1, x), (y0 + hh - 1, x + n)):
                if CX0 <= xx_ <= CX1 and yy_ <= CY1 and stones[yy_, xx_] == sid and n > 2:
                    stones[yy_, xx_] = 0
            sid += 1
            x += n + 1
        y0 += hgt + 1
    for y in range(CY0 + 2, CY1 + 1):
        for x in range(CX0, CX1 + 1):
            sv = stones[y, x]
            if sv == 0:
                s_ = 1
            else:
                s_ = 3
                if stones[y - 1, x] != sv:
                    s_ = 4
                elif stones[y + 1, x] != sv or (x < CX1 and stones[y, x + 1] != sv):
                    s_ = 2
                if x >= CX1 - 2:
                    s_ -= 1
                if x <= CX0 + 1 and s_ < 4:
                    s_ += 1
            img[y, x] = c("stone", s_)
        img[y, CX0] = c("stone", 0)
        img[y, CX1] = c("stone", 0)
    img[CY0:CY0 + 2, CX0 - 1:CX1 + 2] = c("stone", 3)
    img[CY0, CX0 - 1:CX1 + 2] = c("stone", 0)
    img[CY0 + 1, CX0:CX1 + 1] = c("stone", 4)
    img[CY0 + 2, CX0 - 1:CX1 + 2] = c("stone", 1)
    img[CY0:CY0 + 3, CX0 - 1] = c("stone", 0)
    img[CY0:CY0 + 3, CX1 + 1] = c("stone", 0)
    img[CY0, CX0 + 3:CX0 + 10] = c("stone", 0)
    for y in range(CY0 + 4, CY1 + 1):
        for x in range(CX1 + 1, CX1 + 6):
            if roof[y, x] and px.RAMP_OF[img[y, x]] == "thatch" and x - CX1 < 2 + (y - CY0) // 4:
                img[y, x] = c("thatch", min(px.STEP_OF[img[y, x]], 4) - 2)
    for x in range(CX0 - 2, CX1 + 3):
        t = min(x - (CX0 - 2), CX1 + 2 - x)
        y = CY1 - (1 if t >= 2 else 0)
        img[y, x] = c("thatch", 6 if x < CX1 - 2 else 4)
        img[y + 1, x] = c("thatch", 4 if x < CX1 - 2 else 3)
        img[y + 2, x] = c("thatch", 1)

    # ------------------------------------------------------------ the climbing rose
    # Between the door and the right window, up to the right brow; bare in winter.
    stem = [(101, 139), (101, 134), (100, 129), (101, 124), (103, 119), (104, 114), (102, 110),
            (104, 106), (106, 103), (100, 108), (98, 105)]
    for x, y in stem:
        img[y, x] = c("bark", 2)
        img[y - 1, x] = c("bark", 3)
    if not winter:
        for cx, cy, r in ((101, 132, 2.3), (99, 126, 2.6), (104, 123, 2.4), (102, 117, 2.6),
                          (105, 111, 2.4), (99, 109, 2.2), (103, 105, 2.0), (100, 137, 1.8)):
            for y in range(int(cy - r), int(cy + r) + 1):
                for x in range(int(cx - r), int(cx + r) + 1):
                    e = ((x - cx) / r) ** 2 + ((y - cy) / (r * 0.85)) ** 2
                    if e < 1 and (e < 0.6 or h2(x, y, 61) > 0.4):
                        lit = (x - cx) + (y - cy) < -0.5
                        img[y, x] = c("leaf", 4 if lit else (3 if e < 0.5 else 2))
        for fx, fy in ((99, 125), (103, 116), (98, 109), (105, 122), (101, 131), (104, 106)):
            img[fy, fx] = c("cloth", 4)
            img[fy, fx + 1] = c("cloth", 3)
            img[fy + 1, fx] = c("cloth", 2)
            img[fy - 1, fx] = c("cloth", 5)
    else:
        for x, y in ((100, 126), (99, 125), (105, 116), (106, 115), (97, 108)):
            img[y, x] = c("bark", 3)
        for x, y in ((99, 124), (106, 114)):
            img[y, x] = c("cloth", 2)

    # ------------------------------------------------------------ doorstep and outline
    SX0, SX1 = DX0 - 2, DX1 + 2
    for y in range(FOOT, FOOT + 5):
        for x in range(SX0, SX1 + 1):
            s = 4 if y <= FOOT + 1 else 2
            if y == FOOT + 2:
                s = 3
            if x >= SX1 - 1:
                s -= 1
            img[y, x] = c("stone", s)
    img[FOOT + 4, SX0:SX1 + 1] = c("stone", 0)
    img[FOOT:FOOT + 5, SX0] = c("stone", 0)
    img[FOOT:FOOT + 5, SX1] = c("stone", 0)
    img[FOOT + 1, SX0 + 3:SX1 - 3:5] = c("stone", 3)

    op = img > 0
    pad = np.pad(op, 1)
    edge = op & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    for y, x in zip(*np.nonzero(edge)):
        img[y, x] = c(px.RAMP_OF[img[y, x]], 0)
    return img, places


def snow(a):
    """Snow on the thatch as snow-caps-winter-seed.py puts it on the first cottage: a blanket
    on the upper roof (lawn 7, lawn 5 and lawn 3 toward the shadow side and the ragged lower
    edge, the ridge a clean white line), a broken lip of overhanging snow along the eaves and
    brows with a dark thatch line under it, a cap on the chimney. Only thatch pixels and the
    chimney top change. Snow is on the lawn ramp (white in home-winter)."""
    srng = np.random.default_rng(1208)
    out = a.copy()
    ramp = np.array([[px.RAMP_OF[v] or "" for v in row] for row in a])
    step = np.array([[px.STEP_OF[v] if v else 0 for v in row] for row in a])
    thatch = (ramp == "thatch") & (step > 0)
    xs = np.arange(W)
    edge = 58 + np.round(2.2 * np.sin(xs / 6.0) + 1.5 * np.sin(xs / 2.6 + 1)
                         + srng.integers(-1, 2, W)) - 0.6 * np.array([brow_lift(x) for x in xs])
    for y in range(RIDGE_TOP - 1, EAVE):
        for x in range(W):
            if not thatch[y, x] or y > edge[x]:
                continue
            if y > 40 and y >= edge[x] - 3 and srng.random() < 0.10:
                continue
            v = 7
            right = x >= 108
            if x >= 136 or (right and x >= 120 and (x + y) % 2 == 0):
                v = 5
            if y >= edge[x] - 1:
                v = 3 if right else 5
            elif step[y, x] <= 3 and srng.random() < 0.35:
                v = 5
            if y in (RIDGE_TOP, RIDGE_TOP + 1):
                v = 7
            out[y, x] = c("lawn", v)
    x = 0
    while x < W:
        run = int(srng.integers(4, 10))
        if srng.random() < 0.62:
            for xx in range(x, min(W, x + run)):
                tops = np.nonzero(thatch[:, xx])[0]
                tops = tops[tops > edge[xx] + 2]
                if not len(tops):
                    continue
                bottom = tops.max()
                d = 2 + (1 if run >= 7 and xx % 3 else 0)
                for j in range(d):
                    yy = bottom - d + j
                    if thatch[yy, xx]:
                        out[yy, xx] = c("lawn", 7 if j == 0 else 5)
                out[bottom, xx] = c("thatch", 1)
        x += run
    for xx in range(CX0, CX1 + 1):
        out[0, xx], out[1, xx] = c("lawn", 7), c("lawn", 5)
    return out


if os.path.exists(OUT) and not FORCE and not TRIAL:
    sys.exit(f"{OUT} exists; it is the source now (use --force to reseed)")
spring, places = build(False)
winter = snow(build(True)[0])
win_out = OUT[:-4] + "-winter.png"
px.write_indexed(spring, OUT)
px.write_indexed(winter, win_out)
print("wrote", OUT, "and", win_out)
if not TRIAL:
    with open(os.path.join(STAMPS, "cottage2-thatch.list"), "w") as f:
        f.write("# Cottage 2's thatch (note 125 step 6): straw strokes (straw-b mirrored is straw-c,\n"
                "# placed by the seed only) and the eave's butt ends, as\n"
                "# objects/legacy/cottage2-seed.py placed them. A record; the seed is the source.\n")
        f.write("\n".join(p for p in places if not p.startswith("straw-c")) + "\n")
    print("wrote stamps/cottage2-thatch.list")
