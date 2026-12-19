#!/usr/bin/env python3
"""hermit-tower-shape-pass: the O4 shape pass on Rosmarin's crooked tower (note 138), kept as a record.

Reuses the frozen seed's geometry (hermit-tower-seed.py: canvas 112 by 200, door centre x 56, foot
row 196, the leaning axis cx_of, hw_of, slope_of, the windows and the door) and redraws the parts
the coordinator's look named:
  1. a crooked cone: the axis bends further over in its upper third, concave flanks, slate courses
     of uneven depth that follow the bend, uneven slate feet, a few slipped and missing slates, a
     flared wavy eave with a lit lip and a dark underside overhanging the wall more, a bent finial;
  2. moss as moss: olive and yellow-green on the lit side, deeper green in shade (meadow and leaf
     ramps in summer, the needle ramp in winter), soft patches from a smooth noise field that
     gather in the joints, on the band tops, at the foot and on the shaded side;
  3. a lean-to herb garden: a short bark shingle roof on two rough poles against the tower, a
     wattle back in shade, drying bunches under the eave, a low mossy rubble wall, the bed in front;
  4. calm herbs (grey-green silver, olive meadow, leaf) with a few lavender, white and yellow dots;
  5. four larger bottles right of the door: green glass, amber, a corked clay jar, a small blue vial;
  6. clear one pixel steps and bulges in the tower's outline (course offsets set by hand);
  7. winter follows: snow on the course lips and the eave in broken lengths, the lean-to roof,
     the sills, the bands (broken), the rubble wall and the bottles; moss on the needle ramp.
Run from the repo root:  python3 art-source/objects/hermit-tower-shape-pass.py
The PNGs it writes are the source after this pass; later fixes go on the PNGs by hand.
"""
import importlib.util
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("tower_seed", os.path.join(HERE, "hermit-tower-seed.py"))
seed = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(seed)  # the seed is frozen; imported for its geometry only

px, mb, I, RA, ST = seed.px, seed.mb, seed.I, seed.RA, seed.ST
W, H, BASE, TOP = seed.W, seed.H, seed.BASE, seed.TOP
cx_of, hw_of, slope_of = seed.cx_of, seed.hw_of, seed.slope_of
S7, S6, S5 = seed.S7, seed.S6, seed.S5
WINTER = False
MOSS_S = [("leaf", 1), ("leaf", 2), ("leaf", 3), ("meadow", 3), ("meadow", 4), ("meadow", 5)]
MOSS_W = [("needle", 1), ("needle", 2), ("needle", 3), ("needle", 4), ("needle", 5), ("needle", 6)]


def moss_put(c, x, y, s):
    r, k = (MOSS_W if WINTER else MOSS_S)[max(0, min(5, s))]
    c.put(x, y, r, k)


def noise(seed_, cell, w=W, h=H):
    """A smooth value noise field in 0..1 (bilinear over a coarse random grid)."""
    rng = np.random.default_rng(seed_)
    gw, gh = w // cell + 2, h // cell + 2
    g = rng.random((gh, gw))
    ys, xs = np.mgrid[0:h, 0:w] / cell
    x0, y0 = xs.astype(int), ys.astype(int)
    fx, fy = xs - x0, ys - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx
    b = g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx
    return a * (1 - fy) + b * fy


# ---- the tower: the seed's courses with hand set steps in the outline -------------------------
STEPS = {1: (0, 1), 2: (1, 1), 3: (-1, 0), 4: (0, -1), 5: (1, 1), 6: (0, 0), 8: (-1, 1), 9: (1, 2),
         10: (0, 1), 11: (-1, -1), 12: (1, 0), 13: (0, 2), 15: (-1, 1), 16: (1, 2), 17: (0, 0), 18: (-2, -1),
         19: (-1, 1), 20: (0, 0)}


