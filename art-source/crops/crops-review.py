#!/usr/bin/env python3
"""crops-review: review images of the crop art (note 123) on tilled soil, `home` palette.

  build/review/crops-<tag>-4x.png    one row per crop: sown, growth stages, ripe, icon, mini
  build/review/crops-<tag>-1x2x.png  the crops' ripe pictures and last stages, each in a
                                     3 by 2 bed, at 1x and 2x

    python3 art-source/crops/crops-review.py [--tag c1|c3|c4|c4b|c5|c5b] [crop ...]   (c1 spring, c3 summer, c4 and c4b fall, c5 and c5b flowers)
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(SRC, "tools"))
import px  # noqa: E402

SPRING = ["parsnip", "potato", "cauliflower", "green-bean", "kale", "garlic"]
SUMMER = ["melon", "tomato", "radish", "hot-pepper", "corn", "red-cabbage", "wheat", "hops"]
FALL = ["pumpkin", "eggplant", "sweet-potato", "beet", "cranberry", "artichoke", "ember-berry"]
FLOWERS = ["tulip", "cornflower", "poppy", "zinnia", "sunflower", "dahlia"]
GROUPS = {"c1": SPRING, "c3": SUMMER, "c4": FALL, "c4b": FALL, "c5": FLOWERS, "c5b": FLOWERS}
PAL = px.variant_palette("home")


def rgb(ramp, step):
    return np.array(PAL[px.INDEX_OF[(ramp, step)]], np.uint8)


def stages(crop):
    k = 1
    while os.path.exists(os.path.join(HERE, f"{crop}-g{k + 1}.png")):
        k += 1
    return k


def soil(w, h):
    """Tilled ground: soil 2 with a soil 1 seam every tile."""
    a = np.empty((h, w, 3), np.uint8)
    a[:] = rgb("soil", 2)
    a[15::16, :] = rgb("soil", 1)
    a[:, 15::16] = rgb("soil", 1)
    return a


def paste(canvas, idx, x, y):
    """Paste an indexed picture with its bottom left at (x, y + h), transparent kept."""
    h, w = idx.shape
    rgba = px.to_rgba(idx, PAL)
    m = rgba[:, :, 3] > 0
    canvas[y:y + h, x:x + w][m] = rgba[:, :, :3][m]


def read(name, sub="crops"):
    return px.read_indexed(os.path.join(SRC, sub, name + ".png"))


def zoom(a, z):
    return a.repeat(z, 0).repeat(z, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="c1")
    ap.add_argument("crops", nargs="*")
    a = ap.parse_args()
    a.crops = a.crops or GROUPS.get(a.tag, SPRING)
    out = os.path.join(SRC, "build", "review")
    os.makedirs(out, exist_ok=True)
    cols = 2 + max(stages(c) for c in a.crops) + 2
    canvas = soil(cols * 16 + 8, len(a.crops) * 32 + 8)
    for r, c in enumerate(a.crops):
        y = 4 + r * 32
        pics = [read("crop-0", "objects")] + [read(f"{c}-g{k}") for k in
                                              range(1, stages(c) + 1)]
        pics += [read(f"{c}-ripe")]
        for i, p in enumerate(pics):
            paste(canvas, p, 4 + i * 16, y + 32 - p.shape[0])
        x = 4 + (cols - 2) * 16
        paste(canvas, read(f"icon-{c}"), x, y + 8)
        paste(canvas, read(f"mini-{c}"), x + 20, y + 12)
    Image.fromarray(zoom(canvas, 4)).save(os.path.join(out, f"crops-{a.tag}-4x.png"))
    # The beds: 3 by 2 tiles each (a tile row left empty between, so the back row shows),
    # ripe on the left, last stage on the right.
    bw, bh = 4 * 16, 3 * 16
    bed = soil(2 * bw + 48, bh + 48)
    for b, which in enumerate(("ripe", "last")):
        for i, c in enumerate(a.crops[:8]):
            p = read(f"{c}-ripe") if which == "ripe" else read(f"{c}-g{stages(c)}")
            tx, ty = 16 + b * (bw + 16) + (i % 4) * 16, 32 + (i // 4) * 32
            # The picture's foot row 29 sits two rows above the tile's bottom, as crop-0.
            paste(bed, p, tx, ty + 16 - p.shape[0])
    both = np.zeros((bed.shape[0] * 3, bed.shape[1] * 3, 3), np.uint8)
    both[:] = rgb("soil", 2)
    both[:bed.shape[0], :bed.shape[1]] = bed
    both[bed.shape[0]:, :bed.shape[1] * 2] = zoom(bed, 2)
    Image.fromarray(both).save(os.path.join(out, f"crops-{a.tag}-1x2x.png"))
    print(f"wrote build/review/crops-{a.tag}-4x.png and -1x2x.png")


if __name__ == "__main__":
    main()
