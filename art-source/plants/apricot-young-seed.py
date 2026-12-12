"""The apricot's young stages finish (Package YT3, note 115, 2026-12-12).

Seeds the four young apricot pictures from the approved YT1 blockouts (`shapes_yt1.py`): the
silhouette, height, cell and foot of each stage kept, finished to the grown apricot's standard
(`apricot.png`) by the method of `apple-young-seed.py` (YT2). One look all year (owner, SC-238):
the grown apricot's summer greens, its paler warm bark.

- apricot-young-0 (16x32, 7 px): two pointed leaves apart on a slim stem.
- apricot-young-1 (16x32, 15 px): a fork of two leafy twigs of small leaves, a low side leaf.
- apricot-young-2 (16x32, 28 px): a V of two bare limbs, a clump of small leaves at each tip,
  sky between, a side tuft on the stem.
- apricot-young-3 (48x56, 48 px): three bare limbs with five clumps, sky between, a thick pale
  trunk with a root flare.

Owner ruling 2026-12-12: the leaves of stages 1 and 2 are no bigger than stage 3's (here 2 by 3
pixels, each a lit upper left tip and a shaded lower right), so a clump holds several small
leaves, not two or three blobs. Stage 0 keeps its two bigger leaves.

Stages 0 to 2 are hand drawn grids, one character a pixel, as `tea-bush-seed.py`: a digit is a
`leaf` step as `leaves_hand.py` writes them (0 the closed outline and the gaps, 2 to 6 the leaf
tones, mapped to the warm greens by `WARM`: the near black `olive` 0, `turf` 2, `meadow` 1,
`turf` 3, `turf` 4, `turf` 5), a letter `a` to `f` is `bark` 0 to 5 (the grown trunk's warm
ramp, `a` its outline), `.` empty. Each leaf is a pointed lens lit on its upper left with its
shade on the right and below, its tip one pixel capped by the outline (the ragged edge).

Stage 3 is too big for a hand grid of single pixels to keep the grown tree's leaf size, so it
uses the grown apricot's leaf method: a base holding the YT1 crown silhouette and the hand drawn
wood below (`WOOD3`, thicker than YT1's towards the grown trunk), and the hand placed leaf list
`art-source/stamps/apricot-young-3-leaves.list` (the grown apricot's leaf library), composed by
`leaves_hand.compose` (cast shade under and right of each leaf, tips past the rim, outline).

The PNGs are the source after this seed (the px shape pass edits them), so it refuses to write
over them without --force; --out <dir> writes a trial elsewhere.

    python3 art-source/plants/apricot-young-seed.py [--out dir] [--force]
"""
import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools"))
import leaves_hand as lh  # noqa: E402
import px  # noqa: E402
import shapes_yt1 as yt  # noqa: E402

SPECIES = "apricot"
GREENS = lh.GREEN_BY.get(SPECIES, lh.WARM)  # the apricot's are WARM
CELL = yt.CELL
BARK = {c: ("bark", k) for k, c in enumerate("abcdef")}

