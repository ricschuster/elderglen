#!/usr/bin/env python3
"""export_shrine: the ancestors' shrine (note 83) into art/story/, from art-source/objects/shrine-*.png.

Three sheets, one cell size each: shrine-stone (four states), shrine-stand (four stands, dark and
lit) and shrine-ring, keys `shrine-<name>-<season>`, winter from its own snow sibling; and
shrine-flame, `shrine-flame-<n>`. Run by `npm run art:export`; alone it changes only these sheets.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import export_glimpse as glimpse  # noqa: E402
from export_story import sheet  # noqa: E402

px = glimpse.px
SRC = os.path.join(glimpse.SRC, "objects")
SHEETS = {
    "shrine-stone": ["stone", "stone-note", "stone-open", "stone-ore"],
    "shrine-stand": [f"stand-{n}{lit}" for n in range(1, 5) for lit in ("", "-lit")],
    "shrine-ring": ["ring"],
}


def read(name):
    return px.read_indexed(os.path.join(SRC, f"shrine-{name}.png"))


def main():
    palettes = {season: px.variant_palette(v) for season, v in glimpse.SEASONS}
    for name, pics in SHEETS.items():
        rows = [(f"shrine-{p}-{season}", read(p + ("-winter" if season == "winter" else "")))
                for season in palettes for p in pics]
        sheet(name, rows, lambda key: palettes[key.rsplit("-", 1)[1]])
    sheet("shrine-flame", [(f"shrine-flame-{n}", read(f"flame-{n}")) for n in range(4)],
          lambda key: palettes["spring"])


if __name__ == "__main__":
    main()
