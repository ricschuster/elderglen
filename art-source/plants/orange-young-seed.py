"""The orange's young stages finish (Package YT5, note 115, 2026-12-12).

FROZEN after the YT5b shape pass: the PNGs are the source now; do not re-run with --force.

Seeds the four young orange pictures from the approved YT1 blockouts (`shapes_yt1.py`): the
silhouette, height, cell and foot of each stage kept, finished to the grown orange's standard
(`orange.png`, FT4c) by the method of `apple-young-seed.py` (YT2) and the small leaf recipe of
YT2c. One look all year (owner, SC-238): the grown orange's darker summer greens (`GREEN_BY`:
the olive gaps, `turf` 1, `turf` 2, `meadow` 1, `turf` 3, `turf` 4 the brightest), its round
dark trunk on the grown trunk's bark ramp (`bark` 4 lit, 3 and 2 the body, 1 the shade).

- orange-young-0 (16x32, 8 px): a tiny dark ball of four small leaves on a short stem.
- orange-young-1 (16x32, 15 px): a small dark ball of about ten small leaves on a thin stem.
- orange-young-2 (16x32, 27 px): a compact dark ball of small leaves on a long straight stem.
- orange-young-3 (48x56, 51 px): a round dark ball on three limbs and a long straight trunk.

Stages 0 to 2: a hand drawn wood grid (`WOOD`: rows from the top of the cell, `a` to `f` the
`bark` 0 to 5, `.` empty), small leaves from `leaves_small.py` placed by hand (`PLACES`, back
first), composed by `leaves_small.compose`, then hand fixes (`FIX`: a row's pixels from a column,
a space keeps the pixel). Digits are `leaf` steps (0 the outline and gaps, 2 to 5 the tones).

Stage 3 uses `leaves_hand.compose` on a base of the YT1 crown silhouette and the hand drawn wood
`WOOD3`, with the hand placed list `art-source/stamps/orange-young-3-leaves.list`.

The PNGs are the source after this seed (the px shape pass edits them), so it refuses to write
over them without --force; --out <dir> writes a trial elsewhere.

    python3 art-source/plants/orange-young-seed.py [--out dir] [--force]
"""
import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools"))
import leaves_hand as lh  # noqa: E402
import leaves_small as ls  # noqa: E402
import px  # noqa: E402
import shapes_yt1 as yt  # noqa: E402

SPECIES = "orange"
GREENS = lh.GREEN_BY[SPECIES]
CELL = yt.CELL
BARK = {c: ("bark", k) for k, c in enumerate("abcdef")}

