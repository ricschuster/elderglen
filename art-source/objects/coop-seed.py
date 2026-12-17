"""coop-seed: the base coop (note 137, F1a), the key frame of the farm buildings.

Writes objects/coop.png and objects/coop-winter.png (96 by 100). A small thatched hen house with
a pen, in the cottage's materials (note 137 ruling 1): a front gable hen house on the left four
tiles and a low wattle pen on the right two. The house: a fieldstone plinth, limewashed wattle and
daub walls between oak corner posts and an oak wall plate, a steep thatched gable roof seen in
three quarter view (the two planes rising behind the front verge to a block cut ridge with hazel
liggers), the thatch ramp and verge lip as the cottage's eave. The Brimmer carpenter's hand: a
carved oak bargeboard with drops under the verge and a pendant at the apex, a round vent high in
the gable, a hat peg with a hat by the door. A person height plank door with strap hinges (the
wall plate is its lintel), a hen hatch with a slide door and a cleated ramp down toward the pen.
The pen: woven hurdles on stakes (back, right side and front, knee high to a person), a straw
littered floor and a small oak trough. Light from the upper left, as the cottage.
Winter sibling: snow as shape on the roof planes and ridge, a broken lip on the verge, caps on the
hurdles and stakes, the plinth ledge and the hatch ramp, the pen floor snowed over; no speckle.

Footprint 6 by 3 tiles (src/core/animals.ts): the bottom 48 rows (52 to 99) are 96 wide, the
roof rises above them to row 4. Anchor bottom centre (48, 99). Door opening x 17 to 31, rows 63
to 95 (15 by 33, door centre x 24: the footprint's bottom row, 2nd tile, x 16 to 32), doorstep
rows 96 to 99. Numbers for the game in objects/coop-spec.json.

The seed of the shape pass (F1b). Run from art-source/:
    python3 objects/coop-seed.py
Structure pass only: masses, ramps, materials, silhouette. Once F1b has run, set FROZEN = True:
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

FROZEN = False  # the F1b shape pass follows; then True
NAMES = ("coop",)
I = px.INDEX_OF

for _n in NAMES:
    for _s in (".png", "-winter.png"):
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")

W, H = 96, 100
rng = random.Random(1371)


def c(ramp, s):
    top = max(k for (r, k) in I if r == ramp)
    return I[(ramp, int(min(top, max(0, s))))]


def h2(x, y, salt=0):
    """A stable hash in [0, 1)."""
    n = (x * 374761393 + y * 668265263 + salt * 2246822519) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536


def noise(w, h, cell, salt):
    """Smooth value noise in [0, 1], cell px per lattice step (the cottage's)."""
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
    f = np.floor(v)
    return int(f + (1 if v - f > BAYER[y % 4, x % 4] else 0))


def qs(v, x, y):
    """Dithers only near the middle of a step (flat walls, less checker)."""
    f = np.floor(v)
    r = v - f
    if r < 0.3:
        return int(f)
    if r > 0.7:
        return int(f) + 1
    return q(v, x, y)


# ---------------------------------------------------------------- geometry
RL, RR, APX = 0, 64, 32     # roof's outer columns and the apex column
EAVE_Y, APEX_Y = 62, 27     # the front verge's underside at the sides and at the apex
DEPTH = 23                  # how far the roof planes rise behind the front verge
VERGE = 6                   # the verge lip's thickness (rows)
WL, WR = 4, 60              # the front wall's columns
PLATE = 61                  # the wall plate (rows 61 and 62), the door's lintel
FOOT = 95                   # the wall's foot row
PLINTH = 89                 # the plinth's top row (the ledge)
DX0, DX1, DY0 = 17, 31, 63  # the door opening
HX0, HX1, HY0, HY1 = 45, 52, 80, 87   # the hen hatch opening
PEG = (36, 69)              # the hat peg
VENT = (APX, 46, 4)         # the round gable vent: centre and radius
PL, PR = 63, 95             # the pen's columns
PEN_BACK, PEN_FRONT = 66, 89   # the back hurdle's top row, the front hurdle's top row
PEN_FOOT = 97               # the front hurdle's foot row


def rake(x):
    """The front verge's underside row at column x."""
    return EAVE_Y - (EAVE_Y - APEX_Y) * (1 - abs(x + 0.5 - APX) / (APX - RL))


roof = np.zeros((H, W), bool)
verge = np.zeros((H, W), bool)
plane = np.zeros((H, W), bool)
for x in range(RL, RR + 1):
    yb = int(round(rake(x)))
    for y in range(max(0, yb - VERGE - DEPTH), yb + 1):
        roof[y, x] = True
        (verge if y > yb - VERGE else plane)[y, x] = True
# round the plane's back corners a little and the eave ends of the verge
for x, y in ((RL, int(round(rake(RL))) - VERGE - DEPTH), (RR, int(round(rake(RR))) - VERGE - DEPTH)):
    roof[y:y + 2, x] = plane[y:y + 2, x] = False
for x in (RL, RR):
    yb = int(round(rake(x)))
    roof[yb, x] = verge[yb, x] = False

gable = np.zeros((H, W), bool)
for x in range(WL, WR + 1):
    for y in range(int(round(rake(x))) + 1, PLATE):
        gable[y, x] = True
gable &= ~roof
wall = np.zeros((H, W), bool)
wall[PLATE + 2:FOOT + 1, WL:WR + 1] = True


class Canvas:
    """An adapter so mock_buildings' hat() can draw into the array."""

    def __init__(self, img):
        self.a = img

    def put(self, x, y, r, s):
        if 0 <= x < W and 0 <= y < H:
            self.a[y, x] = c(r, s)


def build(winter):
    img = np.zeros((H, W), np.uint8)
    mott = noise(W, H, 5, 4) - 0.5
    bulge = noise(W, H, 13, 3) - 0.5

    # ------------------------------------------------------------ limewash: gable and wall
    for y in range(H):
        for x in range(W):
            if not (gable[y, x] or wall[y, x]):
                continue
            u = (x - WL) / (WR - WL)
            v = 5.0 + 2.4 * (bulge[y, max(0, x - 2)] - bulge[y, min(W - 1, x + 2)]) + 0.35 * mott[y, x]
            v -= 0.7 * u
            if x - WL < 2:
                v += 0.6
            if WR - x < 4:
                v -= 1.2 * (1 - (WR - x) / 4)
            img[y, x] = c("limewash", qs(v, x, y))
    # the verge's and the plate's shadow on the limewash
    for x in range(WL, WR + 1):
        yb = int(round(rake(x)))
        for d in range(1, 6):
            y = yb + d
            if gable[y, x]:
                img[y, x] = c("limewash", 1 if d <= 3 else 2 if d == 4 else
                              (3 if (x + y) % 2 else px.STEP_OF[img[y, x]]))
        for d in range(0, 4):
            y = PLATE + 2 + d
            img[y, x] = c("limewash", 1 if d < 2 else 2 if d == 2 else
                          (3 if (x + y) % 2 else px.STEP_OF[img[y, x]]))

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

    oak_v(WL - 1, WL + 2, PLATE, PLINTH - 2)     # corner posts
    oak_v(WR - 2, WR + 1, PLATE, PLINTH - 2)
    oak_h(WL - 2, WR + 2, PLATE - 1, PLATE + 2)  # wall plate, ends proud
    oak_h(WL - 1, WR + 1, PLINTH - 2, PLINTH - 1)  # sole plate on the plinth
    # a brace in the right bay, the carpenter's peg heads on the plate
    for k in range(10):
        x, y = WR - 3 - k, PLATE + 3 + k
        img[y, x] = c("siding", 3)
        img[y, x - 1] = c("siding", 2)
        img[y + 1, x] = c("siding", 1)
    for x in (WL + 1, DX0 - 1, DX1 + 1, WR - 1):
        img[PLATE, x] = c("siding", 6)

    # ------------------------------------------------------------ the plinth
    stones = np.zeros((H, W), int)
    sid, y0 = 1, PLINTH
    while y0 <= FOOT:
        x = WL - 2 - rng.randint(0, 3)
        hgt = rng.choice((2, 3, 3))
        while x <= WR + 2:
            n = rng.randint(3, 6)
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
    for x in range(WL - 1, WR + 2):
        img[PLINTH + 1, x] = c("stone", 2 if (x // 5) % 2 else 3)

    # ------------------------------------------------------------ the door
    for y in range(DY0, FOOT + 1):
        img[y, DX0 - 2] = c("siding", 5)
        img[y, DX0 - 1] = c("siding", 2)
        img[y, DX1 + 1] = c("siding", 3)
        img[y, DX1 + 2] = c("siding", 1)
    ix0, ix1 = DX0, DX1
    for y in range(DY0, FOOT + 1):
        for x in range(ix0, ix1 + 1):
            k = (x - ix0) % 4
            s = 3 if k in (1, 2) else 4 if k == 3 else 1
            if k == 1 and y % 7 == 3:
                s = 2
            if y < DY0 + 2:
                s -= 1
            if x == ix0:
                s = 0
            if x == ix1:
                s = min(s, 2)
            img[y, x] = c("siding", s)
    for hy in (DY0 + 5, FOOT - 6):  # strap hinges ending in a leaf (the cottage's)
        img[hy, ix0:ix0 + 8] = c("stone", 1)
        img[hy - 1, ix0:ix0 + 7] = c("stone", 3)
        img[hy - 1, ix0 + 8] = c("stone", 1)
        img[hy, ix0 + 8] = c("stone", 3)
        img[hy + 1, ix0 + 8] = c("stone", 1)
        img[hy, ix0 + 9] = c("stone", 0)
    img[DY0 + 15:DY0 + 18, ix0 + 1:ix1] = c("siding", 2)  # a ledge board across
    img[DY0 + 15, ix0 + 1:ix1] = c("siding", 5)
    rx, ry = ix1 - 3, (DY0 + FOOT) // 2 + 2
    for dx, dy, s in ((0, -1, 2), (-1, 0, 1), (1, 0, 1), (0, 1, 1), (0, 0, 3)):
        img[ry + dy, rx + dx] = c("stone", s)
    img[ry, rx] = c("siding", 1)
    for y in range(FOOT + 1, H):  # the doorstep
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

    # ------------------------------------------------------------ the hen hatch and ramp
    for y in range(HY0 - 9, HY0 - 1):  # the slide door, raised, in its grooves
        for x in range(HX0, HX1 + 1):
            img[y, x] = c("siding", 4 if x == HX0 else 2 if x == HX1 else 3 if (x - HX0) % 3 else 2)
        img[y, HX0 - 1] = c("siding", 1)
        img[y, HX1 + 1] = c("siding", 1)
    img[HY0 - 10, HX0 - 1:HX1 + 2] = c("siding", 5)
    img[HY0 - 2, HX0:HX1 + 1] = c("siding", 1)
    for y in range(HY0, HY1 + 1):
        for x in range(HX0 - 1, HX1 + 2):
            edge = x in (HX0 - 1, HX1 + 1) or y == HY0
            arch = y == HY0 + 1 and x in (HX0, HX1)
            img[y, x] = c("siding", 5 if x == HX0 - 1 else 2) if edge or arch else c("void", 0)
        img[y, HX1 + 1] = c("siding", 1)
    for x in range(HX0 - 1, HX1 + 2):
        img[HY1 + 1, x] = c("siding", 4)  # the sill
    # the ramp: a cleated plank from the sill down to the right, onto the ground by the pen
    for k in range(0, 15):
        x0 = HX0 + 2 + k
        y = HY1 + 2 + int(k * 0.62)
        for t in range(3):
            if 0 <= y + t < H and x0 < W:
                img[y + t, x0] = c("siding", 4 if t == 0 else 3 if t == 1 else 1)
        if k % 3 == 1:
            img[y, x0] = c("siding", 6)
            img[y - 1, x0] = c("siding", 2)

    # ------------------------------------------------------------ the roof: thatch planes
    rn = noise(W, H, 9, 11) - 0.5
    for y in range(H):
        for x in range(W):
            if not plane[y, x]:
                continue
            left = x < APX
            dist = abs(x + 0.5 - APX) / (APX - RL)  # 0 at the ridge, 1 at the eave side
            v = (4.3 if left else 2.9) + 0.6 * rn[y, x]
            v -= 1.4 * max(0.0, dist - 0.78) / 0.22
            # straw along the slope: streaks on lines parallel to the rake
            k = (EAVE_Y - APEX_Y) / (APX - RL)
            sid_ = int(round(y + k * x)) if left else int(round(y - k * (x - RR)))
            v += 0.5 * (h2(sid_, (x // 3), 5) - 0.5)
            img[y, x] = c("thatch", q(v, x, y))
    # courses: lines of equal height on the planes run along the ridge (vertical on screen)
    for cx in (6, 12, 19, 26, 38, 45, 52, 58):
        for y in range(H):
            if plane[y, cx] and h2(cx, y // 3, 7) > 0.15:
                img[y, cx] = c("thatch", px.STEP_OF[img[y, cx]] - 1)
                toward = cx + (1 if cx < APX else -1)
                if plane[y, toward]:
                    img[y, toward] = c("thatch", px.STEP_OF[img[y, toward]] + 1)
    # moss low on the shaded side
    for mx, my, r in ((56, 40, 1.8), (8, 44, 1.4), (50, 26, 1.3)):
        for y in range(int(my - r), int(my + r) + 1):
            for x in range(int(mx - r * 1.6), int(mx + r * 1.6) + 1):
                if plane[y, x]:
                    e = ((x - mx) / (r * 1.6)) ** 2 + ((y - my) / r) ** 2
                    if e < 1 and (e < 0.55 or h2(x, y, 41) > 0.5):
                        img[y, x] = c("leaf", 3 if y < my and x < mx else 2)
    # the ridge: a block cut band of newer straw with hazel liggers and spar pegs
    ridge_top = int(round(rake(APX))) - VERGE - DEPTH
    ridge_bot = int(round(rake(APX))) - VERGE
    for y in range(ridge_top, ridge_bot + 1):
        for x in range(APX - 4, APX + 4):
            if not roof[y, x]:
                continue
            s = 6 if x < APX else 5
            if x in (APX - 4, APX + 3):
                s = 2 + (1 if (y // 4) % 2 else 0)
            img[y, x] = c("thatch", s)
        img[y, APX - 2] = c("bark", 3 if y % 3 else 2)
        img[y, APX + 1] = c("bark", 2 if y % 3 else 1)
        if y % 6 == 2:
            img[y, APX - 1:APX + 1] = c("bark", 4)
    for y in range(ridge_top, ridge_bot + 1):  # the scalloped edge where the ridge meets the planes
        sc = (y - ridge_top) % 6
        if sc in (2, 3):
            if plane[y, APX - 5]:
                img[y, APX - 5] = c("thatch", 2)
            if plane[y, APX + 4]:
                img[y, APX + 4] = c("thatch", 1)
    # the verge lip: a thick rounded front edge of cut straw, lit on top
    for x in range(RL, RR + 1):
        col = np.nonzero(verge[:, x])[0]
        if not len(col):
            continue
        bottom = col.max()
        sh = -1 if x >= APX + 8 else 0
        for d, s in ((0, 0), (1, 2), (2, 3), (3, 4 + (x % 2)), (4, 5), (5, 6)):
            y = bottom - d
            if verge[y, x]:
                img[y, x] = c("thatch", s + (sh if d > 0 else 0))
        if h2(x, 0, 51) < 0.4 and verge[bottom - 2, x]:
            img[bottom - 2, x] = c("thatch", 2 + sh)  # butt ends
    # the carved bargeboard just under the verge, with drops, and a pendant at the apex
    for x in range(WL - 1, WR + 2):
        yb = int(round(rake(x)))
        for t, s in ((1, 4), (2, 2)):
            y = yb + t
            img[y, x] = c("siding", s if x < APX else s - 1)
        if x % 4 == 0:
            img[yb + 3, x] = c("siding", 2 if x < APX else 1)
    for y in range(int(round(rake(APX))) + 1, int(round(rake(APX))) + 8):
        img[y, APX - 1] = c("siding", 4)
        img[y, APX] = c("siding", 2)
    img[int(round(rake(APX))) + 8, APX - 1:APX + 1] = c("siding", 1)
    img[int(round(rake(APX))) + 5, APX - 2] = c("siding", 3)
    img[int(round(rake(APX))) + 5, APX + 1] = c("siding", 1)

    # ------------------------------------------------------------ the round vent in the gable
    vx, vy, vr = VENT
    for y in range(vy - vr - 1, vy + vr + 2):
        for x in range(vx - vr - 1, vx + vr + 2):
            d = np.hypot(x - vx, y - vy)
            if d <= vr - 1.2:
                img[y, x] = c("void", 0)
            elif d <= vr + 0.5:
                lit = (x - vx) + (y - vy) < 0
                img[y, x] = c("siding", 4 if lit else 2)
    img[vy, vx - vr + 1:vx + vr] = c("siding", 3)  # a perch bar across
    img[vy + 1, vx - vr + 1:vx + vr] = c("siding", 1)

    # ------------------------------------------------------------ the pen
    floor = np.zeros((H, W), bool)
    floor[PEN_BACK + 6:PEN_FRONT + 2, PL:PR - 2] = True
    fn = noise(W, H, 4, 61)
    for y in range(H):
        for x in range(W):
            if floor[y, x]:
                v = 2.6 + 0.8 * (fn[y, x] - 0.5) + (0.4 if y > PEN_BACK + 10 else 0)
                img[y, x] = c("dirt", qs(v, x, y))
                if h2(x, y, 62) > 0.72 or (h2(x // 2, y, 63) > 0.8):
                    img[y, x] = c("thatch", 5 if h2(x, y, 64) > 0.5 else 3)
    # the shadow of the house and back hurdle on the floor
    for y in range(PEN_BACK + 6, PEN_FRONT + 2):
        img[y, PL] = c("dirt", 1)
        img[y, PL + 1] = c("dirt", 2)
    img[PEN_BACK + 6, PL:PR - 2] = c("dirt", 1)
    # a small oak trough on the pen floor
    for y in range(PEN_BACK + 12, PEN_BACK + 16):
        for x in range(70, 82):
            img[y, x] = c("siding", 4 if y == PEN_BACK + 12 else 1 if y == PEN_BACK + 15 else 3)
    img[PEN_BACK + 13, 71:81] = c("siding", 1)
    fence = np.zeros((H, W), bool)

    def hurdle(x0, x1, top, foot):
        """A woven hazel hurdle: stakes every 5, rods over and under, a top binding."""
        for y in range(top, foot + 1):
            for x in range(x0, x1 + 1):
                row = (y - top) // 2
                over = ((x // 5) + row) % 2 == 0
                s = 4 if over and (y - top) % 2 == 0 else 3 if over else 2
                if (y - top) % 2 == 1 and not over:
                    s = 1
                img[y, x] = c("bark", s)
                fence[y, x] = True
        for x in range(x0, x1 + 1):
            img[top, x] = c("bark", 5 if x % 3 else 4)
        for sx in range(x0 + 2, x1, 5):
            for y in range(top - 2, foot + 1):
                img[y, sx] = c("bark", 4 if y < top else 3)
                fence[y, sx] = True
            img[top - 2, sx] = c("bark", 5)

    hurdle(PL, PR - 3, PEN_BACK, PEN_BACK + 5)          # the back, small (further away)
    for y in range(PEN_BACK - 1, PEN_FOOT + 1):         # the right side, seen edge on
        for x in range(PR - 2, PR + 1):
            img[y, x] = c("bark", 4 if x == PR - 2 else 2 if x == PR - 1 else 1)
            fence[y, x] = True
        if y % 3 == 0:
            img[y, PR - 1] = c("bark", 3)
    img[PEN_BACK - 3:PEN_BACK - 1, PR - 1] = c("bark", 5)
    fence[PEN_BACK - 3:PEN_BACK - 1, PR - 1] = True
    hurdle(PL, PR, PEN_FRONT, PEN_FOOT)                 # the front, knee high

    # ------------------------------------------------------------ outline
    op = img > 0
    pad = np.pad(op, 1)
    edge = op & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    for y, x in zip(*np.nonzero(edge)):
        img[y, x] = c(px.RAMP_OF[img[y, x]], 0)
    # a dark line where the verge's lip meets the gable, the house meets the pen
    for x in range(RL, RR + 1):
        col = np.nonzero(verge[:, x])[0]
        if len(col):
            img[col.max(), x] = c("thatch", 0)
    return img, fence, floor


def snow(a, fence, floor):
    """Snow as shape: a blanket on the roof planes and the ridge (lawn 7 on the lit plane, 5 on
    the shaded one, a ragged lower edge at the eave sides), a broken lip on the verge's top, caps
    on the hurdles, the stakes, the plinth ledge and the hatch ramp, the pen floor snowed over
    with a few tufts of straw showing. Snow is on the lawn ramp (white in home-winter)."""
    out = a.copy()
    step = lambda x, y: px.STEP_OF[a[y, x]] if a[y, x] else 0
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < H and 0 <= x < W and a[y, x] else None
    for y in range(H):
        for x in range(W):
            if not plane[y, x] or step(x, y) == 0 or ramp(x, y) not in ("thatch", "leaf", "bark"):
                continue
            dist = abs(x + 0.5 - APX) / (APX - RL)
            bottom = int(round(rake(x))) - VERGE
            ragged = 0.9 - 0.06 * h2(x, 0, 81) * 2
            if dist > ragged and y > bottom - 4 - int(3 * h2(x, 1, 82)):
                continue
            left = x < APX
            v = 7 if left else 5
            if not left and abs(x - APX) < 8 and (x + y) % 2 == 0:
                v = 7
            if dist > 0.82:
                v = 5 if left else 3
            out[y, x] = c("lawn", v)
    # the verge: a lip on its top, in runs
    x = RL
    while x <= RR:
        run = 3 + int(5 * h2(x, 2, 83))
        if h2(x, 3, 84) < 0.7:
            for xx in range(x, min(RR + 1, x + run)):
                col = np.nonzero(verge[:, xx])[0]
                if not len(col):
                    continue
                t = col.min()
                for d in range(2 + (1 if xx % 4 == 1 else 0)):
                    if verge[t + d, xx] and step(xx, t + d) > 0:
                        out[t + d, xx] = c("lawn", 7 if d == 0 else 5)
        x += run
    # caps: hurdles and stakes, the plinth ledge, the hatch ramp and sill, the trough rim
    for y in range(1, H):
        for x in range(W):
            r = ramp(x, y)
            if r is None or ramp(x, y - 1) == r:
                continue
            capped = (fence[y, x] and r == "bark") or (r == "stone" and y == PLINTH and not DX0 - 2 <= x <= DX1 + 2) \
                or (r == "siding" and ((y > HY1 and x >= HX0) or (y == PEN_BACK + 12 and floor[y, x])))
            if not capped:
                continue
            if step(x, y) == 0 and ramp(x, y - 1) is None:
                out[y - 1, x] = c("lawn", 7)
                out[y, x] = c("lawn", 5)
            else:
                out[y, x] = c("lawn", 7)
                if ramp(x, y + 1) == r:
                    out[y + 1, x] = c("lawn", 5)
    # the pen floor under snow, the shadow side kept darker
    for y in range(H):
        for x in range(W):
            if floor[y, x] and not fence[y, x] and px.RAMP_OF[out[y, x]] in ("dirt", "thatch"):
                if h2(x // 2, y // 2, 85) > 0.9:
                    continue
                out[y, x] = c("lawn", 5 if x <= PL + 1 or y <= PEN_BACK + 8 else 7)
    return out


a, fence, floor = build(False)
px.write_indexed(a, os.path.join(HERE, "coop.png"))
px.write_indexed(snow(build(True)[0], fence, floor), os.path.join(HERE, "coop-winter.png"))
print("wrote coop and coop-winter", a.shape)
