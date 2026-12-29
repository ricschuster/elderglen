#!/usr/bin/env python3
"""export_pond: the farm fish pond (note 93) into art/placed/, from art-source/objects/fish-pond/.

Three sheets: pond-body (rim, pit and river water by season, the coloured waters, 80 by 100),
pond-parts (reeds, sign, bucket, bubble, wish mark, the counts) and pond-fish (the shadows in white,
tinted in the game). pond-fish.json also holds the two shadow colours of each water, `shadows`. Run by
`npm run art:export`; alone it changes only these sheets.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import export_glimpse as glimpse  # noqa: E402
import fish_pond  # noqa: E402
from export_story import sheet  # noqa: E402

px = glimpse.px
PARTS = ["reeds", "sign", "bucket-empty", "bucket-full"]


def read(name):
    return px.read_indexed(os.path.join(fish_pond.OUT, name + ".png"))


def main():
    palettes = {season: px.variant_palette(v) for season, v in glimpse.SEASONS}
    waters = fish_pond.waters()

    def pal_of(key):
        return palettes.get(key.rsplit("-", 1)[1], palettes["spring"])

    # A coloured water keeps its colour all year, as the sea does; the river's water turns with the season.
    body = [(f"fish-pond-{p}-{s}", read(f"{p}-{s}")) for p in ("rim", "pit") for s in palettes]
    body += [(f"fish-pond-water-river-{s}", read("water-river" + ("-winter" if s == "winter" else ""))) for s in palettes]
    body += [(f"fish-pond-water-{w}", read(f"water-{w}")) for w in waters]
    sheet("pond-body", body, pal_of, "placed")

    parts = [(f"fish-pond-reeds-{s}", read(f"reeds-{s}")) for s in palettes]
    parts += [(f"fish-pond-{p}{w}", read(p + w)) for p in PARTS[1:] for w in ("", "-winter")]
    parts += [(f"fish-pond-{p}", read(p)) for p in ["bubble", "wish"] + [f"count-{n}" for n in range(1, 11)]]
    sheet("pond-parts", parts, pal_of, "placed")

    def hexed(tones, pal):
        return ["#%02x%02x%02x" % tuple(int(v) for v in pal[px.INDEX_OF[tones[k]]]) for k in (1, 2)]

    river = [("water", k) for k in range(8)]
    shadows = {f"river-{s}": hexed(river, pal) for s, pal in palettes.items()}
    shadows.update({w: hexed(tones, palettes["spring"]) for w, tones in waters.items()})
    white = [(255, 255, 255)] * 256
    fish = [(f"fish-pond-fish-{n}", read(f"fish-{n}")) for n in fish_pond.FISH]
    sheet("pond-fish", fish, lambda key: white, "placed", {"shadows": shadows})


if __name__ == "__main__":
    main()
