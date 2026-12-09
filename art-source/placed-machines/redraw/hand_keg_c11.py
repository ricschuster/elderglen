"""IR15c11 (note 115): the keg as a tall barrel with staves, by hand at 16 by 32.

Owner ruling 2026-12-09, after c8 to c10 read as a cabinet: a tall barrel with staves, the
approach of the Stardew keg. A new design, not an edit of c10, at the same 31 px height: one
barrel curve (12, 14, 16 across the belly, 14, 12), the lid seen from above as an ellipse, vertical
stave lines every 2 to 3 px bowing out with the form, four thin hoops with their ends lower at
the sides, a small tap low on the body with no front panel, and no legs. The IR15c7 finish is
kept. Same method as c7 to c10 (kept as the record): one character per pixel in GRID, KEY maps
each character to a (ramp, step) of the home palette, '.' is index 0. Writes
`art-source/placed-machines/tall/machine-keg.png` and pastes only the keg cell into
`art/placed/placed-machines-tall.png`.

    python3 art-source/placed-machines/redraw/hand_keg_c11.py [--review]

`--review` also renders `art-source/build/review/ir15c11-keg.png`: c11, c10 and c7 at 8x, then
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
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "ir15c11-keg.png")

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
    "....OOOOOOOO....",  # 1  the lid seen from above: an ellipse, 8 then 12 wide
    "..OmmmmmmmmmmO..",  # 2  the back of the rim, in shade
    "..Om4HH4444m2O..",  # 3  the lit lid face inside the rim; highlight cluster one
    "..O4m333333m2O..",  # 4  the near rim's inner shadow; its lit lip at the left
    ".O44aaaaaaa223O.",  # 5  the top hoop near the narrow top: one stone 2 line
    ".Ocam43443maakO.",  # 6  its ends a row lower; staves at cols 4, 6, 9 (shadow 11 to 12)
    ".OHHm43443m223O.",  # 7  highlight cluster two, the lit left band
    ".OH4m43443m223O.",  # 8
    ".O44m43443m223O.",  # 9
    "O44m4434434m223O",  # 10 the belly, 16 wide rows 10 to 21: the outer staves bow out to cols 3, 12
    "O44m4434434m223O",  # 11
    "O44maaaaaaaa223O",  # 12 the second hoop
    "Occa4434434maakO",  # 13 its ends a row lower
    "O44m4434434m223O",  # 14
    "O44m4434434m223O",  # 15
    "O44m4434434m223O",  # 16
    "O44m4434434m223O",  # 17
    "O44m4434434m223O",  # 18
    "O44maaaaaaaa223O",  # 19 the third hoop
    "Occa4434434maakO",  # 20 its ends a row lower
    "O44m4434434m223O",  # 21
    ".O44m4ccc4m223O.",  # 22 the tap low on the body: a wider handle; a plain wood bung plate behind it
    ".O44m44ca3m223O.",  # 23 tap top, its shadow right
    ".O44m4cck3m223O.",  # 24 the spigot body
    ".O44m44k34m223O.",  # 25 the short spout
    ".O44m43443m223O.",  # 26
    ".O44aaaaaaa223O.",  # 27 the bottom hoop near the narrow base
    ".Ocam43443maakO.",  # 28 its ends a row lower
    "..O4m43443223O..",  # 29 tapering to 12 wide
    "..O4mmmmmm223O..",  # 30 the bottom chime, in shade
    "...OOOOOOOOOO...",  # 31 the barrel sits on the ground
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


C8 = "HEAD"  # HEAD holds IR15c10 when c11 is drawn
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
