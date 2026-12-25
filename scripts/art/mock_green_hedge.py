#!/usr/bin/env python3
"""Mocks for the other festivals (note 147 A6b): the Harvest Showing on the green and Hollow Eve in
the hedge maze, both on the real maps' cells, and Lamplight Evening on a 40 by 26 tile beach.

    python3 scripts/art/mock_green_hedge.py

Writes art-source/build/review/wild/a6b-*.png (git ignored): the green, the odd year's maze by day and
in the evening, the even year's in the evening and the Beach at dusk, each at 1x and 3x, the hedge's
47 shapes and the pieces at 4x. Run the art export first. `lay_hedge` is the reference for the
renderer: one tile a hedge cell by `hedge_key`, the same rule as `hedgeMazeKey` in scenery.ts.
"""
import json
import math
import os
import re

import numpy as np
from PIL import Image

from mock_festivals import person
from mock_shore import beach_ground, coast, deck
from mock_wild_places import FRAMES, PIECES, TABLE, pieces, place
from mock_wild_scenery import shade
from mock_wild_ground import OUT, ROOT, T, Scene, big, sheet

NAMES = re.findall(r'\n  "?([\w-]+)"?: \{\s*size', TABLE[:TABLE.index("export const SUN_SHAFTS")])
NAMES = NAMES[NAMES.index("bandstand"):]
FRAMES |= {n: 4 for n in ("eve-ghost", "bonfire-lit", "float-lantern-a", "float-lantern-b", "float-lantern-c")}
BESIDE = ((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))


def shape(bits):
    for k in (1, 3, 5, 7):
        if not (bits >> (k - 1) & 1 and bits >> ((k + 1) % 8) & 1):
            bits &= ~(1 << k)
    return bits


SHAPES = sorted({shape(b) for b in range(256)})


def hedge_key(hedge, x, y):
    """Which tile a hedge cell shows. `hedge(x, y)` is true past the map's edge."""
    bits = sum(1 << k for k, (dx, dy) in enumerate(BESIDE) if hedge(x + dx, y + dy))
    return f"hedge-maze-fall-{SHAPES.index(shape(bits))}-{(x + 2 * (y // 2)) % 4 + 4 * (y % 2)}"


def cells(name):
    """Width, height, the hedge cells (tile 6) and the path cells (ground 3) of a map."""
    with open(os.path.join(ROOT, "src", "content", "maps", name + ".json")) as f:
        m = json.load(f)
    w, h = m["width"], m["height"]
    layer = {k["name"]: k.get("data") for k in m["layers"]}
    return w, h, (lambda x, y: not (0 <= x < w and 0 <= y < h) or layer["objects"][y * w + x] == 6), (lambda x, y: layer["ground"][y * w + x] == 3)


def spot(name, x, y):
    body = TABLE[re.search(rf'\n  "?{name}"?: \{{', TABLE).start():]
    body = body[:body.index("\n  },")]
    foot, off = re.search(r"footprint: \[(\d+)", body), re.search(r"offset: \[(-?\d+), (-?\d+)\]", body)
    dx, dy = (int(off[1]), int(off[2])) if off else (0, 0)
    return x + (1 if foot and int(foot[1]) % 2 == 0 else 0.5) + dx / T, y + 1 + dy / T


def lay_hedge(s, w, h, hedge):
    """The hedges' strip of shade on the ground, and one (foot, picture) a cell to sort with the rest."""
    tiles = sheet("scenery/hedge-maze-fall")[0]
    out = [(x, y, tiles[hedge_key(hedge, x, y)]) for y in range(h + 1) for x in range(w) if hedge(x, y)]
    mask = np.zeros((h * T + 24, w * T), bool)
    for x, y, p in out:
        a = np.array(p)[16:, :, 3] > 0
        mask[y * T:y * T + 16, x * T:x * T + 16] |= a
    fall = np.zeros_like(mask)
    for k in (1, 2, 3):
        fall[k:] |= mask[:-k]
    a = np.array(s.img)
    a[fall[:h * T], :3] = (a[fall[:h * T], :3] * (0.72, 0.72, 0.80)).astype(np.uint8)
    s.img = Image.fromarray(a)
    return out


