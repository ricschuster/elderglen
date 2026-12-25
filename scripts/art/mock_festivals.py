#!/usr/bin/env python3
"""Mocks for the Forest's festivals (note 147 A6a): the Seedswap Fair in its clearing and Frostday
on the frozen lake, 40 by 26 tiles each, placed as src/core/scenery.ts says, with villagers.

    python3 scripts/art/mock_festivals.py [folder of trial pictures]

Writes art-source/build/review/wild/a6a-*.png (git ignored): both scenes at 1x and 3x, Frostday at
dusk with its fires and lanterns lit, and labelled sheets of the pieces at 4x. Run the art export
first; with a folder argument the scenery comes from there. `lay_ice` shows the ice painter's order:
the field inside the outline, the stamps clear of the edge, then the edge strip.
"""
import math
import os
import re

import numpy as np
from PIL import Image

from mock_wild_places import PIECES, TABLE, pieces, place  # (takes the trial folder off sys.argv)
from mock_wild_scenery import shade
from mock_wild_ground import OUT, T, Scene, big, box_blur, sheet

W, H = 40, 26
NAMES = re.findall(r'\n  "?([\w-]+)"?: \{\s*size', TABLE[:TABLE.index("export const SUN_SHAFTS")])
NAMES = NAMES[NAMES.index("seed-stall"):NAMES.index("bandstand")]
LOOKS = {  # body, hair, and the ramps of hair, shirt and trousers
    "player": ("human-m", "short", "hair", "azure", "wool"), "odette": ("human-f", "bun", "limewash", "root", "wool"),
    "dorrie": ("human-f", "braid", "hair", "gold", "bark"), "alder": ("human-m", "short", "bark", "crop", "wool"),
    "hattie": ("halfling-f", "bob", "hair", "cloth", "wool"), "podge": ("halfling-m", "short", "thatch", "amber", "bark"),
    "linnet": ("halfling-f", "ponytail", "hair", "crop", "bark"), "toby": ("halfling-child-m", "messy", "thatch", "cloth", "wool"),
    "pim": ("halfling-child-f", "pigtails", "bark", "azure", "wool"), "wren": ("halfling-child-f", "bob", "hair", "crop", "wool"),
    "tilda": ("dwarf-f", "braids-two", "amber", "sage", "bark"), "rufus": ("dwarf-m", "short", "hair", "bark", "wool"),
    "cordelia": ("human-f", "long", "gold", "root", "wool"), "barnaby": ("human-m", "crop", "wool", "sage", "bark"),
    "cuthbert": ("human-m", "side-part", "limewash", "cloth", "wool"), "rushie": ("human-m", "shaggy", "thatch", "sage", "bark"),
    "aurelle": ("elf-f", "long", "limewash", "crop", "wool"), "walter": ("human-m", "bald-ring", "limewash", "wool", "bark")}


def person(name, way):
    """One villager standing, in the game's layers with their ramps recoloured."""
    from mock_wild_ground import px
    body, hair, hr, sr, tr = LOOKS[name]
    flip = way == "left"
    d = "right" if flip else way
    out = Image.new("RGBA", (16, 36))
    pal = px.variant_palette("home")

    def layer(n, own=None, to=None):
        a = np.array(sheet(f"people/{body}/people-{body}-{n}")[0][f"people-{body}-{n}-{d}-0"])
        if to and to != own:
            b = a.copy()
            top = max(k for r, k in px.INDEX_OF if r == to)
            for k in range(6):
                tone = pal[px.INDEX_OF[(own, k)]][:3]
                b[(a[..., :3] == tone).all(-1) & (a[..., 3] > 0), :3] = pal[px.INDEX_OF[(to, min(top, k))]][:3]
            a = b
        out.alpha_composite(Image.fromarray(a))
    layer(f"hair-{hair}-back", "hair", hr)
    layer("body")
    if d != "up":
        layer("eyes")
    layer("boots"), layer("trousers", "wool", tr), layer("shirt", "cloth", sr)
    layer(f"hair-{hair}-front", "hair", hr)
    return out.transpose(Image.FLIP_LEFT_RIGHT) if flip else out


