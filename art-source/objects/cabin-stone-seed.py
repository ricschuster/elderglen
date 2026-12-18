#!/usr/bin/env python3
"""cabin-stone-seed: the stone guest cabin (note 137, F5c, ruling 9), the log cabin's sibling.

Writes objects/cabin-stone.png, cabin-stone-t1.png and cabin-stone-t2.png (64 by 100), the same
three with -winter, and objects/cabin-stone-spec.json.
It starts from the approved log cabin (the six pictures at commit 0de87c1a, read with `git show`)
and keeps its geometry, door, lintel, step, window, carved bargeboard and pendant, loft window,
flower boxes and porch hood (the hood function of cabin-log-hand.py, loaded without running it).
Redrawn here, in the silo's materials:
  walls and gable  hand sized fieldstones from hand lists (WALL), larger at the bottom, dressed
                   stones at the corners and round the door and window (DRESSED)
  plinth           one course of large stones under a lit ledge, 1 px proud of the wall
  roof             oak shingles. The slopes run back from the viewer, so a course is a strip of
                   columns and its butts hang outward, down the slope; an oak ridge board
  chimney          a few large dressed blocks, lit on the left, calmer than the wall
Summer and winter only; the snow is the log cabin's, laid over the new roof and ledges.
Outside the parts' boxes every tier has the base's pixels (asserted).

Run from art-source/:
    python3 objects/cabin-stone-seed.py
Structure pass only: masses, materials, ramps, values. It is frozen after the F5d shape pass:
then set FROZEN = True; the PNGs are the source and this script refuses to write over them unless
--force. Hand lists only: no dither, noise or generated streaks.
"""
import importlib.util
import io
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FROZEN = False
TIERS = ("", "-t1", "-t2")
for _t in TIERS:
    for _s in ("", "-winter"):
        _n = f"cabin-stone{_t}{_s}.png"
        if FROZEN and os.path.exists(os.path.join(HERE, _n)) and "--force" not in sys.argv:
            sys.exit(f"{_n} exists; it is the source now (use --force to reseed)")

_spec = importlib.util.spec_from_file_location("lh", os.path.join(HERE, "cabin-log-hand.py"))
lh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lh)
rf = lh.rf
px, c, ramp, rake = rf.px, rf.c, rf.ramp, rf.rake
W, H, GC, APEX, PLINTH = rf.W, rf.H, rf.GC, rf.APEX, rf.PLINTH
CX0, CX1 = rf.CX0, rf.CX1
LOG_REV = "0de87c1a"                                # the approved log cabin (F5h)
FOOT = 95
WL, WR = 2, 61                                      # the wall's columns, the plinth 1 px proud
BACK = 21                                           # rows from the verge's underside to the back


def load(sfx):
    raw = subprocess.run(["git", "show", f"{LOG_REV}:art-source/objects/cabin-log{sfx}.png"],
                         cwd=HERE, check=True, capture_output=True).stdout
    return px.read_indexed(io.BytesIO(raw)).copy()


# ================================================================= kept from the log cabin
KEEP = ((13, 59, 34, 62), (12, 59, 35, 62), (15, 63, 32, 95), (12, 96, 35, 99), (39, 70, 54, 81),
        (38, 82, 55, 83))


def kept(x, y):
    """Door, lintel, step, window, and the carved bargeboard with its pendant."""
    if any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in KEEP):
        return True
    n = 4 if (x if x < GC else 63 - x) % 4 in (0, 1) else 3
    if 2 <= x <= 61 and rake(x) < y <= rake(x) + n:
        return True
    return y in rf.PENDANT and rf.PENDANT[y][0] <= x <= rf.PENDANT[y][1]


