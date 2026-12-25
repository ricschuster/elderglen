#!/usr/bin/env python3
"""Mocks for the Secret Woods scenery (note 147 A3b): a glade of 40 by 26 tiles from the exported
pieces, placed as src/core/scenery.ts says.

    python3 scripts/art/mock_secret_woods.py [folder of trial pictures]

Writes art-source/build/review/wild/a3b-*.png (git ignored): the glade at 1x and 3x in the four
seasons with the wood's dim green light and its sun shafts, at dusk, a comparison row beside the
approved oak and the giant oak, and labelled sheets of the pieces at 4x. Run the art export first; with a folder argument the
pieces come from there, to judge them before the export.
"""
import math
import os
import re

import numpy as np
from PIL import Image

from mock_wild_places import TABLE, TRIAL, build, pieces, sheet  # (takes the trial folder off sys.argv)
from mock_wild_ground import OUT, SEASONS, T, Scene, big, px

W, H = 40, 26
NAMES = re.findall(r'\n  "?([\w-]+)"?: \{\s*size', TABLE[:TABLE.index("export const SUN_SHAFTS")])
NAMES = NAMES[NAMES.index("elder-spreading"):]
# The light under the crowns, multiplied over everything but the shafts.
DIM = {"spring": (0.84, 0.93, 0.86), "summer": (0.80, 0.91, 0.83), "fall": (0.90, 0.88, 0.82), "winter": (0.86, 0.91, 0.97)}
ALPHA = (22, 40, 58, 76, 150)


def pool(x, y):
    d = ((x - 31.5) / 6.2) ** 2 + ((y - 20.6) / 3.4) ** 2 + 0.12 * math.sin(x / 1.4) + 0.10 * math.sin(y / 1.1)
    return d < 1


def ground(season):
    s = Scene(W, H, season)
    s.lay("earth", lambda x, y: True)
    s.lay("water", pool)
    s.grass(lambda x, y: not pool(x, y), "path")
    return s


