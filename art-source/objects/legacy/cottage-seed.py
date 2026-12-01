# Cottage seed (style target v10, note 117 "Next" item 1 and the owner answers for version
# 10): the structure pass of the new cottage, a straw thatch roof on limewashed cob walls
# (P6, P7). Writes objects/cottage.png (118 by 70, anchor bottom centre (59, 69); the wall's
# foot on row 65, the doorstep's front to row 69) and the thatch stamps stamps/straw-a.png,
# straw-b.png, thatch-butt.png with the placements it used in stamps/cottage-thatch.list.
# objects/house.png (version 8's wooden house) stays as the record.
# Run once from the repo root: python3 art-source/objects/legacy/cottage-seed.py
# It refuses to write over objects/cottage.png (the PNG is the source once a later pass edits
# it) unless --force; with --out <path> it writes a trial elsewhere.
#
# Ramps: thatch (t) and limewash (w), appended for the cottage; the worn ochre foot on dirt,
# the door, lintel and window frames on siding (honey oak), hinges, ring, chimney and
# doorstep on stone, moss and the climbing rose on leaf with cloth flowers and bark stems.
# Light from the upper left. Structure pass only: silhouette, mass shading, courses, eave,
# ridge, openings; no single straws or leaves by hand.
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
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(OBJ, "cottage.png")
W, H = 118, 70
rng = random.Random(1017)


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


img = np.zeros((H, W), np.uint8)
yy, xx = np.mgrid[0:H, 0:W]

# ---------------------------------------------------------------- geometry
RIDGE_TOP, EAVE = 5, 40          # ridge's top row; the eave's underside row (no eyebrow)
ROOF_L, ROOF_R = 1, 116           # eave corners' outer columns
HIP_IN = 24                       # how far the rounded hips come in at the top
DOOR_C = 71                       # door centre column (over scene col 4, as the house's)
BROW_L, BROW_R, BROW_UP = 56, 87, 5  # the eyebrow: the eave lifts over the door
WALL_TOP_L, WALL_FOOT_L = 6, 4    # cob batter: the wall is thicker at the foot
WALL_TOP_R, WALL_FOOT_R = 111, 113
FOOT = 65                         # the wall's foot row


def eave_y(x):
    """The eave's underside row at column x: flat, lifted over the door as an eyebrow."""
    if BROW_L < x < BROW_R:
        t = (x - BROW_L) / (BROW_R - BROW_L)
        return EAVE - BROW_UP * (0.5 - 0.5 * np.cos(2 * np.pi * t)) ** 0.8
    return EAVE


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
# round the eave's two bottom corners (radius 3)
for (cx, sx) in ((ROOF_L + 3, -1), (ROOF_R - 3, 1)):
    for y in range(EAVE - 3, EAVE + 1):
        for x in range(W):
            if (x - cx) * sx > 0 and (x - cx) ** 2 + (y - (EAVE - 3)) ** 2 > 3.4 ** 2:
                roof[y, x] = False


def wall_side(y):
    t = (y - 30) / (FOOT - 30)
    b = t ** 1.6
    return WALL_TOP_L + (WALL_FOOT_L - WALL_TOP_L) * b, WALL_TOP_R + (WALL_FOOT_R - WALL_TOP_R) * b


wall = np.zeros((H, W), bool)
for y in range(30, FOOT + 1):
    lo, hi = wall_side(y)
    wall[y, int(round(lo)):int(round(hi)) + 1] = True
# the foot's corners rounded off by a pixel
wall[FOOT, int(round(wall_side(FOOT)[0]))] = False
wall[FOOT, int(round(wall_side(FOOT)[1]))] = False

