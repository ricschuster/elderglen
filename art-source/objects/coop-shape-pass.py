#!/usr/bin/env python3
"""coop-shape-pass: the F1b shape pass on the base coop (note 137), reproducible.

Reads the F1a seed PNG (objects/coop.png as the seed wrote it, kept as build/coop-f1a.png when
this script first runs, so a rerun is deterministic) and redraws, region by region, at shape
level. The PNGs are the source afterwards; coop-seed.py is frozen. Size 96 by 100, anchor
(48, 99), footprint, door opening (x 17 to 31, rows 63 to 95) and hatch spot are unchanged.

  1. Pen: low see-through woven hazel hurdles on uneven stakes with over-and-under rods and gaps
     (the front hurdle about 12 px with its heads, back and side open), a straw floor that reads
     as ground inside a fence, a trough.
  2. Roof: the cottage's thatch ramp and value, rounded planes (darker toward the silhouette and
     the eave, a lit shoulder), irregular soft side edges, a thicker rounder verge lip at the apex
     and the eave ends.
  3. Hen hatch: a low arched opening in an oak frame with a slide board in guides above it, and a
     solid cleated plank ramp down to the ground.
  4. Plinth of unequal rounded fieldstones; wall bays with a daub bulge and soft shading under
     the wall plate.
  5. Winter: the same changes, then snow as shape (soft lower edge at the side eaves, rounded caps
     on hurdle rods and stake heads), no speckle.

Run from art-source/:  python3 objects/coop-shape-pass.py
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
RL, RR, APX = 0, 64, 32
EAVE_Y, APEX_Y, DEPTH, VERGE = 62, 27, 23, 6
WL, WR, PLATE, FOOT, PLINTH = 4, 60, 61, 95, 89
DX0, DX1 = 17, 31
HX0, HX1, HY0, HY1 = 45, 52, 80, 87
PL, PR = 63, 95

SEED_COPY = os.path.join(HERE, "..", "build", "coop-f1a.png")
SRC = os.path.join(HERE, "coop.png")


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


def q(v, x, y):
    f = np.floor(v)
    return int(f + (1 if v - f > BAYER[y % 4, x % 4] else 0))


def qs(v, x, y):
    f = np.floor(v)
    r = v - f
    if r < 0.3:
        return int(f)
    if r > 0.7:
        return int(f) + 1
    return q(v, x, y)


def rake(x):
    return EAVE_Y - (EAVE_Y - APEX_Y) * (1 - abs(x + 0.5 - APX) / (APX - RL))


def smooth1(n, cell, salt):
    """1D value noise in [0, 1]."""
    g = [h2(i, 0, salt) for i in range(n // cell + 3)]
    out = []
    for x in range(n):
        i, f = divmod(x, cell)
        f = f / cell
        f = f * f * (3 - 2 * f)
        out.append(g[i] * (1 - f) + g[i + 1] * f)
    return out


def erode_dist(mask, cap=8):
    """Distance (1..cap) of each True pixel to the nearest False pixel (4 neighbours)."""
    d = np.zeros(mask.shape, int)
    cur = mask.copy()
    for k in range(1, cap + 1):
        d[cur] = k
        p = np.pad(cur, 1)
        cur = cur & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    return d


# ================================================================= roof
def roof(img, winter_unused=None):
    # clear the seed's roof (thatch, ridge bark, moss, lip) above the verge's underside
    for x in range(RL, RR + 1):
        yb = int(round(rake(x)))
        for y in range(0, yb + 1):
            r = px.RAMP_OF[img[y, x]] if img[y, x] else None
            if r in ("thatch", "leaf") or (r == "bark" and y < yb - VERGE):
                img[y, x] = 0
    # the lip's thickness per column: 6 in the run, thicker at the apex and the eave ends,
    # a rounded roll right at the very ends
    n = RR + 1
    lipT, lipB = {}, {}
    for x in range(RL, RR + 1):
        yb = int(round(rake(x)))
        dend = min(x - RL, RR - x)
        bump = int(round(2.2 * max(0.0, 1 - abs(x + 0.5 - APX) / 8)))
        bump += int(round(2.0 * max(0.0, 1 - dend / 7)))
        cap = {0: 3, 1: 2, 2: 1}.get(dend, 0)
        if dend == 0:
            yb += 1
        lipB[x] = yb
        lipT[x] = max(2, VERGE + bump - cap)
    # the plane: from a jittered silhouette down to the lip's top
    jt = smooth1(n, 4, 91)
    jl = smooth1(60, 5, 92)
    jr = smooth1(60, 5, 93)
    plane = np.zeros((H, W), bool)
    lip = np.zeros((H, W), bool)
    for x in range(RL, RR + 1):
        yb = lipB[x]
        ltop = yb - lipT[x] + 1
        for y in range(ltop, yb + 1):
            lip[y, x] = True
        top0 = int(round(rake(x))) - VERGE - DEPTH
        dj = int(round((jt[x] - 0.5) * 3.4))
        top = max(0, top0 + dj)
        for y in range(top, ltop):
            plane[y, x] = True
    # ragged side edges: left x trimmed 0..2 by row, right likewise, softer toward the back
    for y in range(H):
        row = np.nonzero(plane[y])[0]
        if not len(row):
            continue
        for x in range(RL, RL + 3):
            if plane[y, x] and (x - RL) < int(jl[y % 60] * 2.6):
                plane[y, x] = False
        for x in range(RR, RR - 3, -1):
            if plane[y, x] and (RR - x) < int(jr[y % 60] * 2.6):
                plane[y, x] = False
    # round the back corners where the silhouette turns into the side
    for xs, sgn in ((RL, 1), (RR, -1)):
        col = np.nonzero(plane[:, xs + sgn * 3])[0]
        if len(col):
            t = col.min()
            for k, dy in enumerate((3, 2, 1)):
                x = xs + sgn * k
                plane[t - 0:t + dy, x] = False
    rn = noise(W, H, 8, 11) - 0.5
    rn2 = noise(W, H, 4, 13) - 0.5
    ed = erode_dist(plane | lip, 7)
    # distance to the plane's top for the rounded shoulder
    topy = {x: (np.nonzero(plane[:, x])[0].min() if plane[:, x].any() else 0) for x in range(W)}
    for y in range(H):
        for x in range(W):
            if not plane[y, x]:
                continue
            left = x < APX
            dist = abs(x + 0.5 - APX) / (APX - RL)
            ltop = lipB[x] - lipT[x] + 1
            u = (y - topy[x]) / max(1, ltop - topy[x])
            v = (4.55 if left else 3.75)
            v += 0.9 * rn[y, x] + 0.45 * rn2[y, x]
            v += 0.55 * (1 - u) * (1 if left else 0.5)            # a lit shoulder up the plane
            v -= 1.3 * max(0.0, u - 0.5) ** 1.5 / 0.5 ** 1.5  # shade toward the lip
            v -= 1.15 * max(0.0, 1 - (ed[y, x] - 0.5) / 3.5)        # darker toward the silhouette
            v -= 1.1 * max(0.0, dist - 0.8) / 0.2                     # and the far eave end
            if left:
                v += 0.35 * max(0.0, 1 - abs(dist - 0.42) / 0.3)        # a soft bright rise
            k = (EAVE_Y - APEX_Y) / (APX - RL)
            sid_ = int(round(y + k * x)) if left else int(round(y - k * (x - RR)))
            v += 0.4 * (h2(sid_, x // 4, 5) - 0.5)
            img[y, x] = c("thatch", qs(v, x, y))
    # a few hand placed slope strokes (short, along the planes' fall) so it is not a gradient
    strokes = [(8, 40, 6, 0), (14, 34, 5, 1), (21, 28, 5, 1), (24, 44, 6, 1), (45, 33, 5, 0),
               (52, 38, 5, 0), (40, 24, 5, 1), (49, 46, 6, 1), (12, 50, 5, 0), (30, 38, 5, 1)]
    for sx, sy, ln, dark in strokes:
        sgn = 1 if sx < APX else -1
        for t in range(ln):
            x, y = sx - sgn * t, sy + int(t * 0.55)
            if 0 <= y < H and plane[y, x] and ed[y, x] > 1:
                s = px.STEP_OF[img[y, x]]
                img[y, x] = c("thatch", s - 1 if dark else s + 1)
    # moss low on the shaded side
    for mx, my, r in ((55, 42, 1.8), (9, 47, 1.4), (50, 26, 1.3)):
        for y in range(int(my - r), int(my + r) + 1):
            for x in range(int(mx - r * 1.6), int(mx + r * 1.6) + 1):
                if plane[y, x] and ed[y, x] > 1:
                    e = ((x - mx) / (r * 1.6)) ** 2 + ((y - my) / r) ** 2
                    if e < 1 and (e < 0.55 or h2(x, y, 41) > 0.5):
                        img[y, x] = c("leaf", 3 if y < my and x < mx else 2)
    # the ridge: a block cut band of newer straw with hazel liggers (rounded, one pixel narrower
    # at the very top)
    ridge_bot = int(round(rake(APX))) - VERGE
    for y in range(0, ridge_bot + 1):
        halfw = 4 if y > 2 else 3 if y > 0 else 2
        for x in range(APX - halfw, APX + halfw):
            if not plane[y, x] and not (y <= 1):
                continue
            s = 6 if x < APX else 5
            if x in (APX - halfw, APX + halfw - 1):
                s = 2 + (1 if (y // 4) % 2 else 0)
            img[y, x] = c("thatch", s)
            plane[y, x] = True
        if y > 1:
            img[y, APX - 2] = c("bark", 3 if y % 3 else 2)
            img[y, APX + 1] = c("bark", 2 if y % 3 else 1)
            if y % 6 == 2:
                img[y, APX - 1:APX + 1] = c("bark", 4)
    for y in range(3, ridge_bot + 1):
        if (y % 6) in (2, 3):
            if plane[y, APX - 5]:
                img[y, APX - 5] = c("thatch", 2)
            if plane[y, APX + 4]:
                img[y, APX + 4] = c("thatch", 1)
    # the verge lip: rounded roll of cut straw, lit on top, butt ends
    pts = [0, 2, 4, 5, 6, 6]
    for x in range(RL, RR + 1):
        yb, T = lipB[x], lipT[x]
        sh = -1 if x >= APX + 14 else 0
        for d in range(T):
            y = yb - d
            t = d * 5 / max(1, T - 1)
            f = int(t)
            s = pts[f] + (1 if (t - f) > BAYER[y % 4, x % 4] and f < 5 else 0)
            if d == 1 and h2(x, 0, 51) < 0.35:
                s = 1
            img[y, x] = c("thatch", s + (sh if d > 0 else 0))
        # the lip's top corner softens at the ends
        if min(x - RL, RR - x) == 0:
            img[yb - T + 1, x] = c("thatch", 2)
    # outline: the roof silhouette in the warm dark
    full = plane | lip
    p = np.pad(full, 1)
    edge = full & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
    for y, x in zip(*np.nonzero(edge)):
        img[y, x] = c(px.RAMP_OF[img[y, x]], 0)
    for x in range(RL, RR + 1):
        img[lipB[x], x] = c("thatch", 0)
    # soft fringe: break the rule of the outline a little (one px of lighter thatch hangs out)
    for y, x in zip(*np.nonzero(edge)):
        if h2(x, y, 77) < 0.0 and 0 < y < H - 2 and px.RAMP_OF[img[y, x]] == "thatch":
            for dy, dx in ((0, -1), (0, 1), (-1, 0)):
                yy, xx = y + dy, x + dx
                if 0 <= xx < W and not full[yy, xx] and img[yy, xx] == 0 and y < lipB[x] - 6:
                    img[yy, xx] = c("thatch", 0)
                    img[y, x] = c("thatch", 2)
                    full[yy, xx] = True
                    plane[yy, xx] = True
                    break
    return plane, lip


# ================================================================= wall bays and plinth
def wall_bays(img):
    mott = noise(W, H, 5, 4) - 0.5
    bulge = noise(W, H, 13, 3) - 0.5
    lw = np.zeros((H, W), bool)
    for y in range(PLATE + 2, PLINTH - 1):
        for x in range(WL, WR + 1):
            if img[y, x] and px.RAMP_OF[img[y, x]] == "limewash":
                lw[y, x] = True
    # the hatch block is repainted later: treat it as wall here
    for y in range(HY0 - 11, HY1 + 3):
        for x in range(HX0 - 3, HX1 + 4):
            if img[y, x] and px.RAMP_OF[img[y, x]] in ("siding", "void"):
                lw[y, x] = True
    for y in range(PLATE + 2, PLINTH - 1):
        x = WL
        while x <= WR:
            if not lw[y, x]:
                x += 1
                continue
            x0 = x
            while x <= WR and lw[y, x]:
                x += 1
            x1 = x - 1
            bw = x1 - x0 + 1
            for xx in range(x0, x1 + 1):
                dl, dr = xx - x0, x1 - xx
                p_ = (dl + 0.5) / bw
                bul = np.sin(np.pi * min(1, max(0, p_ * 0.85))) if bw > 2 else 0
                dt = y - (PLATE + 2)
                v = 5.0 + 0.3 * mott[y, xx] + 1.7 * (bulge[y, max(0, xx - 2)] - bulge[y, min(W - 1, xx + 2)])
                v -= 0.55 * (xx - WL) / (WR - WL)
                v += 0.5 * bul * min(1, (y - (PLATE + 3)) / 6)
                v -= 1.0 * max(0.0, 1 - dl / 2.2)
                v -= 0.7 * max(0.0, 1 - dr / 2.0)
                # soft shade under the wall plate, ragged lower edge
                edge_y = 6.5 + 2.0 * (h2(xx // 2, 0, 9) - 0.5) + 1.5 * mott[y, xx]
                v -= 2.6 * max(0.0, 1 - dt / edge_y) ** 1.4
                # the sole plate end: a touch of shadow above the plinth
                db = (PLINTH - 2) - y
                v -= 0.8 * max(0.0, 1 - db / 3)
                img[y, xx] = c("limewash", qs(v, xx, y))
    return lw


def plinth(img):
    rng = random.Random(1742)
    # clear stones and the old ramp over the plinth, outside the door and its doorstep
    keep = lambda x: DX0 - 2 <= x <= DX1 + 2
    for y in range(PLINTH, FOOT + 1):
        for x in range(WL - 2, WR + 3):
            if not keep(x):
                img[y, x] = 0
    stones = np.zeros((H, W), int)
    shade = {}
    sid = 1
    # two courses, uneven heights, unequal widths, staggered
    courses = [(PLINTH, rng.choice((3, 4))), (None, None)]
    y0 = PLINTH
    h1 = rng.choice((3, 4))
    courses = [(y0, h1), (y0 + h1, FOOT - (y0 + h1))]  # last row FOOT is the ground line
    for (cy, ch) in courses:
        x = WL - 2 - rng.randint(0, 3)
        while x <= WR + 2:
            w = rng.randint(4, 9)
            hh = max(2, ch + rng.choice((-1, 0, 0, 1)))
            top = cy + rng.choice((0, 0, 1)) if cy == PLINTH else cy + rng.choice((-1, 0, 0))
            for yy in range(top, min(FOOT, top + hh)):
                for xx in range(max(WL - 2, x), min(WR + 2, x + w) + 1):
                    # round the corners: the top corners always, a bottom corner now and then
                    dx0, dx1 = xx - x, x + w - xx
                    dy0, dy1 = yy - top, top + hh - 1 - yy
                    if dy0 == 0 and (dx0 == 0 or dx1 == 0):
                        continue
                    if dy1 == 0 and (dx0 == 0 or dx1 == 0) and w > 4 and (sid % 2):
                        continue
                    stones[yy, xx] = sid
            sid += 1
            x += w + 1
    for y in range(PLINTH, FOOT + 1):
        for x in range(WL - 2, WR + 3):
            if keep(x):
                continue
            sv = stones[y, x]
            if y == FOOT:
                img[y, x] = c("stone", 0)
                continue
            if sv == 0:
                s_ = 1
            else:
                s_ = 3
                if stones[y - 1, x] != sv:
                    s_ = 4
                    if stones[y, x - 1] != sv:
                        s_ = 3
                elif stones[y + 1, x] != sv or stones[y, x + 1] != sv:
                    s_ = 2
                if stones[y, x - 1] != sv and s_ == 3:
                    s_ = 4 if h2(sid, y, 5) > 0.5 else 3
                if x >= WR - 3 and s_ > 1:
                    s_ -= 1
                # a lighter speck of lichen now and then
                if s_ == 3 and h2(x, y, 14) > 0.93:
                    s_ = 4
            img[y, x] = c("stone", s_)
        img[y, WL - 2] = c("stone", 0) if not keep(WL - 2) else img[y, WL - 2]
        img[y, WR + 2] = c("stone", 0)


# ================================================================= hatch and ramp
def hatch(img):
    # clear the old hatch, slide door and ramp pieces on the wall are already restored by the bays
    gx0, gx1 = HX0 - 1, HX1 + 1          # frame columns 44 to 53
    # the slide board in its guides, above the opening: guides run from the lintel down to the sill
    top, bot = HY0 - 8, HY1 + 1
    for y in range(top, bot + 1):
        img[y, gx0] = c("siding", 5)
        img[y, gx0 + 1] = c("siding", 2)
        img[y, gx1] = c("siding", 1)
        img[y, gx1 - 1] = c("siding", 2)
    # the slide board, a plank with a rounded pull tab, raised 2 px above the opening
    by0, by1 = HY0 - 6, HY0 - 3
    for y in range(by0, by1 + 1):
        for x in range(gx0 + 2, gx1 - 1):
            s = 4 if y == by0 else 1 if y == by1 else 3
            if (x - gx0) % 4 == 0 and 0 < y - by0 < by1 - by0:
                s = 2
            img[y, x] = c("siding", s)
    img[by0 - 1, gx0 + 3:gx1 - 2] = c("siding", 1)
    img[by0 - 1, gx0 + 4:gx1 - 3] = c("siding", 5)
    img[by0 - 2, gx0 + 3:gx1 - 3] = c("siding", 1)
    img[by0 + 1, (gx0 + gx1) // 2] = c("stone", 3)  # the pull ring
    # the lintel above the guides
    img[top - 1, gx0 - 1:gx1 + 2] = c("siding", 5)
    img[top, gx0 - 1:gx1 + 2] = c("siding", 3)
    img[top, gx0 - 1] = c("siding", 5)
    img[top, gx1 + 1] = c("siding", 1)
    # the low arched opening: void with cut top corners under a lit head, jambs either side
    ox0, ox1, oy0, oy1 = HX0, HX1, HY0, HY1
    for y in range(oy0, oy1 + 1):
        for x in range(ox0, ox1 + 1):
            img[y, x] = c("void", 0)
    for (x, y) in ((ox0, oy0), (ox1, oy0), (ox0, oy0 + 1), (ox1, oy0 + 1), (ox0 + 1, oy0), (ox1 - 1, oy0)):
        img[y, x] = c("siding", 2 if x < APX + 20 else 1)
    img[oy0 - 1, ox0 - 1:ox1 + 2] = c("siding", 5)
    img[oy0 - 1, ox0 - 1] = c("siding", 5)
    for y in range(oy0, oy1 + 1):
        img[y, ox0 - 1] = c("siding", 4)
        img[y, ox1 + 1] = c("siding", 1)
    # straw spilling at the foot of the opening
    for x, s in ((ox0 + 1, 5), (ox0 + 2, 3), (ox0 + 4, 5), (ox0 + 5, 3), (ox0 + 6, 5)):
        img[oy1, x] = c("thatch", s)
    img[oy1 - 1, ox0 + 2] = c("thatch", 5)
    img[oy1 - 1, ox0 + 5] = c("thatch", 3)
    # the sill: a projecting oak plank, shadow below
    img[HY1 + 1, gx0 - 1:gx1 + 2] = c("siding", 5)
    img[HY1 + 2, gx0 - 1:gx1 + 2] = c("siding", 3)
    img[HY1 + 3, gx0 - 1:gx1 + 2] = c("siding", 1)
    for x in range(gx0, gx1 + 1):
        if (x + HY1) % 2 and img[HY1 + 4, x] and px.RAMP_OF[img[HY1 + 4, x]] == "limewash":
            img[HY1 + 4, x] = c("limewash", 2)
    # the ramp: a solid cleated plank from under the sill down to the ground by the pen
    ys = [(HX0 + 1 + k, HY1 + 4 + int(k * 0.4)) for k in range(17)]
    for k, (x, yt) in enumerate(ys):
        for t, s_ in enumerate((5, 4, 3, 3, 1)):
            y = yt + t
            if y < H:
                img[y, x] = c("siding", s_)
        if yt + 5 < H:
            img[yt + 5, x] = c("siding", 0)
        if k % 4 == 1:  # a cleat across the plank, raised, lit on top
            img[yt - 1, x] = c("siding", 5)
            img[yt, x] = c("siding", 4)
            img[yt + 1, x] = c("siding", 5)
            img[yt + 2, x] = c("siding", 2)
    for dy in range(5):  # the blunt top end tucks under the sill
        pass
    # end of the ramp: a stone to bed it
    ex, ey = ys[-1][0] + 1, ys[-1][1] + 2
    for dx, dy, s in ((0, 0, 3), (1, 0, 2), (0, 1, 1), (1, 1, 1), (-1, 1, 2)):
        if ey + dy < H:
            img[ey + dy, ex + dx] = c("stone", s)


# ================================================================= pen
def pen(img):
    fence = np.zeros((H, W), bool)
    floor = np.zeros((H, W), bool)
    img[63:, PL:] = 0
    rng = random.Random(881)
    # ---- the straw floor: ground inside a fence, shadowed under the back hurdle and the wall
    fn = noise(W, H, 6, 61)
    fy0, fy1 = 73, 96
    for y in range(fy0, fy1 + 1):
        x0 = PL + (1 if y > 90 else 0)
        x1 = 92 - (1 if y > 94 else 0)
        for x in range(x0, x1 + 1):
            if y == fy1 and h2(x, y, 5) > 0.5:
                continue
            floor[y, x] = True
            v = 2.3 + 0.45 * (fn[y, x] - 0.5)
            v -= 1.3 * max(0.0, 1 - (y - fy0) / 4)            # the back hurdle's shadow
            v -= 1.0 * max(0.0, 1 - (x - PL) / 4)               # the house's shadow
            v += 0.4 * max(0.0, 1 - (92 - x) / 5)               # a little light at the right
            img[y, x] = c("dirt", int(round(v)))
    # straw strokes: short, angled, in loose drifts (a heap near the trough, a few lone ones)
    def straw(x, y, ln, ang):
        for t in range(ln):
            xx, yy = x + t, y + int(round(t * ang))
            if 0 <= yy < H and floor[yy, xx]:
                img[yy, xx] = c("thatch", 5 if t < ln - 1 else 4)
                if floor[yy + 1, xx] and t % 2 == 0:
                    img[yy + 1, xx] = c("thatch", 4)
    spots = [(66, 75, 4, 0), (72, 74, 3, 0.3), (84, 76, 4, -0.2), (88, 80, 3, 0.3), (66, 84, 4, -0.2),
             (75, 87, 5, 0.2), (83, 86, 4, 0), (89, 90, 3, 0.3), (68, 92, 4, 0), (78, 92, 5, -0.2),
             (73, 79, 3, 0.4), (85, 82, 4, 0.3), (70, 88, 3, 0), (80, 90, 3, 0.3), (86, 93, 3, 0), (67, 80, 3, 0.3), (65, 78, 5, 0.1), (77, 74, 4, 0.2), (88, 76, 4, 0.1), (71, 90, 4, 0.1), (82, 88, 5, 0.2), (90, 86, 3, 0), (67, 88, 3, 0.2), (79, 83, 4, 0.1), (86, 79, 3, 0.2)]
    for (x, y, ln, ang) in spots:
        straw(x, y, ln, ang)
    # a heap by the trough
    for (x, y) in ((72, 85), (73, 84), (74, 84), (75, 85), (76, 85), (73, 85), (74, 85), (72, 86), (77, 86), (73, 86), (75, 86), (74, 86)):
        img[y, x] = c("thatch", 5 if y == 84 or (x + y) % 3 == 0 else 4 if y == 85 else 3)
    # ---- a small oak trough, rounded ends, feed on top
    tx0, tx1, ty0 = 70, 81, 77
    for y in range(ty0, ty0 + 5):
        for x in range(tx0, tx1 + 1):
            if (y in (ty0, ty0 + 4)) and x in (tx0, tx1):
                continue
            s = 5 if y == ty0 else 1 if y == ty0 + 4 else 3
            if y == ty0 + 1:
                s = 2
            if x in (tx0, tx1):
                s = 2 if x == tx1 else 4
            img[y, x] = c("siding", s)
    for x in range(tx0 + 1, tx1):
        img[ty0 + 1, x] = c("thatch", 3 if x % 2 else 5)
    for x in range(tx0 + 1, tx1 + 2):
        if floor[ty0 + 5, x]:
            img[ty0 + 5, x] = c("dirt", 1)
    # ---- hurdles
    def stake(x, top, foot, outline=True):
        for y in range(top, foot + 1):
            img[y, x] = c("bark", 6 if y == top else 5)
            img[y, x + 1] = c("bark", 3 if y > top else 2)
            if y > foot - 2:
                img[y, x] = c("bark", 4)
            fence[y, x] = fence[y, x + 1] = True
        img[foot, x] = c("bark", 1)
        img[foot, x + 1] = c("bark", 0)
        if top > 0:
            # the head: a notch or a tilt, never a flat ruled line
            kind = int(h2(x, top, 3) * 3)
            if kind == 0:
                img[top, x + 1] = c("bark", 1)
            elif kind == 1:
                img[top - 1, x] = c("bark", 5)
                fence[top - 1, x] = True
                img[top, x + 1] = c("bark", 1)
            else:
                img[top, x] = c("bark", 4)
                img[top, x + 1] = c("bark", 0)

    def rod(x0, x1, y, stakes, band):
        for x in range(x0, x1 + 1):
            near = min(range(len(stakes)), key=lambda i: abs(stakes[i] + 0.5 - x))
            sx = stakes[near]
            over = (near + band) % 2 == 0
            if sx <= x <= sx + 1 and not over:
                continue
            row = y + (0 if over else 1)
            twist = (x // 2 + band) % 3
            img[row, x] = c("bark", 6 if twist == 0 else 5)
            img[row + 1, x] = c("bark", 3)
            fence[row, x] = fence[row + 1, x] = True

    SX = [64, 69, 74, 79, 84, 89, 94]
    # the back hurdle (stakes shorter, rods higher up, grass shows through the gap)
    tops_b = [64, 63, 65, 64, 63, 64, 62]
    for i, sx in enumerate(SX):
        stake(sx, tops_b[i], 73)
    rod(PL, 93, 65, SX, 0)
    rod(PL, 93, 70, SX, 1)
    # the right side seen edge-on: a thin woven strip, mid stakes heads poking up, rods dashes
    for y in range(64, 98):
        img[y, 94] = c("bark", 4 if y % 3 else 5)
        img[y, 95] = c("bark", 1)
        fence[y, 94] = fence[y, 95] = True
    for ry in range(66, 96, 5):
        k = (ry // 5) % 2
        for dy in range(2):
            img[ry + dy, 93] = c("bark", 4 if dy == 0 else 2)
            fence[ry + dy, 93] = True
        img[ry, 94] = c("bark", 5)
    for hy in (75, 83, 91):  # mid stake heads, uneven
        img[hy - 2, 94] = c("bark", 5)
        img[hy - 2, 95] = c("bark", 1)
        img[hy - 1, 94] = c("bark", 4)
        img[hy - 1, 95] = c("bark", 2)
        fence[hy - 2:hy, 94:96] = True
    # the front hurdle, knee high: heads at 85 to 87, rods at 88 and 93, gap between
    tops_f = [86, 85, 87, 85, 86, 87, 85]
    for i, sx in enumerate(SX):
        stake(sx, tops_f[i], 97)
    rod(PL, 93, 88, SX, 0)
    rod(PL, 93, 94, SX, 1)
    # the hurdle ends on the house wall: one short post against the plinth
    return fence, floor


# ================================================================= winter snow
def snow(a, plane, fence, floor, lip):
    out = a.copy()
    step = lambda x, y: px.STEP_OF[a[y, x]] if a[y, x] else 0
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < H and 0 <= x < W and a[y, x] else None
    ed = erode_dist(plane, 6)
    n = smooth1(W, 4, 101)
    for y in range(H):
        for x in range(W):
            if not plane[y, x] or step(x, y) == 0 or ramp(x, y) not in ("thatch", "leaf", "bark"):
                continue
            dist = abs(x + 0.5 - APX) / (APX - RL)
            yb = int(round(rake(x))) - VERGE
            # a soft lower edge at the side eaves: the snow stops higher and in rounded lumps
            reach = 2 + 2.5 * n[x] + (3.5 * (dist - 0.55) / 0.45 if dist > 0.55 else 0)
            if y > yb - reach and dist > 0.55:
                continue
            if ed[y, x] <= 1 and h2(x, y, 82) < 0.3:
                continue
            left = x < APX
            v = 7 if left else 5
            if not left and abs(x - APX) < 8 and (x + y) % 2 == 0:
                v = 7
            if ed[y, x] <= 2 or dist > 0.85:
                v = 5 if left else 3
            out[y, x] = c("lawn", v)
    for y in range(H):  # no stray straw dots in the blanket away from the side eaves
        for x in range(W):
            if plane[y, x] and px.RAMP_OF[out[y, x]] in ("thatch", "leaf", "bark") and ed[y, x] > 1 \
                    and abs(x + 0.5 - APX) / (APX - RL) < 0.5:
                out[y, x] = c("lawn", 5 if x >= APX else 7)
    # the verge: a lip of snow on its top in rounded runs
    x = RL
    while x <= RR:
        run = 4 + int(5 * h2(x, 2, 83))
        if h2(x, 3, 84) < 0.75 or abs(x - APX) < 10:
            for xx in range(x, min(RR + 1, x + run)):
                col = np.nonzero(lip[:, xx])[0]
                if not len(col):
                    continue
                t = col.min()
                prof = 2 + (1 if run >= 6 and x + 1 < xx < x + run - 2 else 0)
                for d in range(prof):
                    if lip[t + d, xx] and step(xx, t + d) > 0:
                        out[t + d, xx] = c("lawn", 7 if d == 0 else 5)
        x += run
    # caps: hurdle rods and stake heads, the plinth stone tops, the hatch sill, ramp, trough
    for y in range(1, H):
        for x in range(W):
            r = ramp(x, y)
            if r is None or ramp(x, y - 1) == r:
                continue
            stake_col = x in (64, 65, 69, 70, 74, 75, 79, 80, 84, 85, 89, 90, 94, 95)
            capped = (fence[y, x] and r == "bark" and (stake_col or (h2(x // 3, y, 9) > 0.7 and y < 90 and y not in (69, 70)))) \
                or (r == "stone" and PLINTH <= y <= PLINTH + 2 and not DX0 - 2 <= x <= DX1 + 2 and h2(x, y, 6) > 0.15) \
                or (r == "siding" and ((y > HY1 + 2 and x >= HX0 and x <= 66) or (y == 77 and floor[y, x])))
            if not capped:
                continue
            if step(x, y) == 0 and ramp(x, y - 1) is None:
                out[y - 1, x] = c("lawn", 7)
                out[y, x] = c("lawn", 5)
            else:
                out[y, x] = c("lawn", 7)
                if ramp(x, y + 1) == r:
                    out[y + 1, x] = c("lawn", 5)
    # round the snow caps: a rod's cap is one px thicker over its crest
    for y in range(2, H - 1):
        for x in range(1, W - 1):
            if fence[y, x] and ramp(x, y) == "bark" and ramp(x, y - 1) is None and h2(x, y, 8) > 0.5 and x in (64, 69, 74, 79, 84, 89, 94):
                out[y - 1, x] = c("lawn", 7)
    # the pen floor under snow, the shadow side kept darker
    for y in range(H):
        for x in range(W):
            if floor[y, x] and not fence[y, x] and px.RAMP_OF[out[y, x]] in ("dirt", "thatch"):
                if h2(x // 2, y // 2, 85) > 0.9:
                    continue
                out[y, x] = c("lawn", 5 if x <= PL + 1 or y <= 76 else 7)
    return out


def main():
    os.makedirs(os.path.dirname(SEED_COPY), exist_ok=True)
    if not os.path.exists(SEED_COPY):
        shutil.copy(SRC, SEED_COPY)
    img = px.read_indexed(SEED_COPY).copy()
    # restore limewash behind the old hatch block, so the bays recompute cleanly
    for y in range(FOOT + 1, H):  # the old ramp's tail beside the doorstep
        for x in range(46, PL):
            if img[y, x] and px.RAMP_OF[img[y, x]] == "siding":
                img[y, x] = 0
    plane, lip = roof(img)
    lw = wall_bays(img)
    plinth(img)
    hatch(img)
    fence, floor = pen(img)
    px.write_indexed(img, SRC)
    px.write_indexed(snow(img, plane, fence, floor, lip), os.path.join(HERE, "coop-winter.png"))
    print("wrote coop and coop-winter", img.shape)


if __name__ == "__main__":
    main()
