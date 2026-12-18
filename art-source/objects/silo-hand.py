#!/usr/bin/env python3
"""silo-hand: the F3sh hand draw round on the silo (note 137, ruling 6), reproducible.

Reads the F3sr pictures at commit bc40a743 with `git show` (so a rerun never applies the round
twice; no file in build/ is needed) and writes objects/silo.png and silo-winter.png. The cone
raster and the shingle courses come from silo-review-fix.py (and through it silo-shape-pass.py),
loaded without running them. Size 48 by 124, anchor (24, 123), footprint, hatch (x 19 to 28,
rows 60 to 71) and palette unchanged.

  6. Plinth shade side: the stone 0 joint net read as cracks; lifted a step (joints stone 1,
     faces stone 2), the outline and the fork kept.
  7. Cap light: a fourth, deep shade level on the far shade side (faces timber 1, butts
     timber 0), chosen per shingle from its centre, so it follows shingle edges and makes no band.
     The top three courses under the finial are redrawn from hand joint lists: narrow riven
     shingles whose joints fan out from the finial, staggered course to course, broken butts.
  8. Winter: the bare shingle band at the eave is calmed: one tone per light level, butts kept,
     no joints, no silver or newer shingles; the snow shapes and the snow edge shadow unchanged.
  Hand marks: two weathered silver shingles with a pale corner, a worn dip in the hatch sill,
  a little moss on the plinth's shaded foot (summer only).

Hand lists only: no dither, noise or generated streaks.
Run from art-source/:  python3 objects/silo-hand.py
"""
import importlib.util
import math
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

REV = "bc40a743"           # the F3sr pictures

_spec = importlib.util.spec_from_file_location("silo_review_fix",
                                               os.path.join(HERE, "silo-review-fix.py"))
rf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rf)
sp = rf.sp
W, H, CX, RC = sp.W, sp.H, sp.CX, sp.RC
I = px.INDEX_OF


def c(ramp, step):
    return I[(ramp, step)]


def load(name):
    raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/{name}"], cwd=HERE,
                         check=True, capture_output=True).stdout
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, name)
        with open(path, "wb") as fh:
            fh.write(raw)
        return px.read_indexed(path).copy()


# ================================================================= 7: the cap, four light levels
DEEP = 0.55                # shingle centre past this (toward the right) is the deep shade
TONE4 = {                  # lit, middle, shade, deep
    "o": (("bark", 5), ("bark", 4), ("timber", 2), ("timber", 1)),
    "l": (("bark", 6), ("bark", 5), ("bark", 4), ("timber", 2)),
    "d": (("bark", 4), ("timber", 2), ("siding", 3), ("timber", 1)),
    "s": (("timber", 3), ("timber", 3), ("timber", 2), ("timber", 2)),
    "n": (("siding", 5), ("siding", 4), ("siding", 3), ("timber", 1)),
}
BUTT4 = (("timber", 2), ("timber", 1), ("timber", 1), ("timber", 0))
JOINT4 = (("bark", 4), ("timber", 2), ("timber", 1), None)   # no joints in the deep shade
LIP4 = (("bark", 5), ("bark", 4), ("timber", 2), ("timber", 1))
# two weathered silver shingles, named by a pixel inside them (lit side, low courses)
SILVER = ((11, 42), (19, 33))


def shingle4(s, th):
    k = min(rf.NC - 1, int(s * rf.NC))
    count = max(6, int(round(2 * math.pi * RC * (k + 0.5) / rf.NC / rf.SHINGLE)))
    a = (th + math.pi) / (2 * math.pi) * count + 0.5 * k
    j = int(math.floor(a)) % count
    thc = (j + 0.5 - 0.5 * k) / count * 2 * math.pi - math.pi
    n = math.sin(thc)
    lev = 0 if n < -0.25 else 1 if n < 0.25 else 2 if n < DEEP else 3
    return k, j, lev


# the top courses (1 to 3) under the finial, by hand. Joints are lines fanning from the
# finial's foot (24, 13): x = 24 + t * (y - 13); each course has its own hand t list, staggered
# against the course above and a little uneven, so narrow riven shingles converge on the
# finial and do not stack like laid stones. Light is chosen per shingle from its centre.
APEX = (24.0, 13.0)
TOP_JOINTS = {
    1: (-0.62, -0.2, 0.22, 0.6),
    2: (-0.95, -0.66, -0.4, -0.12, 0.17, 0.43, 0.72, 0.98),
    3: (-1.05, -0.84, -0.62, -0.42, -0.24, -0.03, 0.18, 0.38, 0.6, 0.8, 1.02),
}
TOP_TONES = {1: "oloso", 2: "odolsoodo", 3: "oodoloosodlo"}     # per shingle, left to right
BUTT_GAPS = {(22, 19), (18, 23), (27, 23), (21, 27), (30, 26)}   # broken, riven butts
TOP_GLINTS = {(21, 16): ("bark", 6)}


