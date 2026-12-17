"""coop-big-seed: the big coop (note 137, F2a), the second coop tier, grown from the F1 key frame.

Writes objects/coop-big.png and objects/coop-big-winter.png (96 by 100), the same size, anchor
and door spot as the base coop (objects/coop.png), so the game's footprint and door tile hold.
Proposal 2: "the big coop longer with a shingle roof and nest boxes". The base coop's front gable
hen house grows wider (the house now takes x 0 to 74 of the 96, the pen gives way) under a lower
pitched roof of weathered oak shingles (a shingle roof wants less pitch than thatch, so the wider
gable keeps the base coop's height). On its right a lean-to of nest boxes: a low limewashed box
on the same plinth, a pent shingle roof falling away from the house, three oak egg flaps in its
front under an oak rail, so the nest boxes show from outside. The family kept: fieldstone plinth,
limewash between oak posts, an oak wall plate as the door lintel, a carved bargeboard (more
worked than the base: scalloped drops) with an apex pendant and a finial, the round gable vent, a
hat peg with a hat by the door, a hen hatch with a cleated ramp. New for the tier: a small
window for the hens' light, a middle post and brace (a longer frame), an oak ridge capping.
Light from the upper left, as the cottage. Roof colour the same in every season (note 137
proposal 3); winter: snow as shape on the planes, the ridge, the verge, the lean-to roof and
the ledges.

Footprint 6 by 3 tiles: the bottom 48 rows (52 to 99), anchor bottom centre (48, 99). Door
opening x 17 to 31, rows 63 to 95 (door tile (1, 2)), doorstep rows 96 to 99, as the base.
Numbers in objects/coop-big-spec.json.

Structure pass only (F2a); the F2b shape pass follows, then the PNGs are the source. Run from
art-source/:  python3 objects/coop-big-seed.py   (refuses to overwrite once FROZEN, --force)
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402

FROZEN = False
I = px.INDEX_OF
for _s in (".png", "-winter.png"):
    if FROZEN and os.path.exists(os.path.join(HERE, "coop-big" + _s)) and "--force" not in sys.argv:
        sys.exit(f"coop-big{_s} exists; it is the source now (use --force to reseed)")

W, H = 96, 100


def c(ramp, s):
    top = max(k for (r, k) in I if r == ramp)
    return I[(ramp, int(min(top, max(0, s))))]


def h2(x, y, salt=0):
    n = (x * 374761393 + y * 668265263 + salt * 2246822519) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536


def noise(w, h, cell, salt):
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


def qs(v, x, y):
    f = np.floor(v)
    r = v - f
    if r < 0.3:
        return int(f)
    if r > 0.7:
        return int(f) + 1
    return int(f + (1 if r > BAYER[y % 4, x % 4] else 0))


# ---------------------------------------------------------------- geometry
RL, RR, APX = 0, 74, 37     # the main roof's outer columns and the apex column
EAVE_Y, APEX_Y = 62, 28     # the front verge's underside at the sides and at the apex
DEPTH = 23                  # how far the roof planes rise behind the front verge
VERGE = 4                   # the shingle verge's thickness (thinner than the thatch lip)
WL, WR = 4, 70              # the main front wall's columns
PLATE = 61                  # the wall plate (rows 61 and 62), the door's lintel
FOOT = 95
PLINTH = 89
DX0, DX1, DY0 = 17, 31, 63  # the door opening (as the base coop)
MID = (44, 47)              # the middle post
WIN = (51, 61, 66, 74)      # the window: x0, x1, y0, y1 (frame included)
HX0, HX1, HY0, HY1 = 53, 60, 80, 87   # the hen hatch opening
PEG = (35, 69)
VENT = (APX, 46, 4)
LX0, LX1 = 72, 95           # the nest box lean-to
LDEPTH = 9                  # its roof's depth behind the front edge
FLAPS = ((74, 79), (81, 86), (88, 92))  # the egg flaps
FLAP_Y0, FLAP_Y1 = 79, 86


def rake(x):
    return EAVE_Y - (EAVE_Y - APEX_Y) * (1 - abs(x + 0.5 - APX) / (APX - RL))


def lean_edge(x):
    """The lean-to roof's front edge row at column x (high by the house, falling right)."""
    return 72 + int(round((x - LX0) * 5 / (LX1 - LX0)))


