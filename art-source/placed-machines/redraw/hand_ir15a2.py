"""IR15a2 hand pass (note 115): pixel fixes on the 25 placed machine PNGs after the shape pass
redraws, kept as the record. Each fix sets a named (ramp, step) at named (x, y) cells, or 0 for
transparent. It edits art-source/placed-machines/<name>.png in place, then pastes all 25 cells
into art/placed/placed-machines.png (index 0 transparent). Run once: the PNGs are the source
from here on (draw_machines.py is FROZEN).

    python3 art-source/placed-machines/redraw/hand_ir15a2.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import draw_machines as dm  # noqa: E402

px, I = dm.px, dm.I

FIXES = {
    "machine-oil-maker": [
        # the lever: a lit top edge so it reads as a solid beam, not an outline only
        (("siding", 5), [(13, 1), (11, 2), (12, 2), (8, 3), (9, 3), (10, 3), (6, 4), (7, 4), (8, 4),
                         (3, 5), (4, 5), (5, 5), (1, 6), (2, 6)]),
        (("siding", 3), [(13, 2), (11, 3), (12, 3), (9, 4), (6, 5), (7, 5), (8, 5), (3, 6), (4, 6)]),
        # a hole in the side face of the stone block
        (("stone", 1), [(12, 8), (13, 8)]),
        # the copper spout was all outline: give it a lit and a mid face
        (("amber", 3), [(7, 9)]), (("amber", 2), [(8, 9), (7, 10)]), (("amber", 1), [(8, 10)]),
    ],
    "machine-bee-house": [
        # the dark ridge seam split the roof in two: the shadow slope starts at the ridge instead
        (("fruit", 2), [(8, 3), (8, 4), (8, 5), (8, 6), (8, 7)]),
        # two legs, each a lit and a shadow pixel
        (("post", 2), [(4, 15), (10, 15)]), (("post", 1), [(5, 15), (11, 15)]),
    ],
    "machine-mayonnaise-machine": [
        # the crank's wooden handle was a solid dark block
        (("post", 3), [(14, 2)]), (("post", 2), [(13, 2)]), (("post", 1), [(13, 3), (14, 3)]),
    ],
    "machine-geode-crusher": [
        # a hole between the body and its side face
        (("silver", 1), [(12, 9)]),
        # calmer jaws: a lit upper plate, a zigzag bite, a lower plate; the pink stub goes
        (("silver", 4), [(x, 10) for x in range(4, 11)]),
        (("silver", 0), [(x, 11) for x in range(4, 11)] + [(x, 12) for x in range(4, 11)]),
        (("silver", 3), [(4, 11), (6, 11), (8, 11), (10, 11), (5, 12), (7, 12), (9, 12)]),
        (("silver", 3), [(x, 13) for x in range(4, 11)]),
    ],
    "shellfish-pot": [
        # a bright wicker pixel stranded on the shadowed bottom left edge
        (("thatch", 4), [(3, 13)]),
    ],
    "shellfish-pot-ready": [
        (("thatch", 4), [(3, 13)]),
    ],
}


def main():
    for name, fixes in FIXES.items():
        path = os.path.join(dm.OUT, name + ".png")
        a = np.array(px.read_indexed(path), np.uint8)
        for c, pts in fixes:
            v = 0 if c is None else I(*c)
            for x, y in pts:
                a[y, x] = v
        px.write_indexed(a, path)
    built = {n: np.array(px.read_indexed(os.path.join(dm.OUT, n + ".png")), np.uint8) for n in dm.DRAW}
    dm.paste(built)
    print("hand fixed", len(FIXES), "machines; pasted all", len(built), "into placed-machines.png")


if __name__ == "__main__":
    sys.exit("record only: since IR15b1 the 17 machines live in placed-machines-tall.png and "
             "placed-machines.png holds 8 cells; this script would break both")
    main()
