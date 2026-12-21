#!/usr/bin/env python3
"""Render the review image and walk GIFs for the Upper Galleries creature sheets (note 141, C1).

Usage: review.py [c1|c2|c3|c4|name.png] [out.png] (default c1: c1-upper-seed.png; c2: c2-cold-seed.png; c3: c3-ember-seed.png and c2-<name>.gif,
written to art-source/build/review/; a second argument names the image, e.g. c2 c2-cold-shape.png).
Sections: every sheet at 8x; all five at 4x on a mine floor patch beside a person with the game's
ground shadow; the approved chicken and rock-stone.png at 4x (line weight, density); a row of
cropped Stardew references (study only, git-ignored, read at run time, never copied into the art).
Also c1-<name>.gif at 4x, one per creature, cycling each facing.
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

OUT = os.path.join(HERE, "..", "build", "review")
WIKI = os.path.join(ROOT, "docs", "reference", "stardew", "Monsters - Stardew Valley Wiki_files")
SH_RGB, SH_ALPHA = (10, 56, 64), 0.52
WALK = ["pebbleback", "rock-crab", "mossbeetle"]
LOOP = ["dustmoth", "gloop"]
ALL = WALK + LOOP
PREFIX = "c1"
FLOOR = [px.PAL[px.INDEX_OF[("stone", 1)]], px.PAL[px.INDEX_OF[("stone", 1)]], px.PAL[px.INDEX_OF[("soil", 0)]]]
rng = np.random.default_rng(3)


TALL = {"old-digger": 32}  # cells taller than 16 (ruling 2)
EMBER_FLOOR = ((66, 34, 28), (46, 22, 19), (88, 50, 38))  # warm dark red brown: base, dark speck, light speck


TONE = None  # c4: floor tone override (base, dark speck, light speck)


def bg(w, h):
    a = np.zeros((h, w, 4), np.uint8)
    if TONE:
        base, dk, lt = TONE
    else:
        base, dk, lt = EMBER_FLOOR if PREFIX == "c3" else (px.PAL[px.INDEX_OF[("stone", s)]] for s in (1, 0, 2))
    a[:, :] = (*base, 255)
    noise = rng.random((h, w))
    a[noise < 0.03, :3] = dk
    a[noise > 0.97, :3] = lt
    return a


def over(dst, src, x, y):
    h, w = src.shape[:2]
    m = src[:, :, 3] > 0
    dst[y:y + h, x:x + w][m] = src[m]


def zoom(a, z):
    return np.array(Image.fromarray(np.ascontiguousarray(a)).resize((a.shape[1] * z, a.shape[0] * z), Image.NEAREST))


def sheet(name):
    return px.to_rgba(px.read_indexed(os.path.join(HERE, f"{name}.png")))


def cell(rgba, r, c, mirror=False, h=16):
    a = rgba[r * h:(r + 1) * h, c * 16:(c + 1) * 16].copy()
    return a[:, ::-1] if mirror else a


def person():
    out = np.zeros((32, 16, 4), np.uint8)
    for layer in ("hair-short-back", "body", "trousers", "boots", "shirt", "hair-short-front"):
        p = os.path.join(HERE, "..", "people", "bodies", f"{layer}.png")
        over(out, px.to_rgba(px.read_indexed(p)[:32, :16]), 0, 0)
    return out


def stand(canvas, sprite, x, y_bottom, rx):
    h, w = sprite.shape[:2]
    for yy in range(6):
        for xx in range(w):
            d = ((xx + 0.5 - w / 2) / rx) ** 2 + ((yy + 0.5 - 3) / 2.2) ** 2
            if d <= 1:
                a = SH_ALPHA * (1.0 if d < 0.55 else 0.4)
                px_ = canvas[y_bottom - 3 + yy, x + xx]
                px_[:3] = (px_[:3] * (1 - a) + np.array(SH_RGB) * a).astype(np.uint8)
    over(canvas, sprite, x, y_bottom - h + 1)


def frames(name):
    s = sheet(name)
    h = TALL.get(name, 16)
    if name in WALK:
        return [[cell(s, 0, c, h=h) for c in range(4)], [cell(s, 1, c, h=h) for c in range(4)],
                [cell(s, 2, c, h=h) for c in range(4)], [cell(s, 2, c, True, h=h) for c in range(4)]]
    return [[cell(s, 0, c) for c in range(4)]]


def gifs():
    p = person()
    for name in ALL:
        imgs = []
        for facing in frames(name):
            for f in facing:
                cv = bg(24, 24) if PREFIX != "c3" else bg(24, 40)
                stand(cv, f, 4, 20 if PREFIX != "c3" else 36, 6.5)
                imgs.append(Image.fromarray(zoom(cv, 4)).convert("RGB"))
        imgs[0].save(os.path.join(OUT, f"{PREFIX}-{name}.gif"), save_all=True, append_images=imgs[1:], duration=170, loop=0)


def ref(fname, scale=2):
    p = os.path.join(WIKI, fname)
    if not os.path.exists(p):
        return None
    im = Image.open(p).convert("RGBA")
    return np.array(im.resize((im.width * scale // 2 if scale == 1 else im.width, im.height)) if False else im)


def label(img, labels):
    """Column labels (4x coordinates) along the top of a zoomed row."""
    im = Image.fromarray(np.ascontiguousarray(img))
    d = ImageDraw.Draw(im)
    for x, text in labels:
        cx = x * 4 + 2
        for word in text.split(" "):  # word by word: the default font drops the space
            d.text((cx, 3), word, fill=(240, 236, 220))
            cx += int(d.textlength(word)) + 5
    return np.array(im)


WOODS_FLOOR = tuple(px.PAL[px.INDEX_OF[("soil", s)]] for s in (0, 0, 2))
STONE_FLOOR = tuple(px.PAL[px.INDEX_OF[("stone", s)]] for s in (1, 0, 2))
C4_FLOOR = {"burrmouse": WOODS_FLOOR, "golden-gloop": STONE_FLOOR, "glimmer-nibbler": STONE_FLOOR,
            "ember-lantern": EMBER_FLOOR}
C4_BASE = {"golden-gloop": "gloop", "glimmer-nibbler": "frostnibbler", "ember-lantern": "lanternmoth"}
C4_WALK = ["burrmouse", "glimmer-nibbler"]
C4_ALL = ["burrmouse", "golden-gloop", "glimmer-nibbler", "ember-lantern"]


def c4():
    """c4-woods-rares-seed.png and c4-<name>.gif: sheets, each creature on its band floor beside the person,
    each rare beside its base creature, a comparison row of all approved creatures."""
    global WALK, LOOP, ALL, PREFIX, TONE
    WALK, LOOP, PREFIX = C4_WALK, ["golden-gloop", "ember-lantern"], "c4"
    ALL = C4_ALL
    os.makedirs(OUT, exist_ok=True)
    W = 1600
    secs = []
    tiles = []
    for name in ALL:
        TONE = C4_FLOOR[name]
        s = sheet(name)
        f = bg(s.shape[1], s.shape[0])
        over(f, s, 0, 0)
        tiles += [zoom(f, 8), bg(2, s.shape[0] * 8)]
    TONE = None
    th = max(t.shape[0] for t in tiles)
    secs.append(np.concatenate([np.concatenate([t, bg(t.shape[1], th - t.shape[0])], 0) if t.shape[0] < th else t
                                for t in tiles], 1))
    p = person()
    # 4x: person, then each creature (every facing, frame 0) on its own floor
    row = bg(W // 4, 44)
    x = 4
    labels = []
    TONE = WOODS_FLOOR
    row = bg(W // 4, 44)
    stand(row, p, x, 40, 5.5)
    labels.append((x, "person"))
    x += 22
    for name in ("burrmouse",):
        labels.append((x, name))
        for fr in frames(name):
            stand(row, fr[0], x, 40, 6.2)
            x += 17
    x += 6
    TONE = STONE_FLOOR
    row[:, x - 4:] = bg(W // 4 - x + 4, 44)
    for name in ("golden-gloop", "glimmer-nibbler", "ember-lantern"):
        TONE = C4_FLOOR[name]
        seg = bg(W // 4, 44)
        labels.append((x, name))
        for fr in frames(name):
            stand(seg, fr[0], x, 40, 6.2)
            x += 17
        row[:, x - 17 * len(frames(name)) - 2:x] = seg[:, x - 17 * len(frames(name)) - 2:x]
        x += 6
    secs.append(label(zoom(row, 4)[:, :W], labels))
    # each rare beside its base: base f0, then the rare's four frames (twinkle), per facing for the nibbler
    for name in ("golden-gloop", "glimmer-nibbler", "ember-lantern"):
        TONE = C4_FLOOR[name]
        row = bg(W // 4, 28)
        labels = [(4, C4_BASE[name].replace("-", " ")), (24, name)]
        base = frames(C4_BASE[name])
        rare_f = frames(name)
        stand(row, base[0][0], 4, 24, 6.2)
        x = 24
        for fr in rare_f:
            for f in fr:
                stand(row, f, x, 24, 6.2)
                x += 17
            x += 4
        for fr in base[:1]:
            for f in fr:
                stand(row, f, x + 4, 24, 6.2)
                x += 17
        secs.append(label(zoom(row, 4)[:, :W], labels))
    TONE = None
    PREFIX = "c3"
    row = bg(W // 4, 40)
    PREFIX = "c4"
    bands = ["pebbleback", "rock-crab", "mossbeetle", "dustmoth", "gloop", "frostnibbler", "icicle-hopper", "nabbler",
             "cave-bat", "blue-gloop", "cinder-pup", "old-digger", "lanternmoth", "ember-gloop"]
    names = bands + C4_ALL
    x = 4
    for n in names:
        stand(row, cell(sheet(n), 0, 0, h=TALL.get(n, 16)), x, 36, 6.2)
        x += 20
    secs.append(label(zoom(row, 4)[:, :W], [(4 + 20 * i, n) for i, n in enumerate(names)]))
    w = max(s.shape[1] for s in secs)
    parts = []
    for s in secs:
        if s.shape[1] < w:
            s = np.concatenate([s, bg(w - s.shape[1], s.shape[0])], 1)
        parts += [s, bg(w, 8)]
    name = sys.argv[2] if len(sys.argv) > 2 else "c4-woods-rares-seed.png"
    Image.fromarray(np.concatenate(parts, 0)).save(os.path.join(OUT, name))
    for n in C4_ALL:
        TONE = C4_FLOOR[n]
        imgs = []
        for facing in frames(n):
            for f in facing:
                cv = bg(24, 24)
                stand(cv, f, 4, 20, 6.5)
                imgs.append(Image.fromarray(zoom(cv, 4)).convert("RGB"))
        imgs[0].save(os.path.join(OUT, f"c4-{n}.gif"), save_all=True, append_images=imgs[1:], duration=170, loop=0)
    print(f"wrote {name} and gifs")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "c4":
        return c4()
    global WALK, LOOP, ALL, PREFIX
    arg = sys.argv[1] if len(sys.argv) > 1 else "c1"
    if arg == "c3":
        WALK, LOOP, PREFIX = ["cinder-pup", "old-digger"], ["lanternmoth", "ember-gloop"], "c3"
        ALL = WALK + LOOP
    if arg == "c2":
        WALK, LOOP, PREFIX = ["frostnibbler", "icicle-hopper", "nabbler"], ["cave-bat", "blue-gloop"], "c2"
        ALL = WALK + LOOP
    os.makedirs(OUT, exist_ok=True)
    W = 1600
    secs = []
    # 1. sheets at 8x on the floor
    tiles = []
    for name in ALL:
        s = sheet(name)
        f = bg(s.shape[1], s.shape[0])
        over(f, s, 0, 0)
        tiles += [zoom(f, 8), bg(2, s.shape[0] * 8)]
    th = max(512, max(t.shape[0] for t in tiles))
    row1 = np.concatenate([np.concatenate([t, bg(t.shape[1], th - t.shape[0])], 0) if t.shape[0] < th else t for t in tiles], 1)
    secs.append(row1)
    # 2. standing beside a person at 4x, facings: down, up, right, left (walkers), frame 0
    p = person()
    row = bg(W // 4, 44)
    x = 4
    stand(row, p, x, 40, 5.5)
    labels = [(x, "person")]
    x += 22
    for name in ALL:
        labels.append((x, name))
        for fr in frames(name):
            stand(row, fr[0], x, 40, 6.2)
            x += 17
        x += 6
    if PREFIX == "c1":
        sc = cell(sheet("rock-crab"), 3, 0)
        labels.append((x, "crab asleep"))
        stand(row, sc, x, 40, 6.2)
        x += 20
    secs.append(label(zoom(row, 4)[:, :W], labels))
    # 3. approved chicken and the rock beside the sleeping crab
    coats = json.load(open(os.path.join(ROOT, "src", "content", "animal-coats.json")))
    chick = px.read_indexed(os.path.join(ROOT, "art-source", "animals", "chicken.png"))
    crgba = px.to_rgba(chick)
    base = coats["chicken"][0].lstrip("#")
    rgb = tuple(int(base[i:i + 2], 16) for i in (0, 2, 4))
    mix = [-0.72, -0.45, -0.22, 0.0, 0.22, 0.42]
    for s in range(6):
        f = mix[s]
        tgt = (255, 250, 235) if f > 0 else (26, 16, 32)
        crgba[chick == px.INDEX_OF[("wool", s)], :3] = tuple(round(v + (t - v) * abs(f)) for v, t in zip(rgb, tgt))
    rock = px.to_rgba(px.read_indexed(os.path.join(ROOT, "art-source", "nature-rocks", "rock-stone.png")))
    RH, RB = (40, 36) if PREFIX == "c3" else (30, 26)  # row height and sprite bottom row
    row = bg(W // 4, RH)
    x = 4
    if PREFIX == "c1":
        names3 = ["chicken", "chicken up", "rock-stone", "crab asleep", "crab", "pebbleback", "mossbeetle", "gloop"]
        sprs = (cell(crgba, 0, 0), cell(crgba, 1, 0), rock, cell(sheet("rock-crab"), 3, 0), cell(sheet("rock-crab"), 0, 0),
                cell(sheet("pebbleback"), 0, 0), cell(sheet("mossbeetle"), 0, 0), cell(sheet("gloop"), 0, 0))
    else:
        names3 = ["chicken", "chicken up", "rock-stone"] + ALL
        sprs = (cell(crgba, 0, 0), cell(crgba, 1, 0), rock) + tuple(cell(sheet(n), 0, 0, h=TALL.get(n, 16)) for n in ALL)
    labels = [(4 + 20 * i, n) for i, n in enumerate(names3)]
    for spr in sprs:
        stand(row, spr, x, RB, 6.2)
        x += 20
    secs.append(label(zoom(row, 4)[:, :W], labels))
    if PREFIX in ("c2", "c3"):  # comparison row with the approved creatures of the earlier bands
        row = bg(W // 4, RH)
        x = 4
        c1 = ["pebbleback", "rock-crab", "mossbeetle", "dustmoth", "gloop"]
        if PREFIX == "c3":
            c1 += ["frostnibbler", "icicle-hopper", "nabbler", "cave-bat", "blue-gloop"]
        cmp = [cell(sheet(n), 0, 0) for n in c1] + [cell(sheet(n), 0, 0, h=TALL.get(n, 16)) for n in ALL]
        labels = [(4 + 20 * i, n) for i, n in enumerate(c1 + ALL)]
        for spr in cmp:
            stand(row, spr, x, RB, 6.2)
            x += 20
        secs.append(label(zoom(row, 4)[:, :W], labels))
    # 4. Stardew references (study only), at the wiki's own size
    names = ["Grub", "Rock_Crab", "Bug", "Cave_Fly", "Bat", "Green_Slime", "Duggy"]
    if PREFIX == "c2":
        names = ["Frost_Jelly", "Dust_Sprite", "Skeleton", "Frost_Bat"]
    if PREFIX == "c3":
        names = ["Skeleton", "Red_Sludge", "Lava_Bat", "Magma_Sprite", "Lava_Crab", "Metal_Head"]
    row = bg(W, 160)
    x = 8
    for n in names:
        p_ = os.path.join(WIKI, f"48px-{n}_EC9q.png")
        if PREFIX == "c3" and not os.path.exists(p_):
            p_ = os.path.join(WIKI, f"{n}_EC9q.png")
        if os.path.exists(p_):
            im = np.array(Image.open(p_).convert("RGBA"))
            over(row, im, x, 8)
            x += im.shape[1] + 12
    secs.append(row)
    w = max(s.shape[1] for s in secs)
    parts = []
    for s in secs:
        if s.shape[1] < w:
            s = np.concatenate([s, bg(w - s.shape[1], s.shape[0])], 1)
        parts += [s, bg(w, 8)]
    name = {"c1": "c1-upper-seed.png", "c2": "c2-cold-seed.png", "c3": "c3-ember-seed.png"}.get(arg, arg)
    if len(sys.argv) > 2:
        name = sys.argv[2]
    Image.fromarray(np.concatenate(parts, 0)).save(os.path.join(OUT, name))
    gifs()
    print(f"wrote {name} and gifs")


if __name__ == "__main__":
    main()
