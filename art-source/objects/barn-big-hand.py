#!/usr/bin/env python3
"""barn-big-hand: the F2Bh hand draw round on the big barn (note 137), reproducible.

Starts from the F2Br pictures as committed (`F2BR`, read with `git show`), so a rerun gives the
same result and the round is never applied twice. Geometry (course lines, arris, rake, gable,
plane masks) comes from barn-big-shape-pass.py and barn-big-review-fix.py, imported, not rerun.
Every mark below is placed by hand from the lists in this file; no dither, noise or generated
streaks. Size 112 by 128, anchor (56, 127), palette and rows 80 to 127 unchanged; the open
pictures share the roof rows with the closed ones; winter is built from the fixed summer.

  1. Front courses: each course one straight line (the one row wander steps read as small
     breaks at 3x), with the review's few hand gaps where a butt sits flat; a few darker old
     shingles in the tone strings (DARK) and lifted shingles (LIFTED: a lit butt and a second,
     softer shadow row under it).
  2. Moss on the north (shaded) side, small hand clumps on the butt lines low on the right
     hip and the front plane's lower right (MOSS); summer only, the winter shows the shingle.
  3. Bargeboard: the 3 row scallops read only at 3x, so the board gets a clean straight lower
     edge (a dark line) with a drop every 4 px and a soft shadow line on the limewash.
  4. Loft door, pulley and hook: lighter planks and ledges so the door reads as boards, not a
     hole, at 1x; the rope a step lighter with its shadow; a larger hook (HOOK).
  5. Winter: three planes on the blanket, as the base barn's: the left hip lit (step 7), the
     front plane one step down (5, 6 under the ridge), the right hip and the gable's right
     plane one shade step (2), the arrises soft creases (3 on the left, 1 on the right), from
     the snow ramp's own steps.

Run from art-source/:  python3 objects/barn-big-hand.py
"""
import importlib.util
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402


def _mod(name, fname):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, fname))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


rf = _mod("rf", "barn-big-review-fix.py")
sp = rf.sp
W, H, PLATE, EAVE, RIDGE = sp.W, sp.H, sp.PLATE, sp.EAVE, sp.RIDGE
NAMES = sp.NAMES
BUILD = sp.BUILD
c = sp.c
rs = sp.rs
F2BR = "568d12e0"           # the F2Br pictures


def load(name):
    raw = subprocess.run(["git", "show", f"{F2BR}:art-source/objects/{name}"], cwd=HERE,
                         check=True, capture_output=True).stdout
    path = os.path.join(BUILD, "f2Bh-src-" + name)
    with open(path, "wb") as fh:
        fh.write(raw)
    return px.read_indexed(path)


# ================================================================= 1: the front courses
rf.WANDER = [[(0, 0)] for _ in rf.HEIGHTS]          # one straight line per course
rf.TOPS = rf.course_lines()
# darker old shingles, by hand: (course, shingle index)
DARK = [(0, 5), (0, 19), (1, 11), (2, 24), (3, 8), (4, 17), (5, 27), (6, 4), (7, 21)]
for k, j in DARK:
    t = rf.TONES[k]
    rf.TONES[k] = t[:j] + "d" + t[j + 1:]
# lifted shingles: (course, shingle index); the butt lifts off the course below
LIFTED = [(2, 9), (4, 22), (6, 13), (8, 6), (9, 25), (11, 16)]

# ================================================================= 2: moss, by hand
# (x, y, leaf step): low on the shaded side, sitting on the butt lines
MOSS = [
    # right hip near the eave
    (105, 72, 4), (106, 72, 4), (104, 73, 3), (105, 73, 3), (106, 73, 3), (107, 73, 2),
    (105, 74, 2), (106, 74, 2),
    # front plane, lower right, on the butt lines
    (91, 71, 4), (92, 71, 4), (93, 71, 3), (90, 72, 3), (91, 72, 3), (92, 72, 3), (93, 72, 2),
    (94, 72, 2),
    (97, 60, 4), (98, 60, 3), (97, 61, 3), (98, 61, 3), (99, 61, 2),
]

