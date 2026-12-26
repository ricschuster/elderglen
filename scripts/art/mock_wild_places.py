#!/usr/bin/env python3
"""Mocks for the Mountain, Quarry and Lake cove scenery (note 147 A4): three scenes of 40 by 26
tiles from the exported pieces, placed as src/core/scenery.ts says.

    python3 scripts/art/mock_wild_places.py [folder of trial pictures]

Writes art-source/build/review/wild/a4-*.png and a4-water.gif (git ignored): each scene at 1x and
3x in the four seasons, the cove by night in the colours of note 129, a labelled sheet of this
package's pieces at 4x, and the waterfalls and rapids moving. Run the art export first; with a
folder argument the pieces come from there, to judge them before the export.
"""
import math
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
TRIAL = sys.argv.pop(1) if len(sys.argv) > 1 else None
import mock_wild_cliffs as cliffs  # noqa: E402
from mock_wild_ground import OUT, ROOT, SEASONS, T, Scene, big, px, sheet  # noqa: E402
from mock_wild_scenery import PALETTE, PIECES, STANDIN, shade  # noqa: E402

TABLE = open(os.path.join(ROOT, "src", "core", "scenery.ts")).read()
SIZE = {m[0] or m[1]: (int(m[2]), int(m[3])) for m in re.findall(
    r'\n  (?:"([\w-]+)"|(\w+)): \{\s*size: \[(\d+), (\d+)\]', TABLE)}
STANDIN = {**STANDIN, "alpine-flowers": "grass-tuft"}
FRAMES = {"brazier-lit": 4, "waterfall-tall": 4, "waterfall-short": 4, "rapids": 4, "camp-fire": 4, "glint-stones": 3}


