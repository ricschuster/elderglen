"""IR15c4 (note 115): the keg after an independent review, drawn by hand at 16 by 32.

Same method as IR15c1 to IR15c3 (hand_keg_c1.py to hand_keg_c3.py, kept as the record): one
character per pixel in GRID, KEY maps each character to a (ramp, step) of the home palette,
'.' is index 0. Writes `art-source/placed-machines/tall/machine-keg.png` and pastes only the
keg cell into `art/placed/placed-machines-tall.png` (the other 16 cells untouched).

A honey barrel lying down: a calm flat end set inside the bulging body (the side staves show
beside it), a dark chime shadow at the top of the end, two cool iron hoops arching over, a
small iron tap jutting down through the end's bottom edge, a cradle with two open legs, and a
closed outline in the darkest warm brown. Wood is the `amber` ramp only (saturation falls as
value rises), a 2 px form shadow and a 1 px reflected light on the right.

    python3 art-source/placed-machines/redraw/hand_keg_c4.py [--review]

`--review` also renders `art-source/build/review/ir15c4-keg.png` (c4, c3 and c2 at 8x, then the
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
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "ir15c4-keg.png")
FARM = os.path.join(dt.ROOT, "art-source", "build", "review", "ir15b1-farm.png")

# Wood on the amber ramp only, four steps (saturation falling as value rises); iron on the
# cool shoal ramp, a dark line under one lighter row; the outline timber 0, the darkest value.
KEY = {
    "O": ("timber", 0),  # outline, the deepest warm brown
    "2": ("amber", 1),   # form shadow, shaded leg sides
    "3": ("amber", 2),   # shade, the chime shadow, reflected light
    "4": ("amber", 3),   # base honey
    "5": ("amber", 4),   # the light
    "k": ("shoal", 0),   # iron, darkest (the tap's shade and tip)
    "a": ("shoal", 1),   # iron, the hoop line
    "c": ("shoal", 3),   # iron, the hoop's one light row
}

GRID = [
    "................",  # 0
    "................",  # 1
    "................",  # 2
    "................",  # 3
    ".....OOOOOO.....",  # 4   the dome, stepped 1-2-3 at the corners
    "...OO555544OO...",  # 5
    "..O5cccccccc3O..",  # 6   back hoop: light row in the middle
    ".OccaaaaaaaaccO.",  # 7   hoop line; its ends a row lower at the sides
    "Ocaa55554443aacO",  # 8
    "Oa455554444322aO",  # 9   form shadow cols 12-13, reflected light col 14
    "O455cccccccc223O",  # 10  front hoop
    "O4ccaaaaaaaacc3O",  # 11
    "Ocaa55544443aacO",  # 12
    "Oa444444333322aO",  # 13
    "O444aaaaaaaa322O",  # 14 the end, inset: iron chime, side staves beside it
    "O44a33333333a22O",  # 15 chime shadow
    "O4a5554444444a2O",  # 16 the flat end, light from the top left
    "O4a5544444444a2O",  # 17
    "O4a5444444444a2O",  # 18
    "O4a4444ca4444a2O",  # 19 tap: handle stub
    "O4a444cak3444a2O",  # 20 tap body, its shadow right
    "O4a444aak3444a2O",  # 21
    "O44a555ak355a22O",  # 22 lighter bottom rim; the spout
    ".O33aaakkaaa22O.",  # 23 the spout breaks the end's bottom edge
    ".O55555kk55554O.",  # 24 the cradle: lighter top plane, the spout tip
    ".O433333333322O.",  # 25 its darker front
    ".O432OOOOOO432O.",  # 26 two legs, lit left, shaded right
    ".O432O....O432O.",  # 27 open between them
    ".O432O....O432O.",  # 28
    "O432O......O432O",  # 29 curving out to the feet
    "O432O......O432O",  # 30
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


C2 = "0c10d384"  # the IR15c2 art commit; HEAD holds IR15c3 when c4 is drawn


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