# ---------------------------------------------------------------- the cob wall
# Limewash body on w5, big soft bulges (lit left of a lump, shaded right), the rounded corners
# lit on the left and turning into shade on the right; an uneven worn ochre foot (dirt).
bulge = noise(W, H, 14, 3) - 0.5
mott = noise(W, H, 5, 4) - 0.5
foot_h = 4 + 3 * noise(W, 1, 7, 5)[0]
for y in range(30, FOOT + 1):
    lo, hi = wall_side(y)
    for x in range(W):
        if not wall[y, x]:
            continue
        u = (x - lo) / (hi - lo)
        v = 5.0 + 3.0 * (bulge[y, x - 2] - bulge[y, min(W - 1, x + 2)]) + 0.35 * mott[y, x]
        dl, dr = x - lo, hi - x
        if dl < 3:
            v += 0.9 - 0.25 * dl          # the left corner turns toward the light
        if dr < 5:
            v -= 1.6 * (1 - dr / 5)       # the right corner turns away
        v -= 0.6 * u                      # the whole front a touch darker to the right
        img[y, x] = c("limewash", qs(v, x, y))
        fh = foot_h[x] + (1.5 if h2(x // 3, 9, 6) > 0.7 else 0)
        dy = FOOT - y
        if dy < fh - 1.2:                 # the worn ochre foot
            dv = 3.0 + 0.6 * mott[y, x] - (0.9 if dy < 1 else 0) - 0.8 * u - (1 if dr < 3 else 0)
            img[y, x] = c("dirt", qs(dv, x, y))
        elif dy < fh + 0.6 and (x + y) % 2 == 0:  # the limewash wearing off: a dithered edge
            img[y, x] = c("dirt", 4 if u < 0.7 else 3)

# ---------------------------------------------------------------- openings
def reveal(x0, y0, x1, y1):
    """A deep opening (x0..x1, y0..y1 inclusive): the outline, a dark head and left reveal in
    the wall's own shade, a lit right reveal. Returns the inner box."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            img[y, x] = c("limewash", 2)
    img[y0, x0:x1 + 1] = c("limewash", 0)
    img[y0:y1 + 1, x0] = c("limewash", 0)
    img[y0:y1 + 1, x1] = c("limewash", 0)
    img[y0 + 1:y0 + 3, x0 + 1:x1] = c("limewash", 1)        # head in deep shade
    img[y0 + 1:y1 + 1, x0 + 1] = c("limewash", 1)            # left reveal, shade
    img[y0 + 1:y1 + 1, x0 + 2] = c("limewash", 2)
    img[y0 + 3:y1 + 1, x1 - 1] = c("limewash", 4)            # right reveal, lit
    return x0 + 3, y0 + 3, x1 - 2, y1


def window(x0, y0, x1, y1):
    ix0, iy0, ix1, iy1 = reveal(x0, y0, x1, y1)
    # the frame (oak) set deep, four small panes, dark glass, one glint per pane
    for y in range(iy0, iy1):
        for x in range(ix0, ix1 + 1):
            img[y, x] = c("siding", 2)
    mx, my = (ix0 + ix1) // 2, (iy0 + iy1 - 1) // 2
    for y in range(iy0 + 1, iy1 - 1):
        for x in range(ix0 + 1, ix1):
            if x == mx or y == my:
                continue
            g = 0 if y < iy0 + 2 else 1
            img[y, x] = c("glass", g)
    for gx, gy in ((ix0 + 1, iy0 + 2), (mx + 1, iy0 + 2), (ix0 + 2, my + 1), (mx + 2, my + 1)):
        img[gy, gx] = c("glass", 3)
        img[gy + 1, gx + 1] = c("glass", 2)
    img[iy0, ix0:ix1 + 1] = c("siding", 1)
    img[iy0:iy1, ix0] = c("siding", 1)
    img[iy1 - 1, ix0:ix1 + 1] = c("siding", 3)
    # the sill: a lit limewash ledge, a pixel past the opening each side, shade under it
    img[y1 + 1, x0 - 1:x1 + 2] = c("limewash", 6)
    img[y1 + 1, x1 + 1] = c("limewash", 4)
    img[y1 + 2, x0:x1 + 2] = c("limewash", 2)
    img[y1 + 3, x0 + 1:x1 + 2:2] = c("limewash", 3)


window(19, 46, 33, 55)
window(90, 46, 104, 55)

# The door: oak lintel, a deep reveal, a plank door with iron strap hinges ending in a leaf
# (P8, our own), an iron ring pull on the right (no centred knob), a stone doorstep.
DX0, DX1, DY0 = DOOR_C - 9, DOOR_C + 9, 44
img[DY0 - 3:DY0, DX0 - 3:DX1 + 4] = c("siding", 3)               # the lintel beam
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
        s = 3 if k in (1, 2) else 4 if k == 3 else 1          # planks, a dark joint
        if k == 1 and y % 7 == 3:
            s = 2                                               # grain
        if y < iy0 + 2:
            s -= 1                                              # shade of the head
        if x == ix1:
            s = min(s, 2)
        img[y, x] = c("siding", s)
for hy in (iy0 + 3, FOOT - 5):                                  # strap hinges
    img[hy, ix0:ix0 + 8] = c("stone", 1)
    img[hy - 1, ix0:ix0 + 7] = c("stone", 3)
    img[hy - 1, ix0 + 8] = c("stone", 1)
    img[hy, ix0 + 8] = c("stone", 3)
    img[hy + 1, ix0 + 8] = c("stone", 1)
    img[hy, ix0 + 9] = c("stone", 0)
    img[hy - 1:hy + 1, ix0 + 1] = c("stone", 4)                 # nail heads
    img[hy - 1:hy + 1, ix0 + 5] = c("stone", 4)
rx, ry = ix1 - 3, (iy0 + FOOT) // 2 + 1                         # ring pull
for dx, dy, s in ((0, -1, 2), (-1, 0, 1), (1, 0, 1), (0, 1, 1), (-1, -1, 0), (1, -1, 0), (0, 0, 3)):
    img[ry + dy, rx + dx] = c("stone", s)
img[ry, rx] = c("siding", 1)
img[ry - 2, rx] = c("stone", 4)

# ---------------------------------------------------------------- the roof: thatch
# Shade by form: light from the upper left, the rounded hips turn away at the sides, the
# slope darkens toward the eave's underside; courses as soft bundles following the eave
# (the eyebrow fading upward); straw streaks fanning out on the hips (stamps).
roof_n = noise(W, H, 9, 11) - 0.5
for y in range(H):
    for x in range(W):
        if not roof[y, x]:
            continue
        lo, hi = roof_side(y)
        u = (x - (lo + hi) / 2) / ((hi - lo) / 2)               # -1 left edge, 1 right edge
        v = 4.1 - 0.9 * u
        if abs(u) > 0.8:
            v -= 2.2 * (abs(u) - 0.8) / 0.2 * (0.5 if u < 0 else 1)
        top = (y - RIDGE_TOP) / (EAVE - RIDGE_TOP)
        v += 0.5 * (1 - top)
        v += 0.7 * roof_n[y, x]
        img[y, x] = c("thatch", q(v, x, y))

# courses: every 6 rows up from the eave lip, a shade row under a bundle's lit belly
for k in range(1, 6):
    for x in range(W):
        lift = (EAVE - eave_y(x)) * max(0.0, 1 - 0.28 * k)
        cy = int(round(EAVE - 5 - 6 * k - lift + 1.2 * (noise(W, 1, 11, 20 + k)[0][x] - 0.5)))
        if not (0 <= cy < H) or not roof[cy, x] or h2(x, k, 21) < 0.12:
            continue
        s = px.STEP_OF[img[cy, x]]
        img[cy, x] = c("thatch", s - 1)
        if cy + 1 < H and roof[cy + 1, x] and h2(x, k, 22) < 0.5:
            img[cy + 1, x] = c("thatch", px.STEP_OF[img[cy + 1, x]] - 1)
        for d in (2, 3):
            if roof[cy - d, x]:
                img[cy - d, x] = c("thatch", px.STEP_OF[img[cy - d, x]] + (1 if d == 3 or x % 2 else 0))

# straw stamps: short strokes, lit tip and dark root, fanning out on the hips
straw_a = np.array([[c("thatch", 6)], [c("thatch", 5)], [c("thatch", 5)], [c("thatch", 4)],
                    [c("thatch", 3)]], np.uint8)
straw_b = np.array([[c("thatch", 5), 0], [c("thatch", 5), 0], [0, c("thatch", 4)],
                    [0, c("thatch", 3)]], np.uint8)
straw_c = straw_b[:, ::-1].copy()
places = []
for y in range(RIDGE_TOP + 6, EAVE - 6, 3):
    for x in range(0, W, 3):
        jx, jy = x + int(3 * h2(x, y, 31)), y + int(3 * h2(x, y, 32))
        if not (0 <= jy < H and 0 <= jx < W) or not roof[jy, jx] or h2(x, y, 33) < 0.45:
            continue
        lo, hi = roof_side(jy)
        u = (jx - (lo + hi) / 2) / ((hi - lo) / 2)
        name, st = ("straw-a", straw_a) if abs(u) < 0.45 else \
            (("straw-b", straw_b) if u > 0 else ("straw-c", straw_c))
        base = px.STEP_OF[img[min(H - 1, jy + 2), jx]]
        shift = base - 4 + (1 if h2(x, y, 34) > 0.7 else 0)
        sst = px.shifted_set(st, shift)
        clip = np.where(roof, img, 0)
        px.paste(img, sst, jx, jy, clip)
        places.append(f"{name}.png {jx} {jy} {shift}")

# moss (P7): a few soft clumps low on the shaded right side and at the hip
for mx, my, r in ((101, 34, 2.4), (14, 35, 1.6), (108, 27, 1.8)):
    for y in range(int(my - r), int(my + r) + 1):
        for x in range(int(mx - r * 1.6), int(mx + r * 1.6) + 1):
            if 0 <= y < H and 0 <= x < W and roof[y, x]:
                e = ((x - mx) / (r * 1.6)) ** 2 + ((y - my) / r) ** 2
                if e < 1 and (e < 0.55 or h2(x, y, 41) > 0.5):
                    img[y, x] = c("leaf", 3 if y < my - r / 3 and x < mx else 2)

# the eave lip: a thick rounded edge of cut straw ends, lit on its top, butt ends on its face
# (short vertical marks), curling under into the wall's shadow
butt = np.array([[c("thatch", 5)], [c("thatch", 4)], [c("thatch", 2)]], np.uint8)
for x in range(W):
    ey = int(round(eave_y(x)))
    col = [y for y in range(H) if roof[y, x]]
    if not col:
        continue
    bottom = max(col)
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

# the eave's shadow on the wall: deep under the lip, a dithered edge, a touch longer to the
# right (light from the upper left)
for x in range(W):
    col = [y for y in range(H) if roof[y, x]]
    if not col:
        continue
    b = max(col)
    depth = 4 + (1 if x > 70 else 0)
    for d in range(1, depth + 2):
        y = b + d
        if y >= H or not wall[y, x]:
            continue
        r = px.RAMP_OF[img[y, x]]
        if r != "limewash" or px.STEP_OF[img[y, x]] < 2 and d > 1:
            continue
        if d <= 2:
            img[y, x] = c("limewash", 1)
        elif d <= depth:
            img[y, x] = c("limewash", 2)
        elif (x + y) % 2 == 0:
            img[y, x] = c("limewash", 3)

# the ridge: a raised band of newer straw with a scalloped lower edge (our own pattern), two
# hazel liggers along it held by spar pegs, the ends rounded down into the hips
RL, RR = 25, 92
for x in range(RL, RR + 1):
    t = min(x - RL, RR - x)
    top = RIDGE_TOP - 1 + (2 if t < 2 else 1 if t < 4 else 0)
    k = (x - RL) % 8
    scal = int(round(2.2 * np.sin(np.pi * k / 8)))          # scallops hang down 0 to 2
    bot = RIDGE_TOP + 6 + scal - (2 if t < 3 else 0)
    for y in range(top, bot + 1):
        s = 6 - (1 if x > 70 else 0) - (1 if y >= bot - 1 else 0) - (2 if y == bot else 0)
        if y == top:
            s = 0
        img[y, x] = c("thatch", s)
    img[RIDGE_TOP + 1, x] = c("thatch", 7 if x < 60 else 6)
    if x % 3 != 0:
        img[RIDGE_TOP + 2, x] = c("bark", 3)                    # liggers
        img[RIDGE_TOP + 4, x] = c("bark", 3)
    else:
        img[RIDGE_TOP + 2, x] = c("bark", 2)
        img[RIDGE_TOP + 4, x] = c("bark", 2)
    if k == 4:
        img[RIDGE_TOP + 3, x] = c("bark", 4)                    # spar pegs
    if bot + 1 < H and roof[bot + 1, x]:
        img[bot + 1, x] = c("thatch", 2)                        # the ridge's shadow on the slope

# the chimney: fieldstone, rising from the ridge, a cob collar where the thatch meets it, a
# cap slab with a dark flue
CX0, CX1, CY0, CY1 = 76, 87, 0, 17
stones = np.zeros((CY1 + 3, CX1 + 1), int)
sid = 1
y0 = CY0 + 3
while y0 <= CY1:
    x = CX0 + 1 - rng.randint(0, 2)
    hgt = rng.choice((2, 3, 3, 4))
    while x <= CX1:
        n = rng.randint(2, 5)
        hh = max(2, hgt + rng.choice((-1, 0, 0, 1)))
        for yy_ in range(y0, min(CY1 + 1, y0 + hh)):
            for xx_ in range(max(CX0, x), min(CX1, x + n) + 1):
                stones[yy_, xx_] = sid
        # round the stone's corners into the mortar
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
                s_ = 4                                          # the stone's lit top
            elif stones[y + 1, x] != sv or (x < CX1 and stones[y, x + 1] != sv):
                s_ = 2                                          # its shaded foot and right
            if x >= CX1 - 2:
                s_ -= 1
            if x <= CX0 + 1 and s_ < 4:
                s_ += 1
        img[y, x] = c("stone", s_)
    img[y, CX0] = c("stone", 0)
    img[y, CX1] = c("stone", 0)
img[CY0:CY0 + 2, CX0 - 1:CX1 + 2] = c("stone", 3)                # the cap slab
img[CY0, CX0 - 1:CX1 + 2] = c("stone", 0)
img[CY0 + 1, CX0:CX1 + 1] = c("stone", 4)
img[CY0 + 2, CX0 - 1:CX1 + 2] = c("stone", 1)
img[CY0:CY0 + 3, CX0 - 1] = c("stone", 0)
img[CY0:CY0 + 3, CX1 + 1] = c("stone", 0)
img[CY0, CX0 + 3:CX0 + 9] = c("stone", 0)                       # the flue's dark mouth
for y in range(CY0 + 4, CY1 + 1):                               # its cast shadow
    for x in range(CX1 + 1, CX1 + 5):
        if roof[y, x] and px.RAMP_OF[img[y, x]] == "thatch" and x - CX1 < 2 + (y - CY0) // 4:
            img[y, x] = c("thatch", min(px.STEP_OF[img[y, x]], 4) - 2)
for x in range(CX0 - 2, CX1 + 3):                               # a thatch apron around its foot
    t = min(x - (CX0 - 2), CX1 + 2 - x)
    y = CY1 - (1 if t >= 2 else 0)
    img[y, x] = c("thatch", 6 if x < CX1 - 2 else 4)
    img[y + 1, x] = c("thatch", 4 if x < CX1 - 2 else 3)
    img[y + 2, x] = c("thatch", 1)

# ---------------------------------------------------------------- the climbing rose
# Between the left window and the door: bark stems from the foot fanning up to the eave,
# leaf clumps on them, a few rose flowers (cloth, a core ramp: life saturated, P1).
stem = [(46, 64), (46, 60), (45, 56), (46, 52), (48, 48), (50, 45), (47, 47), (43, 46), (41, 44)]
for x, y in stem:
    img[y, x] = c("bark", 2)
    img[y - 1, x] = c("bark", 3)
for cx, cy, r in ((46, 58, 2.3), (44, 52, 2.6), (49, 50, 2.4), (47, 46, 2.6), (42, 46, 2.2),
                  (52, 45, 2.0), (45, 62, 1.8)):
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            e = ((x - cx) / r) ** 2 + ((y - cy) / (r * 0.85)) ** 2
            if e < 1 and (e < 0.6 or h2(x, y, 61) > 0.4):
                lit = (x - cx) + (y - cy) < -0.5
                img[y, x] = c("leaf", 4 if lit else (3 if e < 0.5 else 2))
for fx, fy in ((44, 51), (48, 47), (43, 45), (50, 50), (46, 57)):
    img[fy, fx] = c("cloth", 4)
    img[fy, fx + 1] = c("cloth", 3)
    img[fy + 1, fx] = c("cloth", 2)
    img[fy - 1, fx] = c("cloth", 5)

# ---------------------------------------------------------------- doorstep and outline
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

# every silhouette pixel on step 0 of its own ramp (rule 3)
op = img > 0
pad = np.pad(op, 1)
edge = op & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
for y, x in zip(*np.nonzero(edge)):
    img[y, x] = c(px.RAMP_OF[img[y, x]], 0)

if os.path.exists(OUT) and not FORCE and "--out" not in sys.argv:
    sys.exit(f"{OUT} exists; it is the source now (use --force to reseed)")
px.write_indexed(img, OUT)
print("wrote", OUT)
if "--out" not in sys.argv:
    for name, st in (("straw-a", straw_a), ("straw-b", straw_b), ("thatch-butt", butt)):
        px.write_indexed(st, os.path.join(STAMPS, name + ".png"))
    with open(os.path.join(STAMPS, "cottage-thatch.list"), "w") as f:
        f.write("# The cottage's thatch: straw strokes (straw-b mirrored is straw-c, placed by the\n"
                "# seed only) and the eave's butt ends, as objects/legacy/cottage-seed.py placed\n"
                "# them (by hash, fanning out on the hips). A record; the seed is the source.\n")
        f.write("\n".join(p for p in places if not p.startswith("straw-c")) + "\n")
    print("wrote stamps straw-a, straw-b, thatch-butt and cottage-thatch.list")
