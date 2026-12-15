"""W1 (note 136, "W: Brimmer windows"): seed the two new Brimmer window pictures and the night
glass of all three. The approved `round-window-0.png` is the source of the frame; the others are
cut from it or drawn in palette indices on the same 16x32 cell and the same top wall row.

- `round-window-painted-0`: the round window with the ring painted the hatter's red (fruit ramp);
  the glass, the glazing bars and the oak sill stay as they are.
- `timber-window-0`: a square mullioned timber window, four panes, one tile wide so a run of
  them sits side by side; its sill is the round window's.
- `<name>-night`: only the glass changes, to a dark night blue (azure 0, azure 1 for the glints).

After the first write the PNGs are the source (the shape pass edits them); the script refuses to
overwrite them unless given `--force`.

    python3 art-source/furniture/brimmer/seed_windows.py [--force]
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402

I = px.INDEX_OF
RED = {I[("hair", 5)]: I[("fruit", 3)], I[("hair", 4)]: I[("fruit", 2)], I[("hair", 3)]: I[("fruit", 2)],
       I[("hair", 2)]: I[("fruit", 1)], I[("hair", 1)]: I[("fruit", 1)], I[("gold", 3)]: I[("fruit", 3)],
       I[("gold", 4)]: I[("fruit", 4)]}
BAR = I[("timber", 1)]  # the hatter's glazing bars are dark wood, not painted
NIGHT = {I[("azure", 3)]: I[("azure", 0)], I[("azure", 4)]: I[("azure", 1)]}
KEY = {"o": I[("timber", 0)], "A": I[("hair", 5)], "B": I[("hair", 4)], "C": I[("hair", 3)],
       "D": I[("hair", 2)], "g": I[("azure", 3)], "h": I[("azure", 4)], ".": 0}

TIMBER = [
    "................", "................", "................",
    "oooooooooooooooo",  # 3 head, outline
    "oAAAAAAAAAAAAADo",
    "oABBBBBBBBBBBCDo",
    "oABhhhhBChhhhCDo",  # 6 the panes, a light band under the head
    "oABhgggBCgggg" "CDo",
    "oABgggg" "BCgggg" "CDo",
    "oABgggg" "BCgggg" "CDo",
    "oABAAAAAAAAAACDo",  # 10 the rail, lit top
    "oABDDDDDDDDDDCDo",  # 11 and its shade
    "oABhhhhBChhhhCDo",
    "oABgggg" "BCgggg" "CDo",
    "oABgggg" "BCgggg" "CDo",
    "oABgggg" "BCgggg" "CDo",
    "oACCCCCCCCCCCCDo",  # 16 the sill's rest
]


def painted(a):
    out = a.copy()
    for y in range(17):
        for x in range(16):
            d = np.hypot(x - 7.5, y - 10.0)
            if out[y, x] in RED and d > 5.0:
                out[y, x] = RED[out[y, x]]
            elif out[y, x] in RED:
                out[y, x] = BAR
    return out


def timber(round_a):
    g = np.zeros((32, 16), np.uint8)
    for y, row in enumerate(TIMBER):
        assert len(row) == 16, (y, len(row))
        for x, c in enumerate(row):
            g[y, x] = KEY[c]
    g[17:21] = round_a[17:21]
    return g


def night(a):
    out = a.copy()
    for k, v in NIGHT.items():
        out[a == k] = v
    return out


def main():
    rnd = px.read_indexed(os.path.join(HERE, "round-window-0.png"))
    pics = {"round-window-painted-0": painted(rnd), "timber-window-0": timber(rnd)}
    pics.update({n + "-night": night(a) for n, a in list(pics.items()) + [("round-window-0", rnd)]})
    for n, a in pics.items():
        p = os.path.join(HERE, n + ".png")
        if os.path.exists(p) and "--force" not in sys.argv:
            print("exists, the PNG is the source:", n)
            continue
        px.write_indexed(a, p)
        print("wrote", n)


if __name__ == "__main__":
    main()
