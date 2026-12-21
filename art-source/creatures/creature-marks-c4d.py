#!/usr/bin/env python3
"""Note 141 C4d: hand placed marks on the burrmouse and the three rares.

Single pixels only, set through px.write_indexed, each checked against the colour it expects to
replace. Marks are placed per frame so they follow the body through the 1 px bob. Run once; a
second run stops at the first guard (the pixel no longer has its old colour).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

TOK = {t: i for i, t in enumerate(px.TOKENS)}


def load(name):
    return px.read_indexed(os.path.join(HERE, name + ".png"))


def put(idx, cell, row, x, y, old, new):
    X, Y = cell * 16 + x, row * 16 + y
    if idx[Y, X] != TOK[old]:
        sys.exit(f"guard: cell {cell} row {row} ({x},{y}) is {px.TOKENS[idx[Y, X]]}, expected {old}")
    idx[Y, X] = TOK[new]


def burrmouse():  # run once from the C4c PNGs; guards stop a second run
    idx = load("burrmouse")
    # Down view (row 0): frames 1 and 3 ride 1 px up (dy -1).
    for c, dy in ((0, 0), (1, -1), (2, 0), (3, -1)):
        p = lambda x, y, o, n: put(idx, c, 0, x, y + dy, o, n)
        p(5, 7, "M3", "M4")  # left eye glint, above the dark pixel
        p(9, 7, "M2", "M4")  # right eye glint, top left of the eye
        p(7, 11, "s2", "s3")  # nose glint
        p(3, 12, "M2", "M1")  # fur tick, left flank
        p(11, 13, "M2", "M1")  # fur tick, right flank
        p(6, 6, "M3", "M4")  # fur tick, crown
        p(2, 9, "j2", "M1")  # seed speck, shoulder burr
        p(10, 3, "..", "j1")  # hooked tip on the crown spike
        p(8, 6, "j1", "M1")  # seed speck, crown burr
    # Up view (row 1): frames 1 and 3 ride 1 px up.
    for c, dy in ((0, 0), (1, -1), (2, 0), (3, -1)):
        p = lambda x, y, o, n: put(idx, c, 1, x, y + dy, o, n)
        p(3, 12, "M2", "M3")  # lighter rump edge, left
        p(3, 13, "M2", "M3")
        p(4, 14, "M2", "M3")
        p(5, 12, "M2", "M1")  # fur ticks
        p(9, 10, "M2", "M1")
        p(8, 11, "M2", "M3")
        p(5, 9, "j2", "M1")  # seed speck, back burr
        p(10, 12, "j2", "M1")  # seed speck, rump burr
        p(3, 8, "..", "j1")  # hooked tip on the left spike
    # Side view (row 2): frames 1 and 3 ride 1 px up.
    for c, dy in ((0, 0), (1, -1), (2, 0), (3, -1)):
        p = lambda x, y, o, n: put(idx, c, 2, x, y + dy, o, n)
        p(9, 9, "M3", "M4")  # eye glint, top left of the eye
        p(13, 11, "s2", "s3")  # nose glint
        p(11, 11, "M2", "M4")  # whisker
        p(12, 11, "M2", "M4")
        p(4, 10, "M3", "M4")  # shoulder tick
        p(5, 11, "M2", "M1")  # flank tick
        p(3, 6, "..", "j1")  # hooked tip on the back spike
        p(5, 8, "j2", "M1")  # seed speck, back burr
    px.write_indexed(idx, os.path.join(HERE, "burrmouse.png"))


def gloop():
    idx = load("golden-gloop")
    for c, pts in enumerate((((13, 11), (12, 12)), ((11, 9), (10, 10)), ((12, 6), (11, 7)), ((13, 11), (12, 12)))):
        for k, (x, y) in enumerate(pts):
            put(idx, c, 0, x, y, "g2", "g4" if k == 0 else "g3")  # second shine, lower right
    px.write_indexed(idx, os.path.join(HERE, "golden-gloop.png"))


def nibbler():
    idx = load("glimmer-nibbler")
    # Down (row 0) and up (row 1): frames 1 and 3 ride 1 px up.
    for row in (0, 1):
        for c, dy in ((0, 0), (1, -1), (2, 0), (3, -1)):
            p = lambda x, y, o, n: put(idx, c, row, x, y + dy, o, n)
            p(11, 10, "X5", "X4")  # dark facet edge, right
            p(12, 11, "X5", "X4")
            p(4, 11, "X6", "X7")  # light facet edge, left
            p(3, 12, "X6", "X7")
    for c, dy in ((0, 0), (1, -1), (2, 0), (3, -1)):
        p = lambda x, y, o, n: put(idx, c, 2, x, y + dy, o, n)
        p(10, 7, "X6", "X7")  # light facet edge on the head
        p(9, 8, "X6", "X7")
        p(4, 10, "X5", "X4")  # dark facet edge on the body
        p(5, 10, "X5", "X4")
    px.write_indexed(idx, os.path.join(HERE, "glimmer-nibbler.png"))


def lantern():
    idx = load("ember-lantern")
    spots = {0: ((3, 7), (12, 7)), 1: ((2, 6), (13, 6)), 2: ((2, 7), (14, 7)), 3: ((2, 5), (13, 5))}
    fringe = {0: ((1, 3), (14, 3), (2, 6), (13, 6)), 1: ((1, 5), (14, 5), (12, 7)),
              2: ((1, 8), (14, 8)), 3: ((1, 3), (14, 3))}
    for c in range(4):
        for x, y in spots[c]:
            put(idx, c, 0, x, y, "R2", "a3")  # wing spot
        for x, y in fringe[c]:
            put(idx, c, 0, x, y, "R4", "R3")  # soft fringe
    px.write_indexed(idx, os.path.join(HERE, "ember-lantern.png"))


if __name__ == "__main__":
    burrmouse()
    gloop()
    nibbler()
    lantern()
