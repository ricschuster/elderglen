# Ripe leaf crop seed (note 119 step 11.4): objects/crop-3-ripe.png, the leaf set's ripe
# stage. It is crop-3.png with a few round fruits hung among the blades, drawn on the
# `root` ramp, which the game reads as the tint ramp: each crop's ripe colour replaces
# the root ramp step by step (src/core/croplook.ts), so the leaves and their outline keep
# the crop ramp. Each fruit is a 2 by 2 body (a step 5 glint, steps 4 and 3, a step 2
# shade) with a step 0 rim on its lower and right sides. Run once
# (python3 art-source/objects/legacy/crop-ripe-seed.py); the PNG is the source from then
# on and is not rewritten from here.
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(OBJ, "..", "tools"))
import px  # noqa: E402

FRUITS = [(4, 8), (11, 9), (7, 11), (3, 12), (11, 13)]
BODY = {(0, 0): 5, (1, 0): 4, (0, 1): 3, (1, 1): 2}
RIM = [(2, 0), (2, 1), (0, 2), (1, 2)]


def main():
    idx = px.read_indexed(os.path.join(OBJ, "crop-3.png")).copy()
    step = {s: px.INDEX_OF[("root", s)] for s in range(6)}
    for fx, fy in FRUITS:
        for (dx, dy), s in BODY.items():
            idx[fy + dy, fx + dx] = step[s]
        for dx, dy in RIM:
            x, y = fx + dx, fy + dy
            if px.RAMP_OF[idx[y, x]] != "root":
                idx[y, x] = step[0]
    px.write_indexed(idx, os.path.join(OBJ, "crop-3-ripe.png"))


if __name__ == "__main__":
    main()
