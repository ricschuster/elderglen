#!/usr/bin/env python3
"""coop-big-review-fix: the F2r review fixes on the big coop (note 137), reproducible.

Loads the F2b PNGs (objects/coop-big.png and coop-big-winter.png as the shape pass left them,
kept as build/coop-big-f2b.png and coop-big-winter-f2b.png the first time this runs, so a rerun
is deterministic), applies the review fixes and writes both PNGs. Geometry (roof masks, lean-to
edge, snow) comes from coop-big-shape-pass.py; nothing is reseeded. Size 96 by 100, anchor
(48, 99), footprint, door (x 17 to 31, rows 63 to 95) and hatch spot unchanged.

  1. Warmth: the grey shingles move toward the cottage. The light and mid shingles become the
     warm oak of the bark ramp (the same value, more brown), about a quarter of the mid shingles
     stay silver grey as weathered ones; the newer shingles lose their orange.
  2. Finial: one turned shape (spike, bulb, neck, collar) in place of the stacked rungs.
  3. The tuck: a plain lead flashing (one light and one shade column) with a shadow on the
     shingles, no stepping.
  4. Lean-to roof: the course lines no longer run as dark full-height stripes and no light
     courses inside the plane (it read as a fence at 3x); shade lines, dark only at a few ticks.
  5. Egg flaps: plain lit board faces in a dark frame, a dark iron strap, so they read at 1x.
  6. Winter: rebuilt from the fixed summer with the shape pass's snow, the lumps fewer and
     rounder, with a blue grey underside and cast shadow (lawn 1 and 2: the winter ramp is
     pale, so the shape pass's steps 2 and 3 did not read), so they read at 3x.

Run from art-source/:  python3 objects/coop-big-review-fix.py
"""
import importlib.util
import os
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

_spec = importlib.util.spec_from_file_location("coop_big_shape_pass",
                                               os.path.join(HERE, "coop-big-shape-pass.py"))
sp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sp)

c, rs, st, h2 = sp.c, sp.rs, sp.st, sp.h2
W, H, APX, RR = sp.W, sp.H, sp.APX, sp.RR
LX0, LX1, LD, le = sp.LX0, sp.LX1, sp.LD, sp.le
FLAPS, FY0, FY1 = sp.FLAPS, sp.FY0, sp.FY1

SRC = os.path.join(HERE, "coop-big.png")
SRC_W = os.path.join(HERE, "coop-big-winter.png")
BUILD = os.path.join(HERE, "..", "build")
F2B = os.path.join(BUILD, "coop-big-f2b.png")
F2B_W = os.path.join(BUILD, "coop-big-winter-f2b.png")


