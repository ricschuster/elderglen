#!/usr/bin/env python3
"""cabin-log-review-fix: the F5r review fixes on the log guest cabin (note 137, rulings 1 and 9).

Reads the six F5b pictures at commit 2b7e933a with `git show` (so a rerun never applies the fixes
twice; no file in build/ is needed), fixes the base once, carries it to every tier and writes
objects/cabin-log.png, -t1, -t2 and their -winter siblings. Size 64 by 100, anchor (32, 99),
footprint, door, window, step, chimney place and palette unchanged.

  1. Logs: short light and dark pieces looked like patched boards. Each log is one long round now:
     a lit top, a shaded underside, one quiet lime, at most one step in a joint (most of them
     behind the door), four knots, a few checks. The lintel has two ends and stands off the wall.
  2. Ridge: the round cut end read as a drum on the roof. It is the barn's dormer roll: no
     binding, no disc, the straw runs over the edge and fans into the verge.
  3. Hood: barrel staves with reddish slits. Tall overlapping oak shingles, silvered and brown of
     one value: two courses, each with a lit head, uneven butts and a shade line under them.
  4. Thatch: bands of short dashes. Three calm tones with a smooth edge and a few long straws;
     the right slope a step lighter, so it no longer reads as a hole behind the chimney.
  5. Loft window: the middle bar was the darkest thing in it; it is light oak like the frame.
  6. Winter: the drum's fold, the scratches and the snow spikes on the chimney's foot are gone.
  Winter takes every summer change where the F5b winter matched its summer.

Hand lists only: no dither, noise or generated streaks.
Run from art-source/:  python3 objects/cabin-log-review-fix.py
"""
import io
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

REV = "2b7e933a"                                    # the F5b pictures
I = px.INDEX_OF
W, H = 64, 100
GC, APEX, EAVE, VERGE, DEPTH = 32, 28, 58, 7, 15
PLINTH = 88
CX0, CX1 = 45, 54                                   # the chimney


def c(ramp, s):
    return I[(ramp, int(s))]


def ramp(v):
    return px.RAMP_OF[v] if v else None


def load(sfx):
    raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/cabin-log{sfx}.png"], cwd=HERE,
                         check=True, capture_output=True).stdout
    return px.read_indexed(io.BytesIO(raw)).copy()


def rake(x):
    """The verge's underside row (the seed's)."""
    k = (EAVE - APEX) / (np.hypot(GC, 4) - 4)
    return int(round(APEX + k * (np.hypot(x + 0.5 - GC, 4) - 4)))


def roof_top(x):
    """The roof's back edge row (the seed's)."""
    d = abs(x + 0.5 - GC)
    y = rake(x) - VERGE - DEPTH + 1
    if d < 6:
        y = rake(GC + 5) - VERGE - DEPTH + 1 - (1 if d < 5 else 0)
    if d > 27:
        y += int(round((d - 27) ** 2 * 0.55))
    return y


def side(x):
    """Columns from the ridge, and whether x is on the lit left slope."""
    return (GC - 1 - x, True) if x < GC else (x - GC, False)


def glyph(img, x0, y0, rows, key):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                img[y0 + dy, x0 + dx] = c(*key[ch])


def slope(img):
    """The two slopes' pixels inside the outline: no chimney, its foot line or moss."""
    for x in range(1, W - 1):
        for y in range(roof_top(x) + 1, rake(x) - VERGE + 1):
            if ramp(img[y, x]) in ("stone", "leaf") or (
                    CX0 <= x <= CX1 and y == roof_top(x) + 12):
                continue
            if 0 in (img[y - 1, x], img[y, x - 1], img[y, x + 1]):
                continue
            yield x, y


# ================================================================= 1: the logs
# the joint above each log, bottom log first: (from column, row)
JOINTS = (((4, 88),), ((4, 82), (46, 83)), ((4, 77), (20, 76)), ((4, 70),), ((4, 65), (20, 64)),
          ((4, 58), (45, 57)), ((4, 51), (29, 52)), ((4, 46), (42, 45)), ((4, 40),), ((4, 34),),
          ((4, 27),))
ROUND = {3: (5, 3, 1), 4: (5, 4, 2, 1), 5: (5, 4, 3, 2, 1), 6: (5, 4, 4, 3, 2, 1),
         7: (5, 4, 4, 3, 3, 2, 1)}
