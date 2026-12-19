#!/usr/bin/env python3
"""Render the review image for the coop animal sheets (note 140, A2a seed and A2b shape pass).

Usage: review.py [--batch coop|barn] [name.png] (default a2-coop-shape.png for coop, a3-barn-seed.png
for barn, written to art-source/build/review/). Barn: 32 by 32 cells, the sheets include the shorn
sheep, a coop chicken stands beside each person row, and the comparison row has Stardew barn animals.

Sections, top to bottom: every sheet at 4x with its coats; the six sheets (first coat) at 8x;
each adult and young standing beside a person with the game's ground shadow; a row with the
approved cat and dog beside the animals at 4x (line weight, outline, density); a comparison row
with cropped Stardew reference frames (study only, git-ignored, never copied into the art).
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

BATCH = "barn" if "--batch" in sys.argv and sys.argv[sys.argv.index("--batch") + 1] == "barn" else "coop"
if "--batch" in sys.argv:
    i = sys.argv.index("--batch")
    del sys.argv[i:i + 2]
KINDS = ["cow", "goat", "sheep", "pig"] if BATCH == "barn" else ["chicken", "duck", "rabbit"]
CELL = 32 if BATCH == "barn" else 16
EXTRA = ["sheep-shorn"] if BATCH == "barn" else []
OUT = os.path.join(HERE, "..", "build", "review")
REF = os.path.join(ROOT, "docs", "reference", "stardew", "screenshots", "animals")
COATS = json.load(open(os.path.join(ROOT, "src", "content", "animal-coats.json")))
MIX = [-0.72, -0.45, -0.22, 0.0, 0.22, 0.42]
SH_RGB, SH_ALPHA = (10, 56, 64), 0.52  # the game's grass ground shadow (src/core/shadow.ts)


def hexrgb(h):
    n = int(h[1:], 16)
    return (n >> 16 & 255, n >> 8 & 255, n & 255)


def tone(rgb, f):
    to = (255, 250, 235) if f > 0 else (26, 16, 32)
    return tuple(round(v + (t - v) * abs(f)) for v, t in zip(rgb, to))


def sheet_rgba(idx, hexcol):
    rgba = px.to_rgba(idx)
    base = hexrgb(hexcol)
    for s in range(6):
        rgba[idx == px.INDEX_OF[("wool", s)], :3] = tone(base, MIX[s])
    return rgba


def bg(w, h):
    return np.full((h, w, 4), (*px.PAL[px.INDEX_OF[("turf", 3)]], 255), np.uint8)


def over(dst, src, x, y):
    h, w = src.shape[:2]
    m = src[:, :, 3] > 0
    dst[y:y + h, x:x + w][m] = src[m]


def zoom(a, z):
    return np.array(Image.fromarray(np.ascontiguousarray(a)).resize((a.shape[1] * z, a.shape[0] * z), Image.NEAREST))


def flat(a):
    """Composite a sprite sheet over the review ground colour."""
    out = bg(a.shape[1], a.shape[0])
    over(out, a, 0, 0)
    return out


def load(name, coat):
    key = name
    idx = px.read_indexed(os.path.join(HERE, f"{name}.png"))
    return sheet_rgba(idx, COATS[key][coat])


def cell(rgba, r, c, mirror=False):
    a = rgba[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL].copy()
    return a[:, ::-1] if mirror else a


def person():
    out = np.zeros((32, 16, 4), np.uint8)
    for layer in ("hair-short-back", "body", "trousers", "boots", "shirt", "hair-short-front"):
        p = os.path.join(HERE, "..", "people", "bodies" if layer != "hair-short-back" and layer != "hair-short-front" else "bodies", f"{layer}.png")
        idx = px.read_indexed(p)[:32, :16]
        rgba = px.to_rgba(idx)
        over(out, rgba, 0, 0)
    return out


def shadow(img_w, img_h, cx, cy, rx, ry):
    """A soft oval: two bands, the middle full and the rim 0.4 (as the game's)."""
    layer = np.zeros((img_h, img_w, 4), np.uint8)
    for y in range(img_h):
        for x in range(img_w):
            d = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2
            if d <= 1:
                v = 1.0 if d < 0.55 else 0.4
                layer[y, x] = (*SH_RGB, round(255 * SH_ALPHA * v))
    return layer


def stand(canvas, sprite, x, y_bottom, rx):
    """Blend the shadow under a sprite whose feet are on row y_bottom (canvas coordinates)."""
    h, w = sprite.shape[:2]
    sh = shadow(w, 6, w / 2, 3, rx, 2.2)
    top = y_bottom - 3
    reg = canvas[top:top + 6, x:x + w]
    a = sh[:, :, 3:4] / 255.0
    reg[:, :, :3] = (reg[:, :, :3] * (1 - a) + sh[:, :, :3] * a).astype(np.uint8)
    over(canvas, sprite, x, y_bottom - h + 1)


def ref_crop(day, cx, cy, w, h):
    im = Image.open(os.path.join(REF, f"day_{day:04d}.png")).convert("RGBA")
    return np.array(im.crop((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2)))


def main():
    os.makedirs(OUT, exist_ok=True)
    W = 2000
    sections = []

    # 1. every sheet at 4x, coats side by side
    def strip(names):
        tiles = []
        for name in names:
            for coat in range(len(COATS[name])):
                tiles.append(zoom(flat(load(name, coat)), 4))
                tiles.append(bg(8, CELL * 5 * 4))
        return np.concatenate(tiles, 1)
    for names in (KINDS, [k + "-young" for k in KINDS] + EXTRA):
        s = strip(names)
        sec = bg(max(W, s.shape[1] + 16), s.shape[0] + 16)
        sec[8:8 + s.shape[0], 8:8 + s.shape[1]] = s
        sections.append(sec)

    # 2. 8x, first coat
    for names in (KINDS, [k + "-young" for k in KINDS] + EXTRA):
        tiles = []
        for name in names:
            tiles += [zoom(flat(load(name, 0)), 8), bg(16, CELL * 5 * 8)]
        s = np.concatenate(tiles, 1)
        sec = bg(max(W, s.shape[1] + 16), s.shape[0] + 16)
        sec[8:8 + s.shape[0], 8:8 + s.shape[1]] = s
        sections.append(sec)

    # 3. standing beside a person, on the ground shadow; down, right (and a mirrored left)
    Z = 4
    barn = BATCH == "barn"
    p = person()
    chick = sheet_rgba(px.read_indexed(os.path.join(HERE, "chicken.png")), COATS["chicken"][0]) if barn else None
    rw = 2 * (CELL + 1)
    rows3 = [[]]
    names3 = []
    for name in KINDS:
        names3 += [name, name + "-young"]
        if name == "sheep":
            names3.append("sheep-shorn")
    groups = ([[n for n in KINDS] + ["sheep-shorn"], [n + "-young" for n in KINDS]] if barn
              else [[n + s for n in KINDS for s in ("", "-young")]])
    for gi, group in enumerate(groups):
        row = bg(760 if barn else W // Z, 56)
        x = 4
        stand(row, p, x, 48, 5.5)
        x += 22
        if barn and gi == 0:
            stand(row, chick[16:32, 0:16], x, 48, 6.5)
            x += 20
        for full in group:
            suffix = "-young" if full.endswith("-young") else ""
            rx_ = CELL * 0.4 if not suffix else CELL * 0.3
            for coat in range(len(COATS[full])):
                rgba = load(full, coat)
                for (r, c, m) in ((0, 0, False), (1, 0, False), (1, 0, True)):
                    stand(row, cell(rgba, r, c, m), x, 48, rx_)
                    x += CELL + 1
                x += 4
            x += 4
        sections.append(zoom(row, Z))

    # 4. approved pets (cat, dog) beside the animals, same 4x, same shadow
    pets = json.load(open(os.path.join(ROOT, "src", "content", "pet-coats.json")))
    prow = bg(W // Z, 40)
    barn = BATCH == "barn"
    x = 2
    stand(prow, p, x, 36, 5.5)
    x += 20
    for kind in ("cat", "dog"):
        coat = pets[kind][0]
        coat = coat if isinstance(coat, str) else next(iter(coat.values())) if isinstance(coat, dict) else coat[0]
        rgba = sheet_rgba(px.read_indexed(os.path.join(HERE, "..", "pets", f"{kind}.png")), coat)
        for (r, c) in ((0, 0), (1, 0)):
            stand(prow, cell(rgba, r, c), x, 36, 6.5)
            x += 17
        x += 4
    for name in ([] if barn else KINDS):
        for suffix in ("", "-young"):
            rgba = load(name + suffix, 0)
            for (r, c) in ((0, 0), (1, 0)):
                stand(prow, cell(rgba, r, c), x, 36, 6.5 if not suffix else 4.8)
                x += 17
            x += 2
        x += 4
    if not barn:
        sections.append(zoom(prow, Z)[:, :W])

    # 5. Stardew comparison (study only): reference crops at their own 4x, ours at 4x beside
    if barn:
        # study only: goat and pig on the day 30 frame, a cow on day 150 (barn animals on the yard)
        refs = [("person", ref_crop(30, 958, 498, 96, 128)), ("goat", ref_crop(30, 115, 513, 128, 96)),
                ("pig", ref_crop(30, 843, 764, 128, 96)), ("cow", ref_crop(150, 911, 722, 128, 96))]
    else:
        refs = [("person", ref_crop(10, 960, 496, 96, 128)), ("chicken", ref_crop(10, 646, 760, 128, 96)),
                ("duck", ref_crop(10, 600, 680, 128, 96)), ("rabbit", ref_crop(10, 896, 612, 128, 96))]
    h = 128
    cmp_ = bg(W, h + 16 + 160)
    x = 8
    for label, img in refs:
        cmp_[8:8 + img.shape[0], x:x + img.shape[1]] = img
        x += img.shape[1] + 12
    ours = bg(W // Z, 40)
    x = 2
    stand(ours, p, x, 36, 5.5)
    x += 26
    for name in KINDS:
        for suffix in ("", "-young"):
            rgba = load(name + suffix, 0)
            stand(ours, cell(rgba, 1, 0), x, 36, CELL * (0.4 if not suffix else 0.3))
            x += CELL + 2
        x += 6
    cmp_[h + 16:h + 16 + 160, :] = zoom(ours, Z)[:160, :W]
    sections.append(cmp_)

    width = max(s.shape[1] for s in sections)
    parts = []
    for s in sections:
        if s.shape[1] < width:
            s = np.concatenate([s, bg(width - s.shape[1], s.shape[0])], 1)
        parts += [s, bg(width, 10)]
    name = sys.argv[1] if len(sys.argv) > 1 else ("a3-barn-seed.png" if BATCH == "barn" else "a2-coop-shape.png")
    Image.fromarray(np.concatenate(parts, 0)).save(os.path.join(OUT, name))
    print(f"wrote {name}")


if __name__ == "__main__":
    main()
