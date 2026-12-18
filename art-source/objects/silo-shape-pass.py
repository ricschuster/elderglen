#!/usr/bin/env python3
"""silo-shape-pass: the F3sb shape pass on the silo (note 137, ruling 6), reproducible.

Reads the F3sa seed PNG (objects/silo.png as the seed wrote it, kept as build/silo-f3sa.png and
build/silo-winter-f3sa.png when this script first runs, so a rerun is deterministic) and redraws
at shape level. The PNGs are the source afterwards; silo-seed.py is frozen. Size 48 by 124,
anchor (24, 123), footprint, hatch (x 19 to 28, rows 60 to 71) and palette unchanged; the
finial, the hatch, its lintel, sill and hinges are kept from the seed.

  1. Tower: fieldstone, not cut block. Stones laid per course in drum coordinates (arc length
     round the tower, rows down along the curved courses), unequal widths and heights, each
     stone a rounded blob that may bulge into the next course, so the joints wander; lit tops
     toward the upper left, a shaded underside on the right, joints dark; bigger, taller stones
     in the lowest courses. Lit left, shade right, the stones narrow toward the edges.
  2. Plinth drum: bigger, coarser stones in two rough courses, stronger tone change stone to
     stone, capstones on the ledge lip with breaks between them.
  3. Cap: the same cone raster with a slight bell kick at the eave (the radius flares by about a
     pixel over the last courses); one outline tone; shingles vary one step within their tone,
     butt shadows broken (not every shingle) so the courses read without banding.
  4. The hay fork redrawn: a clean two pixel shaft, a ferrule, a crossbar and three light iron
     tines, the outer two splayed, against the tower's shaded side.
  5. Winter: built from this summer picture: snow on the cap with a ragged but run-wise lower
     edge and a shade line, the plinth ledge snow two pixels thick over the lip with a shadow
     under its overhang, the finial, lintel and sill caps.

Run from art-source/:  python3 objects/silo-shape-pass.py
"""
import math
import os
import random
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

I = px.INDEX_OF
W, H = 48, 124
CX, K = 24.0, 0.32
R, RP, RC = 17.0, 20.0, 21.5
TOP_C, PL_TOP, PL_BOT, TIP = 47, 105, 116, 12
HATCH = (19, 60, 28, 71)
FOOT = 123

SRC = os.path.join(HERE, "silo.png")
SRC_W = os.path.join(HERE, "silo-winter.png")
SEED = os.path.join(HERE, "..", "build", "silo-f3sa.png")
SEED_W = os.path.join(HERE, "..", "build", "silo-winter-f3sa.png")


def c(ramp, s):
    top = max(k for (r, k) in I if r == ramp)
    return I[(ramp, int(min(top, max(0, s))))]


def h2(x, y, salt=0):
    n = (x * 374761393 + y * 668265263 + salt * 2246822519) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536


def e(dx, r):
    q = 1 - (dx / r) ** 2
    return K * r * math.sqrt(q) if q > 0 else 0.0


def lambert(n):
    n = max(-1.0, min(1.0, n))
    return max(0.0, -0.55 * n + 0.83 * math.sqrt(1 - n * n))


def ramp(img, x, y):
    v = img[y, x]
    return px.RAMP_OF[v] if v else None


# ================================================================= fieldstone
def layout(rng, u0, u1, vtot, course_fn):
    """Courses of stones: course_fn(v) gives (heights, (wmin, wmax)) for a course starting at v.
    Each stone: centre, half sizes, a weight; may bulge into the next course."""
    stones, v = [], 0.0
    while v < vtot:
        hs, (wa, wb) = course_fn(v)
        hgt = rng.choice(hs)
        u = u0 - rng.uniform(0, wb)
        while u < u1:
            w = rng.uniform(wa, wb)
            stones.append(dict(uc=u + w / 2 + rng.uniform(-0.6, 0.6), vc=v + hgt / 2 + rng.uniform(-0.5, 0.5),
                               hw=w / 2 + 0.4, hh=hgt / 2 + 0.4, wt=rng.uniform(0.8, 1.2),
                               tone=rng.random(), u0=u, u1=u + w))
            u += w
        v += hgt
    return stones