FADE = (50, 44, 53, 52, 47, 51, 43, 46, 41, 36)      # where each log's lit top drops a step
TOUCH = ((1, 9, 12), (5, 47, 50), (6, 16, 20), (7, 34, 37))    # no lime: joint, x0, x1
CHECKS = ((35, 85, 8), (39, 61, 5), (20, 55, 9), (33, 43, 6), (9, 80, 4))
KNOTS = ((10, 73), (50, 66), (44, 60), (40, 48))
KNOT = (".2.", "232", ".1.")
SK = {str(k): ("siding", k) for k in range(8)}
KEEP = ((13, 59, 34, 62), (15, 63, 32, 95), (38, 70, 55, 83))       # lintel, door, window
PENDANT = {32: (31, 32), 33: (31, 32), 34: (30, 33), 35: (30, 33), 36: (31, 32), 37: (31, 32)}


def joint(n, x):
    return [y for (x0, y) in JOINTS[n] if x0 <= x][-1]


def logs(a):
    img = a.copy()
    for x in range(8, 56):
        for n in range(len(JOINTS) - 1):
            y0, y1 = joint(n, x), joint(n + 1, x)
            for k, s in enumerate(ROUND[min(7, y0 - y1 - 1)]):
                img[y1 + 1 + k, x] = c("siding", s - (1 if k == 0 and x >= FADE[n] else 0))
            bare = any(m == n + 1 and p <= x <= q for m, p, q in TOUCH)
            img[y1, x] = c("siding", 0) if bare else c("limewash", 3)
    for x, y, n in CHECKS:
        img[y, x:x + n] = c("siding", 2)
    for x, y in KNOTS:
        glyph(img, x, y, KNOT, SK)
    for x in range(8, 56):
        for y in range(rake(x) + 1, rake(x) + 8):            # the verge's shadow
            v = img[y, x]                                    # (shaded lime as wood: no violet)
            img[y, x] = c("siding", min(px.STEP_OF[v], 1 if y < rake(x) + 6 else 2))
        n = 4 if (x if x < GC else 63 - x) % 4 in (0, 1) else 3      # the carved bargeboard
        for y in range(rake(x) + n + 1, PLINTH):
            kept = any(p <= x <= r and q <= y <= s for p, q, r, s in KEEP)
            drop = y in PENDANT and PENDANT[y][0] <= x <= PENDANT[y][1]
            if not kept and not drop:
                a[y, x] = img[y, x]
    for y, s in ((59, 6), (60, 4), (61, 3)):                 # the lintel lit to its right end
        a[y, 31:34] = c("siding", s)
        a[y, 34] = c("siding", s - 2)
        a[y, 12] = a[y, 35] = c("siding", 0)
    a[62, 12] = a[62, 35] = c("siding", 0)


# ================================================================= 2 and 4: ridge and thatch
# where each tone ends (columns from the ridge), one number per straw row, verge to back edge
LIT_L = (11, 13, 12, 12, 15, 14, 13, 16, 18, 16, 15, 17, 19, 18, 17, 20)
MID_L = (25, 27, 26, 25, 28, 27, 26, 26, 29, 28, 27, 29, 31, 30, 29, 31)
LIT_R = (7, 9, 8, 8, 11, 10, 9, 9, 12, 11, 10, 12, 14, 13, 12, 13)
MID_R = (25, 25, 26, 26, 27, 27, 28, 28, 28, 29, 29, 29, 30, 30, 30, 30)
# single straws down the slope: (columns from the ridge, straw row, length, tone)
STRAWS_L = ((8, 4, 6, 4), (9, 11, 5, 4), (19, 4, 7, 5), (11, 8, 4, 6), (22, 10, 5, 5))
STRAWS_R = ((8, 3, 5, 3), (9, 10, 4, 3), (25, 8, 3, 2), (7, 7, 3, 5), (25, 3, 4, 4))
ROLL = (3, 5, 6, 6, 6, 6, 5, 5, 4, 2)                # x 27 to 36
ROLL_STRAWS = ((30, 12, 3, 5), (33, 15, 3, 4), (31, 17, 2, 5), (29, 15, 2, 5), (34, 11, 2, 4))
FAN = ("435666655432",                               # x 26 to 37, rows 19 to 24: over the edge
       "545666655443",
       "255666655442",
       "556666655544",
       ".66.666.55..",
       "...6..6.....")
TK = {str(k): ("thatch", k) for k in range(8)}


