"""V6q11 (note 136, V6): the fix round on the two turned entry hall benches after review V6q10. Run once (the PNGs
are the source afterwards; `seed_bench_turned.py` and `hand_v6q9.py` stay FROZEN and are not rerun).

Refuses to run twice: it only runs while `bench-w.png` and `bench-b-e.png` still hash to the V6q9 result, and exits
otherwise. The west bench is cleared and redrawn from explicit rectangles, stroke lists `(x, y0, y1, colour)` /
`(x0, x1, y, colour)` and single pixels `(x, y, colour)`; no noise, no loops that make texture. The east bench is its
mirror with two long red cushions on the seat. Only existing indices: oak 71..75, outline 143, pad 134..136, gold 225.
Layout (x): outline 1, rail 2..7 (one plain plank), join shade 8..9, seat 10..22 (planks 10..13, 15..18, 20..22,
seams 14 and 19), lip 23..24, outline 25 (lighter on the runner side).
Layout (y): north stubs 0..3, north end edge 4..7, seat 8..49, south end edge 50..53, apron 55..56, legs 55..62.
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
    # ---- north stubs: two 3 px legs peeking above the end edge ------------------------------------------------------
    for lx in (3, 21):
        rect(a, lx - 1, 0, lx + 3, 3, OL)
        vs(a, [(lx, 1, 3, C), (lx + 1, 1, 3, B), (lx + 2, 1, 3, A)])
        dots(a, [(lx, 1, D)])
    # ---- north end edge: outline, lit top, face, shade ------------------------------------------------------------------
    rect(a, 1, 4, 25, 7, OL)
    hs(a, [(2, 24, 5, E), (2, 24, 6, C), (2, 24, 7, B)])
    dots(a, [(1, 4, 0), (25, 4, 0), (7, 5, D), (8, 5, D), (15, 6, D), (16, 6, D), (20, 6, B)])
    # ---- the body: left outline (wall side, dark), right outline (runner side, lighter) ------------------------------
    rect(a, 1, 8, 1, 49, OL)
    rect(a, 25, 8, 25, 49, A)
    # ---- the rail: one plain plank with a lit top edge, a face and a lower shade --------------------------------------
    rect(a, 2, 8, 2, 49, E)
    rect(a, 3, 8, 3, 49, D)
    rect(a, 4, 8, 6, 49, C)
    rect(a, 7, 8, 7, 49, B)
    dots(a, [(2, 14, D), (2, 21, D), (2, 22, D), (2, 31, D), (2, 40, D), (2, 41, D), (2, 46, D),
             (3, 18, E), (3, 27, E), (3, 36, E), (3, 44, E),
             (4, 12, D), (4, 13, D), (5, 19, B), (5, 20, B), (6, 26, B), (6, 27, B), (5, 33, D), (4, 38, D), (4, 39, D),
             (6, 45, B), (5, 10, B), (5, 30, B), (5, 31, B), (3, 9, GOLD), (3, 48, GOLD)])
    # ---- the join shade where the seat sits lower than the rail (2 px, not the darkest) ---------------------------------
    rect(a, 8, 8, 8, 49, A)
    rect(a, 9, 8, 9, 49, B)
    # ---- the seat: three planks, two long seams, alternating tone, a lit lip ------------------------------------------
    rect(a, 10, 8, 13, 49, C)  # plank 1
    rect(a, 14, 8, 14, 49, B)  # seam
    rect(a, 15, 8, 18, 49, D)  # plank 2, a half-step lighter
    rect(a, 19, 8, 19, 49, B)  # seam
    rect(a, 20, 8, 22, 49, C)  # plank 3
    rect(a, 23, 8, 23, 49, E)  # the lip: lightest band, lit edge
    rect(a, 24, 8, 24, 49, D)
    dots(a, [(24, 14, C), (24, 15, C), (24, 31, C), (24, 32, C), (24, 43, C), (24, 44, C)])  # the lip face, three nicks
    # two knots and one wear patch (a lighter step on plank 1, worn where people sit)
    dots(a, [(11, 19, A), (12, 19, B), (11, 20, B), (12, 20, A), (12, 21, B),
             (21, 40, A), (21, 41, B), (22, 41, A), (22, 40, B)])
    dots(a, [(11, 27, D), (12, 27, D), (11, 28, D), (12, 28, D), (13, 28, D), (11, 29, D), (12, 29, D), (12, 30, D),
             (13, 30, D), (11, 31, D), (12, 31, D), (11, 32, D)])
    # a few long fine grain lines, one pixel runs
    vs(a, [(16, 13, 16, C), (17, 28, 31, C), (16, 41, 44, C), (12, 38, 40, B), (21, 12, 14, B), (21, 27, 29, B)])
    # ---- the south end: edge overhang, a thin apron between the legs, two legs and open floor between --------------------
    rect(a, 1, 50, 25, 54, OL)
    rect(a, 25, 50, 25, 53, A)
    hs(a, [(2, 24, 50, E), (2, 24, 51, D), (2, 24, 52, C), (2, 24, 53, B)])
    dots(a, [(5, 51, E), (6, 51, E), (13, 51, C), (14, 51, C), (19, 52, B), (20, 52, B), (9, 52, B), (10, 52, B),
             (1, 50, 0), (25, 50, 0)])
    rect(a, 8, 55, 18, 56, OL)  # the apron: two rows only, so the floor shows below it
    hs(a, [(9, 17, 55, B)])
    dots(a, [(11, 55, A), (14, 55, A)])
    for lx in (2, 20):  # the legs: outline, lit side, face, shade; the feet stand 5 px below the apron
        rect(a, lx, 55, lx + 4, 62, OL)
        vs(a, [(lx + 1, 55, 60, C), (lx + 2, 55, 60, B), (lx + 3, 55, 60, A)])
        rect(a, lx - 1, 61, lx + 5, 62, OL)  # foot flare
        hs(a, [(lx, lx + 4, 61, B)])
        dots(a, [(lx, 61, C), (lx + 4, 61, A), (lx + 1, 57, D), (lx + 2, 59, A), (lx + 3, 56, B), (lx + 1, 55, D)])
    if pad:  # two long cushions on the seat (the mirrored east bench: flipped afterwards, so drawn here as west)
        for y0, y1 in ((9, 27), (30, 48)):
            rect(a, 13, y0, 18, y1, P3)
            vs(a, [(13, y0 + 1, y1 - 2, P4)])
            hs(a, [(13, 18, y0, P4), (14, 18, y1, P2)])
            vs(a, [(18, y0 + 2, y1 - 1, P2)])
            dots(a, [(13, y0, 0), (18, y0, 0), (13, y1, 0), (18, y1, 0)])  # rounded corners show the seat
            m = (y0 + y1) // 2
            dots(a, [(15, m, P2), (16, m, P3), (15, m - 1, P4), (14, m + 1, P2)])  # one tuft
            dots(a, [(14, y0 + 3, P4), (15, y0 + 3, P4), (16, y1 - 3, P2), (17, y1 - 4, P2)])
    return a


def main():
    seed = {"bench-w": "3c6615d536db4304584f13fd77cefef86b29e60fe22b411e50dbcb7cb39f9ffe",
            "bench-b-e": "5fece395001d5a0ac592d5b274e3e81415bf1ef6abdb8472e2b559af0c1f7241"}
    for n, h in seed.items():
        if hashlib.sha256(open(os.path.join(HERE, n + ".png"), "rb").read()).hexdigest() != h:
            sys.exit("hand_v6q11.py: %s.png is no longer the V6q9 result; it ran already (the PNGs are the source)" % n)
    out = {"bench-w": west(False), "bench-b-e": west(True)[:, ::-1].copy()}
    for n, a in out.items():
        save(n, a)
        print("wrote", n)


if __name__ == "__main__":
    main()
