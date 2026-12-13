"""FBt (note 130): the Brimmer quilt bed's turn 1 redrawn by the turned bed rule.

Turn 1 read as a tall cabinet: a headboard ran down the left side as a post column and the
pillows stood in a column beside it. Redrawn from scratch at 32x64 by the rule (note 130,
"Turned beds"), with the human oak bed (`art-source/furniture/human/oak-bed-1.png`) as the
reference: the bed lies top to bottom seen from above, a low rounded honey oak headboard across
the top with turn 0's gold boss, two round soft pillows under it, the sheet turned down with
turn 0's madder hem, the patchwork quilt flat seen from above (turn 0's five patch ramps and
madder border, the patches turned: columns of tall patches, seams that never line up, one soft
fold), the quilt's madder border rolled over the foot, a low rounded foot board across the
bottom, and one thin rail down the shaded right side. The bottom row is the bottom of the 2 by 3
tile footprint (rows 16 to 63); the headboard rises five pixels above it.

Shapes are hand written rows (`BED`); the patchwork, grain and pillow marks are placed one by
one with the FBh ops (`hand_fbh.Pic`), so the finish matches the hand draw round.

    python3 art-source/furniture/brimmer/hand_fbt.py [--view] [--review]

`--view` writes an 8x crop to `art-source/build/review/fbt-crops`; `--review` writes
`art-source/build/review/fbt-beds.png` (4x on the brick floor with ground shadows, a human and a
Brimmer: the turns as at HEAD above, the redraw below with the human oak bed turn 1 beside).
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_fbh as fbh  # noqa: E402
import hand_fbr as fbr  # noqa: E402
from hand_fb import px  # noqa: E402

BEFORE = "fc817248"  # the commit holding the Brimmer bed before FBt
KEY = {
    "O": ("timber", 0),
    "1": ("hair", 2), "2": ("hair", 3), "3": ("hair", 4), "4": ("hair", 5), "5": ("hair", 5),
    "W": ("cream", 4), "w": ("cream", 3), "v": ("cream", 2), "u": ("cream", 1),
    "X": ("fruit", 2), "x": ("fruit", 1), "V": ("fruit", 0),
    "R": ("paint", 3), "r": ("paint", 2), "q": ("paint", 1),
    "T": ("thatch", 4),
    "c": ("gold", 4), "b": ("gold", 3), "a": ("gold", 2), "Z": ("gold", 1),
}

# one round soft pillow, 12 by 7, lit on its upper left, its edge a soft cream line (no outline)
_PIL = ["..uuuuuuuu..",
        ".uWWWWWWwwu.",
        "uWWWWWwwwwvu",
        "uWWwwwwwwvvu",
        "uWwwwwwwvvvu",
        ".uwwwvvvvvu.",
        "..uuuuuuuu.."]
_RAIL = "O32O"   # the thin near rail down the shaded side

BED = (
    ["." * 32] * 11 + [
        # the low rounded headboard: its top seen as a lit cap along the arc, the face below,
        # a small gold boss in the middle as on turn 0
        "..........OOOOOOOOOOOO..........",
        ".......OOO554444444443OOO.......",
        ".....OO" + "554444444444444433" + "OO.....",
        "...OO" + "5443333333333333333322" + "OO...",
        "..O" + "543333333333cb333333333322" + "O..",
        ".O" + "543333333333cbaZ333333333221" + "O.",
        "O" + "43333333333333aZ33333333333221" + "O",
        "O" + "3" + "2" * 26 + "111" + "O",
        "O" * 32,
    ]
    # the sheet in the headboard's shade, two pillows on it
    + ["O" + "u" * 27 + _RAIL]
    + ["O" + "v" + (p + "v" + p).replace(".", "v") + "v" + _RAIL for p in _PIL]
    # the sheet turned down over the quilt, then turn 0's madder hem
    + ["O" + "W" * 18 + "w" * 9 + _RAIL,
       "O" + "w" * 16 + "v" * 11 + _RAIL,
       "O" + "R" * 13 + "r" * 10 + "q" * 4 + _RAIL]
    # the quilt: madder border down each side, the patches laid on T by the ops
    + ["O" + ("XX" if y < 44 else "xx") + "T" * 23 + "VV" + _RAIL for y in range(31, 56)]
    # the madder border rolled over the foot
    + ["O" + "X" * 15 + "x" * 12 + _RAIL,
       "O" + "x" * 16 + "V" * 11 + _RAIL]
    + [
        # the low rounded foot board: a lit cap, the face, a soft round foot at each corner
        ".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOO.",
        "O" + "555" + "4" * 23 + "3322" + "O",
        "O" + "4" + "3" * 25 + "2221" + "O",
        "O" + "3" * 25 + "22211" + "O",
        ".O" + "2" * 24 + "1111" + "O.",
        "..OOOOOOOOOOOOOOOOOOOOOOOOOOOO..",
    ]
)

# the patches, turned: columns three or four wide, patches four to seven tall, the five ramps
# of turn 0, seams that never line up across; one soft fold across the middle; grain on the
# boards as a few hand lines; a dimple on each pillow
OPS = """
patch 3 31 6 35 thatch
patch 3 36 6 41 azure
patch 3 42 6 45 paint
patch 3 46 6 50 needle
patch 3 51 6 55 cream
patch 7 31 10 36 needle
patch 7 37 10 40 cream
patch 7 41 10 46 thatch
patch 7 47 10 51 azure
patch 7 52 10 55 paint
patch 11 31 13 34 paint
patch 11 35 13 39 thatch
patch 11 40 13 44 needle
patch 11 45 13 48 cream
patch 11 49 13 55 thatch
patch 14 31 17 36 azure
patch 14 37 17 42 paint
patch 14 43 17 46 azure
patch 14 47 17 51 needle
patch 14 52 17 55 cream
patch 18 31 21 34 cream
patch 18 35 21 40 needle
patch 18 41 21 45 cream
patch 18 46 21 50 paint
patch 18 51 21 55 azure
patch 22 31 25 36 paint
patch 22 37 25 41 azure
patch 22 42 25 47 thatch
patch 22 48 25 52 needle
patch 22 53 25 55 paint
on paint,thatch,needle,azure,cream
line -1 3,45 9,44 15,44 20,43 25,42
line 1 3,44 9,43 15,43 20,42 25,41
on hair
line -1 6,17 11,17
line -1 19,16 24,16
line 1 8,15 12,15
line -1 5,60 12,60
line -1 17,61 23,61
line 1 14,59 19,59
line -1 29,26 29,29
line -1 30,40 30,43
on cream
m nick 7 23
m nick 20 23
"""


def draw():
    a = np.zeros((64, 32), np.uint8)
    for y, row in enumerate(BED):
        assert len(row) == 32, (y, len(row), row)
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = px.INDEX_OF[KEY[ch]]
    assert len(BED) == 64, len(BED)
    pic = fbh.Pic(a)
    pic.run(OPS)
    return pic.a


def review(new):
    before = {n: fbh.fbr_pic(n, BEFORE) for n in ("quilt-bed-1", "quilt-bed-0")}
    human = px.read_indexed(os.path.join(HERE, "..", "human", "oak-bed-1.png"))
    after = {**new, "oak-bed-1": human}
    wid = 6 + 2 * 20 + sum(a.shape[1] + 4 for a in after.values())
    top = fbr.floor_strip(before, ["quilt-bed-1", "quilt-bed-0"], wid)
    bot = fbr.floor_strip(after, ["quilt-bed-1", "quilt-bed-0", "oak-bed-1"], wid)
    z, pad = 4, 12
    out = Image.new("RGBA", (wid * z + 2 * pad, 96 * z * 2 + 3 * pad), (50, 46, 44, 255))
    out.alpha_composite(fbr.big(top, z), (pad, pad))
    out.alpha_composite(fbr.big(bot, z), (pad, 2 * pad + 96 * z))
    path = os.path.join(fbr.REVIEW_DIR, "fbt-beds.png")
    out.save(path)
    print("review", path)


def main():
    a = draw()
    path = os.path.join(HERE, "quilt-bed-1.png")
    old = px.read_indexed(path)
    assert old.shape == a.shape, (old.shape, a.shape)
    px.write_indexed(a.astype(old.dtype), path)
    print("wrote quilt-bed-1")
    built = {"quilt-bed-1": a, "quilt-bed-0": px.read_indexed(os.path.join(HERE, "quilt-bed-0.png"))}
    if "--view" in sys.argv:
        fbr.VIEW = os.path.join(fbr.REVIEW_DIR, "fbt-crops")
        fbr.view({"quilt-bed-1": a})
    if "--review" in sys.argv:
        review(built)


if __name__ == "__main__":
    main()