def stage(s, season, flat=(), stand=(), trees=(), people=(), houses=(), chests=(), hedges=()):
    for n, x, y in flat:
        place(s, n.rstrip("*"), x, y, season, 1, n.endswith("*"))
    todo = [((y + 1) * T, 0, lambda p=p, x=x, y=y: s.put(p.crop((0, max(0, 16 - y * T), 16, 32)), x * T, max(0, y * T - 16))) for x, y, p in hedges]
    for n, x, y in stand:
        base = n.rstrip("*")
        fx, fy = spot(base, x, y)
        if PIECES[base][1]:
            shade(s, fx * T, fy * T - 1, PIECES[base][1] / 2)
        todo.append((fy * T, 1, lambda b=base, fx=fx, fy=fy, n=n: place(s, b, fx, fy, season, 1, n.endswith("*"))))
    for n, x, y in trees:
        shade(s, x * T, y * T, 14)
        todo.append((y * T, 1, lambda n=n, x=x, y=y: s.stand("trees/trees-" + season, f"tree-{n}-grown-{season}", x * T, y * T)))
    for n, x, y in houses:
        todo.append((y * T, 1, lambda n=n, x=x, y=y: s.stand("buildings/buildings-" + season, f"{n}-{season}", x * T, y * T)))
    for n, x, y in chests:
        shade(s, (x + 0.5) * T, (y + 1) * T - 9, 7)  # lifted 7 px: the hedge to the south covers 9
        todo.append(((y + 1) * T, 1, lambda n=n, x=x, y=y: s.put(sheet("placed/placed-decor-tall")[0][n], x * T, (y - 1) * T - 7)))
    for n, x, y, way in people:
        shade(s, (x + 0.5) * T, (y + 1) * T - 2, 7)
        todo.append(((y + 0.99) * T, 1, lambda n=n, x=x, y=y, way=way: s.put(person(n, way), x * T, round((y + 0.99) * T) - 36)))
    for _, _, draw in sorted(todo, key=lambda q: q[:2]):
        draw()
    return s


LIGHTS = {"bonfire-lit": (0, -1.2, 92), "hedge-lantern-lit": (0, -0.5, 44), "eve-gourds-lit": (0, -1, 50), "eve-gourd-lit": (0, -0.4, 34), "eve-booth": (0, -1.4, 52),
          "eve-guest": (0.4, -0.8, 34), "lantern-stall-lit": (0, -2, 76), "lantern-pole-lit": (0.7, -2, 56), "lantern-basket-lit": (0, -0.9, 34), "lantern-string-lit": (0, -1.6, 62),
          "dock-lantern-lit": (0.7, -2, 58), "float-lantern-a": (0, -0.6, 30), "float-lantern-b": (0, -0.6, 30), "float-lantern-c": (0, -0.6, 24)}


def night(img, stand, tint=(0.42, 0.38, 0.56)):
    """The evening's tint with a warm pool round each light (as A6a's dusk)."""
    a = np.array(img.convert("RGB")).astype(float)
    ys, xs = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    m, halo = np.ones(a.shape) * np.array(tint), np.zeros(a.shape[:2])
    for n, x, y in stand:
        if n.rstrip("*") in LIGHTS:
            dx, dy, r = LIGHTS[n.rstrip("*")]
            fx, fy = spot(n.rstrip("*"), x, y)
            d = np.hypot(xs - (fx + dx) * T, ys - (fy + dy) * T)
            m += (np.array([1.0, 0.86, 0.62]) - m) * (np.clip(1 - d / r, 0, 1) ** 1.2)[..., None]
            halo = np.maximum(halo, np.clip(1 - d / (r / 5), 0, 1) ** 2)
    return Image.fromarray(np.clip(a * m + halo[..., None] * np.array([70, 48, 16]), 0, 255).astype(np.uint8))


