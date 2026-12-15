"""W4 (note 136, "W: Brimmer windows", ruling 4): seed the Brimmer table lamp, a small oil lamp that stands on a
desk or shelf in the small bedrooms. Same brass ramp as `brimmer-wall-lamp-0`, same lit glow treatment (the chimney
glass goes to the `wall` ramp with a `bloom` flame, a spark of light above the shade). 10 px wide and 15 px tall in a
16x16 cell, its foot on the bottom row.

After the first write the PNGs are the source (the shape pass edits them); the script refuses to overwrite them
unless given `--force`.

    python3 art-source/furniture/brimmer/seed_table_lamp.py [--force]
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402

I = px.INDEX_OF
KEY = {"o": I[("timber", 0)], "A": I[("gold", 4)], "B": I[("gold", 3)], "C": I[("gold", 2)], "D": I[("gold", 1)],
       "E": I[("gold", 0)], "c": I[("cream", 4)], "d": I[("cream", 2)], "e": I[("cream", 1)], ".": 0}
LIT = {KEY["c"]: I[("wall", 5)], KEY["d"]: I[("wall", 4)], KEY["e"]: I[("wall", 3)]}

ROWS = [
    "......oooo......",
    ".....oAABBo.....",  # the little shade
    "....oAABBCCo....",
    "...oAABBCCCDo...",
    "...oooooooooo...",  # the shade rim
    ".....occdeo.....",  # the chimney
    ".....occdeo.....",
    "....occcdeeo....",
    "....occcdeeo....",
    "....oABBCCDo....",  # the collar
    "...oABBBCCCDo...",  # the oil font
    "....oBCCCDDo....",
    "......oBDo......",  # the stem
    "....oABCCDDo....",  # the foot
    "....oooooooo....",
]


def build(lit):
    rows = ["................"] + ROWS  # one blank row on top: the lit spark sits in it
    a = np.zeros((16, 16), dtype=np.uint8)
    for y, r in enumerate(rows):
        assert len(r) == 16, (y, r)
        for x, c in enumerate(r):
            a[y, x] = KEY[c]
    if lit:
        for y in range(6, 10):  # the chimney rows (the glass goes warm)
            for x in range(16):
                a[y, x] = LIT.get(int(a[y, x]), a[y, x])
        a[8:10, 7:9] = I[("bloom", 2)]  # the flame
        a[1, 7] = a[1, 8] = I[("wall", 5)]
    return a


def main():
    for lit, name in ((False, "brimmer-table-lamp-0"), (True, "brimmer-table-lamp-0-lit")):
        p = os.path.join(HERE, name + ".png")
        if os.path.exists(p) and "--force" not in sys.argv:
            print("exists, the PNG is the source:", name)
            continue
        px.write_indexed(build(lit), p)
        print("wrote", name)


if __name__ == "__main__":
    main()