def components(mask):
    """4-connected components of a mask: a label array (0 = none)."""
    lab = np.zeros(mask.shape, int)
    n = 0
    for y0, x0 in zip(*np.nonzero(mask)):
        if lab[y0, x0]:
            continue
        n += 1
        stack = [(y0, x0)]
        lab[y0, x0] = n
        while stack:
            y, x = stack.pop()
            for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= yy < H and 0 <= xx < W and mask[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = n
                    stack.append((yy, xx))
    return lab


# ================================================================= 1: warmth
def silver_keep(img):
    """Mid shingles that stay silver grey: about a quarter, chosen per shingle."""
    lab = components(np.vectorize(lambda v: rs(v) == "timber" and st(v) == 3)(img))
    keep = np.zeros(img.shape, bool)
    for k in range(1, lab.max() + 1):
        ys, xs = np.nonzero(lab == k)
        if len(ys) >= 4 and h2(int(xs.min()), int(ys.min()), 301) < 0.27:
            keep[lab == k] = True
    return keep


def warm(img, keep):
    out = img.copy()
    for y in range(H):
        for x in range(W):
            v = img[y, x]
            if rs(v) == "timber":
                s = st(v)
                if s == 4:
                    out[y, x] = c("bark", 6)
                elif s == 3 and not keep[y, x]:
                    out[y, x] = c("bark", 5)
            elif rs(v) == "siding" and y < 52 and not (APX - 4 <= x <= APX + 4) \
                    and ((64 <= x <= 68 and 29 <= y <= 36) or (3 <= x <= 6 and 44 <= y <= 50)):
                out[y, x] = c("siding", min(6, st(v) + 1))   # newer shingles: fresh, not orange
    return out


# ================================================================= 2: finial
CAP = {34: 1, 35: 4, 36: 5, 37: 4, 38: 3, 39: 2, 40: 1}   # the ridge capping's columns
FINIAL = {  # row: {x: siding step}, outline 0
    13: {36: 0, 37: 0},
    14: {35: 0, 36: 6, 37: 3, 38: 0},
    15: {35: 0, 36: 5, 37: 3, 38: 0},
    16: {34: 0, 35: 6, 36: 5, 37: 4, 38: 2, 39: 0},
    17: {34: 0, 35: 5, 36: 5, 37: 4, 38: 2, 39: 0},
    18: {34: 0, 35: 4, 36: 4, 37: 3, 38: 1, 39: 0},
    19: {35: 0, 36: 4, 37: 2, 38: 0},
    20: {34: 0, 35: 6, 36: 5, 37: 3, 38: 2, 39: 0},
    21: {34: 0, 35: 3, 36: 2, 37: 2, 38: 1, 39: 0},
    22: {35: 1, 36: 5, 37: 3, 38: 1},
}


def finial(img):
    for y in range(13, 23):
        for x, s in CAP.items():
            img[y, x] = c("siding", s)
        for x, s in FINIAL[y].items():
            img[y, x] = c("siding", s)


# ================================================================= 3: the tuck
def tuck(img):
    for x in range(RR + 1, RR + 4):
        for y in range(le(x) - 3 - LD + 1, le(x) - 3):
            if not img[y, x]:
                continue
            dx = x - RR - 1
            img[y, x] = c("silver", 3) if dx == 0 else c("silver", 2) if dx == 1 else c("timber", 1)


# ================================================================= 4: lean-to courses
def leanto(img):
    src = img.copy()
    for x in range(RR + 4, LX1 - 1):
        e = le(x)
        for y in range(e - 3 - LD + 2, e - 4):
            if rs(src[y, x]) == "timber" and st(src[y, x]) == 4:
                img[y, x] = c("timber", 3)                       # no bright stripes inside
    for x in range(RR + 4, LX1 - 1):
        e = le(x)
        for y in range(e - 3 - LD + 1, e - 4):
            if rs(src[y, x]) != "timber" or st(src[y, x]) != 1:
                continue
            up = rs(src[y - 1, x]) == "timber" and st(src[y - 1, x]) == 1
            dn = rs(src[y + 1, x]) == "timber" and st(src[y + 1, x]) == 1
            if up or dn:
                # a course line: shade only, dark kept where a shingle starts (the tick)
                img[y, x] = c("timber", 1 if not up and h2(x, y, 311) < 0.35 else 2)


# ================================================================= 5: egg flaps
def flaps(img):
    for x0, x1 in FLAPS:
        mid = (x0 + x1 + 1) // 2
        for y in range(FY0, FY1 + 1):
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or y in (FY0, FY1):
                    img[y, x] = c("siding", 1)                  # the dark frame and gap
                elif x == mid:
                    img[y, x] = c("siding", 2)                  # the board joint
                elif y == FY0 + 1:
                    img[y, x] = c("siding", 6 if x < mid else 5)   # lit top edge
                else:
                    img[y, x] = c("siding", 5 if x < mid else 4)
        for x in range(x0 + 1, x1):                              # the iron strap
            img[FY0 + 2, x] = c("stone", 1)
        img[FY0 + 2, x0 + 1] = c("stone", 3)                    # the hinge pin
        img[FY1 - 2, x1 - 2] = c("stone", 4)                    # the turn button
        img[FY1 - 1, x1 - 2] = c("stone", 1)


# ================================================================= 6: winter
LUMPS = [(10, 0.5, 6, 3), (20, 0.25, 5, 3), (18, 0.72, 6, 3), (28, 0.5, 5, 3),
         (47, 0.35, 5, 3), (54, 0.68, 6, 3), (62, 0.4, 5, 3)]


def winter(summer):
    seed = px.read_indexed(os.path.join(BUILD, "coop-big-f2a.png"))
    _, plane, lplane = sp.build(seed)
    sp.LUMPS = LUMPS
    out = sp.snow(summer, plane, lplane)
    # the lumps' rounded underside one step darker and a cast shadow below, so they read at 3x
    lumps = []
    for lx, fr, rx, ry in LUMPS:
        t, b = sp.top(lx), sp.rk(lx) - sp.VERGE
        lumps.append((lx, t + fr * (b - t), rx, ry))
    for y, x in zip(*np.nonzero(plane)):
        if rs(out[y, x]) != "lawn" or abs(x - APX) < 4:
            continue
        lit = x < APX
        for cx, cy, rx, ry in lumps:
            dd = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if 0.55 <= dd < 1 and y > cy:
                out[y, x] = c("lawn", 1)               # the winter ramp is pale: 1 is the
            elif 1 <= dd < 1.6 and y > cy + 0.5 * ry and abs(x - cx) < rx * 0.7:
                out[y, x] = c("lawn", 2)               # first step that reads at 3x
    return out, plane


def main():
    os.makedirs(BUILD, exist_ok=True)
    if not os.path.exists(F2B):
        shutil.copy(SRC, F2B)
        shutil.copy(SRC_W, F2B_W)
    a = px.read_indexed(F2B)
    keep = silver_keep(a)
    finial(a)
    tuck(a)
    leanto(a)
    flaps(a)
    w, _ = winter(a)
    px.write_indexed(warm(a, keep), SRC)
    px.write_indexed(warm(w, keep), SRC_W)
    print("wrote coop-big and coop-big-winter")


if __name__ == "__main__":
    main()