def tower(c, rng):
    bounds, u = [0.0], 0.0
    while u < BASE - TOP + 12:
        u += float(rng.choice((5, 6, 6, 7, 7, 8)))
        bounds.append(u)
    bounds = np.array(bounds)
    nk = len(bounds)
    bands = {7, 14}
    tones = rng.choice((0, 0, 0, -1, -1, 1), (nk, 40))
    chips = rng.random((nk, 40)) < 0.12
    offs = rng.integers(0, 9, nk)
    widths = [np.cumsum(rng.choice((6, 7, 8, 9, 10, 12, 13), 40)) - o for o in offs]
    wall = np.zeros((H, W), bool)
    band_top = np.zeros((H, W), bool)
    joint_m = np.zeros((H, W), bool)
    for y in range(TOP, BASE + 1):
        cx, hw, s = cx_of(y), hw_of(y), slope_of(y)
        prev_bi = None
        for x in range(W):
            uu = (BASE - y) + s * (x - cx)
            k = max(0, min(nk - 2, int(np.searchsorted(bounds, uu, side="right")) - 1))
            ex = 2 if k in bands else 0
            dl, dr = STEPS.get(k, (0, 0))
            l, r = cx - hw - dl - ex, cx + hw + dr + ex
            if not (l - 0.5 <= x <= r + 0.5):
                prev_bi = None
                continue
            ccx, chw = (l + r) / 2, (r - l) / 2
            t = max(-1.0, min(1.0, (x - ccx) / chw))
            bi = int(np.searchsorted(widths[k], math.asin(t) * chw + 40))
            base = 3 if t < -0.8 else 4 if t < -0.25 else 3 if t < 0.3 else 2 if t < 0.7 else 1
            s_ = base + tones[k, bi % 40]
            fr = uu - bounds[k]
            top_row = (bounds[k + 1] - uu) < 1.0
            mortar = fr < 1.0
            joint = prev_bi is not None and bi != prev_bi
            if k in bands:
                s_ = base + (1 if top_row else -1 if fr < 1.6 else 0)
                if top_row:
                    band_top[y, x] = True
                mortar = fr < 0.8
                joint = joint and bi % 3 == 0
            elif top_row:
                s_ += 1
            if mortar or joint:
                s_ = 1 if t < 0.55 else 0
                joint_m[y, x] = True
            elif chips[k, bi % 40] and top_row and t < 0.6 and (bi + x) % 4 == 0:
                s_ = 1
            if x <= l + 0.5 and not mortar:
                s_ = 4
            c.put(x, y, "stone", max(0, min(4, s_)))
            wall[y, x] = True
            prev_bi = bi
    return wall, band_top, joint_m


def moss(c, wall, band_top, joint_m):
    """Soft patches: a noise field, raised on the shaded side and at the foot, lower in the joints."""
    n = noise(31, 9) * 0.75 + noise(57, 3) * 0.25
    a = c.a
    m = np.zeros((H, W), bool)
    for y in range(TOP + 6, BASE + 1):
        cx, hw = cx_of(y), hw_of(y)
        for x in range(W):
            if not wall[y, x] or RA[a[y, x]] != "stone":
                continue
            t = (x - cx) / hw
            low = max(0.0, 1 - (BASE - y) / 18)
            v = n[y, x] + 0.08 * max(0.0, t) + 0.30 * low + ((0.2 if t < 0.6 else 0.08) if joint_m[y, x] else 0)
            if v > 0.80:
                m[y, x] = True
    for y in range(TOP + 6, BASE + 1):  # draw: the lit top of each patch, a deeper body in shade
        cx, hw = cx_of(y), hw_of(y)
        for x in range(W):
            if not m[y, x]:
                continue
            t = (x - cx) / hw
            s = 4 if t < -0.2 else 3 if t < 0.35 else 2 if t < 0.75 else 1
            if not m[y - 1, x]:
                s += 1
            elif not m[y + 1, x] if y + 1 < H else False:
                s -= 1
            moss_put(c, x, y, s)
    ys, xs = np.nonzero(band_top)  # cushions on the band tops, with gaps
    for y, x in zip(ys, xs):
        t = (x - cx_of(y)) / hw_of(y)
        if n[y, x] + 0.25 * max(0.0, t) > 0.42:
            moss_put(c, x, y, 3 if t < 0.3 else 2)
            if n[y - 1, x] > 0.5 and wall[y - 1, x]:
                moss_put(c, x, y - 1, 4 if t < 0.2 else 3)
            if n[y, x] > 0.68 and y + 2 < H and wall[y + 2, x]:
                moss_put(c, x, y + 1, 2)  # a fringe over the band's face
                moss_put(c, x, y + 2, 1 if t > 0.3 else 2)


