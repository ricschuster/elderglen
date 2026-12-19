#!/usr/bin/env python3
"""hermit-tower-hand: the review fixes and hand draw round on Rosmarin's tower (note 138, O4,
"Review and hand draw", 2026-12-19), kept as a record.

Runs the frozen shape pass (hermit-tower-shape-pass.py, which gives the shape pass PNGs byte for
byte) with some of its parts swapped, then places marks by hand from the lists below. The random
draws of the shape pass are kept in the same order, so the stones, slates and moss field do not
move; no new noise or random numbers here: every cushion tone, leaf, shingle and mark comes from
a rule or a table.

  moss     muted tones (MOSS_S: deep leaf greens, an olive, the yellow-green only on lit tops);
           cushions, not drips: the field no longer follows the vertical joints, gathers in the
           bed joints, on the band tops, round the window rings, at the foot and on the shaded
           side, and anything thinner than two pixels is dropped (no streaks)
  tower    the joints on the shaded side one step lighter and no block face below stone 1, so
           the right side no longer reads as a dark band of joints
  cone     the missing slates filled but one, which shows its batten (MISSING_KEEP)
  lean-to  shingles of uneven width, tone and drop (SHINGLE_W, SHINGLE_T, DROPPED); the rubble
           wall keeps only a few moss cushions (WALL_MOSS), so it reads as stone
  herbs    leafy mounds on dark soil (MOUNDS): pointed leaf tips on the outline (TIPS), light
           leaf strokes inside, sage, olive, dark green and thyme greens, lavender spikes and
           white and yellow flower dots (FLOWERS)
  marks    light on the lit stone edge and the slate lips (EDGE_ROWS, LIP_ROWS), moss tufts over
           the outline (TUFTS), glints on the windows and bottles (GLINTS), crumbs (CRUMBS)

Run from anywhere:  python3 art-source/objects/hermit-tower-hand.py
The PNGs are the source; this overwrites them with the same bytes each run.
"""
import importlib.util
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("tower_shape", os.path.join(HERE, "hermit-tower-shape-pass.py"))
sp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sp)

seed, px, mb, I, RA, ST = sp.seed, sp.px, sp.mb, sp.I, sp.RA, sp.ST
W, H, BASE, TOP = sp.W, sp.H, sp.BASE, sp.TOP
cx_of, hw_of, slope_of = sp.cx_of, sp.hw_of, sp.slope_of
LX0, LX1 = sp.LX0, sp.LX1

# ---- tables ------------------------------------------------------------------------------------

# moss tones, dark to light: deep and grey greens in shade, olive, olive lit, a few yellow-green lights
sp.MOSS_S = [("needle", 2), ("needle", 3), ("needle", 4), ("leaf", 4), ("meadow", 3), ("meadow", 4)]
sp.MOSS_W = [("needle", 1), ("needle", 2), ("needle", 3), ("needle", 4), ("needle", 5), ("needle", 5)]
MOSS_RAMPS = ("leaf", "meadow", "needle")
WINDOWS = ((132, -5, 5), (100, 3, 6))  # (row, offset from the axis, radius), as the shape pass
# the one missing slate left open: (row, x0, x1), its batten showing
MISSING_KEEP = (37, 81, 83)
# lean-to shingles: widths per course (repeated), a tone step per shingle, shingles that hang low
SHINGLE_W = ((3, 5, 4, 2, 6, 3, 4, 5, 3), (4, 2, 5, 3, 6, 4, 3, 5, 2, 4), (5, 3, 4, 6, 2, 4, 5, 3, 4))
SHINGLE_T = (0, 1, -1, 0, 0, 1, -1, 0, 1, 0, -1)
DROPPED = {(0, 3), (1, 1), (1, 6), (2, 2), (2, 5), (2, 8)}  # (course, shingle)
EDGE_SKIP = {(2, 1), (2, 4), (2, 7)}  # course 2 shingles cut short at the lower edge
WALL_MOSS = ((7, 10), (19, 22), (31, 35))  # x spans on the rubble wall top that keep moss
# herbs: (centre x, half width, height, kind); kinds name (dark, mid, light) tones below
MOUNDS = ((5, 4, 6, "sage"), (12, 4, 9, "olive"), (19, 4, 5, "dark"), (25, 4, 8, "thyme"), (32, 4, 10, "sage"),
          (39, 4, 6, "olive"))
KIND = {"sage": (("needle", 3), ("needle", 4), ("needle", 5)), "olive": (("leaf", 2), ("leaf", 4), ("meadow", 3)),
        "dark": (("leaf", 1), ("leaf", 2), ("leaf", 3)), "thyme": (("crop", 1), ("crop", 2), ("crop", 3))}
