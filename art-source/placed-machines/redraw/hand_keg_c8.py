"""IR15c8 (note 115): the keg grows to player height, by hand at 16 by 32.

Owner ruling 2026-12-09: the tall machines are as big as Stardew's relative to the player. The
keg now stands 31 px (rows 1 to 31), its top level with the player's head, and uses the full 16 px
width from row 4 to row 25: a flat lid (12, then 14, then 16 wide), three hoops, the flat inset
end with the tap, and stubby legs (three rows, a 4 px gap). Same method as IR15c7
(hand_keg_c7.py, kept as the record): one character per pixel in GRID, KEY maps each character
to a (ramp, step) of the home palette, '.' is index 0. Writes
`art-source/placed-machines/tall/machine-keg.png` and pastes only the keg cell into
`art/placed/placed-machines-tall.png` (the other 16 cells untouched).

    python3 art-source/placed-machines/redraw/hand_keg_c8.py [--review]

`--review` also renders `art-source/build/review/ir15c8-keg.png`: c8 and c7 at 8x, then at 3x
and 1x, and both beside the player (built from the sprite layers) on grass and on a wood floor.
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
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "ir15c8-keg.png")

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
    "..OOOOOOOOOOOO..",  # 1  the flat lid: 12, 14, 14, then the full 16 wide
    ".O4HH444444m33O.",  # 2  the lid's top plane, lit top left
    ".Occccccccccc3O.",  # 3  the top hoop: light row in the middle; the side tucks in a pixel
    "OccaaaaaaaaaaakO",  # 4  hoop line, its ends a row lower
    "Oaa4Hm4444mm2akO",  # 5
    "O4HH4m4444mm223O",  # 6  highlight; stave seams (cols 5, 10 then 4, 11)
    "O4H44m4444mm223O",  # 7
    "O444m444444m223O",  # 8
    "O44ccccccccc223O",  # 9  the middle hoop's light row
    "O4caaaaaaaaaaakO",  # 10 its line, across the full width
    "Oaa4H444444HmakO",  # 11 its ends a row lower at the sides
    "O4mm4mmmmmm4223O",  # 12 the side a step darker above the end
    "O4mm22222222322O",  # 13 the end's top edge in wood shadow
    "O4mammmmmmmma22O",  # 14 chime shadow; the end's iron rim at the sides
    "O4aHH4444444ma2O",  # 15 the flat end, a highlight top left
    "O4aH4444444mma2O",  # 16
    "O4a44444444mma2O",  # 17
    "O4a4444cc44mma2O",  # 18 tap handle, light grey
    "O4a4444ca34mma2O",  # 19 tap top, its shadow right
    "O4a444cck34mma2O",  # 20 tap body, light left column
    "O4a444ack34mma2O",  # 21
    "O4a4444ck34mma2O",  # 22 the spout
    "O4aaaaakkaaaaa2O",  # 23 the spout breaks the end's bottom edge
    "O44mmmmkmmmm223O",  # 24 the body under the end, the spout tip
    "O44cccccccccc23O",  # 25 the bottom hoop's light row
    ".OcaaaaaaaaaakO.",  # 26 its line; the side tucks in a pixel (the bulge)
    ".Oaam3333332akO.",  # 27 its ends a row lower; the base tucks in a pixel
    ".O4m2OOOOOO2m3O.",  # 28 the cradle bar over two stubby legs
    "O44m2O....O2m33O",  # 29 legs: lit outer faces, darker inner faces, a 4 px gap
    "O44m2O....O2m33O",  # 30
    "OOOOOO....OOOOOO",  # 31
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


C7 = "HEAD"  # HEAD holds IR15c7 when c8 is drawn
PEOPLE = os.path.join(dt.ROOT, "art", "people", "human-m")
LAYERS = ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots", "hair-short-front"]


def old_keg(ref=C7):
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


def scene(a, old, pal, k, bg):
    """c8, the player and c7 side by side at scale k, all feet on one ground row."""
    pl = player().resize((16 * k, 36 * k), Image.NEAREST)
    gap = 4 * k
    w, h = 16 * k * 3 + gap * 4, 40 * k
    out = Image.new("RGBA", (w, h), bg)
    ground = h - 2 * k  # the feet's bottom row sits just above this line
    out.alpha_composite(big(a, k, pal), (gap, ground - 32 * k))
    out.alpha_composite(pl, (gap * 2 + 16 * k, ground - 36 * k))
    out.alpha_composite(big(old, k, pal), (gap * 3 + 32 * k, ground - 32 * k))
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
    old = old_keg()
    grass, floor = (120, 140, 70, 255), (110, 80, 55, 255)
    pad = 16
    rows = [[big(a, 8, pal), big(old, 8, pal), scene(a, old, pal, 8, grass)],
            [scene(a, old, pal, 3, grass), scene(a, old, pal, 3, floor),
             scene(a, old, pal, 1, grass), scene(a, old, pal, 1, floor)]]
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
