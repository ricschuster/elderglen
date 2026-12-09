"""IR15c10 (note 115): IR15c7's barrel shape at IR15c9's height, by hand at 16 by 32.

Owner's look at c9 (2026-12-09): the 31 px size reads well, but c7 looks most like a barrel and
c9 still a bit like a cabinet. c10 stretches c7's outline over 31 rows: a domed top stepping 8,
12, 14 wide, the full 16 only across the belly (rows 11 to 20), tapering back to 14 at the top
and bottom hoops, c7's splayed legs, and the front end and tap as a lighter face with no iron
side rim. The hoop ends stay lower at the sides (owner ruling). Same method as c7 to c9 (kept as
the record): one character per pixel in GRID, KEY maps each character to a (ramp, step) of the
home palette, '.' is index 0. Writes `art-source/placed-machines/tall/machine-keg.png` and
pastes only the keg cell into `art/placed/placed-machines-tall.png`.

    python3 art-source/placed-machines/redraw/hand_keg_c10.py [--review]

`--review` also renders `art-source/build/review/ir15c10-keg.png`: c10, c9 and c7 at 8x, then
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
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "ir15c10-keg.png")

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
    "....OOOOOOOO....",  # 1  the domed top: 8, 12, then 14 wide
    "..OO4HH444m3OO..",  # 2  the lid's highlight
    ".OO4cccccccc3OO.",  # 3  the top hoop's light row on the narrow top
    ".OccaaaaaaaaccO.",  # 4  its line, the light row's ends a row lower
    ".Oaa4m4444mmakO.",  # 5  the line's ends a row lower again (hoop ends lower at the sides)
    ".O4HH4m444m223O.",  # 6  the upper highlight; stave seams (cols 6, 10)
    ".O4H44m444m223O.",  # 7
    ".O444m4444m223O.",  # 8  the seams lean out with the belly (cols 5, 10)
    ".O44cccccccc23O.",  # 9  the middle hoop's light row
    ".OcaaaaaaaaaakO.",  # 10 its line
    "Oaa44444444m2akO",  # 11 its ends a row lower; the belly, full 16 wide rows 11 to 20
    "O444m444444m223O",  # 12 base wood, the seams in mid shade
    "O44m3222222m223O",  # 13 a rounded shadow under the end's top edge, not the full width
    "O4m4HH44444mm23O",  # 14 the flat end, a lighter face; its highlight top left
    "O4mH4444444mm23O",  # 15 the side a shade step (col 2), no iron rim
    "O4m4444cc44mm23O",  # 16 tap handle, light grey
    "O4m4444ca34mm23O",  # 17 tap top, its shadow right
    "O4m444cck34mm23O",  # 18 tap body, light left column
    "O4m444ack34mm23O",  # 19
    "O4m4444ck34mm23O",  # 20 the spout
    ".Omaaaakkaaa23O.",  # 21 the end's iron bottom edge, wood at the corners; tapering in
    ".O4mmmmkmmmm23O.",  # 22 the spout tip
    ".O444m4444m223O.",  # 23 the lower body
    ".O44cccccccc23O.",  # 24 the bottom hoop's light row on the narrow base
    ".OcaaaaaaaaaakO.",  # 25 its line
    ".Oaam3333332akO.",  # 26 its ends a row lower; the darker underside
    ".O4m2OOOOOO2m3O.",  # 27 the cradle bar over two legs
    "O44m2O....O2m33O",  # 28 splayed legs: lit outer faces, darker inner faces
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


C8 = "HEAD"  # HEAD holds IR15c9 when c10 is drawn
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
