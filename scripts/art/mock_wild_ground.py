#!/usr/bin/env python3
"""Mocks for the wild ground sheets (note 147 A2): a 40 by 26 tile beach and a 30 by 20 tile
quarry floor put together from the exported art/ sheets by the game's dual grid rules.

    python3 scripts/art/mock_wild_ground.py

Writes art-source/build/review/wild/a2-*.png and a2-surf.gif (git ignored): the beach and the
quarry at 1x and 3x in the four seasons, the beach's surf as a 3x GIF, the sand beside the field
earth and the path, a 20 by 20 tile field of each fill, and the pieces at 8x.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ART = os.path.join(ROOT, "art")
OUT = os.path.join(ROOT, "art-source", "build", "review", "wild")
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402

T = 16
RULES = px.load_rules()
SEASONS = ("spring", "summer", "fall", "winter")
_sheets = {}


def sheet(path):
    """{key: RGBA picture} of an art/ sheet, and its anchors."""
    if path not in _sheets:
        with open(os.path.join(ART, path + ".json")) as f:
            meta = json.load(f)
        img = Image.open(os.path.join(ART, path + ".png")).convert("RGBA")
        cw, ch = meta["cell"]
        cols = img.width // cw
        cells = {}
        for k, n in enumerate(meta["names"]):
            w, h = meta.get("sizes", {}).get(n, (cw, ch))
            x, y = (k % cols) * cw, (k // cols) * ch
            cells[n] = img.crop((x, y, x + w, y + h))
        _sheets[path] = (cells, meta.get("anchors", {}))
    return _sheets[path]


def ground(g, season):
    pre = f"ground-{g}-{season}-"
    return {k[len(pre):]: v for k, v in sheet(f"ground/ground-{g}-{season}")[0].items()}


def stamp(family, season, name):
    return sheet(f"ground/ground-{family}-detail-{season}")[0][
        f"ground-{family}-detail-{season}-{name}"]


class Scene:
    def __init__(self, w, h, season):
        self.w, self.h, self.season = w, h, season
        self.img = Image.new("RGBA", (w * T, h * T))

    def place(self, has, salt, cells):
        """(piece, x, y) for each corner spot of a ground, by the rules."""
        def on(x, y):
            return has(min(self.w - 1, max(0, x)), min(self.h - 1, max(0, y)))
        out = []
        for y in range(self.h + 1):
            for x in range(self.w + 1):
                got = px.choose_piece(on, x, y, RULES)
                if not got:
                    continue
                for n in px.strip_names(got[0], on, x, y, salt, RULES):
                    v = (px.pick_variant(cells, n, x, y, salt, RULES)
                         or px.pick_variant(cells, n.replace("-strip", ""), x, y, salt, RULES)
                         or px.pick_variant(cells, got[1], x, y, salt, RULES))
                    if v:
                        out.append((v, x, y))
        return out

    def draw(self, placed, cells, to=None):
        to = to or self.img
        for n, x, y in placed:
            if n in cells:
                c = cells[n]
                box = (x * T - 8, y * T - 8)
                sx, sy = max(0, -box[0]), max(0, -box[1])
                to.alpha_composite(c.crop((sx, sy, T, T)), (box[0] + sx, box[1] + sy))

    def lay(self, g, has, salt=None):
        cells = ground(g, self.season)
        self.draw(self.place(has, salt or g, cells), cells)

    def grass(self, has, base, dune=None):
        """The lawn with its lip over `base` and, on the shore, the dune grass on its edge."""
        cells = ground("grass", self.season)
        placed = self.place(has, "grass", cells)
        lip = Image.new("RGBA", self.img.size)
        under = ground(base + "-lip", self.season)
        self.draw(self.place(lambda x, y: True, base, under), under, lip)
        mask = Image.new("RGBA", self.img.size)
        self.draw(placed, ground("grass-shade", self.season), mask)
        self.img.paste(lip, (0, 0), mask.getchannel("A"))
        self.draw(placed, cells)
        if dune:
            d = ground("dune", self.season)
            self.draw([p for p in placed if dune(p[1], p[2])], d)

    def put(self, pic, x, y):
        self.img.alpha_composite(pic, (int(x), int(y)))

    def stand(self, path, key, x, y, shadow=0):
        """A standing sprite with its foot at pixel x, y and the game's soft ground shadow."""
        cells, anchors = sheet(path)
        pic = cells[key]
        ax, ay = anchors.get(key, (pic.width // 2, pic.height - 1))
        if shadow:
            a = np.array(self.img)
            ys, xs = np.mgrid[0:a.shape[0], 0:a.shape[1]]
            m = ((xs - x) / shadow) ** 2 + ((ys - y) / (shadow * 0.36)) ** 2 < 1
            a[m, :3] = (a[m, :3] * (0.72, 0.72, 0.80)).astype(np.uint8)
            self.img = Image.fromarray(a)
        self.put(pic, x - ax, y - ay)

    def player(self, x, y):
        out = Image.new("RGBA", (64, 96))
        for part in ("body", "boots", "trousers", "shirt", "hair-short-front"):
            p = os.path.join(ROOT, "art-source", "people", part + ".png")
            pic = px.to_rgba(px.read_indexed(p), px.variant_palette("home"))
            pic = Image.fromarray(pic, "RGBA")
            out.alpha_composite(pic.crop((0, 0, 64, 96)))
        fig = out.crop((0, 0, 16, 32))
        a = np.array(self.img)
        ys, xs = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        m = ((xs - x) / 7) ** 2 + ((ys - y) / 3) ** 2 < 1
        a[m, :3] = (a[m, :3] * (0.72, 0.72, 0.80)).astype(np.uint8)
        self.img = Image.fromarray(a)
        self.put(fig, x - 8, y - 31)


def box_blur(m, r):
    out = m.astype(float)
    for axis in (0, 1):
        pad = np.pad(out, [(r + 1, r) if q == axis else (0, 0) for q in (0, 1)], mode="edge")
        c = np.cumsum(pad, axis=axis)
        out = (np.take(c, range(2 * r + 1, c.shape[axis]), axis)
               - np.take(c, range(0, c.shape[axis] - 2 * r - 1), axis)) / (2 * r + 1)
    return out


def smooth_shore(sea):
    """The game's smoothed outline (src/core/pondshape.ts: box blur 14, twice, cut at 0.46) of a
    cell map: per pixel the distance to it (plus out to sea) and the place along the shore."""
    m = np.kron(np.array(sea, float), np.ones((T, T)))
    inside = box_blur(box_blur(m, 14), 14) > 0.46
    h, w = inside.shape
    edge = inside.copy()
    edge[1:-1, 1:-1] &= ~(inside[:-2, 1:-1] & inside[2:, 1:-1] & inside[1:-1, :-2]
                          & inside[1:-1, 2:])
    edge[0], edge[-1], edge[:, 0], edge[:, -1] = (
        inside[0] & ~inside[1], False, inside[:, 0] & ~inside[1, 0] & False, False)
    top = np.argmax(inside, axis=0)  # the ends at the picture's sides
    edge[top[0], 0] = edge[top[-1], -1] = True
    pts = np.argwhere(edge)
    # In order along the shore: from the left end, always to the nearest one left.
    order, left = [0], None
    pts = pts[np.argsort(pts[:, 1], kind="stable")]
    left = list(range(1, len(pts)))
    at, run = 0, [0.0]
    while left:
        d = np.hypot(*(pts[left] - pts[at]).T)
        k = int(np.argmin(d))
        run.append(run[-1] + d[k])
        at = left.pop(k)
        order.append(at)
    pts, along = pts[order], np.array(run)
    dist, place = np.full((h, w), 99.0), np.zeros((h, w))
    for y in range(h):
        d2 = (pts[:, 0][None] - y) ** 2 + (pts[:, 1][None] - np.arange(w)[:, None]) ** 2
        k = np.argmin(d2, 1)
        dist[y] = np.sqrt(d2[np.arange(w), k])
        place[y] = along[k]
    return np.where(inside, dist + 0.5, 0.5 - dist), place


def lay_shore(s, name, dist, place):
    """Paint one strip of the shore sheet along the smoothed outline."""
    strip = np.array(sheet(f"ground/ground-shore-{s.season}")[0][
        f"ground-shore-{s.season}-{name}"])
    row = np.floor(dist + 8).astype(int)
    ok = (row >= 0) & (row < strip.shape[0])
    col = np.floor(place).astype(int) % strip.shape[1]
    pick = strip[np.clip(row, 0, strip.shape[0] - 1), col]
    a = np.array(s.img)
    m = ok & (pick[..., 3] > 0)
    a[m] = pick[m]
    s.img = Image.fromarray(a)


_shores = {}


def coast(x):
    """The beach's waterline and dune line, in tiles from the top, at column x."""
    sea = 15.6 + 2.6 * math.sin(x / 6.3 + 0.6) + 1.1 * math.sin(x / 2.9)
    dune = 6.4 + 1.9 * math.sin(x / 5.1 + 2.0) + 0.7 * math.sin(x / 2.3 + 1)
    return sea, dune


def beach(season, frame=0, smooth=True):
    w, h = 40, 26
    s = Scene(w, h, season)
    sea = [[y + 0.5 > coast(x + 0.5)[0] for x in range(w)] for y in range(h)]
    lawn = [[y + 0.5 < coast(x + 0.5)[1] for x in range(w)] for y in range(h)]
    way = [[not sea[y][x] and abs(x - (23 + 1.6 * math.sin(y / 3.2))) < 1.1 and y < 13
            for x in range(w)] for y in range(h)]

    def at(m, x, y, off=False):
        return m[y][x] if 0 <= x < w and 0 <= y < h else off

    def deep(x, y):
        return all(at(sea, min(w - 1, max(0, x + i)), min(h - 1, max(0, y + j)))
                   for i in (-1, 0, 1) for j in (-1, 0, 1))
    s.lay("sand", lambda x, y: True)
    d = lambda n: stamp("sand", season, n)  # noqa: E731
    for n, x, y in (("ripple-c", 5, 10.4), ("ripple-a", 13, 12.2), ("ripple-b", 30, 10.2),
                    ("ripple-a", 33.4, 13.0), ("ripple-c", 16.2, 9.0), ("ripple-b", 1.2, 13.6),
                    ("ripple-b", 27.4, 12.6), ("pebbles-a", 9.2, 13.4), ("pebbles-b", 19.2, 12.0),
                    ("pebbles-c", 35.8, 10.8), ("shell-a", 12.2, 14.4), ("shell-b", 29.3, 14.2),
                    ("crumbs-a", 4.0, 12.4), ("crumbs-b", 21.0, 10.6), ("crumbs-a", 32.0, 12.0)):
        s.put(d(n), x * T, y * T)
    s.lay("path", lambda x, y: way[y][x])
    s.grass(lambda x, y: lawn[y][x] and not way[y][x], "sand",
            lambda x, y: not any(at(way, x - i, y - j) for i in (0, 1) for j in (0, 1)))
    for n, x, y in (("dune-a", 4, 8.6), ("dune-b", 10.4, 9.4), ("dune-c", 15, 7.6),
                    ("dune-a", 27.6, 8.0), ("dune-b", 34.0, 8.6), ("dune-c", 37.6, 7.4)):
        s.put(d(n), x * T, y * T)
    for n, x in (("weed-a", 2.2), ("weed-c", 7.4), ("weed-b", 25.0), ("weed-a", 33.0)):
        s.put(d(n), x * T, (coast(x + 1)[0] - 1.7) * T)
    swells = (("swell-a", 4, 22.4), ("swell-b", 11, 20.6), ("swell-c", 17.4, 23.4),
              ("swell-a", 22, 19.4), ("swell-b", 29, 22.8), ("swell-c", 34.6, 20.4),
              ("swell-b", 1, 24.6), ("swell-c", 26, 24.4), ("swell-a", 36.4, 23.8))
    if smooth:
        if "beach" not in _shores:
            _shores["beach"] = smooth_shore(sea)
        dist, place = _shores["beach"]
        base = s.img
        s.img = Image.new("RGBA", base.size)
        s.lay("seadeep", lambda x, y: True, "sea")
        for n, x, y in swells:
            s.put(stamp("sea", season, n), x * T, y * T)
        base.paste(s.img, (0, 0), Image.fromarray(((dist > 0) * 255).astype(np.uint8)))
        s.img = base
        lay_shore(s, "shallows", dist, place)
        lay_shore(s, f"surf-{frame}", dist, place)
    else:
        s.lay("sea", lambda x, y: sea[y][x], "sea")
        s.lay("seadeep", lambda x, y: deep(x, y), "sea")
        for n, x, y in swells:
            s.put(stamp("sea", season, n), x * T, y * T)
        surf = ground(f"surf-{frame}", season)
        s.draw(s.place(lambda x, y: sea[y][x], "sea", surf), surf)
    pool = f"ground/ground-rockpool-{season}"
    for n, x, y in (("c", 15.6, 15.6), ("b", 19.6, 14.4), ("a", 12.8, 13.2), ("a", 36.6, 15.4)):
        s.stand(pool, f"ground-rockpool-{season}-{n}", x * T, y * T)
    s.stand("trees/trees-" + season, f"tree-oak-grown-{season}", 30 * T, 6 * T, 15)
    s.player(25.6 * T, 11.5 * T)
    return s.img.convert("RGB")


def quarry(season):
    w, h = 30, 20
    s = Scene(w, h, season)
    floor = [[((x + 0.5 - 15.5) / (12.6 + 1.2 * math.sin(y / 2.1))) ** 2
              + ((y + 0.5 - 10.4) / (8.4 + 0.9 * math.sin(x / 2.7))) ** 2 < 1
              for x in range(w)] for y in range(h)]
    s.lay("earth", lambda x, y: True)
    s.lay("stonefloor", lambda x, y: True)
    d = lambda n: stamp("stonefloor", season, n)  # noqa: E731
    for n, x, y in (("slab-c", 5.4, 5.0), ("slab-a", 18.4, 4.2), ("slab-b", 23.4, 11.6),
                    ("slab-a", 8.2, 13.2), ("slab-b", 14.2, 9.0), ("rubble-a", 11.2, 6.6),
                    ("rubble-b", 21.2, 8.2), ("rubble-a", 19.6, 15.4), ("picks-a", 7.2, 10.6),
                    ("picks-b", 24.0, 8.2), ("picks-a", 16.0, 6.2)):
        s.put(d(n), x * T, y * T)
    for k in range(5):
        s.put(d("ruts-across"), (9 + 2 * k) * T, 11.4 * T)
    if season == "winter":
        for n, x, y in (("a", 11.6, 12.6), ("b", 20.4, 6.8), ("c", 6.6, 8.4), ("b", 15.2, 15.6),
                        ("c", 24.6, 14.4), ("c", 12.4, 4.6), ("a", 17.2, 12.8), ("b", 21.8, 13.2), ("a", 9.4, 8.2), ("c", 18.6, 6.0), ("b", 6.0, 12.4)):
            s.put(sheet("ground/ground-stonefloor-snow-winter")[0][
                f"ground-stonefloor-snow-winter-{n}"], x * T, y * T)
    s.grass(lambda x, y: not floor[y][x], "stonefloor")
    ores = ["stone", "coal", "copper", "iron", "gold", "quartz", "stone", "hard", "geode", "gem",
            "stone", "hearthsilver", "diamond", "stone", "stone", "copper"]
    for k, n in enumerate(ores):
        x, y = 6 + (k * 7) % 19, 5 + (k * 5) % 12
        s.stand("nature/nature-rocks", "rock-" + n, x * T + 8, y * T + 14, 7)
    s.player(13.5 * T, 9.4 * T)
    return s.img.convert("RGB")


def big(img, z):
    return img.resize((img.width * z, img.height * z), Image.NEAREST)


def compare(season):
    """Field earth, path, sand, quarry floor, mud side by side, then the sand edges on each."""
    s = Scene(30, 8, season)
    s.lay("earth", lambda x, y: True)
    s.lay("path", lambda x, y: 6 <= x < 12)
    s.lay("sand", lambda x, y: 12 <= x < 18)
    s.lay("stonefloor", lambda x, y: 18 <= x < 24)
    s.lay("mud", lambda x, y: 24 <= x)
    return s.img.convert("RGB")


def field(g, season):
    s = Scene(20, 20, season)
    s.lay(g, lambda x, y: True)
    return s.img.convert("RGB")


def main():
    os.makedirs(OUT, exist_ok=True)
    for season in SEASONS:
        for name, img in (("beach", beach(season)), ("quarry", quarry(season))):
            img.save(os.path.join(OUT, f"a2-{name}-{season}-1x.png"))
            big(img, 3).save(os.path.join(OUT, f"a2-{name}-{season}-3x.png"))
    frames = [big(beach("spring", f), 3) for f in range(4)]
    frames[0].save(os.path.join(OUT, "a2-surf.gif"), save_all=True, append_images=frames[1:],
                   duration=320, loop=0)
    big(beach("spring", 0, False), 3).save(os.path.join(OUT, "a2-beach-pieces-3x.png"))
    big(compare("spring"), 3).save(os.path.join(OUT, "a2-compare-3x.png"))
    fills = ("sand", "stonefloor", "sea", "seadeep", "mud")
    row = Image.new("RGB", (len(fills) * 328 - 8, 320))
    for k, g in enumerate(fills):
        row.paste(field(g, "spring"), (k * 328, 0))
    big(row, 2).save(os.path.join(OUT, "a2-fields-2x.png"))
    strip = Image.new("RGB", (4 * 200, 160))
    for f in range(4):
        strip.paste(beach("spring", f).crop((60, 190, 256, 350)), (f * 200, 0))
    big(strip, 3).save(os.path.join(OUT, "a2-surf-frames-3x.png"))


if __name__ == "__main__":
    main()
