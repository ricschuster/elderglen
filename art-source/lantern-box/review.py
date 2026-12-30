"""Review pictures of the lantern box, built from its PNGs.

    python3 art-source/lantern-box/review.py [out folder]

Writes `lantern-box-sheet.png`, `lantern-box-play.png` (a mocked screen for each of the four
parts, on the prototype's backgrounds), `lantern-box-cabinet.gif` and
`lantern-box-hero-run.gif`, `lantern-box-before-after.png`, and, when the game is served at BASE_URL, `lantern-box-inn.png`
(the cabinet stood in a screenshot of the inn). The default folder is `art-source/build/review/`.
"""
import io
import math
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

from kit import HERE, ROOT, path, px

sys.path.insert(0, os.path.join(ROOT, "art-source", "placed-machines", "redraw"))
import review_shadow as rs  # noqa: E402

DARK = (50, 46, 44, 255)
INK_TEXT = (235, 225, 205, 255)
AMBER = (224, 160, 84, 255)
WOOD = (128, 98, 62, 255)
CAB_MS, RUN_MS = 180, 80
WATER_ALPHA = 115  # about 45 percent
CAB = [f"lantern-box-{i}" for i in range(6)]
RUN = [f"hero-run-{i}" for i in range(6)]
PLAY_ROWS = (
    RUN,
    ["hero-rise", "hero-fall", "hero-land", "hero-idle-0", "hero-idle-1", "hero-out"],
    ["lamp-unlit", "lamp-catch-0", "lamp-catch-1", "lamp-catch-2", "lamp-lit"],
    ["oil-flask", "moth-0", "moth-1", "moth-2", "moth-empty", "flame-icon",
     "stone-0", "stone-1", "stone-2"],
    ["tuft-0", "tuft-1", "tuft-2", "crumble-0", "crumble-1", "crumble-2",
     "board-left", "board-mid", "board-right", "water-0", "water-1", "water-2"],
    [f"flag-{d}-{i}" for d in ("right", "left") for i in range(3)],
    ["far-tree", "far-milestone", "far-stones", "far-arch"],
    ["far-pine", "far-cairn", "far-tower", "far-bridge"],
)


def pic(name):
    return Image.fromarray(px.to_rgba(px.read_indexed(path(name))), "RGBA")


def source(rel):
    idx = px.read_indexed(os.path.join(ROOT, "art-source", rel))
    return Image.fromarray(px.to_rgba(idx), "RGBA")


def big(im, z):
    return im.resize((im.width * z, im.height * z), Image.NEAREST)


def on(im, colour):
    bg = Image.new("RGBA", im.size, colour)
    bg.alpha_composite(im)
    return bg


def person(kind, hair):
    out = Image.new("RGBA", (16, 36))
    for layer in [f"{hair}-back", "body", "eyes", "trousers", "shirt", "boots", f"{hair}-front"]:
        base = os.path.join(ROOT, "art", "people", kind, f"people-{kind}-{layer}.png")
        out.alpha_composite(Image.open(base).convert("RGBA").crop((0, 0, 16, 36)))
    return out


def sheet(out):
    s = Image.new("RGBA", (1500, 2600), DARK)
    d = ImageDraw.Draw(s)
    y = 6

    def row(title, items, colour):
        nonlocal y
        d.text((12, y), title, fill=INK_TEXT)
        y += 14
        x, h = 12, 0
        for name, im in items:
            w = max(im.width * 4, len(name) * 6) + 14
            if x + w > 1490:
                x, y, h = 12, y + h + 8, 0
            d.text((x, y), name, fill=INK_TEXT)
            s.alpha_composite(on(im, colour), (x, y + 13))
            s.alpha_composite(big(on(im, colour), 4), (x, y + 17 + im.height))
            h = max(h, 17 + im.height * 5)
            x += w
        y += h + 14

    row("cabinet, 32x48, at 1x and 4x", [(n, pic(n)) for n in CAB], WOOD)
    approved = [("forge-hearth", source("furniture/dwarf/forge-hearth-0-lit.png")),
                ("forge-lamp", source("furniture/dwarf/forge-lamp-0-lit.png")),
                ("dresser", source("interiors/brimmer/dresser.png")),
                ("burrow-hearth", source("furniture/brimmer/burrow-hearth-0-lit.png")),
                ("human", person("human-m", "hair-short")),
                ("brimmer", person("halfling-m", "hair-curls-short"))]
    row("beside approved dwarf and Brimmer art", [("lantern-box", pic(CAB[0]))] + approved, WOOD)
    icons = [("lantern-box", pic("icon-lantern-box"))] + [
        (n, source(f"keepsakes/icon-{n}.png"))
        for n in ("carved-owl", "scarecrow", "weathercock", "bird-table", "snowdrop-pot")]
    row("16x16 icon (first) beside approved icons", icons, (225, 212, 180, 255))
    for names in PLAY_ROWS:
        row("shadow play", [(n, pic(n)) for n in names], AMBER)
    s.crop((0, 0, 1500, y)).save(os.path.join(out, "lantern-box-sheet.png"))


