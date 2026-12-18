#!/usr/bin/env python3
"""cabin-stone-review-fix: the F5e review fixes on the stone guest cabin (note 137, ruling 9).

Reads the six F5d pictures at commit 0e8085cf with `git show` (so a rerun never applies the fixes
twice; no file in build/ is needed), fixes the base once, carries it to every tier and to winter,
and writes objects/cabin-stone.png, -t1, -t2 and their -winter siblings. The helpers, the snow and
the loft parts come from cabin-stone-shape-pass.py, loaded without running it. Size 64 by 100,
anchor (32, 99), footprint, silhouette, door, step, window, hood, parts and palette unchanged.

  1. Roof: the courses drew unbroken upright stripes, so the slopes read as planks. Every shingle
     is a small tile now: its butt steps 1 or 2 px from its neighbours', its joint lies along the
     slope, and the joints break bond from course to course (LEFT, RIGHT).
  2. Roof tone: silvered oak instead of the hood's red brown and the thatch's gold.
  3. Ridge: the pale post is a row of lapped caps in the shingles' own tones (RIDGE).
  4. Arch: a keystone between two full end stones, where five slivers were (ARCH).
  5. The chimney stands on a thin contact shade; the hood's shadow has no near black hook.
  Winter takes every summer change where the F5d winter matched its summer; the snow's edge is
  redrawn over the new butts (SNOW_L, SNOW_R).

Frozen since the F5f hand draw round (cabin-stone-hand.py), which loads its helpers; the PNGs are
the source, and a run here would write the F5e pictures over them.
Hand lists only: no dither, noise or generated streaks.
Run from art-source/:  python3 objects/cabin-stone-review-fix.py
"""
import importlib.util
import io
import os
import subprocess

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("sp", os.path.join(HERE, "cabin-stone-shape-pass.py"))
sp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sp)
lh, rf, px, c, ramp, rake = sp.lh, sp.rf, sp.px, sp.c, sp.ramp, sp.rake
W, H, GC, APEX = sp.W, sp.H, sp.GC, sp.APEX
REV = "0e8085cf"                                    # the F5d pictures


def load(sfx):
    raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/cabin-stone{sfx}.png"],
                         cwd=HERE, check=True, capture_output=True).stdout
    return px.read_indexed(io.BytesIO(raw)).copy()


# ================================================================= 1 and 2: the shingles
# courses from the ridge out: (first column from the ridge, shingles from the verge to the back as
# (rows, tone, columns its butt hangs lower)). No two neighbours hang alike; joints break bond.
LEFT = (
    (3, ((2, "m", 1), (4, "l", 0), (3, "h", 2), (4, "l", 1), (9, "l", 0))),
    (7, ((4, "m", 1), (3, "l", 2), (4, "s", 0), (3, "l", 1), (9, "h", 0))),
    (11, ((2, "m", 0), (4, "s", 1), (4, "l", 0), (3, "l", 2), (4, "h", 1), (9, "l", 0))),
    (16, ((4, "m", 0), (3, "m", 2), (4, "l", 1), (4, "s", 0), (9, "l", 1))),
    (20, ((2, "m", 1), (4, "l", 0), (3, "m", 1), (4, "l", 2), (9, "l", 0))),
    (24, ((4, "s", 1), (4, "m", 0), (3, "l", 2), (4, "m", 1), (9, "l", 0))),
    (28, ((2, "m", 0), (4, "m", 1), (4, "s", 0), (9, "m", 1))),
)
RIGHT = (
    (3, ((3, "m", 0), (4, "l", 1), (3, "m", 0), (4, "l", 2), (9, "l", 0))),
    (7, ((2, "m", 1), (4, "m", 0), (3, "l", 2), (4, "m", 1), (9, "l", 0))),
    (11, ((4, "m", 1), (3, "l", 0), (4, "m", 2), (3, "m", 0), (9, "m", 1))),
    (16, ((2, "m", 0), (4, "m", 1), (3, "m", 0), (4, "l", 1), (9, "m", 0))),
    (20, ((4, "l", 1), (3, "m", 0), (4, "m", 2), (3, "m", 1), (9, "m", 0))),
    (24, ((2, "m", 1), (4, "m", 0), (4, "l", 1), (3, "m", 0), (9, "m", 1))),
    (28, ((4, "m", 0), (3, "m", 1), (4, "m", 0), (9, "m", 1))),
)
# body tones; "-" the shade under a butt, "j" a joint
LIT = {"h": ("bark", 6), "l": ("bark", 5), "s": ("timber", 3), "m": ("bark", 4),
       "-": ("timber", 2), "j": ("bark", 4)}
DIM = {"l": ("bark", 4), "m": ("timber", 2), "-": ("timber", 1), "j": ("timber", 1)}
VERGE_L = (("bark", 0), ("timber", 1), ("bark", 4), ("bark", 6))        # drip edge up to the arris
VERGE_R = (("bark", 0), ("timber", 1), ("timber", 2), ("bark", 4))
# the ridge: lapped caps 5 px long; x 29 to 34, rows 9 to 26
RIDGE = ("25654M", "25654M", "25554M", "M4444M", "M2222m",
         "25654M", "25654M", "25554M", "M4444M", "M2222m",
         "25654M", "25654M", "25554M", "M4444M", "M2222m",
         "25654M", "25654M", "M4444M")
