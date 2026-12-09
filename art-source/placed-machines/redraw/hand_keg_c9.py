"""IR15c9 (note 115): the keg at player height, fixed to read as a barrel, by hand at 16 by 32.

A fix pass on IR15c8 (hand_keg_c8.py, kept as the record) from an independent review: the same
31 px height, but the bulge is back (rows 4 and 24 to 25 tucked in a pixel, full 16 wide from
row 5 to row 23), the front end loses its iron side rim and square corners (a lighter face, not
a cabinet door), the dark band over the end is lighter, the highlights are three clusters, the
2 px shadow and 1 px reflected light run down the whole right side, the lid is two rows of wood
with the top hoop below it, and the legs stay within cols 1 to 14. Same method: one character
per pixel in GRID, KEY maps each character to a (ramp, step) of the home palette, '.' is
index 0. Writes `art-source/placed-machines/tall/machine-keg.png` and pastes only the keg cell
into `art/placed/placed-machines-tall.png`.

    python3 art-source/placed-machines/redraw/hand_keg_c9.py [--review]

`--review` also renders `art-source/build/review/ir15c9-keg.png`: c9, c8 and c7 at 8x, then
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
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "ir15c9-keg.png")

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
    "..OOOOOOOOOOOO..",  # 1  the flat lid: 12, then 14 wide
    ".O4HH444444m33O.",  # 2  the lid's top plane, lit top left
    ".O44444444mm33O.",  # 3  the lid's second row of wood
    ".O4cccccccccc3O.",  # 4  the top hoop's light row, tucked in a pixel (the bulge)
    "OccaaaaaaaaaaakO",  # 5  its line, its ends a row lower; full 16 wide from here
    "Oaa4Hm4444mm2akO",  # 6  the line's ends a row lower again
    "O4HH4m4444mm223O",  # 7  the upper highlight; stave seams (cols 5, 10)
    "O4H4m444444m223O",  # 8  the seams lean out (cols 4, 11)
    "O44ccccccccc223O",  # 9  the middle hoop's light row
    "O4caaaaaaaaaaakO",  # 10 its line, across the full width
    "Oaa44444444mmakO",  # 11 its ends a row lower at the sides
    "O444m444444m223O",  # 12 base wood, the seams only in mid shade
    "O4mmmmmmmmmm223O",  # 13 the side a step darker above the end
    "O4m222222222223O",  # 14 one shadow row under the end's top edge; wood at the corners
    "O4mHH4444444m23O",  # 15 the flat end, a step lighter; its highlight top left
    "O4mH4444444mm23O",  # 16 the side rim now a shade step (col 2 'm'), not iron
    "O4m44444444mm23O",  # 17 the right side: 2 shadow (col 13), 3 reflected light (col 14)
    "O4m4444cc44mm23O",  # 18 tap handle, light grey
    "O4m4444ca34mm23O",  # 19 tap top, its shadow right
    "O4m444cck34mm23O",  # 20 tap body, light left column
    "O4m444ack34mm23O",  # 21
    "O4m4444ck34mm23O",  # 22 the spout
    "O4maaaakkaaaa23O",  # 23 the end's iron bottom edge, wood at the corners
    ".O4mmmmkmmmm23O.",  # 24 the body under the end, the spout tip; tucked in a pixel
    ".O4cccccccccc3O.",  # 25 the bottom hoop's light row
    ".OcaaaaaaaaaakO.",  # 26 its line
    ".Oaam3333332akO.",  # 27 its ends a row lower
    ".O4m2OOOOOO2m3O.",  # 28 the cradle bar over two stubby legs
    ".O4m2O....O2m3O.",  # 29 legs within cols 1 to 14: lit outer, darker inner faces
    ".O4m2O....O2m3O.",  # 30
    ".OOOOO....OOOOO.",  # 31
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


C8 = "HEAD"  # HEAD holds IR15c8 when c9 is drawn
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