def thatch(a):
    cells = set(slope(a))
    for x, y in cells:
        d, left = side(x)
        lit, mid = (LIT_L, MID_L) if left else (LIT_R, MID_R)
        b = min(15, rake(x) - VERGE - y)
        if b == 0:                                   # the step behind the verge lip
            continue
        s = 5 if d < lit[b] else 4 if d < mid[b] else 3
        a[y, x] = c("thatch", s - (0 if left else 1))
        if CX1 < x <= CX1 + 3 and 3 <= y - roof_top(x) < 13 - (x - CX1):
            a[y, x] = c("thatch", 2)                 # the chimney's shadow
    for left, straws in ((True, STRAWS_L), (False, STRAWS_R)):
        for d, b, n, s in straws:
            for k in range(n):
                x = GC - 1 - d - k if left else GC + d + k
                if (x, rake(x) - VERGE - b) in cells:
                    a[rake(x) - VERGE - b, x] = c("thatch", s)
    for k, s in enumerate(ROLL):
        a[roof_top(GC - 5 + k) + 1:19, GC - 5 + k] = c("thatch", s)
    for x, y, n, s in ROLL_STRAWS:
        a[y:y + n, x] = c("thatch", s)
    glyph(a, 26, 19, FAN, TK)


def round_ridge(a):
    """The roll's two top corners off, so its back is round."""
    for x in (27, 36):
        y = roof_top(x)
        a[y, x] = 0
        a[y + 1, x] = c("thatch", 0)


# ================================================================= 6: winter
HOLLOWS = ((12, 9, 5), (20, 5, 6), (23, 11, 4))      # left slope: columns from the ridge, row, length
SNOW_ROLL = (6, 7, 7, 7, 7, 7, 6, 5, 4, 3)           # x 27 to 36


def snow_roof(w):
    cells = {(x, y) for x, y in slope(w) if ramp(w[y, x]) == "lawn" and y <= rake(x) - VERGE}
    for x, y in cells:
        d, left = side(x)
        shady = d > 27 or (CX1 < x <= CX1 + 3 and y - roof_top(x) < 13 - (x - CX1))
        w[y, x] = c("lawn", 7 if left else 2 if shady else 3)
    for d, b, n in HOLLOWS:
        for k in range(n):
            x = GC - 1 - d - k
            w[rake(x) - VERGE - b, x] = c("lawn", 5)
    for k, s in enumerate(SNOW_ROLL):
        x = GC - 5 + k
        for y in range(roof_top(x) + 1, APEX - VERGE + 1):
            w[y, x] = c("lawn", s)


def chimney_foot(w, s):
    for x in range(CX0, CX1 + 1):                    # one even row of snow, no spikes
        f = roof_top(x) + 11
        w[f - 2:f, x] = s[f - 2:f, x]
        w[f, x] = c("lawn", 5)


# ================================================================= 3 and 5: the parts
HOOD = (10, 53, 37, 63)
POSTS = (13, 33)
# two courses of tall shingles: first row, inset, shingles as (width, tone, rows the butt hangs to);
# T silvered timber, B browner bark of the same value
COURSES = ((54, 3, ((3, "T", 3), (3, "B", 2), (4, "T", 3), (3, "T", 2), (3, "B", 3), (4, "T", 3))),
           (58, 1, ((4, "B", 3), (3, "T", 4), (4, "T", 3), (3, "B", 4), (4, "T", 3), (3, "T", 4),
                    (3, "B", 3))))
TONES = {"T": ("timber", 4, 3, 2), "B": ("bark", 5, 4, 3)}       # lit head, body, shaded right end
HOOD_SNOW = (5, 5, 6, 6, 6, 6, 5, 5, 5, 4, 4, 4, 5, 5, 6, 6, 6, 5, 5, 5, 4, 4, 5, 5, 5, 4)


def shade(img, y, x, n, low=0):
    v = img[y, x]
    if v:
        img[y, x] = c(ramp(v), max(low, px.STEP_OF[v] - n))


