#!/usr/bin/env python3
"""Mocks for the Beach and delta scenery (note 147 A5): a beach and a marsh of 40 by 26 tiles from
the exported pieces, placed as src/core/scenery.ts says, on A2's sand, surf and mud.

    python3 scripts/art/mock_shore.py [folder of trial pictures]

Writes art-source/build/review/wild/a5-*.png (git ignored): both scenes at 1x and 3x in the four
seasons and at dusk with their lanterns lit, labelled sheets of the pieces at 4x, and the winter
ferns and low bushes on snow. Run the art export first; with a folder argument the pieces come
from there, to judge them before the export.
"""
import math
import os
import re

import numpy as np
from PIL import Image

from mock_wild_places import TABLE, build, pieces  # (takes the trial folder off sys.argv)
from mock_wild_ground import OUT, SEASONS, T, Scene, big, lay_shore, smooth_shore, stamp

W, H = 40, 26
NAMES = re.findall(r'\n  "?([\w-]+)"?: \{\s*size', TABLE[:TABLE.index("export const SUN_SHAFTS")])
NAMES = NAMES[NAMES.index("pier-shore"):]
REDRAWN = ["fern-small", "fern-medium", "fern-large", "fern-bank", "fern-tall", "bush-small-a", "bush-small-b", "bramble",
           "toadstools-back", "toadstools-front"]
EMPTY = ["." * W] * H


def deck(name, x, y, rows):
    """A pier or dock whose deck is `rows` rows from row y down, middle column x (as map markers)."""
    out, at, last = [(name + "-shore", x, y)], y + 1, y + rows - 1
    while at < last:
        two = at + 1 < last
        out.append((name + ("-middle" if two else "-plank"), x, at + (1 if two else 0)))
        at += 2 if two else 1
    return [(n, mx + 0.5, my + 1) for n, mx, my in out + [(name + "-end", x, last + 1)]]


# ---------------------------------------------------------------- the Beach
def coast(x):
    return 14.4 + 1.9 * math.sin(x / 5.6 + 0.9) + 0.8 * math.sin(x / 2.6) - (1.4 if x > 33 else 0)


def is_sea(x, y):
    gut = 29 <= x < 33 and y > 3.2 + 0.5 * math.sin(x)     # the gut the tide bridge crosses
    return gut or y + 0.5 > coast(x + 0.5)


_shore = []


def beach_ground(season):
    s = Scene(W, H, season)
    sea = [[is_sea(x, y) for x in range(W)] for y in range(H)]
    lawn = lambda x, y: y + 0.5 < 4.0 + 1.5 * math.sin(x / 4.6 + 1.5) + 0.6 * math.sin(x / 2.1) and not (27 < x < 35)  # noqa: E731
    s.lay("sand", lambda x, y: True)
    for n, x, y in (("ripple-c", 6, 8.4), ("ripple-a", 13, 6.2), ("ripple-b", 24, 9), ("ripple-a", 35.4, 9), ("ripple-b", 1.2, 11),
                    ("pebbles-a", 9.2, 11.4), ("pebbles-b", 20, 7), ("pebbles-c", 36, 5), ("crumbs-a", 4, 9.6), ("crumbs-b", 25.6, 6.6)):
        s.put(stamp("sand", season, n), x * T, y * T)
    s.grass(lawn, "sand", lambda x, y: True)
    if not _shore:
        _shore.append(smooth_shore(sea))
    dist, place = _shore[0]
    base = s.img
    s.img = Image.new("RGBA", base.size)
    s.lay("seadeep", lambda x, y: True, "sea")
    for n, x, y in (("swell-a", 4, 22.4), ("swell-b", 9, 20.6), ("swell-c", 19.4, 23.4), ("swell-a", 21, 19.4), ("swell-b", 28, 23.8),
                    ("swell-c", 35.6, 20.4), ("swell-b", 1, 24.6), ("swell-a", 30, 18.2)):
        s.put(stamp("sea", season, n), x * T, y * T)
    base.paste(s.img, (0, 0), Image.fromarray(((dist > 0) * 255).astype(np.uint8)))
    s.img = base
    lay_shore(s, "shallows", dist, place)
    lay_shore(s, "surf-1", dist, place)
    return s