TIPS = (0, 2, 0, 1, 0, 0, 2, 1, 0, 1, 2, 0)  # leaf tips over each mound's top, per column (x % 12)
LAVENDER = ((9, 186), (15, 184), (22, 187), (29, 185), (36, 186))  # spike tops; stems to the soil
FLOWERS = (((4, 189), "limewash", 3), ((7, 190), "limewash", 3), ((24, 190), "cream", 4), ((27, 189), "cream", 4),
           ((26, 192), "cream", 4), ((33, 189), "limewash", 3), ((40, 191), "bloom", 2), ((13, 188), "bloom", 2),
           ((11, 191), "bloom", 2), ((19, 191), "limewash", 3))
# marks
EDGE_ROWS = (84, 91, 97, 106, 113, 121, 128, 137, 144, 152, 159, 167, 176, 183, 190)
LIP_ROWS = (30, 38, 45, 51, 58, 64, 70)
TUFTS = ((79, 2), (95, 1), (118, 2), (141, 1), (163, 2), (186, 1))  # (row, length) out of the right edge
GLINTS = (((70, 189), "limewash", 3), ((76, 191), "limewash", 3), ((74, 195), "azure", 4))
CRUMBS = (((90, 198), "stone", 3), ((93, 198), "stone", 2), ((99, 198), "stone", 3), ((103, 198), "stone", 2),
          ((66, 198), "stone", 3), ((46, 198), "stone", 2))


def opaque(a, x, y):
    return 0 <= x < W and 0 <= y < H and a[y, x] != 0


# ---- the tower: the shape pass's courses, lighter joints on the shaded side ---------------------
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
    bed = np.zeros((H, W), bool)  # the horizontal bed joints only (moss gathers here)
    for y in range(TOP, BASE + 1):
        cx, hw, s = cx_of(y), hw_of(y), slope_of(y)
        prev_bi = None
        for x in range(W):
            uu = (BASE - y) + s * (x - cx)
            k = max(0, min(nk - 2, int(np.searchsorted(bounds, uu, side="right")) - 1))
            ex = 2 if k in bands else 0
            dl, dr = sp.STEPS.get(k, (0, 0))
            lft, rgt = cx - hw - dl - ex, cx + hw + dr + ex
            if not (lft - 0.5 <= x <= rgt + 0.5):
                prev_bi = None
                continue
            ccx, chw = (lft + rgt) / 2, (rgt - lft) / 2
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
            s_ = max(1, s_)  # no block face as dark as a joint
            if mortar or joint:
                s_ = 1 if t < 0.82 else 0  # was 0 from t 0.55: the dark band of joints
                if mortar:
                    bed[y, x] = True
            elif chips[k, bi % 40] and top_row and t < 0.6 and (bi + x) % 4 == 0:
                s_ = 1
            if x <= lft + 0.5 and not mortar:
                s_ = 4
            c.put(x, y, "stone", max(0, min(4, s_)))
            wall[y, x] = True
            prev_bi = bi
    return wall, band_top, bed


# ---- moss: cushions, no drips ------------------------------------------------------------------
def thick(m):
    """Keep only pixels in a full 2 by 2 block of the mask, and no narrow upright runs (no streaks)."""
    b = m[:-1, :-1] & m[1:, :-1] & m[:-1, 1:] & m[1:, 1:]
    out = np.zeros_like(m)
    out[:-1, :-1] |= b
    out[1:, :-1] |= b
    out[:-1, 1:] |= b
    out[1:, 1:] |= b
    hrun = np.zeros(m.shape, int)  # then drop narrow upright runs (two wide, four or more tall)
    vrun = np.zeros(m.shape, int)
    for y in range(m.shape[0]):
        xs = np.nonzero(out[y])[0]
        for x in xs:
            x0 = x
            while x0 > 0 and out[y, x0 - 1]:
                x0 -= 1
            x1 = x
            while x1 < m.shape[1] - 1 and out[y, x1 + 1]:
                x1 += 1
            hrun[y, x] = x1 - x0 + 1
    for x in range(m.shape[1]):
        ys = np.nonzero(out[:, x])[0]
        for y in ys:
            y0 = y
            while y0 > 0 and out[y0 - 1, x]:
                y0 -= 1
            y1 = y
            while y1 < m.shape[0] - 1 and out[y1 + 1, x]:
                y1 += 1
            vrun[y, x] = y1 - y0 + 1
    return out & ~((hrun <= 2) & (vrun >= 4))


def shade_cushions(c, m, side):
    """A lit top row, a body and a darker underside; tones by the side of the tower."""
    for y, x in zip(*np.nonzero(m)):
        t = side(y, x)
        top = not m[y - 1, x]
        under = y + 1 >= H or not m[y + 1, x]
        if top:
            s = 4 if t < 0.1 else 3 if t < 0.5 else 2
            if t < 0.1 and (x * 5 + y * 3) % 9 == 0:
                s = 5  # a few lit yellow-green pixels on top
        elif under:
            s = 1 if t < 0.5 else 0
        else:
            s = 3 if t < -0.2 else 2 if t < 0.5 else 1
            if (x * 3 + y * 5) % 7 == 0:
                s += 1  # a little texture in the cushion
        sp.moss_put(c, x, y, s)