def dress(s, season, flat, stand, trees, people):
    """Flat pieces, ground shadows, then everything that stands, sorted by its foot. Tiles are the
    map's: a piece stands on its marker's row."""
    def spot(name, x, y):
        body = TABLE[TABLE.index(f'\n  "{name}": {{' if f'\n  "{name}": {{' in TABLE else f"\n  {name}: {{"):]
        body = body[:body.index("\n  },")]
        foot, off = re.search(r"footprint: \[(\d+)", body), re.search(r"offset: \[(-?\d+), (-?\d+)\]", body)
        even = foot and int(foot[1]) % 2 == 0
        dx, dy = (int(off[1]), int(off[2])) if off else (0, 0)
        return x + (1 if even else 0.5) + dx / T, y + 1 + dy / T
    for n, x, y in flat:
        place(s, n, *spot(n, x, y), season)
    todo = []
    for n, x, y in stand:
        base = n.rstrip("*")
        fx, fy = spot(base, x, y)
        todo.append((fy, fx, n))
        if PIECES[base][1]:
            shade(s, fx * T, fy * T - 1, PIECES[base][1] / 2)
    for n, x, y in trees:
        todo.append((y, x, "tree-" + n))
        shade(s, x * T, y * T, 14)
    for n, x, y, way in people:
        todo.append((y + 0.99, x + 0.5, f"person-{n}-{way}"))
        shade(s, (x + 0.5) * T, (y + 1) * T - 2, 7)
    for y, x, n in sorted(todo):
        if n.startswith("tree-"):
            s.stand("trees/trees-" + season, f"{n}-grown-{season}", x * T, y * T)
        elif n.startswith("person-"):
            _, who, way = n.split("-")
            p = person(who, way)
            s.put(p, x * T - 8, round(y * T) - 36)
        else:
            place(s, n.rstrip("*"), x, y, season, 1, n.endswith("*"))
    return s


# ---------------------------------------------------------------- the Seedswap Fair
def fair():
    s = Scene(W, H, "spring")
    road = lambda x, y: abs(y - (22.6 + 0.8 * math.sin(x / 4.4))) < 1.6 or x < 4 + 1.2 * math.sin(y / 3.1)  # noqa: E731
    s.lay("earth", lambda x, y: True)
    s.lay("path", road)
    s.grass(lambda x, y: not road(x, y), "path")
    stand = [("seed-stall", 18, 5), ("seed-sacks", 22, 5), ("seedling-crates", 14, 5), ("camp-bench", 9, 8), ("swap-table", 27, 8), ("swap-table-b", 12, 13),
             ("flower-tub", 25, 9), ("flower-tub", 24, 19), ("flower-tub", 15, 19), ("seed-baskets", 9, 14), ("seedling-crate", 15, 13), ("seedling-crate", 30, 8),
             ("seedling-cart", 30, 14), ("fair-board", 23, 21), ("fair-arch", 19, 20), ("seedling-crates", 33, 9)]
    stand += [("bunting-post", x, 3) for x in (12, 16, 20, 24, 28)] + [("bunting", x, 3) for x in (14, 18, 22, 26)]
    stand += [("bunting-post", x, 17) for x in (7, 11, 27, 31)] + [("bunting", 9, 17), ("bunting", 29, 17)]
    stand += [("bush-a", 35, 4), ("fern-large", 6, 4), ("grass-tuft", 34, 18), ("bluebells", 36, 12), ("foxglove", 6, 11), ("grass-tuft", 22, 14)]
    trees = [("oak", 3.4, 3.4), ("birch", 37, 9), ("oak", 36.6, 19.4), ("birch", 8, 3)]
    people = [("odette", 18, 4, "down"), ("dorrie", 19, 4, "down"), ("alder", 20, 4, "down"), ("player", 19, 6, "up"), ("hattie", 26, 9, "right"),
              ("podge", 28, 7, "down"), ("linnet", 11, 14, "up"), ("tilda", 13, 12, "down"), ("rufus", 28, 14, "right"), ("cordelia", 22, 11, "left"),
              ("barnaby", 20, 11, "right"), ("toby", 17, 15, "right"), ("pim", 19, 16, "left"), ("wren", 23, 16, "down"), ("cuthbert", 19, 18, "down"),
              ("aurelle", 33, 15, "left"), ("walter", 9, 7, "down")]
    return dress(s, "spring", [], stand, trees, people).img.convert("RGB")


