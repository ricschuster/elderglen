"""IR15c14 (note 115): review fixes on the keg as a barrel lying on a stand, seen end-on.

The owner approved c12's direction. Same shape and size, the grid edited by hand: the round
end's rim one shade step darker than the disc all round (a lit arc upper left, a darker arc
lower right), body wood between the rim and the outline at the sides (the disc 12 px across),
a lit cradle row between the disc's bottom and the legs, and hoops stepping 1 px at a time.
IR15c14 from an independent review: the tap moved down to the disc's bottom (4 rows, clear of
row 26), the disc's lower right a step lighter, row 24 as the barrel's underside, hoop steps 6,
2, 1, 1, and one highlight pixel fewer. Same method as c7 to c13: one character per pixel in
GRID, KEY maps each character to a (ramp, step) of the home palette, '.' is index 0. Writes
`art-source/placed-machines/tall/machine-keg.png` and pastes only the keg cell into
`art/placed/placed-machines-tall.png`.

    python3 art-source/placed-machines/redraw/hand_keg_c14.py [--review]

`--review` also renders `art-source/build/review/ir15c14-keg.png`: c14 and c13 at 8x, then both
beside the player (built from the sprite layers) at 8x, 3x and 1x on grass and on a wood floor.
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
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "ir15c14-keg.png")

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
    ".O4HHccaaaam32O.",  # 3  hoop one: a flat 6 px middle, lit stone 3 on the left
    "O4Hccmm3mm3aa23O",  # 4  steps 6, 2, 1, 1 to the sides; plank seams at 4, 7, 10
    "O4cm3mm3mm3m2a3O",  # 5
    "Oc4m3mm3mm3m22aO",  # 6  the hoop ends at the outline
    "O44m3ccaaaam223O",  # 7  hoop two; 2 px form shadow and reflected light down the right
    "O44ccmm3mm3aa23O",  # 8
    "O4cm3mm3mm3m2a3O",  # 9
    "Oc4m3mm3mm3m22aO",  # 10
    "O44m3ccaaaam223O",  # 11 hoop three, hugging the round end below
    "O44ccmmm333aa23O",  # 12 the end's rim: one step darker than the disc, lit arc upper left
    "O4c4mHH444432a3O",  # 13 the rim curving out; highlight cluster three on the disc
    "Oc4mHHm444m432aO",  # 14 the disc (hair 5) lighter than the body; faint boards at 6, 10
    "O4mHH4m444m4m23O",  # 15 the disc at its widest, 12 px; body wood at cols 1 and 14
    "O4mH44m444m4m23O",  # 16 the rim's right arc darker (amber 1)
    "O4m444m444mmm23O",  # 17
    "O43444m444mm323O",  # 18 the left arc turning to shade
    "Om3444444mmm323O",  # 19 the disc's lower part
    "Om3m44cccammm23O",  # 20 the tap at the disc's bottom: the light iron fitting
    "Om3m4mkcammmm23O",  # 21 its neck, a dark edge left, shade right
    "Omm3mmmkkmmm233O",  # 22 the dark spout, two wide
    "O4mm3mmkmmm2333O",  # 23its tip; the disc's lower right a step lighter than the body
    "O332m332222m223O",  # 24 the barrel's underside, darker, the rim's bottom arc
    "Om44444444444m3O",  # 25 the stand's light top rail
    "O4m2OOOOOOOO2m3O",  # 26 the underside between the legs, nothing dark from the tap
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


C8 = "HEAD"  # HEAD holds IR15c13 when c14 is drawn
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
    kegs = [a, old_keg(C8)]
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