# ---------------------------------------------------------------- the Harvest Showing
def green():
    w, h, _, way = cells("green")
    s = Scene(w, h, "fall")
    s.lay("earth", lambda x, y: True)
    s.lay("path", way)
    s.grass(lambda x, y: not way(x, y), "path")
    stand = [("bandstand", 18, 6), ("show-table", 16, 8), ("show-judge", 19, 8), ("show-counter", 23, 8), ("cider-stall", 10, 12), ("camp-bench", 6, 14),
             ("show-neighbour", 7, 9), ("show-child", 26, 10), ("show-baker", 12, 16), ("signpost", 17, 20),
             ("apple-barrels", 7, 11), ("corn-stook", 9, 5), ("corn-stook*", 27, 5), ("gourd-heap", 28, 15), ("hay-seat", 21, 11), ("hay-seat", 14, 15), ("hay-seat", 29, 10),
             ("gourd-heap*", 5, 7), ("corn-stook", 30, 14), ("apple-barrels", 26, 16), ("corn-stook", 3, 8)]
    stand += [("bunting-post", x, 17) for x in (5, 9, 13, 21, 25, 29)] + [("bunting", x, 17) for x in (7, 11, 23, 27)]
    stand += [("bunting-post", x, 5) for x in (10, 14, 22, 26)] + [("bunting", x, 5) for x in (12, 24)]
    stand += [("bush-a", 1, 9), ("bush-b", 33, 16), ("bush-small-a", 32, 9), ("grass-tuft", 11, 18), ("grass-tuft", 25, 13), ("bush-c", 1, 16), ("bush-a", 33, 6)]
    trees = [("oak", 11.6, 2.6), ("birch", 14.6, 3), ("oak", 18.2, 2.2), ("birch", 21.6, 2.8), ("oak", 25, 2.6), ("birch", 1, 6.4), ("oak", 34.8, 11.6), ("oak", 1.2, 20.4), ("birch", 6, 21.6),
             ("oak", 11, 21.8), ("birch", 23, 21.8), ("oak", 28.6, 21.6), ("oak", 34.6, 20.6), ("birch", 35, 4.4)]
    people = [("cuthbert", 21, 9, "left"), ("odette", 14, 10, "up"), ("dorrie", 15, 10, "up"), ("player", 16, 9, "up"), ("tilda", 17, 10, "up"), ("rufus", 18, 10, "right"),
              ("cordelia", 13, 10, "right"), ("barnaby", 22, 9, "up"), ("alder", 24, 9, "up"), ("hattie", 10, 11, "down"), ("podge", 11, 11, "down"), ("linnet", 9, 11, "down"),
              ("pim", 10, 13, "up"), ("aurelle", 17, 7, "down"), ("walter", 7, 13, "down"), ("toby", 21, 16, "left"), ("wren", 23, 15, "right"), ("rushie", 4, 17, "right")]
    houses = [("burrow-retired", 6, 4), ("burrow-gardener", 30.6, 4)]
    return stage(s, "fall", (), stand, trees, people, houses).img.convert("RGB")


# ---------------------------------------------------------------- Hollow Eve
ODD = {"map": "hedge", "scares": [("eve-scarecrow", 11, 4), ("eve-gourds", 13, 8), ("eve-ghost", 15, 10), ("eve-guest", 17, 12)], "sign": (9, 5), "chest": (21, 14), "cart": (20, 13),
       "lamps": [(5, 1), (9, 1), (13, 1), (19, 1), (7, 5), (14, 5), (17, 7), (19, 9), (9, 9), (12, 11), (6, 11), (10, 13), (15, 13), (17, 11), (21, 13), (18, 3), (7, 13), (22, 4)],
       "tops": [("ball", 4, 1), ("ball", 18, 13), ("ball", 6, 9), ("ball", 4, 11)],
       "people": [("cuthbert", 3, 2, "down"), ("odette", 2, 4, "down"), ("dorrie", 1, 7, "down"), ("toby", 3, 8, "left"), ("pim", 2, 9, "up"), ("wren", 1, 9, "right"), ("player", 2, 12, "up"),
                  ("hattie", 6, 1, "down"), ("podge", 10, 1, "down"), ("linnet", 12, 1, "down"), ("alder", 20, 1, "down"), ("tilda", 22, 3, "left"), ("rufus", 22, 5, "left"), ("cordelia", 22, 9, "left"),
                  ("barnaby", 22, 11, "left"), ("walter", 16, 15, "up"), ("aurelle", 8, 15, "up")]}
EVEN = {"map": "hedge-even", "scares": [("eve-scarecrow", 17, 18), ("eve-gourds", 15, 16), ("eve-ghost", 15, 8), ("eve-raven", 9, 14), ("eve-guest", 23, 8)], "sign": (25, 5), "chest": (21, 4), "cart": (20, 3),
        "lamps": [(5, 1), (9, 1), (13, 1), (18, 1), (23, 1), (7, 5), (12, 5), (22, 5), (8, 7), (12, 7), (17, 7), (23, 7), (29, 7), (16, 9), (10, 11), (21, 11), (25, 11), (28, 13), (11, 13), (21, 13), (14, 15), (18, 15), (25, 17), (6, 17), (14, 17),
                  (8, 19), (13, 19), (17, 19), (22, 19), (25, 13)],
        "tops": [("ball", 4, 1), ("ball", 16, 9), ("ball", 22, 9), ("ball", 8, 13), ("ball", 18, 13), ("ball", 4, 11)],
        "people": [("cuthbert", 3, 2, "down"), ("odette", 2, 4, "down"), ("dorrie", 1, 7, "down"), ("pim", 2, 9, "up"), ("player", 7, 8, "right"), ("hattie", 6, 1, "down"), ("podge", 11, 1, "down"),
                   ("linnet", 16, 1, "down"), ("alder", 30, 3, "left"), ("tilda", 30, 8, "left"), ("walter", 18, 21, "up"), ("aurelle", 9, 21, "up")]}


