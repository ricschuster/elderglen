"""V2 (note 136): the general store as the game composes it, beside the key frame.

    python3 art-source/interiors/brimmer/review_v2.py

Draws the rooms picker's picks (`art-source/interiors/dump-rooms.ts` through rolldown) from
the packed sheets in `art/interiors/` the way `src/scenes/art-interiors.ts` paints them
(base or covering, vaulted face columns, rule pixels, named overlays, the 30 percent shade,
the built-ins on their foot rows; fixture cells with no art as grey placeholder blocks), at
3x, with the V1 key frame's own render at 3x on the right. Writes
`art-source/build/review/v2-store-game.png`.
"""
import importlib.util
import json
import os
import subprocess
import tempfile

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ART = os.path.join(ROOT, "art", "interiors")
OUT = os.path.join(ROOT, "art-source", "build", "review", "v2-store-game.png")
TS, Z = 16, 3


def dump():
    with tempfile.TemporaryDirectory() as d:
        js = os.path.join(d, "dump.cjs")
        subprocess.run(["npx", "rolldown", os.path.join(HERE, "..", "dump-rooms.ts"), "-f", "cjs", "-o", js],
                       cwd=ROOT, check=True, capture_output=True)
        out = subprocess.run(["node", js], cwd=ROOT, check=True, capture_output=True, text=True)
    return json.loads(out.stdout)


def pictures():
    pics = {}
    for f in os.listdir(ART):
        if not f.endswith(".json"):
            continue
        meta = json.load(open(os.path.join(ART, f)))
        sheet = Image.open(os.path.join(ART, f[:-5] + ".png")).convert("RGBA")
        cw, ch = meta["cell"]
        cols = sheet.width // cw
        for i, n in enumerate(meta["names"]):
            r, c = divmod(i, cols)
            pics[n] = sheet.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))
    return pics


def piece_key(name):
    """The picker's `pieceKey`: a name starting `int-` is another set's full key."""
    return name if name.startswith("int-") else "int-brimmer-" + name


def game(data, pics):
    pre = "int-brimmer-"
    rimpx = [pics[pre + "rim"].getpixel((i, 0)) for i in range(11)]
    w, h = data["width"], data["height"]
    img = Image.new("RGBA", (w * TS, h * TS), rimpx[5])
    for key, a in data["cells"].items():
        x, y = map(int, key.split(","))
        cell = Image.new("RGBA", (TS, TS), (0, 0, 0, 0))
        if a.get("cover"):
            cv = a["cover"]
            cell.alpha_composite(pics[cv["key"]].crop((cv["sx"], cv["sy"], cv["sx"] + TS, cv["sy"] + TS)))
        elif a.get("face"):
            f = a["face"]

            def row(r):
                if f["cover"]:
                    return pics[f["strip"]].crop((0, r * TS, TS, r * TS + TS))
                return pics[piece_key(f"{f['strip']}-{r}")]
            if not f["drops"]:
                cell.alpha_composite(row(f["row"]))
            else:
                for c in range(TS):
                    d = f["drops"][c]
                    for r in range(TS):
                        R = f["row"] * TS + r
                        src = -1 if R < d else R - d if R < d + 15 else R
                        if src >= 0:
                            cell.putpixel((c, r), row(src >> 4).getpixel((c, src & 15)))
        elif a["base"]:
            p = pics[piece_key(a["base"])]
            cell.alpha_composite(p.transpose(Image.FLIP_LEFT_RIGHT) if a.get("flipX") else p)
        if a["rule"]:
            for i, v in enumerate(a["rule"]):
                if v != 255:
                    cell.putpixel((i % TS, i // TS), rimpx[v])
        for o in a["overlays"]:
            cell.alpha_composite(pics[pre + o])
        if a["shade"]:
            sh = Image.new("RGBA", (TS, TS), (0, 0, 0, 0))
            c5 = rimpx[5]
            for i, v in enumerate(a["shade"]):
                if v:
                    sh.putpixel((i % TS, i // TS), (c5[0], c5[1], c5[2], 77))
            cell.alpha_composite(sh)
        img.alpha_composite(cell, (x * TS, y * TS))
    drawn = set()
    for name, bx, foot, *_ in data["builtins"]:
        p = pics[piece_key(name)]
        for yy in range(foot - p.height // TS + 1, foot + 1):
            for xx in range(bx, bx + p.width // TS):
                drawn.add((xx, yy))
    d = ImageDraw.Draw(img)
    for i, v in enumerate(data["fixtures"]):
        x, y = i % w, i // w
        if v and (x, y) not in drawn:
            d.rectangle((x * TS + 1, y * TS + 1, x * TS + TS - 2, y * TS + TS - 2), fill=(150, 150, 160, 255),
                        outline=(60, 60, 70, 255))
    for name, bx, foot, *rest in data["builtins"]:
        p = pics[piece_key(name)]
        if len(rest) > 1 and rest[1] == 1:  # P3f1 flipX: mirrored inside its own footprint
            p = p.transpose(Image.FLIP_LEFT_RIGHT)
        img.alpha_composite(p, (bx * TS, (foot + 1) * TS - p.height - (rest[0] if rest else 0)))
    return img


def keyframe():
    spec = importlib.util.spec_from_file_location("ks", os.path.join(HERE, "keyframe_store.py"))
    ks = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ks)
    pal = ks.px.variant_palette("home")
    g, w, h = ks.load()
    tiles = ks.bs.load()
    return ks.compose(ks.shell(g, w, h, tiles), tiles, pal, ks.kf.defs())


def main():
    a = game(dump(), pictures())
    b = keyframe()
    pad, lab = 16, 18
    W = pad * 3 + (a.width + b.width) * Z
    H = pad * 2 + lab + a.height * Z
    out = Image.new("RGBA", (W, H), (50, 46, 44, 255))
    d = ImageDraw.Draw(out)
    d.text((pad, pad), "In game (rooms picker, packed sheets), 3x; grey: placeholder fixtures",
           fill=(235, 225, 205, 255))
    d.text((pad * 2 + a.width * Z, pad), "V1 key frame, 3x", fill=(235, 225, 205, 255))
    out.alpha_composite(a.resize((a.width * Z, a.height * Z), Image.NEAREST), (pad, pad + lab))
    out.alpha_composite(b.resize((b.width * Z, b.height * Z), Image.NEAREST), (pad * 2 + a.width * Z, pad + lab))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT)
    print(f"wrote {os.path.relpath(OUT, ROOT)} {W}x{H}")


if __name__ == "__main__":
    main()
