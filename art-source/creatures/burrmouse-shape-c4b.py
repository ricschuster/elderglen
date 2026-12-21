#!/usr/bin/env python3
"""burrmouse-shape-c4b: the hand shape pass of the burrmouse (note 141 C4b). Run once; burrmouse.png is the source after.

Typed grids per part (body, head, ears, feet, tail, burrs), composed per frame and written as indices with
px.write_indexed. 16 by 16 cells, 4 columns by 3 rows: row 0 down, row 1 up, row 2 right (left mirrored in game).
Gait: frames 0 and 2 contact, 1 and 3 passing (body up 1 px; 1 lifts the right or front feet, 3 the left or back
ones). Feet on row 15, column 15 empty in the side view, light top left, dark outline per part.
Ramps: post 0 outline, timber 1 to 4 fur (shade, base, light, muzzle and belly), skin 2 and 3 inner ear, nose,
paws and tail, void 0 eyes, moss 0 to 3 burrs (0 spikes and outline, 1 and 2 body, 3 lit top left).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

I = px.INDEX_OF
CH = {
    "O": I[("post", 0)],
    "d": I[("timber", 1)],
    "b": I[("timber", 2)],
    "l": I[("timber", 3)],
    "w": I[("timber", 4)],
    "p": I[("skin", 3)],
    "t": I[("skin", 3)],
    "k": I[("skin", 2)],
    "e": I[("void", 0)],
    "g": I[("moss", 0)],
    "m": I[("moss", 1)],
    "M": I[("moss", 2)],
    "L": I[("moss", 3)],
}
N = 16


def put(a, r, c, rows):
    """Pastes a grid of strings at (r, c); '.' is skipped, off-cell pixels dropped."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            y, x = r + dy, c + dx
            if ch != "." and 0 <= y < N and 0 <= x < N:
                a[y, x] = CH[ch]


# burdock heads: a core lit top left (moss 3 and 2) shading to moss 0, with 1 px spikes in moss 1 (olive, so
# they read on the red brown floor where they break the outline) set off the corners like hooks
BIG = ["m.m.", ".LMm", "mMmg", ".mgg", "m..m"]  # 3 by 3 core
MID = ["m.m", "LMg", "Mg.", "..m"]  # 2 by 2 core, spikes up and out
SMALL = [".m", "LM", "mg"]  # 2 by 2, one spike
TINY = ["m.", "Lm"]


# ---------------------------------------------------------------- down view (facing the viewer)
DOWN_BODY = [  # rows 9 to 14: the round body behind the head, belly lit
    "....OOOOOOOO....",
    "...OllbbbbbdO...",
    "..OlbbbbbbbbdO..",
    "..ObbbwwwwbddO..",
    "..ObbwwwwwwbdO..",
    "...OOOOOOOOOO...",
]
DOWN_HEAD = [  # rows 4 to 12: high round ears, side eyes, a muzzle that points at the viewer
    "..OOO......OOO..",
    ".OlppOOOOOOppdO.",
    ".OlpdOllbbOpddO.",
    "..OOOllbbbbOOO..",
    "...OlelbbbedO...",
    "...OdlwwwwbdO...",
    "....OdwwwwdO....",
    ".....OdkkdO.....",
    "......OOOO......",
]
DOWN_FEET = {  # (left foot rows, right foot rows) pasted with the bottom on row 15
    "long": ["OpO", "OpO"],
    "short": ["OpO"],
    "up": ["OpO", "OOO"],
}


def down(f):
    a = np.zeros((N, N), np.uint8)
    up = f in (1, 3)
    # feet first, under the body; frames 0 and 2 swing (one foot forward, longer), 1 and 3 lift one
    lf, rf = [("long", "short"), ("long", "up"), ("short", "long"), ("up", "long")][f]
    for x, kind in ((4, lf), (9, rf)):
        g = DOWN_FEET[kind]
        bottom = 15 if kind != "up" else 14
        put(a, bottom - len(g) + 1, x, g)
    o = -1 if up else 0
    # tail tip peeking out at the right, swaying
    tip = [["...t", "..t.", ".t.."], ["..t.", "..t.", ".t.."], ["..t.", "...t", "..t."], ["...t", "...t", "..t."]][f]
    put(a, 11 + o, 12, tip)
    put(a, 9 + o, 0, DOWN_BODY)
    put(a, 4 + o, 0, DOWN_HEAD)
    # front paws held at the chest, swinging against the feet
    py = [12, 12, 12, 12][f] + o
    lx, rx = [(5, 9), (5, 9), (5, 9), (5, 9)][f]
    ldy, rdy = [(0, -1), (0, 0), (-1, 0), (0, 0)][f]
    put(a, py + ldy, lx, ["p"])
    put(a, py + rdy, rx + 1, ["p"])
    # burrs: a big one on the left shoulder, a small one on the head, one low on the right flank
    put(a, 9 + o, 1, BIG)
    put(a, 5 + o, 6, TINY)
    put(a, 12 + o, 12, SMALL)
    return a


