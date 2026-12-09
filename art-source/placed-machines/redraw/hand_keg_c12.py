"""IR15c12 (note 115): the keg as a barrel lying on a stand, seen end-on, by hand at 16 by 32.

Owner ruling 2026-12-09, after c11's standing barrel: the keg follows the approach of the
Stardew keg, a barrel lying on its side on a low stand, seen from its end and slightly above,
about as tall as the player. A new design, drawn by hand pixel by pixel, rows 1 to 31: the
upper part is the curved body from above (planks running away, three thin hoops arching with
the form, their ends lower at the sides), the lower part the round end (a lighter disc with a
thin rim curving at the corners, faint boards) with the tap at its bottom centre, and two
corner legs with a gap between them. The IR15c7 finish is kept. Same method as c7 to c11 (kept
as the record): one character per pixel in GRID, KEY maps each character to a (ramp, step) of
the home palette, '.' is index 0. Writes `art-source/placed-machines/tall/machine-keg.png` and
pastes only the keg cell into `art/placed/placed-machines-tall.png`.

    python3 art-source/placed-machines/redraw/hand_keg_c12.py [--review]

`--review` also renders `art-source/build/review/ir15c12-keg.png`: c12, c11 and c7 at 8x, then
all three beside the player (built from the sprite layers) at 8x, 3x and 1x on grass and on a
wood floor.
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
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "ir15c12-keg.png")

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
    "....OOOOOOOO....",  # 1  the barrel's back curve seen from above: 8, 12, 14, then 16 wide
    "..OO4HH44mm3OO..",  # 2  highlight cluster one on the lit top
    ".O4HHccaaaam32O.",  # 3  hoop one arching: its middle here, lit stone 3 on the left
    "O4Hccmm3mm3aa23O",  # 4  its ends a row lower; plank seams (amber 2) at cols 4, 7, 10 on mid shade
    "Occm3mm3mm3m2aaO",  # 5  and lower again at the outline
    "O4Hm3mm3mm3m223O",  # 6  highlight cluster two; 2 px form shadow and reflected light right
    "O4mm3ccaaaam223O",  # 7  hoop two
    "O44ccmm3mm3aa23O",  # 8
    "Occm3mm3mm3m2aaO",  # 9
    "O4mm3mm3mm3m223O",  # 10
    "O4mm3ccaaaam223O",  # 11 hoop three, hugging the round end below
    "O44cc222222aa23O",  # 12 the end's thin rim (amber 1) starts under the hoop's middle
    "Occ22HH444422aaO",  # 13 the rim curving out at the corners; highlight cluster three
    "Om2HHHm444m4m23O",  # 14 the round end, lighter than the body (hair 5); faint boards at 6, 10
    "O24HH4m444m4m32O",  # 15 the rim at the widest, cols 1 and 14
    "O24H44m444m4m32O",  # 16
    "O24444m444mmm32O",  # 17 shade growing to the lower right
    "O24444m444mm332O",  # 18
    "O24444m444mm332O",  # 19
    "O24444cccamm332O",  # 20 the tap's light iron fitting at the bottom centre
    "O24444mca3mm332O",  # 21 its neck, shadow to the right
    "O2m444mkk3m3332O",  # 22 the dark spout, two wide
    "Om2m44mk3m33322O",  # 23 the rim turning in; the spout one wide, pointing down
    "O4m22mmk33322m3O",  # 24 the stand's tops at the corners, lit outer faces
    "O4m2222k22222m3O",  # 25 the bottom of the rim
    "O4m2OOOkOOOO2m3O",  # 26 the barrel's underside between the legs; the spout tip below it
    "O4m2O......O2m3O",  # 27 two corner legs, inner faces darker, a gap between
    "O4m2O......O2m3O",  # 28
    "O4m2O......O2m3O",  # 29
    "O4m2O......O2m3O",  # 30
    "OOOOO......OOOOO",  # 31 feet on the ground row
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


C8 = "HEAD"  # HEAD holds IR15c11 when c12 is drawn
C7 = "7d68ff77~1"  # the commit before IR15c8
PEOPLE = os.path.join(dt.ROOT, "art", "people", "human-m")
LAYERS = ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots", "hair-short-front"]


def old_keg(ref=C8):
    rel = os.path.relpath(PNG, dt.ROOT)
    data = subprocess.run(["git", "show", f"{ref}:{rel}"], cwd=dt.ROOT, capture_output=True,
                          check=True).stdout
    return np.array(Image.open(io.BytesIO(data)))


def player():
    """Frame 0 (16 by 36) of the human-m layers, composed in draw order."""
    out = Image.new("RGBA", (16, 36))
    for name in LAYERS:
        im = Image.open(os.path.join(PEOPLE, f"people-human-m-{name}.png")).convert("RGBA")
        out.alpha_composite(im.crop((0, 0, 16, 36)))
    return out


def scene(kegs, pal, k, bg):
    """The first keg, the player, then the older kegs at scale k, all feet on one ground row."""
    pl = player().resize((16 * k, 36 * k), Image.NEAREST)
    gap = 4 * k
    n = len(kegs) + 1
    out = Image.new("RGBA", (16 * k * n + gap * (n + 1), 40 * k), bg)
    ground = out.height - 2 * k
    x = gap
    for i, im in enumerate([big(kegs[0], k, pal), pl] + [big(o, k, pal) for o in kegs[1:]]):
        out.alpha_composite(im, (x, ground - im.height))
        x += 16 * k + gap
    return out


def bbox_bands(a):
    ys, xs = np.nonzero(a)
    lines = [f"bbox rows {ys.min()}-{ys.max()} h={ys.max() - ys.min() + 1} "
             f"w={xs.max() - xs.min() + 1}"]
    widths = [(y, int(np.count_nonzero(a[y]))) for y in range(ys.min(), ys.max() + 1)]
    bands, start = [], widths[0]
    for y, wd in widths[1:] + [(None, None)]:
        if wd != start[1]:
            bands.append(f"{start[0]}-{(y or ys.max() + 1) - 1}:{start[1]}")
            start = (y, wd)
    return lines[0] + " | filled px per row band " + " ".join(bands)


def review(a):
    pal = px.variant_palette("home")
    kegs = [a, old_keg(C8), old_keg(C7)]
    grass, floor = (120, 140, 70, 255), (110, 80, 55, 255)
    pad = 16
    rows = [[big(k, 8, pal) for k in kegs] + [scene(kegs, pal, 8, grass)],
            [scene(kegs, pal, 3, grass), scene(kegs, pal, 3, floor),
             scene(kegs, pal, 1, grass), scene(kegs, pal, 1, floor)]]
    w = max(sum(p.width + pad for p in r) + pad for r in rows)
    h = sum(max(p.height for p in r) + pad for r in rows) + pad
    out = Image.new("RGBA", (w, h), (60, 60, 60, 255))
    y = pad
    for r in rows:
        x = pad
        for p in r:
            out.alpha_composite(p, (x, y))
            x += p.width + pad
        y += max(p.height for p in r) + pad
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
        print(bbox_bands(a))


if __name__ == "__main__":
    main()
