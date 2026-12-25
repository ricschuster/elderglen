#!/usr/bin/env python3
"""Review sheet of the shrine (note 83): every state at 4x, summer and winter, beside approved
stonework, a human and a Brimmer, with the game's ground shadow under what stands. Writes
art-source/build/review/pc-G27-shrine-sheet.png (not committed)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mock_buildings as mb  # noqa: E402
from mock_buildings import px  # noqa: E402
from mock_other_buildings import figure  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

OBJ = os.path.join(mb.ROOT, "art-source", "objects")
W, Z = 330, 4


def load(n, pal):
    return Image.fromarray(px.to_rgba(px.read_indexed(os.path.join(OBJ, n + ".png")), pal), "RGBA")


def stand_on(c, img, x, foot, shadow=0):
    """Bottom centre at (x, foot); a flat oval of the prop shadow's size under it."""
    if shadow:
        lay = Image.new("RGBA", c.size)
        ImageDraw.Draw(lay).ellipse((x - shadow // 2 - 1, foot - 2, x + shadow // 2 + 1, foot + 2), fill=(20, 30, 50, 90))
        c.alpha_composite(lay)
    c.alpha_composite(img, (x - img.width // 2, foot - img.height))


def shrine(c, x, y, pal, stone, lit, tail):
    """The whole place as the farm has it: (x, y) is the stone's foot."""
    c.alpha_composite(load("shrine-ring" + tail, pal), (x - 45, y - 29))
    for i, (dx, dy) in enumerate(((-32, -16), (32, -16), (-32, 16), (32, 16))):
        if i == 2:
            stand_on(c, load(f"shrine-{stone}{tail}", pal), x, y, 24)
        on = i < lit
        stand_on(c, load(f"shrine-stand-{i + 1}{'-lit' if on else ''}{tail}", pal), x + dx, y + dy, 13)
        if on:
            top = (3, 5, 4, 7)[i]
            f = load(f"shrine-flame-{i}", px.variant_palette("home"))
            c.alpha_composite(f, (x + dx - 8 + (7, 8, 7, 8)[i] - 4, y + dy - 26 + top + 1 - f.height))


def main():
    home, snow = px.variant_palette("home"), px.variant_palette("home-winter")
    human, brimmer = figure("human-m", "hair-short"), figure("halfling-f", "hair-bob")
    c = Image.new("RGBA", (W, 330), (104, 152, 72, 255))
    c.paste((222, 232, 240, 255), (0, 176, W, 270))
    x = 14
    for n in ("stone-note", "stone", "stone-open", "stone-ore"):
        stand_on(c, load("shrine-" + n, home), x + 4, 48, 24)
        x += 32
    for i in range(1, 5):
        stand_on(c, load(f"shrine-stand-{i}", home), x, 48, 13)
        x += 18
    for i in range(4):
        stand_on(c, load(f"shrine-stand-{i + 1}-lit", home), x, 48, 13)
        stand_on(c, load(f"shrine-flame-{i}", home), x + (7, 8, 7, 8)[i] - 8, 48 - 26 + (3, 5, 4, 7)[i] + 1)
        x += 18
    shrine(c, 50, 120, home, "stone-note", 0, "")
    shrine(c, 160, 120, home, "stone", 2, "")
    shrine(c, 270, 120, home, "stone-ore", 4, "")
    stand_on(c, human, 104, 128, 10)
    stand_on(c, brimmer, 215, 128, 10)
    shrine(c, 50, 226, snow, "stone-note", 0, "-winter")
    shrine(c, 160, 226, snow, "stone", 3, "-winter")
    shrine(c, 270, 226, snow, "stone-open", 4, "-winter")
    x = 16
    for n in ("standing-stone", "arch", "boulder-big-a", "story-carve-milestone", "drystone-wall", "shrine-stone", "shrine-stand-1"):
        im = load(n, home)
        x += im.width // 2
        stand_on(c, im, x, 324, im.width - 3)
        x += im.width // 2 + 8
    stand_on(c, human, x + 8, 324, 10)
    stand_on(c, brimmer, x + 30, 324, 10)
    out = os.path.join(mb.ROOT, "art-source", "build", "review")
    os.makedirs(out, exist_ok=True)
    c.resize((W * Z, c.height * Z), 0).save(os.path.join(out, "pc-G27-shrine-sheet.png"))


if __name__ == "__main__":
    main()