CAP = {str(k): ("bark", k) for k in range(7)} | {"m": ("timber", 0), "M": ("timber", 1),
                                                "2": ("timber", 2)}


def shingle(course, b):
    """(tone, hang, rows left in it) of the shingle b rows behind the verge."""
    row = b
    for rows, tone, hang in course[1]:
        if row < rows:
            return tone, hang, rows - 1 - row
        row -= rows
    return tone, hang, 9


def roof(a, edge):
    for x in range(1, W - 1):
        d, left = rf.side(x)
        courses, key = (LEFT, LIT) if left else (RIGHT, DIM)
        for y in range(sp.roof_top(x), rake(x) + 1):
            if edge[y, x] or ramp(a[y, x]) == "stone" or GC - 3 <= x < GC + 3 and y < APEX - 1:
                continue
            b = rake(x) - y
            if b < 4:
                v = (VERGE_L if left else VERGE_R)[b]
                if b == 3 and any(d == n[0] + 1 for n in courses[1:]):
                    v = key["-"]                     # the course ends: a notch in the arris
                a[y, x] = c(*v)
                continue
            starts = [q[0] + (shingle(courses[i - 1], b - 4)[1] if i else 0)
                      for i, q in enumerate(courses)]
            n = max((i for i, s in enumerate(starts) if d >= s), default=0)
            tone, _, back = shingle(courses[n], b - 4)
            v = key[tone]
            if n and d == starts[n]:
                v = key["-"]                         # the shade under the butt above
            elif back == 0 and d >= starts[n] + 2:
                v = key["-" if tone == "m" else "j"]     # the joint, up the slope from the butt
            a[y, x] = c(*v)
    rf.glyph(a, GC - 3, 9, RIDGE, CAP)
    for x, rows in ((sp.CX1 + 1, 11), (sp.CX1 + 2, 7)):     # the chimney's shadow
        for y in range(sp.roof_top(x), sp.roof_top(x) + rows):
            if not edge[y, x]:
                a[y, x] = c("timber", 1)


# ================================================================= 4: the arch, 1 is the joint
ARCH_AT = (35, 62)
ARCH = (".......1111111111.......",
        "...111111444433111111...",
        ".1114444143333214443111.",
        "144443331333332144433321",
        "144333331333332133333321",
        "143333333133321333333321",
        "133333332133321333333221",
        "122222222122221222222221")


def arch(a):
    for dy, row in enumerate(ARCH):
        for dx, ch in enumerate(row):
            if ch != ".":
                a[ARCH_AT[1] + dy, ARCH_AT[0] + dx] = c("stone", ch)


# ================================================================= 5: winter and the shades
# rows of bare roof over the verge's underside, from the ridge out, stepping at the new courses
SNOW_L = (5, 5, 5, 5, 6, 6, 5, 4, 4, 4, 4, 5, 6, 6, 6, 5, 4, 4, 4, 4, 5, 5, 6, 5, 4, 4, 4, 4, 3, 3, 3)
SNOW_R = (5, 5, 5, 4, 4, 4, 4, 5, 6, 6, 5, 4, 4, 4, 4, 4, 5, 6, 6, 5, 4, 4, 4, 5, 5, 5, 4, 4, 3, 3, 3)


def chimney_foot(a):
    """A thin contact shade where the chimney meets the slope."""
    for x in range(sp.CX0 + 1, sp.CX1):
        y = max(y for y in range(rake(x)) if ramp(a[y, x]) == "stone")
        a[y, x] = c("stone", 1)


def hood_shade(t, base):
    """The hood's shadow never turns a wall joint into the outline's near black."""
    for y in range(54, 69):
        for x in range(sp.WL + 1, 42):
            if t[y, x] == c("stone", 0) != base[y, x]:
                t[y, x] = c("stone", 1)


def main():
    s0, w0 = load(""), load("-winter")
    edge = sp.edges(s0)
    s1 = s0.copy()
    roof(s1, edge)
    arch(s1)
    chimney_foot(s1)
    w1 = np.where(w0 == s0, s1, w0)
    sp.SNOW_L, sp.SNOW_R = SNOW_L, SNOW_R
    sp.snow(w1, s1, w0, edge)
    for sfx, base in (("", s1), ("-winter", w1)):
        t1 = base.copy()
        lh.hood(t1, bool(sfx))
        hood_shade(t1, base)
        t2 = t1.copy()
        sp.tier2(t2, load("-t1" + sfx), load("-t2" + sfx))
        for parts, pic in ((rf.PARTS1, t1), (rf.PARTS2, t2)):
            free = np.ones((H, W), bool)
            for bx0, by0, bx1, by1 in parts:
                free[by0:by1 + 1, bx0:bx1 + 1] = False
            assert (pic[free] == base[free]).all(), "a part paints outside its box"
            assert ((pic > 0) == (s0 > 0)).all(), "the silhouette changed"
        for tier, pic in (("", base), ("-t1", t1), ("-t2", t2)):
            px.write_indexed(pic, os.path.join(HERE, f"cabin-stone{tier}{sfx}.png"))
    print("wrote the six cabin-stone pictures (F5e)")


if __name__ == "__main__":
    main()