# ---------------------------------------------------------------- before and after
BEFORE = "f209c918"  # the pictures as they were before the reviewer's fixes


def old(name):
    rel = os.path.relpath(path(name), ROOT)
    data = subprocess.run(["git", "show", f"{BEFORE}:{rel}"], cwd=ROOT, check=True,
                          capture_output=True).stdout
    return Image.fromarray(px.to_rgba(np.array(Image.open(io.BytesIO(data)), np.uint8)), "RGBA")


def before_after(out):
    """Every changed piece: a row before over a row after, at 1x and 4x."""
    groups = (CAB + ["icon-lantern-box"], RUN, PLAY_ROWS[1], PLAY_ROWS[3][1:5],
              ["stone-0", "stone-1", "stone-2", "crumble-0", "crumble-1", "crumble-2",
               "board-left", "board-mid", "board-right"],
              ["far-milestone", "far-stones", "far-cairn"])
    s = Image.new("RGBA", (1300, 3000), DARK)
    d = ImageDraw.Draw(s)
    y = 6
    for names in groups:
        for label, load in (("before", old), ("after", pic)):
            d.text((8, y), label, fill=INK_TEXT)
            x, h = 60, 0
            for name in names:
                im = load(name)
                colour = WOOD if name.startswith(("lantern-box", "icon-")) else AMBER
                s.alpha_composite(on(im, colour), (x, y))
                s.alpha_composite(big(on(im, colour), 4), (x, y + im.height + 4))
                x += im.width * 4 + 10
                h = max(h, im.height * 5 + 4)
            y += h + 8
        y += 18
    s.crop((0, 0, 1300, y)).save(os.path.join(out, "lantern-box-before-after.png"))