# ---- the crooked cone ------------------------------------------------------------------------
TIPY, EY0, ARC, EHW = 10, 76, 5, 27
L = EY0 - TIPY
ECX = cx_of(TOP) + 1


def cone_c(t):
    """The cone's axis: a gentle lean low down, bending further over in the upper third."""
    s = 1 - t
    return ECX + 5.5 * s + 9.0 * max(0.0, s - 0.55) ** 2 / 0.45**2


def cone_hw(t):
    t = max(0.0, min(1.0, t))
    return EHW * t**1.1 - 1.8 * math.sin(math.pi * t) + 2.2 * max(0.0, (t - 0.84) / 0.16) ** 2


def wob(x):
    return 0.9 * math.sin(x * 0.47) + 0.6 * math.sin(x * 1.31 + 1.0)


def cone(c, rng):
    depths, rows = [0.0], 0.0
    while rows < L + ARC + 6:
        d = float(rng.choice((3, 4, 4, 5, 3, 4, 6, 5)))
        d = max(2.0, round(d * (0.5 + 0.5 * rows / L)))
        rows += d
        depths.append(rows)
    bounds = np.array(depths)
    nk = len(bounds)
    offs = rng.integers(0, 6, nk)
    widths = [np.cumsum(rng.choice((5, 6, 6, 7, 8, 9), 60)) - o for o in offs]
    tones = rng.choice((0, 0, 0, -1, 0, 1, 0), (nk, 60))
    drop = rng.random((nk, 60)) < 0.10
    slip = (rng.random((nk, 60)) < 0.035) & (np.arange(nk)[:, None] > 4)
    miss = (rng.random((nk, 60)) < 0.012) & (np.arange(nk)[:, None] > 6)
    drop |= slip
    m = np.zeros((H, W), bool)
    lip = np.zeros((H, W), float)  # u of each course's lit lower row (for winter snow); 0 = none
    info = {}

    def slate(k, theta):
        return int(np.searchsorted(widths[k], theta + 80)) % 60

    for y in range(TIPY + 1, EY0 + ARC + 3):
        tr = min(1.0, (y - TIPY) / L)
        cxt, hwt = cone_c(tr), cone_hw(tr)
        if hwt < 0.4:
            continue
        kt = -(cone_c(min(1.0, tr + 0.02)) - cone_c(tr)) / (0.02 * L)  # courses square to the axis
        for x in range(W):
            u = (x - cxt) / hwt
            if abs(u) > 1.0:
                continue
            yb = EY0 + ARC * (1 - u * u) + wob(x)
            if y > yb:
                continue
            row = y - TIPY - ARC * tr * (1 - u * u) - 0.9 * math.sin(x * 0.47) * tr - 0.7 * kt * (x - cxt)
            k = max(0, min(nk - 2, int(np.searchsorted(bounds, row, side="right")) - 1))
            r_in = row - bounds[k]
            dep = bounds[k + 1] - bounds[k]
            theta = math.asin(max(-1.0, min(1.0, u))) * hwt
            si = slate(k, theta)
            base = 3 if u < 0.05 else 2 if u < 0.5 else 1
            s = base + (tones[k, si] if r_in >= 1.0 else 0)
            kind = "slate"
            if r_in < 1.0 and k > 0 and drop[k - 1, slate(k - 1, theta)]:
                s, kind = base + 1, "lip"  # the slate above hangs a row lower
                if slip[k - 1, slate(k - 1, theta)]:
                    s = base
            elif r_in < 1.0:
                s = 1 if u < -0.3 else 0  # the shadow under the course above
            elif r_in >= dep - 1.0:
                s, kind = (base + 1 if u < 0.45 else base), "lip"
            if kind != "lip" and slate(k, theta - 1.0) != si:
                s = base - 1 if u < -0.3 else 0  # the joint between slates
            if slip[k, si] and r_in < 2.0:
                s = 0  # the gap above a slipped slate
            if miss[k, si] and r_in >= 1.0:
                c.put(x, y, "silver", 0) if r_in < 2.0 else c.put(x, y, "post", 0)
                m[y, x] = True
                continue
            if u < -0.92:
                s = 4
            if y >= int(yb) and abs(u) < 0.995:
                s = base + 1 if u < 0.3 else base  # the lit eave lip
            c.put(x, y, "silver", max(0, min(5, s)))
            m[y, x] = True
            if kind == "lip":
                lip[y, x] = u if u != 0 else 0.001
            info[x] = max(info.get(x, 0), y)
    # moss on the lower courses, mostly in shade
    n = noise(77, 4)
    for y in range(TIPY + 30, EY0 + ARC + 3):
        tr = min(1.0, (y - TIPY) / L)
        for x in range(W):
            if not m[y, x] or RA[c.a[y, x]] != "silver":
                continue
            u = (x - cone_c(tr)) / cone_hw(tr)
            if n[y, x] + 0.3 * max(0.0, u) + 0.25 * tr > 1.08:
                s = 3 if u < 0.0 else 2 if u < 0.5 else 1
                if not m[y - 1, x] or n[y - 1, x] + 0.3 * max(0.0, u) + 0.25 * tr <= 1.08:
                    s += 1
                moss_put(c, x, y, s)
    return m, info, lip


