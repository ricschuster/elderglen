"""Seed for the seed packet of the Seedswap hunt (note 147 W1): folded paper with a sprout and a
painted seed, eight frames that rise and settle by 2 px while a glint runs over it.
`python3 scenery-packet-seed.py <folder>` writes a trial; the PNGs are the source."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from scenery_lib import grid, new, over, px  # noqa: E402

G = {"k": ("siding", 0), "b": ("cream", 1), "c": ("cream", 3), "C": ("cream", 4), "f": ("cream", 2),
     "g": ("crop", 3), "G": ("crop", 5), "s": ("amber", 2), "r": ("cloth", 3), "R": ("cloth", 4)}
PACKET = grid("""
.kkkkkkkk.
kRRRRRRRrk
kfffffffbk
kCCCCCCCck
kCGCCCGCck
kCGGCGGCck
kCCGGGCCck
kCCCgCCcck
kCCCgCCcck
kCCsssCcck
kcccccccbk
.kkkkkkkk.""", G)
W, H = 14, 18
RISE = (0, 0, 1, 2, 2, 2, 1, 0)
# The glint, by frame: its middle on the packet and its arm's length.
GLINT = {2: (2, 2, 0), 3: (3, 3, 1), 4: (5, 4, 2), 5: (7, 5, 1), 6: (8, 6, 0)}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else HERE
    light = px.INDEX_OF[("cream", 4)]
    white = px.INDEX_OF[("limewash", 6)]
    for f in range(8):
        pic = new(W, H)
        top = H - 12 - RISE[f]
        over(pic, PACKET, 2, top)
        if f in GLINT:
            x, y, arm = GLINT[f]
            for d in range(-arm, arm + 1):
                pic[top + y, 2 + x + d] = white if abs(d) < 2 else light
                pic[top + y + d, 2 + x] = white if abs(d) < 2 else light
        px.write_indexed(pic, os.path.join(out, f"seed-packet-{f}.png"))