# ================================================================= the walls
# courses from the plinth up: (middle row, height, first column, stones as (width, tone, rows up))
WALL = (
    (84, 8, 1, ((8, 3, 0), (7, 3, 0), (18, 3, 0), (9, 3, 0), (7, 2, 1), (10, 3, 0), (8, 3, 0))),
    (77, 7, 0, ((7, 3, 0), (8, 2, 0), (18, 3, 0), (6, 3, 0), (17, 3, 0), (8, 3, 0))),
    (70, 7, 1, ((9, 3, 0), (6, 3, 1), (18, 3, 0), (5, 2, 0), (17, 3, 0), (8, 3, 0))),
    (64, 6, 0, ((8, 2, 0), (7, 3, 0), (18, 3, 0), (8, 3, 0), (6, 3, 1), (9, 2, 0), (8, 3, 0))),
    (58, 6, 1, ((6, 3, 0), (8, 3, 0), (7, 3, 1), (9, 2, 0), (7, 3, 0), (9, 3, 0), (6, 3, 1), (9, 3, 0))),
    (52, 6, 4, ((7, 3, 0), (9, 3, 1), (6, 3, 0), (8, 3, 0), (9, 3, 1), (6, 2, 0), (8, 3, 0))),
    (46, 6, 9, ((8, 3, 0), (6, 2, 0), (8, 3, 1), (7, 3, 0), (9, 3, 0), (7, 3, 0))),
    (40, 5, 15, ((7, 3, 0), (8, 3, 0), (6, 3, 1), (7, 2, 0), (7, 3, 0))),
    (35, 5, 21, ((7, 3, 0), (7, 2, 0), (8, 3, 0))),
)
# dressed stones, squared and flat: (x0, y0, x1, y1, tone), joints included at the right and bottom
DRESSED = (
    (2, 80, 9, 87, 4), (2, 74, 7, 79, 4), (2, 67, 9, 73, 4), (2, 61, 7, 66, 4),          # left corner
    (54, 84, 61, 87, 3), (57, 77, 61, 83, 3), (56, 70, 61, 76, 3), (57, 63, 61, 69, 3),  # right corner
    (12, 75, 14, 83, 3), (12, 63, 14, 69, 3),                                    # the door's left
    (33, 81, 37, 87, 3), (33, 70, 36, 76, 3),                                    # and right
    (36, 65, 55, 69, 3),                                                         # over the window
)


def stone_cells():
    out = []
    for yc, hgt, x0, row in WALL:
        x = x0
        for w, tone, up in row:
            out.append((x + w / 2 - 0.5, yc - up - 0.5, w / 2 + 0.4, hgt / 2 + 0.4, tone))
            x += w
    return out


def walls(a):
    cells = stone_cells()
    ids = np.full((H, W), -1, int)
    for x in range(WL, WR + 1):
        for y in range(rake(x) + 1, PLINTH):
            ids[y, x] = min(range(len(cells)), key=lambda i: (
                abs((x - cells[i][0]) / cells[i][2]) ** 3 + abs((y - cells[i][1]) / cells[i][3]) ** 3))
    for x in range(WL, WR + 1):
        for y in range(rake(x) + 1, PLINTH):
            if kept(x, y):
                continue
            i, dim = ids[y, x], 1 if x > 50 else 0

            def other(dx, dy):
                return 0 <= x + dx < W and ids[y + dy, x + dx] not in (-1, i)
            top, left = other(0, -1), other(-1, 0)
            s = cells[i][4]
            if other(0, 1) or other(1, 0) or (top and (left or other(1, 0))):
                s = 1                                # the joint: thin, under and right
            elif top and x < cells[i][0] + 1 and s == 3 and not dim:
                s = 4                                # the rounded top takes the light
            elif (y + 2 < H and ids[min(PLINTH - 1, y + 2), x] != i) and x > cells[i][0]:
                s = 2                                # the belly turns under
            a[y, x] = c("stone", s)
    for x0, y0, x1, y1, tone in DRESSED:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if kept(x, y) or y <= rake(x):
                    continue
                s = 1 if x == x1 or y == y1 else tone
                if s == 4 and (y == y1 - 1 or x == x1 - 1):
                    s = 3                            # its shaded arris
                elif s == 3 and y == y0 and x < x1 - 1:
                    s = 4                            # its lit top
                a[y, x] = c("stone", s)
        if x0 > 2 and not kept(x0 - 1, y0):          # the joint on its left
            for y in range(y0, y1):
                if x0 - 1 > WL and not kept(x0 - 1, y):
                    a[y, x0 - 1] = c("stone", 1)
    for x in range(WL, WR + 1):                      # the verge's shadow
        for y in range(rake(x) + 4, rake(x) + 9):
            if not kept(x, y) and y < PLINTH:
                s = px.STEP_OF[a[y, x]]
                a[y, x] = c("stone", max(0, s - 2) if y < rake(x) + 7 else max(1, s - 1))
    for x in range(WL, WR + 1):                      # the ledge's line: the wall stands back
        if not kept(x, PLINTH - 1):
            a[PLINTH - 1, x] = c("stone", 1)


# one course of large stones: (first column, last column, tone)
PLINTH_STONES = ((1, 8, 3), (9, 14, 3), (33, 43, 3), (44, 49, 3), (50, 62, 3))


def plinth(a):
    for x0, x1, tone in PLINTH_STONES:
        for x in range(x0, x1 + 1):
            for y in range(PLINTH, FOOT):
                s = 4 if y == PLINTH else tone
                if y > PLINTH and x == x1 and x1 not in (14, 62):
                    s = 1
                elif y == FOOT - 1 or (y == PLINTH + 1 and x in (x0, x1 - 1)):
                    s = 2 if tone == 3 else 1
                a[y, x] = c("stone", s)