def nearest(stones, u, v):
    best, bi = 9e9, -1
    for i, s in enumerate(stones):
        if abs(v - s["vc"]) > s["hh"] + 4 or abs(u - s["uc"]) > s["hw"] + 6:
            continue
        m = ((abs(u - s["uc"]) / s["hw"]) ** 3 + (abs(v - s["vc"]) / s["hh"]) ** 3) * s["wt"]
        if m < best:
            best, bi = m, i
    return bi


def fieldstone(img, region, uv, stones, nfun, coarse=False, bias=0.0):
    """Paint the region (a bool mask) as fieldstone. uv(x, y) gives drum coordinates, nfun(x)
    the drum normal n = dx / r for the light."""
    ids = np.full((H, W), -1, int)
    for y, x in zip(*np.nonzero(region)):
        ids[y, x] = nearest(stones, *uv(x, y))

    def other(x, y, i):
        return not (0 <= x < W and 0 <= y < H) or not region[y, x] or ids[y, x] != i

    count = {}
    for i in ids[region]:
        count[i] = count.get(i, 0) + 1
    for y, x in zip(*np.nonzero(region)):
        i = ids[y, x]
        n = nfun(x)
        lit = lambert(n)
        st = stones[i]
        mortar = (y + 1 < H and region[y + 1, x] and ids[y + 1, x] != i) or \
                 (abs(n) < 0.88 and x + 1 < W and region[y, x + 1] and ids[y, x + 1] != i)
        top = other(x, y - 1, i)
        # round the stone's top corners: the corner pixel goes to the joint on decent stones
        if not mortar and top and count[i] > 7 and (other(x - 1, y, i) or other(x + 1, y, i)) \
                and abs(n) < 0.8:
            mortar = True
        if mortar:
            img[y, x] = c("stone", 1 if lit > 0.4 else 0)
            continue
        s = 0.9 + 2.3 * lit + bias
        t = st["tone"]
        if t < (0.2 if coarse else 0.16):
            s -= 1
        elif t > (0.82 if coarse else 0.9) and lit > 0.45:
            s += 0.6
        u, _ = uv(x, y)
        bottom = (y + 1 < H and region[y + 1, x] and ids[y + 1, x] != i) or \
                 (y + 2 < H and region[y + 2, x] and ids[y + 2, x] != i and count[i] > 12)
        if top and lit > 0.3 and u < st["uc"] + st["hw"] * 0.45:
            s += 1                              # the lit, rounded top, toward the light
        elif bottom and u > st["uc"] - st["hw"] * 0.2 and lit > 0.35:
            s -= 0.8                            # the underside, toward the shade
        img[y, x] = c("stone", max(1, min(4, int(round(s)))))
    return ids


# ================================================================= the cap
def cone():
    """The cone raster (the seed's), with a slight bell kick: the radius flares at the eave."""
    depth = np.full((H, W), -9.0)
    cone_s = np.zeros((H, W))
    cone_t = np.zeros((H, W))
    NS, NT = 600, 720
    for i in range(NS + 1):
        s = i / NS
        rad = s * RC + 1.1 * max(0.0, (s - 0.8) / 0.2) ** 2
        for jj in range(NT):
            th = (jj / NT) * 2 * math.pi - math.pi
            x = CX + rad * math.sin(th)
            y = TIP + s * (TOP_C - TIP) + s * K * RC * math.cos(th)
            xi, yi = int(math.floor(x)), int(math.floor(y))
            if 0 <= xi < W and 0 <= yi < H and math.cos(th) > depth[yi, xi]:
                depth[yi, xi] = math.cos(th)
                cone_s[yi, xi] = s
                cone_t[yi, xi] = th
    return depth > -9, cone_s, cone_t


