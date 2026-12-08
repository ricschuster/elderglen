"""roe-seed: the roe and aged roe icons (package I11, note 115 Built), 16 by 16, 124 PNGs
`icon-roe-<fish>.png` and `icon-aged-roe-<fish>.png` in art-source/icons-roe/, on the shared palette.

Two shared forms, drawn once and kept untinted as base-roe.png and base-aged-roe.png:
roe is a mound of glossy round eggs (3 by 3, glint top left, dark gap pixel bottom right, a dark
outline round the mound); aged roe is a glass jar with a linen cloth cover tied with a cord, the
same eggs seen through the glass, so it differs from roe by silhouette.

Tint: only the `silver` ramp of a base is egg colour. Each fish maps to the ramp of its own icon
(dull grey and brown pushed toward amber to orange, see TINT); the base's silver steps 0..5 become
that ramp's steps (outline, gap, shades, light, glint). Everything else (glass, cloth, cord, jar
outline) stays as drawn.

FROZEN since the shape pass (I11b, 2026-12-07): base-roe.png and base-aged-roe.png were redrawn by
hand (round staggered eggs on a dome; a round jar with a cream cover) and the 124 icons re-tinted
from them with --tint-only. The PNGs are the source, edited with px; this script refuses to run.
draw_roe and draw_aged below are the I11 structure pass, kept for the record only.

    python3 art-source/icons-roe/roe-seed.py [--force] [--tint-only]
"""
import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

I = lambda r, s: px.INDEX_OF[(r, s)]  # noqa: E731
TOP = lambda r: max(s for (q, s) in px.INDEX_OF if q == r)  # noqa: E731

# Egg steps on the neutral base ramp (silver 0..5): outline, gap, dark, mid, light, glint.
NEUTRAL = "silver"
# base step -> tint ramp step, by the tint ramp's top step. The gap (base step 1) maps to a mid step
# one below the shade, never step 1 of a long ramp, so brown ramps do not read as dark lumps (I11b).
STEPMAP = {4: [0, 1, 2, 3, 4, 4], 5: [0, 2, 3, 4, 5, 5], 6: [0, 2, 3, 4, 5, 6], 7: [0, 3, 4, 5, 6, 7]}

EGG = ["g l m", "l m m", "m m d"]  # 3 by 3, light top left
LEVEL = {"g": 5, "l": 4, "m": 3, "d": 1}
EGG_ROWS = [[5, 4, 3], [4, 3, 1], [3, 1, 1]]


def egg(a, x, y):
    for j in range(3):
        for i in range(3):
            a[y + j, x + i] = I(NEUTRAL, EGG_ROWS[j][i])


def draw_roe():
    a = np.zeros((16, 16), np.uint8)
    for x, y in [(5, 5), (8, 5), (3, 8), (6, 8), (9, 8), (2, 11), (5, 11), (8, 11), (11, 11)]:
        egg(a, x, y)
    m = a > 0
    d = m.copy()
    d[1:] |= m[:-1]
    d[:-1] |= m[1:]
    d[:, 1:] |= m[:, :-1]
    d[:, :-1] |= m[:, 1:]
    a[d & ~m] = I(NEUTRAL, 0)
    # the notches between rows are outline; give the mound a dark gap fill under the eggs
    return a


def draw_aged():
    a = np.zeros((16, 16), np.uint8)
    O = I("sage", 0)
    cl0, cl3, cl4 = I("linen", 0), I("linen", 3), I("linen", 4)
    k, K = I("thatch", 4), I("thatch", 1)
    w, W = I("glass", 2), I("glass", 3)

    def row(y, x0, x1, v):
        a[y, x0:x1 + 1] = v

    # cloth cover
    row(1, 5, 11, cl0)
    for y in (2, 3):
        a[y, 4] = cl0
        a[y, 12] = cl0
        row(y, 5, 11, cl3)
        a[y, 5] = cl4
    a[2, 6] = cl4
    # cord
    a[4, 4] = K
    a[4, 12] = K
    row(4, 5, 11, k)
    # neck, shoulders, body
    a[5, 5] = O
    a[5, 11] = O
    row(5, 6, 10, w)
    a[6, 4] = O
    a[6, 12] = O
    row(6, 5, 11, w)
    for y in range(7, 15):
        a[y, 3] = O
        a[y, 13] = O
        row(y, 4, 12, w)
    row(15, 4, 12, O)
    for y in (6, 7, 8):  # glass streak on the lit side
        a[y, 5 if y == 6 else 4] = W
    # eggs seen through the glass
    for x, y in [(5, 9), (8, 9), (4, 12), (7, 12), (10, 12)]:
        egg(a, x, y)
    return a


