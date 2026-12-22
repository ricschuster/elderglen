"""N3g and N6b (note 142): Maren's room and Marl's tent as the game composes them.

    python3 art-source/interiors/dwarf/review_n3g.py maren|tent

The room (`review_n3b.py`'s composer) at 3x and 1x with a human and a Brimmer standing in it, the resident too; the
approved mine hall and forge beside it (for the tent also its approved outside); a night stand in; each new piece
at 8x. Writes `art-source/build/review/n3g-maren.png` or `n6b-tent.png`.
"""
import importlib.util
import json
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("rn3b", os.path.join(HERE, "review_n3b.py"))
b = importlib.util.module_from_spec(_s)
_s.loader.exec_module(b)
TS = b.TS
ROOMS = {
    # map, prefix, the hand script, its people (who, tile x, row), night lights (px x, y, radius), the file
    "maren": ("mine-room", "int-dwarf-", "dwarf/hand_maren.py", [("human", 9, 8), ("brimmer", 5, 7), ("maren", 3, 4)],
              [(120, 40, 34), (24, 136, 90), (200, 120, 90)], "n3g-maren.png"),
    "tent": ("quarry-tent", "int-tent-", "tent/hand_tent.py", [("human", 7, 5), ("brimmer", 4, 8), ("marl", 4, 5)],
             [(96, 56, 128)], "n6b-tent.png"),
}


def resident(name):
    """A villager from `villager-looks.json`, as `review_n3b.korvi`."""
    path = os.path.join(b.ROOT, "src", "content", "villager-looks.json")
    raw = json.load(open(path))
    looks = raw.get("looks") or raw.get("villagers") or raw
    keep, load = looks["korvi"], json.load
    looks["korvi"] = looks[name]
    json.load = lambda f: raw
    try:
        return b.korvi()
    finally:
        json.load, looks["korvi"] = load, keep


def on_floor(p):
    g = Image.new("RGBA", p.size, (138, 120, 112, 255))
    g.alpha_composite(p)
    return g


def main():
    which = sys.argv[1]
    room, pre, script, people, lights, name = ROOMS[which]
    hand = b.mod("hand", os.path.join(HERE, "..", script))
    v3a = b.mod("rv3a", os.path.join(b.BR, "review_v3a.py"))
    pics = v3a.load_v2().pictures()
    pics.update({pre + n: b.indexed(os.path.join(os.path.dirname(hand.__file__), n + ".png")) for n in hand.NAMES})
    v3a.MAPS = ["mine", "forge", *([room] if which == "maren" else [])]
    data = v3a.dumps()
    if which == "tent":  # one shell picture, no cells to dump
        plan = json.load(open(os.path.join(b.ROOT, "src", "content", "interior-rooms.json")))["maps"][room]
        data[room] = {"width": 12, "height": 13, "cells": {}, "builtins": [[plan["shell"], 0, 12], *plan["builtins"]]}
        pics[pre + "rim"] = pics["int-dwarf-rim"]

    def compose(m, prefix="int-dwarf-"):
        b.PRE = prefix
        try:
            return b.game(data[m], pics)
        finally:
            b.PRE = "int-dwarf-"

    hair = ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots", "hair-short-front"]
    who = {"human": b.kf.person("human-m", hair),
           "brimmer": b.kf.person("halfling-m", [h.replace("hair-", "hair-curls-") for h in hair])}
    who[people[2][0]] = resident(people[2][0])
    empty = compose(room, pre)
    lived = empty.copy()
    for n, x, row in people:
        b.stand(lived, who[n], x, row)
    out_rows = [[("with a human, a Brimmer and the resident (3x)", b.zoom(lived, 3)), ("empty (3x)", b.zoom(empty, 3))],
                [("1x", lived), ("approved: the mine hall", compose("mine")), ("approved: the forge", compose("forge")),
                 ("night, a stand in for the light map (2x)", b.zoom(b.night(lived, lights), 2))]]
    if which == "tent":
        out_rows[1].append(("approved outside (2x)", b.zoom(on_floor(b.indexed(
            os.path.join(b.ROOT, "art-source", "objects", "quarry-tent.png"))), 2)))
    line, x = [], 0
    for n in hand.NAMES:
        p = pics[pre + n]
        z = 8 if p.width <= 64 else 3
        im = on_floor(b.zoom(p, z))
        if x + im.width > 1500:
            out_rows.append(line)
            line, x = [], 0
        line.append((n, im))
        x += im.width + 16
    out_rows.append(line)
    w = 16 + max(sum(p.width + 16 for _, p in r) for r in out_rows)
    out = Image.new("RGBA", (w, 16 + sum(max(p.height for _, p in r) + 32 for r in out_rows)), b.WALL)
    d = ImageDraw.Draw(out)
    y = 16
    for r in out_rows:
        x = 16
        for n, p in r:
            d.text((x, y), n, fill=b.INK)
            out.alpha_composite(p, (x, y + 16))
            x += p.width + 16
        y += max(p.height for _, p in r) + 32
    out.save(os.path.join(b.OUT, name))
    print("wrote art-source/build/review/" + name, out.size)


if __name__ == "__main__":
    main()