def paint_cap(img, cap, cone_s, cone_t):
    NC = 10
    for y in range(TIP + 1, H):
        for x in range(W):
            if not cap[y, x]:
                continue
            s, th = cone_s[y, x], cone_t[y, x]
            n = math.sin(th)
            lit = lambert(n) - 0.08 * (1 - s)
            lev = 2 if lit > 0.82 else 1 if lit > 0.5 else 0
            k = min(NC - 1, int(s * NC))
            within = s * NC - k
            count = max(5, int(round(2 * math.pi * RC * (k + 1) / NC / 4.5)))
            a = (th + math.pi) / (2 * math.pi) * count + 0.5 * k
            j = int(math.floor(a)) % count
            r = h2(k, j, 13)
            tone = "silver" if r < 0.15 else "newer" if r > 0.95 else "oak"
            rmp, base = {"oak": ("bark", 4), "silver": ("timber", 2), "newer": ("siding", 3)}[tone]
            r2 = h2(k, j, 31)
            if tone == "oak" and k > 1:
                base += -1 if r2 < 0.12 else 1 if r2 > 0.9 and lev > 0 else 0
            v = base + lev - (1 if n > 0.72 else 0)
            if within > 0.78 and k > 0 and h2(k, j, 17) < 0.72:
                v -= 2                              # the butt shadow, broken shingle by shingle
            elif (a % 1) < count / 360 * 6 and lev < 2 and k > 1:
                v -= 1                              # a joint, faint on the lit side
            if rmp == "timber":
                v = max(1, v)
            img[y, x] = c(rmp, v)
    capb = {}
    for x in range(W):
        col = np.nonzero(cap[:, x])[0]
        if not len(col):
            continue
        b = col.max()
        capb[x] = b
        lit = lambert((x + 0.5 - CX) / RC)
        img[b, x] = c("timber", 0)                  # the drip edge
        img[b - 1, x] = c("bark", 6 if lit > 0.8 else 5 if lit > 0.45 else 4)
    return capb


