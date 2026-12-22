"""N4b (note 142): the hermit's tower as the game composes it, beside the approved forge and the approved outside.

    python3 art-source/interiors/wizard/review_n4b.py [PLAN.json]

The shell picture with the plan's built-ins from `interior-rooms.json` (or a list in PLAN.json) at 1x and 3x, a human,
a Brimmer and Rosmarin on the game's ground shadow, a night view (a stand in: the game's light map is not run
here), and every new piece at 4x. Writes `art-source/build/review/n4b-tower.png`.
"""
import importlib.util
import json
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("rn3b", os.path.join(HERE, "..", "dwarf", "review_n3b.py"))
b = importlib.util.module_from_spec(_s)
_s.loader.exec_module(b)
_t = importlib.util.spec_from_file_location("htower", os.path.join(HERE, "hand_tower.py"))
hand = importlib.util.module_from_spec(_t)
_t.loader.exec_module(hand)
TS, ROOT = b.TS, b.ROOT
FURN = os.path.join(ROOT, "art-source", "furniture", "wizard")
FLAT = ("rug-braided", "loose-pages", "window", "herb-string", "herb-string-b", "wizard-wall-lamp-0")
# the light of each piece: px from its left foot, radius
GLOW = {"wizard-wall-lamp-0": (8, -20, 56), "cauldron": (16, -8, 88), "hermit-stove": (16, -14, 64), "glass-orb-lamp-0": (8, -24, 48),
        "keepsake-shelf": (33, -28, 48), "hermit-counter": (45, -26, 56), "tall-shelf": (7, -40, 40), "night-table": (5, -24, 40)}


def pic(name, night=False):
    for n in ([name + "-lit", name + "-night"] if night else []) + [name]:
        for d in (HERE, FURN):
            if os.path.exists(os.path.join(d, n + ".png")):
                return b.indexed(os.path.join(d, n + ".png"))
    raise KeyError(name)


def tower(builtins, people, night=False):
    im = Image.new("RGBA", (368, 576), b.indexed(os.path.join(HERE, "tower-shell.png")).getpixel((0, 0)))
    im.alpha_composite(b.indexed(os.path.join(HERE, "tower-shell.png")))
    lights, items = [], []
    for i, (name, x, foot, *rest) in enumerate(builtins):
        p, lift = pic(name, night), rest[0] if rest else 0
        at = (int(x * TS), (foot + 1) * TS - lift - p.height)
        if name in FLAT:
            im.alpha_composite(p, at)
        else:
            items.append(((foot + 1) * TS - 4 + i * .004, at, p))
        if name in GLOW:
            dx, dy, r = GLOW[name]
            lights.append((at[0] + dx, (foot + 1) * TS - lift + dy, r))
    for who, x, row in people:
        layer = Image.new("RGBA", im.size)
        b.stand(layer, who, x, row)
        items.append(((row + 1) * TS - 2, (0, 0), layer))
    for _, at, p in sorted(items, key=lambda q: q[0]):
        im.alpha_composite(p, at)
    return b.night(im, lights) if night else im


def main():
    if len(sys.argv) > 1:
        builtins = json.load(open(sys.argv[1]))
    else:
        builtins = json.load(open(os.path.join(ROOT, "src", "content", "interior-rooms.json")))["maps"]["hermit-tower"]["builtins"]
    hair = ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots", "hair-short-front"]
    man = b.kf.person("human-m", hair)
    brim = b.kf.person("halfling-m", [h.replace("hair-", "hair-curls-") for h in hair])
    folk = [(man, 14, 29), (brim, 16, 28), (man, 12, 26), (brim, 14, 17), (man, 18, 19), (man, 19, 8), (brim, 3, 27)]
    day, dark = tower(builtins, folk), tower(builtins, folk[:1], True)
    shots = os.path.join(ROOT, "art-source", "build", "review", "n3-forge-ingame.png")
    forge = Image.open(shots).convert("RGBA").crop((0, 0, 942, 1010))  # the approved forge in game, 3x
    out = Image.new("RGBA", (16 * 4 + 368 * 3 + 942 + 10 + 368 * 1, 16 * 3 + 576 * 3 + 640), b.WALL)
    d = ImageDraw.Draw(out)
    out.alpha_composite(b.zoom(day, 3), (16, 28))
    x = 16 * 2 + 368 * 3
    d.text((16, 10), "the hermit's tower (3x)", fill=b.INK)
    d.text((x, 10), "approved: the forge in game (3x)", fill=b.INK)
    out.alpha_composite(forge, (x, 28))
    d.text((x, 1050), "1x, and night (1x and 2x; a stand in for the light map)", fill=b.INK)
    out.alpha_composite(day, (x, 1070))
    out.alpha_composite(b.zoom(dark, 1), (x + 380, 1070))
    out.alpha_composite(b.zoom(dark.crop((130, 0, 368, 340)), 2).crop((0, 0, 476, 680)), (x + 760, 1070))
    d.text((x + 960, 10), "approved outside (2x)", fill=b.INK)
    out.alpha_composite(b.zoom(b.indexed(os.path.join(ROOT, "art-source", "objects", "hermit-tower.png")), 2), (x + 960, 28))
    x, y, high = 16, 28 + 576 * 3 + 24, 0
    for n in hand.PIECES:
        p = b.zoom(pic(n), 4)
        if x + max(p.width, len(n) * 7) + 16 > out.width:
            x, y, high = 16, y + high + 26, 0
        d.text((x, y - 13), n, fill=b.INK)
        g = Image.new("RGBA", p.size, (138, 120, 112, 255))
        g.alpha_composite(p)
        out.alpha_composite(g, (x, y))
        x, high = x + max(p.width, len(n) * 7) + 16, max(high, p.height)
    out.save(os.path.join(b.OUT, "n4b-tower.png"))
    print("wrote art-source/build/review/n4b-tower.png", out.size)


if __name__ == "__main__":
    main()