roof = np.zeros((H, W), bool)
verge = np.zeros((H, W), bool)
plane = np.zeros((H, W), bool)
for x in range(RL, RR + 1):
    yb = int(round(rake(x)))
    for y in range(max(0, yb - VERGE - DEPTH), yb + 1):
        roof[y, x] = True
        (verge if y > yb - VERGE else plane)[y, x] = True
for x in (RL, RR):
    t = int(round(rake(x))) - VERGE - DEPTH
    roof[t:t + 2, x] = plane[t:t + 2, x] = False
    yb = int(round(rake(x)))
    roof[yb, x] = verge[yb, x] = False

gable = np.zeros((H, W), bool)
for x in range(WL, WR + 1):
    for y in range(int(round(rake(x))) + 1, PLATE):
        gable[y, x] = True
gable &= ~roof
wall = np.zeros((H, W), bool)
wall[PLATE + 2:FOOT + 1, WL:WR + 1] = True

lroof = np.zeros((H, W), bool)   # the lean-to roof plane (fascia included)
lwall = np.zeros((H, W), bool)
for x in range(LX0, LX1 + 1):
    e = lean_edge(x)
    lroof[e - LDEPTH:e + 1, x] = True
    lwall[e + 1:FOOT + 1, x] = True
lroof[lean_edge(LX1) - LDEPTH, LX1] = False


class Canvas:
    def __init__(self, img):
        self.a = img

    def put(self, x, y, r, s):
        if 0 <= x < W and 0 <= y < H:
            self.a[y, x] = c(r, s)


