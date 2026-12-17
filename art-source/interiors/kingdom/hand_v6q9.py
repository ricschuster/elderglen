"""V6q9 (note 136, V6): the shape pass and the hand draw round on the two turned entry hall benches. Run once
(the PNGs are the source afterwards; `seed_bench_turned.py` stays FROZEN and is not touched or rerun).

Refuses to run twice: it only runs while `bench-w.png` and `bench-b-e.png` still hash to the V6q8 seed, and exits
otherwise. Every shape is written out below as rectangles and stroke lists `(x, y0, y1, colour)` / `(x0, x1, y, colour)`
and single pixels `(x, y, colour)`; no noise, no loops that make texture. Draws the WEST bench (back rail on the west
wall, seat facing east); the east bench is its mirror with the red pad on the rail face (as `bench-b.png`).
Layout (x): outline 1, rail 2..8 (top edge 2..3, face 4..8), rail shadow 9, seat 10..20, lip 21..24, outline 25.
Layout (y): north cap 0..1 (the north end stays partly hidden), seat to 49, seat edge 50..54, apron 55..58, legs 55..62.
Palette is that of `bench.png` and `bench-b.png`: oak 71..75, outline 143, pad 134..136, gold 225.
"""
import hashlib
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_v6n2 as n2  # noqa: E402

load, save = n2.load, n2.save
OL, A, B, C, D, E = 143, 71, 72, 73, 74, 75
P2, P3, P4, GOLD = 134, 135, 136, 225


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


