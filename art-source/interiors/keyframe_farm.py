"""N2e (note 142): the barn and coop key frame.

    python3 art-source/interiors/keyframe_farm.py

Composes `barn.json` and `coop.json` at tiers 0, 1 and 2 as the game shows them
(a tier layer's non empty cell wins) in the farm set (`farm/`) with the human set's wall tops, the
approved animals, a human and a Brimmer laid on top, each on the game's ground shadow. Writes
`art-source/build/review/n2e-keyframe-barn.png` at 3x, with the approved farm house and the
barn's and coop's outsides beside it.
"""
import importlib.util
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "art-source", "animals"))
import keyframe_farmhouse as kf  # noqa: E402  (the human set, people, shadows)
import review as animals  # noqa: E402

_spec = importlib.util.spec_from_file_location("farm_seed", os.path.join(HERE, "farm", "seed.py"))
farm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(farm)
_spec = importlib.util.spec_from_file_location("farm_hand", os.path.join(HERE, "farm", "hand_farm.py"))
hand = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hand)
human, px, TS, rs = kf.seed, kf.px, kf.TS, kf.rs

REVIEW = os.path.join(ROOT, "art-source", "build", "review")
OUT = os.path.join(REVIEW, "n2e-keyframe-barn.png")
Z = 3
SHADE = ((40, 24, 20), 0.30)  # the game's contact shade over the floor (note 133, I1e)
# The barn's stall: these wall cells are oak boarding standing on the floor, not cob.
STALL = {"barn": {(1, 9): "mid", (2, 9): "mid", (3, 9): "mid", (4, 9): "end", (4, 11): "post"},
         "coop": {}}
# Face strips by map column; the rest plain, alternating.
STRIPS = {  # a post and its two braces stay inside one tier's columns; no window in a corner
    "barn": {6: "window", 10: "brace-left", 11: "post", 12: "brace-right", 13: "patch",
             14: "window", 16: "brace-left", 17: "post", 18: "brace-right"},
    "coop": {9: "brace-left", 10: "post", 11: "brace-right",  # clear of the incubator at 12 (N2g)
             16: "brace-left", 17: "post", 18: "brace-right"},
}
# The coop's windows come with its tiers (the tier 0 outside has none, note 136 W).
COOP_WINDOWS = {5: 1, 15: 2}


def strips(name, tier):
    more = {x: "window" for x, t in COOP_WINDOWS.items() if tier >= t} if name == "coop" else {}
    return {**STRIPS[name], **more}


# Fixtures against the back wall: piece, left column (foot on the wall's bottom row), first tier.
AGAINST = {"barn": [("hay-store", 1, 0), ("hopper", 9, 0), ("hay-store", 21, 2)],
           "coop": [("perch", 1, 0), ("hopper", 7, 0), ("nest-boxes", 8, 0), ("incubator", 12, 1),
                    ("nest-boxes", 13, 2), ("perch", 19, 2)]}
STRAW = {"barn": [("straw-bed", 1, 10), ("straw-0", 12, 4), ("straw-1", 6, 7),
                  ("straw-2", 16, 9), ("straw-few", 9, 5), ("straw-few", 3, 6),
                  ("straw-few", 18, 5), ("straw-few", 11, 10)],
         "coop": [("straw-1", 7, 3), ("straw-2", 3, 5), ("straw-few", 2, 3),
                  ("straw-1", 13, 4), ("straw-2", 19, 4)]}


