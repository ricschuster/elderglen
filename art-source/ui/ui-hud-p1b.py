#!/usr/bin/env python3
"""ui-hud-p1b: the shape pass on the HUD's top right (note 124, package P1b).

Records the px edits of 2026-12-05 so they can be read back:
  * ui-dial-big: the day sky was a pale blob round the sun (azure 4 inside an ellipse), which
    read as a wedge at the lower left. The sky is now a gradient by row on both halves (day:
    azure 2 at the top, 3 in the middle, 4 at the horizon; night: azure 0 at the top, 1 below),
    each band joined by a one pixel checker row. Sun, moon, stars and the rim are untouched.
  * ui-season-spring, -summer, -fall, -winter: 11 by 11 icons that replace the shapes drawn in
    code, on the kit palette (a sprout, a sunflower head, a leaf, a snowflake).

The dial edit reads the PNG and rewrites only sky pixels by rule (running it twice changes
nothing more). Frozen after the pass: the PNGs are the source, later edits are by hand.

    python3 art-source/ui/ui-hud-p1b.py
"""
import importlib.util
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

spec = importlib.util.spec_from_file_location("ui_seed", os.path.join(HERE, "ui-seed.py"))
seed = importlib.util.module_from_spec(spec)
spec.loader.exec_module(seed)
Pic, g = seed.Pic, seed.g


def az(k):
    return ("azure", k)


def sky_dial():
    path = os.path.join(HERE, "ui-dial-big.png")
    a = px.read_indexed(path)
    ramp = {px.INDEX_OF[("azure", k)]: k for k in range(5)}
    star = px.INDEX_OF[("azure", 2)]
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            v = int(a[y, x])
            if v not in ramp:
                continue
            odd = (x + y) % 2 == 1
            if x < 13:  # day
                if y <= 6:
                    k = 2
                elif y == 7:
                    k = 3 if odd else 2
                elif y <= 19:
                    k = 3
                elif y == 20:
                    k = 4 if odd else 3
                else:
                    k = 4
            else:  # night; keep the stars (azure 2) and the moon's shadow as they are
                if v == star:
                    continue
                k = 0 if y <= 6 else (1 if y > 7 or odd else 0)
            a[y, x] = px.INDEX_OF[("azure", k)]
    px.write_indexed(a, path)


def grid(rows, key):
    p = Pic(11, 11)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != ".":
                p.set(x, y, key[ch])
    return p


def spring():
    key = {"o": ("meadow", 0), "L": ("meadow", 4), "l": ("meadow", 5), "d": ("meadow", 3),
           "s": ("meadow", 2), "B": ("bark", 3), "b": ("bark", 2)}
    return grid([
        "...........",
        ".ooo...ooo.",
        "oLLLo.oLLLo",
        "oLlLLoLLdLo",
        ".oLLLsLLdo.",
        "..ooosooo..",
        ".....s.....",
        ".....s.....",
        "...oBBBBo..",
        "..oBBBBbbo.",
        ".ooooooooo.",
    ], key).idx


def summer():
    p = Pic(11, 11)
    cx = cy = 5.0
    for y in range(11):
        for x in range(11):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            r = 4.7 + 0.9 * math.cos(8 * math.atan2(dy, dx))
            if d <= 2.3:
                p.set(x, y, ("amber", 1) if dx + dy > 0 else ("amber", 2))
            elif d <= r - 1.0:
                p.set(x, y, g(4) if dx + dy < -1 else (g(2) if dx + dy > 2 else g(3)))
            elif d <= r:
                p.set(x, y, g(0))
    p.set(5, 5, ("bark", 1))
    return p.idx


def fall():
    p = Pic(11, 11)
    # a pointed oval on the diagonal, stem at the lower left
    for y in range(11):
        for x in range(11):
            u = ((x - 6.0) + (6.0 - y)) / math.sqrt(2)  # along the axis, up right
            v = ((x - 6.0) - (6.0 - y)) / math.sqrt(2)
            e = (u / 5.2) ** 2 + (v / 3.0 + 0.0) ** 2
            if e <= 1.0:
                inner = e <= 0.55
                p.set(x, y, ("amber", 3) if inner else ("amber", 0))
                if inner and v > 0.7:
                    p.set(x, y, ("amber", 2))
                if inner and v < -1.2:
                    p.set(x, y, ("amber", 4))
    for i in range(0, 7):  # the vein, lower left to upper right
        p.set(2 + i, 8 - i, ("amber", 1))
    for xy in ((1, 9), (0, 10)):
        p.set(*xy, ("bark", 2))
    return p.idx


def winter():
    p = Pic(11, 11)
    for i in range(1, 10):
        p.set(5, i, az(2))
        p.set(i, 5, az(2))
    for i in range(2, 9):
        p.set(i, i, az(3))
        p.set(i, 10 - i, az(3))
    for x, y in ((4, 1), (6, 1), (4, 9), (6, 9), (1, 4), (1, 6), (9, 4), (9, 6)):
        p.set(x, y, az(2))
    for x, y in ((5, 0), (5, 10), (0, 5), (10, 5)):
        p.set(x, y, az(3))
    for x, y in ((4, 5), (6, 5), (5, 4), (5, 6), (5, 5)):
        p.set(x, y, az(4))
    return p.idx


PIECES = {"ui-season-spring": spring, "ui-season-summer": summer,
          "ui-season-fall": fall, "ui-season-winter": winter}

if __name__ == "__main__":
    sky_dial()
    for k, f in PIECES.items():
        px.write_indexed(f(), os.path.join(HERE, k + ".png"))
    print("wrote the dial sky and", ", ".join(PIECES))
