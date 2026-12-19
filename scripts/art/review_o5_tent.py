#!/usr/bin/env python3
"""Review sheets for the note 138 O5 seed: the quarry tent, summer on the farm ground patch and
winter on the same patch in the home-winter palette, each with a human and a Brimmer on the game
ground shadow (a snow shadow on the winter row), the map door tile marked in magenta; a comparison
row of the approved forge hut and hermit's tower at the same scale. Writes art-source/build/review/o5-tent-seed-1x.png and
o5-tent-seed-3x.png (not committed)."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mock_buildings as mb  # noqa: E402
from mock_buildings import px  # noqa: E402
from mock_other_buildings import figure, with_people  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

OBJ = os.path.join(mb.ROOT, "art-source", "objects")
WINTER = px.variant_palette("home-winter")
DOOR_X0, DOOR_X1 = 16, 31  # the map door tile (11, 9): the middle of 3


def load(n, winter=False):
    a = px.read_indexed(os.path.join(OBJ, n + ".png"))
    return Image.fromarray(px.to_rgba(a, WINTER), "RGBA") if winter else mb.rgba(a)


def tent(winter=False):
    out = load("quarry-tent-winter" if winter else "quarry-tent", winter).copy()
    mag = (255, 0, 255, 255)
    for x in range(DOOR_X0, DOOR_X1 + 1):  # review only: the map door tile
        out.putpixel((x, out.height - 1), mag)
    for x in (DOOR_X0, DOOR_X1):
        for y in range(out.height - 5, out.height):
            out.putpixel((x, y), mag)
    return out


def place(sheet_img, img, x, y, winter=False):
    """mb.place with the ground shadow matched to the ground: grass 1 on grass, a snow shadow
    (lawn 1 on the home-winter palette) on snow."""
    alpha = np.array(img.split()[3]) > 0
    sh = np.zeros_like(alpha)
    sh[3:, :] = alpha[:-3, :]
    sh &= ~alpha
    ld = np.zeros((img.height, img.width, 4), np.uint8)
    col = WINTER[mb.I[("lawn", 1)]] if winter else mb.PAL[mb.I[("grass", 1)]]
    ld[sh] = (col[0], col[1], col[2], 255)
    sheet_img.alpha_composite(Image.fromarray(ld, "RGBA"), (x, y))
    sheet_img.alpha_composite(img, (x, y))


def widen(img, label, f):
    need = int(f.getlength(label)) + 10
    if img.width >= need:
        return img
    out = Image.new("RGBA", (need, img.height), (0, 0, 0, 0))
    out.alpha_composite(img, (0, 0))
    return out


def sheet(scale, name, layout, pals, fs):
    """mb.sheet_set with a ground palette per row (winter rows on the home-winter ground)."""
    gap, pad, lab = 24, 20, 22
    rows = [(sum(i.width for _, i in r) + gap * (len(r) - 1), max(i.height for _, i in r)) for r in layout]
    w_all = max(w for w, _ in rows) + pad * 2
    h_all = sum(h + lab + gap for _, h in rows) + pad
    ground = mb.grass_ground(w_all, h_all, 4)
    out = Image.new("RGBA", (w_all, h_all))
    f = mb.font(fs * (1 if scale == 1 else 2))
    y = pad
    bands = []
    for (w, h), pal in zip(rows, pals):
        y0 = 0 if not bands else bands[-1][1]
        y1 = y + h + lab + gap // 2
        bands.append((y0, y1, pal))
        y += h + lab + gap
    bands[-1] = (bands[-1][0], h_all, bands[-1][2])
    snow = {mb.I[("grass", k)]: mb.I[("lawn", 6 if k == 2 else 5)] for k in range(6)}
    for y0, y1, pal in bands:
        g = np.ascontiguousarray(ground[y0:y1])
        if pal is WINTER:  # the winter ground: the snow entries (white on home-winter)
            g = np.vectorize(lambda v: snow.get(int(v), v), otypes=[np.uint8])(g)
        out.alpha_composite(Image.fromarray(px.to_rgba(g, pal), "RGBA"), (0, y0))
    d = ImageDraw.Draw(out)
    y = pad
    for (w, h), row, pal in zip(rows, layout, pals):
        x = pad + (w_all - pad * 2 - w) // 2
        for label, img in row:
            place(out, img, x, y + h - img.height, pal is WINTER)
            tw = d.textlength(label, font=f)
            tx = x + (img.width - tw) / 2
            d.rectangle([tx - 3, y + h + 4, tx + tw + 3, y + h + 6 + f.size], fill=(20, 30, 20, 220))
            d.text((tx, y + h + 5), label, font=f, fill=(240, 235, 210, 255))
            x += img.width + gap
        y += h + lab + gap
    if scale != 1:
        out = out.resize((w_all * scale, h_all * scale), Image.NEAREST)
    out.save(os.path.join(mb.REVIEW, name))


def main():
    os.makedirs(mb.REVIEW, exist_ok=True)
    human, brimmer = figure("human-m", "hair-short"), figure("halfling-f", "hair-short")
    wp = lambda i: with_people(i, human, brimmer)
    layout = [
        [("approved: forge hut", wp(load("forge-hut"))), ("approved: hermit's tower", wp(load("hermit-tower")))],
        [("quarry tent", wp(tent()))],
        [("quarry tent winter", wp(tent(True)))],
    ]
    pals = [mb.PAL, mb.PAL, WINTER]
    for scale, fs in ((1, 8), (3, 5)):
        f = mb.font(fs * (1 if scale == 1 else 2))
        padded = [[(lab, widen(img, lab, f)) for lab, img in row] for row in layout]
        sheet(scale, f"o5-tent-seed-{scale}x.png", padded, pals, fs)
    print(f"O5 review: quarry tent summer/winter; sheets o5-tent-seed-1x/3x.png in {mb.REVIEW}")


if __name__ == "__main__":
    main()