# stage: {row: (first column, pixels)} of wood
WOOD = {
    0: {29: (7, "aea"), 30: (7, "aea"), 31: (6, "aaaaa")},
    1: {24: (7, "aea"), 25: (7, "aea"), 26: (7, "aea"), 27: (7, "aea"), 28: (7, "aeca"),
        29: (7, "aeca"), 30: (6, "aedca"), 31: (5, "aaaaaaa")},
    2: {**{y: (7, "aeca") for y in range(16, 27)}, 24: (7, "aedca"), 27: (7, "aedca"),
        28: (6, "aeddca"), 29: (6, "aeedcba"), 30: (5, "aeeddcba"), 31: (4, "aaaaaaaaaa")},
}
PLACES = {
    0: [("s", 5, 27, "S"), ("s", 8, 27, "S"), ("ul", 5, 25, "M"), ("u", 8, 25, "M"),
        ("s", 7, 26, "L")],
    1: [("r", 3, 19, "S"), ("r", 7, 19, "S"), ("r", 4, 21, "S"), ("s", 8, 22, "D"),
        ("ul", 4, 17, "S"), ("u", 8, 17, "S"), ("l", 3, 20, "S"), ("r", 8, 20, "S"),
        ("d", 5, 22, "D"), ("dd", 8, 22, "D"), ("UL", 4, 18, "M"), ("U", 8, 18, "M"),
        ("s", 6, 20, "M"), ("dr", 8, 21, "M"), ("ul", 6, 18, "L"), ("s", 4, 20, "L")],
    2: [("r", 2, 8, "S"), ("r", 6, 8, "S"), ("r", 10, 8, "S"), ("r", 2, 11, "S"),
        ("r", 6, 11, "S"), ("r", 10, 11, "S"), ("r", 4, 13, "D"), ("r", 8, 13, "D"),
        ("ul", 3, 6, "S"), ("u", 6, 5, "S"), ("u", 9, 5, "S"), ("U", 11, 6, "S"),
        ("l", 1, 9, "S"), ("r", 12, 9, "S"), ("dl", 2, 12, "S"), ("d", 6, 12, "S"),
        ("dd", 9, 12, "S"), ("dr", 11, 12, "S"), ("d", 4, 14, "D"), ("dd", 8, 14, "D"),
        ("dd", 11, 13, "D"),
        ("UL", 3, 7, "M"), ("u", 7, 6, "M"), ("U", 10, 7, "M"), ("l", 2, 10, "M"),
        ("s", 6, 9, "M"), ("r", 11, 10, "M"), ("d", 5, 11, "M"), ("dd", 9, 10, "M"),
        ("dr", 10, 12, "M"), ("dl", 3, 12, "M"), ("s", 7, 13, "M"),
        ("UL", 4, 6, "L"), ("ul", 6, 7, "L"), ("s", 4, 9, "L"), ("s", 9, 8, "L")],
}
FIX = {0: {}, 1: {}, 2: {}}
# stage 3 wood: (row, first column, pixels), hand drawn; three limbs out of a long straight
# trunk, thicker than YT1's towards the grown trunk, a soft root flare with no leg gap
TRUNK = ("aeddcba", "aedccba", "adddcba", "aedcdba", "aeddcba", "adcdcba", "aeddcca")
WOOD3 = [
    (29, 17, "aea"), (29, 24, "aea"), (29, 31, "aca"),
    (30, 18, "aea"), (30, 24, "aea"), (30, 30, "aca"),
    (31, 19, "aea"), (31, 24, "aea"), (31, 29, "aca"),
    (32, 19, "aeea"), (32, 24, "aea"), (32, 28, "adca"),
    (33, 20, "aeea"), (33, 24, "aea"), (33, 27, "adca"),
    (34, 21, "aeedddca"),
] + [(y, 21, TRUNK[y % len(TRUNK)]) for y in range(35, 49)] + [
    (49, 20, "aeeddcba"), (50, 20, "aeddedcba"), (51, 19, "aeeddcdcba"),
    (52, 18, "aeddcdddcba"), (53, 17, "aedddcddcccba"), (54, 16, "aeddedcddcdccba"),
    (55, 15, "aaaaaaaaaaaaaaaaa"),
]
CLEAR3 = 32  # the YT1 crown's dark V under the ball goes to sky from this row, so the limbs show


def grid_picture(stage):
    w, h = CELL[stage]
    base = [["."] * w for _ in range(h)]
    for y, (x0, run) in WOOD[stage].items():
        base[y][x0:x0 + len(run)] = list(run)
    rows = [list(r) for r in ls.compose(["".join(r) for r in base], PLACES[stage])]
    for y, (x0, run) in FIX[stage].items():
        for dx, c in enumerate(run):
            if c != " ":
                rows[y][x0 + dx] = c
    idx = np.zeros((h, w), np.uint8)
    for y in range(h):
        for x, c in enumerate(rows[y]):
            if c != ".":
                idx[y, x] = px.INDEX_OF[BARK[c] if c in BARK else GREENS[int(c)]]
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
            if near and rows[y][x] in "OLlk" and y < CLEAR3:
                base[y, x] = px.INDEX_OF[("turf", 3)]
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
        print("wrote", path)


if __name__ == "__main__":
    main()