# ---------------------------------------------------------------- up view (the back, tail toward the viewer)
UP = [  # rows 3 to 14: the backs of the ears, the back of the head over a shade seam, a round back, darker rump
    "..OOO......OOO..",
    ".OllbO....ObbdO.",
    ".OlbdOOOOOOdddO.",
    "..OOOlllbbbOOO..",
    "....OllbbbdO....",
    "...OlbddddbdO...",
    "..OlllbbbbbbdO..",
    "..OlbbbbbbbbdO..",
    "..ObbbbbbbbddO..",
    "..ObbbbbbbdddO..",
    "...ObbddddddO...",
    "....OOOOOOOO....",
]


def up(f):
    a = np.zeros((N, N), np.uint8)
    lift = f in (1, 3)
    o = -1 if lift else 0
    lf, rf = [("long", "short"), ("long", "up"), ("short", "long"), ("up", "long")][f]
    for x, kind in ((4, lf), (9, rf)):
        g = DOWN_FEET[kind]
        bottom = 15 if kind != "up" else 14
        put(a, bottom - len(g) + 1, x, g)
    put(a, 3 + o, 0, UP)
    # tail: from the rump down to the floor and curling out to the side, swaying with the step
    tails = [
        [".t.", ".t.", "..t", "..t", "...t"],
        [".t.", ".t.", ".t.", "..t", "..t"],
        [".t.", ".t.", "t..", "t..", "t.."],
        [".t.", ".t.", ".t.", "t..", "t.."],
    ]
    t = tails[f]
    put(a, 13 + o, 7 if f in (0, 1) else 6, t[: 15 - (13 + o) + 1])
    # burrs: most on the back and rump, one at the base of the tail
    put(a, 8 + o, 3, BIG)
    put(a, 9 + o, 10, MID)
    put(a, 11 + o, 5, SMALL)
    put(a, 5 + o, 9, TINY)
    return a


# ---------------------------------------------------------------- side view (facing right)
SIDE_BODY = [  # rows 8 to 13 (cols 3 to 12): a low round body, high rump
    "..OOOOO...",
    ".OlllbbO..",
    "OllbbbbbO.",
    "ObbbbbbbbO",
    "ObbbbbwwdO",
    ".OOOOOOOO.",
]
SIDE_HEAD = [  # rows 5 to 13 (cols 6 to 14): big round ear high, eye, a pointed snout, nose on col 13
    ".OOO...",
    "OlppO..",
    "OlppO..",
    "OlpdOO.",
    "OOOllbO",
    ".OllebbO",
    ".OlbbbbkO",
    ".OdwwwO.",
    "..OOOO..",
]
SIDE_HEAD = [r.ljust(9, ".") for r in SIDE_HEAD]


def right(f):
    a = np.zeros((N, N), np.uint8)
    lift = f in (1, 3)
    o = -1 if lift else 0
    # legs: (back foot x, back rows, front foot x, front rows); contact frames stride, passing lifts one
    legs = [
        (3, ["Op", "OO"], 10, ["pO", "OO"]),  # 0 contact: back foot back, front foot forward
        (5, ["Op", "OO"], 9, ["pO"]),  # 1 passing: front foot lifted
        (6, ["Op", "OO"], 8, ["pO", "OO"]),  # 2 contact: back foot forward, front foot back
        (5, ["Op"], 9, ["pO", "OO"]),  # 3 passing: back foot lifted
    ][f]
    bx, bg, fx, fg = legs
    put(a, 14 if len(bg) == 2 else 13, bx, bg)
    put(a, 14 if len(fg) == 2 else 13, fx, fg)
    # tail: from the rump, trailing back along the floor and up at the tip
    tails = [
        ["t...", "t...", "t...", ".t..", "..tt"],
        [".t..", "t...", "t...", ".t..", "..tt"],
        ["t...", "t...", ".t..", ".t..", "..tt"],
        ["..t.", ".t..", "t...", ".t..", "..tt"],
    ]
    put(a, 8 + o, 0, tails[f])
    put(a, 8 + o, 3, SIDE_BODY)
    put(a, 5 + o, 6, SIDE_HEAD)
    # burrs: a big clump on the back, a small one on the haunch, a tiny one on the brow (the tail stays clear)
    put(a, 7 + o, 3, BIG)
    put(a, 11 + o, 5, SMALL)
    put(a, 8 + o, 10, TINY)
    return a


def main():
    out = np.zeros((48, 64), np.uint8)
    for f in range(4):
        out[0:16, f * 16:f * 16 + 16] = down(f)
        out[16:32, f * 16:f * 16 + 16] = up(f)
        out[32:48, f * 16:f * 16 + 16] = right(f)
    px.write_indexed(out, os.path.join(HERE, "burrmouse.png"))
    print("wrote burrmouse")


if __name__ == "__main__":
    main()
