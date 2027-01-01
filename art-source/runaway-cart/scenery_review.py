"""Review pictures of the scenery, each ride with its track, written to `art-source/build/review/`.

    python3 art-source/runaway-cart/scenery_review.py [pieces]
"""
import os
import sys

import numpy as np
from PIL import Image

from review import OUT, rgba
from scenery_kit import read, SCENERY
from things_review import Scene


class Ride(Scene):
    def __init__(self, back, x=0, y=0):
        self.im = Image.new("RGBA", (384, 216))
        self.wall(back, x, y)

    def wall(self, name, x=0, y=0):
        """A picture that repeats both ways."""
        im = rgba(read(name))
        for i in range(x % im.width - im.width, 384, im.width):
            for j in range(y % im.height - im.height, 216, im.height):
                self.im.alpha_composite(im.crop((max(0, -i), max(0, -j), im.width, im.height)), (max(0, i), max(0, j)))

    def strip(self, name, x, y, up=False):
        """A strip with its top row at y; the rest down (or up) is its last (or first) row's colour."""
        a = read(name)
        im = rgba(a)
        if up:
            self.im.paste(im.getpixel((0, 0)), (0, 0, 384, max(0, y)))
        else:
            self.im.paste(im.getpixel((0, im.height - 1)), (0, min(216, y + im.height), 384, 216))
        for i in range(x % im.width - im.width, 384, im.width):
            self.im.paste(im, (i, y), im)

    def piece(self, name, x, y, alpha=1.0):
        im = rgba(read(name))
        if alpha < 1:
            im.putalpha(im.getchannel("A").point(lambda v: round(v * alpha)))
        layer = Image.new("RGBA", self.im.size)
        layer.paste(im, (x, y))
        self.im.alpha_composite(layer)

    def down(self, name, x, y, step=1):
        h = read(name).shape[0]
        while -h < y < 216 or (step > 0 and y <= -h):
            self.piece(name, x, y)
            y += h * step

    def food(self, *spots):
        for k, (x, y) in enumerate(spots):
            self.put(f"carrot-{k % 2}", x, y, 5, 9)

    def crag(self, x, y, light=""):
        """The rock under a pie outdoors; `light` is "-day", "-gold" or "-dusk" on the Last Mile."""
        self.piece(f"pie-crag{light}", x - 23, y - 12), self.down(f"pie-crag-down{light}", x - 23, y + 28)

    def pie(self, x, y, inside, light=""):
        if inside:
            self.piece("pie-nook", x - 23, y - 34), self.down("pie-nook-down", x - 23, y + 18)
        else:
            self.crag(x, y, light)
        self.put("pie-ledge", x, y, 15, -6), self.put("pie", x, y, 12, 5), self.put("pie-steam-0", x, y, 7, 13)

    def bell(self, x, y, inside):
        """(x, y) is the bell's pivot."""
        if inside:
            self.piece("bell-beam", x - 23, y - 26), self.down("bell-beam-up", x - 23, y - 42, -1)
        else:
            self.piece("bell-post", x - 17, y - 23), self.down("bell-post-down", x + 20, y + 5)
        self.put("bell-still", x, y, 17, 13)


def road(s, goat="goat-ride-0"):
    """The same stretch for every ride: a dip, a gap, a climb."""
    s.track(-4, 116, 70, 146, posts=(20,))
    s.track(70, 146, 150, 146, ends="r", posts=(74, 128))
    s.track(216, 152, 300, 128, ends="l", posts=(232, 286))
    s.track(300, 128, 390, 150, posts=(340,))
    s.food((100, 126), (114, 126), (168, 106), (183, 100), (198, 106), (250, 122), (265, 118))
    s.cart(goat, 50, 138, -22)


