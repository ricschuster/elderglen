"""Seed only (the PNG is the source, ADR 0018): run once, then refine by hand with px.
Grass round (style target v10, note 117 "Next" item 4): the spring grass swatch's shape
pass. Version 9's swatch (legacy/swatch-seed.py, round 3) spread lit blade groups evenly,
so open grass read as even speckle. Here the light gathers in tufts:

- soft tufts (ragged ellipses, 5 to 11 px wide), a lit dome (U4) on the sunny top left,
  a cool contact shadow (U2) under the bottom right, and the lit blade tips (U5, one U6)
  clustered on the sunny rim, a few poking a pixel above it;
- tufts come in loose groups (2 to 4), placed where a smooth toroidal density field is
  high, so calm open patches (U3 with sparse U2 grain and a few dull U4 blades) lie
  between them;
- everything wraps on 64 px, and each tuft sits wholly inside one 16 px window, off its
  edge rows and columns (as round 3's blade groups), so any window pairing stays calm at
  the seam (`px wrap` under 1.5); compose moves the `full` windows off the grid.

    python3 terrain/legacy/grass-tuft-seed.py   (from art-source/, writes the swatch)
"""
import math
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import px  # noqa: E402

N = 64
OUT = os.path.join(HERE, "..", "grass-spring-swatch.png")


def smooth_field(rng, scale):
    """Toroidal smooth noise, mean 0, std 1 (as swatch-seed.py)."""
    w = np.array([[rng.gauss(0, 1) for _ in range(N)] for _ in range(N)])
    f = np.fft.fftfreq(N)
    fx, fy = np.meshgrid(f, f)
    k = np.exp(-(fx ** 2 + fy ** 2) * (scale ** 2) * 2 * math.pi ** 2)
    s = np.real(np.fft.ifft2(np.fft.fft2(w) * k))
    return (s - s.mean()) / (s.std() or 1)


def tdist(a, b):
    d = abs(a - b) % N
    return min(d, N - d)


def tuft(t, rng, cx, cy, rx, ry):
    """One tuft into t (steps, wraps). Light from the top left."""
    inside = {}
    for dy in range(-ry - 1, ry + 2):
        for dx in range(-rx - 1, rx + 2):
            e = (dx / rx) ** 2 + (dy / ry) ** 2 + rng.uniform(-0.18, 0.18)
            if e < 1.0:
                inside[(dx, dy)] = e
    # contact shadow first (under and right of the footprint), then the body over it
    for (dx, dy) in inside:
        for sx, sy in ((0, 1), (1, 1)):
            q = (dx + sx, dy + sy)
            if q not in inside and dy + sy > 0 and dx + sx > -rx * 0.6 and rng.random() < 0.8:
                t[(cy + q[1]) % N, (cx + q[0]) % N] = 2
    rim = []
    stroke = {dx: rng.random() < 0.6 for dx in range(-rx - 1, rx + 2)}  # blade columns
    for (dx, dy), e in inside.items():
        lit = -0.55 * dx / rx - 0.85 * dy / ry
        y, x = (cy + dy) % N, (cx + dx) % N
        if lit > 0.55 or (lit > 0.1 + rng.uniform(-0.1, 0.1) and stroke[dx]):
            t[y, x] = 4  # the lit dome, broken into upright blade strokes at its edge
        elif lit < -0.75 and rng.random() < 0.55:
            t[y, x] = 2  # the shaded underside, broken
        else:
            t[y, x] = 3
        if (dx, dy - 1) not in inside and dx <= rx * 0.5:
            rim.append((lit, dx, dy))
    # lit tips: clustered on the sunny rim, brightest toward the top left
    rim.sort(reverse=True)
    n = max(2, min(len(rim), int(rx * 0.9) + rng.randint(0, 1)))
    for k, (lit, dx, dy) in enumerate(rim[:n]):
        if rng.random() < 0.2 and k:
            continue
        y, x = (cy + dy) % N, (cx + dx) % N
        t[y, x] = 6 if k == 0 else 5
        if rng.random() < 0.45:  # a tip pokes one pixel above the rim, the rim below it lit
            t[(y - 1) % N, x] = 5
            t[y, x] = 4 if k else 5


GROUPS = 12


def grass(seed=1170):
    rng = random.Random(seed)
    t = np.full((N, N), 3, int)
    r = np.array([[rng.random() for _ in range(N)] for _ in range(N)])
    t[r < 0.035] = 2
    dens = smooth_field(rng, 5.5)
    # groups: centres where the density is high, kept apart (toroidal)
    groups, tries = [], 0
    while len(groups) < GROUPS and tries < 20000:
        tries += 1
        x, y = rng.randrange(N), rng.randrange(N)
        if dens[y, x] < 0.15:
            continue
        if all(tdist(x, gx) ** 2 + tdist(y, gy) ** 2 > 13 ** 2 for gx, gy in groups):
            groups.append((x, y))
    # a few dull blades in the open, U4 bodies with no lit tip (the calm patches)
    for _ in range(40):
        x, y = rng.randrange(N), rng.randrange(N)
        if dens[y, x] > -0.2 or not (1 <= x % 16 <= 13 and 3 <= y % 16 <= 14):
            continue
        lean = rng.choice((-1, 0, 1))
        t[y, x] = 2
        t[(y - 1) % N, x] = 4
        t[(y - 2) % N, (x + lean) % N] = 4
    tufts = []
    for gx, gy in groups:
        want, got = rng.randint(2, 4), 0
        for _ in range(200):
            if got == want:
                break
            cx = (gx + rng.randint(-7, 7)) % N
            cy = (gy + rng.randint(-5, 5)) % N
            rx, ry = rng.randint(3, 5), rng.randint(2, 3)
            # inside one window, off its edge rows and columns (shadow and tips included)
            if not (cx % 16 - rx >= 1 and cx % 16 + rx + 1 <= 14
                    and cy % 16 - ry - 2 >= 1 and cy % 16 + ry + 1 <= 14):
                continue
            tufts.append((cy, cx, rx, ry))
            got += 1
    for cy, cx, rx, ry in sorted(tufts):  # back to front: lower tufts overlap upper ones
        tuft(t, rng, cx % N, cy % N, rx, ry)
    tones = np.array([px.INDEX_OF[("turf", s)] for s in range(8)])
    return tones[t], t


if __name__ == "__main__":
    img, steps = grass()
    px.write_indexed(img, OUT)
    share = {s: round(float((steps == s).mean()), 3) for s in range(8) if (steps == s).any()}
    print("wrote", OUT, "step shares", share)
