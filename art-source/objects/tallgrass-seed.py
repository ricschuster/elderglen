#!/usr/bin/env python3
"""tallgrass-seed: the farm's tall grass pictures (note 120 W2, package 14).

Writes tallgrass-a..c.png (16 x 16, anchored at the bottom centre) and the winter siblings
tallgrass-a..c-winter.png. A clump of upright and leaning blades, one pixel wide, taller and
denser than a meadow tuft. The spring pictures use the meadow ramp (so every season's land
palette recolours them, as the tufts); in home-winter that ramp is snow white, so the winter
siblings are drawn on the leaf ramp's straw and tawny steps instead, with a little snow
(lawn ramp) on the bent tops and at the base.

Deterministic: fixed seeds. Rerun after changing the numbers, then `npm run art:export`.
"""
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

W, H, CX = 16, 16, 8
M = lambda s: px.INDEX_OF[("meadow", s)]
L = lambda s: px.INDEX_OF[("leaf", s)]
S = lambda s: px.INDEX_OF[("lawn", s)]


def blades(seed):
    """(base x, lean in px at the tip, height) for 9 to 11 blades, centre ones tallest."""
    rng = random.Random(seed)
    out = []
    n = rng.randint(9, 11)
    for i in range(n):
        t = (i + 0.5) / n * 2 - 1  # -1 .. 1 across the clump
        bx = CX + round(t * 2.2)
        h = round(15 - abs(t) * 4 + rng.uniform(-1.5, 1.5))
        lean = round(t * 5 + rng.uniform(-1, 1))
        lean = max(1 - bx, min(14 - bx, lean))
        lean = max(-5, min(5, lean))
        out.append((bx, lean, max(8, min(15, h))))
    return out


def winter_blades(seed):
    """Stiff dry straw: 13 to 16 thin blades from a tight base, spread by a straight lean, heights
    varied (a few short stubs), so the tips fan out as single pixels rather than a hand."""
    rng = random.Random(seed)
    out = []
    n = rng.randint(14, 17)
    for i in range(n):
        t = (i + 0.5) / n * 2 - 1
        bx = CX + round(t * 1.6)
        h = round(rng.uniform(5, 15.4) - abs(t) * 2)
        lean = round(t * 3.5 + rng.uniform(-3, 3))
        lean = max(1 - bx, min(14 - bx, lean))
        out.append((bx, max(-6, min(6, lean)), max(5, min(15, h))))
    return out


def draw_winter(seed):
    pic = np.zeros((H, W), np.uint8)
    for bx, lean, h in sorted(winter_blades(seed), key=lambda b: b[2]):
        for k in range(h):
            f = k / (h - 1)
            x = bx + round(lean * f)
            y = H - 1 - k
            if not 0 <= x < W:
                continue
            # keep blades thin above the base: skip a pixel that would touch a neighbour sideways
            if k >= 3 and (pic[y, x - 1] or pic[y, x + 1] if 0 < x < W - 1 else False):
                continue
            step = 4 if f < 0.45 else (5 if f < 0.85 else 6)
            if (bx + k) % 4 == 0:
                step -= 1
            pic[y, x] = L(step)
        tx, ty = bx + lean, H - h
        if pic[ty, tx] and (abs(lean) >= 3 or h >= 13):
            pic[ty, tx] = S(7)  # a lone pale pixel of snow on the tip
            if abs(lean) >= 4 and ty + 1 < H and pic[ty + 1, tx] == 0:
                pic[ty + 1, tx] = S(5)
    for x in range(CX - 3, CX + 4):
        if pic[H - 1, x]:
            pic[H - 1, x] = L(2) if x % 2 else S(6)
        elif abs(x - CX) < 3:
            pic[H - 1, x] = S(5)
        if abs(x - CX) < 3 and pic[H - 2, x] == 0 and x % 3 == 0:
            pic[H - 2, x] = S(7)
    return pic


def draw(seed, winter):
    if winter:
        return draw_winter(seed)
    pic = np.zeros((H, W), np.uint8)
    tops = []
    for bx, lean, h in sorted(blades(seed), key=lambda b: -abs(b[0] - CX)):
        for k in range(h):
            f = k / (h - 1)
            x = bx + round(lean * f * f)  # curves outward toward the tip
            y = H - 1 - k
            if not 0 <= x < W:
                continue
            if winter:
                step = 4 if f < 0.4 else (5 if f < 0.8 else 6)
                if (bx + k) % 4 == 0:
                    step -= 1
                pic[y, x] = L(step)
            else:
                step = 1 if f < 0.35 else 2
                if (bx * 3 + k) % 4 == 0:
                    step = 5 if f > 0.4 else 2  # a lit pixel on some blades
                pic[y, x] = M(step)
        tops.append((bx + round(lean), H - h, bx, lean, h))
    # a dark root line at the base, so the clump sits on the ground
    for x in range(CX - 3, CX + 4):
        if pic[H - 1, x]:
            pic[H - 1, x] = L(2) if winter else M(0)
    if winter:
        # snow on the bent tops (a pale pixel on and above the tip) and at the base
        for tx, ty, bx, lean, h in tops:
            if abs(lean) >= 3:
                pic[ty, tx] = S(7)
                if ty + 1 < H and pic[ty + 1, tx] == 0:
                    pic[ty + 1, tx] = S(5)
        for x in range(CX - 4, CX + 5):
            if pic[H - 1, x] == 0 and abs(x - CX) < 4:
                pic[H - 1, x] = S(5)
            elif pic[H - 1, x] and (x % 2 == 0):
                pic[H - 1, x] = S(6)
            if abs(x - CX) < 3 and pic[H - 2, x] == 0 and x % 3 == 0:
                pic[H - 2, x] = S(7)
    return pic


for name, seed in (("a", 11), ("b", 23), ("c", 37)):
    px.write_indexed(draw(seed, False), os.path.join(HERE, f"tallgrass-{name}.png"))
    px.write_indexed(draw(seed, True), os.path.join(HERE, f"tallgrass-{name}-winter.png"))
print("wrote tallgrass-a..c and -winter")