def rides():
    a = Ride("pit-sky")
    a.strip("pit-far", -30, 62), a.piece("pit-tower", 196, 46), a.strip("pit-near", -40, 128)
    a.piece("pit-shed", 322, 128), a.piece("pit-heap", 128, 152)
    a.pie(338, 76, False)
    road(a)
    b = Ride("drop-sky")
    b.piece("drop-moon", 226, 14)
    b.strip("drop-far", -60, 52), b.piece("drop-cloud", 26, 48), b.strip("drop-mist", 0, 128)
    b.piece("drop-spire", 156, 96), b.strip("drop-near", -130, 138)
    b.pie(338, 76, False)
    road(b, "goat-fast-0")
    c = Ride("gorge-wall")
    for k, x in enumerate((92, 300)):
        c.down(f"gorge-fall-{k}", x, 18 * k)
        c.piece(f"gorge-foam-{k}", x - 14, 150 + 32)  # 32 below the top row of gorge-near, which hides its foot
    c.piece("gorge-lip", 292, 10)
    c.wall("gorge-far", 14, 0), c.piece("gorge-fern", 208, 0), c.strip("gorge-near", -32, 150)
    c.pie(344, 72, False)
    road(c)
    d = Ride("hall-wall")
    for x, y in ((150, 44), (342, 44), (6, 74)):
        lamp(d, "hall", x, y)
    d.piece("hall-banner", 82, 30), d.wall("hall-pillar", -30, 0)
    d.piece("hall-face", 154, 126)
    d.bell(184, 62, True), d.pie(340, 76, True)
    road(d)
    e = Ride("cave-wall")
    e.down("cave-pillar", 232, 0)
    for x, y in ((18, 64), (288, 100)):
        e.piece("cave-glow", x - 8, y - 14, .25), e.piece("cave-crystal-1", x, y)
    e.strip("cave-top", 0, -14, True), e.strip("cave-low", 20, 150)
    e.piece("cave-shard-0", 150, 150)
    e.pie(338, 82, True)
    road(e)
    out = [a, b, c, d, e]
    for n in ("day", "gold", "dusk"):
        m = Ride(f"mile-{n}-sky")
        m.piece(f"mile-{n}-sun", 270, {"day": 14, "gold": 44, "dusk": 74}[n])
        m.strip(f"mile-{n}-far", -150, 90), m.strip(f"mile-{n}-mid", -60, 118)
        m.piece(f"mile-{n}-farm", 312, 112), m.strip(f"mile-{n}-near", -20, 160)
        m.piece(f"mile-{n}-pines", 6, 130), m.piece(f"mile-{n}-scarecrow", 176, 156)
        m.bell(184, 56, False), m.pie(338, 76, False, f"-{n}")
        road(m, "goat-rise" if n == "gold" else "goat-ride-0")
        out.append(m)
    g = Ride("cellar-wall")
    g.piece("cellar-shelf", 152, 56), g.piece("cellar-shelf", 252, 60), lamp(g, "cellar", 224, 50)
    g.strip("cellar-low", 0, 158), g.piece("cellar-sacks", 150, 162), g.piece("cellar-barrel", 18, 158)
    g.strip("cellar-top", 0, -6, True)
    g.pie(346, 84, True)
    road(g)
    return out + [g]


def lamp(s, kind, x, y):
    """A hanging lantern, (x, y) the middle of its flame: two soft discs, rod, lantern."""
    s.piece(f"{kind}-glow", x - 31, y - 31, .22)
    s.piece("hall-glow-core", x - 17, y - 17, .3)
    for yy in range(y - 30, -16, -16):
        s.piece("hall-rod", x - 1, yy)
    s.piece(f"{kind}-lantern" if kind == "hall" else "cellar-lamp", x - 8, y - 14)


def seams():
    """Every strip: the step over the seam must look like the steps beside it."""
    for f in sorted(os.listdir(SCENERY)):
        a = read(f[:-4])
        ways = [1] if a.shape[1] >= 384 else []
        if f[:-4].endswith(("-wall", "-down", "-up", "-pillar", "-rod")) or "-down-" in f or "-fall-" in f or f == "gorge-far.png":
            ways.append(0)
        for axis in ways:
            d = (a != np.roll(a, -1, axis)).sum(1 - axis)  # changes between each line and the next
            at, top = int(d[-1]), int(np.sort(d[:-1])[-max(1, len(d) // 50)])
            print(f"{'ok  ' if at <= top else 'SEAM'} {f[:-4]:16} {'x' if axis else 'y'} {at:3} usual {np.median(d):.0f}, busy {top}")


if __name__ == "__main__":
    all_ = rides()
    for z, name in ((2, "cart-scenery"), (1, "cart-scenery-1x")):
        w, h = 384 * z + 8, 216 * z + 8
        out = Image.new("RGB", (w * 3, h * 3))
        for k, s in enumerate(all_):
            out.paste(s.im.convert("RGB").resize((384 * z, 216 * z), 0), (k % 3 * w, k // 3 * h))
        out.save(os.path.join(OUT, name + ".png"))
    if "pieces" in sys.argv:
        seams()
