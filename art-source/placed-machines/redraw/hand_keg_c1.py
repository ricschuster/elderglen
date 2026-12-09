"""IR15c1 (note 115): the keg drawn truly by hand at 16 by 32, the style key for the tall machines.

One character per pixel in GRID below; KEY maps each character to a (ramp, step) of the home
palette (`art-source/palette/elderglen-home.gpl`), '.' is index 0 (transparent). No shape kit:
every pixel is typed. The script writes `art-source/placed-machines/tall/machine-keg.png` and
pastes that one cell into `art/placed/placed-machines-tall.png` (the other 16 cells untouched).

The finish it sets (note 115, IR15c1): a fat, bulging body (12 px at the lid and foot, the full
16 at the belly), round shading in seven wood values darkening to both side edges with the light
column left of centre, stave seams and single grain pixels, one unbroken dark warm outline
(`amber` 0), iron bands of dark grey with one lit row, curved a pixel down at the middle.

    python3 art-source/placed-machines/redraw/hand_keg_c1.py [--review]

`--review` also renders `art-source/build/review/ir15c1-keg.png` (the new keg at 8x and 3x beside
the old one from git HEAD, at 1x on grass and on a shed floor, at 3x beside the player).
"""
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import draw_machines_tall as dt  # noqa: E402

px = dt.px
PNG = os.path.join(dt.OUT, "machine-keg.png")
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "ir15c1-keg.png")
FARM = os.path.join(dt.ROOT, "art-source", "build", "review", "ir15b1-farm.png")

# The wood ramp is built from the richest warm steps across two ramps (amber and wall), seven
# values from the deep seam to the near cream light; the outline is amber 0.
KEY = {
    "O": ("timber", 1),  # outline, darkest warm brown
    "1": ("soil", 2),   # deepest wood: seams on the shaded side, under the bands
    "2": ("amber", 1),
    "3": ("wall", 2),
    "4": ("amber", 2),
    "5": ("wall", 3),
    "6": ("amber", 3),
    "7": ("wall", 4),
    "8": ("amber", 4),  # the light column
    "W": ("cream", 4),  # the one shine
    "a": ("stone", 1),  # iron, dark
    "b": ("stone", 2),  # iron, mid
    "c": ("stone", 3),  # iron, the lit row
    "g": ("gold", 0),   # tap and cup, outline
    "h": ("gold", 1),
    "i": ("gold", 2),
    "j": ("gold", 3),
    "k": ("gold", 4),
}

GRID = [
    "................",  # 0
    "................",  # 1
    "................",  # 2
    "....OOOOOOOO....",  # 3  lid, far rim
    "..OO67788776OO..",  # 4  far chime, end grain lit
    ".O623351153214O.",  # 5  head in the chime's shadow, the plug hole
    ".O645518715434O.",  # 6  the wooden plug, lit top
    ".O656662265544O.",  # 7  plug's shadow on the head
    ".O888877766554O.",  # 8  near chime, lit edge
    ".ObcccccccbbbaO.",  # 9  top band, lit row
    ".OaabbbbaaaaaaO.",  # 10 top band, dark row
    ".O234564542311O.",  # 11 shade under the band
    ".O3467W5663431O.",  # 12 the shine on the light column
    "O34368856624312O",  # 13 the belly, full width
    "O24267876634212O",  # 14
    "O34267856534311O",  # 15
    "O34267856634311O",  # 16
    "ObccccccbbbbaaaO",  # 17 middle band, lit row
    "OaabbbbaaaaaaaaO",  # 18 middle band, dark row
    "O23255OkjO24311O",  # 19 tap key, outlined, its shadow right
    "O3426OkkjiO2312O",  # 20 spigot, lit left
    "O3436OjiihO2212O",  # 21 spigot, shade
    "O24267OjhO23412O",  # 22 spout
    "O342678k2663411O",  # 23 the drip
    ".O426OkhhiO221O.",  # 24 cup rim, beer inside
    ".O345OkjihO221O.",  # 25 cup
    ".O2345OOOO2211O.",  # 26 cup foot
    ".ObccccccbbbaaO.",  # 27 bottom band, lit row
    ".OaabbbbaaaaaaO.",  # 28 bottom band, dark row
    "..O2356655421O..",  # 29 foot
    "..O1234444321O..",  # 30 foot, shade
    "...OOOOOOOOOO...",  # 31
]


def build():
    a = np.zeros((dt.H, dt.W), np.uint8)
    assert len(GRID) == dt.H, len(GRID)
    for y, row in enumerate(GRID):
        assert len(row) == dt.W, (y, len(row), row)
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = dt.I(*KEY[ch])
    return a


def big(a, k, pal):
    rgba = Image.fromarray(px.to_rgba(a, pal), "RGBA")
    return rgba.resize((a.shape[1] * k, a.shape[0] * k), Image.NEAREST)


def old_keg():
    rel = os.path.relpath(PNG, dt.ROOT)
    data = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=dt.ROOT, capture_output=True,
                          check=True).stdout
    tmp = io.BytesIO(data)
    return np.array(Image.open(tmp))


def review(a):
    pal = px.variant_palette("home")
    old = old_keg()
    grass, floor = (120, 140, 70, 255), (110, 80, 55, 255)
    pad = 16
    farm = Image.open(FARM).convert("RGBA").crop((60, 20, 180, 230))
    parts = [(big(a, 8, pal), grass), (big(old, 8, pal), grass), (big(a, 3, pal), grass),
             (big(old, 3, pal), grass)]
    w = sum(p.width + pad for p, _ in parts) + farm.width + 48 + pad * 3
    h = 32 * 8 + pad * 2 + 32 + pad
    out = Image.new("RGBA", (w, h), grass)
    x = pad
    for p, _ in parts:
        out.alpha_composite(p, (x, pad))
        x += p.width + pad
    out.alpha_composite(farm, (x, pad))
    out.alpha_composite(big(a, 3, pal), (x + farm.width + pad, pad + farm.height - 96))
    # 1x on grass and on a shed floor
    y = pad * 2 + 32 * 8
    floor_box = Image.new("RGBA", (80, 32 + 8), floor)
    out.alpha_composite(big(a, 1, pal), (pad, y))
    out.alpha_composite(big(old, 1, pal), (pad + 24, y))
    out.alpha_composite(floor_box, (pad + 56, y - 4))
    out.alpha_composite(big(a, 1, pal), (pad + 64, y))
    out.alpha_composite(big(old, 1, pal), (pad + 88, y))
    os.makedirs(os.path.dirname(REVIEW), exist_ok=True)
    out.save(REVIEW)
    return out


def main():
    a = build()
    px.write_indexed(a, PNG)
    built = {"machine-keg": a}
    dt.paste(built)
    print("wrote", PNG, "and pasted the keg cell")
    if "--review" in sys.argv:
        review(a)
        print("review", REVIEW)


if __name__ == "__main__":
    main()