def beach(season, night=False):
    lamp = "dock-lantern-lit" if night else "dock-lantern"
    line = lambda x: coast(x) - 1.0  # noqa: E731
    flat = deck("pier", 12, 12, 9) + [("tidebridge", 31, 13)]
    flat += [("seaweed-line-a", 5, line(5)), ("seaweed-line-b", 19.4, line(19.4)), ("seaweed-line-a*", 24.4, line(24.4)), ("seaweed-line-b*", 36, line(36)),
             ("shell-grit", 8.4, 10.2), ("shell-grit*", 22, 10.8), ("shell-grit", 37.4, 9.4)]
    stand = [("tidebridge-front", 31, 13), (lamp, 14.5, 21),
             ("old-hull", 21.2, 9.6), ("rowboat-beached", 5.4, 10.6), ("net-rack", 10.6, 7.8), ("crab-pots", 14.6, 10.8), ("fish-casks", 8.2, 7.4),
             ("rope-coil", 10, 11.4), ("net-floats", 16.4, 8.4),
             ("driftwood-log", 36.6, 7.6), ("driftwood-root", 26, 11.4), ("driftwood-small-a", 2.2, 8.4), ("driftwood-small-b", 17.6, 11.8),
             ("marram-a", 2.6, 6.4), ("marram-c", 6.4, 5), ("marram-b", 13.2, 5.6), ("marram-c*", 16.8, 5.4), ("marram-a", 24.6, 6.4), ("marram-b", 27, 7.6),
             ("marram-a", 35.4, 4.4), ("marram-b", 38.8, 5.6), ("marram-b", 1, 10.4), ("sea-holly", 4.4, 7.2), ("sea-holly", 27.2, 5), ("thrift", 14.8, 6.4), ("thrift", 34.6, 6.4),
             ("sea-stack", 23.4, 24.6), ("sea-stack-small", 36.2, 18.8), ("sea-rock-large", 4.6, 18.8), ("sea-rock-medium", 27.4, 17.4), ("sea-rock-small", 7.6, 19.6),
             ("skerry", 34.4, 24), ("sea-rock-small", 18.6, 16.8), ("sea-rock-medium*", 17, 20.4), ("grey-boulder-medium", 38.4, 11.4)]
    trees = [("pine", 1.4, 3.6), ("birch", 20.4, 2.6)]
    s = build(season, beach_ground, EMPTY, 99, flat, stand, trees, [(13, 17.4), (31.4, 10.6), (18.6, 9.6), (8, 9.4)])
    return dusk(s.img, [(15.2, 19)]) if night else s.img.convert("RGB")


# ---------------------------------------------------------------- the marsh and the river
def lake(x, y):
    d = ((x - 9.5) / 11.5) ** 2 + ((y - 7) / 6.6) ** 2 + 0.16 * math.sin(x / 1.9) + 0.12 * math.sin(y / 1.4)
    return d < 1 or 5 <= x < 15 and 17 <= y < 23 or 0 <= x < 7 and 18 <= y < 21


def river(x, y):
    return 27 <= x < 31 or 31 <= x and abs(y - 21.5 - 0.6 * math.sin(x)) < 1.6


def wet(x, y):
    return lake(x, y) or river(x, y)


def near_lake(x, y):
    return any(lake(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1))


def way(x, y):
    return (12 <= y < 15 and x >= 20 or 13.2 < y < 15.3 and x > 8 or 8 <= x < 11 and 13 <= y < 17) and not wet(x, y)


def marsh_ground(season):
    s = Scene(W, H, season)
    s.lay("earth", lambda x, y: True)
    s.lay("mud", lambda x, y: True)
    s.lay("path", way)
    s.lay("water", wet)
    bare = lambda x, y: near_lake(x, y) and (y > 9 or x > 17) and not way(x, y)  # noqa: E731
    s.grass(lambda x, y: not wet(x, y) and not way(x, y) and not bare(x, y), "mud")
    return s


