"""The hand shape pass over package A6a's pictures (note 147), judged crop by crop at 8x. It has
run; the PNGs are the source now, so it refuses to run again.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
from scenery_lib import c, grid, over, px  # noqa: E402

FROZEN = True
if FROZEN:
    raise SystemExit("frozen: the PNGs in art-source/scenery/ are the source")
W = {k: c("siding", k) for k in range(8)}


def edit(names, change):
    for name in names.split():
        for tail in ("", "-winter"):
            path = os.path.join(HERE, name + tail + ".png")
            if os.path.exists(path):
                pic = px.read_indexed(path).copy()
                change(pic)
                px.write_indexed(pic, path)


def one_rim(ramp):
    """An awning has one dark rim all round, not a new colour under each white stripe."""
    def change(pic):
        pic[pic == c("limewash", 0)] = c(ramp, 0)
    return change


edit("seed-stall", one_rim("fruit"))
edit("frost-counter prize-table", one_rim("azure"))


def last_slat(pic):
    """The front crate's lowest slat, which was left as a dark block."""
    pic[35, 23:32], pic[36, 23:32] = W[5], W[3]


edit("seedling-crates", last_slat)


def catch(pic):
    """One clear tail stands out of the pail."""
    pic[8:13, 21:31] = 0
    over(pic, grid("""
00....00
0440.440
.044340.
..0430..
..0340..""", {"0": ("silver", 0), "3": ("silver", 4), "4": ("silver", 5)}), 22, 8)


edit("ice-stool", catch)


def packet_tops(pic):
    """The packets on the banner have a top edge too."""
    for x in (33, 62):
        pic[26, x:x + 4] = c("cream", 1)


edit("fair-arch", packet_tops)


def calm(pic):
    """The carved wave: soft bands, no hatching."""
    low = pic[22:35]
    low[low == c("azure", 3)] = c("azure", 4)


edit("ice-carving", calm)


def strays(pic):
    """Single pixels that touch nothing go."""
    p = np.pad(pic > 0, 1)
    for y, x in zip(*np.nonzero(pic)):
        if p[y:y + 3, x:x + 3].sum() == 1:
            pic[y, x] = 0


edit("seed-stall swap-table swap-table-b seed-sacks seedling-crate seedling-crates seed-baskets flower-tub seedling-cart fair-board "
     "fair-arch bunting bunting-post frost-counter prize-table rope-rail rope-rail-end brazier brazier-lit-0 brazier-lit-1 "
     "brazier-lit-2 brazier-lit-3 sledge wood-sledge fish-scale snow-lantern snow-lantern-lit snowman-a snowman-b ice-carving "
     "ice-hole-a ice-hole-b ice-stool", strays)