# ---------------------------------------------------------------- the inn
def inn(out):
    """The game draws the room at 3x; the cabinet stands on tiles 21 and 22 right of the hearth."""
    with tempfile.TemporaryDirectory() as tmp:
        shot = os.path.join(tmp, "inn.png")
        subprocess.run(["node", os.path.join(HERE, "inn-shot.mjs"), shot], cwd=ROOT, check=True,
                       timeout=180, capture_output=True)
        im = Image.open(shot).convert("RGBA")
    world = Image.new("RGBA", (im.width // 3 + 1, im.height // 3 + 1))
    # the room's tile grid on the 3x screen: tile t starts at x 48t + 64, row 16's top is y 352
    def stand(sprite, left, foot, size):
        x, y = left // 3, foot // 3
        lay = Image.new("RGBA", world.size)
        rs.under(lay, x + sprite.width / 2, y, size, "dirt", 1)
        lay.alpha_composite(sprite, (x, y - sprite.height))
        im.alpha_composite(big(lay, 3).crop((0, 0, im.width, im.height)))

    stand(pic(CAB[2]), 1071, 354, rs.prop_size(30))
    stand(person("human-m", "hair-short"), 960, 468, rs.figure_size())
    stand(person("halfling-m", "hair-curls-short"), 1152, 399, rs.figure_size())
    crop = im.crop((612, 140, 1272, 520))
    s = Image.new("RGBA", (crop.width * 2 + 36, crop.height * 2 + 24), DARK)
    s.alpha_composite(big(crop, 2), (18, 12))
    s.save(os.path.join(out, "lantern-box-inn.png"))


# ---------------------------------------------------------------- the play
W, H, TILE, GROUND, HERO_X = 384, 216, 14, 160, 84


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def tri(x):
    return abs((x % 2) - 1)


# the prototype's four looks (scripts/prototypes/lamplighter/game.ts)
LOOKS = (
    ("a97a4c c99a62 f7bd5c ffe3a0", "e59d48 b86e34",
     lambda x, i: math.sin(x / (47 - i * 9)) * 13 + math.sin(x / 19 + i * 2) * 6),
    ("96685a bd8b70 ee9f62 ffd2a0", "d98a58 b0653f",
     lambda x, i: round((math.sin(x / (37 + i * 5)) + math.sin(x / 13 + i)) * 2.2) * 8),
    ("7d6668 a88780 dc9a6e f8d4a4", "c4877a 9c6258",
     lambda x, i: tri(x / (58 - i * 8) + i) * 42 - 20 + tri(x / 21) * 8),
    ("a07238 c79246 fbb43c fff0b4", "d98e2c 9c5a22",
     lambda x, i: math.sin(x / (61 - i * 7)) * 9 + abs(math.sin(x / (7 - i) + i)) * (6 + i * 4)),
)


def glow(im, x, y, r, colour, alpha):
    lay = Image.new("RGBA", im.size)
    ImageDraw.Draw(lay).ellipse((x - r, y - r, x + r, y + r), fill=(*colour, alpha))
    im.alpha_composite(lay)


def screen(part, warmth):
    sky, hills, shape = LOOKS[part]
    sky = [rgb(c) for c in sky.split()]
    edge, mid = (mix(sky[i], sky[i + 2], warmth) for i in (0, 1))
    im = Image.new("RGBA", (W, H), (*edge, 255))
    d = ImageDraw.Draw(im)
    for i, r in enumerate((230, 180, 130, 84)):
        d.ellipse((W * 0.6 - r, 112 - r, W * 0.6 + r, 112 + r), fill=mix(edge, mid, (i + 1) / 4))

    def far(name, x, foot, alpha):
        p = pic(name)
        p.putalpha(p.getchannel("A").point(lambda v: v * alpha // 255))
        im.alpha_composite(p, (x, foot - p.height))

    ink = tuple(px.PAL[px.INDEX_OF[("void", 0)]])
    for i, c in enumerate(hills.split()):
        colour = mix(mix(rgb(c), sky[0], 0.35), rgb(c), warmth)
        for x in range(0, W, 2):
            top = round((118 + i * 26 - shape(x + 130, i)) / 2) * 2
            d.rectangle((x, top, x + 1, H), fill=colour)
        if i == 0:
            first, second = (("far-tree", "far-milestone"), ("far-stones", "far-arch"),
                             ("far-pine", "far-cairn"), ("far-tower", "far-bridge"))[part]
            far(first, (150, 140, 160, 130)[part], (138, 140, 138, 134)[part], 90)
            far(second, (286, 262, 300, 262)[part], (142, 144, 142, 138)[part], 90)

    def put(name, x, y):
        im.alpha_composite(pic(name), (x, y))

    def ground(x0, x1, y=GROUND):
        d.rectangle((x0, y, x1 - 1, H), fill=ink)
        for k, x in enumerate(range(x0, x1 - 13, 14)):
            put(f"tuft-{(k * 2 + part) % 3}", x, y - 4)

    def river(x0, x1):
        strip = pic("water-0")
        strip.putalpha(strip.getchannel("A").point(lambda v: v * WATER_ALPHA // 255))
        for x in range(x0, x1, 14):
            im.alpha_composite(strip, (x, GROUND + 6))
        d_over = Image.new("RGBA", (x1 - x0, H - GROUND - 14), (*ink, WATER_ALPHA))
        im.alpha_composite(d_over, (x0, GROUND + 14))

    def lamp(x, y, lit):
        if lit:
            glow(im, x, y - 34, 17, (255, 240, 180), 90)
            glow(im, x, y - 34, 11, (255, 246, 205), 140)
        put("lamp-lit" if lit else "lamp-unlit", x - 12, y - 48)

    def flag(x, y, way):
        put(f"flag-{way}-1", x - (3 if way == "right" else 17), y - 48)

    def hero(name, x, y):
        glow(im, x + 12, y - 15, 9, (255, 236, 150), 120)
        put(name, x - 9, y - 24)

    def moth(n, x, y):
        glow(im, x, y, 9, (255, 255, 225), 110)
        put(f"moth-{n}", x - 8, y - 7)

    if part == 0:  # the low road: gaps and steps
        ground(0, 154)
        ground(196, 294, GROUND - 14)
        ground(330, W)
        lamp(36, GROUND, True)
        hero("hero-run-0", HERO_X, GROUND)
        put("oil-flask", 170, 108)
        moth(0, 312, 92)
        lamp(360, GROUND, False)
    elif part == 1:  # the old stones: stones and cracked ground
        ground(0, 140)
        for i, n in enumerate((0, 0, 1, 2)):
            put(f"crumble-{n}", 140 + i * 14, GROUND)
        ground(196, W)
        put("stone-0", 222, GROUND - 10)
        put("stone-1", 292, GROUND - 10)
        put("stone-2", 306, GROUND - 10)
        hero("hero-rise", 196, 118)
        put("oil-flask", 252, 116)
        moth(1, 160, 88)
        lamp(356, GROUND, False)
    elif part == 2:  # the windy ridge: moving boards and wind
        ground(0, 112)
        river(112, 224)
        for i, n in enumerate(("left", "mid", "mid", "right")):
            put(f"board-{n}", 138 + i * 14, GROUND)
        ground(224, W)
        flag(62, GROUND, "right")
        flag(340, GROUND, "left")
        for x, y in ((100, 60), (190, 92), (150, 124), (262, 52)):
            d.line((x, y, x + 14, y), fill=(255, 250, 225, 210))
        hero("hero-fall", 150, 142)
        put("oil-flask", 200, 108)
        moth(2, 250, 96)
        lamp(366, GROUND, False)
    else:  # the high road: all of it
        ground(0, 126)
        for i, n in enumerate((0, 1)):
            put(f"crumble-{n}", 126 + i * 14, GROUND)
        river(126, 238)
        for i, n in enumerate(("left", "mid", "right")):
            put(f"board-{n}", 174 + i * 14, GROUND)
        ground(238, W, GROUND - 28)
        flag(54, GROUND, "right")
        put("stone-1", 286, GROUND - 38)
        hero("hero-run-2", HERO_X, GROUND)
        put("oil-flask", 190, 92)
        moth(0, 222, 70)
        lamp(350, GROUND - 28, True)

    lit = (2, 5, 8, 11)[part]
    for i in range(12):
        x = 6 + i * 9 + (i // 3) * 4
        d.rectangle((x, 6, x + 6, 15), fill=ink)
        d.rectangle((x + 2, 8, x + 4, 13), fill=(255, 251, 224) if i < lit else (138, 90, 54))
    paper = (246, 227, 174)
    d.rectangle((5, 19, 39, 34), fill=paper)
    put("flame-icon", 8, 21)
    d.text((20, 22), "x3", fill=ink)
    d.rectangle((43, 19, 90, 34), fill=paper)
    put("oil-flask", 46, 21)
    d.text((60, 22), "4/10", fill=ink)
    d.rectangle((94, 19, 148, 34), fill=paper)
    for i in range(3):
        put("moth-1" if i == 0 else "moth-empty", 96 + i * 17, 19)
    return im


def play(out):
    names = ("1 the low road", "2 the old stones", "3 the windy ridge", "4 the high road")
    s = Image.new("RGBA", (W * 6 + 36, (H * 3 + 22) * 2 + 12), DARK)
    d = ImageDraw.Draw(s)
    for i in range(4):
        x, y = 12 + (i % 2) * (W * 3 + 12), 6 + (i // 2) * (H * 3 + 22)
        d.text((x, y), names[i], fill=INK_TEXT)
        s.alpha_composite(big(screen(i, (0.2, 0.45, 0.7, 0.95)[i]), 3), (x, y + 14))
    s.save(os.path.join(out, "lantern-box-play.png"))


def gifs(out):
    for file, names, ms, colour in (("cabinet", CAB, CAB_MS, WOOD), ("hero-run", RUN, RUN_MS, AMBER)):
        frames = [big(on(pic(n), colour), 8).convert("RGB") for n in names]
        frames[0].save(os.path.join(out, f"lantern-box-{file}.gif"), save_all=True,
                       append_images=frames[1:], duration=ms, loop=0, disposal=1)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "art-source", "build", "review")
    os.makedirs(out, exist_ok=True)
    sheet(out)
    play(out)
    gifs(out)
    before_after(out)
    if os.environ.get("BASE_URL"):
        inn(out)


if __name__ == "__main__":
    main()
