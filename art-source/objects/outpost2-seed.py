#!/usr/bin/env python3
"""outpost2-seed: the Outpost at standing-room size with a taller tower (note 126, OU2).

Ruling 6 of note 126 (sizes): "the Outpost bigger, with a taller tower"; rooms plainly taller
than a person (about 31 px). Reads the shape passed OU1b pictures (outpost-ou1b.png and
outpost-ou1b-winter.png, 192 by 168, the owner's approved look) and redraws them 192 wide (the 12
tile lot, door x 104, unchanged) and 224 tall by inserting whole stone courses (period 7 rows),
never scaling:
  - the wall grows 14 rows (about 64 px of wall under the eave, was 50): fresh courses above the
    news board and the lantern, the door and the lookout window stretched by two courses;
  - the tower grows 56 rows (about 181 px of shaft, was 125): two courses above the top arrow
    slit and two above the foot.
Winter is the same insertion on the winter picture. Anchor: the door's foot (104, 223).
Writes objects/outpost.png and objects/outpost-winter.png. The shape pass OU2b follows and
freezes this script. Run from art-source/:
    python3 objects/outpost2-seed.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

FROZEN = False
for _s in (".png", "-winter.png"):
    if FROZEN and os.path.exists(os.path.join(HERE, "outpost" + _s)) and "--force" not in sys.argv:
        sys.exit(f"outpost{_s} exists; it is the source now (use --force to reseed)")

H0, W = 168, 192
PAD = 42  # empty rows above the building columns (the tower is taller than the roof)
H2 = H0 + 56
# column groups (x0, x1 inclusive): the old row before which two courses (14 rows) are repeated.
# Each repeat copies the 14 rows just above the row (period 7 courses, so the join is seamless).
WINDOW = (124, 152)
DOOR = (84, 123)
TOWER = (153, 191)
BOARD = (26, 68)
TILE_COLS = (21, 29)  # plain wall strip left of the board, tiled sideways for fresh courses


def column(a, x, ins):
    """Old column x with 14 row repeats before each old row in ins (a list of (row, copies))."""
    out = []
    prev = 0
    for r, n in ins:
        out.append(a[prev:r, x])
        for _ in range(n):
            out.append(a[r - 14 : r, x])
        prev = r
    out.append(a[prev:, x])
    return np.concatenate(out)


def fresh(a, x, r):
    """A row of a fresh wall course for column x (r in 0..13: mortar + six, mortar + six)."""
    c0, c1 = TILE_COLS
    w = c1 - c0 + 1
    off = 4 if r >= 7 else 0
    return a[120 + r, c0 + (x - 30 + off) % w] if x >= 30 else a[120 + r, x]


def grow(a):
    out = np.zeros((H2, W), a.dtype)
    for x in range(W):
        if x >= TOWER[0]:
            col = column(a, x, [(58, 2), (149, 2)])
            out[:, x] = col
            continue
        if DOOR[0] <= x <= DOOR[1]:
            col = column(a, x, [(156, 1)])
        elif WINDOW[0] <= x <= WINDOW[1]:
            col = column(a, x, [(149, 1)])
        else:
            # left wall, board and lantern: fresh courses
            board = BOARD[0] <= x <= BOARD[1]
            at = 114 if board else 120
            col = np.concatenate([a[:at, x], np.array([fresh(a, x, r) for r in range(14)], a.dtype), a[at:, x]])
            if board:
                # the eave's shadow stays on the first rows of the fresh wall under the roof
                for r in (0, 1):
                    v = col[at + r]
                    if v and px.RAMP_OF[v] == "stone":
                        col[at + r] = px.INDEX_OF[("stone", max(1, px.STEP_OF[v] - 1 - (r == 0)))]
        assert len(col) == H0 + 14, (x, len(col))
        out[PAD:, x] = col
    # x 149 to 152: the tower's parapet overhang (top) and the roof's end (below)
    for x in range(149, 153):
        t = column(a, x, [(58, 2), (149, 2)])
        out[:100, x] = t[:100]
    return out


for suffix in ("", "-winter"):
    old = px.read_indexed(os.path.join(HERE, f"outpost-ou1b{suffix}.png"))
    assert old.shape == (H0, W), old.shape
    new = grow(old)
    px.write_indexed(new, os.path.join(HERE, f"outpost{suffix}.png"))
    print("wrote outpost" + suffix, new.shape)
