# Crops leftovers patch (style target v8, note 99 "Crops leftovers (2026-11-30)").
#
# ONE-OFF PATCH, already applied. objects/crop-0.png and root-0.png to root-3.png are the
# source (the seeds objects/legacy/crop-seed.py and root-seed.py are frozen). This script
# edits those PNGs in place from their state after the crops fix; it does not regenerate
# anything from a seed. It is kept only as a record of what changed. It refuses to run
# once the beet's leaves carry no L5 (already patched).
#
#   python3 objects/legacy/crops-leftovers-patch.py
#
# 1. Beet leaves capped at L4: L5 goes to L4 in root-1 and root-2 (root-3 is redrawn), so
#    the lit edge is L4 over an L3 body and no lime step is left beside the kale.
# 2. root-3: the leaf tuft (rows 3 to 16) redrawn as five separate leaves (a tall centre
#    leaf, two fanned mid leaves, two low side leaves) with transparent notches between the
#    tips, one pixel L0 gaps where a front leaf covers a back one, lit L4 on each leaf's
#    upper left edge, a Z3 midrib on the centre leaf, an L2 crease on the side leaves and
#    Z2 side stems at the base. The root (rows 17 to 22, the hand edited shoulder) is kept as it was.
# 3. Stage 0 (crop-0, root-0): one low ridge across the tile (lit S4 top, S3 body, S0 foot)
#    with two three pixel sprouts (two leaf tips over a stem) at x 4 and 12, 8 px apart, so
#    neighbouring tiles carry on the row and the spacing. Kale on C4, C3, C2; beet on L4,
#    L3, L2. Same size, root anchor (x 7, y 20) and feet row (21).
# 4. crop-0-wet.png and root-0-wet.png: the stage 0 pictures with soil recoloured to wet
#    step for step (S0 to V0 and so on), as the watered bed is the dry bed recoloured, so the
#    ridge sits on a watered tile as wet soil, not as a dry heap.
import os
import sys

import numpy as np

A = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(A, "tools"))
import px  # noqa: E402

OBJ = os.path.join(A, "objects")
RAMP = {"L": "leaf", "Z": "root", "S": "soil", "C": "crop", "V": "wet"}


def idx(t):
    return px.INDEX_OF[(RAMP[t[0]], int(t[1:]))]


def tok(i):
    return px.TOKENS[i]


def path(name):
    return os.path.join(OBJ, name + ".png")


r3 = px.read_indexed(path("root-3"))
if not any(tok(i) == "L5" for i in r3.ravel()):
    sys.exit("root-3: no L5 left; already patched?")

# 1. L5 to L4 in root-1 and root-2.
for name in ("root-1", "root-2"):
    img = px.read_indexed(path(name))
    img[img == idx("L5")] = idx("L4")
    px.write_indexed(img, path(name))

# 2. root-3 leaves. 0 L0, 2 L2, 3 L3, 4 L4, z Z3 midrib, y Z2 side stem.
LEAF = {"0": "L0", "2": "L2", "3": "L3", "4": "L4", "z": "Z3", "y": "Z2"}
TUFT = [
    "................",  # 3
    ".......00.......",  # 4
    ".00...0430...00.",  # 5
    "0440.04z320.0430",  # 6
    "0423004z32004230",  # 7
    "0323004z32004220",  # 8
    "0332204z3202320.",  # 9
    ".032204z3204220.",  # 10
    ".023204z3202320.",  # 11
    ".00.y04z320y.00.",  # 12
    "04400y0z20y00430",  # 13
    "03y30.0zy0.03y20",  # 14
    ".0220yy0y0yy020.",  # 15
    "..00..0zy0..00..",  # 16
]
r3[:17] = 0
for k, row in enumerate(TUFT):
    assert len(row) == 16, (k, row)
    for x, ch in enumerate(row):
        if ch != ".":
            r3[3 + k, x] = idx(LEAF[ch])
px.write_indexed(r3, path("root-3"))

# 3. Stage 0: a = lit tip, b = tip, c = stem; digits are soil steps.
SOWN = {
    16: "...a.b.....a.b..",
    17: "...bbc.....bbc..",
    18: "....c.......c...",
    19: ".34443444444433.",
    20: "1333333333333321",
    21: ".00000000000000.",
}
for name, tips in [("crop-0", ("C4", "C3", "C2")), ("root-0", ("L4", "L3", "L2"))]:
    g = dict(zip("abc", tips))
    img = np.zeros((24, 16), np.uint8)
    for y, row in SOWN.items():
        assert len(row) == 16, (y, row)
        for x, ch in enumerate(row):
            if ch != ".":
                img[y, x] = idx(g.get(ch, "S" + ch))
    px.write_indexed(img, path(name))
    # 4. The watered variant: soil to wet, step for step.
    wet = img.copy()
    for y, x in zip(*np.nonzero(img)):
        t = tok(img[y, x])
        if t[0] == "S":
            wet[y, x] = idx("V" + t[1:])
    px.write_indexed(wet, path(name + "-wet"))
print("patched crop-0, root-0 to root-3; wrote crop-0-wet and root-0-wet")