# ================================================================= the roof
def roof_top(x):
    """The back edge: the verge moved back, straighter than the thatch, a board at the ridge."""
    d = abs(x + 0.5 - GC)
    if d < 3:
        return 8
    return max(9, rake(x) - BACK) + {28: 0, 29: 1, 30: 5, 31: 9}.get(int(d), 0)


# courses from the ridge out: (first column from the ridge, rows the joints are shifted,
# tones verge to back: o oak, l light, d dark, s silvered)
COURSES = ((3, 1, "olsool"), (7, 3, "oolodo"), (11, 0, "lodool"), (15, 2, "osoold"),
           (19, 3, "dooloo"), (23, 1, "oolsod"), (27, 2, "odoolo"))
BUTT = ((0, 1, 0, 0, 1, 0), (1, 0, 0, 1, 0, 0), (0, 0, 1, 0, 0, 1), (0, 1, 0, 0, 1, 0),
        (1, 0, 0, 1, 0, 1), (0, 0, 1, 0, 1, 0), (0, 0, 0, 0, 0, 0))     # a butt hanging 1 px lower
SHW = 4                                             # a shingle's width, joint included (rows)
LIT = {"o": ("bark", 5), "l": ("bark", 6), "d": ("bark", 4), "s": ("timber", 3)}
DIM = {"o": ("bark", 4), "l": ("bark", 4), "d": ("timber", 2), "s": ("timber", 2)}


