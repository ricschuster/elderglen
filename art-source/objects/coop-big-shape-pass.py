#!/usr/bin/env python3
"""coop-big-shape-pass: the F2b shape pass on the big coop (note 137), reproducible.

Reads the F2a seed PNG (objects/coop-big.png as the frozen seed wrote it, kept as
build/coop-big-f2a.png, so a rerun is deterministic) and redraws at shape level. Afterwards the
PNGs are the source; coop-big-seed.py is frozen. Size 96 by 100, anchor (48, 99), footprint,
door opening (x 17 to 31, rows 63 to 95) and the hatch spot are unchanged.

  1. Mass: the main roof gets a heavier verge (6 px of stacked shingle ends over a deeper
     bargeboard), eave ends that thicken and drop, a lit back rim, a wide oak ridge capping
     standing a row proud with a taller turned finial; the lean-to is raised and gets a real
     roof: a thick front edge (shingle ends over a fascia board), a 2 px overhang at its low
     end, and the high end tucked under the main eave behind a stepped lead flashing.
  2. Shingles: courses along the eaves with wandering joints and widths, one value per
     shingle (no dither), a soft fall-off toward the eaves, a few proud or newer shingles.
  3. Lean-to: see 1.  4. Hatch: a solid cleated plank ramp, as the base coop.
  5. Two clear egg flaps (in place of three) under the rail, each two boards with a strap.
  6. The window drawn as the cottage's: dark frame and dark glass with single glints, a
     reveal shadow above, a light sill line below.
  7. Trodden earth with a ragged edge and a little straw before the lean-to.
  8. Winter: snow lumps on both planes, a ragged edge with the eave courses showing, snow on
     the ridge capping and finial, a rounded lip with drips on the verge, snow on the lean-to,
     caps on the ledges, a snow yard with hen tracks.

Run from art-source/:  python3 objects/coop-big-shape-pass.py
"""
import os
import random
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

I = px.INDEX_OF
W, H = 96, 100
SEED_COPY = os.path.join(HERE, "..", "build", "coop-big-f2a.png")
SRC = os.path.join(HERE, "coop-big.png")

RL, RR, APX = 0, 74, 37
EAVE_Y, APEX_Y = 62, 28
WL, WR, PLATE, FOOT, PLINTH = 4, 70, 61, 95, 89
DX0, DX1 = 17, 31
HX0, HX1, HY0, HY1 = 53, 60, 80, 87
VERGE = 6
LX0, LX1, LWR = 71, 95, 93     # lean-to: roof from x 71 (under the main eave) to 95, wall to 93
LD = 9                         # the lean-to plane's depth above its front edge
FLAPS = ((75, 82), (85, 92))
FY0, FY1 = 79, 86


def c(ramp, s):
    top = max(k for (r, k) in I if r == ramp)
    return I[(ramp, int(min(top, max(0, s))))]


def rs(v):
    return px.RAMP_OF[v] if v else None


def st(v):
    return px.STEP_OF[v]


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


