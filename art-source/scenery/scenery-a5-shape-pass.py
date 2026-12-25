"""The hand shape pass over package A5's pictures (note 147), judged crop by crop at 8x. It has
run; the PNGs are the source now, so it refuses to run again.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
from scenery_lib import c, grid, h2, over, px  # noqa: E402

FROZEN = True
OUT = sys.argv.pop(1) if len(sys.argv) > 1 else HERE
T = {k: c("timber", k) for k in range(5)}


def edit(names, change):
    for name in names.split():
        for tail in ("", "-fall", "-winter"):
            path = os.path.join(OUT, name + tail + ".png")
            if os.path.exists(path):
                pic = px.read_indexed(path).copy()
                change(pic, tail)
                px.write_indexed(pic, path)


if FROZEN:
    raise SystemExit("frozen: the PNGs in art-source/scenery/ are the source")


def tips(pic, tail):
    """Twig ends that the outline turned into black blocks get their lit left side back."""
    h, w = pic.shape
    light = {T[k] for k in range(1, 5)} | {c("lawn", 7), c("lawn", 1)}
    p = np.pad(pic, 1)
    ends = np.array([[pic[y, x] == T[0] and not any(int(v) in light for v in p[y:y + 3, x:x + 3].ravel())
                      for x in range(w)] for y in range(h)])
    for y, x in zip(*np.nonzero(ends)):
        if x + 1 < w and pic[y, x + 1] == T[0]:
            pic[y, x] = T[3]


edit("driftwood-small-a driftwood-small-b driftwood-log driftwood-root", tips)


def stems(pic, tail):
    """Thrift: every stem runs down into its cushion."""
    h, w = pic.shape
    stalk = c("needle", 3) if not tail else c("thatch", 4)
    for x in range(w):
        for y in range(6, h - 4):
            if pic[y, x] == 0 and pic[y - 1, x] == stalk and pic[y - 2, x]:
                pic[y, x] = stalk


edit("thrift", stems)

TAIL = """
0.....0
030.020
0330320
.03320.
.02320.
..0320.
...00..
"""


def fishes(pic, tail):
    """Two clear fish tails stand out of the open cask."""
    pic[:8, 2:17] = 0
    fish = grid(TAIL, {"0": ("shoal", 0), "2": ("glass", 2), "3": ("glass", 3)})
    over(pic, fish, 3, 2 if not tail else 3)
    over(pic, fish[:, ::-1], 9, 3)
    if tail:                                               # frost on them
        for x, y in ((4, 4), (8, 4), (10, 4), (14, 4)):
            pic[y, x] = c("lawn", 7)


edit("fish-casks", fishes)


def tide_mark(pic, tail):
    """The lantern's pile: weed in a ragged band, not a block."""
    for y in range(39, 44):
        for x in range(11, 15):
            wet = y - 39 + 2 * h2(x, 3, 5)
            pic[y, x] = c("moss", 1 if x < 13 else 0) if wet > 2.6 else T[(4, 3, 2, 1)[x - 11]]


edit("dock-lantern dock-lantern-lit", tide_mark)


def plant(pic, tail):
    """The rail's stakes go down into the grass."""
    bark = [c("bark", k) for k in range(5)]
    for x in list(range(6, 11)) + list(range(33, 38)):
        col = [y for y in range(20, 34) if pic[y, x] in bark]
        for y in range(max(col, default=33) + 1, 33):
            if pic[y, x] == 0:
                pic[y, x] = pic[max(col), x]


edit("eel-traps", plant)
