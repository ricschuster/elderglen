"""The cherry's young stages finish (Package YT4, note 115, 2026-12-12).

Seeds the four young cherry pictures from the approved YT1 blockouts (`shapes_yt1.py`): the
silhouette, height, cell and foot of each stage kept, finished to the grown cherry's standard
(`cherry.png`, FT3c) by the method of `apple-young-seed.py` (YT2) and the small leaf recipe of
YT2c. One look all year (owner, SC-238): the grown cherry's summer greens (`WARM`), its warm
bark ramp and its curving trunk.

- cherry-young-0 (16x32, 8 px): a pointed top leaf and two side leaves on a short stem.
- cherry-young-1 (16x32, 15 px): a tall tuft of small leaves, a hanging side leaf, a stem
  curving right at the foot.
- cherry-young-2 (16x32, 27 px): a tall crown of small leaves tapering to a rounded top on a
  curving stem.
- cherry-young-3 (48x56, 52 px): a tall crown, widest low, two low lobes with sky between, on a
  curving trunk with a root flare to the right.

Stages 0 to 2 are hand drawn grids, one character a pixel: drafted with
`leaves_small.compose` (the small leaf library, 3 to 4 px leaves) on a wood only grid, then
finished by hand. A digit is a `leaf` step (0 the closed outline and the gaps, 2 to 5 the leaf
tones, mapped to the warm greens by `WARM`: the near black `olive` 0, `turf` 2, `meadow` 1,
`turf` 3, `turf` 4), a letter `a` to `f` is `bark` 0 to 5 (the grown trunk's warm ramp, `a` its
outline), `.` empty.

Stage 3 uses the grown cherry's leaf method: a base holding the YT1 crown silhouette and the
hand drawn wood (`WOOD3`, thicker than YT1's towards the grown trunk, its S curve kept), and the
hand placed leaf list `art-source/stamps/cherry-young-3-leaves.list` (the grown cherry's leaf
library), composed by `leaves_hand.compose` (cast shade, tips past the rim, outline).

The PNGs are the source after this seed (the px shape pass edits them), so it refuses to write
over them without --force; --out <dir> writes a trial elsewhere. FROZEN after the YT4b shape pass
(2026-12-12): the PNGs were edited by hand and must not be re-run with --force.

    python3 art-source/plants/cherry-young-seed.py [--out dir] [--force]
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

SPECIES = "cherry"
GREENS = lh.GREEN_BY.get(SPECIES, lh.WARM)  # the cherry's are WARM
CELL = yt.CELL
BARK = {c: ("bark", k) for k, c in enumerate("abcdef")}

# stage: rows from the top of the cell; the last row stands on the cell floor
GRIDS = {}
GRIDS[0] = [  # a pointed top leaf and two side leaves on a short stem
    ".......0........",
    "......050.......",
    "......0540......",
    "...00.0430.00...",
    "..0540030.04530.",
    ".043320e003320..",
    "..0000aea.000...",
    "......aaaaa.....",
]
GRIDS[1] = [  # a tall tuft of small leaves, a hanging side leaf, a curving stem
    "......0.........",
    "....0050..0.....",
    "...040430040....",
    "..0045000430....",
    ".0503420020.....",
    ".045000420......",
    "..0420e0430.....",
    "...00aea0320....",
    ".....aea.020....",
    "......aea.0.....",
    "......aea.......",
    "......aeda......",
    "......afda......",
    ".....afeda......",
    ".....aaaaaa.....",
]
GRIDS[2] = [  # a tall crown tapering to a rounded top on a curving stem
    ".......0........",
    "......050.......",
    ".....00430.0....",
    "....05400.040...",
    "...0454200430...",
    "..050430402040..",
    "..045004500430..",
    "...05043420200..",
    "..0543043420440.",
    ".055043204343020",
    "..0420343403200.",
    "...00203232020..",
    "..0220e200000...",
    "...00.e0........",
    ".....aea........",
    ".....aea........",
    "......aea.......",
    "......aea.......",
    "......aeda......",
    "......aeda......",
    ".....aeda.......",
    ".....afda.......",
    ".....afeda......",
    ".....afeda......",
    "....afedca......",
    "....afedcba.....",
    "...aaaaaaaaa....",
]
# stage 3 wood: (row, first column, pixels), hand drawn: two limbs into the low lobes, the
# trunk curving right then back left as the grown cherry's, a root flare to the right
WOOD3 = [
    (28, 17, "aea"), (29, 18, "aea"), (30, 18, "aea"), (31, 19, "aea"), (28, 27, "aea"),
    (29, 26, "aea"), (30, 26, "aea"), (31, 25, "aea"), (32, 20, "aeaaaea"),
    (33, 20, "afeddca"), (34, 20, "afedca"), (35, 21, "afedca"), (36, 21, "afeeca"),
    (37, 22, "afedca"), (38, 22, "afebca"), (39, 23, "afedca"), (40, 23, "afeeca"),
    (41, 23, "afedca"), (42, 22, "afedcca"), (43, 22, "afeedca"), (44, 21, "afedcca"),
    (45, 21, "afeedca"), (46, 20, "afeedcba"), (47, 20, "afebdcba"), (48, 19, "afeedccba"),
    (49, 19, "afeedcdcba"), (50, 18, "afeedcbdcba"), (51, 18, "afeedcbddcba"),
    (52, 17, "afeedccbdedcba"), (53, 16, "afeedcbbcdeddcba"),
    (54, 15, "afeeddcbbcdeeddcba"), (55, 15, "aaaaaaaaaaaaaaaaaa"),
]
# sky between the two low lobes (YT1's seam), the limbs showing in it
LOBE_GAP = [(x, y) for y in range(27, 34) for x in range(22, 25)]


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
    for x, y in LOBE_GAP:
        base[y, x] = 0
    for y, x0, run in WOOD3:
        for dx, c in enumerate(run):
            if c != ".":
                base[y, x0 + dx] = px.INDEX_OF[BARK[c]]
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
    print("wrote", SPECIES, "young 0 to 3 in", a.out)


if __name__ == "__main__":
    main()
