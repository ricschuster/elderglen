#!/usr/bin/env python3
"""export_portraits: the villager portraits (note 15, decision 1) into art/portraits/portraits.png.

Every art-source/portraits/<id>.png, 64 by 64 on the shared palette, under the key `portrait-<id>`. The PNG is
the source, whoever drew it: put another in its place and export. Run by `npm run art:export`; alone it changes
only this sheet.
"""
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import export_glimpse as glimpse  # noqa: E402
from export_story import sheet  # noqa: E402

px = glimpse.px
SRC = os.path.join(glimpse.SRC, "portraits")
# Drawn from the pencil pictures and approved in the shared palette's own colours (owner, 2026-12-31). The
# `home` palette is for the land: it greys the browns and turns the blues teal, Dilly's hair and overalls both.
TRUE_COLOURS = {"aurelle", "bramwell", "dilly", "dunmar", "korvi", "odette"}


def main():
    pics = []
    for path in sorted(glob.glob(os.path.join(SRC, "*.png"))):
        idx = px.read_indexed(path)
        if idx.shape != (64, 64):
            raise SystemExit(f"{path}: {idx.shape[1]} by {idx.shape[0]}, a portrait is 64 by 64")
        pics.append(("portrait-" + os.path.basename(path)[:-len(".png")], idx))
    home = px.variant_palette("home")
    sheet("portraits", pics, lambda key: px.PAL if key[len("portrait-"):] in TRUE_COLOURS else home, "portraits")


if __name__ == "__main__":
    main()
