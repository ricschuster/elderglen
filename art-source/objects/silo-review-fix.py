#!/usr/bin/env python3
"""silo-review-fix: the F3sr review fixes on the silo (note 137, ruling 6), reproducible.

Reads the F3sb pictures at commit c478ed4c with `git show` (so a rerun never applies the fixes
twice) and writes objects/silo.png and silo-winter.png. The cone raster and the tower geometry
come from silo-shape-pass.py, loaded without running it. Size 48 by 124, anchor (24, 123),
footprint, hatch (x 19 to 28, rows 60 to 71) and palette unchanged.

  1. Cap colour: the shade side was bark 1 to 3 (rust, rot) and the lit side bark 6 (pale grey
     beige). Repainted shingle by shingle in the big barn roof's oak: lit bark 5 with a few
     bark 6, bark 4 in the middle, timber 2 in the shade; a few silver (timber) and newer
     (siding) shingles. Light is chosen per shingle from its centre, so the lit to shade
     change follows shingle edges and makes no band.
  2. Cap structure: narrow shingles (about 3 px at the front) on the same cone courses, from
     hand tone strings, a dark butt line under every course and a joint on each shingle's
     shaded (right) side, so the cap reads as riven shingle, not mottle. Cone, bell kick,
     outline, drip edge and finial kept.
  3. Tower shade side (x 33 to 40): the joints were stone 0, a near black net that read as
     cracks; that band is lifted a step (joints stone 1, faces stone 2 and 3), the outline kept.
  4. The hay fork stood 41 px, taller than a person (about 31); redrawn 34 px tall on the same
     slant, its shaft one oak tone (bark 5 lit, timber 1 shade) instead of orange stripes. The
     stones behind the old fork are the shape pass's own stones (its build without the fork).
  5. The hay wisps hung under the sill as loose yellow dots; they now lie on the sill.
  Winter takes every summer change where the F3sb winter matched the F3sb summer; the snow
  edge's shadow on the shingles goes from bark 2 (rust) to timber 1; the fork is drawn last,
  in front of the ledge snow.

Hand lists only: no dither, noise or generated streaks.
Run from art-source/:  python3 objects/silo-review-fix.py
"""
import math
import os
import subprocess
import sys
import types

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

REV = "c478ed4c"           # the F3sb pictures
BUILD = os.path.join(HERE, "..", "build")


def shape_pass():
    """silo-shape-pass.py as a module, its hay fork block cut out of build()."""
    src = open(os.path.join(HERE, "silo-shape-pass.py")).read()
    head, tail = src.split("    # ---------------------------------------------------- the hay fork")
    tail = tail[tail.index("    return img, cap"):]
    m = types.ModuleType("silo_shape_pass")
    m.__file__ = os.path.join(HERE, "silo-shape-pass.py")
    exec(compile(head + tail, m.__file__, "exec"), m.__dict__)
    return m


sp = shape_pass()
W, H, CX, R, RC, TIP = sp.W, sp.H, sp.CX, sp.R, sp.RC, sp.TIP
c, lambert = sp.c, sp.lambert
I = px.INDEX_OF


def load(name):
    raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/{name}"], cwd=HERE,
                         check=True, capture_output=True).stdout
    path = os.path.join(BUILD, "f3sr-src-" + name)
    with open(path, "wb") as fh:
        fh.write(raw)
    return px.read_indexed(path).copy()


# ================================================================= 1, 2: the cap
NC = 10
SHINGLE = 3.2              # shingle width round the cone, px: narrower than a course is tall
# shingle tones per course (tip course first), read round the cone from the back left and
# repeated round the course when it has more shingles than its string:
# o oak, l light oak, d dark oak, s silver, n newer
TONES = [
    "olodso",
    "oodlos",
    "olodsoolno",
    "ooslodoolodso",
    "odolsooldoonols",
    "lodoosloodolsodoold",
    "ooldosoloodnolsoodlod",
    "olsoodolodooslodolonods",
    "odoloosdolnoodsolodoolsod",
    "loodsolodolonsoodlosoodlood",
]
# (lit, middle, shade) per tone
TONE = {
    "o": (("bark", 5), ("bark", 4), ("timber", 2)),
    "l": (("bark", 6), ("bark", 5), ("bark", 4)),
    "d": (("bark", 4), ("timber", 2), ("siding", 3)),
    "s": (("timber", 3), ("timber", 3), ("timber", 2)),
    "n": (("siding", 5), ("siding", 4), ("siding", 3)),
}
BUTT = (("timber", 2), ("timber", 1), ("timber", 1))
JOINT = (("bark", 4), ("timber", 2), ("timber", 1))
LIP = (("bark", 5), ("bark", 4), ("timber", 2))


