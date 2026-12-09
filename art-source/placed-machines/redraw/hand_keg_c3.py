"""IR15c3 (note 115): a refining pass on the IR15c2 keg, drawn by hand at 16 by 32.

Same method as IR15c1 and IR15c2 (hand_keg_c1.py, hand_keg_c2.py, kept as the record): one
character per pixel in GRID,
KEY maps each character to a (ramp, step) of the home palette, '.' is index 0. Writes
`art-source/placed-machines/tall/machine-keg.png` and pastes only the keg cell into
`art/placed/placed-machines-tall.png` (the other 16 cells untouched).

The IR15c2 keg refined: a continuous iron hoop round the end disc (dark, with a lit row on its
top left arc), the disc face one step lighter than the side in one smooth gradient (no plank
ring), a small clean iron spout with one bright drip, the side wood just above the disc a step
darker, a rounder dome, and a stand with lit left and dark right leg edges and a cross board.

    python3 art-source/placed-machines/redraw/hand_keg_c3.py [--review]

`--review` also renders `art-source/build/review/ir15c3-keg.png` (the new keg at 8x and 3x beside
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
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "ir15c3-keg.png")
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
    "d": ("gold", 4),    # the drip
}

GRID = [
    "................",  # 0
    "................",  # 1
    ".....OOOOOO.....",  # 2  the far end of the top curve, a rounder dome
    "...OO567765OO...",  # 3
    "..O4ccccccbb3O..",  # 4  back hoop, arching: lit row in the middle
    ".OccaabaaaaabbO.",  # 5  its ends step down the dome
    "Ocaa56666554aabO",  # 6
    "Oa56W776655443aO",  # 7  the shine
    "O456ccccccbb433O",  # 8  front hoop
    "OcccaabaaaaabbbO",  # 9
    "Oaaa56666554aaaO",  # 10
    "O34566555443322O",  # 11 side wood a step darker above the end
    "O3455aaaaaa4322O",  # 12 the end disc: iron hoop all round
    "O34aaccccbbaa22O",  # 13 lit row on the hoop's top left arc
    "O3acc67766665a2O",  # 14 the face, a step lighter, a soft round light top left
    "Oac67777666665aO",  # 15
    "Oac77777766665aO",  # 16
    "Oac77777666665aO",  # 17
    "Oac67776666655aO",  # 18
    "Oa766666666554aO",  # 19
    "Oa66666cb66554aO",  # 20 the spout, lit on top
    "Oa66666ba56554aO",  # 21
    "Oa66666OO55554aO",  # 22 its dark tip
    ".Oa5666d65554aO.",  # 23 one bright drip
    "..Oaa555554aaO..",  # 24
    "...OOaaaaaaOO...",  # 25 the hoop's bottom on the stand
    "..O4555544433O..",  # 26 the stand's plank
    "..O52OOOOOO52O..",  # 27 legs: lit left edge, dark right edge
    "..O52O....O52O..",  # 28
    "..O52OOOOOO52O..",  # 29 the cross board between the legs
    "..O5244443352O..",  # 30
    "..OOOOOOOOOOOO..",  # 31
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
