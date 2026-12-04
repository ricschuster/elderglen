#!/usr/bin/env python3
"""tuft-winter-seed: winter siblings of the meadow tufts (note 120 ruling 6, package 34).

Writes stamps/tuft-a..d-winter.png, same size as tuft-a..d.png: the same blade shape redrawn as
dark teal blades (needle ramp, a darker base) with a frosted lilac tip (lawn 0 and 1) on the
upper third, so the small meadow tufts match the tall grass. Deterministic, no seeds.
Rerun, then `npm run art:export`.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

N = lambda s: px.INDEX_OF[("needle", s)]
S = lambda s: px.INDEX_OF[("lawn", s)]

for n in "abcd":
    src = px.read_indexed(os.path.join(HERE, f"tuft-{n}.png"))
    out = np.zeros_like(src)
    h, w = src.shape
    for x in range(w):
        rows = [y for y in range(h) if src[y, x]]
        if not rows:
            continue
        top, bot = min(rows), max(rows)
        for y in rows:
            f = (bot - y) / max(1, bot - top)  # 0 at the foot, 1 at the tip
            if y == bot:
                out[y, x] = N(1)
            elif f < 0.4:
                out[y, x] = N(2 if (x + y) % 2 else 3)
            elif f < 0.67:
                out[y, x] = N(4 if (x + y) % 2 else 3)
            else:
                out[y, x] = S(1) if (x + y) % 3 else S(0)
    px.write_indexed(out, os.path.join(HERE, f"tuft-{n}-winter.png"))
print("wrote tuft-a..d-winter")