# stage: rows from the top of the cell; the last row stands on the cell floor
GRIDS = {}
GRIDS[0] = [  # two pointed leaves apart on a slim stem
    "..000......000..",
    ".04550....05540.",
    ".034450..054430.",
    "..03445ea54430..",
    "...032aea4320...",
    "....00aea000....",
    ".....aaaaa......",
]
GRIDS[1] = [  # a fork of two leafy twigs of small leaves, a low side leaf
    "...0........0...",
    "..050......050..",
    "00540....005400.",
    "503050..05032050",
    "540540..05400540",
    "30002ea.03200020",
    "05540aea.ae4550.",
    "04320.aeda02340.",
    ".0000..afea000..",
    ".05540.afea.....",
    ".04320.afea.....",
    "..000..afeca....",
    ".......afeda....",
    "......afeeda....",
    ".....aaaaaaaa...",
]
GRIDS[2] = [  # a V of two bare limbs, a clump of small leaves at each tip, a side tuft
    "...........0....",
    "..........050.0.",
    "....0...00540050",
    "...050.050320540",
    ".00540.054005020",
    "0503050000054005",
    "0540540045500054",
    "0000000023055400",
    "4505540000043054",
    "0000005405400043",
    "5405404304305400",
    "43043020020a430.",
    "2002ea0..0ae20..",
    "0..0aea..aea0...",
    ".....aeaaea.....",
    "......aeda......",
    "......afeda.....",
    "......afec50....",
    "......afed5000..",
    "......afed05540.",
    "......afedd4320.",
    "......afeda000..",
    "......afeda.....",
    ".....afeeda.....",
    ".....afeedca....",
    "....afeedcba....",
    "...afeeadcbba...",
    "..aaaaaaaaaaaa..",
]
# stage 3 wood below y 31: (row, first column, pixels), hand drawn; above y 31 the limbs come
# from the YT1 blockout (`LIMB`)
WOOD3 = [
    (32, 21, "afeeedca"),
    (33, 21, "afededca"),
    (34, 21, "adeefcca"),
    (35, 21, "affeedca"),
    (36, 21, "afebddca"),
    (37, 21, "afebdcca"),
    (38, 21, "adeeedca"),
    (39, 21, "afdebbca"),
    (40, 21, "afeaecca"),
    (41, 21, "afddedcba"),
    (42, 21, "adebedcba"),
    (43, 21, "afeecdca"),
    (44, 21, "afedecca"),
    (45, 21, "afdebdca"),
    (46, 21, "afecedca"),
    (47, 20, "afdeeecdca"),
    (48, 20, "afeedeedca"),
    (49, 19, "affeeeeebdca"),
    (50, 19, "afeeeeeeedca"),
    (51, 18, "afeeeeeeeeedca"),
    (52, 17, "afeeeeeceeeeedca"),
    (53, 17, "afeeeeebceeeedca"),
    (54, 16, "afeeeeeebbbeeeedca"),
    (55, 15, "aaaaaaaaaaaaaaaaaaaa"),
]
LIMB = {"T": "f", "t": "e", "r": "c"}  # YT1 wood to bark letters; the outline beside it is `a`


def grid_picture(stage):
    w, h = CELL[stage]
    rows = GRIDS[stage]
    idx = np.zeros((h, w), np.uint8)
    y0 = h - len(rows)
    for k, row in enumerate(rows):
        assert len(row) == w, (stage, k, len(row))
        for x, c in enumerate(row):
            if c == ".":
                continue
            idx[y0 + k, x] = px.INDEX_OF[BARK[c] if c in BARK else GREENS[int(c)]]
    return idx


def stage3():
    w, h = CELL[3]
    rows = yt.grid(SPECIES, 3)
    leafy = {(y, x) for y in range(h) for x in range(w) if rows[y][x] in yt.LEAFY}
    base = np.zeros((h, w), np.uint8)
    for y in range(h):  # the YT1 crown: its leaf tones and the outline around them
        for x in range(w):
            near = any((y + dy, x + dx) in leafy for dy, dx in ((0, 0), (1, 0), (-1, 0),
                                                                 (0, 1), (0, -1)))
            if near and rows[y][x] in "OLlk":
                base[y, x] = px.INDEX_OF[("turf", 3)]
    for y in range(0, 32):  # the limbs and the trunk top from the YT1 wood
        for x in range(w):
            if rows[y][x] in LIMB:
                base[y, x] = px.INDEX_OF[BARK[LIMB[rows[y][x]]]]
    for y in range(0, 32):
        for x in range(w):
            if rows[y][x] == "O" and not base[y, x] and any(
                    0 <= y + dy < h and 0 <= x + dx < w and rows[y + dy][x + dx] in LIMB
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                base[y, x] = px.INDEX_OF[BARK["a"]]
    for y, x0, run in WOOD3:
        for dx, c in enumerate(run):
            if c != ".":
                base[y, x0 + dx] = px.INDEX_OF[BARK[c]]
            elif base[y, x0 + dx] and y > 33:
                base[y, x0 + dx] = 0
    leaves, places, bark, tips = lh.read_list(os.path.join(
        os.path.dirname(HERE), "stamps", f"{SPECIES}-young-3-leaves.list"))
    step, is_bark = lh.compose(base, leaves, places, tips)
    res = np.zeros_like(base)
    for s in range(7):
        res[step == s] = px.INDEX_OF[GREENS[s]]
    res[is_bark] = base[is_bark]
    for x, y, s in bark:
        res[y, x] = px.INDEX_OF[("bark", s)]
    return res


def picture(stage):
    return stage3() if stage == 3 else grid_picture(stage)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=HERE)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for stage in range(4):
        path = os.path.join(a.out, f"{SPECIES}-young-{stage}.png")
        if os.path.exists(path) and not a.force:
            raise SystemExit(f"{path} exists (the PNG is the source); --force to overwrite")
        px.write_indexed(picture(stage), path)
        print("wrote", path)


if __name__ == "__main__":
    main()