# ---------------------------------------------------------------- Frostday
def outline(cells):
    """The lake's smoothed outline as the game has it: px to it (1 is the first px of ice) and the
    place along it, walked round."""
    inside = box_blur(box_blur(np.kron(np.array(cells, float), np.ones((T, T))), 14), 14) > 0.46
    p = np.pad(inside, 1)
    edge = inside & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
    pts, at, run = np.argwhere(edge), 0, 0.0
    along, left = np.zeros(len(pts)), np.ones(len(pts), bool)
    left[0] = False
    while left.any():
        d = np.where(left, np.hypot(*(pts - pts[at]).T), 1e9)
        k = int(np.argmin(d))
        run += d[k]
        along[k], left[k], at = run, False, k
    dist, place_ = np.zeros(inside.shape), np.zeros(inside.shape)
    for y in range(inside.shape[0]):
        d2 = (pts[:, 0][None] - y) ** 2 + (pts[:, 1][None] - np.arange(inside.shape[1])[:, None]) ** 2
        k = np.argmin(d2, 1)
        dist[y], place_[y] = np.sqrt(d2[np.arange(len(k)), k]), along[k]
    return np.where(inside, np.round(dist) + 1, 1 - np.round(dist)).astype(int), place_.astype(int)


def lay_ice(s, cells, stamps):
    dist, along = outline(cells)
    a = np.array(s.img)
    ys, xs = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    fill = np.array(sheet("ground/ground-ice-winter")[0]["ground-ice-winter-fill"])
    a[dist > 0] = fill[ys % fill.shape[0], xs % fill.shape[1]][dist > 0]
    s.img = Image.fromarray(a)
    for n, x, y in stamps:
        s.put(sheet("ground/ground-ice-detail-winter")[0]["ground-ice-detail-winter-" + n], x * T, y * T)
    a = np.array(s.img)
    strip = np.array(sheet("ground/ground-iceshore-winter")[0]["ground-iceshore-winter-edge"])
    row = dist + 7
    ok = (row >= 0) & (row < strip.shape[0])
    got = strip[np.clip(row, 0, strip.shape[0] - 1), along % strip.shape[1]]
    ok &= got[..., 3] > 0
    a[ok] = got[ok]
    s.img = Image.fromarray(a)


def lake(x, y):
    d = ((x - 17.5) / 16.5) ** 2 + ((y - 9.5) / 9.6) ** 2 + 0.10 * math.sin(x / 1.9) + 0.08 * math.sin(y / 1.5)
    return d < 1


STAMPS = [("crack-a", 6, 6), ("crack-b", 21, 4), ("crack-c", 13.4, 14.4), ("crack-a", 19, 3), ("crack-c", 27.6, 7), ("crack-b", 9.4, 11.6),
          ("scratch-a", 13.2, 10.4), ("scratch-b", 17.6, 12.6), ("scratch-c", 11, 7.6), ("scratch-a", 21.4, 14.8), ("scratch-b", 25, 9.4), ("scratch-c", 5.2, 10),
          ("drift-d", 3.4, 13), ("drift-a", 17.6, 2.6), ("drift-b", 28.4, 11), ("drift-c", 14.6, 5.4), ("drift-c", 22.4, 10.6), ("drift-b", 11.6, 16),
          ("sheen-a", 8.2, 9.6), ("sheen-b", 19, 10.2), ("sheen-a", 25.6, 5.4), ("sheen-b", 16.2, 15.4)]


