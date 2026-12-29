"""Paint shot `forgotten` of the story film (note 151): the map that forgets the road.

Writes art-source/film/pictures/forgotten.png (the table and the bare paper), forgotten-ink.png (all that was ever
drawn on it) and forgotten-when.png (gray: how late each inked pixel goes, 0 first, 255 last). The
road goes from the far east to the west, then the valley. Refuses to overwrite without --force.
"""

import json
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art-source" / "title"))
from title_common import clean, noise1, noise2, rgb  # noqa: E402

OUT = ROOT / "art-source" / "film" / "pictures"
W, H = 640, 360
YY, XX = np.mgrid[0:H, 0:W]
LAND = json.loads((OUT / "land.json").read_text())


def ramp(text):
    return np.array([rgb(c) for c in text.split()], float)


WOOD = ramp("1b1220 281a24 3a2529 50332d 6b4532 88593a a47245")
PAPER = ramp("5b4038 7d5b45 a07b57 bd996b d3b482 e3ca9a efdcb2 f8ebc8")
INK = {"dark": rgb("4a2c2a"), "mid": rgb("744a38"), "soft": rgb("9b7252"), "water": rgb("5f8290"), "wash": rgb("a9b69c"),
       "leaf": rgb("8b8f58"), "green": rgb("bfb981"), "stone": rgb("b9a58a"), "red": rgb("a34a38")}


def edge(n, seed):
    """A torn paper edge: long waves and small nicks."""
    return 2.2 * noise1(n, 46, seed) + 1.1 * noise1(n, 9, seed + 1) + 0.6 * noise1(n, 3, seed + 2)


def paper_mask():
    top, foot = 24 + edge(W, 3), 337 + edge(W, 5)
    left, right = 54 + edge(H, 7), 584 + edge(H, 9)
    m = (YY > top[None, :] + (XX - 320) * 0.012) & (YY < foot[None, :] + (XX - 320) * 0.012)
    m &= (XX > left[:, None]) & (XX < right[:, None])
    # one worn corner and a small tear
    m &= ~((XX - 584) + (YY - 24) * -1 > -13 + 3 * noise1(H, 5, 11)[:, None])
    m &= ~((np.abs(XX - 232 - 0.3 * (YY - 330)) < (YY - 322) * 0.28) & (YY > 322))
    return m


def light():
    """Candle light from the upper left, falling off along the paper's own unevenness."""
    far = np.hypot((XX - 60) / 1.25, YY - 40) / 420
    return 1.05 - far * 0.78


def table():
    v = np.zeros((H, W))
    grain = noise2(H, W, 2.2, 70, 21) * 0.5 + noise2(H, W, 5, 130, 22) * 0.6
    boards = [0, 71, 148, 222, 301, 360]
    for i, (a, b) in enumerate(zip(boards, boards[1:])):
        v[a:b] = grain[a:b] * 0.9 + 0.35 * noise1(6, 1, 30)[i]
        knot = np.hypot((XX - (90 + i * 131 % 560)) / 3.2, YY - (a + b) / 2)
        v = np.where((YY >= a) & (YY < b) & (knot < 11), 0.8 * np.sin(knot * 1.5), v)
    idx = np.round(2.1 + v * 0.9 + light() * 2.3)
    for y in boards[1:-1]:
        seam = y + np.round(noise1(W, 60, y)).astype(int)
        idx[seam, np.arange(W)] = 0
        idx[np.minimum(H - 1, seam + 1), np.arange(W)] += 1
    return clean(np.clip(idx, 0, 6).astype(int), np.ones((H, W), bool), 2)