def paint_cap(img, cap, cs, ct):
    keep = (I[("bark", 0)], I[("timber", 0)])           # the outline and the drip edge
    bottom = {x: np.nonzero(cap[:, x])[0].max() for x in range(W) if cap[:, x].any()}
    info = {}
    for y in range(sp.TIP + 1, H):
        for x in range(W):
            if cap[y, x]:
                info[(x, y)] = shingle4(cs[y, x], ct[y, x])
    silver = {info[p][:2] for p in SILVER}
    for (x, y), (k, j, lev) in info.items():
        if img[y, x] in keep or y >= bottom[x] - 1 or k <= 3:
            continue
        below = info.get((x, y + 1))
        right = info.get((x + 1, y))
        within = cs[y, x] * rf.NC - k
        v = None
        if below and below[0] > k:
            v = BUTT4[lev]
        elif right and right[0] == k and right[1] != j and within > 0.35:
            v = JOINT4[lev]
        if v is None:
            t = "s" if (k, j) in silver else rf.TONES[k][j % len(rf.TONES[k])]
            v = TONE4[t][lev]
        img[y, x] = I[v]
    for (x, y) in SILVER:                               # the pale weathered corner
        k, j, _ = info[(x, y)]
        pts = [(px_, py) for (px_, py), (kk, jj, _) in info.items() if (kk, jj) == (k, j)]
        top = min(py for _, py in pts)
        lx = min(px_ for px_, py in pts if py == top + 1)
        img[top + 1, lx] = c("timber", 4)
    # the top courses by hand
    ext = {y: np.nonzero(cap[y])[0] for y in range(H) if cap[y].any()}
    for (x, y), (k, j, lev) in info.items():
        if k < 1 or k > 3 or img[y, x] in keep or y < 16:
            continue
        lo, hi = ext[y].min(), ext[y].max()
        half = (hi - lo + 1) / 2
        below = info.get((x, y + 1))
        xs = [APEX[0] + t * (y - APEX[1]) for t in TOP_JOINTS[k]]
        idx = sum(1 for jx in xs if x + 0.5 > jx)
        edges = [lo] + xs + [hi + 1]
        xc = (max(lo, edges[idx]) + min(hi + 1, edges[idx + 1])) / 2
        n = (xc - CX) / half
        lv = 0 if n < -0.25 else 1 if n < 0.25 else 2 if n < DEEP else 3
        on_joint = any(math.floor(jx) == x for jx in xs) and y >= 17
        tone = TOP_TONES[k][idx % len(TOP_TONES[k])]
        if below and below[0] > k and (x, y) not in BUTT_GAPS:
            v = BUTT4[lv]
        elif on_joint and JOINT4[lv]:
            v = JOINT4[lv]
        else:
            v = TONE4[tone][lv]
        img[y, x] = I[v]
    for (x, y), v in TOP_GLINTS.items():
        img[y, x] = I[v]
    for x, b in bottom.items():                         # the lit lip over the drip edge
        if img[b - 1, x] != I[("bark", 0)]:
            n = (x + 0.5 - CX) / RC
            img[b - 1, x] = I[LIP4[0 if n < -0.3 else 1 if n < 0.35 else 2 if n < 0.7 else 3]]
    return info, bottom


# ================================================================= 8: winter's bare band, calm
def calm_band(win, w0, s0, cap, info, bottom):
    keep = (I[("bark", 0)], I[("timber", 0)])
    for (x, y), (k, j, lev) in info.items():
        if w0[y, x] != s0[y, x] or win[y, x] in keep or y >= bottom[x] - 1 or k < 6:
            continue
        below = info.get((x, y + 1))
        if below and below[0] > k:
            v = BUTT4[min(lev, 2)]
        else:
            v = TONE4["o"][min(lev, 2)]
        win[y, x] = I[v]


# ================================================================= 6: the plinth's shade side
def lift_plinth(img):
    stone = np.zeros(img.shape, bool)
    for v in range(1, len(px.PAL)):
        if px.RAMP_OF[v] == "stone":
            stone |= img == v
    for y in range(103, 119):
        for x in range(33, 42):
            v = img[y, x]
            if not stone[y, x] or px.STEP_OF[v] > 1:
                continue
            if all(stone[y + dy, x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                img[y, x] = c("stone", px.STEP_OF[v] + 1)


# ================================================================= hand marks
def worn_sill(img):
    for x in (23, 24, 25):                              # a shallow dip worn by the hay
        img[72, x] = c("stone", 3)
    img[72, 17] = c("stone", 3)                         # the rounded left end


MOSS = [  # (x, y, step) on the leaf ramp: the plinth's shaded foot, in joints and on the foot
    (30, 121, 2), (31, 121, 3), (32, 121, 3), (33, 121, 2),
    (31, 120, 3), (32, 120, 4), (33, 120, 3), (34, 120, 2), (35, 120, 2),
    (33, 119, 3), (34, 119, 2),
    (33, 118, 2),
    (36, 116, 2),
]


def moss(img):
    for x, y, s in MOSS:
        img[y, x] = c("leaf", s)


def main():
    s0, w0 = load("silo.png"), load("silo-winter.png")
    new = s0.copy()
    cap, cs, ct = sp.cone()
    info, bottom = paint_cap(new, cap, cs, ct)
    lift_plinth(new)
    worn_sill(new)

    win = np.where(w0 == s0, new, w0)
    calm_band(win, w0, s0, cap, info, bottom)
    moss(new)
    px.write_indexed(new, os.path.join(HERE, "silo.png"))
    px.write_indexed(win, os.path.join(HERE, "silo-winter.png"))
    print("wrote silo and silo-winter", new.shape)


if __name__ == "__main__":
    main()
