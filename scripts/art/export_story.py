#!/usr/bin/env python3
"""export_story: the story pictures (note 143 A1) into art/story/.

The King's bridge (art-source/objects/story-bridge-*.png) once per season on that season's
`home` palette, winter from its own snow sibling, keys `east-bridge-<state>-<season>`. The
story props (art-source/objects/story-<kind>.png) once on `home`, keys `story-prop-<kind>`:
src/scenes/story-props.ts takes the picture in place of its rectangles when the key exists.
The folder is outside the "glimpse art off" folders on purpose. Run by `npm run art:export`.
"""
import glob
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import export_glimpse as glimpse  # noqa: E402

px = glimpse.px
SRC = os.path.join(glimpse.SRC, "objects")
STATES = ("broken", "mended", "whole")


def sheet(name, pics, pal_of, family="story", extra=None):
    """Pictures of any sizes, each at the top left of a common cell, with its own size."""
    cell = (max(a.shape[1] for _, a in pics), max(a.shape[0] for _, a in pics))
    cols = min(glimpse.COLUMNS, len(pics))
    rows = (len(pics) + cols - 1) // cols
    out = np.zeros((rows * cell[1], cols * cell[0], 4), np.uint8)
    sizes = {}
    for n, (key, a) in enumerate(pics):
        x, y = (n % cols) * cell[0], (n // cols) * cell[1]
        h, w = a.shape
        out[y:y + h, x:x + w] = px.to_rgba(a, pal_of(key))
        sizes[key] = [w, h]
    glimpse.SEASON = "spring"  # keys below are whole already: write them as they are
    glimpse.write(family, name, out, cell, [k for k, _ in pics], sizes=sizes, extra=extra)


def main():
    palettes = {season: px.variant_palette(v) for season, v in glimpse.SEASONS}
    bridge = []
    for season in palettes:
        for state in STATES:
            path = os.path.join(SRC, f"story-bridge-{state}.png")
            if season == "winter":
                path = os.path.join(SRC, f"story-bridge-{state}-winter.png")
            bridge.append((f"east-bridge-{state}-{season}", px.read_indexed(path)))
    # One sheet, each cell on its own season's palette.
    sheet("story-bridge", bridge, lambda key: palettes[key.rsplit("-", 1)[1]])
    props = []
    for path in sorted(glob.glob(os.path.join(SRC, "story-*.png"))):
        kind = os.path.basename(path)[len("story-"):-len(".png")]
        if not kind.startswith(("bridge-", "carve-")):
            props.append((f"story-prop-{kind}", px.read_indexed(path)))
    sheet("story-props", props,
          lambda key: palettes["winter" if key.endswith("-winter") else "spring"])

    carvings = []
    for season in palettes:
        for path in sorted(glob.glob(os.path.join(SRC, "story-carve-*.png"))):
            name = os.path.basename(path)[len("story-carve-"):-len(".png")]
            if name.endswith("-winter"):
                continue
            own = os.path.join(SRC, f"story-carve-{name}-winter.png")
            if season == "winter" and os.path.exists(own):
                path = own
            carvings.append((f"carve-{name}-{season}", px.read_indexed(path)))
    sheet("story-carvings", carvings, lambda key: palettes[key.rsplit("-", 1)[1]])


if __name__ == "__main__":
    main()
