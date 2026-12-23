#!/usr/bin/env python3
"""story-bridge-shape-pass: the hand pass over the King's bridge (note 143 A1).

Runs on top of story-bridge-seed.py's pictures and edits pixels by hand: the dressed tablet
with its carving in the north parapet (map tile 109, 60), cracks and chips in the flags, moss
tufts, daylight under the arch, the ring stones that still reach out from the broken stumps and
the big pieces lying in the river. After it the PNGs are the source. Run from art-source/:
    python3 objects/story-bridge-seed.py --force && python3 objects/story-bridge-shape-pass.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

I = px.INDEX_OF
# one letter a tone: 0..4 stone, abc leaf 1..3, W X Y water, S s snow, . leaves the pixel
TONE = {str(n): I[("stone", n)] for n in range(5)}
TONE.update(a=I[("leaf", 1)], b=I[("leaf", 2)], c=I[("leaf", 3)], d=I[("dirt", 1)],
            W=I[("water", 0)], X=I[("water", 1)], Y=I[("water", 3)], Z=I[("water", 5)],
            S=I[("lawn", 7)], s=I[("lawn", 6)])


def put(a, x, y, rows):
    for dy, row in enumerate(rows):
        for dx, c in enumerate(row):
            if c != "." and 0 <= y + dy < a.shape[0] and 0 <= x + dx < a.shape[1]:
                a[y + dy, x + dx] = 0 if c == "~" else TONE[c]


# The dressed tablet: pale, framed, a lamp and two lines of cut letters.
TABLET = [
    "000000000000000000",
    "044444444444444440",
    "043333333333333310",
    "043313011310103310",
    "043d13101011113310",
    "04d4d3010310111310",
    "043d33333333333310",
    "043113011013011310",
    "043313101113110310",
    "043333333333333310",
    "011111111111111110",
    "000000000000000000",
]
CRACKS = [
    (34, 27, ["1.......", ".12.....", "...1....", "...21...", ".....1.."]),
    (70, 40, ["....1", "...1.", ".21..", "1...."]),
    (121, 19, ["11......", "..1.....", "...11...", ".....2.."]),
    (150, 45, ["1...", ".1..", ".12.", "...1"]),
    (96, 52, ["111...", "...21."]),
    (55, 15, ["2...", "12..", "..1."]),
]
CHIPS = [(47, 37), (88, 25), (104, 38), (137, 50), (63, 50), (158, 24), (30, 50), (115, 49)]
TUFT_A = [".c.c.", "cbcbc", "abbba"]
TUFT_B = ["c..", "bcc", "aba"]
TUFTS = [(20, 13, TUFT_B), (58, 13, TUFT_A), (131, 13, TUFT_B), (167, 13, TUFT_A),
         (28, 59, TUFT_A), (101, 60, TUFT_B), (160, 59, TUFT_B), (44, 37, TUFT_B)]
# Fallen masonry, each a list of dressed stones lying tipped: (corners of the top face, top
# tone, how thick the side shows). Corners by hand, so every block keeps its straight edges.
FALLEN_RUN = [  # a length of the ring, three wedges still together, one end under water
    ([(61, 101), (70, 93), (76, 98), (67, 105)], 3, 4),
    ([(70, 93), (80, 90), (83, 96), (76, 98)], 4, 4),
    ([(80, 90), (91, 92), (89, 98), (83, 96)], 3, 4),
]
FALLEN_SLAB = [  # two coping stones of the parapet, one across the other
    ([(111, 75), (126, 70), (128, 75), (113, 80)], 4, 3),
    ([(118, 69), (124, 66), (131, 74), (125, 77)], 3, 3),
]


def inside(poly, x, y):
    hit = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def block(a, poly, tone, deep):
    """A squared stone: its top face, the side under it, a dark line round both."""
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    top = {(x, y) for y in range(min(ys), max(ys) + 1) for x in range(min(xs), max(xs) + 1)
           if inside(poly, x + 0.5, y + 0.5)}
    side = {(x, y + k) for x, y in top for k in range(1, deep + 1)} - top
    for x, y in side:
        a[y, x] = TONE[str(max(tone - 2, 1))]
    for x, y in top:
        lit = (x, y - 1) not in top or (x - 1, y) not in top
        a[y, x] = TONE[str(min(tone + 1, 4) if lit else tone)]
        if (x * 7 + y * 13) % 23 == 0 and not lit:
            a[y, x] = TONE[str(tone - 1)]
    whole = top | side
    for x, y in whole:
        if any(n not in whole for n in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))):
            a[y, x] = TONE["0"]
    for x, y in side:
        if (x, y - 1) in top:
            a[y, x] = TONE["1"]


def fallen(a, run):
    for poly, tone, deep in run:
        block(a, poly, tone, deep)
    xs = [x for p, _, _ in run for x, _ in p]
    foot = max(y + d for p, _, d in run for _, y in p)
    rip(a, min(xs), foot, max(xs) - min(xs))


def rip(a, x, foot, w):
    """Water breaking round a stone whose foot row is `foot`."""
    for dx in range(-3, w + 3):
        for dy, c, step in ((1, "Z", 3), (2, "X", 1), (3, "W", 2)):
            y, xx = foot + dy, x + dx
            if 0 <= y < a.shape[0] and 0 <= xx < a.shape[1] and not a[y, xx] and (dx * 5 + dy * 3 + x) % 7 < 7 - 2 * dy and (dx + dy) % step:
                a[y, xx] = TONE[c]


def flags(a, broken):
    stone = {TONE[str(n)] for n in range(5)}
    for x, y, rows in CRACKS:
        if broken and 34 < x + 4 < 156:
            continue
        put(a, x, y, rows)
    for x, y in CHIPS:
        if a[y, x] in stone:
            put(a, x, y, ["114", ".4."])
    for x, y, rows in TUFTS:
        if broken and 36 < x < 150:
            continue
        put(a, x, y, rows)
    # the middle of the way, worn pale by five hundred years of feet
    for y in range(28, 50):
        for x in range(a.shape[1]):
            if a[y, x] == TONE["3"] and (x + y * 3) % 7 == 0 and 33 < y < 45:
                a[y, x] = TONE["4"]


def daylight(a):
    """The far side seen under the arch: lighter water low down, ring shadow above it."""
    water = TONE["W"]
    for y in range(90, 108):
        half = int(40 * ((y - 88) / 20.0) ** 0.5)
        for x in range(96 - half, 96 + half):
            if a[y, x] != water:
                continue
            if y >= 102:
                a[y, x] = TONE["X"] if (x + 2 * y) % 13 < 11 else TONE["Y"]
            elif y >= 98 and (x + 2 * y) % 11 < 7:
                a[y, x] = TONE["X"]
            elif y >= 95 and (x + 3 * y) % 17 < 3:
                a[y, x] = TONE["X"]
    put(a, 74, 103, ["YYY..YY.....YYYY"])
    put(a, 106, 99, ["YY...YYY"])


def apply(a, state):
    a = a.copy()
    put(a, 16, 2, TABLET)
    flags(a, state == "broken")
    if state != "broken":
        daylight(a)
        return a
    fallen(a, FALLEN_SLAB)
    fallen(a, FALLEN_RUN)
    return a


def winter_extras(a, state):
    """Snow on the tablet's lip, the hanging stones and the fallen pieces."""
    put(a, 17, 1, ["SSSSSSSSSSSSSSSS"])
    if state == "broken":
        for x, y, w in ((71, 92, 8), (65, 97, 5), (83, 91, 6), (113, 74, 10), (120, 67, 5)):
            put(a, x, y, ["S" * w, ".s" + "S" * (w - 4)])
    return a


if __name__ == "__main__":
    for state in ("broken", "mended", "whole"):
        for winter in ("", "-winter"):
            path = os.path.join(HERE, f"story-bridge-{state}{winter}.png")
            a = apply(px.read_indexed(path), state)
            if winter:
                a = winter_extras(a, state)
            px.write_indexed(a, path)
    print("shape pass done: story-bridge-*.png")
