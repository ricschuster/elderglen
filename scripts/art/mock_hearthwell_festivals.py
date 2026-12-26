#!/usr/bin/env python3
"""The art sheet of Hearthwell's own festivals (note 147 A6c): every piece on its season's real ground
with its shadow, under a row of approved buildings, people and the earlier festivals' pieces.

    python3 scripts/art/mock_hearthwell_festivals.py

Writes art-source/build/review/wild/a6c-pieces.png (git ignored). Run the art export first."""
import os

from PIL import Image, ImageDraw

from mock_green_hedge import LIGHTS, night, stage
from mock_wild_ground import OUT, Scene, big
from mock_wild_places import FRAMES

FRAMES["feast-cauldron"] = 4
LIGHTS.update({"feast-cauldron": (0, -0.6, 50), "feast-tree-lit": (0, -2.5, 84), "hall-tree-lit": (0, -1.5, 58), "pier-booth-lit": (0, -2, 44), "hall-candles-lit": (0, -1, 50),
               "hall-pudding-lit": (0, -1, 40), **{f"feast-table-{k}-lit": (0, -1.5, 60) for k in ("west", "east")},
               **{f"market-{k}-lit": (0, -1.6, 60) for k in ("lanterns", "curios", "trader", "hats")}})

ROWS = {
    "spring": ([("seed-stall", 9, 6), ("bunting-post", 13, 6), ("bunting", 15, 6), ("bunting-post", 17, 6), ("hat-counter", 20, 6), ("hat-mirror", 23, 6), ("hat-stand-a", 25, 6),
                ("hat-stand-b", 27, 6), ("parade-standard", 29, 6), ("ribbon-pole", 33, 6)], [("podge", 11, 6, "down"), ("alder", 12, 6, "down")], [("burrow-gardener", 4, 7)]),
    "summer": ([("lantern-stall", 9, 6), ("cake-board", 14, 6), ("cake-table-left", 18, 6), ("cake-table-middle", 22, 6), ("cake-table-right", 27, 6), ("costume-stall", 32, 6),
                ("flower-tub", 34, 6)], [("podge", 11, 6, "down"), ("alder", 12, 6, "down")], [("burrow-gardener", 4, 7)]),
    "winter": ([("frost-counter", 9, 7), ("feast-tree", 14, 7), ("gift-pile", 17, 7), ("feast-cauldron", 20, 7), ("feast-table-west", 25, 7), ("feast-table-east", 32, 7),
                ("market-lanterns", 2, 13), ("market-curios", 6, 13), ("market-trader", 10, 13), ("market-hats", 14, 13), ("pier-booth", 17, 13), ("hall-tree", 20, 13), ("hall-garland", 23, 11), ("hall-mantel", 29, 11),
                ("hall-wreath", 27, 11), ("hall-spread-a", 23, 13), ("hall-spread-b", 27, 13), ("hall-candles", 30, 13), ("hall-pudding", 33, 13)],
               [("podge", 11, 7, "down"), ("alder", 12, 7, "down")], [("burrow-gardener", 4, 8)]),
}


def strip(season, h, lit=False):
    stand, people, houses = ROWS[season]
    s = Scene(36, h, season)
    s.lay("earth", lambda x, y: True)
    s.grass(lambda x, y: True, "earth")
    if lit:                                                # the pieces that burn in the evening
        has = ("feast-tree", "feast-table", "market-", "pier-booth", "hall-tree", "hall-spread", "hall-candles", "hall-pudding")
        stand = [(n + "-lit" if n.startswith(has) else n, x, y) for n, x, y in stand]
    img = stage(s, season, (), stand, (), people, houses).img.convert("RGB")
    return night(img, stand) if lit else img


def main():
    os.makedirs(OUT, exist_ok=True)
    parts = [("Hat Parade; left of it the approved burrow and the A6a and A6b pieces, a Brimmer and a human", strip("spring", 8)), ("Cake Day", strip("summer", 8)),
             ("Midwinter Feast, Night Market, the hall's feast", strip("winter", 15)), ("the same in the evening, lit pictures", strip("winter", 15, True))]
    parts = [(t, big(i, 3)) for t, i in parts]
    out = Image.new("RGB", (parts[0][1].width, sum(i.height + 18 for _, i in parts)), (30, 28, 34))
    y = 0
    for text, img in parts:
        ImageDraw.Draw(out).text((6, y + 3), text, fill=(240, 236, 220))
        out.paste(img, (0, y + 18))
        y += img.height + 18
    out.save(os.path.join(OUT, "a6c-pieces.png"))


if __name__ == "__main__":
    main()
