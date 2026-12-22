"""N5a (note 142): Thalwen's cottage as the game composes it, beside the healer's house and Marl's tent.

    python3 art-source/interiors/shore/review_n5a.py

The room at 3x and 1x with a human, a Brimmer and Thalwen in it, a night stand in, the approved healer's house and
outside, Marl's tent, then every new piece at 8x. Writes `art-source/build/review/n5a-elf.png`.
"""
import importlib.util
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("rn3g", os.path.join(HERE, "..", "dwarf", "review_n3g.py"))
g = importlib.util.module_from_spec(_s)
_s.loader.exec_module(g)
b = g.b
PRE = "int-shore-"
# name, tile x, foot row, lift: as `interior-rooms.json` places them
BUILTINS = [["mat-seagrass", 5, 9], ["window", 3.625, 2, 1], ["window", 9.25, 2, 1], ["glass-float", 6.25, 1, -2],
            ["gull-names", 1.6875, 2, -10], ["shell-string", 11.3125, 2, -4], ["shell-lamp", 2.75, 2, 1], ["shell-lamp", 10.5, 2, 1],
            ["door-float", 8, 12, 4], ["pin-display", 6, 4], ["pin-counter", 5, 6], ["finds-shelf", 1, 6], ["cup-table", 11, 6],
            ["bed-thalwen", 1, 9], ["sea-chests", 11, 9]]
LIGHTS = [(112, 80, 144), (45, 48, 64), (178, 48, 64), (128, 210, 64)]


def main():
    hand = b.mod("hand", os.path.join(HERE, "hand_shore.py"))
    v3a = b.mod("rv3a", os.path.join(b.BR, "review_v3a.py"))
    pics = v3a.load_v2().pictures()
    pics.update({PRE + n: b.indexed(os.path.join(HERE, n + ".png")) for n in hand.NAMES})
    v3a.MAPS = ["healer"]
    data = v3a.dumps()

    def compose(d, prefix):
        b.PRE = prefix
        try:
            return b.game(d, pics)
        finally:
            b.PRE = "int-dwarf-"

    pics[PRE + "rim"] = pics["int-dwarf-rim"]
    empty = compose({"width": 14, "height": 16, "cells": {}, "builtins": [["elf-shell", 0, 15], *BUILTINS]}, PRE)
    lived = empty.copy()
    hair = ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots", "hair-short-front"]
    for who, x, y in ((g.resident("thalwen"), 9, 5), (b.kf.person("human-m", hair), 8, 8),
                      (b.kf.person("halfling-m", [h.replace("hair-", "hair-curls-") for h in hair]), 4, 9)):
        b.stand(lived, who, x, y)
    outside = g.on_floor(b.indexed(os.path.join(b.ROOT, "art-source", "objects", "beach-elf-house.png")))
    out_rows = [[("with a human, a Brimmer and Thalwen (3x)", b.zoom(lived, 3)), ("empty (3x)", b.zoom(empty, 3)),
                 ("approved: the outside (3x)", b.zoom(outside, 3))],
                [("1x", lived), ("night, a stand in for the light map (2x)", b.zoom(b.night(lived, LIGHTS), 2)),
                 ("approved: the healer's house (2x)", b.zoom(compose(data["healer"], "int-elf-"), 2))]]
    ingame = os.path.join(b.OUT, "n3g-n6b-ingame.png")
    if os.path.exists(ingame):
        out_rows[1].append(("Marl's tent, in game", Image.open(ingame).convert("RGBA").crop((16, 766, 592, 1390))))
    line, x = [], 0
    for n in hand.PIECES:
        im = g.on_floor(b.zoom(pics[PRE + n], 8))
        if x + im.width > 2400:
            out_rows.append(line)
            line, x = [], 0
        line.append((n, im))
        x += im.width + 16
    out_rows.append(line)
    w = 16 + max(sum(p.width + 16 for _, p in r) for r in out_rows)
    out = Image.new("RGBA", (w, 16 + sum(max(p.height for _, p in r) + 32 for r in out_rows)), b.WALL)
    d, y = ImageDraw.Draw(out), 16
    for r in out_rows:
        x = 16
        for n, p in r:
            d.text((x, y), n, fill=b.INK)
            out.alpha_composite(p, (x, y + 16))
            x += p.width + 16
        y += max(p.height for _, p in r) + 32
    out.save(os.path.join(b.OUT, "n5a-elf.png"))
    print("wrote art-source/build/review/n5a-elf.png", out.size)


if __name__ == "__main__":
    main()
