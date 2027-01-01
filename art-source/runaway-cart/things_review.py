"""Review pictures of the track and the things on it, written to `art-source/build/review/`.

    python3 art-source/runaway-cart/things_review.py
"""
import glob
import math
import os

from PIL import Image, ImageDraw

from review import NIGHT, OUT, SUNSET, pic, rgba, sky
from things_kit import THINGS, canvas, read, strip

Z = 4


def sheet():
    names = sorted(os.path.basename(p)[:-4] for p in glob.glob(THINGS + "/*.png"))
    small = [n for n in names if not n.startswith("wheel-rim")]
    cells = [("goat in its cart", pic("goat-ride-0"))] + [(n, rgba(read(n))) for n in small]
    rims = [read(n) for n in names if n.startswith("wheel-rim")]
    nest = Image.new("RGBA", (rims[-1].shape[1] * 2, rims[-1].shape[0]))
    for k, a in enumerate(rims):  # every other rim inside the next, so they fit
        mid = nest.width // 4 * (1 + 2 * (k % 2))
        nest.alpha_composite(rgba(a), (max(0, mid - a.shape[1] // 2), (nest.height - a.shape[0]) // 2))
    cells.append(("wheel-rim-54, -65, -81 and wheel-rim-59, -76, -86", nest))
    wide, x, y, tall, spots = 430, 0, 0, 0, []
    for n, im in cells:
        w = max(im.width, len(n) * 6 // Z + 2) + 5
        if x + w > wide:
            x, y, tall = 0, y + tall, 0
        spots.append((n, im, x + 2, y + 5))
        x, tall = x + w, max(tall, im.height + 8)
    high = y + tall
    out = Image.new("RGB", (wide * Z, high * 2 * Z))
    for half, stops in enumerate((NIGHT, SUNSET)):
        s = sky(wide, high, stops)
        for n, im, x, y in spots:
            s.alpha_composite(im, (x, y))
        big = s.resize((wide * Z, high * Z), 0)
        d = ImageDraw.Draw(big)
        for n, im, x, y in spots:
            d.text((x * Z, (y - 4) * Z), n, (255, 255, 255))
        out.paste(big.convert("RGB"), (0, half * high * Z))
    out.save(os.path.join(OUT, "cart-things-sheet.png"))


class Scene:
    """A mocked picture, 384 x 216, drawn the way the game would."""

    def __init__(self, stops):
        self.im = sky(384, 216, stops)
        d = ImageDraw.Draw(self.im)
        for tone, base, peaks in ((1.12, 150, (30, 110, 200, 290, 370)), (0.72, 190, (70, 160, 250, 340))):
            c = tuple(min(255, int(v * tone)) for v in stops[len(stops) // 2])
            for k, px_ in enumerate(peaks):
                d.polygon([(px_ - 90, 216), (px_, base - 60 + k * 17 % 40), (px_ + 90, 216)], fill=c)

    def put(self, name, x, y, ax, ay):
        im = name if isinstance(name, Image.Image) else rgba(read(name))
        self.im.paste(im, (round(x) - ax, round(y) - ay), im)

    def lay(self, name, x0, y0, x1, y1):
        im = rgba(strip(canvas(384, 216), read(name), x0, y0, x1, y1))
        self.im.alpha_composite(im)

    def track(self, x0, y0, x1, y1, rail="rail", tie="sleeper", ends="", posts=(), hung=False):
        s = -(y1 - y0) / (x1 - x0)
        for x in posts:
            y = round(y0 - s * (x - x0))
            self.put("trestle-top", x, y, 7, -6)
            for yy in range(y + 15, 216, 16):
                self.put("trestle-post", x, yy, 3, 0)
        step = ("down-2", "down-1", "level", "up-1", "up-2")[round(max(-0.5, min(0.5, s)) * 4) + 2]
        x, n = x0 + 6, 0
        while x < x1 - 3:
            name = ("hang-plank", "hang-plank-broken", "")[n % 3] if hung else tie
            if name:
                self.put(f"{name}-{step}", x, y0 - s * (x - x0), 5, 0)
            x, n = x + 11, n + 1
        self.lay("hang-rail" if hung else rail, x0, y0, x1, y1)
        end = "hang-end" if hung else "track-end"
        if "l" in ends:
            self.put(f"{end}-left", x0, y0, 1, 4)
        if "r" in ends:
            self.put(f"{end}-right", x1, y1, 5, 4)

    def cart(self, goat, x, y, tilt=0.0):
        self.put(pic(goat).rotate(tilt, Image.NEAREST, center=(32, 52)), x, y, 32, 52)

    def wheel(self, r, hx, hy, turn, bx, by, goat=None):
        """Hub, radius, turn; the big bucket's floor centre, with or without the cart in it."""
        spokes = [(hx + math.cos(turn + k * math.pi / 4) * r, hy + math.sin(turn + k * math.pi / 4) * r)
                  for k in range(8)]
        for ex, ey in spokes:
            self.lay("wheel-spoke", hx, hy - 1, ex, ey - 1)
        self.put(f"wheel-rim-{r}", hx, hy, r + 4, r + 4)
        for ex, ey in spokes:
            self.put("bucket-small", ex, ey, 7, -2)
            self.put("wheel-clasp", ex, ey, 3, 3)
        self.lay("wheel-arm", hx, hy - 2, bx, by - 55)
        self.put("wheel-hub", hx, hy, 9, 9)
        self.put("bucket-big-back", bx, by, 26, 62)
        if goat:
            self.cart(goat, bx, by)
        self.put("bucket-big-front", bx, by, 26, 0)


def scene():
    a = Scene(NIGHT)
    a.put("water-0", 40, 208, 18, 0), a.put("water-0", 76, 208, 18, 0), a.put("water-0", 4, 208, 18, 0)
    a.wheel(54, 52, 148, 0.25, 62, 138, "goat-ride-0")
    a.put("splash-1", 40, 210, 13, 17)
    a.track(108, 120, 176, 138, posts=(126,), ends="l")
    a.track(176, 138, 212, 138, posts=(200,), ends="r")
    a.put("signal-wait", 190, 138, 9, 51)
    a.track(246, 150, 300, 126, ends="lr", posts=(273,))
    for k, (x, y) in enumerate(((216, 112), (230, 104), (244, 110), (262, 122), (278, 115))):
        a.put(f"carrot-{k % 2}", x, y, 5, 9)
    a.put("pie-ledge", 290, 70, 15, 0), a.put("pie", 290, 70, 12, 11), a.put("pie-steam-0", 290, 57, 7, 6)
    a.put("bell-still", 226, 58, 17, 13)
    for x in (322, 374):
        for y in range(-4, 140, 12):
            a.put("chain", x, y, 3, 0)
        a.put("chain-hook", x, 140, 5, 0)
    a.track(318, 150, 378, 150, ends="lr", hung=True)
    b = Scene(SUNSET)
    b.track(-4, 84, 70, 120, posts=(20, 50))
    b.track(70, 120, 118, 120, ends="r", posts=(90,))
    b.cart("goat-fast-0", 34, 103, -26)
    b.put("dust-1", 12, 92, 10, 11), b.put("spark-0", 20, 98, 3, 3)
    b.put("signal-passed", 100, 120, 9, 51)
    b.put("bell-rung", 140, 60, 17, 13)
    b.put("bell-hinge", 158, 110, 4, 2)
    b.track(158, 110, 220, 88, rail="rail-bell", ends="r")
    b.track(150, 186, 384, 186, ends="l", posts=(190, 244, 298, 352))
    b.put("trestle-brace", 217, 196, 23, 0)
    for k in range(4):
        b.put(f"carrot-{k % 2}", 168 + k * 15, 94 - k * 5, 5, 9)
    b.put("hay-wagon-back", 320, 186, 48, 62)
    b.put(pic("goat-hay-0", False), 316, 167, 32, 52)
    b.put("hay-wagon-front", 320, 186, 48, 62)
    b.put("straw-1", 346, 146, 24, 31), b.put("star-0", 250, 150, 6, 6)
    b.put("pie-ledge", 262, 70, 15, 0), b.put("pie", 262, 70, 12, 11), b.put("pie-steam-1", 262, 57, 7, 6)
    out = Image.new("RGB", (384 * 3, 216 * 6 + 384))
    for k, s in enumerate((a, b)):
        out.paste(s.im.convert("RGB").resize((1152, 648), 0), (0, k * 648))
        out.paste(s.im.convert("RGB"), (k * 400, 1296 + 20))
    out.crop((0, 0, 1152, 1296 + 250)).save(os.path.join(OUT, "cart-things-scene.png"))


if __name__ == "__main__":
    sheet()
    scene()
