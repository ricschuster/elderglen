#!/usr/bin/env python3
"""litter-seed: fall leaf litter stamps (note 120 ruling 9, package 12).

Writes stamps/litter-a.png to litter-f.png: a few fallen leaves each, single leaves of 1 to
2 px and small drifts of 3 to 4 px, on the `leaf` ramp (russet and brown in home-fall),
with a dark step under each leaf for its shadow; litter-e and litter-f hold birch leaves on
the light `leaf` and `emerald` steps (dull gold in home-fall). Exported for fall only, into
art/ground/ground-litter-fall (export_glimpse.py `litter`).

Drawn by hand as letter grids below. Rerun after changing them, then `npm run art:export`.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

L = px.NAMES.index("leaf 0")
E = px.NAMES.index("emerald 0")
# a lit russet, b russet, c brown, s the shadow step; g gold, h pale gold, o old gold
INK = {".": 0, "a": L + 4, "b": L + 3, "c": L + 2, "s": L + 1,
       "g": E, "h": E + 1, "o": L + 5}

STAMPS = {
    "a": ["ab.....",
          ".s...b.",
          "....cbs",
          ".....s."],
    "b": [".......a.",
          ".ab....s.",
          "abbc.....",
          ".sssc..ba",
          ".....s..s"],
    "c": ["b...",
          "sab.",
          ".ss."],
    "d": [".c.....b",
          ".s..ab.s",
          "...bcs..",
          "....s..."],
    "e": ["h.....",
          "gs..g.",
          ".s.hos",
          "....s."],
    "f": ["...h....",
          ".b.go..c",
          ".s..o.as",
          ".....s.."],
}


def main():
    for name, rows in STAMPS.items():
        w = max(len(r) for r in rows)
        pic = np.array([[INK[ch] for ch in r.ljust(w, ".")] for r in rows], np.uint8)
        px.write_indexed(pic, os.path.join(HERE, f"litter-{name}.png"))
        print(f"wrote stamps/litter-{name}.png {w}x{len(rows)}")


if __name__ == "__main__":
    main()
