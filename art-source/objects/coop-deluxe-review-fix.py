#!/usr/bin/env python3
"""coop-deluxe-review-fix: the F2dr review fixes on the deluxe coop (note 137), reproducible.

Loads the F2db PNGs (objects/coop-deluxe.png and coop-deluxe-winter.png as the shape pass left
them, kept as build/coop-deluxe-f2db.png and coop-deluxe-winter-f2db.png the first time this
runs, so a rerun is deterministic), applies the review fixes and writes both PNGs. Size 96 by
100, anchor (48, 99), footprint and door (x 17 to 31, rows 63 to 95) unchanged.

  1. Winter: the main roof's right plane showed a strip of bare shingles 9 to 11 px wide down
     its eave beside the dovecote (rows 31 to 53), read as an artifact. The snow now runs on
     to 2 to 4 px of the eave with a ragged edge per row (a hand list), as the left plane.
  2. Feeder: it read as a turned column (a capital lid, a shaded shaft, a base). Now a tall
     flat box hopper filling the bay under an overhanging lid, standing in its trough (no
     chute, no waist): horizontal board joints and a lit corner (no round shading), grain
     coming out at its foot, and a long low trough in front of the corner post.
  3. Dovecote: the pigeonholes read as tower windows. Each tier now has a row of small 2 by 2
     holes (three, or two beside a dove) above a limewash sill, and a projecting oak rat
     course closes the plain stretch above the sole plate, breaking the tower's height.
  4. Doves: compact birds in the silver ramp's mid tones (head, lit breast, darker belly and
     tail, a dark beak), one facing each way, so they read as birds on the ledges at 1x.

Run from art-source/:  python3 objects/coop-deluxe-review-fix.py
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

I = px.INDEX_OF
SRC = os.path.join(HERE, "coop-deluxe.png")
SRC_W = os.path.join(HERE, "coop-deluxe-winter.png")
BUILD = os.path.join(HERE, "..", "build")
F2DB = os.path.join(BUILD, "coop-deluxe-f2db.png")
F2DB_W = os.path.join(BUILD, "coop-deluxe-winter-f2db.png")

LETTER = {"B": "bark", "K": "stone", "H": "siding", "M": "timber", "w": "limewash",
          "v": "silver", "l": "lawn", "u": "void", "t": "thatch"}


def c(tok):
    return I[(LETTER[tok[0]], int(tok[1]))]


def rs(v):
    return px.RAMP_OF[v] if v else None


def st(v):
    return px.STEP_OF[v]


def paint(img, x0, rows):
    """rows: {y: "tokens"}, two characters a pixel from x0; '..' keeps the pixel."""
    for y, line in rows.items():
        for i in range(0, len(line), 2):
            tok = line[i:i + 2]
            if tok != "..":
                img[y, x0 + i // 2] = c(tok)


# ================================================================= 1: winter strip
BARE = [2, 2, 3, 3, 2, 3, 3, 4, 3, 2, 2, 3, 3, 3, 4, 3, 2, 2, 3, 3, 4, 3, 3]   # rows 31 to 53


def winter_strip(w):
    for i, y in enumerate(range(31, 54)):
        xo = max(x for x in range(56, 77) if w[y, x] and not w[y, x + 1])   # the outline
        m0 = max(x for x in range(40, xo) if rs(w[y, x]) == "timber" and st(w[y, x]) == 0)
        edge = xo - BARE[i] - 1
        for x in range(m0 + 3, edge + 1):
            if x == edge:
                w[y, x] = c("l3")
            elif rs(w[y, x]) != "lawn":
                w[y, x] = c("l4")


# ================================================================= 2: feeder
FEEDER = {   # x 2 to 15
    64: "..........M0M0M0M0M0M0M0M0..",
    65: "........M0H6H6H6H6H6H5H5H5M0",
    66: "........M0H3H3H3H3H3H3H3H2M0",
    67: "..........M0M0M0M0M0M0M0M0..",
    68: "..........M0H1H1H1H1H1H1M0..",
    69: "..........M0H5H4H4H4H4H4M0..",
    70: "..........M0H5H4H4H4H4H4M0..",
    71: "..........M0H4H4H4H4H4H4M0..",
    72: "..........M0H2H2H2H2H2H2M0..",
    73: "..........M0H4H4H4H4H4H4M0..",
    74: "..........M0H4H4H4H4H4H4M0..",
    75: "..........M0H4H4H4H4H4H3M0..",
    76: "..........M0H4H4H4H4H4H3M0..",
    77: "..........M0H2H2H2H2H2H2M0..",
    78: "..........M0H4H4H4H4H4H4M0..",
    79: "..........M0H4H4H4H4H4H4M0..",
    80: "..........M0H4H4H4H4H4H4M0..",
    81: "..........M0H4H4H4H4H4H3M0..",
    82: "..........M0H2H2H2H2H2H2M0..",
    83: "..........M0H4H4H4H4H4H3M0..",
    84: "..........M0H4H4H4H4H3H3M0..",
    85: "..........M0H3H3H3H3H2H2M0..",
    86: "..........M0H1H1H1H1H1H1M0..",
    87: "..M0M0M0M0M0M0t5t6t5t6M0M0..",
    88: "M0t5t6t5t5t6t5t5t6t5t5t6M0..",
    89: "M0H6H6H6H6H6H6H5H5H5H5H5M0..",
    90: "M0H3H3H3H3H3H3H3H3H3H3H2M0..",
    91: "M0H3H3H2H3H3H3H3H3H3H2H2M0..",
    92: "M0H1H1H1H1H1H1H1H1H1H1H1M0..",
    93: "M0M0M0M0M0M0M0M0M0M0M0M0M0..",
    94: "..M0K1K1K1K1K1K1K1K1K1M0K1..",
}
FEEDER_W = {
    64: "..........l6l6l6l6l6l6l5l5..",
    65: "..............l3............",
    87: "..M0M0M0M0M0M0M0M0M0M0M0M0..",
    88: "M0l6l6l6l6l6l6l6l5l5l5l5M0..",
}


def feeder(img, winter):
    paint(img, 2, FEEDER)
    if winter:
        paint(img, 2, FEEDER_W)


# ================================================================= 3 and 4: dovecote, doves
TIERS = ((39, 43), (44, 50), (51, 57))     # (the shadow row under a ledge, the next ledge)
HOLES = {43: (83, 86), 50: (87, 90), 57: (83, 86, 89)}
DOVE_L = ("..v4......", "v1v4v3v3..", "..v2v2v2v1")   # facing left, rows L-3 to L-1
DOVES = {43: (88, False), 50: (82, True)}             # ledge: (x0, facing right)


def dovecote(img, winter):
    for s, ledge in TIERS:
        for y in range(s + 1, ledge):
            for x in range(82, 93):
                img[y, x] = c("w4") if x >= 91 else c("w5")
        for hx in HOLES[ledge]:
            for y in (ledge - 3, ledge - 2):
                img[y, hx] = img[y, hx + 1] = c("u0")
        if winter:
            paint(img, 82, {ledge - 1: "l6" * 8 + "l5" * 3})
        if ledge in DOVES:
            x0, right = DOVES[ledge]
            for dy, line in enumerate(DOVE_L):
                toks = [line[i:i + 2] for i in range(0, 10, 2)]
                if right:
                    toks = toks[::-1]
                paint(img, x0, {ledge - 3 + dy: "".join(toks)})
    # the rat course: a projecting oak band across the posts
    paint(img, 79, {
        58: "M0" + ("l6" * 14 + "l5" if winter else "M0" + ".." * 13 + "M0") + "M0",
        59: "M0H5H6H6H5H5H5H5H5H5H5H5H5H5H4H3M0",
        60: "M0H3H3H3H3H3H3H3H3H3H3H3H3H3H2H2M0",
        61: "M0M0..w3w3w3w3w3w3w3w3w3w3w3..M0M0",
    })


def main():
    os.makedirs(BUILD, exist_ok=True)
    if not os.path.exists(F2DB):
        shutil.copy(SRC, F2DB)
        shutil.copy(SRC_W, F2DB_W)
    a = px.read_indexed(F2DB)
    w = px.read_indexed(F2DB_W)
    feeder(a, False)
    feeder(w, True)
    dovecote(a, False)
    dovecote(w, True)
    winter_strip(w)
    px.write_indexed(a, SRC)
    px.write_indexed(w, SRC_W)
    print("wrote coop-deluxe and coop-deluxe-winter")


if __name__ == "__main__":
    main()