# ================================================================= 4: loft door details
HOOK = [  # (x, y, ramp, step): a J under the rope at x 57, its shadow under and right
    (57, 69, "stone", 4), (57, 70, "stone", 4), (58, 70, "siding", 0),
    (55, 71, "stone", 4), (57, 71, "stone", 3), (58, 71, "siding", 0),
    (55, 72, "stone", 3), (56, 72, "stone", 3), (57, 72, "stone", 3),
    (55, 73, "siding", 0), (56, 73, "siding", 0), (57, 73, "siding", 0),
]


def butt_rows(k, x):
    """(top row, bottom row) of course k at column x."""
    y0 = rf.TOPS[k][x]
    y1 = rf.TOPS[k - 1][x] - 1 if k else EAVE
    return y0, y1


def shingle_span(k, j):
    js = rf.JOINTS[k]
    x0 = js[j - 1] if j else rf.WIDTHS[k][0]
    x1 = js[j] if j < len(js) else W
    return x0, x1


def lift(img, front):
    for k, j in LIFTED:
        x0, x1 = shingle_span(k, j)
        for x in range(x0 + 1, x1):
            y0, y1 = butt_rows(k, x)
            if front[y1, x]:
                img[y1, x] = c("bark", 6)                  # the lifted butt catches light
            if k and front[y1 + 1, x] and front[y1 + 2, x]:
                img[y1 + 2, x] = c("timber", 2)            # a deeper shadow under it


# ================================================================= 3: the bargeboard
def old_board():
    """The pixels the shape pass's scalloped board loop wrote: {(y, x): index}."""
    out = {}
    for x in range(36, 77):
        lit = x < sp.GC
        b0 = sp.YB[x]
        p = (55 - x) % 4 if lit else (x - 56) % 4
        lobe = 0 if abs(x - sp.GC) < 2 else (0, 2, 3, 2)[p]
        face = (5, 4, 3, 3) if lit else (3, 2, 2, 2)
        foot = b0 + sp.BOARD + lobe
        for y in range(b0, min(foot, 77)):
            r = y - b0
            out[(y, x)] = c("siding", face[min(r, 3)] if r < sp.BOARD else face[2])
        if p == 0 and abs(x - sp.GC) >= 2:
            for r, s in enumerate((4 if lit else 2, 3 if lit else 1, 0)):
                if foot + r < 77:
                    out[(foot + r, x)] = c("siding", s)
            foot += 3
        elif foot < 77:
            out[(foot, x)] = c("siding", 0)
            foot += 1
        if lobe == 0 and foot < 77:
            out[(foot, x)] = c("limewash", 3)
    return out


def bargeboard(img):
    ob = old_board()
    for (y, x), v in ob.items():                           # clear what is still board
        if img[y, x] == v:
            img[y, x] = c("limewash", 5)
    free = lambda y, x: rs(img, x, y)[0] == "limewash"     # noqa: E731
    for x in range(36, 77):
        lit = x < sp.GC
        b0 = sp.YB[x]
        face = (5, 4, 3) if lit else (3, 2, 2)
        for r in range(sp.BOARD):
            if b0 + r < 77 and free(b0 + r, x):
                img[b0 + r, x] = c("siding", face[r])
        e = b0 + sp.BOARD                                  # the clean lower edge
        if e >= 77 or not free(e, x):
            continue
        img[e, x] = c("siding", 0)
        p = (55 - x) % 4 if lit else (x - 56) % 4
        if p == 0 and abs(x - sp.GC) >= 2:                 # a drop
            for r, s in enumerate((3 if lit else 2, 0)):
                if e + 1 + r < 77 and free(e + 1 + r, x):
                    img[e + 1 + r, x] = c("siding", s)
            if e + 3 < 77 and free(e + 3, x):
                img[e + 3, x] = c("limewash", 3)
        elif e + 1 < 77 and free(e + 1, x):
            img[e + 1, x] = c("limewash", 3)               # the board's soft shadow


