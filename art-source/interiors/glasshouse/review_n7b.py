"""N7b (note 142): the greenhouse and the farm cave before and after the review round.

    python3 art-source/interiors/glasshouse/review_n7b.py

Each room by day at 3x and 1x as the game composes it, with dug and wet squares and a human, the old pictures read from
the commit of N7a; then every changed piece at 8x. Writes `art-source/build/review/n7b-rooms.png`.
"""
import importlib.util
import io
import os
import subprocess

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("rn7a", os.path.join(HERE, "review_n7a.py"))
r = importlib.util.module_from_spec(_s)
_s.loader.exec_module(r)
b = r.b
BEFORE = "3f3f579a"
SETS = {"glasshouse": ("glass-shell", 4), "cave": ("cave-shell", 2)}
BOXES = [("mushroom-box", x, 1, 3) for x in range(2, 8)]


def old(folder, name):
    """A picture as N7a left it, None when it had none."""
    path = f"art-source/interiors/{folder}/{name}.png"
    got = subprocess.run(["git", "show", f"{BEFORE}:{path}"], cwd=b.ROOT, capture_output=True)
    if got.returncode:
        return None
    tmp = os.path.join(b.OUT, "n7b-before.tmp.png")
    Image.open(io.BytesIO(got.stdout)).save(tmp)
    im = b.indexed(tmp)
    os.remove(tmp)
    return im


def now(folder, name):
    p = os.path.join(HERE, "..", folder, name + ".png")
    return b.indexed(p) if os.path.exists(p) else None


def room(folder, get, pieces, people, dug=()):
    shell, over = SETS[folder]
    base = get(folder, shell)
    im = Image.new("RGBA", (base.width, base.height + over * 16), (23, 15, 11, 255))
    im.alpha_composite(base, (0, over * 16))
    im.alpha_composite(get(folder, shell + "-over"), (0, 0))
    day = get(folder, shell + "-day")
    if day:
        im.alpha_composite(day, (0, over * 16))
    d = ImageDraw.Draw(im)
    for x, y, wet in dug:
        c = ("#4e3722", "#3c2a19", "#5c4128") if wet else ("#9a7a4c", "#7f6339", "#ad8d5c")
        X, Y = x * 16, (over + y) * 16
        d.rectangle((X, Y, X + 15, Y + 15), fill=c[0], outline=c[1])
        for yy in (3, 8, 13):
            d.line((X + 1, Y + yy, X + 14, Y + yy), fill=c[1])
            d.line((X + 1, Y + yy - 1, X + 14, Y + yy - 1), fill=c[2])
    for n, x, foot, lift in pieces:
        pic = get(folder, n) or get(folder, n.removesuffix("-b"))
        im.alpha_composite(pic, (round(x * 16), (over + foot + 1) * 16 - pic.height - lift))
    for x, y in people:
        pic = b.kf.person("human-m", r.HAIR)
        im.alpha_composite(pic, (x * 16 + 8 - pic.width // 2, (over + y + 1) * 16 - pic.height))
    return im


def main():
    glass = [("window-wall", 0, -1, 0), *map(tuple, r.PLANS["glasshouse"]["builtins"]), *map(tuple, r.PLANS["glasshouse"]["front"])]
    lamp = ("cave-lantern", 5.625, 0, -4)
    bats = [lamp, ("bat-roost", 2, 0, 12), ("bat-roost-b", 7.25, 0, 14)]
    boxes = [lamp, *((n + ("-b" if x % 2 else ""), x, f, li) for n, x, f, li in BOXES)]
    dug = ((5, 6, 0), (6, 6, 1), (7, 6, 1), (5, 7, 0), (6, 7, 1), (8, 7, 0), (12, 13, 0), (13, 13, 1))
    rows = []
    for folder, pieces, people, soil in (("glasshouse", glass, [(9, 3), (6, 14)], dug), ("cave", bats, [(6, 4)], ()), ("cave", boxes, [(6, 4)], ())):
        a, z = (room(folder, g, pieces, people, soil) for g in (old, now))
        rows.append([("before (3x)", b.zoom(a, 3)), ("after (3x)", b.zoom(z, 3)), ("before (1x)", a), ("after (1x)", z)])
    line = []
    for n in ("bat-roost", "bat-roost-b", "mushroom-box", "mushroom-box-b"):
        for word, g in (("before", old), ("after", now)):
            pic = g("cave", n)
            if pic:
                line.append((f"{n} {word} (8x)", r.g.on_floor(b.zoom(pic, 8))))
    rows.append(line)
    w = 16 + max(sum(q.width + 16 for _, q in row) for row in rows)
    out = Image.new("RGBA", (w, 16 + sum(max(q.height for _, q in row) + 32 for row in rows)), b.WALL)
    d, y = ImageDraw.Draw(out), 16
    for row in rows:
        x = 16
        for n, q in row:
            d.text((x, y), n, fill=b.INK)
            out.alpha_composite(q.convert("RGBA"), (x, y + 16))
            x += q.width + 16
        y += max(q.height for _, q in row) + 32
    out.save(os.path.join(b.OUT, "n7b-rooms.png"))
    print("wrote n7b-rooms.png", out.size)


if __name__ == "__main__":
    main()
