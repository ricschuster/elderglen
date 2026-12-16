"""V6l (note 136): the steward's rooms as the game composes them, beside the key frame.

    python3 art-source/interiors/kingdom/review_v6l.py

As `review_v6k2.py`, for `outpost-rooms`: the rooms picker's picks (`art-source/interiors/dump-rooms.ts`)
drawn from the packed kingdom and Brimmer sheets as `src/scenes/art-interiors.ts` paints them (a name
starting `int-` is a full key; the bedroom's rush mat is a cover ninth), built-ins in plan order, then
a human in the sitting room and Cuthbert in the kitchen on the ground shadow as the key frame does.
Writes `art-source/build/review/v6l-steward-game.png` (day, game left and key frame `v6j` right, 3x) and
prints the share of equal pixels.
"""
import json
import os
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw

import keyframe_outpost as ko
import keyframe_steward as kst

kf, rs, px, TS, ROOT = ko.kf, ko.rs, ko.px, ko.TS, ko.ROOT
ART = os.path.join(ROOT, "art", "interiors")
PLACED = os.path.join(ROOT, "art", "placed")
REVIEW = ko.REVIEW
Z = 3
PRE = "int-kingdom-"


def key(n):
    return n if n.startswith("int-") else PRE + n


def dump():
    with tempfile.TemporaryDirectory() as d:
        js = os.path.join(d, "dump.cjs")
        subprocess.run(["npx", "rolldown", os.path.join(ROOT, "art-source", "interiors", "dump-rooms.ts"), "-f", "cjs",
                        "-o", js], cwd=ROOT, check=True, capture_output=True)
        out = subprocess.run(["node", js], cwd=ROOT, check=True, capture_output=True, text=True,
                             env=dict(os.environ, MAP="outpost-rooms"))
    return json.loads(out.stdout)


def pictures():
    pics = {}
    for folder, start in ((ART, "interior-kingdom-"), (ART, "interior-brimmer-"), (PLACED, "furniture-")):
        for f in os.listdir(folder):
            if not f.startswith(start) or not f.endswith(".json"):
                continue
            meta = json.load(open(os.path.join(folder, f)))
            sheet = Image.open(os.path.join(folder, f[:-5] + ".png")).convert("RGBA")
            cw, ch = meta["cell"]
            cols = sheet.width // cw
            for i, n in enumerate(meta["names"]):
                r, c = divmod(i, cols)
                pics.setdefault(n, sheet.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch)))
    return pics


def game(data, pics):
    rimpx = [pics[PRE + "rim"].getpixel((i, 0)) for i in range(11)]
    w, h = data["width"], data["height"]
    img = Image.new("RGBA", (w * TS, h * TS), rimpx[5])
    for k, a in data["cells"].items():
        x, y = map(int, k.split(","))
        cell = Image.new("RGBA", (TS, TS), (0, 0, 0, 0))
        if a.get("cover"):
            c = a["cover"]
            cell.alpha_composite(pics[c["key"]].crop((c["sx"], c["sy"], c["sx"] + TS, c["sy"] + TS)))
        elif a.get("face"):
            cell.alpha_composite(pics[key(f"{a['face']['strip']}-{a['face']['row']}")])
        elif a["base"]:
            p = pics[key(a["base"])]
            cell.alpha_composite(p.transpose(Image.FLIP_LEFT_RIGHT) if a.get("flipX") else p)
        for i, v in enumerate(a["rule"] or []):
            if v != 255:
                cell.putpixel((i % TS, i // TS), rimpx[v])
        for o in a["overlays"]:
            cell.alpha_composite(pics[key(o)])
        if a["shade"]:
            sh = Image.new("RGBA", (TS, TS), (0, 0, 0, 0))
            c5 = rimpx[5]
            for i, v in enumerate(a["shade"]):
                if v:
                    sh.putpixel((i % TS, i // TS), (c5[0], c5[1], c5[2], 77))
            cell.alpha_composite(sh)
        img.alpha_composite(cell, (x * TS, y * TS))
    for name, bx, foot, *rest in data["builtins"]:
        lift = rest[0] if rest else 0
        p = pics[key(name)]
        if len(rest) > 1 and rest[1] == 1:
            p = p.transpose(Image.FLIP_LEFT_RIGHT)
        img.alpha_composite(p, (round(bx * TS), (foot + 1) * TS - p.height - lift))
    return img


def people(out, pal):
    human = kf.person("human-m", ["hair-side-part-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-side-part-front"])
    brim = ko.sage_coat(pal)
    for im, x, ground in ((brim, 5 * TS + 8, 6 * TS - 2), (human, 5 * TS + 8, 13 * TS - 2)):
        rs.under(out, x + im.width / 2, ground, rs.figure_size(), "dirt", 1)
        out.alpha_composite(im, (x, ground - im.height))


def main():
    pal = px.variant_palette("home")
    data, pics = dump(), pictures()
    a = game(data, pics)
    people(a, pal)
    g, w, h = kst.load()
    tiles = kst.tiles_all()
    base, _ = kst.shell(g, w, h, tiles)
    b = kst.compose(base.copy(), tiles, pal, kf.defs())
    A, B = np.asarray(a).astype(int), np.asarray(b).astype(int)
    same = float((A == B).all(-1).mean())
    pad, lab = 16, 18
    out = Image.new("RGBA", (pad * 3 + (a.width + b.width) * Z, pad * 2 + lab + a.height * Z), (50, 46, 44, 255))
    d = ImageDraw.Draw(out)
    d.text((pad, pad), "In game (rooms picker, packed sheets), 3x", fill=(235, 225, 205, 255))
    d.text((pad * 2 + a.width * Z, pad), "V6j key frame, 3x (baked wear, soot, prop shadows)", fill=(235, 225, 205, 255))
    out.alpha_composite(a.resize((a.width * Z, a.height * Z), Image.NEAREST), (pad, pad + lab))
    out.alpha_composite(b.resize((b.width * Z, b.height * Z), Image.NEAREST), (pad * 2 + a.width * Z, pad + lab))
    os.makedirs(REVIEW, exist_ok=True)
    out.save(os.path.join(REVIEW, "v6l-steward-game.png"))
    diff = ~(A == B).all(-1)
    rows = diff.reshape(h, TS, w, TS).any(3).any(1)
    worst = sorted(((int(diff.reshape(h, TS, w, TS)[y, :, x, :].sum()), x, y) for y in range(h) for x in range(w)
                    if rows[y, x]), reverse=True)[:8]
    print(f"v6l-steward-game.png {same * 100:.1f}% pixels equal by day; most differing cells (px, x, y): {worst}")


if __name__ == "__main__":
    main()
