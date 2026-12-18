#!/usr/bin/env python3
"""barn-shape-pass: the F2bb shape pass on the base barn (note 137), reproducible.

Reads the F2ba seed PNGs (objects/barn.png and barn-winter.png as the seed wrote them, kept as
build/barn-f2ba.png and build/barn-winter-f2ba.png when this script first runs, so a rerun is
deterministic) and redraws at shape level. The PNGs are the source afterwards; barn-seed.py is
frozen. Size 112 by 128, anchor (56, 127), footprint, door opening (x 44 to 67, rows 82 to 123),
door tile, the cross gable (the big tier's loft door spot), the right bay window (the deluxe's
second door spot) and the left bay (its stone end wall) are unchanged. Helpers from the coop's
shape pass (objects/coop-shape-pass.py).

  1. Silhouette: a long thatched hip roof, straight hip slopes from a longer ridge (x 20 to 91),
     softly rounded only at the shoulders and the eave; the hip ends shown as narrow planes (left
     lit, right in shade) inside the outline; top kept at row 8, eave lip at rows 74 to 79.
  2. Main thatch: the cottage's value, rounded lumpy planes (an embossed broad field, no dither),
     lighter toward the ridge, a dark line above the lip, straw streaks placed one by one down the
     fall, ragged hip edges with a few straw ends; the seed's stray moss pixels removed.
  3. Cross gable: planes lumped the same way, a swept valley into the main thatch (gutter shade,
     straw ends crossing it), the gable ridge ending in a rounded cap on the main roof, the
     coop's verge lip (thicker and rounder at the apex and the ends).
  4. Doors: four planks per leaf with grooves and lit edges, three ledges with cast shadows, Z
     braces from the hinge side, dark iron straps with rivets and pintles, a wooden latch bar.
  5. Plinth of unequal rounded fieldstones; the bays repainted with a daub bulge and soft shade
     under the wall plate (the coop's bays).
  6. Winter: built from this summer picture plus snow: wet thatch, a ragged snow edge per column
     with eave thatch below, lumps with blue grey undersides, drips, a snow lip on the verges, the
     right hip in shade, the ridge roll showing through.

Run from art-source/:  python3 objects/barn-shape-pass.py
"""
import importlib.util
import os
import random
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

_spec = importlib.util.spec_from_file_location("coop_shape", os.path.join(HERE, "coop-shape-pass.py"))
cs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cs)
c, h2, noise, smooth1, erode_dist = cs.c, cs.h2, cs.noise, cs.smooth1, cs.erode_dist

W, H = 112, 128
RIDGE_TOP, RIDGE_Y = 8, 14          # ridge band top row; the plane's top
RX0, RX1 = 20, 91                   # the ridge band's ends (longer than the seed's 24 to 87)
LIP_T, EAVE = 74, 79                # the main eave lip rows
WL, WR, PLATE, MID, FOOT, PLINTH = 4, 107, 80, 100, 123, 117
DX0, DX1, DY0 = 44, 67, 82
GC, GHW, G_EAVE, G_APEX, G_DEPTH, G_VERGE = 56, 25, 82, 44, 14, 6
GL, GR = 36, 76

SRC = os.path.join(HERE, "barn.png")
SRC_W = os.path.join(HERE, "barn-winter.png")
SEED = os.path.join(HERE, "..", "build", "barn-f2ba.png")
SEED_W = os.path.join(HERE, "..", "build", "barn-winter-f2ba.png")


def g_rake(x):
    return G_EAVE - (G_EAVE - G_APEX) * (1 - abs(x + 0.5 - GC) / GHW)


def rs(img, x, y):
    v = img[y, x]
    return (px.RAMP_OF[v], px.STEP_OF[v]) if v else (None, 0)


