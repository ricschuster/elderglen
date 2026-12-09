"""IR15c2 (note 115): the keg redrawn by hand at 16 by 32, lying on its side on a small stand.

Same method as IR15c1 (hand_keg_c1.py, kept as the record): one character per pixel in GRID,
KEY maps each character to a (ramp, step) of the home palette, '.' is index 0. Writes
`art-source/placed-machines/tall/machine-keg.png` and pastes only the keg cell into
`art/placed/placed-machines-tall.png` (the other 16 cells untouched).

The owner preferred a lighter, calmer, simpler keg: honey wood with dark only at the outline and
the deepest edge, broad soft gradients, a plain spout, and the barrel lying with its round end
to the viewer (iron hoop round the end, one plank ring inside, the spout low in it), the top
curve above with two hoops arching over, on a plank stand with two short legs.

    python3 art-source/placed-machines/redraw/hand_keg_c2.py [--review]

`--review` also renders `art-source/build/review/ir15c2-keg.png` (the new keg at 8x and 3x beside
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
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "ir15c2-keg.png")
FARM = os.path.join(dt.ROOT, "art-source", "build", "review", "ir15b1-farm.png")

# Honey wood: six light warm steps (amber and wall), dark only at the outline and the deepest
# edge; iron bands as IR15c1; the outline timber 1.
KEY = {
    "O": ("timber", 1),  # outline, darkest warm brown
    "1": ("amber", 1),   # the deepest edge (stand only)
    "2": ("amber", 2),   # shaded edge, the plank ring line
    "3": ("wall", 3),
    "4": ("amber", 3),
    "5": ("wall", 4),
    "6": ("amber", 4),
    "7": ("wall", 5),    # the light
    "W": ("cream", 4),   # the one shine
    "a": ("stone", 1),   # iron, dark
    "b": ("stone", 2),   # iron, mid
    "c": ("stone", 3),   # iron, the lit row
}

GRID = [
    "................",  # 0
    "................",  # 1
    "................",  # 2
    "....OOOOOOOO....",  # 3  the far end of the top curve
    "..OO56777765OO..",  # 4
    ".O45ccccccbb43O.",  # 5  back hoop, arching: lit row in the middle
    "OcccaabaaaaabbbO",  # 6  its ends a row lower at the sides
    "Oaaa56666554aaaO",  # 7
    "O456W7766554433O",  # 8  the shine
    "O456ccccccbb433O",  # 9  front hoop
    "OcccaabaaaaabbbO",  # 10
    "Oaaa56666554aaaO",  # 11
    "O45677666554433O",  # 12
    "O4566bccccb5433O",  # 13 the round end: iron hoop round it
    "O45bc776665ba33O",  # 14
    "O4c7766666554a3O",  # 15
    "Oc766322223544aO",  # 16 the plank ring, top
    "Oc762677665244aO",  # 17
    "Oc662676665243aO",  # 18
    "Ob652666655243aO",  # 19
    "Ob652665554243aO",  # 20
    "Ob55255cb44243aO",  # 21 the spout, low on the front
    "Ob54254ba24233aO",  # 22
    "Ob44432aa23332aO",  # 23 the plank ring, bottom
    ".Ob4444OO3333aO.",  # 24 the spout's mouth
    "..Oaa443332aaO..",  # 25
    "...OOaaaaaaOO...",  # 26 the hoop's bottom on the stand
    "..O4555544433O..",  # 27 the stand's plank
    "..O2333332221O..",  # 28
    "..O43OOOOOO32O..",  # 29 two short legs
    "..O43O....O32O..",  # 30
    "..OOOO....OOOO..",  # 31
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
