#!/usr/bin/env python3
"""meadow-summer-seed: summer seed head grass in the meadows (note 120 ruling 9, package 11).

Writes stamps/tuft-a-summer.png to tuft-d-summer.png, siblings of the meadow tuft stamps
(export_glimpse.py `source()` picks them for the summer sheet only). Each is the spring
tuft pasted at the bottom of a taller canvas (the cell grows upward, the tuft's rows and
columns unchanged) with 2 to 4 one pixel stems rising 2 to 5 px above its topmost pixel
per column, slightly leaning, on the `meadow` ramp, and ending in seed heads: oat (2 by 3,
the head hanging on one side of the stem), foxtail (1 by 2 on the stem) and nodding ones
(the stem bends and the head hangs from its tip). Light step on the lit left, mid step
beside it, a darker step on the shaded right and under side.

Deterministic: a fixed seed per tuft. Rerun after changing the numbers below, then
`npm run art:export`.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

M = px.NAMES.index("meadow 0")
# The tufts use meadow 1 to 7 (the top two steps are their light); straw in home-summer.
LIGHT, MID, STEM, SHADE, DARK = M + 6, M + 5, M + 4, M + 3, M + 2

# per tuft: (seed, stem count, [(column, rise, kind, lean)]) is drawn from the rng below
TUFTS = {"a": 3101, "b": 3102, "c": 3103, "d": 3104}
KINDS = ["oat", "foxtail", "nod", "oat", "foxtail"]


def grow(name):
    src = px.read_indexed(os.path.join(HERE, f"tuft-{name}.png")).astype(int)
    h, w = src.shape
    rng = np.random.default_rng(TUFTS[name])
    n = 2 if w <= 4 else (3 if w <= 6 else 4)
    top = [next((y for y in range(h) if src[y, x]), h) for x in range(w)]
    cols = [x for x in range(w) if top[x] < h]
    rng.shuffle(cols)
    picked = []
    for x in cols:
        if all(abs(x - q) >= 2 for q in picked):
            picked.append(x)
        if len(picked) == n:
            break
    rises = [int(rng.integers(3, 6)) for _ in picked]
    rises[int(rng.integers(len(picked)))] = 5
    G = max(rises)
    out = np.zeros((h + G, w), int)
    out[G:, :] = src
    for x, r, k in zip(picked, rises, rng.choice(KINDS, len(picked))):
        y = G + top[x]  # the tuft's top pixel in this column
        lean = int(rng.choice([-1, 0, 1])) if r >= 4 else 0
        # stem from y - 1 up r rows, bending by `lean` for its upper rows
        px_ = x
        cells = []
        for i in range(1, r + 1):
            if i == 3 and lean and 0 <= x + lean < w:
                px_ = x + lean
            cells.append((y - i, px_))
        for (yy, xx) in cells:
            out[yy, xx] = STEM if out[yy, xx] == 0 else out[yy, xx]
        ty, tx = cells[-1]
        side = 1 if tx + 1 < w and (tx == 0 or rng.random() < 0.5) else -1
        if tx + side < 0 or tx + side >= w:
            side = 0
        if k == "foxtail" or side == 0:  # 1 by 2 on the stem, top two rows
            out[ty, tx] = LIGHT
            out[ty + 1, tx] = MID if r > 2 else SHADE
        elif k == "oat":  # 2 by 3: stem column and a side column, narrowing
            sx = tx + side
            lit, shd = (tx, sx) if side > 0 else (sx, tx)
            for dy in range(3):
                yy = ty + dy
                if yy >= y:
                    break
                if out[yy, lit] == 0 or dy < 2:
                    out[yy, lit] = LIGHT if dy < 2 else MID
                if (dy < 2) and out[yy, shd] == 0:
                    out[yy, shd] = SHADE if dy else MID
        else:  # nodding: the tip bends over and the head hangs from it
            sx = tx + side
            out[ty, tx] = STEM
            out[ty, sx] = MID
            out[ty + 1, sx] = LIGHT if side < 0 else MID
            out[ty + 2, sx] = SHADE
            if out[ty + 1, tx] == STEM:
                pass
    # trim empty rows above the highest drawn pixel
    rows = np.where(out.any(axis=1))[0]
    return out[rows[0]:], G - rows[0]


if __name__ == "__main__":
    for n in TUFTS:
        pic, _ = grow(n)
        px.write_indexed(pic.astype(np.uint8), os.path.join(HERE, f"tuft-{n}-summer.png"))
        print(n, pic.shape)
