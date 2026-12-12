"""FROZEN after the shape pass YT6b (2026-12-12): the PNGs are the source now; do not re-run with
`--force`.

The peach's young stages finish (Package YT6, note 115, 2026-12-12).

Seeds the four young peach pictures from the approved YT1 blockouts (`shapes_yt1.py`): the
silhouette, height, cell and foot of each stage kept, finished to the grown peach's standard
(`peach.png`, its summer `peach-summer.png`) by the YT2c small leaf recipe. One look all year
(owner, SC-238): the grown peach's summer greens (`SUMMER_BY["peach"]`, the warm set the game
shows the grown peach in), its warm bark ramp; tall and thin (ruling 1).

- peach-young-0 (16x32, 9 px): one narrow top leaf and a drooping side leaf on a slim stem.
- peach-young-1 (16x32, 15 px): a thin stem leaning right, narrow drooping leaves along it.
- peach-young-2 (16x32, 28 px): a slim stem leaning right, leaves and hanging strands along it.
- peach-young-3 (48x56, 52 px): a narrow crown leaning right with hanging strands, a slim trunk
  forking low (the grown peach's Y) with a small root flare.

Stages 0 to 2: a hand drawn wood grid (`a` to `f` are `bark` 0 to 5, the grown trunk's warm
ramp: `a` the outline, `e` the lit left, `d` the body, `c` the shade, `b` the dark flecks) and
hand placed small leaves from `leaves_small.py` (the hanging and outward ones for the peach's
strands), composed by `leaves_small.compose`. Stage 3: a base of the YT1 crown silhouette and
the hand drawn wood `WOOD3`, and the hand placed list `art-source/stamps/peach-young-3-leaves.list`
(the grown peach's long narrow leaf library), composed by `leaves_hand.compose`.

The PNGs are the source after this seed (the px shape pass edits them), so it refuses to write
over them without --force; --out <dir> writes a trial elsewhere.

    python3 art-source/plants/peach-young-seed.py [--out dir] [--force]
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

SPECIES = "peach"
GREENS = lh.SUMMER_BY[SPECIES]  # the grown peach's summer (peach-summer.png)
CELL = yt.CELL
BARK = {c: ("bark", k) for k, c in enumerate("abcdef")}

# stage: (wood rows from the top of the cell, the last row on the cell floor; leaves back first)
WOOD = {}
LEAVES = {}
WOOD[0] = [  # rows 23 to 31
    "................",
    "................",
    "................",
    "................",
    "........a.......",
    ".......ada......",
    ".......aea......",
    ".......aeda.....",
    "......aaaaa.....",
]
LEAVES[0] = [("dl", 5, 26, "M"), ("u", 8, 24, "M"), ("s", 9, 28, "S"), ("u", 8, 24, "L")]
WOOD[1] = [  # rows 17 to 31: a thin stem leaning right
    "................",
    "................",
    "................",
    "................",
    "........ada.....",
    "........ada.....",
    "........ada.....",
    ".......aeda.....",
    ".......ada......",
    "......aeda......",
    "......ada.......",
    "......ada.......",
    ".....aeda.......",
    ".....aedca......",
    ".....aaaaaa.....",
]
LEAVES[1] = [
    ("dr", 10, 22, "S"), ("dd", 12, 24, "S"), ("dl", 5, 23, "S"),
    ("u", 9, 18, "M"), ("dr", 10, 20, "M"), ("dl", 6, 20, "M"), ("dl", 4, 25, "M"),
    ("d", 3, 27, "S"), ("r", 9, 25, "M"), ("ul", 8, 19, "L"),
]
WOOD[2] = [  # rows 4 to 31: a slim stem leaning right into the crown
    "................",
    "................",
    "................",
    "................",
    "..........a.....",
    ".........aea....",
    ".........ada....",
    ".........ada....",
    "........ada.....",
    "........ada.....",
    "........ada.....",
    "........ada.....",
    "........ada.....",
    "........ada.....",
    ".......aeda.....",
    ".......aeda.....",
    ".......aeda.....",
    ".......aeda.....",
    ".......aeca.....",
    ".......aeda.....",
    ".......aeda.....",
    ".......aeca.....",
    ".......aeda.....",
    ".......aeda.....",
    ".......aeba.....",
    "......aeedca....",
    "......aedbca....",
    ".....aaaaaaa....",
]
LEAVES[2] = [
    # back: the two hanging strands at the sides, hanging lower than the middle
    ("d", 5, 10, "S"), ("dd", 5, 13, "S"), ("d", 5, 16, "D"),
    ("dd", 12, 9, "S"), ("d", 12, 12, "S"), ("dd", 12, 15, "D"),
    # mid: up on top, along the stem
    ("ul", 9, 6, "M"), ("U", 11, 6, "M"), ("u", 10, 5, "M"),
    ("dl", 7, 9, "M"), ("dr", 10, 10, "M"), ("dl", 7, 13, "M"), ("dd", 10, 14, "S"),
    # lit on the upper left of each clump
    ("ul", 9, 6, "L"), ("d", 5, 10, "L"), ("dl", 7, 9, "L"), ("dd", 12, 9, "L"),
]
# stage 3 wood: (row, first column, pixels), hand drawn: a slim trunk leaning right, a low Y
# fork whose two limbs reach the crown's underside in the sky between the strands, a small
# root flare (the grown peach's, narrower)
WOOD3 = [
    (26, 33, "aea"),
    (27, 32, "aeda"),
    (28, 32, "ada"),
    (29, 31, "aeda"),
    (30, 31, "ada"),
    (31, 20, "aea"),
    (31, 30, "aeda"),
    (32, 20, "aeda"),
    (32, 25, "aedca"),
    (32, 30, "ada"),
    (33, 21, "aeda"),
    (33, 25, "aedcadca"),
    (34, 22, "aeaaedcdca"),
    (35, 24, "aeddca"),
    (36, 24, "aedca"),
    (37, 24, "aedca"),
    (38, 24, "aebca"),
    (39, 24, "aedca"),
    (40, 24, "afdca"),
    (41, 24, "aedca"),
    (42, 23, "aedcca"),
    (43, 23, "aedba"),
    (44, 23, "aedca"),
    (45, 23, "afdca"),
    (46, 23, "aedca"),
    (47, 23, "aeddca"),
    (48, 23, "aedbca"),
    (49, 22, "aeeddcca"),
    (50, 21, "aeeddddca"),
    (51, 21, "aeedddcca"),
    (52, 20, "aeedbddccca"),
    (53, 19, "aeeddddcdcca"),
    (54, 18, "aeedcbdddcccca"),
    (55, 17, "aaaaaaaaaaaaaaa"),
]


def to_index(rows, w, h):
    idx = np.zeros((h, w), np.uint8)
    y0 = h - len(rows)
    for k, row in enumerate(rows):
        assert len(row) == w, (k, len(row))
        for x, c in enumerate(row):
            if c != ".":
                idx[y0 + k, x] = px.INDEX_OF[BARK[c] if c in BARK else GREENS[int(c)]]
    return idx


def small_picture(stage):
    w, h = CELL[stage]
    wood = WOOD[stage]
    top = h - len(wood)
    base = ["." * w] * top + wood
    rows = ls.compose(base, LEAVES[stage])
    return to_index(rows, w, h)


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
    leaves, places, bark, tips = lh.read_list(os.path.join(
        os.path.dirname(HERE), "stamps", f"{SPECIES}-young-3-leaves.list"))
    step, is_bark = lh.compose(base, leaves, places, tips)
    # the sky between the hanging strands (YT1's gaps below the crown) stays open: leaves the
    # composer let reach into it are cleared and the leaves beside it closed with the outline
    for y in range(23, h):
        for x in range(w):
            if rows[y][x] == "." and not is_bark[y, x]:
                step[y, x] = -1
    for y, x in zip(*np.nonzero(step >= 1)):
        if any(0 <= y + dy < h and 0 <= x + dx < w and step[y + dy, x + dx] < 0
               and not is_bark[y + dy, x + dx] for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            step[y, x] = 0
    res = np.zeros_like(base)
    for s in range(7):
        res[step == s] = px.INDEX_OF[GREENS[s]]
    res[is_bark] = base[is_bark]
    for x, y, s in bark:
        res[y, x] = px.INDEX_OF[("bark", s)]
    return res


def picture(stage):
    return stage3() if stage == 3 else small_picture(stage)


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
    print("wrote", SPECIES, "young 0 to 3 to", a.out)


if __name__ == "__main__":
    main()
