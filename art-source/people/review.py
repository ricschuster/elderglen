#!/usr/bin/env python3
"""review: the player body's review images (issue #1056 package 3), rerunnable.

Reads the layer PNGs in art-source/people/, stacks them back to front, recolours each
recolourable layer to the player's look (src/scenes/art-people.ts PLAYER_LOOK) by
mapping its ramp's steps 0 to 5 to tones of the look colour, and writes into
art-source/build/review/:

  player-body.png  (a) every frame of the full stack at 8x on a flat v10 grass colour,
                   rows down, right, left (the right row mirrored), up, and a fifth
                   column: the idle frame with the hat on; (b) the down idle
                   frame at 8x beside objects/villager.png at 8x; (c) each layer alone,
                   down idle, at 4x.
  player-walk.gif  the four directions walking at 4x, 100 ms a frame (WALK_FRAME_MS).

The recolour here is a stand in for the game's (package 4): step `base` of the ramp
takes the look colour, darker steps mix toward a dark plum and lighter ones toward a
warm white, as art-people.ts tone() does.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(SRC, "tools"))
import px  # noqa: E402

OUT = os.path.join(SRC, "build", "review")
W, H = 16, 32
ORDER = ["hair-short-back", "body", "boots", "trousers", "shirt", "hair-short-front", "hat"]
RAMP = {"body": "skin", "boots": "wool", "trousers": "wool", "shirt": "cloth",
        "hair-short-front": "hair", "hair-short-back": "hair"}
PLAYER = {"body": "#f0c8a0", "hair-short-front": "#6a4426", "hair-short-back": "#6a4426",
          "shirt": "#3f6fb8", "trousers": "#5a4a3a", "boots": "#4a3a2a"}
# Mix per step 0 to 5 (negative toward plum, positive toward warm white); the skin's
# body tone sits a step higher on its ramp (s4), so its table is shifted.
MIX = [-0.72, -0.45, -0.22, 0.0, 0.22, 0.42]
SKIN_MIX = [-0.62, -0.42, -0.26, -0.12, 0.0, 0.2]


def tone(hexc, f):
    c = [int(hexc[i:i + 2], 16) for i in (1, 3, 5)]
    to = [255, 250, 235] if f > 0 else [26, 16, 32]
    return tuple(round(v + (t - v) * abs(f)) for v, t in zip(c, to))


def rgba(layer, idx, look=True):
    """A layer's index array as RGBA, its ramp recoloured to the look colour."""
    out = px.to_rgba(idx).copy()
    if not look or layer not in RAMP:
        return out
    ramp = RAMP[layer]
    mix = SKIN_MIX if ramp == "skin" else MIX
    for step in range(6):
        i = px.INDEX_OF.get((ramp, step))
        if i is not None:
            out[idx == i, :3] = tone(PLAYER[layer], mix[step])
    return out


def over(dst, src):
    a = src[..., 3:4] > 0
    return np.where(a, src, dst)


def load():
    return {k: px.read_indexed(os.path.join(HERE, f"{k}.png")) for k in ORDER}


def cell(sheet, row, col):
    return sheet[row * H:(row + 1) * H, col * W:(col + 1) * W]


def stack(layers, row, col, mirror=False, look=True, hat=False):
    """The look's stack; the player wears no hat, so the hat only when asked."""
    out = np.zeros((H, W, 4), np.uint8)
    for k in ORDER if hat else ORDER[:-1]:
        out = over(out, rgba(k, cell(layers[k], row, col), look))
    return out[:, ::-1] if mirror else out


def zoom(a, z):
    return a.repeat(z, 0).repeat(z, 1)


def grass():
    pal = px.variant_palette("home")
    return (*pal[px.INDEX_OF[("lawn", 4)]], 255)


def flat(h, w, col):
    out = np.zeros((h, w, 4), np.uint8)
    out[:] = col
    return out


def paste(dst, src, x, y):
    h, w = src.shape[:2]
    dst[y:y + h, x:x + w] = over(dst[y:y + h, x:x + w], src)


def main():
    layers = load()
    g = grass()
    gap = 8
    # (a) 4 rows (down, right, left, up) by 4 frames at 8x, then idle with the hat
    rows = [(0, False), (1, False), (1, True), (2, False)]
    aw, ah = 5 * (W * 8 + gap) + gap, 4 * (H * 8 + gap) + gap
    a = flat(ah, aw, g)
    for r, (row, mir) in enumerate(rows):
        for f in range(4):
            paste(a, zoom(stack(layers, row, f, mir), 8), gap + f * (W * 8 + gap),
                  gap + r * (H * 8 + gap))
        paste(a, zoom(stack(layers, row, 0, mir, hat=True), 8), gap + 4 * (W * 8 + gap),
              gap + r * (H * 8 + gap))
    # (b) down idle beside the villager, 8x
    vil = px.to_rgba(px.read_indexed(os.path.join(SRC, "objects", "villager.png")))
    b = flat(H * 8 + 2 * gap, 2 * W * 8 + 3 * gap, g)
    paste(b, zoom(stack(layers, 0, 0), 8), gap, gap)
    paste(b, zoom(vil, 8), 2 * gap + W * 8, gap)
    # (c) each layer alone, down idle, 4x, base palette (unrecoloured) above recoloured
    n = len(ORDER)
    c = flat(2 * (H * 4 + gap) + gap, n * (W * 4 + gap) + gap, g)
    for i, k in enumerate(ORDER):
        x = gap + i * (W * 4 + gap)
        paste(c, zoom(rgba(k, cell(layers[k], 0, 0), look=False), 4), x, gap)
        paste(c, zoom(rgba(k, cell(layers[k], 0, 0)), 4), x, 2 * gap + H * 4)
    width = max(aw, b.shape[1] + c.shape[1] + gap)
    sheet = flat(ah + max(b.shape[0], c.shape[0]), width, (40, 36, 44, 255))
    sheet[:ah, :aw] = a
    sheet[ah:ah + b.shape[0], :b.shape[1]] = b
    sheet[ah:ah + c.shape[0], b.shape[1] + gap:b.shape[1] + gap + c.shape[1]] = c
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray(sheet, "RGBA").save(os.path.join(OUT, "player-body.png"))
    # the walk: down, right, left, up side by side, 4x
    frames = []
    for f in range(4):
        fr = flat(H * 4 + 2 * gap, 4 * (W * 4 + gap) + gap, g)
        for i, (row, mir) in enumerate([(0, False), (1, False), (1, True), (2, False)]):
            paste(fr, zoom(stack(layers, row, f, mir), 4), gap + i * (W * 4 + gap), gap)
        frames.append(Image.fromarray(fr, "RGBA").convert("RGB"))
    frames[0].save(os.path.join(OUT, "player-walk.gif"), save_all=True,
                   append_images=frames[1:], duration=100, loop=0)
    print("wrote build/review/player-body.png and player-walk.gif")


if __name__ == "__main__":
    main()