def ground(mask):
    v = 5.7 + 0.55 * noise2(H, W, 26, 48, 41) + 0.35 * noise2(H, W, 7, 13, 42) + (light() - 0.75) * 2.6
    # the folds of a map that was carried: a lit side and a shaded one
    for x in (187, 319, 452):
        at = x + np.round(1.2 * noise1(H, 30, x)).astype(int)
        d = XX - at[:, None]
        v += np.where(d == 0, -1.3, 0) + np.where((d > 0) & (d < 5 + 3 * noise1(H, 11, x + 1)[:, None]), 0.55, 0)
        v += np.where((d < 0) & (d > -9 - 4 * noise1(H, 14, x + 2)[:, None]), -0.4, 0)
    at = 181 + np.round(1.2 * noise1(W, 30, 77)).astype(int)
    d = YY - at[None, :]
    v += np.where(d == 0, -1.2, 0) + np.where((d > 0) & (d < 5 + 3 * noise1(W, 11, 78)[None, :]), 0.5, 0)
    v += np.where((d < 0) & (d > -8 - 4 * noise1(W, 14, 79)[None, :]), -0.35, 0)
    # browned toward the edge
    inside = np.zeros((H, W))
    m = mask.copy()
    for _ in range(22):
        m &= np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)
        inside += m
    v -= np.clip(1 - inside / (12 + 9 * noise2(H, W, 14, 22, 43)), 0, 1) * 1.7
    # an old stain
    ring = np.abs(np.hypot(XX - 520, (YY - 292)) - 23 - 1.5 * noise2(H, W, 9, 9, 44))
    v -= np.where(ring < 1.5, 0.7, 0) * (noise2(H, W, 12, 12, 45) > -0.35)
    idx = clean(np.clip(np.round(v), 1, 7).astype(int), mask, 2)
    rim = mask & ~(np.roll(mask, 1, 0) & np.roll(mask, 1, 1))
    idx[rim] = np.minimum(7, idx[rim] + 2)
    low = mask & ~(np.roll(mask, -1, 0) & np.roll(mask, -1, 1))
    idx[low] = 1
    return idx


# ------------------------------------------------------------------------------------- the ink


class Ink:
    """The drawing, with the moment each pixel goes."""

    def __init__(self):
        self.im = Image.new("RGBA", (W, H))
        self.d = ImageDraw.Draw(self.im)
        self.when = np.zeros((H, W), float)

    def go(self, when, draw):
        """Draw with draw(d); what it touched goes at `when` (a number or a field)."""
        piece = Image.new("RGBA", (W, H))
        draw(ImageDraw.Draw(piece))
        self.im.alpha_composite(piece)
        hit = np.asarray(piece)[..., 3] > 0
        self.when = np.where(hit, when, self.when)


def on_map(x, y):
    return x * 0.76 + 76, y * 0.80 + 20


def hand_line(d, pts, colour, width=1, seed=0, dash=None):
    """A pen line that is not quite steady."""
    r = random.Random(seed)
    out = [(x + r.uniform(-0.6, 0.6), y + r.uniform(-0.6, 0.6)) for x, y in pts]
    if dash is None:
        d.line(out, fill=colour, width=width)
        return
    run = 0.0
    for a, b in zip(out, out[1:]):
        n = max(1, int(math.dist(a, b)))
        for i in range(n):
            if (run + i) % (dash[0] + dash[1]) < dash[0]:
                x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
                d.rectangle((x, y, x + width - 1, y + width - 1), fill=colour)
        run += n


def mountain(d, x, y, w, h, seed):
    r = random.Random(seed)
    top = (x + r.randint(-2, 2), y - h)
    left = [(x - w, y), (x - w * 0.55, y - h * 0.42 + r.randint(-2, 2)), (x - w * 0.3, y - h * 0.62), top]
    right = [top, (x + w * 0.28, y - h * 0.55), (x + w * 0.5, y - h * 0.46 + r.randint(-2, 2)), (x + w, y)]
    d.polygon([top, *right[1:], (x + w * 0.2, y), (x + w * 0.05, y - h * 0.4)], fill=INK["stone"])
    d.line(left, fill=INK["mid"])
    d.line(right, fill=INK["dark"])
    d.line([(q[0] + 1, q[1]) for q in right[:3]], fill=INK["dark"])
    for i in range(4):
        a = x + w * (0.18 + i * 0.17)
        b = y - h * (0.62 - i * 0.14)
        d.line([(a, b), (a + 2, b + h * 0.2), (a + 1, b + h * 0.36 - i)], fill=INK["mid"])


def tree(d, x, y, z, pine):
    x, y = round(x), round(y)
    if pine:
        for i in range(3):
            w, top = 2 + i, y - z + i * 3
            d.polygon([(x, top - 3), (x + w, top + 1), (x - w, top + 1)], fill=INK["leaf"])
            d.line([(x, top - 3), (x + w, top + 1)], fill=INK["dark"])
            d.point((x - w, top + 1), INK["dark"])
        d.line([(x, y - z + 8), (x, y)], fill=INK["dark"])
    else:
        d.line([(x, y - 3), (x, y)], fill=INK["dark"])
        d.ellipse((x - 4, y - 10, x + 4, y - 3), fill=INK["green"], outline=INK["mid"])
        d.line([(x + 1, y - 3), (x + 4, y - 5), (x + 4, y - 8)], fill=INK["dark"])
        d.point([(x - 1, y - 7), (x + 1, y - 5)], INK["mid"])


