#!/usr/bin/env python3
"""coop-big-winter-strip: the F2dh carried fix on the big coop's winter picture (note 137).

The big coop's winter showed a strip of bare shingles 9 to 11 px wide down the main roof's
right eave beside the lean-to (x about 64 to 74, rows 31 to 53), read as an artifact. This is
the same fix F2dr made on the deluxe (`coop-deluxe-review-fix.py`, `winter_strip`): the snow
runs on to 2 to 4 px of the eave with a ragged edge per row from the hand list BARE, then a
few drips from the hand list DRIPS (the same pixels as on the deluxe, whose roof is the same).

Starts from coop-big-winter.png as F2h committed it (`F2H`, read with `git show`), so a rerun
gives the same result. Nothing else on the big coop changes.

Run from art-source/:  python3 objects/coop-big-winter-strip.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

F2H = "3412b1c1"  # the commit holding the F2h big coop pictures
I = px.INDEX_OF
SNOW, EDGE = I[("lawn", 4)], I[("lawn", 3)]

# bare shingle px left at the eave per row, rows 31 to 53 (F2dr's list)
BARE = [2, 2, 3, 3, 2, 3, 3, 4, 3, 2, 2, 3, 3, 3, 4, 3, 2, 2, 3, 3, 4, 3, 3]
# drips down the fall line past the ragged edge, hand placed (x, row)
DRIPS = [(71, 36), (72, 42), (72, 48), (71, 51)]


def rs(v):
    return px.RAMP_OF[v] if v else None


def winter_strip(w):
    for i, y in enumerate(range(31, 54)):
        xo = max(x for x in range(56, 77) if w[y, x] and not w[y, x + 1])   # the outline
        m0 = max(x for x in range(40, xo) if rs(w[y, x]) == "timber" and px.STEP_OF[w[y, x]] == 0)
        edge = xo - BARE[i] - 1
        for x in range(m0 + 3, edge + 1):
            if x == edge:
                w[y, x] = EDGE
            elif rs(w[y, x]) != "lawn":
                w[y, x] = SNOW
    for x, y in DRIPS:
        w[y, x] = EDGE


def main():
    raw = subprocess.run(["git", "show", f"{F2H}:art-source/objects/coop-big-winter.png"],
                         cwd=HERE, check=True, capture_output=True).stdout
    tmp = os.path.join(HERE, "..", "build", "coop-big-winter-f2h.png")
    with open(tmp, "wb") as fh:
        fh.write(raw)
    w = px.read_indexed(tmp)
    winter_strip(w)
    px.write_indexed(w, os.path.join(HERE, "coop-big-winter.png"))
    print("wrote objects/coop-big-winter.png")


if __name__ == "__main__":
    main()
