"""The pomegranate's young stages finish (Package YT7, note 115, 2026-12-12).

Seeds the four young pomegranate pictures from the approved YT1 blockouts (`shapes_yt1.py`):
the silhouette, height, cell and foot of each stage kept, finished to the grown pomegranate's
standard (FT6c, FT6d) by the method of `apple-young-seed.py` (YT2) and the small leaf recipe of
YT2c. One look all year (owner, SC-238): the grown pomegranate's summer greens
(`SUMMER_BY["pomegranate"]`, pomegranate-summer.png: the olive gaps, `meadow` 0, `lawn` 1,
`meadow` 1, `leaf` 4, `leaf` 5 the gloss), its short multi stem trunk on the grown trunk's warm
bark ramp (`bark` 4 lit, 3 the body, 2 the shade, 5 a rare fleck). Low and shrubby (ruling 1),
the shortest at every stage.

- pomegranate-young-0 (16x32, 6 px): three small leaves low and wide on a tiny stem.
- pomegranate-young-1 (16x32, 12 px): two short stems, clumps of small leaves low and wide.
- pomegranate-young-2 (16x32, 23 px): two short stems under a low crown, widest near the foot.
- pomegranate-young-3 (48x56, 44 px): a low wide shrubby crown of small masses on two short
  stems.

Stages 0 to 2: a hand drawn wood grid (`WOOD`: rows from the top of the cell, `a` to `f` the
`bark` 0 to 5, `.` empty), small leaves from `leaves_small.py` placed by hand (`PLACES`, back
first), composed by `leaves_small.compose`, then `soften` (inner gaps to the darkest green) and hand fixes (`FIX`: a row's pixels from a column,
a space keeps the pixel). Digits are `leaf` steps (0 the outline and gaps, 2 to 6 the tones).

Stage 3 uses `leaves_hand.compose` on a base of the YT1 crown silhouette and the hand drawn wood
`WOOD3` (kept behind the crown above `HIDE3`), with the hand placed list
`art-source/stamps/pomegranate-young-3-leaves.list` (the grown pomegranate's small glossy leaf
library).

FROZEN after the px shape pass (YT7b, 2026-12-12): the PNGs were edited in place and are the
source now; do not re-run with --force.

The PNGs are the source after this seed (the px shape pass edits them), so it refuses to write
over them without --force; --out <dir> writes a trial elsewhere.

    python3 art-source/plants/pomegranate-young-seed.py [--out dir] [--force]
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

SPECIES = "pomegranate"
GREENS = lh.SUMMER_BY[SPECIES]  # the grown pomegranate's summer (pomegranate-summer.png)
CELL = yt.CELL
BARK = {c: ("bark", k) for k, c in enumerate("abcdef")}

# stage: {row: [(first column, pixels), ...]} of wood
WOOD = {
    0: {29: [(7, "aea")], 30: [(7, "aea")], 31: [(6, "aaaaa")]},
    1: {23: [(4, "aea"), (9, "aea")], 24: [(4, "aea"), (9, "aea")],
        25: [(5, "aea"), (8, "aea")], 26: [(5, "aea"), (8, "aca")],
        27: [(6, "aeda")], 28: [(6, "aeca")], 29: [(5, "aeedca")], 30: [(5, "aedcda")],
        31: [(4, "aaaaaaaa")]},
    2: {**{y: [(4, "aeda"), (9, "aeca")] for y in range(22, 26)}, 24: [(4, "aeea"), (9, "adca")],
        26: [(5, "aeda"), (9, "aeca")], 27: [(5, "aedaeca")], 28: [(5, "aeeaedca")],
        29: [(4, "aeedaedca")], 30: [(3, "aedddcdedca")], 31: [(2, "aaaaaaaaaaaa")]},
}
PLACES = {
    0: [("l", 2, 27, "S"), ("r", 10, 27, "S"), ("s", 7, 27, "M")],
    1: [("dl", 2, 23, "S"), ("dr", 11, 23, "S"), ("u", 5, 21, "S"), ("u", 9, 21, "S"),
        ("ul", 3, 21, "M"), ("U", 10, 21, "M"), ("l", 1, 25, "M"), ("r", 11, 25, "M"),
        ("s", 4, 22, "L"), ("s", 9, 22, "L"), ("s", 2, 25, "L")],
    2: [("r", 5, 12, "S"), ("r", 9, 12, "S"), ("r", 4, 14, "S"), ("r", 7, 16, "S"),
        ("r", 11, 18, "S"), ("d", 4, 19, "D"), ("d", 10, 19, "D"),
        ("dl", 1, 19, "S"), ("dd", 7, 19, "S"), ("dr", 12, 19, "S"),
        ("u", 7, 10, "S"), ("U", 10, 10, "S"), ("U", 12, 14, "S"), ("l", 1, 17, "S"),
        ("ul", 5, 10, "M"), ("u", 9, 10, "M"), ("UL", 1, 14, "M"), ("r", 8, 14, "M"),
        ("l", 3, 16, "M"), ("r", 10, 16, "M"), ("s", 5, 18, "M"),
        ("s", 6, 11, "L"), ("s", 3, 15, "L"), ("s", 8, 18, "L"), ("ul", 9, 15, "L")],
}
FIX = {0: {}, 1: {}, 2: {}}
# stage 3 wood: (row, first column, pixels), hand drawn; two short stems side by side, thicker
# than YT1's towards the grown trunk cluster, parting into a V under the low masses, a soft
# root flare with no leg gap
STEMS = ("aeedaeeca", "aeddaedca", "afedaeeca", "aeedadeca", "aedeaeeda", "aeedaedca",
         "aeddaeeca")
WOOD3 = [
    (32, 28, "aeda"), (33, 28, "aeda"), (34, 27, "aeeca"), (35, 27, "aeeca"),
    (36, 16, "aeda"), (36, 26, "aeeca"), (37, 16, "aeeda"), (37, 26, "aeeca"),
    (38, 17, "aeeda"), (38, 25, "aeeca"), (39, 17, "aeeda"), (39, 25, "aedca"),
    (40, 18, "aeeda"), (40, 24, "aeeca"), (41, 18, "aeeda"), (41, 24, "aedca"),
] + [(y, 19, STEMS[y % len(STEMS)]) for y in range(42, 50)] + [
    (50, 18, "aeedcaedcba"), (51, 17, "aeedcdaeedcba"), (52, 16, "aeedddcdeedccba"),
    (53, 15, "aeeddcddeedcdccba"), (54, 14, "aeddcdedcddedcccba"),
    (55, 14, "aaaaaaaaaaaaaaaaaa"),
]
HIDE3 = 40  # above this row the wood stays behind the crown (only the sky gaps show it)


def soften(rows):
    """Inner gaps between leaves (an olive pixel with no sky beside it and three or more leaf
    neighbours) go to the darkest green, so the small crowns are not more olive than the grown
    tree's (about half); the outline and the deeper partings stay olive."""
    h, w = len(rows), len(rows[0])
    near = [(0, 1), (0, -1), (1, 0), (-1, 0)]
    hits = []
    for y in range(h):
        for x in range(w):
            if rows[y][x] != "0":
                continue
            nb = [rows[y + dy][x + dx] if 0 <= y + dy < h and 0 <= x + dx < w else "."
                  for dy, dx in near]
            if "." not in nb and sum(c in "2345" for c in nb) >= 3:
                hits.append((y, x))
    for y, x in hits:
        rows[y][x] = "2"


def grid_picture(stage):
    w, h = CELL[stage]
    base = [["."] * w for _ in range(h)]
    for y, runs in WOOD[stage].items():
        for x0, run in runs:
            base[y][x0:x0 + len(run)] = list(run)
    rows = [list(r) for r in ls.compose(["".join(r) for r in base], PLACES[stage])]
    soften(rows)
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
            if near and rows[y][x] in "OLlk":
                base[y, x] = px.INDEX_OF[("turf", 3)]
    crown = base != 0
    for y, x0, run in WOOD3:
        for dx, c in enumerate(run):
            if c != "." and not (y < HIDE3 and crown[y, x0 + dx]):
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
    print("wrote", a.out, f"{SPECIES}-young-0..3.png")


if __name__ == "__main__":
    main()