def moss(c, wall, band_top, bed):
    n = sp.noise(31, 9) * 0.75 + sp.noise(57, 3) * 0.25
    a = c.a
    m = np.zeros((H, W), bool)
    for y in range(TOP + 6, BASE + 1):
        cx, hw = cx_of(y), hw_of(y)
        for x in range(W):
            if not wall[y, x] or RA[a[y, x]] != "stone":
                continue
            t = (x - cx) / hw
            low = max(0.0, 1 - (BASE - y) / 16)
            v = n[y, x] + 0.12 * max(0.0, t) + 0.30 * low + (0.10 if bed[y, x] else 0)
            if band_top[y, x] or (y > 0 and band_top[y - 1, x]):
                v += 0.12
            for wy, wo, r in WINDOWS:  # round the rings, more under them and on the right
                d = math.hypot(x - (round(cx_of(wy) + wo)), y - wy)
                if r + 3.4 < d <= r + 5.5 and (y > wy - 1 or x > cx_of(wy) + wo + r * 0.4):
                    v += 0.18
            if v > 0.72:
                m[y, x] = True
    m = thick(m) & wall
    shade_cushions(c, m, lambda y, x: (x - cx_of(y)) / hw_of(y))


# ---- the cone: missing slates filled but one ---------------------------------------------------
_orig_cone = sp.cone


def cone(c, rng):
    m, info, lip = _orig_cone(c, rng)
    a = c.a
    post = [(y, x) for y, x in zip(*np.nonzero(a[:90])) if RA[a[y, x]] == "post" and m[y, x]]
    ky, kx0, kx1 = MISSING_KEEP

    def slate_tone(y, x):
        row = [ST[a[y, xx]] for xx in range(x - 5, x + 6) if RA[a[y, xx]] == "silver" and ST[a[y, xx]] >= 1]
        return int(np.median(row)) if row else 2

    fills = []
    for y, x in post:
        if y == ky and kx0 <= x <= kx1:
            continue
        fills.append((y, x))
        if RA[a[y - 1, x]] == "silver" and ST[a[y - 1, x]] == 0:
            fills.append((y - 1, x))  # the gap's own dark row; the course shadow above stays
    tones = {(y, x): slate_tone(y, x) for y, x in fills}
    for (y, x), s in tones.items():
        c.put(x, y, "silver", s)
    for x in range(kx0, kx1 + 1):  # the one left open: a batten under the course shadow
        c.put(x, ky, "timber", 2 if x < kx1 else 1)
    for y, x in post:  # the rest of the kept gap's pixels
        if y == ky and not (kx0 <= x <= kx1):
            c.put(x, y, "silver", slate_tone(y, x))
    return m, info, lip


# ---- the lean-to: uneven shingles, a stone wall ------------------------------------------------
_orig_lean_to = sp.lean_to


