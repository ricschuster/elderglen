"""IR15c5 (note 115): a palette pass on the IR15c4 keg, drawn by hand at 16 by 32.

Same method as IR15c1 to IR15c4 (hand_keg_c1.py to hand_keg_c4.py, kept as the record): one
character per pixel in GRID, KEY maps each character to a (ramp, step) of the home palette,
'.' is index 0. Writes `art-source/placed-machines/tall/machine-keg.png` and pastes only the
keg cell into `art/placed/placed-machines-tall.png` (the other 16 cells untouched).

The c4 structure kept (a barrel lying in a cradle, the flat end inset in the body, an iron tap),
with neutral grey iron (one hoop over the top, the middle hoop gone), honey wood on `hair` 5
with two small `amber` 4 highlights, a rounder dome, curved legs with darker inner faces, and a
tap with a light handle and a light left edge so it reads as metal at 1x.

    python3 art-source/placed-machines/redraw/hand_keg_c5.py [--review]

`--review` also renders `art-source/build/review/ir15c5-keg.png` (c5, c4 and c3 at 8x, then the
usual rows: 3x beside the old, 1x on grass and on a shed floor, 3x beside the player).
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
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "ir15c5-keg.png")
FARM = os.path.join(dt.ROOT, "art-source", "build", "review", "ir15b1-farm.png")

# Honey wood: base `hair` 5, `amber` 3 to 1 for the shade, `amber` 4 for the two highlights;
# neutral grey iron on `stone`; the outline timber 0, the darkest value.
KEY = {
    "O": ("timber", 0),  # outline, the deepest warm brown
    "2": ("amber", 1),   # form shadow, inner leg faces
    "3": ("amber", 2),   # shade, reflected light
    "m": ("amber", 3),   # mid shade
    "4": ("hair", 5),    # base honey
    "H": ("amber", 4),   # the highlight clusters
    "k": ("stone", 1),   # iron, the tap's shade and tip
    "a": ("stone", 2),   # iron, the hoop line
    "c": ("stone", 3),   # iron, the light row, the tap handle
}

GRID = [
    "................",  # 0
    "................",  # 1
    "................",  # 2
    "................",  # 3
    "....OOOOOOOO....",  # 4  the dome: 8, then 12, then full
    "..OO44444m33OO..",  # 5
    ".O4cccccccccc3O.",  # 6  the hoop: light row in the middle
    "O4caaaaaaaaaac2O",  # 7  hoop line; its ends a row lower at the sides
    "O4a44m444mm22a3O",  # 8  form shadow cols 12-13, reflected light col 14; a stave seam col 6
    "O44HHm444mmm223O",  # 9  a highlight cluster
    "O444Hm444mmm223O",  # 10
    "O4444m444mmm223O",  # 11
    "O44444444mmm223O",  # 12
    "O4mmmmmmm333223O",  # 13 the side a step darker above the end
    "O4mm22222222322O",  # 14 the end's top edge in wood shadow
    "O4mammmmmmmma22O",  # 15 chime shadow; the end's iron rim at the sides
    "O4aHH4444444ma2O",  # 16 the flat end, a highlight top left
    "O4aH4444444mma2O",  # 17
    "O4a4444cc44mma2O",  # 18 tap handle, light grey
    "O4a4444ca34mma2O",  # 19 tap top, its shadow right
    "O4a444cck34mma2O",  # 20 tap body, light left column
    "O4a444ack34mma2O",  # 21
    "O44a444ck344a22O",  # 22 the spout
    ".Ommaaakkaaa22O.",  # 23 the spout breaks the end's bottom edge
    ".O44444kk4444mO.",  # 24 the cradle: lighter top plane, the spout tip
    ".Omm3333333322O.",  # 25 its darker front
    ".O4m2OOOOOO2m3O.",  # 26 two legs, inner faces darker
    "O44m2O....O2m33O",  # 27 widening, open between them
    "O44m2O....O2m33O",  # 28
    "O4m2O......O2m3O",  # 29 flaring to the feet
    "O4m2O......O2m3O",  # 30
    "OOOOO......OOOOO",  # 31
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


C2 = "216b5952"  # the IR15c3 art commit; HEAD holds IR15c4 when c5 is drawn


def old_keg(ref="HEAD"):
    rel = os.path.relpath(PNG, dt.ROOT)
    data = subprocess.run(["git", "show", f"{ref}:{rel}"], cwd=dt.ROOT, capture_output=True,
                          check=True).stdout
    tmp = io.BytesIO(data)
    return np.array(Image.open(tmp))


def review(a):
    pal = px.variant_palette("home")
    old = old_keg()
    grass, floor = (120, 140, 70, 255), (110, 80, 55, 255)
    pad = 16
    farm = Image.open(FARM).convert("RGBA").crop((60, 20, 180, 230))
    parts = [(big(a, 8, pal), grass), (big(old, 8, pal), grass),
             (big(old_keg(C2), 8, pal), grass), (big(a, 3, pal), grass),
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
