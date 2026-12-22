"""N7a (note 142): the greenhouse and the farm cave as the game composes them, beside approved rooms.

    python3 art-source/interiors/glasshouse/review_n7a.py [glasshouse | cave]

The room at 3x and 1x with a human in it, dug and planted squares, a night stand in, the approved outside, barn and hall,
then every new piece at 8x. Writes `art-source/build/review/n7a-greenhouse.png` and `n7a-cave.png`.
"""
import importlib.util
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("rn3g", os.path.join(HERE, "..", "dwarf", "review_n3g.py"))
g = importlib.util.module_from_spec(_s)
_s.loader.exec_module(g)
b = g.b
HAIR = ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots", "hair-short-front"]
# name, tile x, foot row, lift: as `interior-rooms.json` places them, back to front
PLANS = {
    "glasshouse": {
        "over": 64, "shell": "glass-shell", "file": "n7a-greenhouse.png", "outside": "greenhouse-v2.png",
        "builtins": [["fern-pots", 1, 0, 0], ["pot-shelf", 4.5, 0, 0], ["house-lamp", 9.5, 0, 8], ["stone-trough", 11.5, 0, 0],
                     ["tool-hooks", 15.5, 0, 6]],
        "front": [["door-lamp", 10.25, 17, 3]],
        "people": [("human-m", 9, 3), ("human-m", 6, 14)],
    },
    "cave": {
        "over": 32, "shell": "cave-shell", "file": "n7a-cave.png", "outside": "cliff-cave.png",
        "builtins": [["cave-lantern", 5.625, 0, -4]],
        "front": [],
        "people": [("human-m", 6, 4)],
    },
}


def main(name):
    p = PLANS[name]
    sys.path.insert(0, os.path.join(HERE, "..", name))
    hand = b.mod("hand", os.path.join(HERE, "..", name, f"hand_{name}.py"))
    pics = {n: b.indexed(os.path.join(HERE, "..", name, n + ".png")) for n in hand.NAMES}
    over = p["over"]
    shell = pics[p["shell"]]
    room = Image.new("RGBA", (shell.width, shell.height + over), b.VOID if hasattr(b, "VOID") else (23, 15, 11, 255))
    room.alpha_composite(shell, (0, over))
    room.alpha_composite(pics[p["shell"] + "-over"], (0, 0))

    def put(im, rows):
        for n, x, foot, lift in rows:
            pic = pics[n]
            im.alpha_composite(pic, (round(x * 16), over + (foot + 1) * 16 - pic.height - lift))
    put(room, p["builtins"])
    lived = room.copy()
    if name == "glasshouse":
        d = ImageDraw.Draw(lived)
        for x, y, wet in ((5, 6, 0), (6, 6, 1), (7, 6, 1), (5, 7, 0), (6, 7, 1), (11, 8, 0), (12, 8, 0)):
            c = ("#4e3722", "#3c2a19", "#5c4128") if wet else ("#9a7a4c", "#7f6339", "#ad8d5c")
            X, Y = x * 16, over + y * 16
            d.rectangle((X, Y, X + 15, Y + 15), fill=c[0], outline=c[1])
            for yy in (3, 8, 13):
                d.line((X + 1, Y + yy, X + 14, Y + yy), fill=c[1])
                d.line((X + 1, Y + yy - 1, X + 14, Y + yy - 1), fill=c[2])
    alt = None
    if name == "cave":  # the two choices of note 66
        alt = lived.copy()
        put(alt, [["bat-roost", 2, 0, 12], ["bat-roost", 7.25, 0, 14]])
        put(lived, [["mushroom-box", x, 1, 3] for x in range(2, 8)])
        icons = os.path.join(b.ROOT, "art-source", "icons-forage")
        fruit = [f for f in sorted(os.listdir(icons)) if f.endswith(".png")][:5]
        for f, (x, y) in zip(fruit, ((2, 4), (4, 3), (7, 5), (8, 4), (3, 5))):
            alt.alpha_composite(b.indexed(os.path.join(icons, f)), (x * 16, over + y * 16))
    for who, x, y in p["people"]:
        pic = b.kf.person(who, HAIR)
        lived.alpha_composite(pic, (x * 16 + 8 - pic.width // 2, over + (y + 1) * 16 - pic.height))
    put(room, p["front"])
    put(lived, p["front"])
    outside = g.on_floor(b.indexed(os.path.join(b.ROOT, "art-source", "objects", p["outside"])))
    barn = Image.open(os.path.join(b.OUT, "n2f-farm-ingame.png")).convert("RGBA").crop((0, 30, 830, 660))
    hall = Image.open(os.path.join(b.OUT, "v6n4-hall-3x.png")).convert("RGBA").crop((760, 300, 1660, 1200))
    rows = [[("with a human (3x)", b.zoom(lived, 3)), *([("fruit bats (3x)", b.zoom(alt, 3))] if alt else []), ("empty (3x)", b.zoom(room, 3))],
            [("1x", lived), ("approved: the outside (3x)", b.zoom(outside, 3)), ("approved: the barn (3x)", barn), ("approved: the hall (3x)", hall)]]
    line, x = [], 0
    for n in hand.PIECES:
        im = g.on_floor(b.zoom(pics[n], 8))
        if x + im.width > 2000:
            rows.append(line)
            line, x = [], 0
        line.append((n, im))
        x += im.width + 16
    rows.append(line)
    w = 16 + max(sum(q.width + 16 for _, q in r) for r in rows)
    out = Image.new("RGBA", (w, 16 + sum(max(q.height for _, q in r) + 32 for r in rows)), b.WALL)
    d, y = ImageDraw.Draw(out), 16
    for r in rows:
        x = 16
        for n, q in r:
            d.text((x, y), n, fill=b.INK)
            out.alpha_composite(q, (x, y + 16))
            x += q.width + 16
        y += max(q.height for _, q in r) + 32
    out.save(os.path.join(b.OUT, p["file"]))
    print("wrote", p["file"], out.size)


if __name__ == "__main__":
    for n in sys.argv[1:] or PLANS:
        main(n)
