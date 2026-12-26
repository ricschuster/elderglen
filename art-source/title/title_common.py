"""Shared pieces for the title art: colours, noise, dither and small drawing helpers.

Colours come from the home valley palette (art-source/palette/elderglen-home.gpl) by
ramp name and step, plus a few dawn colours for the sky and the haze.
"""

from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "art" / "title"


def load_ramps():
    ramps = {}
    path = ROOT / "art-source" / "palette" / "elderglen-home.gpl"
    for line in path.read_text().splitlines():
        parts = line.split()
        if len(parts) < 4 or not parts[0].isdigit():
            continue
        ramps.setdefault(parts[3], []).append(tuple(int(v) for v in parts[:3]))
    return ramps


RAMPS = load_ramps()


def ramp(name, *steps):
    return [RAMPS[name][s] for s in steps] if steps else list(RAMPS[name])


def rgb(text):
    return tuple(int(text[i : i + 2], 16) for i in (0, 2, 4))


BAYER = (
    np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5
) / 16


def bayer(h, w):
    return np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]


def smooth(t):
    return t * t * (3 - 2 * t)


def noise1(n, cell, seed, period=None):
    """Smooth value noise in -1..1 along n pixels."""
    rng = np.random.default_rng(seed)
    count = int(n / cell) + 3
    v = rng.uniform(-1, 1, count)
    if period:
        v[int(period / cell) :] = np.resize(v[: int(period / cell)], count)[
            int(period / cell) :
        ] * 0 + np.resize(v[: int(period / cell)], count - int(period / cell))
    x = np.arange(n) / cell
    i = x.astype(int)
    f = smooth(x - i)
    return v[i] * (1 - f) + v[i + 1] * f


def noise2(h, w, ch, cw, seed, wrap=False):
    """Smooth value noise in -1..1 over h by w pixels, cell ch by cw."""
    rng = np.random.default_rng(seed)
    gy, gx = int(h / ch) + 3, int(w / cw) + 3
    g = rng.uniform(-1, 1, (gy, gx))
    if wrap:
        k = round(w / cw)
        g[:, k:] = g[:, : gx - k]
    y, x = np.arange(h) / ch, np.arange(w) / cw
    iy, ix = y.astype(int), x.astype(int)
    fy, fx = smooth(y - iy)[:, None], smooth(x - ix)[None, :]
    a = g[np.ix_(iy, ix)] * (1 - fx) + g[np.ix_(iy, ix + 1)] * fx
    b = g[np.ix_(iy + 1, ix)] * (1 - fx) + g[np.ix_(iy + 1, ix + 1)] * fx
    return a * (1 - fy) + b * fy


def clean(idx, mask, rounds=1):
    """Give a lone pixel (no like neighbour on four sides) its left neighbour's step."""
    for _ in range(rounds):
        same = np.zeros(idx.shape, int)
        for axis, step in ((0, 1), (0, -1), (1, 1), (1, -1)):
            same += np.roll(idx, step, axis) == idx
        lone = (same == 0) & mask
        idx = np.where(lone, np.roll(idx, 1, 1), idx)
    return idx
