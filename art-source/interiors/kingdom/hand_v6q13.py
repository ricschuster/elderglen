"""V6q13 (note 136, V6): fixes after review V6q12 on the two turned entry hall benches. Run once (the PNGs are the
source afterwards; `hand_v6q11.py` and the earlier seed and hand scripts stay FROZEN and are not rerun).

Refuses to run twice: it only runs while `bench-w.png` and `bench-b-e.png` still hash to the V6q11 result.
Edits the PNGs in place from explicit rects, strokes and pixel lists, no noise, existing palette indices only:
oak 70..75, outline 143, red 133..137. The east bench is edited in west form (flipped) and flipped back.
"""
import hashlib
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_v6n2 as n2  # noqa: E402

load, save = n2.load, n2.save
OL, O0, A, B, C, D, E = 143, 70, 71, 72, 73, 74, 75
R0, P2, P3, P4, P5 = 133, 134, 135, 136, 137


def rect(a, x0, y0, x1, y1, v):
    a[y0:y1 + 1, x0:x1 + 1] = v


def vs(a, lst):
    for x, y0, y1, v in lst:
        a[y0:y1 + 1, x] = v


def hs(a, lst):
    for x0, x1, y, v in lst:
        a[y, x0:x1 + 1] = v


def dots(a, lst):
    for x, y, v in lst:
        a[y, x] = v


def edit(a, pad):
    # 1. the proud north stubs go; the end cap (y 4..7) is the top edge
    rect(a, 0, 0, 27, 3, 0)
    # 2. the rail one step darker than the seat (seat C/D), lit cap kept, one seam; a deeper join shade
    rect(a, 2, 8, 2, 49, C)
    rect(a, 3, 8, 6, 49, B)
    rect(a, 7, 8, 7, 49, A)
    hs(a, [(2, 6, 8, D)])  # the lit top of the rail runs on from the cap
    vs(a, [(5, 10, 47, A)])  # the single long seam
    dots(a, [(3, 9, 225), (3, 48, 225)])  # the two gold nails stay
    rect(a, 8, 8, 8, 49, O0)  # join shade, deeper
    rect(a, 9, 8, 9, 49, A)
    # 5. seat seams: every second one, the seam at x 19 is gone (plank 3 widens)
    rect(a, 19, 8, 19, 49, C)
    # 6. the feet: both legs one px longer (faces to y 61, flare at 62..63)
    rect(a, 1, 55, 7, 63, 0)
    rect(a, 19, 55, 25, 63, 0)
    for lx in (2, 20):
        rect(a, lx, 55, lx + 4, 63, OL)
        vs(a, [(lx + 1, 55, 61, C), (lx + 2, 55, 61, B), (lx + 3, 55, 61, A)])
        rect(a, lx - 1, 62, lx + 5, 63, OL)
        hs(a, [(lx, lx + 4, 62, B)])
        dots(a, [(lx, 62, C), (lx + 4, 62, A), (lx + 1, 57, D), (lx + 2, 59, A), (lx + 3, 56, B), (lx + 1, 55, D)])
    # 4. cushions: brighter lit top row, darker red lower right, rounded corners filled with the seat
    if pad:
        for y0, y1 in ((9, 27), (30, 48)):
            hs(a, [(14, 17, y0, P5)])
            hs(a, [(14, 17, y1, R0)])
            vs(a, [(18, y0 + 2, y1 - 1, R0)])
            dots(a, [(13, y0, C), (13, y1, C), (18, y0, D), (18, y1, D),  # corners show the seat plank
                     (13, y0 + 1, P4), (14, y0 + 1, P4), (18, y0 + 1, P3), (17, y1 - 1, P2), (13, y1 - 1, P3)])
    return a


def main():
    seed = {"bench-w": None, "bench-b-e": None}
    want = {"bench-w": "534364f8c85151c22e89325afc4b5b17f74a1376a598e298a0ab242a7593cfb9",
            "bench-b-e": "b8c2b7efec45a9d5c121f88b8629004b37caa114d42c51d81e2f0af5cdb7c35c"}
    for n, h in want.items():
        if hashlib.sha256(open(os.path.join(HERE, n + ".png"), "rb").read()).hexdigest() != h:
            sys.exit("hand_v6q13.py: %s.png is no longer the V6q11 result; it ran already (the PNGs are the source)" % n)
    save("bench-w", edit(load("bench-w"), False))
    save("bench-b-e", edit(load("bench-b-e")[:, ::-1].copy(), True)[:, ::-1].copy())
    print("wrote bench-w, bench-b-e")


if __name__ == "__main__":
    main()