def eave_under(c, eave, wall):
    for x, y0 in eave.items():
        over_wall = wall[min(H - 1, y0 + 1), x]
        c.put(x, y0 + 1, "silver", 1 if x < ECX - 6 and over_wall else 0)
        if over_wall:
            c.put(x, y0 + 2, "silver", 0)
        for d in range(3, 10):
            y = y0 + d
            if y < H and wall[y, x] and RA[c.a[y, x]] in ("stone", "meadow", "leaf", "needle"):
                drop = (2 if d < 6 else 1) + (1 if x > ECX else 0)
                c.a[y, x] = seed.T(RA[c.a[y, x]], ST[c.a[y, x]] - drop)


def finial(c):
    """A bent iron rod, a collar at the tip and a knob, drooping to the right."""
    tx, ty = int(round(cone_c(0.0))), TIPY + 1
    for dx, dy, s in ((-1, 0, 1), (0, 0, 2), (1, 0, 0), (0, -1, 1), (0, -2, 0), (0, -3, 0), (1, -4, 0), (1, -5, 0),
                      (2, -6, 0), (3, -7, 0), (4, -7, 0)):
        c.put(tx + dx, ty + dy, "silver", s)
    for dx, dy, s in ((5, -9, 0), (6, -9, 0), (4, -8, 0), (5, -8, 3), (6, -8, 2), (7, -8, 0), (4, -7, 0), (5, -7, 1),
                      (6, -7, 1), (7, -7, 0), (5, -6, 0), (6, -6, 0)):
        c.put(tx + dx, ty + dy, "silver", s)


# ---- the lean-to herb garden ------------------------------------------------------------------
LX0, LX1, LY0, LY1 = 2, 42, 165, 147  # outer and tower ends of the roof, its top row there
POLES = (5, 23)


def roof_y(x):
    return LY0 + (LY1 - LY0) * (x - LX0) / (LX1 - LX0)


