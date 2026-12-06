# RETIRED (2026-12-06): WH1, superseded by mill-wheel-v2-seed.py (WH2); do not run.
"""mill-wheel-seed: the Brimmer sawmill's water wheel (note 126, WH1).

A separate animated piece for the map region `mill-wheel` (tile 56, 67, 3 by 3, in the river).
Each frame is 80 by 48: the 48 px wheel on the right (centre (56, 24), outer radius 22.5), and
a timber axle housing on the left that runs west to the sawmill's east wall (the lot's bank
column x 55 is the picture's x 16 to 31; the mound and eave of the sawmill draw over the housing's
west end). The picture's anchor is the region's bottom left corner (32, 47).

The seed draws the bare timber: eight paddles on a double rim, spokes, hub and axle cap, the
housing beam with its straps, bearing block, cap and two supports, two posts on stone footings
on the bank. Eight frames turn the wheel through 45 degrees, one paddle pitch, so
the loop is seamless; it turns counter clockwise (the bottom moves east with the river).
The shape pass (mill-wheel-shape-pass.py) adds the grain, the water line, splash and foam, and
the winter icicles and snow; it imports this module, so the drawing stays in one place.

Run from art-source/:   python3 objects/mill-wheel-seed.py
Once WH1b has run, set FROZEN = True: the PNGs are then the source and this script refuses to
write over them unless --force.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

FROZEN = True  # WH1b ran; the PNGs are the source now
FRAMES = 8
W, H = 80, 48
CX, CY = 56.0, 24.0
WL = 32  # the water line row
I = px.INDEX_OF


def put(a, x, y, r, s):
    if 0 <= x < W and 0 <= y < H:
        a[y, x] = I[(r, s)]


def rect(a, x0, y0, x1, y1, r, s):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(a, x, y, r, s)


def line(a, x0, y0, x1, y1, r, s, wd=1):
    n = max(abs(x1 - x0), abs(y1 - y0)) * 2 + 1
    for i in range(n + 1):
        t = i / n
        x = round(x0 + (x1 - x0) * t)
        y = round(y0 + (y1 - y0) * t)
        for w in range(wd):
            put(a, x + w, y, r, s)


def outline(a):
    add = []
    for y in range(H):
        for x in range(W):
            if a[y, x]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < W and 0 <= yy < H and a[yy, xx]:
                    add.append((x, y))
                    break
    for x, y in add:
        a[y, x] = I[("post", 0)]


def wheel(a, k):
    """The bare wheel at frame k: radial parts from polar tests at each pixel centre."""
    phase = k * 45.0 / FRAMES
    for y in range(H):
        for x in range(W):
            dx, dy = x + 0.5 - CX, y + 0.5 - CY
            r = math.hypot(dx, dy)
            if r > 22.6 or r < 0.01:
                continue
            ang = math.degrees(math.atan2(-dy, dx))
            off = ((ang - phase + 22.5) % 45.0) - 22.5
            perp = r * math.sin(math.radians(off))
            ln = (-dx * 0.6 - dy * 0.8) / r  # light from the upper left
            lit = 1 if ln > 0.35 else (-1 if ln < -0.35 else 0)
            part = None
            if r <= 2.4:
                part = ("stone", 3 if lit >= 0 else 2)
            elif r <= 5.2:
                part = ("bark", 4 if lit > 0 else (2 if lit < 0 else 3))
            elif 19.4 <= r <= 21.2 or 15.8 <= r <= 17.4:
                part = ("post", 3 if lit > 0 else (1 if lit < 0 else 2))
            elif r >= 17.0 and abs(perp) <= 1.7:
                edge = perp * (1 if ln >= 0 else -1)
                part = ("siding", 5 if (perp < -0.5 and lit >= 0) else (2 if perp > 0.6 else 4 - (lit < 0)))
                if r >= 21.6:
                    part = ("siding", 3 if lit >= 0 else 1)  # the end grain of the board
            elif 5.2 < r < 19.4 and abs(perp) <= 1.0:
                part = ("post", 3 if perp < 0 else 1)
            if part:
                put(a, x, y, *part)


def housing(a):
    # the cap: a shingle lip over the beam
    rect(a, 0, 17, 50, 18, "shingle", 4)
    rect(a, 0, 19, 50, 19, "shingle", 2)
    # the beam
    rect(a, 0, 20, 50, 27, "siding", 4)
    rect(a, 0, 20, 50, 20, "siding", 6)
    rect(a, 0, 26, 50, 27, "siding", 2)
    rect(a, 0, 27, 50, 27, "siding", 1)
    # straps and the bearing block
    for sx in (8, 22, 36):
        rect(a, sx, 20, sx + 1, 27, "stone", 2)
        put(a, sx, 20, "stone", 4)
    rect(a, 43, 15, 51, 31, "post", 2)
    rect(a, 43, 15, 51, 15, "post", 4)
    rect(a, 43, 15, 43, 31, "post", 3)
    rect(a, 51, 15, 51, 31, "post", 1)
    rect(a, 44, 14, 50, 14, "stone", 3)
    # supports: two footings on the bank
    rect(a, 18, 28, 23, 37, "post", 2)
    rect(a, 18, 28, 18, 37, "post", 3)
    rect(a, 16, 36, 25, 39, "stone", 3)
    rect(a, 16, 36, 25, 36, "stone", 4)
    rect(a, 16, 39, 25, 39, "stone", 1)
    rect(a, 27, 28, 31, 37, "post", 2)
    rect(a, 27, 28, 27, 37, "post", 3)
    rect(a, 31, 28, 31, 37, "post", 1)
    rect(a, 25, 36, 32, 39, "stone", 3)
    rect(a, 25, 36, 32, 36, "stone", 4)
    rect(a, 25, 39, 32, 39, "stone", 1)


def frame(k):
    a = np.zeros((H, W), np.uint8)
    housing(a)
    wheel(a, k)
    outline(a)
    return a


if __name__ == "__main__":
    for k in range(FRAMES):
        for suf in (".png", "-winter.png"):
            p = os.path.join(HERE, f"mill-wheel-{k}{suf}")
            if FROZEN and os.path.exists(p) and "--force" not in sys.argv:
                sys.exit(f"{p} exists; it is the source now (use --force to reseed)")
    for k in range(FRAMES):
        px.write_indexed(frame(k), os.path.join(HERE, f"mill-wheel-{k}.png"))
    print("wrote mill-wheel-0..%d" % (FRAMES - 1))
