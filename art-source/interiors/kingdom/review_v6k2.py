"""V6k2 (note 136): the Outpost as the game composes it, beside the key frame.

    python3 art-source/interiors/kingdom/review_v6k2.py

Draws the rooms picker's picks (`art-source/interiors/dump-rooms.ts`, MAP=outpost) from the packed
sheets in `art/interiors/` as `src/scenes/art-interiors.ts` paints them (base, face rows, rule
pixels, named overlays, the 30 percent shade, built-ins in plan order), then a human at the
counter and a Brimmer in the lobby on the ground shadow as the key frame does. Writes
`art-source/build/review/v6k2-outpost-game.png` (day, game left and key frame right, 3x) and
`v6k2-outpost-game-dusk.png` (lit lamps, night glass, the key frame's dither pools; the game lights
with its own radial light, so this is a stand in). Prints the share of equal pixels.
"""
import json
import os
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw

import keyframe_outpost as ko

ks, kf, rs, px, TS, ROOT = ko.ks, ko.kf, ko.rs, ko.px, ko.TS, ko.ROOT
ART = os.path.join(ROOT, "art", "interiors")
REVIEW = ko.REVIEW
Z = 3
PRE = "int-kingdom-"


def dump():
    with tempfile.TemporaryDirectory() as d:
        js = os.path.join(d, "dump.cjs")
        subprocess.run(["npx", "rolldown", os.path.join(ROOT, "art-source", "interiors", "dump-rooms.ts"), "-f", "cjs",
                        "-o", js], cwd=ROOT, check=True, capture_output=True)
        out = subprocess.run(["node", js], cwd=ROOT, check=True, capture_output=True, text=True,
                             env=dict(os.environ, MAP="outpost"))
    return json.loads(out.stdout)


def pictures():
    pics = {}
    for f in os.listdir(ART):
        if not f.startswith("interior-kingdom-") or not f.endswith(".json"):
            continue
        meta = json.load(open(os.path.join(ART, f)))
        sheet = Image.open(os.path.join(ART, f[:-5] + ".png")).convert("RGBA")
        cw, ch = meta["cell"]
        cols = sheet.width // cw
        for i, n in enumerate(meta["names"]):
            r, c = divmod(i, cols)
            pics[n] = sheet.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))
    return pics


def game(data, pics, dusk=False):
    rimpx = [pics[PRE + "rim"].getpixel((i, 0)) for i in range(11)]
    w, h = data["width"], data["height"]
    img = Image.new("RGBA", (w * TS, h * TS), rimpx[5])
    for key, a in data["cells"].items():
        x, y = map(int, key.split(","))
        cell = Image.new("RGBA", (TS, TS), (0, 0, 0, 0))
        if a.get("face"):
            cell.alpha_composite(pics[f"{PRE}{a['face']['strip']}-{a['face']['row']}"])
        elif a["base"]:
            p = pics[PRE + a["base"]]
            cell.alpha_composite(p.transpose(Image.FLIP_LEFT_RIGHT) if a.get("flipX") else p)
        for i, v in enumerate(a["rule"] or []):
            if v != 255:
                cell.putpixel((i % TS, i // TS), rimpx[v])
        for o in a["overlays"]:
            cell.alpha_composite(pics[PRE + o])
        if a["shade"]:
            sh = Image.new("RGBA", (TS, TS), (0, 0, 0, 0))
            c5 = rimpx[5]
            for i, v in enumerate(a["shade"]):
                if v:
                    sh.putpixel((i % TS, i // TS), (c5[0], c5[1], c5[2], 77))
            cell.alpha_composite(sh)
        img.alpha_composite(cell, (x * TS, y * TS))
    stand = []
    for name, bx, foot, *rest in data["builtins"]:
        lift = rest[0] if rest else 0
        flip = len(rest) > 1 and rest[1] == 1
        if dusk and name in ("window", "lamp"):
            name += "-night" if name == "window" else "-lit"
        p = pics[PRE + name]
        if flip:
            p = p.transpose(Image.FLIP_LEFT_RIGHT)
        img.alpha_composite(p, (round(bx * TS), (foot + 1) * TS - p.height - lift))
    return img


def people(out, pal):
    human = kf.person("human-m", ["hair-side-part-back", "body", "eyes", "trousers", "shirt", "boots",
                                  "hair-side-part-front"])
    brim = ko.sage_coat(pal)
    for im, x, ground in sorted([(human, 7 * TS, 10 * TS - 2), (brim, 8 * TS + 4, 17 * TS - 2)], key=lambda t: t[2]):
        rs.under(out, x + im.width / 2, ground, rs.figure_size(), "dirt", 1)
        out.alpha_composite(im, (x, ground - im.height))


def keyframe(pal, dusk=False):
    g, w, h = ko.load()
    tiles = ks.load()
    base, _ = ko.shell(g, w, h, tiles)
    base = base.copy()
    ko.wear(base)
    ko.soot(base)
    return ko.compose(base, tiles, pal, kf.defs(), dusk=dusk)


def panel(pic, title, pad=16, lab=18):
    return title, pic.resize((pic.width * Z, pic.height * Z), Image.NEAREST)


def main():
    pal = px.variant_palette("home")
    data, pics = dump(), pictures()
    res = []
    for dusk, name in ((False, "v6k2-outpost-game.png"), (True, "v6k2-outpost-game-dusk.png")):
        a = game(data, pics, dusk)
        if dusk:
            ko.wash(a, pal)
        people(a, pal)
        b = keyframe(pal, dusk)
        A, B = np.asarray(a).astype(int), np.asarray(b).astype(int)
        same = float((A == B).all(-1).mean())
        pad, lab = 16, 18
        out = Image.new("RGBA", (pad * 3 + (a.width + b.width) * Z, pad * 2 + lab + a.height * Z), (50, 46, 44, 255))
        d = ImageDraw.Draw(out)
        d.text((pad, pad), "In game (rooms picker, packed sheets), 3x" + (" dusk stand in" if dusk else ""),
               fill=(235, 225, 205, 255))
        d.text((pad * 2 + a.width * Z, pad), "V6d key frame, 3x (baked wear and soot)", fill=(235, 225, 205, 255))
        out.alpha_composite(a.resize((a.width * Z, a.height * Z), Image.NEAREST), (pad, pad + lab))
        out.alpha_composite(b.resize((b.width * Z, b.height * Z), Image.NEAREST), (pad * 2 + a.width * Z, pad + lab))
        os.makedirs(REVIEW, exist_ok=True)
        out.save(os.path.join(REVIEW, name))
        res.append(f"{name} {same * 100:.1f}% pixels equal")
    print("; ".join(res))


if __name__ == "__main__":
    main()
