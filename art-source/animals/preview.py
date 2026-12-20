#!/usr/bin/env python3
"""Animated previews of the animal sheets (note 140): preview.py --batch coop|barn.

Writes art-source/build/review/<a2-coop|a3-barn>-anim.gif (every sheet, a row per coat, every pose
cycling in place, 4x, 160 ms a frame) and <...>-walk.gif (each adult and young walking left to
right over a grass strip at 22 px a second, 100 ms frames, 4x, with the game's ground shadow).
The frame times are placeholders for the hook-up (A4).
"""
import os
import sys

import numpy as np
from PIL import Image

batch = "barn" if "--batch" in sys.argv and sys.argv[sys.argv.index("--batch") + 1] == "barn" else "coop"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import review as rv  # noqa: E402  (reads --batch itself)

Z = 4
CELL = rv.CELL
TAG = "a3-barn" if batch == "barn" else "a2-coop"
NAMES = []
for k in rv.KINDS:
    NAMES += [k, k + "-young"]
    if k == "sheep":
        NAMES.append("sheep-shorn")
ROWS = [(n, coat) for n in NAMES for coat in range(len(rv.COATS[n]))]  # one row per coat
POSES = [("walk down", 0, 0, 4, False), ("walk right", 1, 0, 4, False), ("walk up", 2, 0, 4, False),
         ("graze down", 3, 0, 2, False), ("graze right", 3, 2, 2, False), ("sleep", 4, 0, 2, False)]


def save(frames, name, ms):
    path = os.path.join(rv.OUT, name)
    ims = [Image.fromarray(f).convert("RGB") for f in frames]
    ims[0].save(path, save_all=True, append_images=ims[1:], duration=ms, loop=0)
    print("wrote", name, len(frames), "frames")


def anim():
    sheets = [rv.load(n, coat) for n, coat in ROWS]
    frames = []
    for t in range(4):
        W = len(POSES) * (CELL + 2) + 2
        img = rv.bg(W, len(ROWS) * (CELL + 2) + 2)
        for i, rgba in enumerate(sheets):
            for j, (_, r, c, n, _) in enumerate(POSES):
                rv.stand(img, rv.cell(rgba, r, c + t % n), 1 + j * (CELL + 2), 1 + i * (CELL + 2) + CELL - 1, CELL * 0.4)
        frames.append(rv.zoom(img, Z))
    save(frames, f"{TAG}-anim.gif", 160)


def walk():
    strip = 180
    sheets = [rv.load(n, coat) for n, coat in ROWS]
    rowh = CELL + 4
    nframes = int((strip + CELL) / 2.2) + 1
    frames = []
    for t in range(nframes):
        img = rv.bg(strip, len(ROWS) * rowh + 2)
        x = -CELL + 2.2 * t
        for i, rgba in enumerate(sheets):
            young = ROWS[i][0].endswith("-young")
            rv.stand(img, rv.cell(rgba, 1, (t // 2) % 4), int(round(x)), 2 + i * rowh + CELL, CELL * (0.3 if young else 0.4)) \
                if 0 <= int(round(x)) <= strip - CELL else _clip(img, rgba, x, i, rowh, young, t)
        frames.append(rv.zoom(img, Z))
    save(frames, f"{TAG}-walk.gif", 100)


def _clip(img, rgba, x, i, rowh, young, t):
    """Draw a sprite partly outside the strip by drawing on a wider canvas and cropping."""
    wide = np.zeros((rowh + 2, img.shape[1] + 2 * CELL, 4), np.uint8)
    wide[:] = (*rv.PAL_GROUND, 255) if hasattr(rv, "PAL_GROUND") else rv.bg(1, 1)[0, 0]
    rv.stand(wide, rv.cell(rgba, 1, (t // 2) % 4), int(round(x)) + CELL, CELL, CELL * (0.3 if young else 0.4))
    reg = img[2 + i * rowh - 0:2 + i * rowh + rowh + 2 - 2 + 0]
    crop = wide[:, CELL:CELL + img.shape[1]]
    y0 = i * rowh + 2 + 0 - 0
    h = min(crop.shape[0], img.shape[0] - y0)
    img[y0:y0 + h] = crop[:h]


if __name__ == "__main__":
    os.makedirs(rv.OUT, exist_ok=True)
    anim()
    walk()