def declump(img, mask, ramp="thatch"):
    """Lone pixels (no 4 neighbour of the same index inside the mask) take the commonest
    neighbour: no noise, no dither."""
    out = img.copy()
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            if not mask[y, x] or rs(img, x, y)[0] != ramp:
                continue
            nb = [img[y + dy, x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                  if mask[y + dy, x + dx]]
            if len(nb) >= 3 and img[y, x] not in nb:
                out[y, x] = max(set(nb), key=nb.count)
    img[:] = out


# ================================================================= main roof
def outline_x(y, jit):
    """The left outline column of the main roof at row y; the right mirrors it."""
    if y < RIDGE_Y - 2:
        return RX0 + {RIDGE_TOP: 3, RIDGE_TOP + 1: 1}.get(y, 0)
    t = (y - RIDGE_Y) / (LIP_T - 1 - RIDGE_Y)
    x = 17.0 - 16.0 * t                                   # a straight hip slope
    x += 3.0 * max(0.0, 1 - (y - (RIDGE_Y - 2)) / 5) ** 2  # a soft shoulder off the ridge
    x -= 1.2 * max(0.0, (y - 65) / 8) ** 2                 # and a soft swell into the eave
    if 18 < y < 70:
        x += jit[y]
    return x


def hip_line(y):
    """The hip (front plane to hip end plane) on the left: from the ridge end to near the eave
    corner."""
    t = (y - RIDGE_Y + 1) / (LIP_T - RIDGE_Y + 1)
    return RX0 - 0.5 - 11.5 * t


def main_roof(img, rng):
    jit = [round((v - 0.5) * 1.3) for v in smooth1(H, 5, 201)]
    jitr = [round((v - 0.5) * 1.3) for v in smooth1(H, 5, 202)]
    keep = np.zeros((H, W), bool)                 # the cross gable's wall block, kept from the seed
    for x in range(GL - 1, GR + 2):
        keep[int(g_rake(x)) + 1:PLATE, x] = True
    # clear the seed's roof outside the cross gable's wall block (rows above the wall plate)
    for y in range(0, PLATE - 1):
        for x in range(W):
            if GL - 1 <= x <= GR + 1 and y > g_rake(x):
                continue
            img[y, x] = 0
    plane = np.zeros((H, W), bool)
    lhip = np.zeros((H, W), bool)
    rhip = np.zeros((H, W), bool)
    for y in range(RIDGE_Y - 2, LIP_T):
        xl = outline_x(y, jit)
        xr = W - 1 - outline_x(y, jitr)
        hl, hr = hip_line(y), W - 1 - hip_line(y)
        for x in range(W):
            if xl <= x + 0.5 and x - 0.5 <= xr:
                plane[y, x] = True
                if x + 0.5 < hl:
                    lhip[y, x] = True
                elif x - 0.5 > hr:
                    rhip[y, x] = True
    lip = np.zeros((H, W), bool)
    for y in range(LIP_T, EAVE + 1):
        inset = 1 if y in (LIP_T, EAVE) else 0
        lip[y, inset:W - inset] = True
    plane &= ~keep
    lip &= ~keep
    front = plane & ~lhip & ~rhip
    # the lumpy field: an embossed broad noise (lit to the upper left), plus a slow drift
    n7 = noise(W, H, 7, 211)
    n13 = noise(W, H, 13, 212) - 0.5
    emb = np.zeros((H, W))
    emb[1:-1, 1:-1] = n7[:-2, :-2] - n7[2:, 2:]
    ed = erode_dist(plane, 4)
    for y in range(H):
        for x in range(W):
            if not plane[y, x]:
                continue
            u = (y - RIDGE_Y) / (LIP_T - 1 - RIDGE_Y)
            if lhip[y, x]:
                v = 5.0 - 0.9 * u + 1.8 * emb[y, x]
            elif rhip[y, x]:
                v = 2.6 - 0.5 * u + 1.2 * emb[y, x]
            else:
                v = 4.75 - 1.6 * u + 2.6 * emb[y, x] + 0.5 * n13[y, x]
                v -= 0.6 * max(0.0, 1 - (hip_line(y) * -1 + W - 1 - x) / 8)   # toward the right hip
                v += 0.3 * max(0.0, 1 - (x - hip_line(y)) / 6)                # a lit hip arris
                v = max(v, 3.6 - 1.2 * u)                                     # no dark holes
            if ed[y, x] == 2:
                v -= 0.8
            if y == LIP_T - 1:
                v = min(v, 2.2 if not rhip[y, x] else 1.4)                     # dark line over the lip
            img[y, x] = c("thatch", int(round(min(5.4, v))))
    # the hip arrises: a lit seam on the left, a dark one on the right
    for y in range(RIDGE_Y, LIP_T - 1):
        for x in range(W):
            if not plane[y, x] or ed[y, x] < 2:
                continue
            if lhip[y, x] and x + 1 < W and front[y, x + 1]:
                img[y, x + 1] = c("thatch", 5 if y % 7 else 4)
            if rhip[y, x] and front[y, x - 1]:
                img[y, x] = c("thatch", 1 if y % 5 else 2)
    declump(img, plane)
    # straw streaks one by one down the fall (front: straight down; hips: out and down)
    placed = []
    for _ in range(400):
        if len(placed) >= 120:
            break
        x, y = rng.randint(2, W - 3), rng.randint(RIDGE_Y + 4, LIP_T - 5)
        if not plane[y, x] or ed[y, x] < 3 or any(abs(x - a) < 3 and abs(y - b) < 6 for a, b in placed):
            continue
        placed.append((x, y))
        ln = rng.randint(3, 7)
        dark = rng.random() < (0.7 if y > 35 else 0.4)
        dx = -0.35 if lhip[y, x] else 0.35 if rhip[y, x] else 0
        for t in range(ln):
            xx, yy = int(round(x + dx * t)), y + t
            if plane[yy, xx] and ed[yy, xx] >= 2 and yy < LIP_T - 1:
                s = px.STEP_OF[img[yy, xx]]
                img[yy, xx] = c("thatch", s - 1 if dark else min(6, s + 1))
    # no moss: the seed's stray green pixels go (none placed)
    # the ridge: a block cut band, rounded top and ends, two hazel liggers, a scalloped skirt
    ridge = np.zeros((H, W), bool)
    for y in range(RIDGE_TOP, RIDGE_Y + 3):
        ins = {RIDGE_TOP: 3, RIDGE_TOP + 1: 1}.get(y, 0)
        ins += {RIDGE_Y + 1: 1, RIDGE_Y + 2: 2}.get(y, 0)
        for x in range(RX0 + ins, RX1 - ins + 1):
            ridge[y, x] = True
            s = 6 if y < RIDGE_Y - 3 else 5
            if x > RX1 - 7:
                s -= 1
            if x < RX0 + 3 + ins:
                s = 5
            img[y, x] = c("thatch", s)
    for ly in (RIDGE_Y - 3, RIDGE_Y):
        for x in range(RX0 + 2, RX1 - 1):
            img[ly, x] = c("bark", 3 if (x + ly) % 3 else 2)
    sk = RIDGE_Y + 3
    for x in range(RX0 + 2, RX1 - 1):
        k = (x - RX0 - 2) % 6
        if k in (1, 2, 3, 4):
            img[sk, x] = c("thatch", 5 if x < RX1 - 6 else 4)
            ridge[sk, x] = True
            if k in (2, 3):
                img[sk + 1, x] = c("thatch", 2)
        else:
            img[sk, x] = c("thatch", 2)
    lipb = paint_lip(img, lip)
    return plane, lhip, rhip, ridge, lip, lipb


def paint_lip(img, lip):
    """The main eave lip, the coop's rounded roll: lit on top, butt ends, ends rolled."""
    pts = [0, 2, 3, 4, 5, 6]
    for x in range(W):
        col = np.nonzero(lip[:, x])[0]
        if not len(col):
            continue
        yb, T = col.max(), len(col)
        sh = -1 if x > W - 16 else 0
        for d in range(T):
            y = yb - d
            s = pts[min(5, d + (6 - T))]
            if d == 2 and h2(x, 0, 51) < 0.3:
                s = 2
            img[y, x] = c("thatch", s + (sh if d > 0 else 0))
        img[yb, x] = c("thatch", 0)
    return EAVE


# ================================================================= cross gable
def cross_gable(img, rng):
    lipB, lipT = {}, {}
    for x in range(GC - GHW, GC + GHW + 1):
        yb = int(round(g_rake(x)))
        dend = min(x - (GC - GHW), GC + GHW - x)
        bump = int(round(2.2 * max(0.0, 1 - abs(x + 0.5 - GC) / 7)))
        bump += int(round(2.0 * max(0.0, 1 - dend / 6)))
        cap = {0: 3, 1: 2, 2: 1}.get(dend, 0)
        if dend == 0:
            yb += 1
        lipB[x], lipT[x] = yb, max(2, G_VERGE + bump - cap)
    vj = smooth1(W, 4, 221)
    gplane = np.zeros((H, W), bool)
    glip = np.zeros((H, W), bool)
    gtop = {}
    for x in range(GC - GHW, GC + GHW + 1):
        top = int(round(g_rake(x))) - G_VERGE - G_DEPTH + int(round((vj[x] - 0.5) * 2))
        gtop[x] = top
        ltop = lipB[x] - lipT[x] + 1
        for y in range(top, ltop):
            gplane[y, x] = True
        for y in range(ltop, lipB[x] + 1):
            glip[y, x] = True
    # clear what lies under the gable roof (the seed's planes and lip)
    for y, x in zip(*np.nonzero(gplane | glip)):
        img[y, x] = 0
    n7 = noise(W, H, 6, 231)
    emb = np.zeros((H, W))
    emb[1:-1, 1:-1] = n7[:-2, :-2] - n7[2:, 2:]
    for y, x in zip(*np.nonzero(gplane)):
        left = x < GC
        w = abs(x + 0.5 - GC) / GHW
        v = (4.7 - 0.9 * w + 2.2 * emb[y, x]) if left else (2.9 - 0.5 * w + 1.4 * emb[y, x])
        ltop = lipB[x] - lipT[x] + 1
        if y == ltop - 1:
            v = min(v, 2.0 if left else 1.3)                     # dark line above the lip
        img[y, x] = c("thatch", int(round(min(5.4, v))))
    declump(img, gplane)
    # streaks along the fall, parallel to the verge
    k = (G_EAVE - G_APEX) / GHW
    placed = []
    for _ in range(300):
        if len(placed) >= 34:
            break
        x, y = rng.randint(GC - GHW + 3, GC + GHW - 3), rng.randint(28, 76)
        if not gplane[y, x] or abs(x - GC) < 5 or any(abs(x - a) < 4 and abs(y - b) < 5 for a, b in placed):
            continue
        placed.append((x, y))
        sgn = -1 if x < GC else 1
        dark = rng.random() < 0.65
        for t in range(rng.randint(3, 5)):
            xx, yy = x + sgn * int(round(t / k)), y + t
            if gplane[yy, xx] and gplane[yy + 1, xx] and yy > gtop[xx] + 1:
                s = px.STEP_OF[img[yy, xx]]
                img[yy, xx] = c("thatch", s - 1 if dark else min(6, s + 1))
    # the valley: a swept gutter where the planes run into the main thatch
    for x in range(GC - GHW, GC + GHW + 1):
        t = gtop[x]
        img[t, x] = c("thatch", 1)
        if gplane[t + 1, x]:
            img[t + 1, x] = c("thatch", 3 if x < GC else 2)
        if t - 1 >= 0 and rs(img, x, t - 1)[0] == "thatch":
            s = rs(img, x, t - 1)[1]
            img[t - 1, x] = c("thatch", min(s, 3 if x < GC else 2))
        # a straw end of the main thatch crossing the valley now and then
        if h2(x, 3, 223) < 0.22 and abs(x - GC) > 6:
            img[t, x] = c("thatch", 3 if x < GC else 2)
            img[t + 1, x] = c("thatch", 2 if x < GC else 1)
    # the gable's ridge: a block cut band back from the apex, a rounded cap on the main roof
    top = gtop[GC] - 1
    bot = lipB[GC] - lipT[GC]
    for y in range(top, bot + 1):
        hw = 3 if y == top else 4
        for x in range(GC - hw, GC + hw):
            s = 6 if x < GC else 5
            if x in (GC - hw, GC + hw - 1):
                s = 2 if x < GC else 1
            img[y, x] = c("thatch", s)
        if y > top:
            img[y, GC - 2] = c("bark", 3 if y % 3 else 2)
            img[y, GC + 1] = c("bark", 2 if y % 3 else 1)
            if y % 5 == 1:
                img[y, GC - 1:GC + 1] = c("bark", 4)
    img[top - 1, GC - 2:GC + 2] = c("thatch", 0)
    img[top, GC - 4] = c("thatch", 2)
    img[top, GC + 3] = c("thatch", 1)
    for x in (GC + 4, GC + 5):                                      # its shadow on the right plane
        for y in range(top + 1, bot + 1):
            if gplane[y, x] and (x == GC + 4 or y % 2 == 0):
                img[y, x] = c("thatch", max(1, rs(img, x, y)[1] - 1))
    # the verge lip, the coop's: rounded roll of cut straw, lit on top, thicker at apex and ends
    pts = [0, 2, 4, 5, 6, 6]
    for x in range(GC - GHW, GC + GHW + 1):
        yb, T = lipB[x], lipT[x]
        sh = -1 if x >= GC + 10 else 0
        for d in range(T):
            y = yb - d
            tt = d * 5 / max(1, T - 1)
            f = int(tt)
            s = pts[f] + (1 if (tt - f) > 0.5 and f < 5 else 0)
            if d == 1 and h2(x, 0, 52) < 0.3:
                s = 1
            img[y, x] = c("thatch", s + (sh if d > 0 else 0))
        if min(x - (GC - GHW), GC + GHW - x) == 0:
            img[yb - T + 1, x] = c("thatch", 2)
    # the gable verge's shadow on the main eave lip to its right
    for x in (GC + GHW + 1, GC + GHW + 2):
        for y in range(LIP_T, EAVE):
            if rs(img, x, y)[0] == "thatch" and (x == GC + GHW + 1 or y > LIP_T + 1):
                img[y, x] = c("thatch", max(1, rs(img, x, y)[1] - 2))
    return gplane, glip, gtop, lipB, lipT


def outline_roof(img, mask):
    p = np.pad(img > 0, 1)
    for y, x in zip(*np.nonzero(mask)):
        if img[y, x] and not (p[y, x + 1] and p[y + 2, x + 1] and p[y + 1, x] and p[y + 1, x + 2]):
            img[y, x] = c(px.RAMP_OF[img[y, x]], 0)
    # a few straw ends standing proud of the hip outline (ragged edge)
    for y in range(22, 68, 1):
        for side in (0, 1):
            if h2(y, side, 241) > 0.12:
                continue
            row = np.nonzero(mask[y])[0]
            if not len(row):
                continue
            x = row.min() if side == 0 else row.max()
            xo = x - 1 if side == 0 else x + 1
            if 0 <= xo < W and img[y, xo] == 0:
                img[y, xo] = c("thatch", 0)
                img[y, x] = c("thatch", 4 if side == 0 else 2)


# ================================================================= doors
def doors(img):
    mid = (DX0 + DX1 + 1) // 2  # 56
    ledges = (87, 100, 114)
    for li, (x0, x1, dk) in enumerate(((DX0, mid - 1, 0), (mid, DX1, 1))):
        planks = [(x0 + 3 * i, x0 + 3 * i + 2) for i in range(4)]
        for pi, (p0, p1) in enumerate(planks):
            for y in range(DY0, FOOT + 1):
                for x in range(p0, p1 + 1):
                    k = x - p0
                    s = (1, 4, 3)[k] - dk
                    if k == 0 and x == x0:
                        s = 0
                    if y < DY0 + 2:
                        s -= 1
                    if y == FOOT:
                        s = min(s, 1)
                    img[y, x] = c("siding", max(0, s))
        # knots
        for kx, ky in ((x0 + 4, 93), (x0 + 8, 108), (x0 + 10, 121)):
            img[ky, kx] = c("siding", 2 - dk)
            img[ky + 1, kx] = c("siding", 1)
        # ledges, each with its cast shadow on the planks below
        lx0, lx1 = x0 + 1, x1 - 1
        for ry in ledges:
            img[ry, lx0:lx1 + 1] = c("siding", 6 - dk)
            img[ry + 1, lx0:lx1 + 1] = c("siding", 4 - dk)
            img[ry + 2, lx0:lx1 + 1] = c("siding", 3 - dk)
            img[ry + 1:ry + 3, lx0] = c("siding", 5 - dk)
            img[ry + 1:ry + 3, lx1] = c("siding", 1)
            for x in range(lx0, lx1 + 1):
                img[ry + 3, x] = c("siding", max(0, px.STEP_OF[img[ry + 3, x]] - 2))
        # Z braces: low end on the hinge side, rising to the meeting stiles
        hinge, latch = (lx0, lx1 - 1) if li == 0 else (lx1 - 1, lx0)
        for (ya, yb) in ((ledges[0] + 4, ledges[1] - 1), (ledges[1] + 4, ledges[2] - 1)):
            n = yb - ya
            for kk in range(n + 1):
                y = yb - kk
                xc = int(round(hinge + (latch - hinge) * kk / n))
                img[y, xc] = c("siding", 5 - dk)
                img[y, xc + 1] = c("siding", 3 - dk)
                if xc + 2 <= x1:
                    img[y, xc + 2] = c("siding", 1)
    # iron straps across the top and bottom ledges, rivets, pintles on the jambs
    for ry in (ledges[0], ledges[2]):
        for (x0, d) in ((DX0, 1), (DX1, -1)):
            for kk in range(10):
                x = x0 + d * kk
                img[ry, x] = c("stone", 1) if kk < 9 else img[ry, x]
                img[ry + 1, x] = c("stone", 0)
                if kk in (2, 5, 8):
                    img[ry, x] = c("stone", 3)
            img[ry + 2, x0 + d * 1:x0 + d * 1 + 1] = c("stone", 0)
            jx = DX0 - 1 if d == 1 else DX1 + 1
            img[ry, jx] = c("stone", 2)
            img[ry + 1, jx] = c("stone", 0)
            img[ry + 2, jx] = c("stone", 0)
    # the wooden latch bar across the meeting stiles, its keeper iron
    for x in range(mid - 4, mid + 4):
        img[93, x] = c("siding", 6)
        img[94, x] = c("siding", 4)
        img[95, x] = c("siding", 1)
    img[92, mid + 1:mid + 3] = c("stone", 1)
    img[93:96, mid + 3] = c("stone", 0)
    img[96, mid - 3:mid + 3] = c("siding", 0)


# ================================================================= plinth
def plinth(img):
    rng = random.Random(1743)
    keep = lambda x: DX0 - 2 <= x <= DX1 + 2
    x_lo, x_hi = WL - 2, WR + 2
    stones = np.zeros((H, W), int)
    sid = 1
    h1 = 3
    for (cy, ch) in ((PLINTH, h1), (PLINTH + h1 + 1, FOOT - (PLINTH + h1 + 1))):
        x = x_lo - rng.randint(0, 3)
        while x <= x_hi:
            w = rng.randint(4, 9)
            hh = max(2, ch + rng.choice((-1, 0, 0, 1)))
            top = cy + rng.choice((0, 0, 1)) if cy == PLINTH else cy + rng.choice((-1, 0, 0))
            for yy in range(top, min(FOOT, top + hh)):
                for xx in range(max(x_lo, x), min(x_hi, x + w) + 1):
                    dx0, dx1 = xx - x, x + w - xx
                    dy0, dy1 = yy - top, top + hh - 1 - yy
                    if dy0 == 0 and (dx0 == 0 or dx1 == 0):
                        continue
                    if dy1 == 0 and (dx0 == 0 or dx1 == 0) and w > 4 and sid % 2:
                        continue
                    stones[yy, xx] = sid
            sid += 1
            x += w + 1
    for y in range(PLINTH, FOOT + 1):
        for x in range(x_lo, x_hi + 1):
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
                    s_ = 4 if stones[y, x - 1] == sv else 3
                elif stones[y + 1, x] != sv or stones[y, x + 1] != sv:
                    s_ = 2
                if x >= WR - 3 and s_ > 1:
                    s_ -= 1
                if s_ == 3 and h2(x, y, 14) > 0.94:
                    s_ = 4
            img[y, x] = c("stone", s_)
        img[y, x_lo] = c("stone", 0)
        img[y, x_hi] = c("stone", 0)


# ================================================================= winter
def winter(summer, m):
    img = summer.copy()
    plane, lhip, rhip, ridge, lip = m["plane"], m["lhip"], m["rhip"], m["ridge"], m["lip"]
    gplane, glip, gtop, glb, glt = m["gplane"], m["glip"], m["gtop"], m["glb"], m["glt"]
    roofm = plane | ridge | gplane | glip | lip
    # wet thatch: no bright straw
    for y, x in zip(*np.nonzero(roofm)):
        r, s = rs(img, x, y)
        if r == "leaf":
            img[y, x] = c("thatch", 2)
        elif r == "thatch" and s >= 5:
            img[y, x] = c("thatch", 4)
    out0 = lambda x, y: rs(summer, x, y) == ("thatch", 0) or rs(summer, x, y)[0] is None
    # the main roof: the snow's lower edge per column, lumped, with drips
    e1 = smooth1(W, 5, 301)
    e2 = smooth1(W, 2, 302)
    sb = {}
    for x in range(W):
        sb[x] = int(round(61 + 4.0 * (e1[x] - 0.5) + 1.6 * (e2[x] - 0.5)))
    drips = {x for x in range(3, W - 3) if h2(x, 9, 303) < 0.09}
    snow = np.zeros((H, W), bool)
    for y, x in zip(*np.nonzero(plane | ridge)):
        if gplane[y, x] or glip[y, x] or out0(x, y):
            continue
        lim = sb[x] + (rng_drip(x) if x in drips else 0)
        if lhip[y, x] or rhip[y, x]:
            lim -= 2
        if y <= lim:
            snow[y, x] = True
    # a ragged rim of thatch at the hip silhouette (one pixel, by row)
    for y in range(RIDGE_Y, LIP_T):
        row = [x for x in range(W) if snow[y, x]]
        if not row:
            continue
        if h2(y, 1, 304) < 0.45:
            snow[y, min(row)] = False
        if h2(y, 2, 305) < 0.55:
            snow[y, max(row)] = False
    for y, x in zip(*np.nonzero(snow)):
        below = y + 1 < H and not snow[y + 1, x]
        if rhip[y, x]:
            v = 0 if below else 1
        elif lhip[y, x]:
            v = 1 if below else 7
        else:
            v = 7 if y < 30 else 6 if y < 48 else 5
            if x > hip_line(y) * -1 + W - 8:
                v = 3
            if below:
                v = 0 if (x in drips or h2(x, 4, 306) < 0.35) else 1
            elif y + 2 < H and not snow[y + 2, x]:
                v = 2                                       # the rounded overhang of the edge
        if ridge[y, x]:
            v = 7 if x < RX1 - 6 else 5
        img[y, x] = c("lawn", v)
        if below and y + 1 < LIP_T and rs(img, x, y + 1)[0] == "thatch":
            img[y + 1, x] = c("thatch", max(1, rs(img, x, y + 1)[1] - 1))   # the lump's shadow
    # lumps on the blanket: short curved shade lines under a lit crest
    for lx, ly in ((12, 42), (27, 33), (80, 36), (92, 46), (16, 53), (72, 22), (38, 22), (84, 54)):
        for dx, dy, v in ((1, 0, 7), (2, 0, 7), (3, 0, 7), (4, 0, 7), (5, 0, 7), (0, 1, 3), (6, 1, 3),
                          (1, 2, 2), (2, 2, 1), (3, 2, 1), (4, 2, 1), (5, 2, 2)):
            if snow[ly + dy, lx + dx] and not (rhip[ly + dy, lx + dx]):
                img[ly + dy, lx + dx] = c("lawn", v)
    # the ridge roll showing through: its skirt in shade, the lower ligger in bits
    for x in range(RX0 + 2, RX1 - 1):
        if snow[RIDGE_Y + 3, x]:
            img[RIDGE_Y + 3, x] = c("lawn", 1 if (x - RX0 - 2) % 6 in (0, 5) else 2)
        if snow[RIDGE_Y + 1, x]:
            img[RIDGE_Y + 1, x] = c("lawn", 4)
        if snow[RIDGE_Y + 2, x]:
            img[RIDGE_Y + 2, x] = c("lawn", 2)
    # the main eave lip: a snow lip on its top in rounded runs
    x = 0
    while x < W:
        run = 3 + int(6 * h2(x, 5, 307))
        if h2(x, 6, 308) < 0.8:
            for xx in range(x, min(W, x + run)):
                col = [y for y in range(LIP_T, EAVE) if lip[y, xx] and rs(img, xx, y)[0] == "thatch" and not out0(xx, y)]
                if col and not gplane[col[0], xx] and not glip[col[0], xx]:
                    img[col[0], xx] = c("lawn", 6 if xx < W - 16 else 2)
                    if 0 < xx - x < run - 1 and run > 4:
                        img[col[0] + 1, xx] = c("lawn", 1)
        x += run + 1
    # the cross gable: snow down its planes to a ragged edge above the lip
    ge = smooth1(W, 3, 311)
    for y, x in zip(*np.nonzero(gplane)):
        if out0(x, y):
            continue
        ltop = glb[x] - glt[x] + 1
        lim = ltop - 2 - int(round(2.5 * ge[x]))
        if y > lim:
            continue
        left = x < GC
        below = y == lim
        v = (7 if left else 2) if not below else (1 if left else 0)
        if y == gtop[x]:
            v = 1 if left else 0                                            # the valley
        r = rs(img, x, y)
        if r[0] == "bark" or (abs(x + 0.5 - GC) < 4 and y < ltop - 1):
            v = 7 if x < GC else 3                                          # its ridge, capped
            if x == GC + 3:
                v = 1
        img[y, x] = c("lawn", v)
        if below and rs(img, x, y + 1)[0] == "thatch":
            img[y + 1, x] = c("thatch", max(1, rs(img, x, y + 1)[1] - 1))
    for x in (GC + 4,):                                                     # gable ridge shadow
        for y in range(gtop[GC], glb[GC] - glt[GC]):
            if rs(img, x, y) == ("lawn", 2):
                img[y, x] = c("lawn", 1)
    # the verge lip: snow on its top in rounded runs, thicker at the apex, a drip or two
    x = GC - GHW
    while x <= GC + GHW:
        run = 4 + int(5 * h2(x, 7, 312))
        if h2(x, 8, 313) < 0.8 or abs(x - GC) < 8:
            for xx in range(x, min(GC + GHW + 1, x + run)):
                t = glb[xx] - glt[xx] + 1
                prof = 2 + (1 if run >= 6 and x + 1 < xx < x + run - 2 else 0) + (1 if abs(xx - GC) < 3 else 0)
                for d in range(prof):
                    if glip[t + d, xx] and not out0(xx, t + d):
                        img[t + d, xx] = c("lawn", (7 if xx < GC + 10 else 4) if d < prof - 1 else 1)
        x += run + 1
    # caps: the plinth ledge, the window sill, the slit heads
    for y in range(1, H):
        for x in range(W):
            r = rs(summer, x, y)[0]
            if r is None or rs(summer, x, y - 1)[0] == r:
                continue
            capped = (r == "stone" and PLINTH <= y <= PLINTH + 1 and not DX0 - 2 <= x <= DX1 + 2
                      and h2(x, y, 6) > 0.15) or (r == "siding" and y in (103, 87) and x not in range(DX0 - 2, DX1 + 3))
            if capped:
                img[y, x] = c("lawn", 7 if x < W - 12 else 4)
    return img


def rng_drip(x):
    return 2 + int(3 * h2(x, 10, 309))


def main():
    os.makedirs(os.path.dirname(SEED), exist_ok=True)
    if not os.path.exists(SEED):
        shutil.copy(SRC, SEED)
        shutil.copy(SRC_W, SEED_W)
    img = px.read_indexed(SEED).copy()
    rng = random.Random(2117)
    plane, lhip, rhip, ridge, lip, _ = main_roof(img, rng)
    gplane, glip, gtop, glb, glt = cross_gable(img, rng)
    outline_roof(img, plane | ridge | lip | gplane | glip)
    cs.WL, cs.WR, cs.PLATE, cs.PLINTH = WL, WR, PLATE, PLINTH
    cs.W, cs.H = W, H
    cs.HY0, cs.HY1, cs.HX0, cs.HX1 = 200, 0, 0, 0  # no hatch: empty ranges
    cs.wall_bays(img)
    plinth(img)
    doors(img)
    px.write_indexed(img, SRC)
    m = dict(plane=plane, lhip=lhip, rhip=rhip, ridge=ridge, lip=lip, gplane=gplane, glip=glip,
             gtop=gtop, glb=glb, glt=glt)
    px.write_indexed(winter(img, m), SRC_W)
    print("wrote barn and barn-winter", img.shape)


if __name__ == "__main__":
    main()