def cottage(d, x, y, z, chimney):
    x, y = round(x), round(y)
    d.rectangle((x - z, y - z, x + z, y), fill=rgb("e9d3a4"), outline=INK["dark"])
    d.polygon([(x - z - 2, y - z), (x - z + 2, y - 2 * z), (x + z - 2, y - 2 * z), (x + z + 2, y - z)], fill=INK["red"], outline=INK["dark"])
    d.line([(x - z + 2, y - z - 2), (x + z - 1, y - z - 2)], fill=rgb("7c3530"))
    c = x + chimney * (z - 3)
    d.rectangle((c, y - 2 * z - 3, c + 1, y - 2 * z + 1), fill=INK["dark"])
    d.rectangle((x - 1, y - z + 3, x + 1, y), fill=INK["dark"])


def lamp_mark(d, x, y):
    """The sign for a road lamp: a small rayed point."""
    x, y = round(x), round(y)
    d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=INK["red"])
    for dx, dy in ((0, -4), (0, 4), (-4, 0), (4, 0), (-3, -3), (3, -3), (-3, 3), (3, 3)):
        d.point((x + dx, y + dy), INK["red"])


def drawing():
    ink = Ink()
    r = random.Random(12)
    # the road takes the first two thirds, east to west; the valley and the country go last
    road = 0.60 * (1 - (XX - 90) / 440) + 0.03
    last = 0.74
    country = 0.66 + 0.10 * noise2(H, W, 40, 60, 51)
    river = [on_map(x, y) for x, y in ((150, 132), (134, 150), (120, 178), (100, 214), (90, 246), (100, 276), (108, 312), (122, 362))]
    fine = []
    for a, b in zip(river, river[1:]):
        fine += [(a[0] + (b[0] - a[0]) * i / 6, a[1] + (b[1] - a[1]) * i / 6) for i in range(6)]
    fine.append(river[-1])

    def water(d):
        for i, (x, y) in enumerate(fine[:-1]):
            w = 3 + 4 * i / len(fine)
            q = fine[i + 1]
            d.polygon([(x - w, y), (x + w, y), (q[0] + w, q[1]), (q[0] - w, q[1])], fill=INK["wash"])
        for side in (-1, 1):
            pts = [(x + side * (3 + 4 * i / len(fine)), y) for i, (x, y) in enumerate(fine)]
            hand_line(d, pts, INK["water"], seed=5 + side)
        for i in range(2, len(fine) - 1, 3):
            x, y = fine[i]
            d.line([(x - 2 + i % 2 * 2, y), (x + i % 2 * 2, y + 1)], fill=INK["water"])

    ink.go(last, water)

    peaks = [(40, 142, 20, 24), (104, 132, 25, 33), (196, 138, 27, 42), (152, 144, 17, 22), (262, 140, 24, 30), (334, 134, 30, 48), (300, 146, 18, 24),
             (400, 142, 22, 31), (456, 136, 28, 40), (432, 149, 15, 18), (520, 142, 24, 29), (586, 138, 26, 38)]
    ink.go(country, lambda d: [mountain(d, *on_map(x, y), w, h, i) for i, (x, y, w, h) in enumerate(sorted(peaks, key=lambda q: q[1]))])

    ways = [[on_map(*p) for p in way["points"]] for way in LAND["roads"]]
    near = {tuple(p) for way in LAND["roads"] for p in way["points"]}

    def free(x, y, gap):
        """Room for a tree: off the roads, the houses and the river."""
        if any(math.dist((x, y), p) < gap for p in near):
            return False
        if x < 80 and y > 288 and y < 338:
            return False
        if any(abs(x - q["x"]) < 26 and -28 < y - q["y"] < 22 for q in LAND["houses"]):
            return False
        mx, my = on_map(x, y)
        return all(math.dist((mx, my), p) > 14 for p in fine)

    woods = []
    for cx, cy, sx, sy, n, pine in ((250, 226, 20, 14, 9, 0), (290, 258, 22, 14, 10, 0), (130, 190, 16, 12, 7, 0), (430, 160, 40, 6, 11, 1),
                                    (270, 160, 30, 6, 8, 1), (545, 160, 34, 8, 9, 1), (398, 236, 16, 8, 6, 0), (196, 292, 20, 18, 9, 0),
                                    (590, 300, 18, 16, 7, 1), (490, 326, 20, 10, 6, 1), (52, 176, 26, 12, 9, 1), (52, 346, 26, 4, 5, 0)):
        for _ in range(n * 12):
            if n <= 0:
                break
            x, y = r.gauss(cx, sx), r.gauss(cy, sy)
            if 12 < x < 632 and 150 < y < 352 and free(x, y, 11) and all(abs(x - q[0]) > 9 or abs(y - q[1]) > 6 for q in woods):
                woods.append((x, y, pine))
                n -= 1
    ink.go(country, lambda d: [tree(d, *on_map(x, y), 9, pine) for x, y, pine in sorted(woods, key=lambda q: q[1])])

    def fen(d):
        for x, y in ((330, 316), (358, 326), (394, 314), (420, 332), (372, 344), (346, 338), (404, 346)):
            x, y = on_map(x, y)
            d.line([(x - 6, y), (x + 6, y)], fill=INK["water"])
            d.line([(x - 2, y + 3), (x + 9, y + 3)], fill=INK["wash"])
            for dx, h in ((-3, 5), (0, 7), (2, 4)):
                d.line([(x + dx, y), (x + dx + (1 if dx > 0 else 0), y - h)], fill=INK["mid"])

    ink.go(country, fen)

    def roads(d):
        for i, way in enumerate(ways):
            hand_line(d, way, INK["dark"], 2, 60 + i, dash=(7, 3))

    ink.go(road, roads)

    def city(d):
        x, y = (round(v) for v in on_map(604, 206))
        for dx, w, h in ((-13, 4, 14), (-4, 5, 24), (6, 4, 18), (14, 3, 12)):
            d.rectangle((x + dx - w, y - h, x + dx + w, y), fill=rgb("dcc598"), outline=INK["dark"])
            d.polygon([(x + dx - w - 1, y - h), (x + dx, y - h - 9), (x + dx + w + 1, y - h)], fill=INK["red"], outline=INK["dark"])
            d.rectangle((x + dx, y - h + 4, x + dx, y - h + 6), fill=INK["dark"])
        d.rectangle((x - 21, y - 6, x + 21, y + 2), fill=rgb("dcc598"), outline=INK["dark"])
        for q in range(x - 19, x + 21, 5):
            d.rectangle((q, y - 8, q + 2, y - 6), fill=INK["dark"])
        d.rectangle((x - 3, y - 3, x + 2, y + 2), fill=INK["dark"])

    houses = LAND["houses"]
    for i, q in enumerate(houses):
        x, y = on_map(q["x"], q["y"])
        when = last + 0.12 if i == 11 else 0.60 * (1 - (x - 90) / 440) + 0.05
        if i == 0:
            ink.go(when, city)
            continue
        ink.go(when, lambda d, x=x, y=y, i=i: cottage(d, x, y, 6 if i % 3 else 7, 1 if i % 2 else -1))
        ink.go(when - (0 if i == 11 else 0.05), lambda d, x=x, y=y, i=i: lamp_mark(d, x + (13 if i % 2 else -13), y - 9))

    def fields(d):
        for x0, y0, w, h in ((8, 296, 30, 15), (44, 300, 26, 15), (10, 318, 26, 15)):
            p = [on_map(x0 + a * w + b * 4, y0 + b * h) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
            d.polygon(p, outline=INK["mid"])
            for j in range(1, 5):
                a, b = on_map(x0 + w * j / 5, y0), on_map(x0 + w * j / 5 + 4, y0 + h)
                d.line([a, b], fill=INK["soft"])

    ink.go(last + 0.08, fields)

    def bridge(d):
        x, y = (round(v) for v in on_map(93, 252))
        d.arc((x - 11, y - 5, x + 11, y + 11), 180, 360, fill=INK["dark"])
        d.arc((x - 11, y - 9, x + 11, y + 7), 200, 340, fill=INK["dark"])
        for dx in (-7, 0, 7):
            d.line([(x + dx, y - 8), (x + dx, y - 5)], fill=INK["dark"])

    ink.go(0.62, bridge)

    def rose(d):
        x, y = 536, 60
        for a in range(8):
            long = 15 if a % 2 == 0 else 8
            q = math.pi * a / 4
            tip = (x + long * math.sin(q), y - long * math.cos(q))
            side = (x + 3 * math.sin(q + 0.8), y - 3 * math.cos(q + 0.8))
            back = (x + 3 * math.sin(q - 0.8), y - 3 * math.cos(q - 0.8))
            d.polygon([(x, y), side, tip], fill=INK["dark"] if a % 2 == 0 else INK["mid"])
            d.line([back, tip], fill=INK["mid"])
        d.ellipse((x - 11, y - 11, x + 11, y + 11), outline=INK["soft"])

    ink.go(country + 0.04, rose)
    return ink


def props(px):
    """A candle's light needs no candle; a quill and an ink pot lie at the right edge."""
    im = Image.fromarray(px.astype(np.uint8))
    d = ImageDraw.Draw(im)
    # the pot: shadow, belly, neck, light on the left
    d.polygon([(600, 306), (639, 318), (639, 340), (616, 336)], fill=rgb("1b1220"))
    d.ellipse((588, 284, 624, 326), fill=rgb("2a3142"))
    d.ellipse((591, 287, 612, 320), fill=rgb("3b465a"))
    d.polygon([(594, 294), (599, 290), (599, 311), (595, 308)], fill=rgb("8fa0ab"))
    d.rectangle((597, 278, 615, 289), fill=rgb("2a3142"))
    d.rectangle((597, 278, 602, 289), fill=rgb("56657a"))
    d.ellipse((594, 272, 618, 283), fill=rgb("56657a"))
    d.ellipse((597, 274, 615, 281), fill=rgb("120d18"))
    d.line([(595, 277), (598, 280), (605, 282)], fill=rgb("b9c4c6"))
    # the quill leans out of the pot: shaft, then two vanes with splits
    base, tip = (607, 278), (632, 176)
    left, right = [], []
    for i in range(41):
        k = i / 40
        x, y = base[0] + (tip[0] - base[0]) * k + 5 * math.sin(k * 3), base[1] + (tip[1] - base[1]) * k
        w = 0 if k < 0.3 else 10 * math.sin(min(1, (k - 0.3) / 0.7) ** 0.7 * math.pi) ** 0.8
        split = 3 if i in (22, 29, 35) else 0
        left.append((x - max(0, w - split), y - w * 0.25 + split))
        right.append((x + max(0, w * 0.75), y + w * 0.35))
    shaft = [((a[0] * 0.43 + b[0] * 0.57), (a[1] + b[1]) / 2) for a, b in zip(left, right)]
    d.polygon(left + shaft[::-1], fill=rgb("e3d3b4"))
    d.polygon(right + shaft[::-1], fill=rgb("a98f7c"))
    for i in range(14, 40, 2):
        d.line([shaft[i - 1], left[i]], fill=rgb("c4ad92"))
        d.line([shaft[i - 1], right[i]], fill=rgb("7f6660"))
    d.line(shaft, fill=rgb("fbf0d4"))
    return np.asarray(im)


def main():
    names = ("forgotten.png", "forgotten-ink.png", "forgotten-when.png")
    if any((OUT / n).exists() for n in names) and "--force" not in sys.argv:
        sys.exit("art-source/film/pictures/forgotten*.png exist; pass --force to paint them again")
    mask = paper_mask()
    wood = table()
    # the paper's shadow lies down and to the right, away from the light
    shade = np.zeros((H, W), bool)
    for q in range(1, 8):
        shade |= np.roll(np.roll(mask, q, 0), q, 1)
    wood = np.where(shade & ~mask, np.maximum(0, wood - 2), wood)
    px = np.where(mask[..., None], PAPER[ground(mask)], WOOD[wood])
    px = props(px)
    Image.fromarray(px.astype(np.uint8)).save(OUT / names[0])

    ink = drawing()
    rgba = np.asarray(ink.im).copy()
    on = (rgba[..., 3] > 0) & mask
    # the paper shows through: the ink takes the light of the sheet, and wears thin in places
    k = np.clip(0.72 + 0.34 * light(), 0.6, 1.05)[..., None]
    rgba[..., :3] = np.clip(rgba[..., :3] * np.round(k * 12) / 12, 0, 255)
    rgba[..., 3] = np.where(on, 255, 0)
    Image.fromarray(rgba).save(OUT / names[1])
    # eaten away in small ragged patches, never as one straight line
    when = ink.when + 0.045 * noise2(H, W, 6, 7, 91) + 0.035 * np.random.default_rng(92).uniform(-1, 1, (H, W))
    Image.fromarray(np.where(on, np.clip(when, 0.004, 1) * 255, 0).astype(np.uint8)).save(OUT / names[2])


if __name__ == "__main__":
    main()
