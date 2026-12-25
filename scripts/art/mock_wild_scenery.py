#!/usr/bin/env python3
"""Mock for the wild areas' scenery (note 147 A3a): a 40 by 26 tile piece of forest with every
piece from art-source/scenery/, the approved trees, the exported ground and the player for size.

    python3 scripts/art/mock_wild_scenery.py [source folder]

Writes art-source/build/review/wild/a3a-*.png (git ignored): the forest at 1x and 3x in the four
seasons and a labelled sheet of all pieces at 4x per season. It places a piece as the table in
src/core/scenery.ts says: anchor bottom centre, shadow width from the table.
"""
import math
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mock_wild_ground as mg  # noqa: E402
from mock_wild_ground import OUT, ROOT, SEASONS, T, Scene, big, px  # noqa: E402

SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "art-source", "scenery")
PALETTE = {"spring": "home", "summer": "home-summer", "fall": "home-fall", "winter": "home-winter"}


def table():
    """{name: (seasons, shadow)} read off the typed table."""
    text = open(os.path.join(ROOT, "src", "core", "scenery.ts")).read()
    text = text[text.index("const PIECES"):]
    out = {}
    for m in re.finditer(r'\n  (?:"([\w-]+)"|(\w+)): \{(.*?)\n  \},', text, re.S):
        body = m.group(3)
        s = re.search(r"seasons: \[(.*?)\]", body, re.S)
        out[m.group(1) or m.group(2)] = (
            re.findall(r'"(\w+)"', s.group(1)) if s else list(SEASONS),
            int(re.search(r"shadow: (\d+)", body).group(1)))
    return out


PIECES = table()


def pic(name, season):
    name += "-0" if os.path.exists(os.path.join(SRC, name + "-0.png")) else ""
    own = os.path.join(SRC, f"{name}-{season}.png")
    idx = px.read_indexed(own if os.path.exists(own) else os.path.join(SRC, name + ".png"))
    return Image.fromarray(px.to_rgba(idx, px.variant_palette(PALETTE[season])), "RGBA")


def water(x, y):
    return x > 28.5 + 1.8 * math.sin(y / 1.9) and y > 17.3 + 1.2 * math.sin(x / 2.1)


def path(x, y):
    a = abs(y - (15.2 + 1.7 * math.sin(x / 5.2))) < 1.15
    b = abs(x - (22.6 + 1.3 * math.sin(y / 2.7))) < 1.0 and y < 16
    return (a and x < 40 or b) and not water(x, y)


# Under the player's feet: name, x and y of the foot in tiles.
FLAT = [("jetty-shore", 33, 18), ("jetty-middle", 33, 19), ("jetty-middle", 33, 20), ("jetty-end", 33, 21.6),
        ("stepping-stone-a", 36.4, 19.6), ("stepping-stone-b", 37.4, 20.7), ("stepping-stone-c", 36.6, 21.8),
        ("footbridge", 28.6, 25.2)]
STAND = [
    ("giant-oak", 9, 11.6), ("toadstools-back", 29.4, 6.0), ("toadstools-front", 29.4, 6.875),
    ("camp-tent", 16, 8.6), ("camp-fire", 18.8, 10.4), ("camp-kettle", 18.8, 10.45),
    ("camp-bench", 16.2, 11.4), ("camp-pack", 20.4, 9.2), ("signpost", 24.9, 13.3),
    ("log-side", 5.6, 19.4), ("log-away", 13.6, 21), ("dead-trunk", 34.6, 9.4), ("old-stump", 26.6, 11.9),
    ("roots", 3.2, 13), ("boulder-large", 36.6, 13.4), ("boulder-medium", 13.9, 4.2),
    ("boulder-small", 20.4, 20.4), ("mushroom-log", 10, 20.6),
    ("bush-a", 3.6, 5.4), ("bush-b", 26.4, 3.6), ("bush-c", 32.6, 11.4), ("bush-small-a", 12.7, 13),
    ("bush-small-b", 19.4, 5.4), ("bramble", 17.5, 22.6), ("thicket", 36, 4.6), ("bush-a", 22.4, 24.6),
    ("bush-b", 2.6, 24.6), ("thicket", 7.4, 25.4),
    ("fern-large", 14.6, 11.9), ("fern-medium", 4.8, 12.6), ("fern-small", 11.8, 12.4), ("fern-medium", 12, 17.9),
    ("fern-large", 36.9, 9.2), ("fern-small", 38.2, 13.8), ("fern-small", 8.4, 19.9), ("fern-medium", 25.6, 21.8),
    ("grass-tuft", 25, 6.4), ("grass-tuft", 15.8, 18.4), ("grass-tuft", 31.6, 13.9), ("grass-tuft", 2, 20.4),
    ("foxglove", 32.6, 7.9), ("foxglove", 25.9, 9.2), ("bluebells", 6.8, 13.1), ("bluebells", 21, 21.9),
    ("bluebells", 12.4, 22.6), ("dock-leaves", 18.6, 18.7), ("dock-leaves", 27.9, 13.4),
    ("reeds-a", 31.6, 20.6), ("reeds-b", 31, 24.4), ("reeds-c", 35.2, 18.9), ("bulrushes", 38.6, 19.4),
    ("sunk-log", 36.4, 24.4), ("shore-stone-a", 30.6, 22.6), ("shore-stone-b", 38.4, 22.6),
]
TREES = [("oak", 1.6, 9.2), ("birch", 14, 2.8), ("pine", 8.6, 2.2), ("yew", 20.4, 3.4), ("oak", 30.6, 3.4),
         ("birch", 38.4, 7.8), ("pine", 33, 5.2), ("oak", 16.4, 25.2), ("birch", 12, 25.8), ("yew", 24.6, 19.4),
         ("oak", 1.4, 17.8), ("pine", 38.8, 11.6), ("birch", 26.6, 8)]