def lean_to(c, wall):
    plain = sp.moss_put

    def wall_filter(c_, x, y, s):
        if y >= 176 and not any(x0 <= x <= x1 for x0, x1 in WALL_MOSS):
            return
        plain(c_, x, y, s)

    sp.moss_put = wall_filter
    tops = _orig_lean_to(c, wall)
    sp.moss_put = plain
    a = c.a
    bounds = []
    for k, ws in enumerate(SHINGLE_W):
        edges, x, i = [], LX0 - 2 - k, 0
        while x <= LX1 + 1:
            edges.append(x)
            x += ws[i % len(ws)]
            i += 1
        bounds.append(np.array(edges))
    for x, yt in tops.items():
        for d in range(0, 7):
            y = yt + d
            if d < 6 and RA[a[y, x]] != "timber":
                continue  # moss stays
            k = min(2, d // 2)
            i = int(np.searchsorted(bounds[k], x, side="right")) - 1
            joint = x == bounds[k][i]
            tone = SHINGLE_T[(i * 3 + k) % len(SHINGLE_T)]
            if d == 6:  # a dropped shingle of the last course hangs a row lower
                if (2, i) in DROPPED and not joint and not wall[y, x]:
                    c.put(x, y, "timber", 1)
                continue
            if d == 5:
                if joint or ((2, i) in EDGE_SKIP and x > bounds[2][i] + 1):
                    c.a[y, x] = 0 if not wall[y, x] else c.a[y, x]
                    continue
                c.put(x, y, "timber", 1)
                continue
            if d == 0:
                s = 4
            elif d % 2 == 0:  # a course's top row, in the shade of the course above
                ka = k - 1
                ia = int(np.searchsorted(bounds[ka], x, side="right")) - 1
                s = 3 if (ka, ia) in DROPPED else 2 + min(0, tone)
            else:
                s = 3 + tone
            if joint:
                s = 1
            c.put(x, y, "timber", max(1, min(4, s)))
    return tops


# ---- herbs: leafy mounds on dark soil ----------------------------------------------------------
def herbs(c):
    c.rect(LX0 - 1, 193, LX1 + 1, 196, "soil", 2)
    for x in range(LX0 - 1, LX1 + 2):
        if x % 5 == 2:
            c.put(x, 195, "soil", 1)
        if x % 7 == 4:
            c.put(x, 194, "soil", 3)
        k = (x * 5) % 7  # the edge of rough stones, as the shape pass
        c.put(x, 197, "stone", 3 if k < 4 else 2)
        c.put(x, 198, "stone", 1 if k in (3, 6) else 2)
    if sp.WINTER:
        return
    for hx, hw, hh, kind in MOUNDS:
        dark, mid, light = KIND[kind]
        cols = {}
        for x in range(hx - hw, hx + hw + 1):
            f = 1 - ((x - hx) / (hw + 0.6)) ** 2
            cols[x] = 195 - int(round(hh * max(0.0, f) ** 0.7)) - (TIPS[x % 12] if abs(x - hx) < hw else 0)
        for x, yt in cols.items():
            left = x < hx
            for y in range(yt, 196):
                tone = mid if (left or x == hx) and y < 193 else dark
                if y == yt:
                    tone = light if left else mid
                c.put(x, y, *tone)
        for x, yt in cols.items():  # leaf strokes: short diagonals pointing up and out
            step = -1 if x < hx else 1
            for y in range(yt + 2, 194):
                if (x - hx + (y // 2) * 2) % 3 == 0 and y % 2 == 1:
                    c.put(x, y, *light)
                    if opaque(c.a, x + step, y - 1) and y - 1 > cols.get(x + step, 999):
                        c.put(x + step, y - 1, *(light if x < hx else mid))
    for lx, ly in LAVENDER:
        for y in range(ly + 4, 196):
            c.put(lx, y, "crop", 2)
        for y in range(ly, ly + 4):
            c.put(lx, y, "root", 4 if y % 2 == ly % 2 else 3)
        c.put(lx - 1, ly + 2, "root", 3)
        c.put(lx + 1, ly + 1, "root", 2)
    for (x, y), r, s in FLOWERS:
        c.put(x, y, r, s)


# ---- marks -------------------------------------------------------------------------------------
def marks(c):
    a = c.a
    for y in EDGE_ROWS:  # light on the lit stone edge, a pixel in from the outline
        xs = np.nonzero(a[y])[0]
        if len(xs) and RA[a[y, xs[0] + 1]] == "stone":
            for x in xs[1:4]:
                if RA[a[y, x]] == "stone" and ST[a[y, x]] >= 2:
                    c.put(x, y, "stone", 4)
                    break
    for y in LIP_ROWS:  # a light catch on a slate lip on the lit flank
        xs = [x for x in np.nonzero(a[y])[0] if RA[a[y, x]] == "silver" and ST[a[y, x]] >= 3]
        if len(xs) > 3:
            c.put(xs[2], y, "silver", 5)
    for y, ln in TUFTS:  # moss tufts over the shaded outline
        xs = np.nonzero(a[y])[0]
        if not len(xs):
            continue
        xr = xs[-1]
        sp.moss_put(c, xr, y, 2)
        for k in range(1, ln + 1):
            sp.moss_put(c, xr + k, y - (k - 1), 1)
        sp.moss_put(c, xr, y + 1, 1)
    for wy, wo, r in WINDOWS:  # a glint on each window's upper left pane
        wx = int(round(cx_of(wy) + wo))
        c.put(wx - r // 2, wy - r // 2, "glass", 3)
    for (x, y), r, s in GLINTS:
        c.put(x, y, r, s)
    for (x, y), r, s in CRUMBS:
        if not opaque(a, x, y):
            c.put(x, y, r, s)


# ---- build -------------------------------------------------------------------------------------
sp.tower, sp.moss, sp.cone, sp.lean_to, sp.herbs = tower, moss, cone, lean_to, herbs
_orig_build = sp.build


def build():
    c, m = _orig_build()
    marks(c)
    return c, m


sp.build = build

if __name__ == "__main__":
    c, _ = build()
    px.write_indexed(c.a, os.path.join(HERE, "hermit-tower.png"))
    px.write_indexed(sp.make_winter(), os.path.join(HERE, "hermit-tower-winter.png"))
    print("wrote hermit-tower and hermit-tower-winter (review and hand draw)", c.a.shape)
