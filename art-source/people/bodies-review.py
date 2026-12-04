#!/usr/bin/env python3
"""bodies-review: review images of the ten bodies of note 121 (issue #1056 packages 2d and 2e).

Reads the layer strips in art-source/people/bodies/ (10 down idle cells, order of
bodies-seed.py) and the approved body in art-source/people/, and writes into
art-source/build/review/:

  bodies-lineup.png  the approved body, then the ten bodies, composited and recoloured to
                     the player's look, at 8x on the v10 grass colour, a ground line under
                     the feet and a label under each;
  bodies-skins.png   each people's male body in each of its skin tones
                     (src/content/skin-tones.json) at 4x, one row per people;
  bodies-ingame.png  a crop of the farm (from player-ingame.png) at 2x beside the lineup
                     at 2x on the same grass.

The recolour is src/core/body.ts lookTones and recolourPixels reimplemented: the ramp's
steps 0 to 5 take tone(base, mix[step]), skin with SKIN_MIX (base at step 4), the rest
with RAMP_MIX (base at step 3). Eye whites and pupils stay as drawn.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(HERE, ".."))
ROOT = os.path.abspath(os.path.join(SRC, ".."))
sys.path.insert(0, os.path.join(SRC, "tools"))
import px  # noqa: E402

OUT = os.path.join(SRC, "build", "review")
W, H = 16, 36
ORDER = ["hair-short-back", "body", "boots", "trousers", "shirt", "hair-short-front"]
RAMP = {"body": "skin", "boots": "wool", "trousers": "wool", "shirt": "cloth",
        "hair-short-front": "hair", "hair-short-back": "hair"}
LOOK = {"body": "#f0c8a0", "hair-short-front": "#6a4426", "hair-short-back": "#6a4426",
        "shirt": "#3f6fb8", "trousers": "#5a4a3a", "boots": "#4a3a2a"}
RAMP_MIX = [-0.72, -0.45, -0.22, 0.0, 0.22, 0.42]
SKIN_MIX = [-0.62, -0.42, -0.26, -0.12, 0.0, 0.2]
NAMES = [f"{p} {s}" for p in ("human", "elf", "wizard", "halfling", "dwarf") for s in "fm"]


def tone(hexc, f):
    c = [int(hexc[i:i + 2], 16) for i in (1, 3, 5)]
    to = [255, 250, 235] if f > 0 else [26, 16, 32]
    return tuple(round(v + (t - v) * abs(f)) for v, t in zip(c, to))


def rgba(layer, idx, look):
    out = px.to_rgba(idx).copy()
    ramp = RAMP[layer]
    mix = SKIN_MIX if ramp == "skin" else RAMP_MIX
    for step in range(6):
        i = px.INDEX_OF.get((ramp, step))
        if i is not None:
            out[idx == i, :3] = tone(look[layer], mix[step])
    return out


def over(dst, src):
    return np.where(src[..., 3:4] > 0, src, dst)


def stack(cells, look=LOOK):
    out = np.zeros((H, W, 4), np.uint8)
    for k in ORDER:
        out = over(out, rgba(k, cells[k], look))
    return out


def load():
    strips = {k: px.read_indexed(os.path.join(HERE, "bodies", f"{k}.png")) for k in ORDER}
    bodies = [{k: s[:, i * W:(i + 1) * W] for k, s in strips.items()} for i in range(10)]
    approved = {}
    for k in ORDER:  # the approved 16 by 32 cell, feet down in the 16 by 36 cell
        a = np.zeros((H, W), np.uint8)
        a[H - 32:] = px.read_indexed(os.path.join(HERE, f"{k}.png"))[0:32, 0:W]
        approved[k] = a
    return approved, bodies


def zoom(a, z):
    return a.repeat(z, 0).repeat(z, 1)


def flat(h, w, col):
    out = np.zeros((h, w, 4), np.uint8)
    out[:] = col
    return out


def paste(dst, src, x, y):
    h, w = src.shape[:2]
    dst[y:y + h, x:x + w] = over(dst[y:y + h, x:x + w], src)


def grass():
    return (*px.variant_palette("home")[px.INDEX_OF[("lawn", 4)]], 255)


def lineup(pics, labels, z, gap, label_h):
    g = grass()
    n = len(pics)
    w = n * (W * z + gap) + gap
    img = flat(H * z + 2 * gap + label_h, w, g)
    for i, p in enumerate(pics):
        paste(img, zoom(p, z), gap + i * (W * z + gap), gap)
    ground = gap + H * z
    img[ground:ground + max(1, z // 4), gap // 2:w - gap // 2] = (40, 52, 30, 255)
    im = Image.fromarray(img, "RGBA")
    if label_h:
        d = ImageDraw.Draw(im)
        for i, t in enumerate(labels):
            d.text((gap + i * (W * z + gap) + 4, ground + 8), t, fill=(250, 246, 230, 255))
    return im


def main():
    approved, bodies = load()
    os.makedirs(OUT, exist_ok=True)
    pics = [stack(approved)] + [stack(b) for b in bodies]
    labels = ["approved"] + NAMES
    lineup(pics, labels, 8, 16, 28).save(os.path.join(OUT, "bodies-lineup.png"))
    # skins: male of each people in each tone, 4x
    tones = json.load(open(os.path.join(ROOT, "src", "content", "skin-tones.json")))
    rows = []
    for j, people in enumerate(tones):
        b = bodies[2 * j + 1]
        pics = [stack(b, {**LOOK, "body": t}) for t in tones[people]]
        rows.append(lineup(pics, [people] + [""] * 7, 4, 8, 16))
    sk = Image.new("RGBA", (max(r.width for r in rows), sum(r.height for r in rows)))
    y = 0
    for r in rows:
        sk.paste(r, (0, y))
        y += r.height
    sk.save(os.path.join(OUT, "bodies-skins.png"))
    # in game: a farm crop at 2x (the 4x idle-down panel of player-ingame.png halved)
    shot = os.path.join(OUT, "player-ingame.png")
    lu = lineup(pics=[stack(b) for b in bodies], labels=[], z=2, gap=4, label_h=0)
    if os.path.exists(shot):
        crop = Image.open(shot).convert("RGBA").crop((0, 14, 256, 270))
        crop = crop.resize((128, 128), Image.NEAREST)
        out = Image.new("RGBA", (crop.width + lu.width + 8, max(crop.height, lu.height)),
                        (40, 36, 44, 255))
        out.paste(crop, (0, 0))
        out.paste(lu, (crop.width + 8, crop.height - lu.height - 22))
        out.save(os.path.join(OUT, "bodies-ingame.png"))
    print("wrote build/review/bodies-lineup.png, bodies-skins.png, bodies-ingame.png")


if __name__ == "__main__":
    main()