def marsh(season, night=False):
    lamp = "dock-lantern-lit" if night else "dock-lantern"
    flat = deck("dock", 9, 15, 4) + [("mud-bank-a", 16.6, 11.6), ("mud-bank-b", 3, 12.4), ("mud-bank-b*", 5, 21), ("mud-bank-a*", 28.4, 25.8), ("plankbridge", 29, 16),
                                     ("water-lilies-a", 8, 6.6), ("water-lilies-b", 12.6, 9.4), ("water-lilies-b", 2.4, 8)]
    flat += [("stepping-stone-a", 34.5, 21.2), ("stepping-stone-b", 34.7, 22.2), ("stepping-stone-c", 34.4, 23.2)]
    stand = [("plankbridge-front", 29, 16), ("ferry", 9.5, 21), (lamp, 12.5, 18), ("mooring-post", 6.4, 20.4),
             ("reedbed-b", 6, 4.6), ("reedbed-a", 15.4, 5), ("reedbed-c", 19, 7), ("bulrush-bed", 2.6, 6), ("reedbed-a*", 3.6, 11.4), ("bulrush-bed*", 18, 9.8),
             ("reedbed-c", 13.4, 12.2), ("reedbed-c*", 1.4, 19.8), ("reeds-b", 6.4, 12.8), ("reedbed-b*", 37, 20.8), ("bulrush-bed", 32.8, 24.6), ("reedbed-c", 26.8, 8.8),
             ("reedbed-a", 25.8, 24.8), ("marsh-alder", 22.4, 9.6), ("fish-weir", 29, 6.4), ("eel-traps", 24.2, 17.8), ("willow", 36, 12.2),
             ("kingcups", 20, 11.2), ("kingcups", 32.4, 18.8), ("kingcups", 16.2, 17), ("kingcups", 38, 24.6), ("rope-coil", 7.6, 17), ("crab-pots", 5.2, 16.6),
             ("grass-tuft", 21, 20.4), ("dock-leaves", 18.4, 21.4), ("bush-small-a", 33, 10.4), ("fern-medium", 33.6, 6), ("bramble", 20, 24.4),
             ("fern-small", 24.4, 21.6), ("bush-small-b", 2.8, 24.6), ("grass-tuft", 11, 25), ("fern-tall", 36.8, 4.4), ("sunk-log", 15.4, 8)]
    trees = [("birch", 38.4, 16.8), ("oak", 24, 4)]
    s = build(season, marsh_ground, EMPTY, 99, flat, stand, trees, [(10.8, 17.6), (29.4, 14.4), (21.6, 14.4)])
    return dusk(s.img, [(13.2, 16)]) if night else s.img.convert("RGB")


def dusk(img, lamps):
    """Half way to note 129's clear night, warm round the lanterns."""
    a = np.array(img.convert("RGB")).astype(float)
    ys, xs = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    m = np.ones(a.shape) * np.array([0.42, 0.38, 0.56])
    for x, y in lamps:
        lift = np.clip(1 - np.hypot(xs - x * T, ys - y * T) / 74, 0, 1) ** 1.2
        m += (np.array([1.0, 0.86, 0.62]) - m) * lift[..., None]
    halo = sum(np.clip(1 - np.hypot(xs - x * T, ys - y * T) / 13, 0, 1) ** 2 for x, y in lamps)
    return Image.fromarray(np.clip(a * m + halo[..., None] * np.array([90, 62, 20]), 0, 255).astype(np.uint8))


def both(name, img):
    img.save(os.path.join(OUT, f"a5-{name}-1x.png"))
    big(img, 3).save(os.path.join(OUT, f"a5-{name}-3x.png"))


def main():
    os.makedirs(OUT, exist_ok=True)
    for season in SEASONS:
        both(f"beach-{season}", beach(season))
        both(f"marsh-{season}", marsh(season))
        pieces(season, NAMES).save(os.path.join(OUT, f"a5-pieces-{season}-4x.png"))
    both("beach-dusk", beach("summer", True))
    both("marsh-dusk", marsh("summer", True))
    pieces("winter", REDRAWN, 200).save(os.path.join(OUT, "a5-winter-plants-4x.png"))


if __name__ == "__main__":
    main()
