#!/usr/bin/env python3
"""creature-review-c4c: the independent review fixes of note 141 C4c. Run once; the PNGs are the source after.

Burrmouse: the C4b parts (burrmouse-shape-c4b.py) with the review fixes: a longer side body with a smaller back
burr, the down view's burrs moved off the hands with 2 px chest paws and a softer chin, the up view's ears set on
the head with fewer burrs, nearer the middle. Same layout (4 by 3, 16 by 16: down, up, right), same gait.
Rares: index maps over the approved base sheets (the C4a seed maps, revised), then a sparkle per frame. The seed
(creature-seed-c4.py) is frozen for all four sheets, so this script is the writer of record.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

_spec = importlib.util.spec_from_file_location("c4b", os.path.join(HERE, "burrmouse-shape-c4b.py"))
c4b = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c4b)

I = px.INDEX_OF
N = 16
put = c4b.put
MID, SMALL, TINY = c4b.MID, c4b.SMALL, c4b.TINY
FEET = c4b.DOWN_FEET
GAIT = [("long", "short"), ("long", "up"), ("short", "long"), ("up", "long")]


def feet(a, f):
    for x, kind in zip((4, 9), GAIT[f]):
        g = FEET[kind]
        put(a, (15 if kind != "up" else 14) - len(g) + 1, x, g)


# ---------------------------------------------------------------- down view
DOWN_HEAD = c4b.DOWN_HEAD[:8] + ["......OddO......"]  # the chin row shaded, not outlined: no dark band


def down(f):
    a = np.zeros((N, N), np.uint8)
    o = -1 if f in (1, 3) else 0
    feet(a, f)
    tip = [["...t", "..t.", ".t.."], ["..t.", "..t.", ".t.."], ["..t.", "...t", "..t."], ["...t", "...t", "..t."]][f]
    put(a, 11 + o, 12, tip)
    put(a, 9 + o, 0, c4b.DOWN_BODY)
    put(a, 4 + o, 0, DOWN_HEAD)
    # chest paws, 2 px each, held under the chin; one rises 1 px against the stepping foot
    ldy, rdy = [(0, -1), (0, 0), (-1, 0), (0, 0)][f]
    put(a, 12 + o + ldy, 4, ["pp"])
    put(a, 12 + o + rdy, 10, ["pp"])
    # burrs: one on the left shoulder above the paw, one on the crown, a tiny one low on the right hip
    put(a, 8 + o, 1, MID)
    put(a, 4 + o, 8, SMALL)
    put(a, 13 + o, 12, TINY)
    return a


# ---------------------------------------------------------------- up view
UP = [  # ears set on the head (round backs joined over two rows), then the C4b back
    "..OOO......OOO..",
    ".OllbO....OlbdO.",
    ".OlbdOOOOOObddO.",
    ".OlddOllbbOdddO.",
    "..OOOllbbbbdOO..",
] + c4b.UP[4:]


def up(f):
    a = np.zeros((N, N), np.uint8)
    o = -1 if f in (1, 3) else 0
    feet(a, f)
    put(a, 3 + o, 0, UP)
    # tail between the feet, swinging out to one side and back
    tails = [
        [".t.", ".t.", "..t", "..t", "..t"],
        [".t.", ".t.", ".t.", "..t", "..t"],
        [".t.", ".t.", ".t.", "t..", "t.."],
        [".t.", ".t.", ".t.", ".t.", "t.."],
    ]
    put(a, 13 + o, 6, tails[f][: 15 - (13 + o) + 1])
    # burrs nearer the middle of the back, fewer: a mid one on the back, a small one on the rump, a tiny one on
    # the head
    put(a, 8 + o, 4, MID)
    put(a, 11 + o, 9, SMALL)
    put(a, 6 + o, 9, TINY)
    return a


# ---------------------------------------------------------------- side view (facing right)
SIDE_BODY = [  # rows 8 to 13 from col 2: longer and low, the back rounded toward the rump
    "..OOOOO...",
    ".OllllbOO.",
    "OllbbbbbbO",
    "ObbbbbbbbO",
    "ObbbbbbwdO",
    ".OOOOOOOO.",
]


def right(f):
    a = np.zeros((N, N), np.uint8)
    o = -1 if f in (1, 3) else 0
    legs = [
        (3, ["Op", "OO"], 10, ["pO", "OO"]),  # 0 contact: back foot back, front foot forward
        (4, ["Op", "OO"], 9, ["pO"]),  # 1 passing: front foot lifted
        (5, ["Op", "OO"], 8, ["pO", "OO"]),  # 2 contact: back foot forward, front foot back
        (4, ["Op"], 9, ["pO", "OO"]),  # 3 passing: back foot lifted
    ][f]
    bx, bg, fx, fg = legs
    put(a, 14 if len(bg) == 2 else 13, bx, bg)
    put(a, 14 if len(fg) == 2 else 13, fx, fg)
    # tail: from the low rump out and down to the floor, the tip curling back in; it sways with the step
    tails = [
        [".t", "t.", "t.", ".t"],
        [".t", "t.", "t.", "t."],
        [".t", ".t", "t.", "t."],
        [".t", "t.", "t.", "t."],
    ]
    put(a, 11 + o, 0, tails[f])
    put(a, 8 + o, 2, SIDE_BODY)
    under = a.copy()
    put(a, 5 + o, 6, c4b.SIDE_HEAD)
    # the head's back outline where it lies over the fur becomes fur shade: a neck, not a seam
    fur = np.isin(under, [c4b.CH[k] for k in "dblw"])
    a[(a == c4b.CH["O"]) & fur & (np.arange(N)[None, :] <= 8)] = c4b.CH["d"]
    # burrs: a mid one riding the top of the back, a tiny one on the haunch, a tiny one on the brow
    put(a, 7 + o, 4, MID)
    put(a, 11 + o, 3, TINY)
    put(a, 8 + o, 10, TINY)
    return a


def burrmouse():
    out = np.zeros((48, 64), np.uint8)
    for f in range(4):
        out[0:16, f * 16:f * 16 + 16] = down(f)
        out[16:32, f * 16:f * 16 + 16] = up(f)
        out[32:48, f * 16:f * 16 + 16] = right(f)
    return out


# ---------------------------------------------------------------- rares
def idx(r, s):
    return I[(r, s)]


GLEAM = idx("limewash", 6)
REMAP = {
    # gilded, not butter: the body one step down the gold ramp (gold 2 base, gold 3 light, gold 4 shine) so the
    # metal has a dark to bright range, a brown gold outline and a white glint
    "golden-gloop": {idx("leaf", 0): idx("gold", 0), idx("leaf", 1): idx("amber", 1), idx("leaf", 2): idx("gold", 1),
                     idx("leaf", 3): idx("gold", 2), idx("leaf", 4): idx("gold", 3), idx("leaf", 5): GLEAM},
    # crystal, not frost: the lavender glass body turns ice cyan (water 4 to 7) with gold tufts and facets
    "glimmer-nibbler": {idx("glass", 0): idx("water", 4), idx("glass", 1): idx("water", 5),
                        idx("glass", 2): idx("water", 6), idx("glass", 3): idx("water", 7),
                        idx("azure", 0): idx("water", 1)},
    # bright moth: deep ember wings (roof 2) with orange red rims (roof 4), so the gold body glow stands apart
    "ember-lantern": {idx("bark", 1): idx("roof", 2), idx("cloth", 1): idx("roof", 1), idx("roof", 3): idx("roof", 4),
                      idx("amber", 1): idx("amber", 3), idx("amber", 3): idx("gold", 3),
                      idx("gold", 3): idx("gold", 4), idx("gold", 4): idx("limewash", 6)},
}
BASE = {"golden-gloop": "gloop", "glimmer-nibbler": "frostnibbler", "ember-lantern": "lanternmoth"}
FROST, TIP = idx("limewash", 4), idx("limewash", 6)
OUTLINES = {idx("azure", 0), idx("void", 0), idx("post", 0), idx("gold", 0), idx("water", 1)}


def gem_facets(a):
    """As C4a: frost tuft tips go gold 4 and their stems gold 3; other limewash 4 (back patches, paws) go glass 3,
    which the remap then turns into the brightest ice."""
    out = a.copy()
    h, w = a.shape
    for y in range(h):
        for x in range(w):
            v = a[y, x]
            if v == TIP and y + 1 < h and a[y + 1, x] == FROST:
                out[y, x] = idx("gold", 4)
            elif v == FROST:
                out[y, x] = idx("gold", 3) if y > 0 and a[y - 1, x] == TIP else idx("glass", 3)
    return out


def sparkle(a, name, cell_h=16):
    """C4a rule (a plus on frames 0 and 2, frame 2 one px down and right, a dot on 1, off on 3), now with a dark
    ring under the plus arms where they fall on pale pixels, so the twinkle reads on light bodies too."""
    pale = {idx("gold", 3), idx("gold", 4), idx("water", 6), idx("water", 7), idx("limewash", 6)}
    ring = {"golden-gloop": idx("gold", 1), "glimmer-nibbler": idx("water", 4), "ember-lantern": idx("amber", 3)}[name]
    for r in range(a.shape[0] // cell_h):
        for f in range(3):
            cell = a[r * cell_h:(r + 1) * cell_h, f * N:(f + 1) * N]
            body = (cell != 0) & ~np.isin(cell, list(OUTLINES))
            by, bx = np.nonzero(body)
            tgt_y, tgt_x = by.min() + 3, bx.min() + 3
            d = (by - tgt_y) ** 2 + (bx - tgt_x) ** 2
            cy, cx = int(by[d.argmin()]), int(bx[d.argmin()])
            if f == 2:
                cy, cx = min(cy + 1, 15), min(cx + 1, 14)
            spots = [(cy, cx)] if f == 1 else [(cy, cx), (cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)]
            if f != 1:  # diagonal corners darken where pale, so the plus has an edge
                for y, x in ((cy - 1, cx - 1), (cy - 1, cx + 1), (cy + 1, cx - 1), (cy + 1, cx + 1)):
                    if 0 <= y < cell_h and 0 <= x < N and cell[y, x] in pale:
                        cell[y, x] = ring
            for y, x in spots:
                if 0 <= y < cell_h and 0 <= x < N and cell[y, x] != 0:
                    cell[y, x] = GLEAM


def rare(name):
    a = px.read_indexed(os.path.join(HERE, BASE[name] + ".png")).copy()
    if name == "glimmer-nibbler":
        a = gem_facets(a)
    src = a.copy()
    for k, v in REMAP[name].items():
        a[src == k] = v
    sparkle(a, name)
    return a


def main():
    px.write_indexed(burrmouse(), os.path.join(HERE, "burrmouse.png"))
    print("wrote burrmouse")
    for name in BASE:
        px.write_indexed(rare(name), os.path.join(HERE, f"{name}.png"))
        print("wrote", name)


if __name__ == "__main__":
    main()
