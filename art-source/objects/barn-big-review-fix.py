#!/usr/bin/env python3
"""barn-big-review-fix: the F2Br review fixes on the big barn (note 137), reproducible.

Reads the F2Bb pictures at commit f1c7f5af with `git show` (so a rerun never applies the fixes
twice) and writes objects/barn-big.png, barn-big-winter.png, barn-big-open.png and
barn-big-open-winter.png. Geometry (course lines, arris, rake, gable) comes from
barn-big-shape-pass.py, imported, not rerun. Size 112 by 128, anchor (56, 127), palette and rows
80 to 127 (the base barn's walls, people door and gate) unchanged.

  1. Front plane: the wide, short shingles (5 to 8 px by 3 to 5) with 2 px joint ticks read as
     brickwork. Redrawn on the same wandering course lines: narrow shingles (3 to 5 px) from hand
     width strings, each joint a dark line down the whole course, a dark butt shadow on every
     course line, so the plane reads as riven oak shingle, as the big coop's roof.
  2. Value: the front plane was lighter than the big coop's lit plane (luminance 137 against
     122) and nearly flat. New hand tone strings: lit oak only in the top courses, warm oak in
     the middle, shade and old dark shingles toward the eave; the silver patches kept.
  3. A cast shadow from the cross gable onto the front plane, 2 px wide along its right rake
     (the light comes from the upper left), so the gable stands off the roof.
  4. Winter: rebuilt from the fixed summer with the shape pass's snow, minus its ten floating
     lumps (they read as smiles); the comb-like edge (a new row every column) replaced by a
     calmer hand edge in runs with three low lobes; the left arris kept as a soft crease
     through the snow, the valley as a continuous crease, and the gable's cast shadow on the
     snow.
  5. Open: the same roof rows over the F2Bb open gate.

Hand lists only: no dither, noise or generated streaks.
Run from art-source/:  python3 objects/barn-big-review-fix.py
"""
import importlib.util
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

spec = importlib.util.spec_from_file_location("sp", os.path.join(HERE, "barn-big-shape-pass.py"))
sp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sp)

W, H, PLATE, EAVE, RIDGE = sp.W, sp.H, sp.PLATE, sp.EAVE, sp.RIDGE
NAMES = sp.NAMES
REV = "f1c7f5af"           # the F2Bb pictures
BUILD = sp.BUILD
c = sp.c


def load(name):
    raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/{name}"], cwd=HERE,
                         check=True, capture_output=True).stdout
    path = os.path.join(BUILD, "f2Br-src-" + name)
    with open(path, "wb") as fh:
        fh.write(raw)
    return px.read_indexed(path)


def masks():
    """The shape pass's plane masks, from its geometry (no seed needed)."""
    sil = np.zeros((H, W), bool)
    for y in range(RIDGE[0], PLATE):
        e = sp.xo(y)
        sil[y, e:W - e] = True
    gable = np.zeros((H, W), bool)
    for x in range(36, 77):
        gable[sp.gtop(x):PLATE, x] = True
    m = {k: np.zeros((H, W), bool) for k in ("left", "right", "cap_l", "cap_r", "front")}
    for y in range(RIDGE[1] + 1, EAVE + 1):
        a = sp.arris(y)
        b = W - 1 - a
        for x in range(W):
            if not sil[y, x] or gable[y, x]:
                continue
            if x < a - 1:
                m["left"][y, x] = True
            elif x > b + 1:
                m["right"][y, x] = True
            elif x <= a:
                m["cap_l"][y, x] = True
            elif x >= b:
                m["cap_r"][y, x] = True
            else:
                m["front"][y, x] = True
    return m, gable


# ================================================================= 1, 2: the front plane
# course heights from the eave up (the top course takes the rows left under the ridge): longer
# exposures than the shape pass's, so each shingle stands taller than it is wide
HEIGHTS = [6, 6, 6, 5, 5, 5, 5, 5, 5, 4, 4, 4, 5]
# the course line's gentle wander (from x, row shift), and gaps where the butt sits flat
WANDER = [
    [(0, 0), (19, -1), (44, 0), (88, 1), (101, 0)],
    [(0, 0), (12, 1), (30, 0), (79, -1), (97, 0)],
    [(0, 0), (25, -1), (40, 0), (66, 1), (90, 0)],
    [(0, 1), (16, 0), (58, -1), (75, 0), (99, 1)],
    [(0, 0), (34, 1), (49, 0), (83, -1)],
    [(0, -1), (21, 0), (62, 1), (80, 0), (95, -1)],
    [(0, 0), (28, -1), (45, 0), (70, 1), (86, 0)],
    [(0, 0), (14, 1), (37, 0), (54, -1), (77, 0), (92, 1)],
    [(0, 1), (24, 0), (68, -1), (84, 0)],
    [(0, 0), (31, -1), (52, 0), (73, 1), (96, 0)],
    [(0, 0), (18, 1), (41, 0), (87, -1)],
    [(0, -1), (27, 0), (60, 1), (78, 0)],
    [(0, 0)],
]
GAPS = [(1, 23, 25), (2, 70, 72), (3, 36, 37), (4, 85, 87), (5, 15, 16), (6, 56, 58),
        (7, 28, 30), (8, 90, 91), (9, 44, 46), (10, 64, 65), (11, 33, 35)]