# ================================================================= build
def build(seed):
    img = np.zeros((H, W), np.uint8)
    img[:TIP + 1] = seed[:TIP + 1]                  # the finial and its collar shadow
    rng = random.Random(3117)

    # ---------------------------------------------------- plinth: ledge, capstone lip, face
    face = np.zeros((H, W), bool)
    lip = {}
    for x in range(W):
        dx = x + 0.5 - CX
        if abs(dx) > RP:
            continue
        ep = e(dx, RP)
        lit = lambert(dx / RP)
        ly = int(round(PL_TOP + ep))
        lip[x] = ly
        for y in range(int(math.floor(PL_TOP - ep)), ly):
            img[y, x] = c("stone", 4 if lit > 0.45 else 3)
        for y in range(ly + 1, int(round(PL_BOT + ep)) + 1):
            face[y, x] = True
    # capstones on the lip: runs of lit stone with a dark break between them
    x = min(lip)
    while x <= max(lip):
        run = 5 + int(5 * h2(x, 1, 41))
        for xx in range(x, min(max(lip) + 1, x + run)):
            lit = lambert((xx + 0.5 - CX) / RP)
            img[lip[xx], xx] = c("stone", 4 if lit > 0.55 else 3 if lit > 0.3 else 2)
            if xx == x and xx > min(lip):
                img[lip[xx], xx] = c("stone", 1)
                if lip[xx] - 1 >= 0 and img[lip[xx] - 1, xx]:
                    img[lip[xx] - 1, xx] = c("stone", 2 if lit > 0.45 else 1)   # a joint across the ledge
        x += run
    pst = layout(rng, -RP * 1.6, RP * 1.6, 13,
                 lambda v: ((5, 6, 6), (8.0, 14.0)))

    def puv(x, y):
        dx = x + 0.5 - CX
        return RP * math.asin(max(-1.0, min(1.0, dx / RP))), y - (PL_TOP + e(dx, RP)) - 1

    fieldstone(img, face, puv, pst, lambda x: (x + 0.5 - CX) / RP, coarse=True, bias=-0.35)
    for x, ly in lip.items():                        # the shadow under the ledge's lip
        if face[ly + 1, x]:
            img[ly + 1, x] = c("stone", 1 if lambert((x + 0.5 - CX) / RP) > 0.4 else 0)

    # ---------------------------------------------------- tower
    region = np.zeros((H, W), bool)
    seam = {}
    for x in range(W):
        dx = x + 0.5 - CX
        if abs(dx) > R:
            continue
        et = e(dx, R)
        seam[x] = int(round(PL_TOP + et))
        for y in range(int(TOP_C + et) - 1, seam[x]):
            region[y, x] = True
    x0, y0, x1, y1 = HATCH
    keep = np.zeros((H, W), bool)                   # the hatch kept from the seed
    for y in range(y0 - 5, y1 + 5):
        for x in range(x0 - 3, x1 + 4):
            r = ramp(seed, x, y)
            if r is None:
                continue
            hinge = r == "stone" and x0 - 1 <= x <= x0 + 6 and y in (y0 + 2, y0 + 3, y1 - 2, y1 - 1)
            sill = r == "stone" and y in (y1 + 1, y1 + 2) and x0 - 2 <= x <= x1 + 2
            if r != "stone" or hinge or sill:
                keep[y, x] = True
    region &= ~keep
    VT = PL_TOP - TOP_C

    def course(v):
        if v > VT - 11:
            return (5, 6), (8.0, 13.0)              # the big low stones
        return (3, 4, 4, 5), (4.5, 9.5)

    tst = layout(rng, -R * 1.6, R * 1.6, VT + 2, course)

    def tuv(x, y):
        dx = x + 0.5 - CX
        return R * math.asin(max(-1.0, min(1.0, dx / R))), y - (TOP_C + e(dx, R))

    fieldstone(img, region, tuv, tst, lambda x: (x + 0.5 - CX) / R)
    for x, y in seam.items():
        img[y, x] = c("stone", 1 if lambert((x + 0.5 - CX) / R) > 0.3 else 0)
    for y, x in zip(*np.nonzero(keep)):
        img[y, x] = seed[y, x]

    # ---------------------------------------------------- cap, its shadow on the tower
    cap, cone_s, cone_t = cone()
    capb = paint_cap(img, cap, cone_s, cone_t)
    for x, b in capb.items():
        lit = lambert((x + 0.5 - CX) / R)
        for d, drop in ((1, 9), (2, 2), (3, 1)):
            y = b + d
            if ramp(img, x, y) == "stone":
                s = 0 if d == 1 and lit < 0.4 else max(1, px.STEP_OF[img[y, x]] - drop)
                img[y, x] = c("stone", s)

    # ---------------------------------------------------- outline
    op = img > 0
    pad = np.pad(op, 1)
    edge = op & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    for y, x in zip(*np.nonzero(edge)):
        if y <= TIP:
            continue
        img[y, x] = c("bark", 0) if cap[y, x] else c(px.RAMP_OF[img[y, x]], 0)

    # ---------------------------------------------------- the hay fork, against the shade side
    for y in range(91, FOOT + 1):                   # the shaft, foot (45, 123) to (41, 91)
        x = int(round(45 - (FOOT - y) * 4 / 32))
        img[y, x] = c("siding", 4 if (y // 9) % 2 else 5)
        img[y, x + 1] = c("siding", 1)
    img[89:91, 41] = c("stone", 2)                  # the ferrule
    img[89:91, 42] = c("stone", 0)
    img[88, 39:45] = c("stone", 3)                  # the crossbar
    img[88, 44] = c("stone", 1)
    tines = {39: [(38, 82), (38, 83), (39, 84), (39, 85), (39, 86), (39, 87)],
             41: [(41, y) for y in range(82, 88)],
             43: [(44, 82), (44, 83), (43, 84), (43, 85), (43, 86), (43, 87)]}
    for pts in tines.values():
        for (tx, ty) in pts:
            img[ty, tx] = c("stone", 4 if ty > 82 else 3)
    return img, cap, cone_s, cone_t, lip, seam


def winter(a, cap, cone_s, cone_t, lip, seam):
    out = a.copy()
    # the cap: snow above a bare eave band; the lower edge ragged in runs of 2 to 4 columns
    edge_at = {}
    x = 0
    while x < W:
        run = 2 + int(3 * h2(x, 2, 51))
        drop = 0.02 * math.sin(x * 0.45) + (0.035 if h2(x, 3, 52) < 0.3 else 0) - 0.015 * h2(x, 4, 53)
        for xx in range(x, min(W, x + run)):
            edge_at[xx] = 0.77 + drop
        x += run
    for y in range(TIP + 1, H):
        for x in range(W):
            if not cap[y, x] or not a[y, x] or px.STEP_OF[a[y, x]] == 0:
                continue
            n = math.sin(cone_t[y, x])
            if cone_s[y, x] > edge_at[x] or abs(n) > 0.96:
                continue
            out[y, x] = c("lawn", 7 if n < -0.15 else 6 if n < 0.35 else 5)
    for x in range(W):
        col = [y for y in range(H) if out[y, x] and px.RAMP_OF[out[y, x]] == "lawn"]
        if col:
            out[max(col), x] = c("lawn", 4)
            if max(col) + 1 < H and cap[max(col) + 1, x] and px.STEP_OF[out[max(col) + 1, x]] > 0:
                out[max(col) + 1, x] = c("bark", 2)          # the snow's shadow on the shingles
    out[0, 23] = c("lawn", 7)                                 # the finial's top and its ball
    out[TIP - 8, int(CX) - 3:int(CX) + 1] = c("lawn", 7)
    # the plinth ledge: snow on the ledge, over the lip, one row of overhang, a shadow under it
    for x, ly in lip.items():
        dx = x + 0.5 - CX
        lit = lambert(dx / RP)
        top = int(math.floor(PL_TOP - e(dx, RP)))
        for y in range(top - (1 if abs(dx) > R else 0), ly + 2):
            if x in seam and y <= seam[x]:
                continue
            if y < 0 or (a[y, x] == 0 and y >= top):
                continue
            sv = 7 if lit > 0.6 else 6 if lit > 0.35 else 5
            out[y, x] = c("lawn", sv - (1 if y == ly + 1 else 0))
        if abs(dx) < RP - 1 and h2(x, 5, 54) < 0.8:
            out[ly + 2, x] = c("stone", 0)
        if h2(x, 6, 55) < 0.12 and abs(dx) < RP - 2:
            out[ly + 2, x] = c("lawn", 4)                     # a drip
    for x, ly in lip.items():                        # the ledge snow's ends against the sky
        for y in range(ly - 8, ly + 2):
            if out[y, x] and px.RAMP_OF[out[y, x]] == "lawn" and (x in (0, W - 1) or not out[y, x - 1] or not out[y, x + 1] or not out[y - 1, x]):
                out[y, x] = c("lawn", 4)
    x0, y0, x1, y1 = HATCH
    out[y1 + 1, x0 - 2:x1 + 3] = c("lawn", 7)
    out[y0 - 5, x0 - 3:x1 + 4] = c("lawn", 7)
    return out


def main():
    os.makedirs(os.path.dirname(SEED), exist_ok=True)
    if not os.path.exists(SEED):
        shutil.copy(SRC, SEED)
        shutil.copy(SRC_W, SEED_W)
    seed = px.read_indexed(SEED).copy()
    img, cap, cs_, ct_, lip, seam = build(seed)
    px.write_indexed(img, SRC)
    px.write_indexed(winter(img, cap, cs_, ct_, lip, seam), SRC_W)
    print("wrote silo and silo-winter", img.shape)


if __name__ == "__main__":
    main()
