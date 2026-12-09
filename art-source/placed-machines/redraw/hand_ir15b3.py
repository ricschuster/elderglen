"""IR15b3 hand fix (note 115): two of the 17 person-height machines redrawn in part, as named
(ramp, step) values at named pixels of the PNGs in art-source/placed-machines/tall/ (the source
since the IR15b2 freeze), then all 17 cells pasted into art/placed/placed-machines-tall.png
(index 0 transparent) and a review rendered to art-source/build/review/ir15b3-machines.png.

- machine-bee-house: the tall pointed roof (rows 8 to 17) cleared and redrawn as a wide, low
  gable: 16 px at the eaves (2 px over the body each side), 7 rows, ridge in the middle, the left
  slope lit, the right shaded, a pale fascia board along the eaves.
- machine-oil-maker: the drum millstone and the tall iron axle (rows 4 to 20, columns 0 to 13)
  cleared and redrawn as a flat stone wheel seen from above: a 14 by 6 top face lit top left, a
  dark centre hole holding a short wooden axle stub, a 3 px side band, on the wooden base.

It edits the PNGs in place, so run it once only (a rerun redraws the same cells the same way).

    python3 art-source/placed-machines/redraw/hand_ir15b3.py
"""
import json
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import draw_machines_tall as dt  # noqa: E402

I, px = dt.I, dt.px
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "ir15b3-machines.png")
GRASS = (120, 140, 70, 255)


def paint(a, x0, y0, rows, key):
    """A hand map: '.' keeps the pixel, each other letter a (ramp, step) or None (clear)."""
    for dy, r in enumerate(rows):
        for dx, ch in enumerate(r):
            if ch != ".":
                v = key[ch]
                a[y0 + dy, x0 + dx] = 0 if v is None else I(*v)


# ---- bee house: a wide, low gable ----
# E outline, L lit slope, l lit slope rim, s shaded slope, F fascia lit, f fascia shaded, W shine
BEE_KEY = {"E": ("fruit", 0), "l": ("fruit", 4), "L": ("fruit", 3), "s": ("fruit", 2),
           "d": ("fruit", 1), "F": ("cream", 4), "f": ("cream", 3), "W": ("cream", 4)}
BEE_ROOF = [
    ".......EE.......",  # 11 ridge
    ".....ElLssE.....",  # 12
    "...EllWLsssE....",  # 13
    ".EllLLLLssssdE..",  # 14
    "EllLLLLLsssssddE",  # 15
    "EFFFFFFFfffffffE",  # 16 fascia board
    "EEEEEEEEEEEEEEEE",  # 17 under the eaves
]


def bee_house(a):
    a[0:18, :] = 0
    paint(a, 0, 11, BEE_ROOF, BEE_KEY)


# ---- oil maker: a flat stone wheel ----
# O outline, T lit rim, t lit face, m mid face, M shaded face, B side band, b band shade,
# H dark hole, w stub lit, v stub shaded, o stub outline, W shine
OIL_KEY = {"O": ("stone", 1), "T": ("stone", 4), "t": ("stone", 4), "m": ("stone", 3),
           "M": ("stone", 3), "B": ("stone", 2), "b": ("stone", 1), "H": ("hair", 0),
           "w": ("hair", 5), "v": ("hair", 3), "o": ("hair", 0), "W": ("cream", 4),
           "-": None}
OIL_WHEEL = [
    "--------------",  # 9
    "------oo------",  # 10 stub top outline
    "-----owvo-----",  # 11
    "---OOowvoOO---",  # 12 face top edge
    "-OTTWowvoTtmO-",  # 13
    "OTtmtHwvHttmMO",  # 14 a furrow left of the hole
    "OtttmHHHHtmMMO",  # 15
    "OtttttttmmMMMO",  # 16
    "OBBttttttmMBbO",  # 17 the face's front curve over the band
    "OBBBBBBBBBbbbO",  # 18 side band
    "-OBBBBBBBbbbO-",  # 19
    "---OOOOOOOO---",  # 20
]


def oil_maker(a):
    a[0:21, 0:14] = 0
    paint(a, 0, 9, OIL_WHEEL, OIL_KEY)


def load_sheet_cells():
    with open(dt.SHEET_JSON) as f:
        meta = json.load(f)
    return meta["names"]


def render(built, names):
    pal = px.variant_palette("home")
    h, w = 32, 16

    def big(n, k):
        rgba = Image.fromarray(px.to_rgba(built[n], pal), "RGBA")
        return rgba.resize((w * k, h * k), Image.NEAREST)

    pad = 8
    tops = [big(n, 8) for n in ("machine-bee-house", "machine-oil-maker")]
    row3 = [big(n, 3) for n in names]
    width = max(sum(t.width + pad for t in tops), len(row3) * (w * 3 + pad)) + pad
    height = pad + h * 8 + pad + h * 3 + pad
    out = Image.new("RGBA", (width, height), GRASS)
    x = pad
    for t in tops:
        out.alpha_composite(t, (x, pad))
        x += t.width + pad
    x = pad
    for t in row3:
        out.alpha_composite(t, (x, pad * 2 + h * 8))
        x += t.width + pad
    os.makedirs(os.path.dirname(REVIEW), exist_ok=True)
    out.save(REVIEW)


def main():
    names = load_sheet_cells()
    built = {n: px.read_indexed(os.path.join(dt.OUT, n + ".png")) for n in names}
    bee_house(built["machine-bee-house"])
    oil_maker(built["machine-oil-maker"])
    for n in ("machine-bee-house", "machine-oil-maker"):
        px.write_indexed(built[n], os.path.join(dt.OUT, n + ".png"))
    dt.paste(built)
    render(built, names)
    print("hand fixed 2 machines; pasted all", len(built), "; review", REVIEW)


if __name__ == "__main__":
    main()