def maze(year, evening):
    w, h, hedge, _ = cells(year["map"])
    s = Scene(w, h, "fall")
    s.lay("earth", lambda x, y: True)
    s.lay("path", lambda x, y: True)
    hedges = lay_hedge(s, w, h, hedge)
    lit = "-lit" if evening else ""
    stand = [("bonfire" + lit, 2, 8), ("hay-seat", 1, 7), ("eve-booth", 3, 4), ("signpost", 2, 14), ("eve-gourd" + lit, 1, 1), ("eve-gourd" + lit, 1, 5), ("eve-gourd" + lit, 3, 10)]
    stand += [(n + (lit if n == "eve-gourds" else ""), x, y) for n, x, y in year["scares"]] + [("hedge-" + n, x, y) for n, x, y in year["tops"]]
    stand += [("hedge-lantern" + lit, x, y) for x, y in year["lamps"]] + [("hedge-sign", *year["sign"]), ("hedge-wicket", *year["cart"])]
    for x, y in year["lamps"] + [year["sign"], year["cart"]]:
        if not hedge(x, y) or hedge(x, y + 1):
            raise SystemExit(f"{year['map']}: nothing can hang on the hedge at {x}, {y}")
    stage(s, "fall", (), stand, (), year["people"], (), [("chest-chest", *year["chest"])], hedges)
    return night(s.img, stand, (0.36, 0.34, 0.56)) if evening else s.img.convert("RGB")


# ---------------------------------------------------------------- Lamplight Evening
def lamplight():
    s = beach_ground("summer")
    flat = deck("pier", 12, 12, 9)
    stand = [("lantern-stall-lit", 21, 8), ("lantern-basket-lit", 24, 8), ("driftwood-bench", 26, 9), ("bonfire-lit", 5, 9), ("driftwood-log", 37, 7)]
    stand += [("lantern-pole-lit", x, y) for x, y in ((2, 12), (8, 12), (17, 10), (28, 12), (35, 11), (38, 12))]
    stand += [("bunting-post", x, 5) for x in (15, 19, 23, 27)] + [("lantern-string-lit", x, 5) for x in (17, 21, 25)]
    stand += [("dock-lantern-lit", 14, 16), ("dock-lantern-lit*", 10, 18), ("dock-lantern-lit", 14, 20), ("marram-a", 1, 6), ("marram-c", 36, 5), ("marram-b", 14, 6), ("sea-rock-medium", 35, 21), ("sea-rock-small", 4, 22)]
    for k, (x, y) in enumerate(((18, 17), (21, 16), (24, 18), (20, 20), (27, 17), (23, 22), (30, 19), (17, 23), (28, 23), (33, 16), (7, 20), (3, 19), (8, 23), (26, 20), (32, 24), (20, 24), (36, 18), (5, 24))):
        stand.append(("float-lantern-" + "abacb"[k % 5], x, y))
    line = lambda x: math.floor(coast(x)) - 2  # noqa: E731
    people = [("cordelia", 20, 7, "down"), ("barnaby", 21, 7, "down"), ("cuthbert", 23, 10, "down"), ("player", 21, 9, "up"), ("walter", 27, 8, "down"), ("dorrie", 26, 8, "down"), ("aurelle", 7, 9, "left"),
              ("rushie", 12, 18, "up"), ("toby", 26, 9, "right"), ("pim", 7, 11, "right")]
    people += [(n, x, line(x), "up") for n, x in (("hattie", 19), ("podge", 20), ("linnet", 22), ("odette", 23), ("alder", 24), ("tilda", 18), ("rufus", 36), ("wren", 5))]
    trees = [("pine", 1.4, 3.6), ("birch", 33.4, 2.6)]
    stage(s, "summer", [(n, x, y) for n, x, y in flat], stand, trees, people)
    return night(s.img, stand)


def shapes():
    """The 47 shapes on the lawn, two phases of each."""
    s = Scene(24, 13, "fall")
    s.lay("earth", lambda x, y: True)
    tiles = sheet("scenery/hedge-maze-fall")[0]
    for k in range(94):
        s.put(tiles[f"hedge-maze-fall-{k // 2}-{(k % 2) * 5}"], 6 + (k % 16) * 24, 6 + (k // 16) * 34)
    return s.img.convert("RGB")


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, img in (("green", green()), ("hedge-day", maze(ODD, False)), ("hedge-evening", maze(ODD, True)), ("hedge-even-evening", maze(EVEN, True)), ("beach-dusk", lamplight())):
        img.save(os.path.join(OUT, f"a6b-{name}-1x.png"))
        big(img, 3).save(os.path.join(OUT, f"a6b-{name}-3x.png"))
    for season in ("summer", "fall"):
        pieces(season, NAMES).save(os.path.join(OUT, f"a6b-pieces-{season}-4x.png"))
    big(shapes(), 4).save(os.path.join(OUT, "a6b-hedge-shapes-4x.png"))


if __name__ == "__main__":
    main()