# shingle widths per course, eave course first: (start offset, hand width string)
WIDTHS = [
    (-2, "43344343434433434344343343443434"),
    (-1, "34434334434343344343433443434433"),
    (-3, "44343343443434334434434334343443"),
    (0, "33443434343344343434433434434334"),
    (-2, "43434433434343443343434433443434"),
    (-1, "34343434433443434334434343343443"),
    (-3, "43443343434343344343443434334434"),
    (0, "34334434434334434434333443434343"),
    (-2, "44343433443434343344343434433434"),
    (-1, "33434344343343443434434334434343"),
    (-3, "43434334434434334343343443434433"),
    (0, "34443433434343443434434333443434"),
    (-2, "43343443434334434343344343434434"),
]
# one tone per shingle, eave course first: g lit oak, f warm oak, a shade oak, d old dark,
# n newer (a step browner); s and l silver come from the shape pass's patches
TONES = [
    "afdafafdafaadfafafdaafadafafafdafa", "fafaadfafafdafafafaadfafafafafdafa",
    "affafdfafafafafdafafafafdfafafafaf", "fafafafdafafaafafafnfafafafafdafaf",
    "ffaffafnfaffafaffafaffafaffafaffaf", "affafffafaffafffaffafffaffafffaffa",
    "fafffaffffafnffaffafffaffaffffafff", "ffaffffaffafffffaffffaffafffffaffa",
    "fffgffaffffgfffaffffgffafffffgffff", "ffffgfffafffffgffffafffgfffffgffaf",
    "fgfffffgffafffgffnffffgfffgffffgff", "ffgffgfffffgffgfffffgffgffffgffgff",
    "gffgfffgfgffffgffgfffgffgfffgffgff",
]


def course_lines():
    tops, y = [], EAVE + 1
    for k, h in enumerate(HEIGHTS):
        y -= h
        row = np.zeros(W, int)
        for x in range(W):
            shift = [s for (x0, s) in WANDER[k] if x0 <= x][-1]
            row[x] = max(RIDGE[1] + 1, y + shift)
        tops.append(row)
    tops[-1][:] = RIDGE[1] + 1
    return tops


TOPS = course_lines()


def joints_of(k):
    off, ws = WIDTHS[k]
    js, x = [], off
    for ch in ws:
        x += int(ch)
        js.append(x)
    return js


JOINTS = [joints_of(k) for k in range(len(WIDTHS))]


def front_tone(k, j, x0, x1, y0, y1):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for (px_, py_, hw, hh) in sp.PATCHES:
        if ((cx - px_) / hw) ** 2 + ((cy - py_) / hh) ** 2 <= 1:
            return sp.TONE["l" if cy < 32 else "s"]
    t = TONES[k]
    return sp.TONE[t[min(j, len(t) - 1)]]


DARKER = {("bark", 6): ("bark", 5), ("bark", 5): ("bark", 4), ("bark", 4): ("bark", 3),
          ("timber", 4): ("timber", 3), ("timber", 3): ("timber", 2),
          ("timber", 2): ("timber", 1), ("siding", 5): ("siding", 4),
          ("timber", 1): ("timber", 1), ("bark", 3): ("timber", 1), ("siding", 4): ("siding", 3)}
LIGHTER = {("bark", 5): ("bark", 6), ("bark", 4): ("bark", 5), ("timber", 3): ("timber", 4),
           ("siding", 5): ("siding", 6)}