def glade(season, night=False):
    glow = "glowcaps-lit" if night else "glowcaps"
    flat = [("moss-patch-a", 10, 14.4), ("moss-patch-b", 5.4, 15), ("moss-patch-a", 22.4, 15.2), ("moss-patch-b", 26, 12.4),
            ("moss-patch-b*", 35, 13.6), ("moss-patch-a*", 15, 22.8), ("moss-patch-b", 20, 11),
            ("leaf-litter-a", 13.6, 16), ("leaf-litter-b", 25, 17), ("leaf-litter-a", 30, 13.4), ("leaf-litter-b", 6, 23.4),
            ("leaf-litter-b", 18.4, 19), ("root-run-a", 16.4, 13.4), ("root-run-b", 3, 16.4), ("root-run-c", 25.6, 10.4),
            ("root-run-b*", 29.6, 12.6), ("root-run-c", 14.6, 15), ("water-lilies-a", 33, 21.6), ("water-lilies-b", 29, 22.4)]
    stand = [("elder-spreading", 9, 12.4), ("elder-silver", 22.5, 10), ("elder-hollow", 34, 11.6), ("fallen-giant", 7.6, 20.8),
             ("root-arch", 18, 25.4), ("spirit-stone-awake" if night else "spirit-stone", 22, 14.8),
             ("carved-stone-leaf", 18.8, 14.4), ("carved-stone-slab", 25.6, 15.4), ("carved-stone-star", 20.4, 17.2),
             ("fern-bank", 3.2, 14), ("fern-tall", 15.2, 11), ("fern-bank", 28, 10.4), ("fern-tall", 38, 14.4), ("fern-bank*", 12.8, 24.9),
             ("fern-tall", 23.4, 24.6), ("fern-small", 24, 14.6), ("fern-medium", 17.4, 16.4), ("fern-large", 1.8, 24),
             ("mushrooms-brown", 13.4, 13.4), ("mushrooms-brown*", 26.2, 19), ("mushrooms-pale", 30.8, 12.4), ("mushrooms-pale*", 4.2, 21.6),
             (glow, 19, 12), (glow, 36.4, 12.9), (glow, 11.6, 22), (glow, 25.2, 21.8), ("toadstools-back", 0.6, 18), ("bluebells", 16.6, 18.6),
             ("bluebells", 28, 15.4), ("foxglove", 38.6, 17), ("pool-root", 29.6, 19.5), ("pool-stones", 35, 19.6), ("reeds-c", 26.6, 21.6),
             ("boulder-medium", 38.4, 23.6), ("mushroom-log", 32, 15.4), ("old-stump", 21.4, 21.6)]
    trees = [("oak", 1.4, 5.4), ("birch", 15.4, 4.4), ("oak", 28.4, 5), ("yew", 38.8, 6), ("oak", 15.6, 25.9), ("yew", 20.9, 25.9),
             ("birch", 27, 26), ("oak", 34, 26), ("yew", 3.6, 27)]
    s = build(season, ground, ["." * W] * H, 99, flat, stand, trees, [(21, 15.6), (18, 23.6), (33.8, 12.6), (9.2, 13.6)])
    a = np.array(s.img.convert("RGB")).astype(float) * DIM[season]
    if night:
        a = dusk(a)
    else:
        for name, x, y in (("sun-shafts-a", 20.4, 16), ("sun-shafts-b", 33.6, 14.6), ("sun-shafts-b", 12, 18.6)):
            shine(a, name, x, y, 0.45 if season == "winter" else 1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def shine(a, name, x, y, power):
    """One shaft, added to the picture; snow is bright already, so winter takes less."""
    if TRIAL:
        idx = px.read_indexed(os.path.join(TRIAL, name + ".png"))
        alpha = np.zeros(idx.shape)
        for k, v in enumerate(ALPHA):
            alpha[idx == px.INDEX_OF[("cream", k)]] = v / 255
    else:
        cells, anchors = sheet("scenery/scenery-light")
        full, (ax, ay) = np.array(cells["scenery-light-" + name])[..., 3] / 255, anchors["scenery-light-" + name]
        cols = np.nonzero(full.any(axis=0))[0]
        w = min(ax, full.shape[1] - ax, cols.max() + 1)
        alpha = full[:ay + 1, ax - w:ax + w]
    h, w = alpha.shape
    x0, y0 = int(x * T - w // 2), int(y * T - h)
    for j in range(max(0, -y0), min(h, a.shape[0] - y0)):
        for i in range(max(0, -x0), min(w, a.shape[1] - x0)):
            a[y0 + j, x0 + i] += power * alpha[j, i] * np.array([255, 244, 200])


LIGHTS = [(19, 12, 42, (0.62, 1.0, 0.86)), (36.4, 12.9, 42, (0.62, 1.0, 0.86)), (11.6, 22, 42, (0.62, 1.0, 0.86)),
          (25.2, 21.8, 42, (0.62, 1.0, 0.86)), (22, 13.6, 40, (1.0, 0.9, 0.62))]


def dusk(a):
    """Half way to note 129's clear night, lifted in a pool round each light."""
    ys, xs = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    m = np.ones(a.shape) * np.array([0.36, 0.34, 0.52])
    for x, y, r, tint in LIGHTS:
        lift = np.clip(1 - np.hypot(xs - x * T, ys - (y * T - 10)) / r, 0, 1) ** 1.2
        m = np.maximum(m, m + (np.array(tint) - m) * lift[..., None])
    return a * m


def compare(season):
    """The great pieces beside the approved oak, the giant oak and the player, in two rows."""
    s = build(season, plain, ["." * W] * H, 99, [],
              [("giant-oak", 7.4, 12.4), ("elder-spreading", 18, 12.4), ("elder-silver", 29, 12.4), ("bush-a", 37, 12.4),
               ("elder-hollow", 5, 24), ("fallen-giant", 16, 24), ("root-arch", 24, 24), ("spirit-stone", 29, 24),
               ("spirit-stone-awake", 31.5, 24), ("log-side", 36, 24)],
              [("oak", 1.8, 12.4)], [(3.6, 12.8), (12.6, 12.8), (24, 12.8), (33.6, 12.8), (10, 24.4), (24, 23.4), (33.4, 24.4)])
    return s.img.convert("RGB")


def plain(season):
    s = Scene(W, H, season)
    s.lay("earth", lambda x, y: True)
    s.grass(lambda x, y: True, "path")
    return s


def main():
    os.makedirs(OUT, exist_ok=True)
    for season in SEASONS:
        img = glade(season)
        img.save(os.path.join(OUT, f"a3b-woods-{season}-1x.png"))
        big(img, 3).save(os.path.join(OUT, f"a3b-woods-{season}-3x.png"))
        pieces(season, NAMES).save(os.path.join(OUT, f"a3b-pieces-{season}-4x.png"))
        big(compare(season), 2).save(os.path.join(OUT, f"a3b-compare-{season}-2x.png"))
    img = glade("summer", True)
    img.save(os.path.join(OUT, "a3b-woods-dusk-1x.png"))
    big(img, 3).save(os.path.join(OUT, "a3b-woods-dusk-3x.png"))


if __name__ == "__main__":
    main()
