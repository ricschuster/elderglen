"""NL4 (note 129, rulings 5 and 6): the unlit pictures of the five lamps and lanterns and the
three fires, as siblings of their lit stills.

Each unlit picture starts as the lit still (`tall/<lit name>.png`) and only the lit pixels change;
the body, outline, size and anchor stay. Lamps and lanterns: the glass goes dark and cool (silver
and glass steps, one pale highlight). Fires: no flame, charred logs in the campfire's stone ring,
dark coals and grey ash in each brazier's bowl. The shape pass (NL4b) hand-edited the campfire and
both braziers: the seed is FROZEN, the PNGs are the source.

    python3 art-source/decor/hand_unlit.py [--review]

First run wrote `tall/<lit name>-unlit.png`; it now refuses to overwrite them. `--review` reads the
edited PNGs, re-pastes their cells into `art/placed/placed-decor-tall.png` and `.json` under the
name `<lit name>-unlit` (the key `lightUnlitKey(id)` in `src/scenes/art.ts`), and writes
`build/review/nl4b-unlit.png`.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_id3 as h3  # noqa: E402

dt, px = h3.dt, h3.px
I = dt.I
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "nl4b-unlit.png")

S1, S2, G0, G1 = I("silver", 1), I("silver", 2), I("glass", 0), I("glass", 1)


def swap(a, rows, cols, table):
    """Replace indices by `table` {(ramp, step): new index or 0} inside rows x cols."""
    m = {I(*k): v for k, v in table.items()}
    for y in rows:
        for x in cols:
            if a[y, x] in m:
                a[y, x] = m[a[y, x]]


# The lit glass and flame tones of the lamps (wall, bloom, gold, cream): dark cool glass.
GLASS = {("wall", 2): S1, ("wall", 3): S1, ("wall", 4): S2, ("wall", 5): G0, ("bloom", 2): S2,
         ("gold", 4): S2, ("cream", 3): S2, ("cream", 2): S1}


def lamp(a):
    swap(a, range(6, 11), range(16), GLASS)
    a[7, 9] = G1  # a hint of highlight on the upper left pane


def keepsake(a):
    swap(a, range(17, 26), range(16), {("wall", 3): S1, ("wall", 4): S2, ("wall", 5): G0,
                                       ("bloom", 2): S2, ("gold", 4): G0})
    a[19, 6] = G1


def hollow(a):
    swap(a, range(20, 29), range(16), {("bloom", 2): S1, ("wall", 4): S1, ("wall", 5): S2,
                                       ("gold", 4): G0})


def gourd(a):
    swap(a, range(24, 30), range(16), {("wall", 5): I("wall", 1), ("bloom", 2): S1,
                                       ("gold", 4): S2})


def campfire(a):
    a[19:23, 4:13] = 0  # the flame tips above the pile
    a[23, 6:12] = I("timber", 0)  # the pile's top outline
    M1, M2, T1, K1, K2 = I("timber", 1), I("timber", 2), I("trim", 1), I("stone", 1), I("stone", 2)
    rows = {24: [M1, M2, M1, M1, M2, M1], 25: [M1, M2, T1, K2, T1, M2, M1],
            26: [M1, K1, T1, M1, K2, M1], 27: [K1, M1]}
    a[24, 6:12] = rows[24]
    a[25, 5:12] = rows[25]
    a[26, 6:12] = rows[26]
    a[27, 5:7] = rows[27]


def brazier(a):
    a[8:13, :] = np.where(np.isin(a[8:13, :], [I(*k) for k in
                          [("wall", 3), ("wall", 4), ("wall", 5), ("bloom", 2), ("gold", 4),
                           ("cloth", 3)]]), 0, a[8:13, :])
    M1, T1, K1, K2 = I("timber", 1), I("trim", 1), I("stone", 1), I("stone", 2)
    flame = [I(*k) for k in [("wall", 3), ("wall", 4), ("wall", 5), ("bloom", 2), ("gold", 4)]]
    for y in (13, 14):  # the mouth: the back rim line, then the coals and a little ash
        cols = [x for x in range(16) if a[y, x] in flame]
        for x in cols:
            a[y, x] = I("timber", 0) if y == 13 else [M1, K1, T1, M1, K2, T1, M1, K1][(x - cols[0]) % 8]


PIECES = {
    "light-wood-lamp-post": lamp,
    "light-iron-lamp-post": lamp,
    "farmdecor-keepsake-lantern": keepsake,
    "farmdecor-hollow-lantern": hollow,
    "light-gourd-lantern": gourd,
    "light-campfire": campfire,
    "light-wood-brazier": brazier,
    "light-stone-brazier": brazier,
}


def lit(name):
    return np.array(Image.open(os.path.join(h3.TALL, name + ".png")))


def build():
    out = {}
    for name, fn in PIECES.items():
        a = lit(name).copy()
        fn(a)
        out[name] = a
    return out


def paste(built):
    with open(h3.SHEET_JSON) as f:
        meta = json.load(f)
    cw, ch = meta["cell"]
    sheet = np.array(Image.open(h3.SHEET).convert("RGBA"))
    cols = sheet.shape[1] // cw
    pal = px.variant_palette("home")
    for name, a in built.items():
        n = name + "-unlit"
        if n not in meta["names"]:
            meta["names"].append(n)
        k = meta["names"].index(n)
        need = ((k // cols) + 1) * ch
        if sheet.shape[0] < need:
            sheet = np.vstack([sheet, np.zeros((need - sheet.shape[0], sheet.shape[1], 4), np.uint8)])
        x, y = (k % cols) * cw, (k // cols) * ch
        sheet[y:y + ch, x:x + cw] = px.to_rgba(a, pal)
    Image.fromarray(sheet, "RGBA").save(h3.SHEET, optimize=False)
    with open(h3.SHEET_JSON, "w") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")


def review(built):
    pal = px.variant_palette("home")
    k, gap = 8, 24
    light = (224, 218, 200, 255)
    items = list(built.items())
    per = 4
    cw = 2 * 16 * k + 3 * gap
    out = Image.new("RGBA", (per * cw + gap, 2 * (38 * k + 40 + gap) + gap), (60, 60, 60, 255))
    d = ImageDraw.Draw(out)
    for i, (name, a) in enumerate(items):
        ox, oy = gap + (i % per) * cw, gap + (i // per) * (38 * k + 40 + gap)
        out.paste(Image.new("RGBA", (cw - gap, 38 * k + 40), light), (ox, oy))
        d.text((ox + 6, oy + 6), name.replace("light-", "").replace("farmdecor-", "") + "  lit | unlit",
               fill=(20, 20, 20, 255))
        ground = oy + 40 + 36 * k
        for j, arr in enumerate((lit(name), a)):
            im = Image.fromarray(px.to_rgba(arr, pal), "RGBA").resize((16 * k, 32 * k), Image.NEAREST)
            cx = ox + gap // 2 + 8 + j * (16 * k + gap) + 8 * k
            h3.rs.under(out, cx, ground, h3.rs.prop_size(16), "grass", k)
            out.alpha_composite(im, (cx - 8 * k, ground - 32 * k))
    os.makedirs(os.path.dirname(REVIEW), exist_ok=True)
    out.save(REVIEW)


def main():
    files = {n: os.path.join(h3.TALL, n + "-unlit.png") for n in PIECES}
    if any(os.path.exists(f) for f in files.values()):
        if "--review" not in sys.argv:
            sys.exit("frozen: the -unlit.png files are the source now (shape pass NL4b); "
                     "use --review to re-paste and review them")
        built = {n: np.array(Image.open(f)) for n, f in files.items()}
    else:
        built = build()
        for name, a in built.items():
            px.write_indexed(a, files[name])
    paste(built)
    print("pasted", len(built), "unlit pictures")
    if "--review" in sys.argv:
        review(built)
        print("review", REVIEW)


if __name__ == "__main__":
    main()