def smooth1(n, cell, salt):
    g = [h2(i, 0, salt) for i in range(n // cell + 3)]
    out = []
    for x in range(n):
        i, f = divmod(x, cell)
        f = f / cell
        f = f * f * (3 - 2 * f)
        out.append(g[i] * (1 - f) + g[i + 1] * f)
    return out


def rake0(x):
    return EAVE_Y - (EAVE_Y - APEX_Y) * (1 - abs(x + 0.5 - APX) / (APX - RL))


def kick(x):
    dend = min(x - RL, RR - x)
    return {0: 3, 1: 3, 2: 2, 3: 2, 4: 1, 5: 1}.get(dend, 0)


def rk(x):
    """The new verge's underside row (the seed's rake, dropping at the eave ends)."""
    return int(round(rake0(x))) + kick(x)


def top(x):
    """The roof plane's top silhouette (the back verge), as the seed."""
    return int(round(rake0(x))) - 27


def le(x):
    """The lean-to's front edge row (the fascia's top), high by the house, falling right."""
    return 65 + int(round((x - LX0) * 6 / (LX1 - LX0)))


# ================================================================= shingle field
class Field:
    """Oak shingles in courses along an eave. d: columns from the high side toward the eave.
    Courses 3 to 5 wide with wandering edges, shingles 3 to 6 long, one value each."""

    def __init__(self, salt, n=14):
        r = random.Random(salt)
        self.B = [0]
        for _ in range(n):
            self.B.append(self.B[-1] + r.choice((3, 4, 4, 4, 5, 5)))
        self.wob = [smooth1(H, r.choice((8, 9, 11)), salt * 31 + k) for k in range(n + 1)]
        self.joints = []
        self.tone = []
        for k in range(n):
            js, y = [], -r.randint(0, 5)
            while y < H + 6:
                js.append(y)
                y += r.choice((4, 5, 6, 6, 7, 8))
            self.joints.append(js)
            self.tone.append([(r.random(), r.random(), r.random(), r.random()) for _ in js])
        self.n = n

    def edge(self, k, y):
        if k == 0:
            return 0
        w = self.wob[k][min(H - 1, max(0, y))]
        return self.B[k] + (1 if w > 0.78 else -1 if w < 0.16 else 0)

    def at(self, d, y):
        """(course, p, width, shingle index, first row of the shingle)."""
        for k in range(self.n):
            a, b = self.edge(k, y), self.edge(k + 1, y)
            if a <= d < b:
                js = self.joints[k]
                j = max(i for i, jy in enumerate(js) if jy <= y)
                return k, d - a, b - a, j, js[j]
        return self.n - 1, 0, 4, 0, 0


def erode_dist(mask, cap=8):
    """Distance (1..cap) of each True pixel to the nearest False pixel (4 neighbours)."""
    d = np.zeros(mask.shape, int)
    cur = mask.copy()
    for k in range(1, cap + 1):
        d[cur] = k
        p = np.pad(cur, 1)
        cur = cur & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    return d


def draw_plane(img, mask, dfun, dmax, base, lit, f, salt, fall=0.9, outer=None, rim=0.9):
    """Paint a shingle plane: dfun(x) the distance from the high side. The value is one per
    shingle: lighter by the ridge, falling toward the eave and the silhouette (outer)."""
    blot = noise(W, H, 9, salt) - 0.5
    ed = erode_dist(outer if outer is not None else mask, 6)
    for y, x in zip(*np.nonzero(mask)):
        d = dfun(x)
        k, p, w, j, jy = f.at(d, y)
        t = f.tone[k][j]
        u = min(1.0, d / dmax)
        v = base + 0.3 * (1 - u) ** 2 - fall * max(0.0, (u - 0.62) / 0.38) ** 1.4
        cy = min(H - 1, jy + 2)
        if outer is not None and outer[cy, x]:
            v -= rim * max(0.0, 1 - (ed[cy, x] - 0.5) / 4.0)
        v += 0.35 * blot[min(H - 1, jy + 2), x] + (0.6 if t[0] > 0.93 else -0.6 if t[0] < 0.07 else 0)
        sv = int(round(v))
        newer = t[1] > 0.97
        proud_above = False
        if p == 0 and k > 0:                              # the shingle up the slope sticks out?
            kk, pp, ww, jj, _ = f.at(d - 1, y)
            proud_above = f.tone[kk][jj][2] > 0.9
        if p == 0 and not proud_above:
            s = sv - 1                                    # the shadow under the butt above
        elif p == 0 and proud_above:
            s = sv + (1 if lit else 0)                    # a proud butt, one px out of line
        elif p == 1 and proud_above:
            s = sv - 1
        elif y == jy and 0 < p < min(3, w - 1) and t[3] > 0.3:
            s = sv - 1                                    # the joint, a short tick; some closed
        elif lit and p == w - 1 and t[3] > 0.5:
            s = sv + 1                                    # the butt face catching the light
        else:
            s = sv
        if newer:
            img[y, x] = c("siding", max(2, min(4, s + 1)))
        else:
            img[y, x] = c("timber", max(1, min(4, s)))


# ================================================================= the build
def limewash_fill(img, mask, x_lo, x_hi, dark=0.0):
    mott = noise(W, H, 5, 4) - 0.5
    bulge = noise(W, H, 13, 3) - 0.5
    for y, x in zip(*np.nonzero(mask)):
        u = (x - x_lo) / max(1, x_hi - x_lo)
        v = 5.0 + 2.4 * (bulge[y, max(0, x - 2)] - bulge[y, min(W - 1, x + 2)]) + 0.35 * mott[y, x]
        v -= 0.7 * u + dark
        if x - x_lo < 2:
            v += 0.6
        f = np.floor(v)
        img[y, x] = c("limewash", int(f) + (1 if v - f > 0.5 else 0))


def oak_h(img, x0, x1, y0, y1):
    for x in range(x0, x1 + 1):
        img[y0, x] = c("siding", 5)
        for y in range(y0 + 1, y1):
            img[y, x] = c("siding", 3)
        img[y1, x] = c("siding", 1)


def oak_v(img, x0, x1, y0, y1):
    for y in range(y0, y1 + 1):
        img[y, x0] = c("siding", 5)
        for x in range(x0 + 1, x1):
            img[y, x] = c("siding", 3)
        img[y, x1] = c("siding", 1)


def build(seed):
    img = seed.copy()
    # ---------------------------------------------------------- clear the seed's roofs
    for x in range(RL, RR + 1):
        img[0:int(round(rake0(x))) + 5, x] = 0
    img[29:41, 35:39] = 0                                  # the old pendant
    for x in range(LX0 - 1, W):
        img[0:FOOT - 6, x] = 0 if x > WR + 1 else img[0:FOOT - 6, x]
    for x in range(WR + 2, W):                             # lean-to wall, flaps, rails
        img[0:PLINTH - 2, x] = 0

    # ---------------------------------------------------------- walls refilled
    gable = np.zeros((H, W), bool)
    for x in range(WL, WR + 1):
        for y in range(rk(x) + 1, PLATE - 1):
            if img[y, x] == 0:
                gable[y, x] = True
    limewash_fill(img, gable, WL, WR)
    lwall = np.zeros((H, W), bool)
    for x in range(WR + 2, LWR + 1):
        lwall[le(x) + 1:PLINTH - 2, x] = True
    limewash_fill(img, lwall, LX0, LWR, 0.5)

    # ---------------------------------------------------------- the lean-to
    lplane = np.zeros((H, W), bool)
    for x in range(LX0, LX1 + 1):
        lplane[le(x) - 3 - LD:le(x) - 3, x] = True
    lplane[le(LX1) - 3 - LD, LX1] = False
    f = Field(17, 8)
    lsil = lplane.copy()
    for x in range(LX0, LX1 + 1):
        lsil[le(x) - 3:le(x) + 1, x] = True
    lsil[:, :RR + 1] = True
    draw_plane(img, lplane, lambda x: x - LX0, LX1 - LX0, 2.9, True, f, 21, 0.8, lsil & (lplane | (np.arange(H)[:, None] > 60)), 0.8)
    for x in range(LX0, LX1 + 1):
        e = le(x)
        t0 = e - 3 - LD
        img[t0, x] = c("timber", 3 if x % 5 else 2)                # the back rim
        img[e - 3, x] = c("timber", 4)                             # the front edge: shingle ends
        img[e - 2, x] = c("timber", 1 if x % 4 == 2 else 3)
        img[e - 1, x] = c("timber", 2)
        img[e, x] = c("siding", 5 if x < LX1 else 3)               # the fascia board
        img[e + 1, x] = c("siding", 3)
        img[e + 2, x] = c("siding", 1)
        if x <= LWR:
            img[e + 3, x] = c("limewash", 1)                       # its shadow on the wall
            img[e + 4, x] = c("limewash", 2)
    for y in range(le(LX1) - 3 - LD + 1, le(LX1) + 3):             # the low eave end, 2 px proud
        img[y, LX1 - 1] = c("timber", 2 if y % 4 else 1)
    for y in range(le(LX1) + 3, PLINTH - 1):                       # under the overhang
        img[y, LX1 - 1:LX1 + 1] = 0
    # the tuck: the main eave's shadow and a stepped lead flashing against the house
    for x in range(RR + 1, RR + 4):
        for y in range(le(x) - 3 - LD + 1, le(x) - 3):
            dx = x - RR - 1
            step = (y - 52) % 3 == 0
            if dx == 0:
                img[y, x] = c("silver", 4 if step else 3)          # the lead dressed over the
            elif dx == 1:                                         # shingles, its edge stepping
                img[y, x] = c("silver", 2 if step else 3)
            elif step:
                img[y, x] = c("timber", 1)
    for x in range(RR + 1, RR + 9):                                # the eave's cast shadow
        for y in range(le(x) - 3 - LD + 1, le(x) - 3 - LD + 1 + max(0, 4 - (x - RR) // 2)):
            if rs(img[y, x]) == "timber":
                img[y, x] = c("timber", max(1, st(img[y, x]) - 1))
    # lean-to frame: a stud by the house, a stud between the flaps, the corner post, the rails
    oak_v(img, WR + 2, WR + 3, le(WR + 2) + 3, PLINTH - 2)
    oak_v(img, 83, 84, le(83) + 3, PLINTH - 2)
    oak_v(img, LWR - 1, LWR + 1, le(LWR) + 3, PLINTH - 2)
    img[le(LWR) + 3:PLINTH - 1, LWR + 1] = c("siding", 1)
    oak_h(img, WR + 2, LWR + 1, FY0 - 2, FY0 - 1)
    oak_h(img, WR + 2, LWR + 1, PLINTH - 2, PLINTH - 1)
    for fx0, fx1 in FLAPS:                                         # two egg flaps
        for y in range(FY0, FY1 + 1):
            for x in range(fx0, fx1 + 1):
                k = x - fx0
                s = {0: 5, 3: 2, 4: 5, 7: 1}.get(k, 4 if k in (1, 5) else 3)
                if y == FY1:
                    s = min(s, 1)
                if y == FY0 and k not in (3, 7):
                    s = max(s, 4)
                img[y, x] = c("siding", s)
        img[FY0 + 1, fx0:fx0 + 5] = c("stone", 3)                   # a strap hinge
        img[FY0 + 2, fx0:fx0 + 5] = c("stone", 1)
        img[FY0 + 1, fx0 + 5] = c("stone", 1)
        mx = (fx0 + fx1) // 2
        img[FY1 - 2, mx] = c("stone", 4)                              # a turn button
        img[FY1 - 1, mx] = c("stone", 1)

    # ---------------------------------------------------------- the main roof planes
    plane = np.zeros((H, W), bool)
    for x in range(RL, RR + 1):
        plane[max(0, top(x)):rk(x) - VERGE + 1, x] = True
    for x in (RL, RR):
        plane[top(x):top(x) + 2, x] = False
    fl, fr = Field(3, 12), Field(5, 12)
    left = plane.copy()
    left[:, APX - 3:] = False
    right = plane.copy()
    right[:, :APX + 4] = False
    sil = np.zeros((H, W), bool)
    for x in range(RL, RR + 1):
        sil[max(0, top(x)):rk(x) + 1, x] = True
    draw_plane(img, left, lambda x: APX - 4 - x, APX - 4 - RL, 3.0, True, fl, 31, 1.3, sil, 1.0)
    draw_plane(img, right, lambda x: x - APX - 4, RR - APX - 4, 2.3, False, fr, 33, 1.2, sil, 0.8)
    for y in range(H):                                     # the eave course: heavier, lit on the left
        for x, s in ((RL + 1, 4), (RL + 2, 3), (RR - 1, 1), (RR - 2, 2)):
            if plane[y, x] and plane[y, x - 1 if x < APX else x + 1] and y > top(x) + 1:
                if (y + (3 if x < APX else 1)) % 5 == 0:
                    s = 2 if x < APX else 1
                img[y, x] = c("timber", s)
    for x in range(RL + 2, RR - 1):                        # a lit rim along the back verge
        t = max(0, top(x))
        if plane[t, x] and abs(x - APX) > 4:
            img[t, x] = c("timber", 4 if x < APX else 3)
            if x < APX and x % 3 == 0 and plane[t + 1, x]:
                img[t + 1, x] = c("timber", 3)
    # the ridge capping: an oak board along the apex, lit on the left, its shadow on the right
    for y in range(1, rk(APX + 3) - VERGE + 1):
        for dx, s_ in ((-3, 1), (-2, 4), (-1, 5), (0, 4), (1, 3), (2, 2), (3, 1)):
            x = APX + dx
            if y > rk(x) - VERGE:
                continue
            if y >= top(x) or dx in (-1, 0, 1):
                img[y, x] = c("siding", s_)
        for dx in (4, 5):
            if plane[y, APX + dx]:
                img[y, APX + dx] = c("timber", 1 if dx == 4 else max(1, st(img[y, APX + dx]) - 1))
        if y % 9 == 6:
            img[y, APX - 2:APX + 3] = c("siding", 2)             # board joints
            img[y + 1, APX - 2:APX] = c("siding", 6)
    img[0, APX - 1:APX + 1] = c("siding", 0)
    # the front verge: 6 px of stacked shingle ends, thicker at the eave ends
    for x in range(RL, RR + 1):
        b = rk(x)
        lit = x < APX
        dend = min(x - RL, RR - x)
        bump = 1 if dend < 8 else 0
        rows = [(b, "timber", 0), (b - 1, "timber", 1), (b - 2, "timber", 2 if lit else 1),
                (b - 3, "timber", 3 if lit else 2), (b - 4, "timber", 3 if lit else 2),
                (b - 5, "timber", 4 if lit else 3)]
        if bump:
            rows.append((b - 6, "timber", 4 if lit else 3))
        for y, r, s in rows:
            img[y, x] = c(r, s)
        if x % 4 == (1 if lit else 2) and dend > 1:
            img[b - 3, x] = c("timber", 1)                         # the courses' ends
            img[b - 4, x] = c("timber", 2 if lit else 1)
    # the bargeboard: deeper, scalloped, from post to post
    for x in range(WL - 2, WR + 2):
        yb = rk(x)
        lit = x < APX
        for dy, sl, sd in ((1, 5, 4), (2, 4, 3), (3, 3, 2), (4, 1, 1)):
            img[yb + dy, x] = c("siding", sl if lit else sd)
        ph = x % 4
        if ph in (0, 1) and WL - 1 <= x <= WR + 1:
            img[yb + 5, x] = c("siding", 2 if lit else 1)
        if ph == 0 and WL - 1 <= x <= WR + 1:
            img[yb + 6, x] = c("siding", 1)
        for dy, s in ((5, 1), (6, 2), (7, 2)):                       # its shadow on the gable
            y = yb + dy
            if rs(img[y, x]) == "limewash" and y < PLATE - 1:
                img[y, x] = c("limewash", s)
    ay = rk(APX)
    for y in range(ay + 1, ay + 13):                                # the apex pendant
        img[y, APX - 1] = c("siding", 5)
        img[y, APX] = c("siding", 2)
    for y in (ay + 6, ay + 9):
        img[y, APX - 2] = c("siding", 4)
        img[y, APX + 1] = c("siding", 1)
    img[ay + 12, APX - 1:APX + 1] = c("siding", 1)
    img[ay + 1:ay + 4, APX - 2] = c("siding", 4)                    # a boss at the apex
    img[ay + 1:ay + 4, APX + 1] = c("siding", 2)
    # the finial: a turned post over the front apex, outlined against the capping
    fy = ay - VERGE
    prof = ((-2, 2), (-1, 1), (-2, 2), (-2, 2), (-1, 1), (-1, 1), (-2, 2), (-1, 1))
    for k, (a0, a1) in enumerate(prof):
        y = fy - k
        img[y, APX + a0 - 1] = c("siding", 0)
        img[y, APX + a1] = c("siding", 0)
        for x in range(APX + a0, APX + a1):
            img[y, x] = c("siding", 6 if x == APX + a0 else 2 if x == APX + a1 - 1 else 4)
    img[fy - len(prof), APX - 1:APX + 1] = c("siding", 0)

    # ---------------------------------------------------------- the window (as the cottage's)
    x0, x1, y0, y1 = 51, 61, 66, 74
    img[y0 - 2, x0:x1 + 1] = c("limewash", 2)
    img[y0 - 1, x0:x1 + 1] = c("limewash", 1)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == y0:
                img[y, x] = c("limewash", 0)
            elif x == x0 + 1 or y == y0 + 1:
                img[y, x] = c("siding", 1)
            elif x == x1 - 1:
                img[y, x] = c("siding", 3)
            elif y == y1 - 1:
                img[y, x] = c("siding", 4)
            elif y == y1:
                img[y, x] = c("siding", 2)
            elif x == 56 or y == 70:
                img[y, x] = c("siding", 2)
            else:
                img[y, x] = c("glass", 0 if y < 70 else 1)
    for gx, gy, g in ((54, 68, 3), (58, 68, 2), (53, 71, 2), (57, 71, 3)):
        img[gy, gx] = c("glass", g)
    img[y1 + 1, x0 - 1:x1 + 2] = c("limewash", 6)
    img[y1 + 2, x0 - 1:x1 + 2] = c("limewash", 3)

    # ---------------------------------------------------------- the hatch ramp
    for y in range(PLINTH, H):                     # clear the seed's stick ramp
        for x in range(HX0 + 1, WR + 2):
            if rs(img[y, x]) == "siding" and y > HY1 + 1:
                if y <= FOOT:
                    img[y, x] = img[y, x - 13]
                else:
                    img[y, x] = 0
    ramp_px = set()
    rx0, rx1 = HX0 - 1, 67
    for x in range(rx0, rx1 + 1):                   # a broad plank seen from above, 5 rows of face
        t = HY1 + 1 + int(round((x - rx0) * 6.0 / (rx1 - rx0)))
        for k, s_ in enumerate((4, 4, 3, 3, 3, 1)):
            y = t + k
            if y < H:
                img[y, x] = c("siding", s_)
                ramp_px.add((x, y))
        if (x - rx0) % 3 == 2 and rx0 + 1 < x < rx1 - 1:   # cleats across the plank
            for k in range(0, 5):
                if t + k < H:
                    img[t + k, x] = c("siding", 2 if k else 1)
                    img[t + k, x - 1] = c("siding", 5)
    for y in range(HY1 + 1, H):                     # the ends
        if (rx1, y) in ramp_px:
            img[y, rx1] = c("siding", 1)
        if (rx0, y) in ramp_px:
            img[y, rx0] = c("siding", 3)

    # ---------------------------------------------------------- the yard: trodden earth, straw
    edge = smooth1(W, 4, 77)
    for x in range(36, W):
        if DX0 - 2 <= x <= DX1 + 2:
            continue
        rows = 1 + int(round(edge[x] * 3.2))
        if x < 41:
            rows = min(rows, x - 37)
        for y in range(FOOT + 1, min(H, FOOT + 1 + rows)):
            if img[y, x] and (x, y) not in ramp_px:
                continue
            if (x, y) in ramp_px:
                continue
            s = 2 if y == FOOT + 1 else 3 if (x + y) % 7 and y < FOOT + rows else 4
            if y == FOOT + rows and h2(x, y, 5) > 0.5:
                s = 4
            img[y, x] = c("soil", s)
    for (sx, sy, n) in ((44, 97, 3), (49, 98, 2), (71, 97, 3), (78, 98, 2), (86, 97, 3),
                        (90, 98, 2), (69, 99, 2), (59, 99, 2)):
        for k in range(n):
            if img[sy, sx + k] and rs(img[sy, sx + k]) == "soil":
                img[sy, sx + k] = c("thatch", 6 if k == 0 else 5)

    # ---------------------------------------------------------- outline (not the yard)
    op = img > 0
    pad = np.pad(op, 1)
    e = op & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    for y, x in zip(*np.nonzero(e)):
        if rs(img[y, x]) in ("soil", "thatch") and y > FOOT:
            continue
        img[y, x] = c(rs(img[y, x]), 0)
    return img, plane, lplane


# ================================================================= winter
LUMPS = [  # (column, depth down the plane 0..1, rx, ry): rounded snow lumps
    (9, 0.45, 5, 3), (17, 0.3, 5, 2), (16, 0.75, 6, 3), (25, 0.55, 5, 3), (30, 0.2, 4, 2),
    (44, 0.3, 4, 2), (50, 0.65, 6, 3), (57, 0.3, 5, 2), (63, 0.6, 5, 3),
]


def snow(a, plane, lplane):
    out = a.copy()
    lumps = []
    for lx, fr, rx, ry in LUMPS:
        t, b = top(lx), rk(lx) - VERGE
        lumps.append((lx, t + fr * (b - t), rx, ry))
    rag = {}
    for y in range(H):
        for sd in (0, 1):
            rag[y, sd] = 8 + int(4 * h2(y // 2, sd, 81)) + (2 if h2(y // 3, 7 + sd, 82) > 0.75 else 0)
    for y, x in zip(*np.nonzero(plane)):
        if st(a[y, x]) == 0 and not (APX - 4 <= x <= APX + 3):
            continue
        lit = x < APX
        dend = min(x - RL, RR - x)
        if dend < rag[y, 0 if lit else 1] and y > top(x) + 1:
            if rs(a[y, x]) == "timber" and st(a[y, x]) >= 3:
                out[y, x] = c("timber", st(a[y, x]) - 1)   # wet and dull under the snow
            continue                                   # the eave courses show under a ragged edge
        v = 6 if lit else 4
        if y <= top(x) + 1 or (lit and x > APX - 9):
            v += 1
        for cx, cy, rx, ry in lumps:
            dd = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if dd < 1:
                if y < cy - 0.3 * ry:
                    v = 7 if lit else 6                # the lump's lit top
                elif y > cy + 0.2 * ry and dd > 0.3:
                    v = 2 if lit else 2                # its rounded underside
            elif 1 <= dd < 1.7 and y > cy + ry * 0.6 and abs(x - cx) < rx * 0.8:
                v = min(v, 3 if lit else 3)            # its soft shadow below
        out[y, x] = c("lawn", v)
    for y, x in zip(*np.nonzero(plane)):                   # the ragged edge's lower rim
        lit = x < APX
        inner = x + (1 if lit else -1)                     # the snow side of the ragged edge
        if rs(out[y, x]) != "lawn" and st(a[y, x]) > 0 and plane[y, inner] and \
                rs(out[y, inner]) == "lawn" and st(out[y, inner]) >= 4:
            out[y, x] = c("lawn", 3 if lit else 2)         # the edge's rounded rim
            o = x - 1 if lit else x + 1
            if plane[y, o] and h2(x, y, 83) > 0.75:
                out[y, o] = c("lawn", 3 if lit else 2)     # a lump hanging over the courses
            elif plane[y, o] and st(a[y, o]) > 0:
                out[y, o] = c("timber", max(1, st(a[y, o]) - 1))
    # the ridge capping and finial: snow on top, the oak showing at its shaded side
    for y in range(0, rk(APX) - VERGE + 1):
        for dx, s in ((-3, 7), (-2, 7), (-1, 7), (0, 6), (1, 5), (2, 3), (3, 2)):
            if rs(out[y, APX + dx]) in ("siding", "lawn"):
                out[y, APX + dx] = c("lawn", s)
        if y and rs(out[y, APX + 4]) == "lawn":
            out[y, APX + 4] = c("lawn", 2)                 # the capping's shadow on the snow
    ay = rk(APX)
    fy = ay - VERGE
    for k in (9, 8, 4, 3):
        out[fy - k, APX - 1] = c("lawn", 7)
        if k in (9, 4):
            out[fy - k, APX] = c("lawn", 6)
    # the verge's top: a rounded lip with drips
    for x in range(RL, RR + 1):
        b = rk(x) - VERGE
        if min(x - RL, RR - x) < 3:
            continue
        out[b, x] = c("lawn", 7 if x < APX else 6)
        out[b + 1, x] = c("lawn", 6 if x < APX else 5)
        if h2(x // 2, 3, 85) > 0.55:
            out[b + 2, x] = c("lawn", 5 if x < APX else 4)
            if h2(x, 4, 86) > 0.8:
                out[b + 3, x] = c("lawn", 4)
    # the lean-to roof
    for y, x in zip(*np.nonzero(lplane)):
        if st(a[y, x]) == 0:
            continue
        e = le(x)
        if x > LX1 - 3 - int(3 * h2(y, 1, 87)):
            continue
        if y >= e - 5 - int(3 * h2(x // 2, 2, 88)):
            continue                                       # the butt courses show below
        v = 6
        if x < RR + 4:
            v = 3
        if y == e - 3 - LD + 1:
            v = 7
        out[y, x] = c("lawn", v)
    for x in range(RR + 1, LX1 + 1):                       # the lean-to snow's rounded rim
        col = [y for y in range(H) if lplane[y, x] and rs(out[y, x]) == "lawn"]
        if col and lplane[col[-1] + 1, x]:
            out[col[-1] + 1, x] = c("lawn", 3 if h2(x, 1, 91) > 0.3 else 2)
    for x in range(LX0 + 4, LX1 - 1):                     # snow along the lean-to's edge
        e = le(x)
        out[e - 3, x] = c("lawn", 6)
        if h2(x // 3, 5, 89) > 0.5:
            out[e - 2, x] = c("lawn", 5)
    # ledges: plinth, window sill, hatch sill, ramp, rails
    for y in range(1, H):
        for x in range(W):
            r = rs(a[y, x])
            if r is None or rs(a[y - 1, x]) == r:
                continue
            capped = (r == "stone" and y == PLINTH and not DX0 - 2 <= x <= DX1 + 2) \
                or (r == "siding" and (y in (HY1 + 1, FY0 - 2, PLINTH - 2) and x > WR)) \
                or (r == "siding" and y == HY1 + 1 and HX0 - 1 <= x <= HX1 + 1) \
                or (r == "limewash" and y == 75 and 50 <= x <= 62) \
                or (r == "siding" and y > HY1 + 1 and HX0 <= x <= 68)
            if not capped:
                continue
            out[y, x] = c("lawn", 7)
            if rs(a[y + 1, x]) == r and y + 1 != PLINTH + 1 and h2(x, y, 90) > 0.4:
                out[y + 1, x] = c("lawn", 5)
    # the yard under snow: ragged, a blue grey band by the plinth, hen tracks
    for y in range(FOOT + 1, H):
        for x in range(W):
            if rs(a[y, x]) in ("soil", "thatch"):
                out[y, x] = c("lawn", 4 if y == FOOT + 1 else 6)
    for tx, ty in ((74, 97), (77, 98), (80, 97), (83, 98), (64, 99), (88, 97)):
        if rs(out[ty, tx]) == "lawn":
            out[ty, tx] = c("lawn", 3)
            if rs(out[ty, tx + 1]) == "lawn":
                out[ty, tx + 1] = c("lawn", 4)
    return out


if __name__ == "__main__":
    if not os.path.exists(SEED_COPY):
        shutil.copy(SRC, SEED_COPY)
    seed = px.read_indexed(SEED_COPY)
    a, plane, lplane = build(seed)
    px.write_indexed(a, SRC)
    px.write_indexed(snow(a, plane, lplane), os.path.join(HERE, "coop-big-winter.png"))
    print("wrote coop-big and coop-big-winter", a.shape)
