"""V6q8 (note 136): the two entry hall benches turned 90 degrees, to stand against the side walls.

    python3 art-source/interiors/kingdom/seed_bench_turned.py          # first seed; refuses once PNGs exist
    python3 art-source/interiors/kingdom/seed_bench_turned.py --force  # reseed (loses hand work)

`bench-w.png` (28x64): the plain oak bench, back rail on the WEST side, seat facing east.
`bench-b-e.png` (28x64): the red pad bench, back rail on the EAST side, seat facing west.
Same palette, oak tones and red pad as `bench.png` and `bench-b.png` (left untouched). Texture is
explicit hand placed marks (lists below), no loops or noise: a shape pass follows.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("kseed", os.path.join(HERE, "seed.py"))
ks = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ks)
px = ks.px

OL, A, B, C, D, E = 143, 71, 72, 73, 74, 75  # outline, oak dark to light
P2, P3, P4 = 134, 135, 136  # pad: fill, border, light
GOLD = 225
W, H = 28, 64


def rect(a, x0, y0, x1, y1, v):
    a[y0:y1 + 1, x0:x1 + 1] = v


def draw(pad):
    """West version (back rail left, seat facing east). The pad version swaps the rail face for the pad."""
    a = np.zeros((H, W), np.uint8)
    # outline block: rail + seat + apron, y 0..50
    rect(a, 1, 0, 25, 50, OL)
    # back rail x2..6: top edge light (x2), face x3..5, shade x6; joints at y 17..18 and 33..34
    rect(a, 2, 1, 2, 49, E)
    rect(a, 3, 1, 3, 49, D)
    rect(a, 4, 1, 4, 49, C)
    rect(a, 5, 1, 5, 49, B)
    rect(a, 6, 1, 6, 49, A)
    for y in (17, 18, 33, 34):  # panel joints
        rect(a, 3, y, 6, y, B)
    # seat x8..20: planks run along the bench, joints at x12 and x17
    rect(a, 8, 1, 11, 49, E)
    rect(a, 12, 1, 12, 49, B)
    rect(a, 13, 1, 16, 49, D)
    rect(a, 17, 1, 17, 49, B)
    rect(a, 18, 1, 20, 49, C)
    rect(a, 7, 1, 7, 49, A)  # the gap under the rail
    # front apron x22..24: lit edge, face, shade; slat lines every 9 rows
    rect(a, 22, 1, 22, 49, C)
    rect(a, 23, 1, 23, 49, B)
    rect(a, 24, 1, 24, 49, A)
    for y in (9, 18, 27, 36, 45):
        rect(a, 23, y, 24, y, C)
    # south end face y51..55 and legs y56..62
    rect(a, 1, 50, 25, 55, OL)
    rect(a, 2, 51, 24, 54, B)
    rect(a, 2, 51, 24, 51, C)
    rect(a, 2, 54, 24, 54, A)
    rect(a, 2, 56, 5, 62, OL)
    rect(a, 21, 56, 24, 62, OL)
    rect(a, 3, 56, 4, 61, B)
    rect(a, 22, 56, 23, 61, B)
    rect(a, 3, 56, 3, 61, C)
    rect(a, 22, 56, 22, 61, C)
    # hand placed marks: grain streaks (light), grain cracks (dark), knots, seat wear
    light = [(9, 4), (9, 5), (10, 12), (10, 13), (9, 22), (10, 23), (11, 31), (9, 40), (10, 41), (10, 46),
             (14, 8), (14, 9), (15, 16), (14, 26), (15, 27), (16, 35), (14, 44), (15, 45),
             (19, 6), (19, 7), (18, 19), (19, 20), (19, 30), (20, 38), (19, 47),
             (4, 6), (4, 12), (4, 24), (4, 28), (4, 40), (4, 44), (23, 14), (23, 33)]
    dark = [(9, 9), (10, 10), (11, 17), (9, 28), (10, 36), (11, 43), (13, 3), (14, 13), (16, 21), (13, 31),
            (15, 40), (16, 48), (18, 12), (19, 25), (20, 33), (19, 42), (3, 10), (3, 26), (3, 42),
            (5, 8), (5, 21), (5, 38), (23, 5), (23, 22), (23, 40)]
    for x, y in light:
        a[y, x] = min(int(a[y, x]) + 1, E) if A <= a[y, x] < E else a[y, x]
    for x, y in dark:
        a[y, x] = max(int(a[y, x]) - 1, A) if A < a[y, x] <= E else a[y, x]
    # knots: a dark core with a lighter ring
    for kx, ky in ((15, 14), (10, 33), (19, 43)):
        a[ky, kx] = A
        a[ky - 1, kx] = D if a[ky - 1, kx] != A else a[ky - 1, kx]
        a[ky + 1, kx] = B
    # seat wear: lighter worn patches mid seat
    for x, y in ((10, 24), (11, 25), (10, 26), (14, 25), (15, 24), (14, 26), (13, 25)):
        a[y, x] = E
    # gold nail heads on the rail top (as bench.png) and at the south foot of the rail
    a[3, 3] = GOLD
    a[47, 3] = GOLD
    if pad:  # the red pad on the rail face (as bench-b.png): light edge x3, fill x4..5, border x6
        for y0, y1 in ((2, 16), (19, 32), (35, 48)):
            rect(a, 3, y0, 3, y1, P4)
            rect(a, 4, y0, 5, y1, P2)
            rect(a, 6, y0, 6, y1, P3)
            rect(a, 3, y0, 6, y0, P3) if y0 > 2 else None
            rect(a, 3, y1, 6, y1, P3)
        rect(a, 3, 17, 6, 18, P3)
        rect(a, 3, 33, 6, 34, P3)
        for x, y in ((4, 9), (5, 24), (4, 41)):  # tuft buttons, one per panel
            a[y, x] = P4
        for x, y in ((5, 6), (4, 12), (5, 13), (4, 21), (5, 28), (4, 29), (5, 37), (4, 45), (5, 46)):  # weave marks
            a[y, x] = P3
        a[3, 3] = GOLD
        a[47, 3] = GOLD
    return a


def main():
    out = {"bench-w": draw(False), "bench-b-e": draw(True)[:, ::-1].copy()}
    there = [n for n in out if os.path.exists(os.path.join(HERE, n + ".png"))]
    if there and "--force" not in sys.argv:
        sys.exit("seed_bench_turned.py: %d PNGs already exist and are the source now (use --force)" % len(there))
    for n, a in out.items():
        px.write_indexed(a, os.path.join(HERE, n + ".png"))
        print("wrote", n)


if __name__ == "__main__":
    main()