def west(pad):
    a = np.zeros((64, 28), np.uint8)
    # ---- the top: outline block, north cap, rail, rail shadow, seat, lip -------------------------------------------
    rect(a, 1, 0, 25, 50, OL)
    rect(a, 2, 1, 24, 1, D)  # north end: only a thin lit cap shows
    rect(a, 2, 1, 3, 1, E)
    rect(a, 21, 1, 24, 1, E)
    rect(a, 2, 2, 2, 49, E)  # rail top edge, lit
    rect(a, 3, 2, 3, 49, D)  # rail top, one step down
    rect(a, 4, 2, 8, 49, C)  # rail face, facing the seat
    rect(a, 9, 2, 9, 49, B)  # the rail's shade on the seat
    rect(a, 10, 2, 20, 49, D)  # seat top
    rect(a, 21, 2, 21, 49, E)  # seat edge facing the runner: lit lip
    rect(a, 22, 2, 22, 49, C)
    rect(a, 23, 2, 23, 49, B)
    rect(a, 24, 2, 24, 49, A)  # the shadow under the lip
    # ---- rail face panels (three, y 3..16, 19..32, 35..48), joints and posts between ---------------------------------
    for y0, y1 in ((3, 16), (19, 32), (35, 48)):
        rect(a, 4, y0, 8, y1, B)  # frame
        rect(a, 5, y0 + 1, 7, y1 - 1, C)  # inset field
        hs(a, [(5, 7, y0 + 1, D)])  # light on the inset's top edge
        vs(a, [(5, y0 + 1, y1 - 3, D)])
        hs(a, [(4, 8, y1, A)])  # the frame's lower shade
        vs(a, [(8, y0 + 1, y1 - 1, A)])
        dots(a, [(4, y0, C), (8, y0, C), (8, y1, OL), (4, y1, B)])  # rounded corners
    for y in (1, 17, 18, 33, 34, 49):
        hs(a, [(4, 8, y, B)])
    hs(a, [(4, 8, 18, A), (4, 8, 34, A)])
    # ---- the pad (east bench only): a cushion on each panel, rounded, lit top left, with a button and weave --------
    if pad:
        for y0, y1 in ((3, 16), (19, 32), (35, 48)):
            rect(a, 4, y0, 8, y1, P3)
            rect(a, 5, y0 + 1, 7, y1 - 1, P2)
            dots(a, [(4, y0, B), (8, y0, B), (4, y1, B), (8, y1, B)])  # rounded corners show the oak behind
            hs(a, [(5, 6, y0 + 1, P4)])
            vs(a, [(5, y0 + 2, y0 + 5, P4)])  # highlight, top left
            vs(a, [(7, y1 - 4, y1 - 2, P3)])  # shade, bottom right
            mid = (y0 + y1) // 2
            dots(a, [(6, mid, P4), (6, mid + 1, P3), (5, mid + 1, P3), (7, mid, P3)])  # tufted button and its pucker
        # weave hints, one by one
        dots(a, [(6, 6, P3), (7, 8, P3), (5, 13, P3), (7, 14, P3), (6, 22, P3), (5, 25, P3), (7, 29, P3), (6, 30, P3),
                 (6, 38, P3), (7, 40, P3), (5, 45, P3), (7, 46, P3), (5, 10, P3), (6, 27, P3)])
    # ---- rail grain, nicks and nail heads ----------------------------------------------------------------------------
    dots(a, [(2, 6, D), (2, 7, D), (2, 14, D), (2, 21, D), (2, 22, D), (2, 29, D), (2, 37, D), (2, 44, D), (2, 45, D),
             (3, 4, C), (3, 5, C), (3, 11, C), (3, 12, C), (3, 24, C), (3, 25, C), (3, 26, C), (3, 40, C), (3, 41, C),
             (3, 9, E), (3, 20, E), (3, 31, E), (3, 38, E), (3, 46, E),
             (3, 3, GOLD), (3, 47, GOLD), (3, 17, A), (3, 33, A), (2, 18, B), (2, 34, B)])
    # ---- seat: rail shade breaks, broken plank seams, plank end joints with nails, grain, knots, wear --------------
    vs(a, [(9, 20, 22, C), (9, 38, 40, C), (9, 8, 9, C), (10, 4, 7, C), (10, 27, 31, C), (10, 41, 44, C)])
    vs(a, [(13, 2, 12, B), (13, 15, 27, B), (13, 30, 41, B), (13, 44, 49, B),
           (17, 2, 6, B), (17, 9, 20, B), (17, 23, 35, B), (17, 38, 47, B)])
    vs(a, [(14, 3, 12, C), (14, 31, 40, C), (18, 10, 19, C), (18, 24, 34, C)])  # lit-side companion, broken
    hs(a, [(10, 12, 21, B), (10, 12, 39, B), (14, 16, 11, B), (14, 16, 31, B), (14, 16, 45, B),
           (18, 20, 7, B), (18, 20, 17, B), (18, 20, 36, B), (18, 20, 28, A)])
    dots(a, [(10, 21, A), (12, 21, A), (10, 39, A), (12, 39, A), (14, 11, A), (16, 11, A), (14, 31, A), (16, 31, A),
             (14, 45, A), (16, 45, A), (18, 7, A), (20, 7, A), (18, 17, A), (20, 17, A), (18, 36, A), (20, 36, A)])
    # grain (darker, broken)
    dots(a, [(11, 4, C), (11, 5, C), (12, 13, C), (11, 14, C), (10, 24, C), (11, 25, C), (12, 33, C), (11, 34, C),
             (10, 43, C), (11, 44, C), (12, 47, C), (15, 5, C), (15, 6, C), (16, 17, C), (15, 18, C), (16, 26, C),
             (15, 27, C), (15, 36, C), (16, 37, C), (16, 41, C), (19, 3, C), (19, 4, C), (20, 12, C), (19, 13, C),
             (20, 22, C), (19, 23, C), (19, 31, C), (20, 32, C), (19, 46, C), (20, 47, C), (12, 8, C), (16, 22, C)])
    # grain (lighter flecks)
    dots(a, [(11, 9, E), (11, 10, E), (12, 17, E), (10, 18, E), (11, 28, E), (12, 36, E), (11, 46, E), (15, 3, E),
             (14, 15, E), (15, 21, E), (16, 34, E), (15, 40, E), (14, 48, E), (19, 9, E), (18, 15, E), (19, 20, E),
             (19, 41, E), (20, 44, E), (19, 48, E), (20, 27, E)])
    # knots: dark core, ring
    dots(a, [(11, 30, A), (11, 29, C), (12, 30, B), (11, 31, C), (15, 7, A), (15, 8, B), (16, 7, C),
             (19, 43, A), (19, 42, C), (20, 43, B), (19, 44, C)])
    # seat wear where people sit: worn, lighter patches, y 22..39
    dots(a, [(12, 24, E), (13, 24, E), (14, 25, E), (15, 24, E), (16, 25, E), (13, 26, E), (14, 26, E), (15, 27, E),
             (12, 28, E), (14, 28, E), (15, 29, E), (16, 29, E), (13, 30, E), (14, 31, E), (15, 32, E), (16, 31, E),
             (14, 33, E), (15, 34, E), (12, 35, E), (13, 36, E), (14, 37, E), (15, 38, E), (16, 35, E),
             (18, 25, E), (19, 26, E), (18, 29, E), (19, 33, E), (18, 38, E)])
    # lip: lit edge nicks, slat nails and cracks on the face
    dots(a, [(21, 6, D), (21, 13, D), (21, 22, D), (21, 31, D), (21, 40, D), (21, 46, D),
             (22, 9, D), (22, 10, D), (22, 24, D), (22, 36, D), (22, 37, D), (22, 44, D),
             (23, 5, A), (23, 17, A), (23, 28, A), (23, 41, A), (22, 5, A), (22, 28, A), (22, 41, A), (22, 17, A),
             (23, 14, C), (23, 15, C), (23, 33, C), (23, 47, C)])
    # ---- the south end: seat edge overhang, apron, two legs ---------------------------------------------------------
    rect(a, 1, 50, 25, 54, OL)
    hs(a, [(2, 24, 51, E), (2, 24, 52, C), (2, 24, 53, B)])
    dots(a, [(5, 51, D), (6, 51, D), (13, 51, D), (14, 51, D), (20, 51, D), (9, 52, B), (10, 52, B), (17, 52, B),
             (21, 52, D), (3, 52, D), (12, 53, A), (13, 53, A), (19, 53, A)])
    dots(a, [(8, 52, A), (16, 52, GOLD)])  # a nail head in the end grain, and a knot
    rect(a, 7, 55, 19, 58, OL)  # the apron between the legs
    hs(a, [(8, 18, 55, C), (8, 18, 56, B), (8, 18, 57, A)])
    dots(a, [(10, 55, D), (11, 55, D), (15, 55, D), (9, 56, A), (14, 56, A), (16, 56, A), (12, 57, B), (17, 57, B)])
    for lx in (2, 20):  # the legs, outline, lit side, face, shade
        rect(a, lx, 55, lx + 4, 62, OL)
        vs(a, [(lx + 1, 55, 60, C), (lx + 2, 55, 60, B), (lx + 3, 55, 60, A)])
        rect(a, lx - 1, 61, lx + 5, 62, OL)  # foot flare
        hs(a, [(lx, lx + 4, 61, B)])
        dots(a, [(lx, 61, C), (lx + 4, 61, A), (lx + 1, 57, D), (lx + 2, 59, A), (lx + 3, 56, B)])
    hs(a, [(3, 3, 55, D), (21, 21, 55, D)])
    # corners of the outline block, rounded
    dots(a, [(1, 0, 0), (25, 0, 0), (1, 50, OL)])
    a[0, 2:25] = OL
    return a


def main():
    seed = {"bench-w": "6fb0b7f028d72bc7da0ecb046ef21d89dc04fbcc01f7da0e3de2941de981f83c",
            "bench-b-e": "bfc6e2895ba61c9063ef4e211dd4d9c08e8b2831b9f9ba64df04c7956743167f"}
    for n, h in seed.items():
        if hashlib.sha256(open(os.path.join(HERE, n + ".png"), "rb").read()).hexdigest() != h:
            sys.exit("hand_v6q9.py: %s.png is no longer the V6q8 seed; it ran already (the PNGs are the source)" % n)
    out = {"bench-w": west(False), "bench-b-e": west(True)[:, ::-1].copy()}
    for n, a in out.items():
        save(n, a)
        print("wrote", n)


if __name__ == "__main__":
    main()
