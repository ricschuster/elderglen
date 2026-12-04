#!/usr/bin/env python3
"""water-winter-seed: ice on the ponds (note 120 ruling 9, package 9).

Writes terrain/water-spring-winter.png (and its names file) from terrain/water-spring.png:
the winter sibling of the water dual grid source (the season sibling rule makes it
`<stem>-winter`; the awkward name is accepted). In every piece a band of ice lies along
the water's edge where it meets the bank: 2 or 3 px wide past the bank's dark outline
(water 0; the edge pieces hold only 4 px of water there, and must still meet open water), wavy on the open water side, body water 6, a pale rim of water 7 on its open
side, a few cracks (water 5), and a small floe broken off just beyond the band. The open
middle stays the dark navy of water 3. In home-winter water 5 to 7 are the pale ice steps.

Seamless: the distance to the bank is taken on the piece padded by its own border pixels
(a piece continues as its edge does), and the wave is zero on the piece's first and last
pixel, so two pieces that join as drawn still join. Cracks and floes stay off the border
pixels. The spring sheet's lily stamp (edge-*-v3, full-v3) is painted over with open
water: a frozen pond has no pads.

Deterministic: a fixed seed per piece name. Rerun after changing the numbers, then
`npm run art:export`.
"""
import os
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

SRC = os.path.join(HERE, "water-spring.png")
OUT = os.path.join(HERE, "water-spring-winter.png")
W0, W3, W5, W6, W7 = 112, 115, 117, 118, 119
WATER = list(range(112, 120))
PAD = 10
BASE = 2  # band width past the outline, 2 or 3 with the wave (the edge pieces hold 4)


def wave(rng):
    """A 16 long wave in -1.2..1.2 that is zero at both ends, smooth by averaging."""
    raw = rng.uniform(-2.6, 2.6, 16)
    raw[[0, 15]] = 0
    sm = raw.copy()
    sm[1:-1] = (raw[:-2] + 2 * raw[1:-1] + raw[2:]) / 4
    sm[[0, 1, 14, 15]] *= [0, 0.5, 0.5, 0]
    return sm


def piece(a, name):
    rng = np.random.default_rng(zlib.crc32(name.encode()) ^ 0xC01D)
    a = a.copy()
    # frozen pond: no lily stamp; any pixel that is not bank, water or clear is open water
    stamp = ~np.isin(a, [0, 8, 9, 10, 103] + WATER)
    a[stamp] = W3
    water = np.isin(a, WATER)
    h, w = a.shape
    if water.all():  # open water: a floe or two drifted off, in some variants only
        if name in ("full-v4", "full-v5", "full-v6"):
            for _ in range(2 if name == "full-v6" else 1):
                y, x = int(rng.integers(3, h - 5)), int(rng.integers(3, w - 6))
                a[y, x:x + 3], a[y + 1, x:x + 3] = W7, W6
                a[y + 1, x + 1] = W5
        return a
    if not water.any():
        return a
    p = np.pad(water, PAD, mode="edge")
    land = np.argwhere(~p)
    if not len(land):
        return a
    wx, wy = wave(rng), wave(rng)
    ys, xs = np.mgrid[0:h + 2 * PAD, 0:w + 2 * PAD]
    # nearest land vector per padded pixel
    d2 = ((ys[..., None] - land[:, 0]) ** 2 + (xs[..., None] - land[:, 1]) ** 2)
    k = d2.argmin(-1)
    dist = np.sqrt(d2.min(-1))
    ny, nx = land[k, 0] - ys, land[k, 1] - xs
    cx = np.clip(xs - PAD, 0, 15)
    cy = np.clip(ys - PAD, 0, 15)
    n = np.where(np.abs(ny) >= np.abs(nx), wx[cx], wy[cy])
    width = BASE + (n > 0.2)
    outline = np.pad(a == W0, PAD, mode="edge")
    band = p & ~outline & (dist <= width + 1.3)
    open_ = p & ~band & ~outline
    # rim: band pixels with an open water 4-neighbour
    nb = np.zeros_like(band)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nb |= np.roll(np.roll(open_, dy, 0), dx, 1)
    rim = band & nb
    s = (slice(PAD, PAD + h), slice(PAD, PAD + w))
    band, rim = band[s], rim[s]
    out = a.copy()
    out[band] = W6
    out[rim] = W7
    inner = np.zeros((h, w), bool)
    inner[2:-2, 2:-2] = True
    # cracks: short zigzag lines through the band body, off the border pixels
    body = band & ~rim & inner
    cand = np.argwhere(body)
    if len(cand):
        for _ in range(int(rng.integers(2, 5))):
            y, x = cand[rng.integers(len(cand))]
            dy, dx = [(1, 0), (0, 1)][int(rng.integers(2))]
            for _ in range(int(rng.integers(2, 4))):
                if not body[y, x]:
                    break
                out[y, x] = W5
                y, x = y + dy, x + dx
                if rng.integers(2):  # a sidestep, so the line zigzags across the band
                    y, x = y + dx, x + dy
    # a floe just beyond the band: a 3 by 2 blob (top row pale rim), clear water all round
    dd = np.where(water & ~band & (a != W0), dist[s], 0)
    ok = (dd > BASE + 2.5) & (dd < BASE + 7)
    ok[:3], ok[-3:], ok[:, :3], ok[:, -3:] = False, False, False, False
    spots = []
    for y, x in np.argwhere(ok):
        win = water[y - 2:y + 4, x - 2:x + 5] & ~band[y - 2:y + 4, x - 2:x + 5]
        if win.all() and x + 3 <= w - 3 and y + 2 <= h - 3:
            spots.append((y, x))
    if spots and rng.random() < 0.7:
        y, x = spots[rng.integers(len(spots))]
        out[y, x:x + 3] = W7
        out[y + 1, x:x + 3] = W6
        out[y + 1, x + 1] = W5 if rng.random() < 0.5 else W6
    return out


def main():
    idx, cell, names = px.read_sheet(SRC)
    cells = px.sheet_cells(idx, cell, names)
    out = np.zeros_like(idx)
    per_row = idx.shape[1] // cell[0]
    for i, n in enumerate(names):
        y, x = (i // per_row) * cell[1], (i % per_row) * cell[0]
        out[y:y + cell[1], x:x + cell[0]] = piece(cells[n], n)
    px.write_indexed(out.astype(np.uint8), OUT)
    with open(os.path.join(HERE, "water-spring.json")) as f:
        meta = f.read()
    with open(os.path.join(HERE, "water-spring-winter.json"), "w") as f:
        f.write(meta)


main()
