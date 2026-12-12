"""The apple's young stages finish (Package YT2, note 115, 2026-12-12).

Seeds the four young apple pictures from the approved YT1 blockouts (`shapes_yt1.py`): the
silhouette, height, cell and foot of each stage kept, finished to the grown apple's standard
(`apple.png`, FT1d to FT1f) and the tea bush's (TB1). One look all year (owner, SC-238): the
grown apple's summer greens.

- apple-young-0 (16x32, 7 px): two pointed leaves on a short stem.
- apple-young-1 (16x32, 15 px): a tuft of five leaves and one side leaf on a thin stem.
- apple-young-2 (16x32, 26 px): a wide crown of four leafy masses on a stout flared stem.
- apple-young-3 (48x56, 50 px): a round crown on a fork and a thicker trunk with a root flare.

Stages 0 to 2 are hand drawn grids, one character a pixel, as `tea-bush-seed.py`: a digit is a
`leaf` step as `leaves_hand.py` writes them (0 the closed outline and the gaps, 2 to 6 the leaf
tones, mapped to the warm greens by `WARM`: the near black `olive` 0, `turf` 2, `meadow` 1,
`turf` 3, `turf` 4, `turf` 5), a letter `a` to `f` is `bark` 0 to 5 (the grown trunk's warm
ramp, `a` its outline), `.` empty. Each leaf is a pointed lens lit on its upper left with its
shade on the right and below, its tip one pixel capped by the outline (the ragged edge).

Stage 3 is too big for a hand grid of single pixels to keep the grown tree's leaf size, so it
uses the grown apple's leaf method: a base holding the YT1 crown silhouette and the hand drawn
wood below (`WOOD3`, thicker than YT1's towards the grown trunk), and the hand placed leaf list
`art-source/stamps/apple-young-3-leaves.list` (the grown apple's leaf library), composed by
`leaves_hand.compose` (cast shade under and right of each leaf, tips past the rim, outline).

The PNGs are the source after this seed (the px shape pass edits them), so it refuses to write
over them without --force; --out <dir> writes a trial elsewhere.

    python3 art-source/plants/apple-young-seed.py [--out dir] [--force]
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

SPECIES = "apple"
GREENS = lh.GREEN_BY.get(SPECIES, lh.WARM)
CELL = yt.CELL
BARK = {c: ("bark", k) for k, c in enumerate("abcdef")}

# stage: rows from the top of the cell; the last row stands on the cell floor
GRIDS = {}
GRIDS[0] = [  # two pointed leaves angled up and apart on a short stem
    ".....0.....0....",
    "....0540.0540...",
    "....054305430...",
    ".....032d320....",
    "......00e00.....",
    ".......aea......",
    "......aaaaa.....",
]
GRIDS[1] = [  # a tuft of five leaves, one side leaf, a thin stem
    "......0..0......",
    ".....050050.....",
    "....054405440...",
    "...0544305430...",
    "...0543204320...",
    "....03204320....",
    "......00e00540..",
    ".......aea04430.",
    ".......aea0320..",
    ".......aea.00...",
    ".......aea......",
    ".......afca.....",
    ".......afca.....",
    "......afeca.....",
    "......aaaaaa....",
]
GRIDS[2] = [  # a wide crown of four leafy masses, a stout flared stem
    "...0...0...0....",
    "..050.050.050...",
    ".05440544005440.",
    ".054430443054430",
    "0544320432044320",
    ".044320320043320",
    "..0320020003220.",
    ".0540443200000..",
    "05443044320.....",
    "0443204320540...",
    "04320320544400..",
    ".03202054430440.",
    "..0000443204430.",
    ".....0432043320.",
    "......032003220.",
    "......0edc0020..",
    "......aedca.0...",
    "......afdca.....",
    "......afdba.....",
    "......afdca.....",
    "......aedca.....",
    "......afdca.....",
    ".....afedca.....",
    ".....afedcba....",
    "....afeadcbba...",
    "...aaaaaaaaaaa..",
]
# stage 3 wood: (row, first column, pixels), hand drawn; the limbs fork into the crown's gaps
WOOD3 = [
    (28, 28, "aea"), (29, 27, "aea"), (30, 26, "aea"), (30, 17, "aea"), (31, 18, "aea"),
    (31, 25, "aea"), (32, 19, "aeda"), (32, 24, "aeca"),
    (33, 20, "afeedcba"), (34, 20, "afeedcba"), (35, 20, "afeedcba"), (36, 20, "afedecba"),
    (37, 20, "afeedcba"), (38, 20, "afeedcba"), (39, 20, "afeadcba"), (40, 20, "afedacba"),
    (41, 20, "afeedcba"), (42, 20, "afeedcba"), (43, 20, "afedecba"), (44, 20, "afeedcba"),
    (45, 20, "afeedcba"), (46, 20, "afeedcba"), (47, 19, "afeeddcba"), (48, 19, "afeedcdba"),
    (49, 18, "afeedddcba"), (50, 18, "afeedcddcba"), (51, 17, "afeedcbdddcba"),
    (52, 16, "afeedcbaadddcba"), (53, 15, "afeedcbaaadeddcba"),
    (54, 13, "aafeedcbaaaafeddcbaa"), (55, 13, "aaaaaaaaaaaaaaaaaaaa"),
]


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