def lean_to(c, wall):
    tops = {}
    # the back: a wattle screen in shade under the roof, down to the rubble wall
    for x in range(LX0 + 1, LX1):
        y0 = int(round(roof_y(x))) + 5
        for y in range(y0, 180):
            if wall[y, x]:
                continue
            k = (y + (x // 4) % 2 * 2) % 4  # woven withies
            r, s = ("post", 1) if k == 0 else ("timber", 1)  # withies over the dark gaps
            if (x % 4) == 0 and k != 0:
                r, s = "post", 0  # the stakes
            if y < y0 + 3:
                r, s = "timber", 0  # the roof's shadow
            c.put(x, y, r, s)
    # the low rubble wall: rounded stones, an uneven top, moss cushions
    n = noise(91, 3)
    rng = np.random.default_rng(1391)
    wtop = {}
    for cy, ch in ((181, 4), (185, 4), (189, 4)):
        xx = LX0 + int(rng.integers(-2, 2))
        while xx < LX1:
            bw = int(rng.choice((3, 4, 5, 5, 6)))
            tone = int(rng.choice((2, 3, 3, 2)))
            lift = int(rng.choice((0, 0, 1, 2))) if cy == 181 else 0
            for y in range(cy - lift, cy + ch):
                for x in range(max(LX0, xx), min(LX1, xx + bw)):
                    if wall[y, x]:
                        continue
                    corner = (x in (xx, xx + bw - 1)) and y == cy - lift
                    if corner:
                        continue  # rounded corners
                    s = tone + (1 if y == cy - lift and x < xx + bw - 2 else 0)
                    if x == xx + bw - 1 or y == cy + ch - 1:
                        s = 1
                    c.put(x, y, "stone", s)
                    if cy == 181:
                        wtop[x] = min(wtop.get(x, 999), y)
            xx += bw
    for x, yt in wtop.items():
        if n[yt, x] > 0.42:
            moss_put(c, x, yt, 4 if x < 30 else 3)
            if n[yt, x] > 0.6:
                moss_put(c, x, yt - 1, 4)
                moss_put(c, x, yt + 1, 2)
    # rough poles
    for px_ in POLES:
        yt = int(round(roof_y(px_))) + 4
        for y in range(yt, BASE + 1):
            off = 1 if (y - yt) > 18 and px_ == POLES[1] else 0
            c.put(px_ + off, y, "bark", 4)
            c.put(px_ + off + 1, y, "bark", 2 if y % 7 else 1)
    # drying bunches under the eave: tied at the top, stems spreading, ragged heads below
    for bx, r, s in ((9, "meadow", 3), (14, "thatch", 4), (19, "limewash", 2), (29, "sage", 2), (34, "thatch", 4),
                     (38, "meadow", 3)):
        if WINTER and r == "meadow":
            r, s = "needle", 4  # meadow turns to snow on the winter palette
        y0 = int(round(roof_y(bx))) + 5
        c.put(bx, y0, "thatch", 2)
        c.put(bx, y0 + 1, "thatch", 2)
        c.put(bx, y0 + 2, "thatch", 5)  # the tie
        for k, (wl, wr) in enumerate(((0, 0), (1, 0), (1, 1), (1, 1), (2, 1), (2, 2), (1, 2))):
            for x in range(bx - wl, bx + wr + 1):
                if k == 6 and (x + bx) % 2:
                    continue  # ragged heads
                ss = s + (1 if x < bx else 0) - (1 if x > bx or (x + k) % 3 == 0 else 0)
                c.put(x, y0 + 3 + k, r, max(1, ss))
    # the roof: bark shingles in staggered courses, a scalloped lower edge, moss
    for x in range(LX0 - 2, LX1 + 1):
        yt = int(round(roof_y(x)))
        tops[x] = yt
        for d in range(0, 6):
            y = yt + d
            course = d // 2
            sx = (x + course * 2) % 4
            if d == 5:
                if sx == 3:
                    continue  # the scalloped lower edge
                c.put(x, y, "timber", 1)
                continue
            s = 4 if d == 0 else (3 if d % 2 == 1 else 2)
            if sx == 3:
                s = 1
            if (x * 7 + d * 3) % 13 == 0:
                s -= 1
            c.put(x, y, "timber", s)
    for x in range(LX0 - 2, LX1 + 1):
        yt = tops[x]
        if n[yt, x] > 0.45 or x > LX1 - 5:
            moss_put(c, x, yt, 4)
            moss_put(c, x, yt + 1, 3)
            if n[yt, x] > 0.7:
                moss_put(c, x, yt - 1, 4)
                moss_put(c, x, yt + 2, 2)
    return tops


def herbs(c):
    """The bed in front of the rubble wall: calm herb mounds, a few flower dots, a stone edge."""
    rng = np.random.default_rng(1392)
    c.rect(LX0 - 1, 196, LX1 + 1, 196, "soil", 2)
    for x in range(LX0 - 1, LX1 + 2):  # the edge of rough stones
        k = (x * 5) % 7
        c.put(x, 197, "stone", 3 if k < 4 else 2)
        c.put(x, 198, "stone", 1 if k in (3, 6) else 2)
    if WINTER:
        return
    mounds = ((6, 5, 10, "silver", 3), (12, 5, 12, "meadow", 3), (19, 5, 9, "leaf", 4), (25, 5, 13, "silver", 3),
              (32, 5, 10, "meadow", 3), (38, 4, 8, "leaf", 4))
    for hx, hw, hh, r, s in mounds:
        cols = {}
        for x in range(hx - hw, hx + hw + 1):  # a ragged top of leaf sprays
            f = 1 - ((x - hx) / (hw + 0.5)) ** 2
            cols[x] = 196 - int(round(hh * math.sqrt(max(0.0, f)))) + int(rng.choice((0, 1, -1, 2, -2, 0)))
        for x, yt in cols.items():
            for y in range(yt, 196):
                ss = s + (1 if x < hx and y < yt + 4 else 0)
                if (x - hx) * 2 > hw or y > 192:
                    ss -= 1  # shade on the right and low down
                if (x + y // 3) % 3 == 0 and y > yt + 1:
                    ss -= 1  # leaf strokes
                c.put(x, y, r, max(1, min({"silver": 4, "meadow": 4, "leaf": 5}[r], ss)))
            c.put(x, yt, r, max(1, s + (1 if x < hx else 0)))
            if x % 3 == hx % 3 and abs(x - hx) < hw - 1:
                c.put(x, yt - 1, r, s)  # a sprig
    for x, y, r, s in ((5, 187, "limewash", 2), (6, 186, "limewash", 3), (8, 188, "limewash", 2), (4, 189, "limewash", 2),
                       (24, 184, "cream", 4), (27, 185, "cream", 4), (26, 187, "cream", 4), (23, 187, "cream", 4),
                       (13, 185, "bloom", 2), (12, 186, "bloom", 2), (14, 186, "bloom", 1), (39, 190, "cream", 4)):
        c.put(x, y, r, s)


# ---- bottles and the foot ----------------------------------------------------------------------
def bottles(c):
    """Green glass (tall), amber, a corked clay jar, a small blue vial in front."""
    tops = np.zeros((H, W), bool)

    def body(x0, w, foot, h, r, s, neck_h, neck_w, shoulder=1):
        y0 = foot - h + 1
        bt = y0 + neck_h + 1
        for y in range(bt, foot + 1):
            ww = w if y >= bt + shoulder else w - 2
            xa = x0 + (w - ww) // 2
            for x in range(xa, xa + ww):
                ss = s + (1 if x == xa or x == xa + 1 else -1 if x == xa + ww - 1 else 0)
                c.put(x, y, r, max(0, ss))
        nx = x0 + (w - neck_w) // 2
        for y in range(y0 + 1, bt):
            for x in range(nx, nx + neck_w):
                c.put(x, y, r, s if x == nx else max(0, s - 1))
        for x in range(nx, nx + neck_w):
            c.put(x, y0, "post", 4 if x == nx else 3)  # the cork
        tops[y0, nx : nx + neck_w] = True
        return bt

    bt = body(69, 5, 196, 15, "crop", 3, 4, 2)
    c.put(70, bt + 2, "crop", 5)
    c.put(70, bt + 3, "crop", 5)
    bt = body(75, 5, 196, 11, "amber", 2, 3, 2)
    c.put(76, bt + 2, "amber", 4)
    bt = body(81, 7, 196, 10, "cream", 2, 1, 3, shoulder=2)  # the clay jar, a dark band
    for x in range(82, 87):
        c.put(x, bt + 4, "cream", 1)
    c.put(82, bt + 2, "cream", 4)
    body(73, 3, 198, 6, "azure", 3, 1, 1)
    return tops


def foot(c):
    for fx, h in ((90, 6), (94, 4)):
        for k in range(h):
            for d in (-k // 2 - 1, k // 2 + 1):
                moss_put(c, fx + d, BASE - h + k + 1, 3 if d < 0 else 2)
            moss_put(c, fx, BASE - h + k + 1, 2)
    for sx, sy in ((97, 196), (44, 197)):
        c.rect(sx, sy, sx + 3, sy + 2, "stone", 3)
        c.rect(sx, sy, sx + 1, sy, "stone", 4)
        c.rect(sx + 3, sy, sx + 3, sy + 2, "stone", 1)
    for x in range(W):
        if c.a[BASE, x]:
            r = RA[c.a[BASE, x]]
            c.put(x, BASE + 1, r if r not in ("lawn", "meadow") else "stone", 0)


# ---- build -------------------------------------------------------------------------------------
def build():
    rng = np.random.default_rng(1385)
    c = mb.C(W, H, 1385)
    wall, band_top, joint_m = tower(c, rng)
    moss(c, wall, band_top, joint_m)
    sills = [seed.round_window(c, int(round(cx_of(132) - 5)), 132, 5),
             seed.round_window(c, int(round(cx_of(100) + 3)), 100, 6)]
    seed.door(c)
    cone_m, eave, lip = cone(c, rng)
    eave_under(c, eave, wall)
    roof_top = lean_to(c, wall)
    herbs(c)
    btops = bottles(c)
    foot(c)
    c.outline()
    finial(c)
    return c, dict(wall=wall, lip=lip, band_top=band_top, sills=sills, cone=cone_m, eave=eave, roof_top=roof_top,
                   btops=btops)


def make_winter():
    global WINTER
    WINTER = True
    c, m = build()
    WINTER = False
    a = c.a
    out = a.copy()
    n = noise(113, 3)
    # the cone: snow on the course lips in broken lengths, more on the lit side and low down
    ys, xs = np.nonzero(m["lip"] != 0)
    for y, x in zip(ys, xs):
        u = m["lip"][y, x]
        t = (y - TIPY) / L
        if u > 0.6 or RA[a[y, x]] != "silver":
            continue
        if n[y, x] + 0.35 * t - 0.35 * max(0.0, u) > 0.62:
            out[y, x] = S7 if u < 0.1 else S6
            if y - 1 >= 0 and m["cone"][y - 1, x] and n[y - 1, x] > 0.55 and u < 0.2:
                out[y - 1, x] = S7  # a lump on the lit side
    for x in range(W):  # the lit left edge, broken
        col = np.nonzero(m["cone"][:, x])[0]
        if len(col) and x < ECX - 8 and n[col[0], x] > 0.4:
            out[col[0], x] = S7
    for x, y0 in m["eave"].items():  # a bank on the flared eave, breaking on the shaded right
        if n[y0, x] < 0.28 + 0.25 * (x > ECX + 10):
            continue
        dd = 2 + (1 if n[y0 - 2, x] > 0.55 else 0)
        for k in range(1, dd + 1):
            if m["cone"][y0 - k, x]:
                out[y0 - k, x] = S7 if x < ECX + 8 else S6
        if m["cone"][y0, x] and n[y0, x] > 0.6:
            out[y0, x] = S5  # the bank's shaded face over the lip
    # the lean-to roof: a layer of snow that thins and breaks near the tower
    for x, yt in m["roof_top"].items():
        dd = 3 if n[yt, x] > 0.35 else 2
        if x > LX1 - 4 and n[yt, x] < 0.5:
            dd = 1
        for k in range(-1, dd):
            out[yt + k, x] = S7 if k < dd - 1 else S5
        if x <= LX0 - 1:
            out[yt + dd, x] = S5  # a little overhang at the eave end
        if n[yt - 2, x] > 0.62 and x < LX1 - 4:
            out[yt - 2, x] = S7  # lumps along the layer
    bt = m["band_top"].copy()  # the bands: short drifts with gaps
    gaps = n > 0.62
    bt &= ~gaps
    seed.snow_cap(out, a, bt, depth=1)
    for s in m["sills"]:
        seed.snow_cap(out, a, s, depth=2)
    seed.snow_cap(out, a, m["btops"], depth=1)
    for x in range(LX0, LX1):  # the rubble wall's top
        col = [y for y in range(174, 181) if RA[a[y, x]] in ("needle", "stone")]
        if col and not m["wall"][col[0], x] and n[col[0], x] > 0.3:
            out[col[0], x] = S7
            if col[0] - 1 >= 0 and n[col[0], x] > 0.6:
                out[col[0] - 1, x] = S7
    for x in range(LX0 - 1, LX1 + 2):  # a mound over the bed, dry stalks through it
        hgt_ = 4 + int(round(1.2 * math.sin(x * 0.5) + 0.8 * math.sin(x * 0.21)))
        for y in range(196 - hgt_, 197):
            out[y, x] = S7 if y > 196 - hgt_ else S6
    for sx, h in ((7, 5), (13, 7), (20, 6), (27, 5), (33, 7), (38, 4)):
        for k in range(h):
            out[193 - k, sx + (k // 3)] = seed.T("thatch", 2)
        out[193 - h, sx + h // 3] = seed.T("thatch", 4)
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
        out[y, x] = seed.T("silver", 1)
    return out


if __name__ == "__main__":
    c, _ = build()
    px.write_indexed(c.a, os.path.join(HERE, "hermit-tower.png"))
    px.write_indexed(make_winter(), os.path.join(HERE, "hermit-tower-winter.png"))
    print("wrote hermit-tower and hermit-tower-winter (shape pass)", c.a.shape)
