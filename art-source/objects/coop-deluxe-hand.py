#!/usr/bin/env python3
"""coop-deluxe-hand: the F2dh hand draw round on the deluxe coop (note 137), reproducible.

Starts from the F2dr pictures as committed (`F2DR`, read with `git show`), so a rerun gives the
same result and the round is never applied twice. Only the deluxe's own parts are redrawn; the
body, main roof, lean-to, window and hatch are F2h's hand drawn work and carry over. Every mark
is placed one by one from the hand written lists below: no dither, noise fills or generated
streaks. Size 96 by 100, anchor (48, 99), footprint, door spot and every F2dr shape unchanged.

  1. Dovecote: its roof laid by hand as the main roof's F2h marks (ROOF: courses down the
     planes with a dark line at each course's high side and a gap here and there, a two
     pixel joint tick down the fall line, one tone per shingle: lit and warm oak, a weathered
     silver one, one lifted butt at the eave); the checker of shingle ends along the verges
     gone. Grain ticks on its corner posts and rat course (GRAIN), limewash daubs (DAUB),
     the pigeonholes untouched, two stray dove pixels cleared.
  2. Doves (DOVE): a lit head over a mid grey back, a dark belly and tail, a dark beak, so
     the bird holds against the limewash at 1x; the upper one faces right, the lower left.
  3. Hopper (HOPPER): a framed grain window showing grain, grain ticks on its boards, hand
     placed grain heaped under its mouth and along the trough.
  4. Weathervane (VANE): the hen on an arrow with its head clear of the post.
  5. Winter (WINTER): hand stamped lumps and drips on the dovecote roof, ragged snow on the
     ledges with drips under them, a mound on the hopper lid with drips, a ragged fill in
     the trough; drips along the main roof's right eave band (the same pixels as the big
     coop's fix in `coop-big-winter-strip.py`).

Run from art-source/:  python3 objects/coop-deluxe-hand.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

F2DR = "e7f75a3a"  # the commit holding the F2dr review fix pictures
I = px.INDEX_OF
LETTER = {"B": "bark", "K": "stone", "H": "siding", "M": "timber", "w": "limewash",
          "v": "silver", "l": "lawn", "u": "void", "t": "thatch", "c": "cloth"}


def f2dr(name):
    raw = subprocess.run(["git", "show", f"{F2DR}:art-source/objects/{name}"], cwd=HERE,
                         check=True, capture_output=True).stdout
    path = os.path.join(HERE, "..", "build", f"f2dr-{name}")
    with open(path, "wb") as fh:
        fh.write(raw)
    return px.read_indexed(path)


def c(tok):
    return 0 if tok == "  " else I[(LETTER[tok[0]], int(tok[1]))]


def ramp(v):
    return px.RAMP_OF[v] if v else None


def paint(img, x0, rows):
    """rows: {y: "tokens"}, two characters a pixel from x0; '..' keeps, '  ' clears."""
    for y, line in rows.items():
        for i in range(0, len(line), 2):
            tok = line[i:i + 2]
            if tok != "..":
                img[y, x0 + i // 2] = c(tok)


def dots(img, marks, only=None):
    """marks: [(x, y, tok)]; only: paint only over that ramp."""
    for x, y, tok in marks:
        if only is None or ramp(img[y, x]) == only:
            img[y, x] = c(tok)


# ================================================================= 1: dovecote
# roof, x 79 to 94. Left plane (lit): course lines at x 84 and 81 (gap at rows 23 and 27), a
# sliver by the ridge at x 85, joints (83,23)(82,24) (83,26)(82,27) (80,26)(79,27)
# (80,29)(79,30); shingles warm B5, lit B6, a weathered M3, a lifted butt at (79,31). Right
# plane (shade): lines at x 89 and 92 (gaps at 22, 25, 28), joints (90,23)(91,24)
# (90,26)(91,27) (93,25)(94,26) (93,28)(94,29); shingles M2, a silver M3, two warm B5.
ROOF = {
    19: "............M3......M1..........",
    20: "..........M2B5......M1M2........",
    21: "........B5M2B5......M1M2M2......",
    22: "......B5B5M2B6......M2M2M2M1....",
    23: "....M2B5M2B5M2......M1M1M2M1M2..",
    24: "..B6M2M2M3M2B6......M1M3M1M1M2M2",
    25: "B6B6M2M3M3M2B6B5....M1M3M3M2M1M2",
    26: "B6M2M2M3M2M2B5........M1M3M1B5M1",
    27: "M2B5B5M2B6M2............M1M1B5B5",
    28: "B5B5M2B6B6................M2M1B5",
    29: "B5M2M2B6....................M2M1",
    30: "M2B5M2........................M2",
    31: "B6B5............................",
    32: "B5..............................",
}
# grain ticks on the corner posts (x 81 lit, x 93 shade) and the rat course (rows 59, 60)
GRAIN = [(81, 41, "H4"), (81, 46, "H4"), (81, 47, "H4"), (81, 54, "H4"), (93, 40, "H3"),
         (93, 46, "H1"), (93, 53, "H3"), (85, 59, "H4"), (86, 59, "H4"),
         (88, 59, "H6"), (91, 59, "H4"), (83, 60, "H2"), (87, 60, "H2"), (88, 60, "H2"),
         (92, 60, "H2"), (89, 59, "H4"), (89, 60, "H1")]
# limewash daubs: lighter and darker spots placed by hand on the tiers' walls
DAUB = [(89, 46, "w6"), (86, 45, "w4"), (85, 52, "w6"),
        (90, 53, "w6"), (86, 53, "w6"), (88, 52, "w4"), (82, 56, "w4"), (90, 45, "w4")]
STRAYS = [(88, 39, "w3"), (89, 39, "w3"), (93, 41, "H2")]

# ================================================================= 2: doves
# facing right, rows ledge-3 to ledge-1: a lit head over a mid grey back, a dark tail and
# belly, a dark beak (mid tones so the bird holds against the limewash at 1x)
DOVE = ("......v5..", "v1v3v3v4u0", "..v1v2v1..")
DOVES = {43: (88, True), 50: (82, False)}   # ledge: (x0, facing right)
WALL = {43: "w5w5w5w4w4", 50: "w5w5w5w5w5"}


def doves(img, winter):
    for ledge, (x0, right) in DOVES.items():
        for dy in range(3):
            y = ledge - 3 + dy
            if not (winter and dy == 2):
                paint(img, x0, {y: WALL[ledge]})
            toks = [DOVE[dy][i:i + 2] for i in range(0, 10, 2)]
            if not right:
                toks = toks[::-1]
            paint(img, x0, {y: "".join(toks)})


# ================================================================= 3: hopper
# grain window (x 9 to 12, rows 78 to 81), board ticks, grain under the mouth and in the trough
HOPPER = {
    78: "M0M0M0M0",
    79: "M0t7t6M0",
    80: "M0t6t5M0",
    81: "H5H5H5H5",
}
HOP_TICKS = [(11, 70, "H3"), (12, 70, "H3"), (9, 74, "H3"), (10, 74, "H3"), (12, 76, "H5"),
             (9, 83, "H3"), (10, 83, "H3"), (11, 85, "H2")]
GRAIN_S = {87: "M0t6t7t6t5M0", 88: "t4t5t6t5t4t6t7t6t6t5t4"}   # x 8 and x 3

# ================================================================= 4: weathervane
VANE = {   # x 84 to 91
    11: "......u0..  u0..",
    12: "u0u0u0u0u0u0u0u0",
    13: "......v1..  u0..",
}

# ================================================================= 5: winter
# mini lumps: (x0, y0, rows of lawn steps, "." skips), painted over snow only
LUMPS = [(82, 22, (".77.", "1661", ".22.")), (90, 23, (".55.", "0440", ".11."))]
ROOF_DRIPS = [(83, 28, "l3"), (80, 31, "l3"), (91, 27, "l3"), (94, 29, "l3")]
LEDGE_W = {42: (82, "l5l6l7l6l6l7"), 49: (87, "l6l7l6l5l5l4"),
           56: (82, "l6l7l6l6l5l6l7l6l5l5l4"), 55: (91, "l6l5")}
LEDGE_DRIPS = [(83, 44, "l5"), (89, 51, "l5"), (85, 51, "l3"), (91, 44, "l3")]
LID_W = {63: (7, "M0l6l7l7l6M0"), 64: (7, "l6l7l6l6l6l5l5l4"), 65: (9, "l3"),
         66: (9, "l3")}
LID_DRIPS = [(13, 65, "l3")]
TROUGH_W = {87: (8, "M0l6l7l6M0"), 88: (3, "l5l6l7l6t5l6l7l6l5l6l5")}
EAVE_DRIPS = [(71, 36, "l3"), (72, 42, "l3"), (72, 48, "l3"), (71, 51, "l3")]


def winter(w, summer):
    # the shingles that show on the dovecote roof follow the summer's new hand marks
    for y, line in ROOF.items():
        for i in range(0, len(line), 2):
            x = 79 + i // 2
            if line[i:i + 2] != ".." and ramp(w[y, x]) != "lawn":
                w[y, x] = summer[y, x]
    for x0, y0, rows in LUMPS:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != "." and ramp(w[y0 + dy, x0 + dx]) == "lawn":
                    w[y0 + dy, x0 + dx] = I[("lawn", int(ch))]
    dots(w, ROOF_DRIPS + LEDGE_DRIPS + LID_DRIPS + EAVE_DRIPS)
    for table in (LEDGE_W, LID_W, TROUGH_W):
        for y, (x0, line) in table.items():
            paint(w, x0, {y: line})


def main():
    assert all(len(v) == 32 for v in ROOF.values())
    a = f2dr("coop-deluxe.png")
    w = f2dr("coop-deluxe-winter.png")
    paint(a, 79, ROOF)
    for img in (a, w):
        dots(img, STRAYS)
        dots(img, GRAIN)
        dots(img, DAUB, only="limewash")
        paint(img, 9, HOPPER)
        dots(img, HOP_TICKS)
        paint(img, 84, VANE)
    paint(a, 8, {87: GRAIN_S[87]})
    paint(a, 3, {88: GRAIN_S[88]})
    winter(w, a)
    doves(a, False)
    doves(w, True)
    px.write_indexed(a, os.path.join(HERE, "coop-deluxe.png"))
    px.write_indexed(w, os.path.join(HERE, "coop-deluxe-winter.png"))
    print("wrote objects/coop-deluxe.png and objects/coop-deluxe-winter.png")


if __name__ == "__main__":
    main()