def paint_front(img, front, shade):
    n = len(WIDTHS)
    for y, x in zip(*np.nonzero(front)):
        k = next((k for k in range(n) if TOPS[k][x] <= y), n - 1)
        js = JOINTS[k]
        j = sum(1 for v in js if v <= x)
        x0 = js[j - 1] if j else WIDTHS[k][0]
        x1 = js[j] if j < len(js) else W
        y0 = TOPS[k][x]
        y1 = TOPS[k - 1][x] - 1 if k else EAVE
        body = front_tone(k, j, x0, x1, y0, y1)
        if shade[y, x]:
            body = DARKER[body]
        old = body in (("timber", 2), ("bark", 3), ("timber", 1))
        gap = any(g[0] == k and g[1] <= x <= g[2] for g in GAPS)
        if y == y0 and not gap and k < n - 1:
            out = ("timber", 1) if (y > 36 or old) else ("timber", 2)   # the butt shadow
        elif x == x0 and y0 < y <= y1:
            out = DARKER[body]                                          # the joint, softer
        elif y == y1 and k > 0 and x != x0 + 1 and not shade[y, x]:
            out = LIGHTER.get(body, body)                               # the lit butt
        else:
            out = body
        img[y, x] = c(*out)


def gable_shadow(front, gable):
    """2 px of the front plane right of the cross gable's right rake."""
    sh = np.zeros((H, W), bool)
    for y in range(RIDGE[1] + 1, EAVE + 1):
        xs = [x for x in range(56, 77) if gable[y, x]]
        if not xs:
            continue
        e = max(xs)
        for x in (e + 1, e + 2):
            if front[y, x]:
                sh[y, x] = True
    return sh


# ================================================================= 4: winter
# the snow's lower edge per column, written as runs (row, columns): calm, with three low lobes
EDGE_RUNS = [(64, 3), (63, 5), (64, 4), (65, 2),
             (66, 2), (67, 1), (68, 3), (67, 1), (66, 2),
             (65, 3), (64, 6), (63, 4), (64, 5), (65, 3), (64, 4), (63, 6), (64, 3), (65, 2),
             (66, 2), (67, 1), (68, 3), (67, 1), (66, 2),
             (64, 4), (63, 5), (64, 6), (65, 3), (64, 2), (63, 4), (64, 3), (65, 2),
             (66, 2), (67, 1), (68, 3), (67, 1), (66, 2),
             (64, 6)]


def edge():
    e = []
    for row, n in EDGE_RUNS:
        e += [row] * n
    assert len(e) == W, len(e)
    return e


DRIPS = [(9, 2), (28, 2), (44, 1), (83, 2), (99, 2)]


def winter(summ, wbase, m, gable, shade):
    sp.LUMPS = []
    sp.EDGE = edge()
    sp.DRIPS = DRIPS
    out = sp.winter(summ, wbase, m["left"], m["right"], m["cap_l"], m["cap_r"], m["front"])
    snow = lambda y, x: px.RAMP_OF[out[y, x]] == "lawn"  # noqa: E731
    # the left arris as a soft crease through the snow, the hip a step lighter than the front
    for y in range(RIDGE[1] + 2, EAVE + 1):
        a = sp.arris(y)
        if snow(y, a) and snow(y, a - 1):
            out[y, a] = c("lawn", 2)
    # the cross gable's shadow on the snow
    for y, x in zip(*np.nonzero(shade)):
        if snow(y, x) and px.STEP_OF[out[y, x]] >= 5:
            out[y, x] = c("lawn", 2)
    # the snow's rounded lower lip: a soft turn, then a blue grey underside on the edge row
    for x in range(W):
        e = sp.EDGE[x]
        if not (m["front"] | m["left"] | m["cap_l"])[e, x] or shade[e, x]:
            continue
        if snow(e, x):
            out[e, x] = c("lawn", 2)
        if snow(e - 1, x):
            out[e - 1, x] = c("lawn", 4)
    # the valley (lit side) as one continuous crease, not a dotted line
    prev = None
    for x in range(36, 55):
        y = sp.gtop(x)
        if y < RIDGE[1]:
            continue
        ys = range(min(prev, y), max(prev, y) + 1) if prev is not None else [y]
        for yy in ys:
            if snow(yy, x):
                out[yy, x] = c("lawn", 2)
        prev = y
    return out


def main():
    src = [load(n) for n in NAMES]
    m, gable = masks()
    summ = src[0].copy()
    shade = gable_shadow(m["front"], gable)
    paint_front(summ, m["front"], shade)
    for y in range(RIDGE[1] + 1, EAVE + 1):              # the left capping's shadow, again
        a = sp.arris(y)
        if m["front"][y, a + 1]:
            summ[y, a + 1] = c("timber", 1)
    wint = winter(summ, src[1], m, gable, shade)
    opened = src[2].copy()
    opened[:PLATE] = summ[:PLATE]
    w_open = src[3].copy()
    w_open[:PLATE] = wint[:PLATE]
    for img, name in zip((summ, wint, opened, w_open), NAMES):
        px.write_indexed(img, os.path.join(HERE, name))
    print("wrote objects/" + ", ".join(NAMES))


if __name__ == "__main__":
    main()