def course_at(d, b):
    """(course, shingle, columns inside the course) at d columns from the ridge, b rows back."""
    for n in range(len(COURSES) - 1, -1, -1):
        j = min(5, (b + COURSES[n][1]) // SHW)
        start = COURSES[n][0] + (BUTT[n - 1][j] if n else 0)
        if d >= start:
            return n, j, d - start
    return 0, 0, 0


def roof(a):
    for x in range(W):
        for y in range(0, rake(x) + 1):
            a[y, x] = 0
        d, left = rf.side(x)
        for y in range(roof_top(x), rake(x) + 1):
            b = rake(x) - y
            n, j, k = course_at(d, b)
            v = (LIT if left else DIM)[COURSES[n][2][j]]
            if k == 0 and n:                         # the shade under the butt above
                v = ("timber", 2) if left else ("timber", 1)
            elif (b + COURSES[n][1]) % SHW == 0 and k < 3:      # the joint, short of the butt
                v = ("bark", 4) if left else ("timber", 2)
            if b < 4:                                # the thin verge: drip edge, oak fillet, lit arris
                v = (("bark", 0), ("timber", 1), ("bark", 3), ("bark", 6))[b] if left else (
                    ("bark", 0), ("timber", 1), ("bark", 2), ("bark", 5))[b]
            a[y, x] = c(*v)
    for x in range(GC - 3, GC + 3):                  # the ridge board, two planks meeting
        for y in range(roof_top(x), APEX - 1):
            s = {GC - 3: 2, GC - 2: 5, GC - 1: 6, GC: 4, GC + 1: 3, GC + 2: 1}[x]
            a[y, x] = c("siding", s)
    a[APEX - 1, GC - 3:GC + 3] = c("siding", 1)      # its cut end over the verge


# ================================================================= the chimney
BLOCKS = ((3, 8, 49), (9, 13, 51), (14, 19, 48), (20, 24, 51), (25, 30, 49), (31, 38, 51))


def chimney_foot(x):
    return rf.roof_top(x) + 11


def chimney(a, log):
    for x in range(CX0 - 1, CX1 + 2):
        for y in range(0, 3):
            a[y, x] = log[y, x]                      # the cap as it was
    for x in range(CX0, CX1 + 1):
        for y in range(3, chimney_foot(x) + 1):
            y0, y1, cut = next(b for b in BLOCKS if b[0] <= y <= b[1])
            s = 3 if x < CX1 - 2 else 2
            if y == y0 and x < CX1 - 3 or x == CX0 + 1:
                s = 4                                # lit tops and the lit left arris
            if y == y1 or x == cut:
                s = 1
            if x in (CX0, CX1):
                s = 0
            a[y, x] = c("stone", s)
        a[chimney_foot(x) + 1, x] = c("timber", 0)
    for x in range(CX1 + 1, CX1 + 4):                # its shadow on the shingles
        for y in range(roof_top(x) + 1, min(rake(x) - 3, rf.roof_top(x) + 13 - (x - CX1))):
            a[y, x] = c("timber", 1)


def outline(a):
    op = np.pad(a > 0, 1)
    edge = op[1:-1, 1:-1] & ~(op[:-2, 1:-1] & op[2:, 1:-1] & op[1:-1, :-2] & op[1:-1, 2:])
    for y, x in zip(*np.nonzero(edge)):
        a[y, x] = c(ramp(a[y, x]), 0)


def build(log):
    a = log.copy()
    for y in range(40, PLINTH):                      # the log ends go, the wall has a plain edge
        for x in range(W):
            if y > rake(x) and not kept(x, y):
                a[y, x] = 0
    walls(a)
    plinth(a)
    roof(a)
    chimney(a, log)
    outline(a)
    return a


# ================================================================= winter
def snow(a, log_w):
    """The log cabin's snow over the new roof, chimney, ledge, lintel and sill."""
    w = a.copy()
    for y in range(H):
        for x in range(W):
            v = log_w[y, x]
            on = y <= rake(x) or y >= PLINTH or kept(x, y)
            if on and ramp(v) == "lawn" and a[y, x]:
                w[y, x] = v
    for x in range(1, W - 1):                        # the back edge, where the outlines differ
        if CX0 <= x <= CX1:
            continue
        y = roof_top(x) + 1
        while y < rake(x) - 8 and ramp(w[y, x]) != "lawn":
            if a[y, x - 1] and a[y, x + 1] and px.STEP_OF[a[y, x]] and ramp(a[y, x]) != "stone":
                w[y, x] = c("lawn", 7 if x < GC else 3 if x < 58 else 2)
            y += 1
    for x in range(CX0 + 1, CX1):
        w[chimney_foot(x) + 1, x] = c("lawn", 5)
    return w


# ================================================================= the parts
def tier2(img, t1_old, t2_old):
    """The loft window, and the flower boxes: only what the log cabin's tier 2 painted."""
    rf.glyph(img, 27, 38, rf.LOFT_WINDOW, rf.WK)
    for x0, y0, x1, y1 in ((26, 46, 37, 50), (38, 81, 55, 85)):
        box = (slice(y0, y1 + 1), slice(x0, x1 + 1))
        new = t2_old[box] != t1_old[box]
        img[box][new] = t2_old[box][new]


def main():
    sums, wins = build(load("")), None
    wins = snow(sums, load("-winter"))
    for sfx, base in (("", sums), ("-winter", wins)):
        t1 = base.copy()
        lh.hood(t1, bool(sfx))
        t2 = t1.copy()
        tier2(t2, load("-t1" + sfx), load("-t2" + sfx))
        for parts, pic in ((rf.PARTS1, t1), (rf.PARTS2, t2)):
            free = np.ones((H, W), bool)
            for bx0, by0, bx1, by1 in parts:
                free[by0:by1 + 1, bx0:bx1 + 1] = False
            assert (pic[free] == base[free]).all(), "a part paints outside its box"
            assert ((pic > 0) == (base > 0)).all(), "a part changes the silhouette"
        for tier, pic in zip(TIERS, (base, t1, t2)):
            px.write_indexed(pic, os.path.join(HERE, f"cabin-stone{tier}{sfx}.png"))
    with open(os.path.join(HERE, "cabin-log-spec.json")) as f:
        spec = json.load(f)
    spec["comment"] = (
        "Stone guest cabin (note 137, F5c, ruling 9), objects/cabin-stone.png (tier 0), "
        "cabin-stone-t1.png (tier 1: the porch hood) and cabin-stone-t2.png (tier 2 and 3: also the "
        "loft window and the flower boxes), each with a -winter sibling; seeded by "
        "objects/cabin-stone-seed.py (frozen after the F5d shape pass: the PNGs are then the "
        "source). The log cabin's geometry: every number is cabin-log-spec.json's, in the picture's "
        "pixels. Same size and silhouette in every tier; the parts are drawn over the base. The "
        "bottom 48 rows (52 to 99) are the 4 by 3 tile footprint, 64 wide; the roof rises above it "
        "and the chimney to row 0. Anchor bottom centre. The mailbox (note 110) is a separate piece "
        "on the tile below the right end; the tile in front of the door stays free.")
    with open(os.path.join(HERE, "cabin-stone-spec.json"), "w") as f:
        json.dump(spec, f, indent=2)
        f.write("\n")
    old = load("") > 0
    print("wrote the six cabin-stone pictures (F5c) and the spec; silhouette against the log cabin:",
          int(((sums > 0) & ~old).sum()), "px added,", int((old & ~(sums > 0)).sum()), "px removed")


if __name__ == "__main__":
    main()