def shingle(s, th):
    k = min(NC - 1, int(s * NC))
    count = max(6, int(round(2 * math.pi * RC * (k + 0.5) / NC / SHINGLE)))
    a = (th + math.pi) / (2 * math.pi) * count + 0.5 * k
    j = int(math.floor(a)) % count
    thc = (j + 0.5 - 0.5 * k) / count * 2 * math.pi - math.pi
    n = math.sin(thc)
    lev = 0 if n < -0.25 else 1 if n < 0.25 else 2       # 0 lit, 1 middle, 2 shade
    return k, j, lev


def paint_cap(img, cap, cs, ct):
    keep = (I[("bark", 0)], I[("timber", 0)])           # the outline and the drip edge
    bottom = {x: np.nonzero(cap[:, x])[0].max() for x in range(W) if cap[:, x].any()}
    info = {}
    for y in range(TIP + 1, H):
        for x in range(W):
            if cap[y, x]:
                info[(x, y)] = shingle(cs[y, x], ct[y, x])
    for (x, y), (k, j, lev) in info.items():
        if img[y, x] in keep or y >= bottom[x] - 1:
            continue
        below = info.get((x, y + 1))
        right = info.get((x + 1, y))
        within = cs[y, x] * NC - k
        if below and below[0] > k and k > 0:
            v = BUTT[lev]
        elif right and right[0] == k and right[1] != j and within > 0.35 and k > 1:
            v = JOINT[lev]
        else:
            v = TONE[TONES[k][j % len(TONES[k])]][lev]
        img[y, x] = I[v]
    for x, b in bottom.items():                         # the lit lip over the drip edge
        if img[b - 1, x] != I[("bark", 0)]:
            n = (x + 0.5 - CX) / RC
            img[b - 1, x] = I[LIP[0 if n < -0.3 else 1 if n < 0.35 else 2]]
    return bottom


# ================================================================= 3: the tower's shade side
def lift_shade(img, bottom):
    op = img > 0
    pad = np.pad(op, 1)
    inner = pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
    for x in range(33, 41):
        seam = int(round(sp.PL_TOP + sp.e(x + 0.5 - CX, R)))
        for y in range(bottom[x] + 4, seam):
            v = img[y, x]
            if v and inner[y, x] and px.RAMP_OF[v] == "stone" and px.STEP_OF[v] <= 2:
                img[y, x] = c("stone", px.STEP_OF[v] + 1)


# ================================================================= 4: the hay fork
def fork(img):
    for y in range(99, 124):                            # the shaft, foot (45, 123) to (42, 99)
        x = int(round(45 - (123 - y) * 4 / 32))
        img[y, x] = I[("bark", 5)]
        img[y, x + 1] = I[("timber", 1)]
    img[97:99, 42] = c("stone", 2)                      # the ferrule
    img[97:99, 43] = c("stone", 0)
    img[96, 40:46] = c("stone", 3)                      # the crossbar
    img[96, 45] = c("stone", 1)
    tines = [(39, 90), (39, 91)] + [(40, y) for y in range(92, 96)] + \
            [(42, y) for y in range(90, 96)] + \
            [(45, 90), (45, 91)] + [(44, y) for y in range(92, 96)]
    for (tx, ty) in tines:
        img[ty, tx] = c("stone", 4 if ty > 90 else 3)


# ================================================================= 5: the sill's hay
def sill_hay(img):
    for x, y in ((22, 74), (25, 74), (23, 75)):         # the loose dots under the sill
        img[y, x] = c("stone", 1)
    img[72, 21] = I[("thatch", 5)]                      # wisps lying on the sill
    img[72, 22] = I[("thatch", 4)]
    img[72, 26] = I[("thatch", 5)]


def main():
    s0, w0 = load("silo.png"), load("silo-winter.png")
    seed = px.read_indexed(os.path.join(BUILD, "silo-f3sa.png")).copy()
    base = sp.build(seed)[0]                            # F3sb without its fork
    new = s0.copy()
    old_fork = (s0 != base)
    new[old_fork] = base[old_fork]
    cap, cs, ct = sp.cone()
    bottom = paint_cap(new, cap, cs, ct)
    lift_shade(new, bottom)
    sill_hay(new)
    fork(new)

    win = np.where(w0 == s0, new, w0)
    rust = I[("bark", 2)]
    win[cap & (w0 != s0) & (w0 == rust)] = I[("timber", 1)]   # the snow edge's shadow
    fork(win)
    px.write_indexed(new, os.path.join(HERE, "silo.png"))
    px.write_indexed(win, os.path.join(HERE, "silo-winter.png"))
    print("wrote silo and silo-winter", new.shape)


if __name__ == "__main__":
    main()