def pic(name, season, frame=0):
    key = name + (f"-{frame % FRAMES[name]}" if name in FRAMES else "")
    if TRIAL:
        for folder in (TRIAL, os.path.join(ROOT, "art-source", "scenery")):
            for n in (f"{key}-{season}.png", key + ".png"):
                if os.path.exists(os.path.join(folder, n)):
                    idx = px.read_indexed(os.path.join(folder, n))
                    return Image.fromarray(px.to_rgba(idx, px.variant_palette(PALETTE[season])), "RGBA")
    for s in ("scenery-small", "scenery", "scenery-large", "scenery-huge"):
        cells, anchors = sheet(f"scenery/{s}-{season}")
        k = f"scenery-{season}-{key}"
        if k in cells:
            (w, h), (ax, ay) = SIZE[name], anchors[k]
            return cells[k].crop((ax - w // 2, ay - h + 1, ax - w // 2 + w, ay + 1))
    raise SystemExit(f"no picture for {key} in {season}")


def place(s, name, x, y, season, frame=0, flip=False):
    p = pic(name, season, frame)
    if flip:
        p = p.transpose(Image.FLIP_LEFT_RIGHT)
    left, top = int(x * T - p.width // 2), int(y * T - p.height)
    sx, sy = max(0, -left), max(0, -top)
    s.img.alpha_composite(p, (left + sx, top + sy), (sx, sy))


def build(season, ground, rows, grey, flat, stand, trees, people, frame=0, objects=()):
    """Ground, cliffs, flat pieces, then everything that stands, sorted by its foot. A name that
    ends in `*` is mirrored."""
    s = ground(season)
    cliffs.SCENE, cliffs.GREY_FROM = rows, grey
    s.img = cliffs.scene(season, s.img)
    for name, x, y in flat:
        if name in PIECES and season not in PIECES[name][0]:
            continue
        place(s, name.rstrip("*"), x, y, season, frame, name.endswith("*"))
    things = [(y, x, n) for n, x, y in stand] + [(y, x, "tree-" + n) for n, x, y in trees]
    things += [(y, x, "player") for x, y in people] + [(y, x, "object-" + n) for n, x, y in objects]
    todo = []
    for y, x, n in things:
        base = n.rstrip("*")
        if base in PIECES and season not in PIECES[base][0]:
            if base not in STANDIN:
                continue
            n = base = STANDIN[base]
        todo.append((y, x, n))
        if n.startswith("tree-"):
            shade(s, x * T, y * T, 14)
        elif base in PIECES and PIECES[base][1]:
            shade(s, x * T, y * T - 1, PIECES[base][1] / 2)
    for y, x, n in sorted(todo):
        if n == "player":
            s.player(x * T, y * T)
        elif n.startswith("tree-"):
            s.stand("trees/trees-" + season, f"{n}-grown-{season}", x * T, y * T)
        elif n.startswith("object-"):
            idx = px.read_indexed(os.path.join(ROOT, "art-source", "objects",
                                               n[7:] + ("-winter" if season == "winter" else "") + ".png"))
            p = Image.fromarray(px.to_rgba(idx, px.variant_palette(PALETTE[season])), "RGBA")
            s.put(p, x * T - p.width // 2, y * T - p.height)
        else:
            place(s, n.rstrip("*"), x, y, season, frame, n.endswith("*"))
    return s


# ---------------------------------------------------------------- the Mountain
def river(x, y):
    if y < 9:
        return 17.4 <= x < 19.4
    mid = 18.4 + 0.9 * math.sin((y - 9) / 3.1) * min(1, (y - 9) / 4)
    return abs(x + 0.5 - mid) < (2.6 if y < 13 else 2.1)


def road(x, y):
    a = 14 <= y < 17
    b = 24.5 <= x < 27 and 9 <= y < 14 or 24.5 <= x < 26.6 and y >= 17
    return (a or b) and not river(x, y)


def mountain_ground(season):
    s = Scene(40, 26, season)
    bare = lambda x, y: x > 28 and 9 <= y < 25 and (x - 40) ** 2 / 130 + (y - 17) ** 2 / 90 < 1  # noqa: E731
    s.lay("earth", lambda x, y: True)
    s.lay("stonefloor", bare)
    s.lay("path", road)
    s.lay("water", river)
    s.grass(lambda x, y: not river(x, y) and not road(x, y) and not bare(x, y), "path")
    return s


MOUNTAIN = ["#" * 23 + "o" * 17] * 8 + ["#" * 23 + "." * 17] + ["." * 40] * 17
BRIDGE = ["left", "middle-a", "middle-b", "middle-a", "right"]


def bridge(name, x, y):
    out, at = [], x
    for part in BRIDGE:
        w = 2 if part in ("left", "right") else 1
        out.append((f"{name}-{part}", at + w / 2, y))
        at += w
    return out


def mountain(season, frame=0):
    flat = [("rapids", 18.6, 22.6)] + bridge("stonebridge", 15, 18)
    flat += [("rail-down", 33.5, 9), ("rail-down", 33.5, 10), ("rail-bend-up*", 33.5, 11), ("rail-across", 32.5, 11)]
    stand = [("waterfall-tall", 18.4, 9 + 10 / 16)] + bridge("stonebridge-front", 15, 18)
    stand += [("rail-buffer*", 31.5, 11),
              ("bent-pine", 5.5, 13.2), ("rock-stack", 11.6, 12.4), ("grey-boulder-large", 3, 20.4),
              ("grey-boulder-medium", 13.6, 20.6), ("grey-boulder-cluster", 22.9, 12.2), ("cairn-shrine", 8.6, 11.4),
              ("waymark-stone", 23.4, 13.8), ("heather-a", 5.2, 21.4), ("heather-b", 1.4, 16.9 + 1.6), ("heather-a", 9.6, 19.2),
              ("heather-b", 12.4, 23.4), ("heather-a", 22.6, 20.6), ("alpine-flowers", 7.4, 13.2), ("alpine-flowers", 14.2, 12),
              ("alpine-flowers", 3.4, 23.8), ("dry-shrub", 10.4, 22.6), ("dry-shrub", 27.9, 12), ("dry-shrub", 23, 24.4),
              ("rockfall", 29.6 + 7.4, 13), ("yard-bench", 31.4, 17.4), ("cut-blocks-small", 35.2, 16.2),
              ("cut-blocks-large", 38, 19), ("stone-sledge", 30.6, 20.8), ("carved-lintel", 35, 21.6),
              ("grey-boulder-medium", 28.6, 24.4)]
    trees = [("pine", 1.8, 11.6), ("pine", 9.6, 25.4), ("birch", 6.6, 25), ("pine", 21.6, 25.6)]
    return build(season, mountain_ground, MOUNTAIN, 23, flat, stand, trees,
                 [(18.6, 15.4), (20.8, 16.9), (33.2, 18.2)], frame, [("mine-mouth", 33.2, 8.4)])


# ---------------------------------------------------------------- the Quarry
QUARRY = ["o" * 40] * 6 + ["o" * 17 + "." * 23] * 0 + ["o" * 24 + "." * 16] * 3 + ["." * 40] * 17


def quarry_ground(season):
    s = Scene(40, 26, season)
    s.lay("earth", lambda x, y: True)
    s.lay("stonefloor", lambda x, y: True)
    tuft = lambda x, y: (x - 40) ** 2 / 40 + (y - 27) ** 2 / 16 < 1 or x < 1  # noqa: E731
    s.grass(tuft, "path")
    return s


def quarry(season, frame=0):
    flat = [("ravine-top", 3.5, 12)] + [("ravine-middle", 3.5, 14 + 2 * k) for k in range(5)] + [
        ("ravine-bottom", 3.5, 23.5), ("plankbridge", 4, 20)]
    flat += [("rail-across", x + 0.5, 13) for x in range(18, 30)] + [("rail-bend-down*", 30.5, 13)]
    flat += [("rail-down", 30.5, y) for y in range(14, 20)]
    stand = [("plankbridge-front", 4, 20), ("rail-buffer*", 17.4, 13), ("mine-cart", 24.4, 13.05), ("derrick", 14.5, 16.6),
             ("tool-rack", 34, 10.6), ("stone-stack", 11.4, 20.4), ("timber-props", 36.8, 13.4), ("spoil-heap", 34.2, 17.6),
             ("pit-lantern", 9, 14.4), ("pit-lantern", 27.4, 11), ("ladder", 21.5, 9.6), ("spoil-heap*", 26, 19),
             ("grey-boulder-large", 11, 11.4), ("grey-boulder-cluster", 28.5, 8.2), ("grey-boulder-medium", 8.6, 24.4),
             ("cut-blocks-small", 17.6, 20.8), ("cut-blocks-large", 21.4, 23.8), ("stone-sledge", 15.6, 23.6),
             ("dry-shrub", 33, 24.8), ("heather-b", 36.4, 24.4), ("rock-stack", 37.8, 9.8)]
    return build(season, quarry_ground, QUARRY, -1, flat, stand, [], [(4, 18.4), (23, 16.6), (31.8, 15)], frame)


# ---------------------------------------------------------------- the Lake cove
COVE = (["#" * 40] * 5 + ["#" * 9 + "." * 22 + "#" * 9] * 2 + ["####" + "." * 32 + "####"] * 2
        + ["###" + "." * 34 + "###"] * 6 + ["##" + "." * 36 + "##"] * 6 + ["###" + "." * 34 + "###"] * 5)


def lake(x, y):
    if y < 5:
        return 23 <= x < 24.6
    d = ((x - 21.5) / 11.6) ** 2 + ((y - 12.4) / 7.0) ** 2
    d += 0.14 * math.sin(x / 1.7) + 0.10 * math.sin(y / 1.3 + 1)
    return d < 1 or (21 <= x < 27 and 5 <= y < 9)


def cove_ground(season):
    s = Scene(40, 26, season)
    way = lambda x, y: (abs(((x - 21.5) / 14.6) ** 2 + ((y - 12.4) / 9.4) ** 2 - 1) < 0.13 and y > 8) and not lake(x, y)  # noqa: E731
    s.lay("earth", lambda x, y: True)
    s.lay("path", way)
    s.lay("water", lake)
    s.grass(lambda x, y: not lake(x, y) and not way(x, y), "path")
    return s


LAMPS = [(8.4, 9.6), (7.4, 17.4), (17, 21.4), (28.4, 20.8), (34.6, 15.6), (33.4, 8.8)]


def cove(season, frame=0, night=False):
    lamp = "cove-lantern-lit" if night else "cove-lantern"
    flat = [("jetty-shore", 11, 11), ("jetty-middle", 11, 12), ("jetty-middle", 11, 13), ("jetty-end", 11, 14.6),
            ("water-lilies-a", 27, 15), ("water-lilies-b", 18.4, 16.6), ("water-lilies-a", 21, 11.4), ("water-lilies-b", 30, 10.6)]
    stand = [("waterfall-short", 24, 5 + 9 / 16), ("ferry", 14.6, 13), ("mooring-post", 12.7, 12),
             ("willow", 30.4, 20.4 + 2.2), ("willow-small", 10.2, 21.4), ("willow-small*", 16, 7.6), ("stone-bench", 22.6, 22.6),
             ("glint-stones", 35, 21.4), ("ivy-a", 13.6, 4.7), ("ivy-b", 28.6, 3.6), ("ivy-a*", 34, 6.9), ("ivy-b*", 6, 5.4),
             ("fern-large", 5.6, 12.6), ("fern-medium", 25.4, 23.8), ("bush-a", 5.4, 23.6), ("reeds-a", 30.6, 16.4),
             ("reeds-b", 14.4, 17.4), ("bulrushes", 27.7, 17.8), ("shore-stone-a", 20.2, 7.4), ("boulder-medium", 6.4, 14.6),
             ("fern-small", 34, 11.8), ("bluebells", 19, 23.8), ("grass-tuft", 13, 24.4), ("bush-small-a", 33.4, 24.2)]
    stand += [(lamp, x, y) for x, y in LAMPS]
    trees = [("birch", 5.8, 19.6), ("oak", 34.6, 18.4)]
    s = build(season, cove_ground, COVE, 99, flat, stand, trees, [(20.6, 21.2), (11, 13)], frame)
    return dark(s, LAMPS) if night else s


def dark(s, lamps):
    """Note 129's full clear night: red, green and blue to 0.13, 0.09 and 0.30, lifted and warmed
    in a pool round every lamp, and a soft halo."""
    a = np.array(s.img).astype(float)
    ys, xs = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    lift, halo = np.zeros(xs.shape), np.zeros(xs.shape)
    for x, y in lamps:
        d = np.hypot(xs - (x * T + 2), ys - (y * T - 24))
        lift = np.maximum(lift, np.clip(1 - d / 74, 0, 1) ** 1.3)
        halo = np.maximum(halo, np.clip(1 - d / 13, 0, 1) ** 2)
    rng = np.random.RandomState(4)
    night = np.array([0.13, 0.09, 0.30])
    warm = np.array([1.0, 0.86, 0.62])
    m = night + (warm - night) * lift[..., None]
    a[..., :3] = np.clip(a[..., :3] * m + halo[..., None] * np.array([90, 62, 20]), 0, 255)
    for _ in range(26):                                    # fireflies, as they would drift
        x, y = rng.randint(60, 580), rng.randint(110, 390)
        a[y, x, :3] = (236, 240, 140)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a[y + dy, x + dx, :3] = a[y + dy, x + dx, :3] * 0.6 + np.array([90, 96, 40]) * 0.6
    s.img = Image.fromarray(a.astype(np.uint8))
    return s


PLACES = {"mountain": mountain, "quarry": quarry, "cove": cove}


def pieces(season, names, width=380):
    lawn = px.to_rgba(np.array([[px.NAMES.index("lawn 3")]], np.uint8), px.variant_palette(PALETTE[season]))
    names = sorted((n for n in names if season in PIECES[n][0]), key=lambda n: (SIZE[n][1], n))
    spots, x, y, row = [], 4, 4, 0
    for n in names:
        p = pic(n, season, 1)
        w = max(p.width, len(n) * 6 // 4 + 4)
        if x + w > width:
            x, y, row = 4, y + row + 8, 0
        spots.append((n, p, x, y))
        x, row = x + w + 6, max(row, p.height)
    img = Image.new("RGBA", (width, y + row + 8), tuple(int(v) for v in lawn[0, 0]))
    for n, p, x, y in spots:
        img.alpha_composite(p, (x, y))
    img = big(img, 4).convert("RGB")
    d = ImageDraw.Draw(img)
    for n, p, x, y in spots:
        d.text((x * 4, (y + p.height) * 4 + 3), n, fill=(0, 0, 0))
    return img


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, draw in PLACES.items():
        for season in SEASONS:
            img = draw(season).img.convert("RGB")
            img.save(os.path.join(OUT, f"a4-{name}-{season}-1x.png"))
            big(img, 3).save(os.path.join(OUT, f"a4-{name}-{season}-3x.png"))
    for season in ("summer", "winter"):
        big(cove(season, 1, True).img.convert("RGB"), 3).save(os.path.join(OUT, f"a4-cove-night-{season}-3x.png"))
    for name, draw, box in (("mountain", mountain, (210, 0, 380, 400)), ("cove", cove, (320, 0, 450, 160))):
        frames = [big(draw("summer", f).img.convert("RGB").crop(box), 3) for f in range(4)]
        frames[0].save(os.path.join(OUT, f"a4-water-{name}.gif"), save_all=True, append_images=frames[1:],
                       duration=130, loop=0)
    if "waterfall-tall" in SIZE:
        order = list(SIZE)
        names = order[order.index("waterfall-tall"):]
        for season in SEASONS:
            pieces(season, names).save(os.path.join(OUT, f"a4-pieces-{season}-4x.png"))


if __name__ == "__main__":
    main()
