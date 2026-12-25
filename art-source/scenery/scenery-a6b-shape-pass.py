"""The hand shape pass over package A6b's pictures (note 147), judged crop by crop at 6x. It has
run; the PNGs are the source now, so it refuses to run again.
"""
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
from scenery_lib import c, grid, over, px  # noqa: E402

FROZEN = True
if FROZEN:
    raise SystemExit("frozen: the PNGs in art-source/scenery/ are the source")
WHERE = HERE
W = {k: c("siding", k) for k in range(8)}


def edit(names, change):
    for name in names.split():
        for path in glob.glob(os.path.join(WHERE, name + ".png")):
            pic = px.read_indexed(path).copy()
            change(pic)
            px.write_indexed(pic, path)


def nubs(pic):
    """The one px under a stone's foot goes, and any px that touches nothing."""
    for _ in range(3):
        rows = np.nonzero(pic.any(axis=1))[0]
        if (pic[rows[-1]] > 0).sum() < 7:
            pic[rows[-1]] = 0
            pic[1:] = pic[:-1].copy()
    p = np.pad(pic > 0, 1)
    for y, x in zip(*np.nonzero(pic)):
        if p[y:y + 3, x:x + 3].sum() == 1:
            pic[y, x] = 0


edit("bonfire bonfire-lit-? driftwood-bench eve-gourds* show-table bandstand", nubs)


def table(pic):
    """Clear glass and a dark line behind the small things on the display table."""
    top = np.nonzero((pic == c("limewash", 6)).sum(axis=1) > 40)[0][0]
    for x in range(13, 24):
        for y in range(top - 9, top):
            if pic[y, x] in (c("cream", 1), c("cream", 2)):
                pic[y, x] = c("cream", 0)
    for x in range(37, 54):                                # a shade on the cloth under each
        if pic[top - 1, x] == 0:
            pic[top, x] = c("limewash", 5)


edit("show-table", table)


def smile(pic):
    """A brow shade under the hat and a straw at the neck."""
    for x in range(11, 24):
        if pic[10, x] in (c("cream", 3), c("cream", 2)):
            pic[10, x] = c("cream", 1)
    over(pic, grid("t..T\n.Tt.", {"t": ("thatch", 5), "T": ("thatch", 7)}), 15, 20)


edit("eve-scarecrow", smile)


def chalk(pic):
    """The lit rim of the counter and a price card on it."""
    y = np.nonzero((pic == W[7]).sum(axis=1) > 30)[0][0]
    over(pic, grid("bCCCb\nbCkCb\nbbbbb", {"b": ("cream", 0), "C": ("cream", 4), "k": ("cream", 1)}), 51, y - 2)


edit("cider-stall show-counter lantern-stall*", chalk)
