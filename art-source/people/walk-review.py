#!/usr/bin/env python3
"""walk-review: review images of the walk sheets of the ten bodies (note 121, issue #1056, 3a, 3b).

Reads art-source/people/walk/<people>-<f|m>/ (or --src) and writes into
art-source/build/review/:

  walk-down-up-4x.png  each body as a block of two rows, down and up, frames 0 to 3, layers
                       stacked and recoloured to the player's look (bodies-review.py), 4x on
                       the v10 grass colour, labelled; peoples across, female over male;
  walk-down-ten.gif    all ten side by side walking down, 4x, 100 ms a frame, on the grass;
  walk-right-4x.png    the right row of each body, frames 0 to 3, layers stacked, 4x,
                       labelled; peoples across, female over male;
  walk-right-ten.gif   all ten side by side walking right, 4x, 100 ms a frame.
"""
import argparse
import importlib.util
import os

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(HERE, ".."))
OUT = os.path.join(SRC, "build", "review")
_spec = importlib.util.spec_from_file_location("bodies_review",
                                               os.path.join(HERE, "bodies-review.py"))
br = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(br)
px = br.px

W, H, Z = 16, 36, 4
PEOPLES = ["human", "elf", "wizard", "halfling", "dwarf"]
ROWS = {"down": 0, "up": 2}


def load(src, name):
    return {k: px.read_indexed(os.path.join(src, name, f"{k}.png")) for k in br.ORDER}


def cell(sheet, r, f):
    return br.stack({k: v[r * H:(r + 1) * H, f * W:(f + 1) * W] for k, v in sheet.items()})


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--src", default=os.path.join(HERE, "walk"))
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    g = br.grass()
    gap, label = 12, 16
    bw, bh = 4 * (W * Z + 2), 2 * (H * Z + 2) + label
    img = br.flat(2 * (bh + gap) + gap, 5 * (bw + gap) + gap, g)
    labels = []
    sheets = {}
    for i, people in enumerate(PEOPLES):
        for j, sex in enumerate("fm"):
            name = f"{people}-{sex}"
            sheets[name] = load(a.src, name)
            x0, y0 = gap + i * (bw + gap), gap + j * (bh + gap)
            for rr, r in enumerate(ROWS.values()):
                for f in range(4):
                    br.paste(img, br.zoom(cell(sheets[name], r, f), Z),
                             x0 + f * (W * Z + 2), y0 + rr * (H * Z + 2))
            labels.append((x0, y0 + 2 * (H * Z + 2), f"{people} {sex}: down, up, 0 to 3"))
    im = Image.fromarray(img, "RGBA")
    d = ImageDraw.Draw(im)
    for x, y, t in labels:
        d.text((x + 2, y + 2), t, fill=(250, 246, 230, 255))
    im.save(os.path.join(OUT, "walk-down-up-4x.png"))
    frames = []
    names = [f"{p}-{s}" for p in PEOPLES for s in "fm"]
    for f in range(4):
        fr = br.flat(H * Z + 2 * gap, len(names) * (W * Z + gap) + gap, g)
        for i, n in enumerate(names):
            br.paste(fr, br.zoom(cell(sheets[n], 0, f), Z), gap + i * (W * Z + gap), gap)
        frames.append(Image.fromarray(fr, "RGBA").convert("RGB"))
    frames[0].save(os.path.join(OUT, "walk-down-ten.gif"), save_all=True,
                   append_images=frames[1:], duration=100, loop=0)
    # the right row
    rh = H * Z + 2 + label
    img = br.flat(2 * (rh + gap) + gap, 5 * (bw + gap) + gap, g)
    labels = []
    for i, people in enumerate(PEOPLES):
        for j, sex in enumerate("fm"):
            name = f"{people}-{sex}"
            x0, y0 = gap + i * (bw + gap), gap + j * (rh + gap)
            for f in range(4):
                br.paste(img, br.zoom(cell(sheets[name], 1, f), Z), x0 + f * (W * Z + 2), y0)
            labels.append((x0, y0 + H * Z + 2, f"{people} {sex}: right, 0 to 3"))
    rim = Image.fromarray(img, "RGBA")
    d = ImageDraw.Draw(rim)
    for x, y, t in labels:
        d.text((x + 2, y + 2), t, fill=(250, 246, 230, 255))
    rim.save(os.path.join(OUT, "walk-right-4x.png"))
    frames = []
    for f in range(4):
        fr = br.flat(H * Z + 2 * gap, len(names) * (W * Z + gap) + gap, g)
        for i, n in enumerate(names):
            br.paste(fr, br.zoom(cell(sheets[n], 1, f), Z), gap + i * (W * Z + gap), gap)
        frames.append(Image.fromarray(fr, "RGBA").convert("RGB"))
    frames[0].save(os.path.join(OUT, "walk-right-ten.gif"), save_all=True,
                   append_images=frames[1:], duration=100, loop=0)
    print(f"wrote build/review/walk-down-up-4x.png ({im.width} by {im.height}), "
          f"walk-right-4x.png ({rim.width} by {rim.height}), walk-down-ten.gif and "
          f"walk-right-ten.gif ({len(frames)} frames each) for {len(sheets)} bodies")


if __name__ == "__main__":
    main()