def frostday(night=False):
    s = Scene(W, H, "winter")
    road = lambda x, y: abs(y - (21.8 + 0.6 * math.sin(x / 4))) < 1.4 or x > 34.6 + 0.9 * math.sin(y / 3) and x < 37.4 + 0.9 * math.sin(y / 3)  # noqa: E731
    s.lay("earth", lambda x, y: True)
    s.lay("path", road)
    s.grass(lambda x, y: not road(x, y), "path")
    lay_ice(s, [[lake(x, y) for x in range(W)] for y in range(H)], STAMPS)
    holes = [(x, y) for y in (6, 10, 14) for x in (10, 14, 18, 22)]
    flat = [("ice-hole-" + "ab"[(i + i // 4) % 2], x, y) for i, (x, y) in enumerate(holes)]
    fire, lamp, tall = ("brazier-lit", "snow-lantern-lit", "cove-lantern-lit") if night else ("brazier-lit", "snow-lantern", "cove-lantern")
    stand = [("frost-counter", 26, 21), ("prize-table", 30, 20), ("fish-scale", 22, 20), ("ice-carving", 26, 13), ("camp-bench", 7, 21), ("wood-sledge", 11, 22),
             ("sledge", 4, 19), ("sledge*", 29, 5), (fire, 15, 21), (fire, 9, 20), (fire, 25, 4), ("ice-stool", 23, 7), ("ice-stool*", 15, 11), ("ice-stool", 11, 7)]
    stand += [("snowman-a", 33, 4), ("snowman-b", 33, 8), ("snowman-a*", 33, 12), ("snowman-b*", 33, 16)]
    stand += [(lamp, x, y) for x, y in ((6, 18), (12, 19), (24, 19), (29, 16), (20, 2), (8, 3))] + [(tall, 33, 20), (tall, 2, 20)]
    stand += [("rope-rail", x, 19) for x in (13, 15)] + [("rope-rail-end", 17, 19), ("rope-rail", 19, 19), ("rope-rail-end", 21, 19)]
    stand += [("bunting-post", x, 24) for x in (20, 24, 28, 32)] + [("bunting", x, 24) for x in (22, 26, 30)]
    stand += [("reeds-b", 3, 6), ("bulrushes", 4, 14), ("shore-stone-a", 26, 16)]
    trees = [("pine", 38.6, 6), ("oak", 2, 4), ("birch", 38.6, 14), ("pine", 5, 26), ("birch", 13.4, 26), ("pine", 37, 25.4)]
    people = [("cordelia", 26, 20, "down"), ("barnaby", 27, 20, "down"), ("cuthbert", 23, 22, "right"), ("player", 14, 9, "down"), ("rushie", 22, 11, "up"),
              ("walter", 18, 7, "up"), ("hattie", 7, 20, "down"), ("podge", 16, 22, "left"), ("linnet", 18, 22, "up"), ("tilda", 14, 22, "right"),
              ("rufus", 30, 21, "up"), ("toby", 12, 16, "right"), ("pim", 16, 17, "left"), ("wren", 20, 16, "down"), ("dorrie", 32, 9, "right"), ("aurelle", 28, 14, "left"), ("alder", 10, 11, "up")]
    s = dress(s, "winter", flat, stand, trees, people)
    if not night:
        return s.img.convert("RGB")
    lights = [(x + 0.5, y - 0.6, 78) for n, x, y in stand if n == "brazier-lit"]
    lights += [(x + 0.5, y + 0.4, 42) for n, x, y in stand if n == "snow-lantern-lit"]
    lights += [(x + 0.7, y - 0.6, 58) for n, x, y in stand if n == "cove-lantern-lit"]
    a = np.array(s.img.convert("RGB")).astype(float)
    ys, xs = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    m = np.ones(a.shape) * np.array([0.42, 0.38, 0.56])
    for x, y, r in lights:
        lift = np.clip(1 - np.hypot(xs - x * T, ys - y * T) / r, 0, 1) ** 1.2
        m += (np.array([1.0, 0.86, 0.62]) - m) * lift[..., None]
    halo = sum(np.clip(1 - np.hypot(xs - x * T, ys - y * T) / (r / 5), 0, 1) ** 2 for x, y, r in lights)
    return Image.fromarray(np.clip(a * m + halo[..., None] * np.array([90, 62, 20]), 0, 255).astype(np.uint8))


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, img in (("fair", fair()), ("frostday", frostday()), ("frostday-dusk", frostday(True))):
        img.save(os.path.join(OUT, f"a6a-{name}-1x.png"))
        big(img, 3).save(os.path.join(OUT, f"a6a-{name}-3x.png"))
    for season in ("spring", "winter"):
        pieces(season, NAMES).save(os.path.join(OUT, f"a6a-pieces-{season}-4x.png"))


if __name__ == "__main__":
    main()