# The egg ramp per fish: its own icon's main ramp, dull grey and brown pushed toward amber.
TINT = {
    "arctic-char": "amber", "bogwhisker": "timber", "brookslip": "fruit", "bullhead": "bark",
    "carp": "gold", "catfish": "thatch", "cod": "cream", "cold-quill": "shoal",
    "cove-lantern": "root", "crab": "cloth", "crayfish": "roof", "crowned-tunny": "azure",
    "deepglow": "water", "dusk-opal": "linen", "echo-pike": "needle", "ember-trout": "shingle",
    "fernfin": "sage", "fernscale": "leaf", "ferrywhisker": "paint", "glacier-ghost": "shoal",
    "glassy-elver": "crop", "grandmother-hush": "cloth", "granite-gudgeon": "dirt",
    "great-hearthfin": "siding", "harbour-ray": "hair", "hearthside-dace": "roof",
    "hearthwell-carp": "wall", "hermit-trout": "soil", "herring": "azure", "hush": "silver",
    "kelp-ribbon": "meadow", "ladle-snail": "dirt", "lantern-squid": "root", "mackerel": "water",
    "marsh-clam": "bark", "marshlight": "turf", "millrun": "amber", "moonlit-mother": "azure",
    "moonmirror": "silver", "mullet": "wool", "mushroom-loach": "timber", "old-mossback": "grass",
    "pearl-lobster": "cloth", "pearlback": "limewash", "perch": "lawn", "pin-urchin": "root",
    "reed-cat": "thatch", "reedling": "crop", "reef-periwinkle": "siding", "river-mussel": "silver",
    "salmon": "fruit", "sardine": "shoal", "sea-fan": "cloth", "shell-ghost": "limewash",
    "silverthread": "silver", "skiff-sprat": "gold", "spiny-shrimp": "skin",
    "still-water-gar": "crop", "sunk-boot-loach": "hair", "tallow-eel": "thatch",
    "valley-king": "gold", "velvet-koi": "roof",
}


def tint(base, ramp):
    steps = STEPMAP[TOP(ramp)]
    lut = np.arange(len(px.NAMES), dtype=np.uint8)
    for s in range(6):
        lut[I(NEUTRAL, s)] = I(ramp, steps[s])
    return lut[base]


def main():
    # FROZEN since the shape pass (I11b, 2026-12-07): the base and icon PNGs carry it; no --force.
    sys.exit("roe-seed is FROZEN: the PNGs carry the shape pass (I11b) and are edited with px")
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--tint-only", action="store_true", help="read the bases, do not draw them")
    a = ap.parse_args()
    bases = {"roe": os.path.join(HERE, "base-roe.png"), "aged-roe": os.path.join(HERE, "base-aged-roe.png")}
    outs = [os.path.join(HERE, f"icon-{k}-{f}.png") for k in bases for f in TINT]
    if not a.force and any(os.path.exists(p) for p in outs + ([] if a.tint_only else list(bases.values()))):
        sys.exit("roe-seed: PNGs exist; pass --force to overwrite")
    if a.tint_only:
        pics = {k: px.read_indexed(p) for k, p in bases.items()}
    else:
        pics = {"roe": draw_roe(), "aged-roe": draw_aged()}
        for k, p in bases.items():
            px.write_indexed(pics[k], p)
    for k, base in pics.items():
        for f, ramp in TINT.items():
            px.write_indexed(tint(base, ramp), os.path.join(HERE, f"icon-{k}-{f}.png"))
    print(f"wrote {len(pics) * len(TINT)} tinted icons")


if __name__ == "__main__":
    main()