def hood(img, winter):
    """Tier 1: a pent hood of silvered oak shingles on two braced posts. It only paints itself and
    darkens what is under it, so it stands on any cabin's wall."""
    x0, y0, x1, y1 = HOOD
    for y in range(y1 + 1, y1 + 6):                  # the deep shadow, slipping right
        for x in range(x0 + 2 + (y - y1) // 2, x1 + 4):
            shade(img, y, x, 3 if y < y1 + 4 else 1, 0 if y < y1 + 3 else 1)
    for px0 in POSTS:
        for y in range(y1 + 1, 97):
            for k, s in enumerate((0, 6, 3, 0)):
                img[y, px0 - 1 + k] = c("siding", max(0, s - (2 if y < y1 + 3 else 0)))
    for k in range(4):                               # knee braces
        img[y1 + 1 + k, 19 - k] = c("siding", 4)
        img[y1 + 1 + k, 28 + k] = c("siding", 3)
    for x in range(x0, x1 + 1):                      # the oak rail
        img[y1 - 1, x] = c("siding", 5 if x < x1 - 6 else 4)
        img[y1, x] = c("siding", 2 if x not in (x0, x1) else 0)
    img[y0, x0 + 4:x1 - 3] = c("timber", 0)
    for ya, ins, course in COURSES:
        bottom = ya + 3
        for y in range(ya, bottom + 1):
            img[y, x0 + ins:x1 - ins + 1] = c("timber", 1)       # the shade under the butts
            img[y, x0 + ins] = img[y, x1 - ins] = c("timber", 0)
        x = x0 + ins + 1
        for w, t, hang in course:
            name, lit, body, dim = TONES[t]
            for xx in range(x, min(x + w, x1 - ins)):
                for k in range(hang):
                    s = dim if xx > x1 - 7 else lit if k == 0 else body
                    img[ya + k, xx] = c(name, s) if xx < x + w - 1 else c("timber", 2)
            x += w
    if winter:
        for k, n in enumerate(HOOD_SNOW):
            x = x0 + 1 + k
            top = y0 + (1 if 3 <= k <= 22 else 3 if k in (1, 2, 23, 24) else 5)
            for y in range(top, y0 + 1 + n):
                img[y, x] = c("lawn", (7 if x < x1 - 8 else 4) if y < y0 + n else 1)


LOFT_WINDOW = ("oooooooooo",
               "oHHHHHHHho",
               "oHDDHhDDho",
               "oHBDHhBDho",
               "oHDaHhDaho",
               "oHaaHhaaho",
               "oHabHhabho",
               "oHhhhhhhho",
               "oooooooooo")
WK = {"o": ("limewash", 0), "H": ("siding", 6), "h": ("siding", 4),
      "D": ("glass", 0), "a": ("glass", 1), "b": ("glass", 2), "B": ("glass", 3)}


def tier2(img, t1_old, t2_old):
    glyph(img, 27, 38, LOFT_WINDOW, WK)
    for x0, y0, x1, y1 in ((26, 46, 37, 50), (38, 81, 55, 85)):      # the flower boxes as they were
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if y > y0 or t2_old[y, x] != t1_old[y, x]:
                    img[y, x] = t2_old[y, x]


# the parts' boxes, shadows included; every other pixel is the base's in every tier
PARTS1 = ((10, 53, 40, 68), (12, 61, 35, 96))
PARTS2 = PARTS1 + ((26, 38, 37, 50), (38, 81, 55, 85))


def main():
    s0, w0 = load(""), load("-winter")
    s1 = s0.copy()
    logs(s1)
    thatch(s1)
    w1 = np.where(w0 == s0, s1, w0)
    snow_roof(w1)
    chimney_foot(w1, s1)
    for img in (s1, w1):
        round_ridge(img)
    for sfx, base in (("", s1), ("-winter", w1)):
        t1 = base.copy()
        hood(t1, bool(sfx))
        for y in range(64, 69):                      # lime in the hood's shade as wood: no violet
            for x in range(10, 41):
                if ramp(t1[y, x]) == "limewash" and px.STEP_OF[t1[y, x]] < 3:
                    t1[y, x] = c("siding", 1)
        t2 = t1.copy()
        tier2(t2, load("-t1" + sfx), load("-t2" + sfx))
        for parts, pic in ((PARTS1, t1), (PARTS2, t2)):
            free = np.ones((H, W), bool)
            for bx0, by0, bx1, by1 in parts:
                free[by0:by1 + 1, bx0:bx1 + 1] = False
            assert (pic[free] == base[free]).all(), "a part paints outside its box"
            assert ((pic > 0) == (base > 0)).all(), "a part changes the silhouette"
        for tier, pic in (("", base), ("-t1", t1), ("-t2", t2)):
            px.write_indexed(pic, os.path.join(HERE, f"cabin-log{tier}{sfx}.png"))
    print("wrote the six cabin-log pictures (F5r)")


if __name__ == "__main__":
    main()
