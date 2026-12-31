#!/usr/bin/env python3
"""rowboat-moored: the fisher's boat afloat (note 138, "The lake goes round the hut").

The approved beached rowboat without its sand, sat down in the water with a dark waterline and a
small ring, and a rope from its stern post to the mooring post on its right. Run from art-source/:
python3 scenery/rowboat-moored.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

I = px.INDEX_OF
W, H, DRAFT = 72, 34, 27  # the hull is under water from row DRAFT of the beached picture


def build(name, out_name, winter):
    old = px.read_indexed(os.path.join(HERE, name))
    hull = old[:DRAFT].copy()
    # No sand rides along: it lies on the hull's last rows.
    for y in range(22, DRAFT):
        for x in range(hull.shape[1]):
            if hull[y, x] and px.RAMP_OF[hull[y, x]] == "thatch":
                hull[y, x] = 0
    a = np.zeros((H, W), np.uint8)
    top = H - 3 - DRAFT
    a[top : top + DRAFT, : hull.shape[1]] = hull
    low = top + DRAFT  # the first row of water
    xs = np.flatnonzero(a[low - 1])
    left, right = xs[0], xs[-1]

    def put(x, y, r, s):
        if 0 <= x < W and 0 <= y < H:
            a[y, x] = I[(r, s)]

    for x in range(left, right + 1):
        put(x, low, "azure", 2)  # the dark waterline
        if x % 7 not in (0, 1):
            put(x, low + 1, "water", 4)
    for x, y, s in ((-4, 0, 4), (-3, 0, 5), (-2, 0, 6), (-1, 0, 5), (1, -1, 5), (2, -1, 6), (3, -1, 4)):
        put((left if x < 0 else right) + x, low + y, "water", s)  # the ring's ends
    for x in range(left + 3, right - 2, 9):
        put(x, low + 2, "water", 6)
        put(x + 1, low + 2, "water", 5)
    # The rope: from the stern post, sagging, up to the mooring post.
    sx, sy = 59, top + 13
    ex, ey = W - 3, top + 14
    for k in range(ex - sx + 1):
        t = k / (ex - sx)
        y = int(round(sy + (ey - sy) * t + 5 * 4 * t * (1 - t)))
        put(sx + k, y, "thatch", 5)
        put(sx + k, y + 1, "post", 2)
    px.write_indexed(a, os.path.join(HERE, out_name))


build("rowboat-beached.png", "rowboat-moored.png", False)
build("rowboat-beached-winter.png", "rowboat-moored-winter.png", True)
