#!/usr/bin/env python3
"""story-ring-seed: the beach ring on the farm (note 113, note 143 A1): six toadstools edged
with shells, on the grass, 46 by 40 (the stand-in's size), objects/story-fairyring.png.
The shape pass (story-ring-shape-pass.py) follows. Run from art-source/:
    python3 objects/story-ring-seed.py --force && python3 objects/story-ring-shape-pass.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

I = px.INDEX_OF
INK = {"k": I[("fruit", 0)], "r": I[("fruit", 1)], "R": I[("fruit", 3)], "P": I[("fruit", 4)],
       "o": I[("cream", 0)], "c": I[("cream", 2)], "C": I[("cream", 3)], "W": I[("cream", 4)],
       "s": I[("stone", 0)], "g": I[("lawn", 1)], "G": I[("lawn", 2)], "p": I[("blossom", 1)]}
W, H = 46, 40
BIG = ["..kkkkk..", ".kRPWRRk.", "kRPRRRWRk", "kRWRRRRrk", "krrrrrrrk", ".kooCcok.", "...oCco..",
       "...oCco..", "...oooo.."]
SMALL = ["..kkk..", ".kPWRk.", "kRRRWrk", "krrrrrk", ".ooCoo.", "..oCo..", "..ooo.."]
SHELL = [".oooo.", "oWCWCo", "oCcCco", ".occo.", "..oo.."]
PINK = [".oooo.", "oWpWpo", "opcpco", ".occo.", "..oo.."]
# Where they stand round the ring, back first so the near ones are over the far ones.
TOADSTOOLS = [(BIG, 18, 0), (SMALL, 5, 7), (BIG, 34, 8), (SMALL, 0, 23), (BIG, 33, 24), (BIG, 13, 29),
              (SMALL, 26, 32)]
SHELLS = [(SHELL, 10, 3), (PINK, 29, 3), (PINK, 2, 17), (SHELL, 39, 18), (SHELL, 5, 31), (PINK, 39, 33),
          (SHELL, 20, 35)]


def put(a, rows, x, y):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != "." and y + dy < H and x + dx < W:
                a[y + dy, x + dx] = INK[ch]


if __name__ == "__main__":
    if "--force" not in sys.argv:
        sys.exit("story-fairyring.png is the source after the shape pass; --force to reseed")
    a = np.zeros((H, W), np.uint8)
    for rows, x, y in SHELLS + TOADSTOOLS:
        put(a, rows, x, y)
    px.write_indexed(a, os.path.join(HERE, "story-fairyring.png"))
    print("wrote story-fairyring.png")