def load_map(name, tier):
    m = json.load(open(os.path.join(ROOT, "src", "content", "maps", name + ".json")))
    lay = {l["name"]: l for l in m["layers"]}
    shape = (m["height"], m["width"])
    ground = np.array(lay["ground"]["data"]).reshape(shape)
    for t in range(1, tier + 1):
        g = np.array(lay[f"ground-t{t}"]["data"]).reshape(shape)
        ground = np.where(g > 0, g, ground)
    marks = lay["markers"]["objects"]
    prop = lambda o, k: next((p["value"] for p in o.get("properties", []) if p["name"] == k), None)  # noqa: E731
    exits = [o for o in marks if o["type"] == "exit" and (prop(o, "tier") or 0) <= tier]
    door = max(exits, key=lambda o: prop(o, "tier") or 0)
    benches = sorted((int(o["x"] // TS), int(o["y"] // TS)) for o in marks
                     if o["name"].startswith("bench-"))
    return ground, (int(door["x"] // TS), int(door["y"] // TS)), benches


def floor_at(tiles, x, y):
    bx, by = x // 3, y // 3
    # neighbours never take the same block: 5 blocks, steps 1 and 2 (a knight's pattern)
    b = tiles[farm.COBBLES[(bx + 2 * by) % 5]]
    return b[(y % 3) * TS:(y % 3 + 1) * TS, (x % 3) * TS:(x % 3 + 1) * TS]


def shell(name, tier):
    ground, door, benches = load_map(name, tier)
    h, w = ground.shape
    keep = max(x for x in range(w) if ground[:, x].any()) + 1
    P = 1  # a void margin
    rows = ["." * (keep + 2)]
    for y in range(h):
        r = "."
        for x in range(keep):
            v = ground[y, x]
            r += "F" if (x, y) in STALL[name] else "." if v == 0 else "W" if v == kf.WALL else "F"
        rows.append(r + ".")
    rows.append("." * (keep + 2))
    tiles = farm.load()
    faces, step = human.FACES, human.step_down
    human.FACES, human.step_down = farm.FACES, lambda i: i  # the shade is laid below, as in game
    try:
        out = human.render(
            rows, tiles=tiles,
            face_at=lambda x, y: strips(name, tier).get(x - P, f"plain-{(x - P) % 2}"),
            floor_at=lambda x, y: floor_at(tiles, x - P, y - P),
            door_at=lambda x, y: (x - P, y - P) == door)
    finally:
        human.FACES, human.step_down = faces, step
    out = kf.hand_caps(out, human.load())
    for piece, tx, ty in STRAW[name]:
        a = tiles[piece]
        if (tx + P) * TS + a.shape[1] > out.shape[1] - TS or ground[ty, tx + 1] == kf.WALL:
            continue  # outside this tier's room
        reg = out[(ty + P) * TS:(ty + P) * TS + a.shape[0], (tx + P) * TS:(tx + P) * TS + a.shape[1]]
        reg[a > 0] = a[a > 0]
    floorpx = human.masks(rows)[3]
    shade = floorpx & (human.distance(~floorpx, 2) <= 2)
    dx, dy = door[0] + P, door[1] + P
    shade[dy * TS:, dx * TS:(dx + 1) * TS] = False
    return out, shade, tiles, benches, P


def light(idx, col, P):
    """The small window's day pool on the floor, one step lighter, fading out."""
    lit = {hand.STONE: hand.CROWN, hand.JOINT: hand.STONE, hand.GAP: hand.STONE}
    x0, y0 = (col + P) * TS + 2, (3 + P) * TS + 4
    for y in range(18):
        for x in range(12):
            if x in (5, 6) or (y > 11 and (x + y) % 2):
                continue
            i = idx[y0 + y, x0 + x]
            idx[y0 + y, x0 + x] = lit.get(i, human.step_up(i))


def beast(name, coat, r, c, mirror=False):
    size = 32 if name in ("cow", "goat", "sheep", "pig") else 16
    a = animals.load(name, coat)[r * size:(r + 1) * size, c * size:(c + 1) * size]
    return Image.fromarray(np.ascontiguousarray(a[:, ::-1] if mirror else a), "RGBA")


def compose(name, tier, hay, actors):
    idx, shade, tiles, benches, P = shell(name, tier)
    pal = px.variant_palette("home")
    for col, kind in strips(name, tier).items():
        if kind == "window" and (col + P + 1) * TS < idx.shape[1] - TS:
            light(idx, col, P)
    rgba = px.to_rgba(idx, pal).astype(float)
    rgb, k = SHADE
    rgba[shade, :3] = rgba[shade, :3] * (1 - k) + np.array(rgb) * k
    out = Image.fromarray(rgba.astype(np.uint8), "RGBA")
    pic = lambda n: Image.fromarray(px.to_rgba(tiles[n], pal), "RGBA")  # noqa: E731
    stand = []
    low = "low-" if name == "coop" else ""
    # the troughs are one run, so they take one shadow (the game package needs the same)
    run = Image.new("RGBA", (len(benches) * TS, 2 * TS))
    for n, (tx, ty) in enumerate(benches):
        part = "left" if n == 0 else "right" if n == len(benches) - 1 else "mid"
        full = "-hay" if n < hay else ""
        if full and part == "mid" and n % 2 == 0:
            full = "-hay-b"
        im = pic(f"trough-{low}{part}{full}")
        run.alpha_composite(im, (n * TS, run.height - im.height))
    stand.append((run, benches[0][0] * TS, (benches[0][1] + 1) * TS, "prop"))
    for piece, tx, first in AGAINST[name]:
        if tier >= first:
            stand.append((pic(piece), tx * TS, 3 * TS, "prop"))
    for (tx, ty), part in STALL[name].items():
        stand.append((pic("partition-" + part), tx * TS, (ty + 1) * TS, "wall"))
    stand += actors
    for im, x, ground, kind in sorted(stand, key=lambda t: t[2]):
        x, ground = x + P * TS, ground + P * TS
        if kind != "wall":
            size = rs.prop_size(im.width) if kind == "prop" else rs.figure_size(kind)
            rs.under(out, x + im.width / 2, ground, size, "dirt", 1)
        out.alpha_composite(im, (x, ground - im.height))
    return out


def big(im, z=Z):
    return im.resize((im.width * z, im.height * z), Image.NEAREST)


def main():
    man = kf.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots",
                                "hair-short-front"])
    brim = kf.person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt",
                                    "boots", "hair-curls-short-front"])
    cows = [(beast("cow", 0, 2, 0), 5 * TS, 5 * TS - 4, 18), (beast("cow", 1, 1, 0), 13 * TS, 7 * TS, 22),
            (beast("cow", 0, 4, 0), TS + 8, 12 * TS - 4, 24),
            (man, 10 * TS, 6 * TS, 10), (brim, 8 * TS, 9 * TS, 10)]
    east = [(beast("cow", 1, 0, 0), 16 * TS, 11 * TS - 6, 18)]
    far = [(beast("cow", 0, 1, 0), 19 * TS + 8, 7 * TS, 22)]
    barns = [compose("barn", t, h, cows + (east if t else []) + (far if t > 1 else []))
             for t, h in ((0, 3), (1, 4), (2, 6))]
    hens = [(beast("chicken", 0, 1, 0), 4 * TS, 5 * TS, 8), (beast("chicken", 1, 0, 0), 6 * TS, 6 * TS, 8),
            (beast("chicken", 0, 3, 2), 8 * TS, 5 * TS - 4, 8),
            (beast("chicken", 1, 4, 0), 7 * TS + 4, 7 * TS - 5, 8),
            (man, 2 * TS, 5 * TS, 10), (brim, 3 * TS + 2, 7 * TS - 4, 10)]
    more = [(beast("chicken", 0, 0, 0), 13 * TS, 6 * TS, 8), (beast("chicken", 1, 1, 0), 17 * TS, 5 * TS, 8)]
    coops = [compose("coop", 0, 2, hens), compose("coop", 1, 3, hens + more[:1]),
             compose("coop", 2, 4, hens + more)]
    pal = px.variant_palette("home")
    grass = tuple(int(v) for v in px.to_rgba(np.array([[farm.I("meadow", 4)]], np.uint8), pal)[0, 0])
    yard = Image.new("RGBA", (246, 134), grass)
    x = 6
    for n in ("barn-open", "coop"):
        im = Image.fromarray(px.to_rgba(px.read_indexed(
            os.path.join(ROOT, "art-source", "objects", n + ".png")), pal), "RGBA")
        yard.alpha_composite(im, (x, 130 - im.height))
        x += im.width + 8
    house = Image.open(os.path.join(REVIEW, "keyframe-farmhouse.png")).convert("RGBA")
    house = house.crop((110, 140, 110 + 738, 140 + 420))  # the start room, already 3x
    left = [(f"Barn, tier {t}", big(b)) for t, b in enumerate(barns)]
    right = [("Coop, tier 0", big(coops[0])), ("Coop, tier 1", big(coops[1])), ("Coop, tier 2", big(coops[2])),
             ("Approved farm house", house), ("Approved outsides", big(yard))]
    pad, lab = 12, 18
    wl, wr = (max(p.width for _, p in c) for c in (left, right))
    ht = max(sum(p.height + lab + pad for _, p in c) for c in (left, right)) + pad
    canvas = Image.new("RGBA", (wl + wr + 3 * pad, ht), (50, 46, 44, 255))
    for x, col in ((pad, left), (2 * pad + wl, right)):
        y = pad
        for text, p in col:
            ImageDraw.Draw(canvas).text((x, y), text + " (3x)", fill=(235, 225, 205, 255))
            canvas.alpha_composite(p, (x, y + lab))
            y += p.height + lab + pad
    os.makedirs(REVIEW, exist_ok=True)
    canvas.save(OUT)
    print(f"wrote {os.path.relpath(OUT, ROOT)} {canvas.width}x{canvas.height}")


if __name__ == "__main__":
    main()