STANDIN = {"bluebells": "fern-small", "dock-leaves": "grass-tuft"}


def shade(s, x, y, half):
    a = np.array(s.img)
    ys, xs = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    m = ((xs - x) / half) ** 2 + ((ys - y) / max(2, half * 0.3)) ** 2 < 1
    a[m, :3] = (a[m, :3] * (0.72, 0.72, 0.80)).astype(np.uint8)
    s.img = Image.fromarray(a)


def forest(season):
    s = Scene(40, 26, season)
    s.lay("earth", lambda x, y: True)
    s.lay("path", path)
    s.lay("water", water)
    s.grass(lambda x, y: not water(x, y) and not path(x, y), "path")
    for name, x, y in FLAT:
        p = pic(name, season)
        s.put(p, x * T - p.width // 2, y * T - p.height + 1)
    things = []
    for name, x, y in STAND:
        if season not in PIECES[name][0]:
            name = STANDIN.get(name)
            if not name:
                continue
        things.append((y, x, name))
    things += [(y, x, "tree-" + n) for n, x, y in TREES]
    things += [(13.6, 10.4, "player"), (21.4, 33, "player")]
    for y, x, name in things:
        if name.startswith("tree-"):
            shade(s, x * T, y * T, 14)
        elif name != "player" and PIECES[name][1]:
            shade(s, x * T, y * T - 1, PIECES[name][1] / 2)
    for y, x, name in sorted(things):
        if name == "player":
            s.player(x * T, y * T)
        elif name.startswith("tree-"):
            s.stand("trees/trees-" + season, f"{name}-grown-{season}", x * T, y * T)
        else:
            p = pic(name, season)
            s.put(p, x * T - p.width // 2, y * T - p.height + 1)
    return s.img.convert("RGB")


def pieces(season, width=300):
    """Every piece with its name, on this season's lawn."""
    lawn = px.to_rgba(np.array([[px.NAMES.index("lawn 3")]], np.uint8), px.variant_palette(PALETTE[season]))
    names = sorted((n for n, (ss, _) in PIECES.items() if season in ss), key=lambda n: (pic(n, season).height, n))
    spots, x, y, row = [], 4, 4, 0
    for n in names:
        p = pic(n, season)
        w = max(p.width, len(n) * 6 // 4 + 4)
        if x + w > width:
            x, y, row = 4, y + row + 8, 0
        spots.append((n, p, x, y))
        x, row = x + w + 6, max(row, p.height)
    img = Image.new("RGBA", (width, y + row + 8), tuple(int(v) for v in lawn[0, 0]))
    for n, p, x, y in spots:
        img.alpha_composite(p, (x, y))
    img = big(img, 4).convert("RGB")
    d = ImageDraw.Draw(img)
    for n, p, x, y in spots:
        d.text((x * 4, (y + p.height) * 4 + 3), n, fill=(0, 0, 0))
    return img


def main():
    os.makedirs(OUT, exist_ok=True)
    for season in SEASONS:
        img = forest(season)
        img.save(os.path.join(OUT, f"a3a-forest-{season}-1x.png"))
        big(img, 3).save(os.path.join(OUT, f"a3a-forest-{season}-3x.png"))
        pieces(season).save(os.path.join(OUT, f"a3a-pieces-{season}-4x.png"))


if __name__ == "__main__":
    main()
