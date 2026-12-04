#!/usr/bin/env python3
"""tallgrass-seed: the farm's tall grass pictures (note 120 W2, package 14).

Writes tallgrass-a..c.png (16 x 16, anchored at the bottom centre) and the winter siblings
tallgrass-a..c-winter.png. A clump of upright and leaning blades, one pixel wide, taller and
denser than a meadow tuft. The spring pictures use the meadow ramp (so every season's land
palette recolours them, as the tufts); in home-winter that ramp is snow white, so the winter
siblings (ruling 6, package 34) are dark teal tufts (needle ramp) with frosted lilac tips (lawn).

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


N = lambda s: px.INDEX_OF[("needle", s)]


def draw_winter(seed):
    """Stardew's winter grass (note 120 ruling 6): a full rounded clump of many thin blades, body
    dark to mid teal (needle ramp), each blade's upper third a pale frosted lilac (lawn 0 and 1,
    a few lawn 3 highlights), a darker teal base. Blades are packed (neighbours may touch), a
    dome envelope with ragged tips."""
    rng = random.Random(seed)
    pic = np.zeros((H, W), np.uint8)
    blades = []
    for x in range(2, 14):
        t = (x - 7.5) / 6.0
        top = round(14.5 * (1 - t * t) ** 0.6 + rng.uniform(-1.6, 1.0))
        blades.append((x, max(5, min(15, top)), rng.choice((-1, 0, 0, 1))))
    for _ in range(10):  # a second, leaning rank fills the gaps and roughens the outline
        x = rng.randint(3, 12)
        t = (x - 7.5) / 6.0
        top = round(13 * (1 - t * t) ** 0.6 + rng.uniform(-2, 0.5))
        blades.append((x, max(4, min(15, top)), rng.choice((-2, -1, 1, 2))))
    for bx, h, lean in sorted(blades, key=lambda b: b[1]):
        for k in range(h):
            f = k / max(1, h - 1)
            x = bx + round(lean * f * f)
            y = H - 1 - k
            if not 0 <= x < W:
                continue
            if f < 0.2:
                step = 2 if (x + k) % 2 else 1
            elif f < 0.62:
                step = (3, 4, 3, 5)[(x * 3 + k) % 4]
            else:
                step = None
            if step is not None:
                pic[y, x] = N(step)
            else:  # the frosted upper third
                pic[y, x] = S(1) if (x + k) % 3 else S(0)
                if k == h - 1 and (x + h) % 2 == 0:
                    pic[y, x] = S(3)
    # a dark root line so the clump sits on the ground
    for x in range(CX - 5, CX + 5):
        if pic[H - 1, x]:
            pic[H - 1, x] = N(1)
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