def shingle(x, y, d, lit, salt):
    """One pixel of an oak shingle plane. d: columns from the high side (the ridge or the house
    wall) toward the eave; courses run along the eave (vertical on screen), 4 px each, the butt
    shadow on the downslope side; joints across a course every 3 to 5 rows, staggered by course."""
    k, p = divmod(d, 4)
    span = 3 + int(3 * h2(k, 0, salt))                 # shingle widths vary course by course
    off = int(7 * h2(k, 1, salt))
    jy = (y + off) % span
    if (y + off) // span % 3 == 2:                       # and a wider shingle now and then
        jy = (jy + 1) % (span + 1)
    newer = h2(k, (y + off) // span, salt) > 0.84      # a newer, browner shingle here and there
    ramp = "siding" if newer else "timber"
    base = (3 if lit else 2) + (1 if newer else 0)
    s = base
    if p == 3:
        s = base - 1                                   # the butt shadow, soft
    elif p == 0 and lit and jy in (1, 2):
        s = base + 1                                   # the lit top of a shingle
    if jy == 0 and p < 3:
        s = base - 1 if lit else base - 1              # the joint between two shingles
    if jy == 0 and p == 3:
        s = base - 2
    return c(ramp, max(1, s))                          # step 0 is kept for the outline


def build():
    img = np.zeros((H, W), np.uint8)
    mott = noise(W, H, 5, 4) - 0.5
    bulge = noise(W, H, 13, 3) - 0.5

    def limewash(mask, x_lo, x_hi, dark=0.0):
        for y, x in zip(*np.nonzero(mask)):
            u = (x - x_lo) / max(1, x_hi - x_lo)
            v = 5.0 + 2.4 * (bulge[y, max(0, x - 2)] - bulge[y, min(W - 1, x + 2)]) + 0.35 * mott[y, x]
            v -= 0.7 * u + dark
            if x - x_lo < 2:
                v += 0.6
            img[y, x] = c("limewash", qs(v, x, y))

    limewash(gable | wall, WL, WR)
    limewash(lwall, LX0, LX1, 0.5)   # the lean-to a shade darker, set back under the big roof
    for x in range(WL, WR + 1):      # the verge's and the plate's shadow
        yb = int(round(rake(x)))
        for d in range(1, 6):
            y = yb + d
            if gable[y, x]:
                img[y, x] = c("limewash", 1 if d <= 3 else 2 if d == 4 else
                              (3 if (x + y) % 2 else px.STEP_OF[img[y, x]]))
        for d in range(4):
            y = PLATE + 2 + d
            img[y, x] = c("limewash", 1 if d < 2 else 2 if d == 2 else
                          (3 if (x + y) % 2 else px.STEP_OF[img[y, x]]))
    for x in range(LX0, LX1 + 1):    # the lean-to's own plate shadow
        e = lean_edge(x)
        for d, s in ((3, 1), (4, 2)):
            img[e + d, x] = c("limewash", s)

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

    oak_v(WL - 1, WL + 2, PLATE, PLINTH - 2)
    oak_v(MID[0], MID[1], PLATE, PLINTH - 2)
    oak_v(WR - 2, WR + 1, PLATE, PLINTH - 2)
    oak_h(WL - 2, WR + 2, PLATE - 1, PLATE + 2)
    oak_h(WL - 1, WR + 1, PLINTH - 2, PLINTH - 1)
    for k in range(9):               # a brace from the middle post down toward the door
        x, y = MID[0] - 1 - k, PLATE + 3 + k
        img[y, x] = c("siding", 3)
        img[y, x - 1] = c("siding", 2)
        img[y + 1, x] = c("siding", 1)
    for x in (WL + 1, DX0 - 1, DX1 + 1, MID[0] + 1, WR - 1):
        img[PLATE, x] = c("siding", 6)
    # the lean-to: a sloped plate under its roof edge, a corner post, a rail and sill for the flaps
    for x in range(LX0, LX1 + 1):
        e = lean_edge(x)
        img[e + 1, x] = c("siding", 4)
        img[e + 2, x] = c("siding", 2)
    oak_v(LX1 - 1, LX1, lean_edge(LX1) + 1, PLINTH - 2)
    img[lean_edge(LX1) + 1:PLINTH - 1, LX1] = c("siding", 2)
    oak_h(LX0, LX1 - 2, FLAP_Y0 - 2, FLAP_Y0 - 1)
    oak_h(LX0, LX1 - 2, FLAP_Y1 + 1, FLAP_Y1 + 2)
    oak_h(LX0, LX1, PLINTH - 2, PLINTH - 1)

    # ------------------------------------------------------------ the egg flaps
    for fx0, fx1 in FLAPS:
        for y in range(FLAP_Y0, FLAP_Y1 + 1):
            for x in range(fx0, fx1 + 1):
                k = (x - fx0) % 3
                s = 4 if k == 0 else 3 if k == 1 else 2
                if x == fx0 - 0 and y == FLAP_Y0:
                    s = 5
                if x == fx1:
                    s = 1
                if y == FLAP_Y1:
                    s = min(s, 1)
                img[y, x] = c("siding", s)
        img[FLAP_Y0 + 1, fx0:fx0 + 4] = c("stone", 1)   # a strap hinge along the top
        img[FLAP_Y0, fx0:fx0 + 3] = c("stone", 3)
        mxb = (fx0 + fx1) // 2                          # a turn button at the foot
        img[FLAP_Y1 - 2, mxb] = c("stone", 3)
        img[FLAP_Y1 - 1, mxb] = c("stone", 1)
        if fx0 - 1 >= LX0:
            img[FLAP_Y0:FLAP_Y1 + 1, fx0 - 1] = c("siding", 1)  # the gap between flaps

    # ------------------------------------------------------------ the plinth (house and lean-to)
    rng = np.random.default_rng(1372)
    stones = np.zeros((H, W), int)
    sid, y0 = 1, PLINTH
    while y0 <= FOOT:
        x = WL - 2 - int(rng.integers(0, 4))
        hgt = int(rng.choice((2, 3, 3)))
        while x <= LX1:
            n = int(rng.integers(3, 7))
            for yy in range(y0, min(FOOT + 1, y0 + hgt)):
                for xx in range(max(WL - 2, x), min(LX1, x + n) + 1):
                    stones[yy, xx] = sid
            sid += 1
            x += n + 1
        y0 += hgt + 1
    for y in range(PLINTH, FOOT + 1):
        for x in range(WL - 2, LX1 + 1):
            sv = stones[y, x]
            if sv == 0:
                s_ = 1
            else:
                s_ = 3
                if stones[y - 1, x] != sv:
                    s_ = 4
                elif stones[y + 1, x] != sv or (x < W - 1 and stones[y, x + 1] != sv):
                    s_ = 2
                if x >= LX0 and s_ > 1:
                    s_ -= 1
            img[y, x] = c("stone", s_)
        img[y, WL - 2] = c("stone", 0)
    img[PLINTH, WL - 2:LX1 + 1] = c("stone", 4)
    for x in range(WL - 1, LX1 + 1):
        img[PLINTH + 1, x] = c("stone", 2 if (x // 5) % 2 else 3)

    # ------------------------------------------------------------ the door (as the base coop)
    for y in range(DY0, FOOT + 1):
        img[y, DX0 - 2] = c("siding", 5)
        img[y, DX0 - 1] = c("siding", 2)
        img[y, DX1 + 1] = c("siding", 3)
        img[y, DX1 + 2] = c("siding", 1)
    for y in range(DY0, FOOT + 1):
        for x in range(DX0, DX1 + 1):
            k = (x - DX0) % 4
            s = 3 if k in (1, 2) else 4 if k == 3 else 1
            if k == 1 and y % 7 == 3:
                s = 2
            if y < DY0 + 2:
                s -= 1
            if x == DX0:
                s = 0
            if x == DX1:
                s = min(s, 2)
            img[y, x] = c("siding", s)
    for hy in (DY0 + 5, FOOT - 6):
        img[hy, DX0:DX0 + 8] = c("stone", 1)
        img[hy - 1, DX0:DX0 + 7] = c("stone", 3)
        img[hy - 1, DX0 + 8] = c("stone", 1)
        img[hy, DX0 + 8] = c("stone", 3)
        img[hy + 1, DX0 + 8] = c("stone", 1)
        img[hy, DX0 + 9] = c("stone", 0)
    img[DY0 + 15:DY0 + 18, DX0 + 1:DX1] = c("siding", 2)
    img[DY0 + 15, DX0 + 1:DX1] = c("siding", 5)
    rx, ry = DX1 - 3, (DY0 + FOOT) // 2 + 2
    for dx, dy, s in ((0, -1, 2), (-1, 0, 1), (1, 0, 1), (0, 1, 1), (0, 0, 3)):
        img[ry + dy, rx + dx] = c("stone", s)
    img[ry, rx] = c("siding", 1)
    for y in range(FOOT + 1, H):
        for x in range(DX0 - 2, DX1 + 3):
            s = 4 if y == FOOT + 1 else 3 if y < H - 1 else 1
            if x >= DX1 + 1:
                s -= 1
            img[y, x] = c("stone", s)

    # ------------------------------------------------------------ the hat peg and hat
    pxx, pyy = PEG
    mb.hat(Canvas(img), pxx + 2, pyy + 6, 7, ("cloth", 2), ("cloth", 3), "round", ("linen", 3))
    img[pyy, pxx:pxx + 3] = c("siding", 1)
    img[pyy - 1, pxx:pxx + 2] = c("siding", 4)

    # ------------------------------------------------------------ the window (hens' light)
    x0, x1, y0, y1 = WIN
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            fr = x in (x0, x0 + 1, x1 - 1, x1) or y in (y0, y0 + 1, y1 - 1, y1)
            if fr:
                s = 5 if (x == x0 or y == y0) else 1 if (x == x1 or y == y1) else 3
                img[y, x] = c("siding", s)
            else:
                g = 1 if (x - x0) + (y - y0) > 9 else 2
                if (x - x0) - (y - y0) in (1, 2) and y < y1 - 3:
                    g = 3
                img[y, x] = c("glass", g)
    xm, ym = (x0 + x1) // 2, (y0 + y1) // 2
    img[y0 + 2:y1 - 1, xm] = c("siding", 2)          # a mullion and a transom
    img[ym, x0 + 2:x1 - 1] = c("siding", 2)
    img[y1 + 1, x0 - 1:x1 + 2] = c("siding", 5)      # the sill
    img[y1 + 2, x0 - 1:x1 + 2] = c("siding", 1)

    # ------------------------------------------------------------ the hen hatch and ramp
    for y in range(HY0, HY1 + 1):
        for x in range(HX0 - 1, HX1 + 2):
            edge = x in (HX0 - 1, HX1 + 1) or y == HY0
            arch = y == HY0 + 1 and x in (HX0, HX1)
            img[y, x] = c("siding", 5 if x == HX0 - 1 else 2) if edge or arch else c("void", 0)
        img[y, HX1 + 1] = c("siding", 1)
    img[HY1 + 1, HX0 - 1:HX1 + 2] = c("siding", 4)
    for k in range(13):
        x0_ = HX0 + 2 + k
        y = HY1 + 2 + int(k * 0.62)
        for t in range(3):
            if y + t < H and x0_ < LX0:
                img[y + t, x0_] = c("siding", 4 if t == 0 else 3 if t == 1 else 1)
        if k % 3 == 1:
            img[y, x0_] = c("siding", 6)
            img[y - 1, x0_] = c("siding", 2)

    # ------------------------------------------------------------ the lean-to roof
    for y, x in zip(*np.nonzero(lroof)):
        e = lean_edge(x)
        if y == e:
            img[y, x] = c("siding", 1)                 # the fascia's underside
        elif y == e - 1:
            img[y, x] = c("timber", 4 if x % 4 else 3)  # the shingle butts at the front edge
        else:
            img[y, x] = shingle(x, y, x - LX0, False, 9)
    for x in range(LX0, LX0 + 3):                      # the main roof's shadow where they meet
        for y in range(lean_edge(x) - LDEPTH, lean_edge(x) - 1):
            img[y, x] = c("timber", 1)

    # ------------------------------------------------------------ the main roof: oak shingles
    for y, x in zip(*np.nonzero(plane)):
        left = x < APX
        d = (APX - 1 - x) if left else (x - APX)
        img[y, x] = shingle(x, y, d, left, 3 if left else 5)
        dist = abs(x + 0.5 - APX) / (APX - RL)
        if dist > 0.86:                                # the eave side falls darker
            img[y, x] = c(px.RAMP_OF[img[y, x]], px.STEP_OF[img[y, x]] - 1)
    # the ridge: an oak capping board along the apex
    top = int(round(rake(APX))) - VERGE - DEPTH
    for y in range(max(0, top), int(round(rake(APX))) - VERGE + 1):
        for x, s in ((APX - 3, 2), (APX - 2, 5), (APX - 1, 4), (APX, 3), (APX + 1, 2), (APX + 2, 1)):
            if roof[y, x]:
                img[y, x] = c("siding", s)
        if y % 7 == 3 and roof[y, APX - 1]:
            img[y, APX - 1:APX + 1] = c("siding", 6)   # peg heads
    # the verge: the shingle edge, light on top, the underside dark
    for x in range(RL, RR + 1):
        col = np.nonzero(verge[:, x])[0]
        if not len(col):
            continue
        b = col.max()
        sh = 0 if x < APX else -1
        for dd, s in ((0, 1), (1, 2), (2, 3), (3, 4)):
            if verge[b - dd, x]:
                img[b - dd, x] = c("timber", s + (sh if dd > 1 else 0))
        if x % 4 == 1 and verge[b - 1, x]:
            img[b - 1, x] = c("timber", 1)                 # the butt ends of the edge course
    # the carved bargeboard: a scalloped lower edge with a drop every 4 px
    for x in range(WL - 1, WR + 2):
        yb = int(round(rake(x)))
        lit = x < APX
        img[yb + 1, x] = c("siding", 5 if lit else 3)
        img[yb + 2, x] = c("siding", 3 if lit else 2)
        ph = x % 4
        if ph in (0, 1):
            img[yb + 3, x] = c("siding", 2 if lit else 1)
        if ph == 0:
            img[yb + 4, x] = c("siding", 1)
    ay = int(round(rake(APX)))
    for y in range(ay + 1, ay + 11):                    # the apex pendant, longer than the base's
        img[y, APX - 1] = c("siding", 4)
        img[y, APX] = c("siding", 2)
    for y in (ay + 5, ay + 8):
        img[y, APX - 2] = c("siding", 3)
        img[y, APX + 1] = c("siding", 1)
    img[ay + 11, APX - 1:APX + 1] = c("siding", 1)
    fy = ay - VERGE                                      # a carved finial above the front apex
    for k, (s0, s1) in enumerate(((1, 1), (4, 2), (4, 2), (3, 1), (5, 2), (4, 2))):
        img[fy - k, APX - 1] = c("siding", s0)
        img[fy - k, APX] = c("siding", s1)
    img[fy - 4, APX - 2] = c("siding", 3)
    img[fy - 4, APX + 1] = c("siding", 1)

    # ------------------------------------------------------------ the round vent
    vx, vy, vr = VENT
    for y in range(vy - vr - 1, vy + vr + 2):
        for x in range(vx - vr - 1, vx + vr + 2):
            d = np.hypot(x - vx, y - vy)
            if d <= vr - 1.2:
                img[y, x] = c("void", 0)
            elif d <= vr + 0.5:
                img[y, x] = c("siding", 4 if (x - vx) + (y - vy) < 0 else 2)
    img[vy, vx - vr + 1:vx + vr] = c("siding", 3)
    img[vy + 1, vx - vr + 1:vx + vr] = c("siding", 1)

    # ------------------------------------------------------------ outline
    op = img > 0
    pad = np.pad(op, 1)
    edge = op & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    for y, x in zip(*np.nonzero(edge)):
        img[y, x] = c(px.RAMP_OF[img[y, x]], 0)
    for x in range(RL, RR + 1):
        col = np.nonzero(verge[:, x])[0]
        if len(col):
            img[col.max(), x] = c("timber", 0)
    return img


def snow(a):
    """Snow as shape on the lawn ramp: a blanket on both roof planes and the lean-to roof (the
    eave sides ragged, shingles showing below), the ridge capped, a lip on the verge's top, caps
    on the plinth ledge, the window and hatch sills, the ramp, the flap rail and sill."""
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < H and 0 <= x < W and a[y, x] else None
    step = lambda x, y: px.STEP_OF[a[y, x]]
    for y, x in zip(*np.nonzero(plane)):
        if step(x, y) == 0:
            continue
        dist = abs(x + 0.5 - APX) / (APX - RL)
        bottom = int(round(rake(x))) - VERGE
        if dist > 0.8 - 0.08 * h2(x // 2, 0, 81) and y > bottom - 4 - int(4 * h2(x // 2, 1, 82)):
            continue                                   # the eave courses show under a ragged edge
        left = x < APX
        v = 7 if left else 5
        if dist > 0.74:
            v -= 1
        out[y, x] = c("lawn", v)
    for y, x in zip(*np.nonzero(lroof)):
        e = lean_edge(x)
        if y >= e - 1 or step(x, y) == 0 or x < LX0 + 1:
            continue
        if y > e - 4 and h2(x, y, 84) > 0.6:
            continue
        out[y, x] = c("lawn", 6 if (x - LX0) % 4 != 3 else 5)
    for x in range(RL, RR + 1):                        # the verge's top
        col = np.nonzero(verge[:, x])[0]
        if len(col) and h2(x // 3, 2, 85) < 0.8:
            t = col.min()
            out[t, x] = c("lawn", 7)
            if x % 5 != 2:
                out[t + 1, x] = c("lawn", 5)
    for y in range(1, H):
        for x in range(W):
            r = ramp(x, y)
            if r is None or ramp(x, y - 1) == r:
                continue
            capped = (r == "stone" and y == PLINTH and not DX0 - 2 <= x <= DX1 + 2) \
                or (r == "siding" and (y in (WIN[3] + 1, HY1 + 1, FLAP_Y0 - 2, FLAP_Y1 + 1)
                                       or (y > HY1 + 1 and HX0 < x < LX0)))
            if not capped:
                continue
            out[y, x] = c("lawn", 7)
            if ramp(x, y + 1) == r and y + 1 != PLINTH + 1:
                out[y + 1, x] = c("lawn", 5)
    return out


a = build()
px.write_indexed(a, os.path.join(HERE, "coop-big.png"))
px.write_indexed(snow(a), os.path.join(HERE, "coop-big-winter.png"))
print("wrote coop-big and coop-big-winter", a.shape)
