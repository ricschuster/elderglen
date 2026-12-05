#!/usr/bin/env python3
"""Render art-source/build/review/pets-4x.png and pets-walk.gif for the pet sheets."""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

KINDS = ["cat", "dog", "fox", "beaver"]
Z = 4
OUT = os.path.join(HERE, "..", "build", "review")


def hexrgb(h):
    n = int(h[1:], 16)
    return (n >> 16 & 255, n >> 8 & 255, n & 255)


def tone(rgb, f):
    to = (255, 250, 235) if f > 0 else (26, 16, 32)
    a = abs(f)
    return tuple(round(v + (t - v) * a) for v, t in zip(rgb, to))


MIX = [-0.72, -0.45, -0.22, 0.0, 0.22, 0.42]


def coat_rgba(idx, hexcol):
    """Recolour the wool ramp step for step, as src/core/body.ts does."""
    rgba = px.to_rgba(idx)
    base = hexrgb(hexcol)
    for s in range(6):
        src = px.PAL[px.INDEX_OF[("wool", s)]]
        rgba[idx == px.INDEX_OF[("wool", s)], :3] = tone(base, MIX[s])
    return rgba


def bg_arr(w, h):
    return np.full((h, w, 4), (*px.PAL[px.INDEX_OF[("turf", 3)]], 255), np.uint8)


def cells(kind, coat):
    idx = px.read_indexed(os.path.join(HERE, f"{kind}.png"))
    coats = json.load(open(os.path.join(ROOT, "src/content/pet-coats.json")))[kind]
    return idx, coats[coat]


def frame_img(idx, hexcol, r, c, mirror=False):
    cell = idx[r * 16:(r + 1) * 16, c * 16:(c + 1) * 16]
    img = bg_arr(16, 16)
    rgba = coat_rgba(cell, hexcol)
    m = cell > 0
    img[m] = rgba[m]
    if mirror:
        img = img[:, ::-1]
    return img


def zoom(a):
    return np.array(Image.fromarray(np.ascontiguousarray(a)).resize((a.shape[1] * Z, a.shape[0] * Z), Image.NEAREST))


def main():
    os.makedirs(OUT, exist_ok=True)
    # one block per kind: 3 coats side by side; each coat 4 columns wide (down, right rows),
    # then the sit down, sit right, sleep, breathe row
    blocks = []
    for kind in KINDS:
        cols = []
        for coat in range(3):
            idx, col = cells(kind, coat)
            rows = [np.concatenate([frame_img(idx, col, r, c) for c in range(4)], 1) for r in (0, 1, 2)]
            sit = np.concatenate([frame_img(idx, col, 3, c) for c in range(3)] + [frame_img(idx, col, 4, 0)], 1)
            cols.append(np.concatenate(rows + [sit], 0))
            cols.append(bg_arr(4, 64))
        blocks.append(np.concatenate(cols, 1))
        blocks.append(bg_arr(blocks[-1].shape[1], 4))
    big = np.concatenate(blocks, 0)
    Image.fromarray(zoom(big)).save(os.path.join(OUT, "pets-4x.png"))
    # gif: each kind walking right and down (coat 0)
    frames = []
    for f in range(8):
        parts = []
        for kind in KINDS:
            idx, col = cells(kind, 0)
            parts.append(frame_img(idx, col, 1, f % 4))
            parts.append(frame_img(idx, col, 0, f % 4))
        frames.append(Image.fromarray(zoom(np.concatenate(parts, 1))).convert("RGB"))
    frames[0].save(os.path.join(OUT, "pets-walk.gif"), save_all=True, append_images=frames[1:],
                   duration=180, loop=0)
    print("wrote pets-4x.png and pets-walk.gif")


if __name__ == "__main__":
    main()