# ================================================================= 4: the loft door
def loft(img):
    x0, y0, x1, y1 = sp.LOFT
    ledges = (y0 + 4, y1 - 2)
    for y in range(y0 + 2, y1 + 1):
        for x in range(x0 + 1, x1):
            hinge = rs(img, x, y)[0] == "stone" and (x < x0 + 3 or x > x1 - 3)
            if hinge or (y < 64 and rs(img, x, y)[0] == "stone"):
                continue                                   # strap ends, the pulley
            if x == 56:
                img[y, x] = c("siding", 0)                 # the meeting stiles
                continue
            k = (x - x0 - 1) % 3 if x < 56 else (x - 57) % 3
            if y in ledges:
                s = 5                                      # the ledges, lit
            elif y - 1 in ledges:
                s = 2                                      # their shadow
            else:
                s = 2 if k == 0 else (4 if k == 1 else 3)  # the planks, lighter
            img[y, x] = c("siding", s)
    for y in range(64, 69):                                # the rope, a step lighter
        img[y, 57] = c("linen", 4)
        img[y, 58] = c("siding", 0)
    for x, y, r, s in HOOK:
        img[y, x] = c(r, s)


# ================================================================= 5: winter planes
def winter_planes(out, m, shade):
    snow = lambda y, x: px.RAMP_OF[out[y, x]] == "lawn"   # noqa: E731
    for y in range(RIDGE[1] + 1, EAVE + 1):
        a = sp.arris(y)
        b = W - 1 - a
        for x in range(W):
            if not snow(y, x):
                continue
            s = px.STEP_OF[out[y, x]]
            if m["front"][y, x] and not shade[y, x] and s == 6:
                out[y, x] = c("lawn", 6 if y <= RIDGE[1] + 3 else 5)
            elif m["right"][y, x] and s == 1:
                out[y, x] = c("lawn", 2)                   # one shade step
            elif m["left"][y, x] and s == 5:
                out[y, x] = c("lawn", 7 if y < sp.EDGE[x] else 5)
        if snow(y, a):
            out[y, a] = c("lawn", 3)                       # the left arris, a soft crease
        if m["front"][y, a + 1] and snow(y, a + 1) and px.STEP_OF[out[y, a + 1]] >= 5:
            out[y, a + 1] = c("lawn", 4)
        for x in (b + 1, b + 2):
            if 0 <= x < W and m["cap_r"][y, x] and snow(y, x):
                out[y, x] = c("lawn", 1)                   # the right arris crease
    # the gable's right plane: one shade step, as the right hip
    for x in range(58, 77):
        for y in range(sp.gtop(x) + 2, sp.YB[x] - sp.VERGE):
            if snow(y, x) and px.STEP_OF[out[y, x]] == 1:
                out[y, x] = c("lawn", 2)


def main():
    src = [load(n) for n in NAMES]
    m, gable = rf.masks()
    summ = src[0].copy()
    shade = rf.gable_shadow(m["front"], gable)
    rf.paint_front(summ, m["front"], shade)
    for y in range(RIDGE[1] + 1, EAVE + 1):              # the left capping's shadow
        a = sp.arris(y)
        if m["front"][y, a + 1]:
            summ[y, a + 1] = c("timber", 1)
    lift(summ, m["front"])
    bargeboard(summ)
    loft(summ)
    wint = rf.winter(summ, src[1], m, gable, shade)       # from the fixed summer, no moss
    winter_planes(wint, m, shade)
    for x, y, s in MOSS:
        if rs(summ, x, y)[0] in ("bark", "timber", "siding"):
            summ[y, x] = c("leaf", s)
    opened = src[2].copy()
    opened[:PLATE] = summ[:PLATE]
    w_open = src[3].copy()
    w_open[:PLATE] = wint[:PLATE]
    for img, name in zip((summ, wint, opened, w_open), NAMES):
        assert img.shape == (H, W)
        px.write_indexed(img, os.path.join(HERE, name))
    for i, img in enumerate((summ, wint, opened, w_open)):
        assert (img[PLATE:] == src[i][PLATE:]).all(), NAMES[i]
    print("wrote objects/" + ", ".join(NAMES))


if __name__ == "__main__":
    main()
