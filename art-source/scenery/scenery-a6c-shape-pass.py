"""The hand shape pass over package A6c's pictures (note 147), judged crop by crop at 9x. It has
run; the PNGs are the source now, so it refuses to run again.
"""
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
from scenery_lib import c, grid, over, px  # noqa: E402
from scenery_shapes import dot, line, rect  # noqa: E402

FROZEN = True
if FROZEN:
    raise SystemExit("frozen: the PNGs in art-source/scenery/ are the source")
WHERE = HERE
W = {k: c("siding", k) for k in range(8)}


def edit(names, change):
    for name in names.split():
        for path in glob.glob(os.path.join(WHERE, name + ".png")):
            pic = px.read_indexed(path).copy()
            change(pic, path)
            px.write_indexed(pic, path)


def specks(pic, _):
    """A px that touches nothing goes."""
    p = np.pad(pic > 0, 1)
    for y, x in zip(*np.nonzero(pic)):
        if p[y:y + 3, x:x + 3].sum() == 1:
            pic[y, x] = 0


edit("feast-tree* hall-tree* hall-garland hall-wreath ribbon-pole gift-pile market-pier", specks)


def costumes(pic, _):
    """The sponge hat sits on its brim, the tart hat on the counter."""
    sponge, tart = pic[:14, 1:16].copy(), pic[9:17, 16:30].copy()
    pic[:17] = 0
    over(pic, sponge, 1, 2)
    over(pic, tart, 16, 9 + (17 - 9 - 1 - np.nonzero(tart.any(axis=1))[0][-1]))
    over(pic, grid("0RRRRRRRrrrrrr0\n.0000000000000.", {"0": ("fruit", 0), "R": ("fruit", 4), "r": ("fruit", 3)}), 1, 15)


edit("costume-stall", costumes)


def curios(pic, _):
    """The little clock: a gabled case with a round face."""
    rect(pic, 9, 35, 7, 8, W[1])
    over(pic, grid("""
...0...
..0A0..
.0AAa0.
0ACkCa0
0ACkka0
0ACCCa0
0aaaaa0
0000000""", {"0": ("siding", 1), "A": ("amber", 3), "a": ("amber", 2), "C": ("cream", 4), "k": ("azure", 0)}), 9, 35)


edit("market-curios*", curios)


def kettle(pic, path):
    """A round kettle with a bail and a spout, and one soft curl of steam when it is hot."""
    for y in range(28, 43):                                # the post and the back behind it, clean again
        for x in range(0, 9):
            pic[y, x] = pic[26, x]
    over(pic, grid("""
...000...
..0...0..
.0.000.0.
.0033300.
00433221.
0044322210
.0432221.
..00000..""", {"0": ("shingle", 0), "1": ("shingle", 1), "2": ("shingle", 2), "3": ("shingle", 3), "4": ("shingle", 5)}), 0, 35)
    if "lit" in path:
        for x, y in ((3, 33), (2, 32), (2, 31), (3, 30), (4, 29), (4, 28)):
            dot(pic, x, y, c("limewash", 5))


edit("market-trader*", kettle)


def rods(pic, _):
    """Rod tips bend and carry a red float each."""
    for x, y, d in ((9, 15, -1), (24, 17, -1)):
        dot(pic, x + d, y - 1, W[5]), dot(pic, x + 2 * d, y - 1, W[4])
        line(pic, x + 2 * d, y, x + 2 * d, y + 4, c("limewash", 3))
        dot(pic, x + 2 * d, y + 5, c("cloth", 4)), dot(pic, x + 2 * d, y + 6, c("cream", 4))


edit("pier-booth*", rods)


def flames(pic, _):
    """Candle flames on the table stand straight over the wick."""
    amber = c("amber", 3)
    for y, x in zip(*np.nonzero(pic == amber)):
        if y < 14 and x + 1 < pic.shape[1] and pic[y, x + 1] == c("gold", 4) and pic[y, x - 1] == 0:
            pic[y, x] = 0


edit("feast-table-*-lit hall-candles-lit", flames)
