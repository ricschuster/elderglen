#!/usr/bin/env python3
"""sex-review: the ten bodies side by side, female beside male, in the same clothes and hair colour
(note 150, comment 3). Writes art-source/build/review/<name>.png: four directions at 8x, and with
--true a strip at one, two and three times the cell.

  python3 art-source/people/sex-review.py bodies-after [--hair short | --hair start] [--true]
  python3 art-source/people/sex-review.py hair-styles --styles short,bob [--bodies human-f,human-m]
"""
import argparse
import json
import os

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
WALK = os.path.join(HERE, "walk")
OUT = os.path.join(HERE, "..", "build", "review")
W, H = 16, 36
LOOK = {"body": "#f0c8a0", "hair": "#6a4426", "eyes": "#3a5a8a", "shirt": "#3f6fb8",
        "trousers": "#5a4a3a", "boots": "#4a3a2a"}
RAMP_MIX = [-0.72, -0.45, -0.22, 0.0, 0.22, 0.42]
SKIN_MIX = [-0.62, -0.42, -0.26, -0.12, 0.0, 0.2]
PEOPLES = ("human", "elf", "wizard", "halfling", "dwarf")
BODIES = [f"{p}-{s}" for p in PEOPLES for s in "fm"]
GRASS = (78, 143, 70, 255)


def tone(hexc, f):
    c = [int(hexc[i:i + 2], 16) for i in (1, 3, 5)]
    to = [255, 250, 235] if f > 0 else [26, 16, 32]
    return tuple(round(v + (t - v) * abs(f)) for v, t in zip(c, to))


def tones(body, layer):
    p = os.path.join(HERE, "..", "..", "art", "people", body, f"people-{body}-{layer}.json")
    with open(p) as f:
        j = json.load(f)
    return j.get("tones"), j.get("ramp")


def sheet(body, layer):
    im = Image.open(os.path.join(WALK, body, f"{layer}.png")).convert("RGBA")
    a = np.array(im)
    a[a[..., 3] == 0] = 0
    ts, ramp = tones(body, layer)
    if ts:
        colour = LOOK["hair" if layer.startswith("hair-") else layer]
        src = a.copy()
        for hexc, f in zip(ts, SKIN_MIX if ramp == "s" else RAMP_MIX):
            c = [int(hexc[i:i + 2], 16) for i in (1, 3, 5)]
            a[(src[..., :3] == c).all(-1) & (src[..., 3] > 0), :3] = tone(colour, f)
    return a


def person(body, hair, frame=0, hat=False):
    """The four directions of one frame: down, right, up, left."""
    out = np.zeros((108, 64, 4), np.uint8)
    layers = [f"hair-{hair}-back", "body", "eyes", "boots", "trousers", "shirt", f"hair-{hair}-front"]
    if hat:
        layers.append("hat")
    for k in layers:
        a = sheet(body, k)
        out = np.where(a[..., 3:4] > 0, a, out)
    cells = [out[r * H:(r + 1) * H, frame * W:(frame + 1) * W] for r in range(3)]
    return cells + [cells[1][:, ::-1]]


def paste(img, cell, x, y, k):
    c = Image.fromarray(cell).resize((W * k, H * k), Image.NEAREST)
    img.alpha_composite(c, (x, y))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("name")
    ap.add_argument("--hair", default="short", help="a style, or 'start' for the starting styles")
    ap.add_argument("--styles", help="a sheet of these styles instead, down and right")
    ap.add_argument("--bodies")
    ap.add_argument("--true", action="store_true")
    ap.add_argument("--hat", action="store_true")
    ap.add_argument("--walk", action="store_true", help="all four frames, a row a frame and direction")
    a = ap.parse_args()
    bodies = a.bodies.split(",") if a.bodies else BODIES
    os.makedirs(OUT, exist_ok=True)
    hair = lambda b: ("shoulder" if b.endswith("-f") else "short") if a.hair == "start" else a.hair
    if a.styles:
        styles = a.styles.split(",")
        k, per = 4, 6
        bw = len(bodies) * 2 * (W * k + 4) + 16
        rows = -(-len(styles) // per)
        img = Image.new("RGBA", (bw * per, rows * (H * k + 18)), GRASS)
        d = ImageDraw.Draw(img)
        for i, s in enumerate(styles):
            x0, y0 = i % per * bw + 8, i // per * (H * k + 18)
            d.text((x0, y0 + 2), s, fill="white")
            for j, b in enumerate(bodies):
                cells = person(b, s, hat=a.hat)
                for n in (0, 1):
                    paste(img, cells[n], x0 + (j * 2 + n) * (W * k + 4), y0 + 16, k)
    elif a.true:
        img = Image.new("RGBA", (len(bodies) * 60, 260), GRASS)
        y = 6
        for k in (1, 2, 3):
            for i, b in enumerate(bodies):
                paste(img, person(b, hair(b))[0], 6 + i * 60, y, k)
            y += H * k + 10
    else:
        k = 8
        frames = range(4) if a.walk else (0,)
        img = Image.new("RGBA", (len(bodies) * (W * k + 16), 20 + 4 * len(frames) * (H * k + 6)), GRASS)
        d = ImageDraw.Draw(img)
        for i, b in enumerate(bodies):
            x = 8 + i * (W * k + 16)
            d.text((x, 4), b, fill="white")
            for f in frames:
                for r, c in enumerate(person(b, hair(b), f, a.hat)):
                    paste(img, c, x, 20 + (r * len(frames) + f) * (H * k + 6), k)
    p = os.path.join(OUT, f"{a.name}.png")
    img.convert("RGB").save(p)
    print(p, img.size)


if __name__ == "__main__":
    main()
