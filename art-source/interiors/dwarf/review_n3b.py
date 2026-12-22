"""N3b (note 142): Korvi's forge as the game composes it, and its new pieces.

    python3 art-source/interiors/dwarf/review_n3b.py [--designs DIR]

The whole map at 3x (the rooms picker's cells through `dump-rooms.ts`, the packed sheets, built-in lamps lit
as in game), a human, a Brimmer and Korvi on the game's ground shadow; the approved library and the
approved outside beside it; a night view (a stand in: the game's light map is not run here); below, each new
piece at 5x with its name. With `--designs` (from `hand_forge.py --designs`) a second sheet at 1x and 3x puts
both designs of each main piece on the room's floor and wall. Writes `art-source/build/review/n3b-forge.png`.
"""
import importlib.util
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "art-source", "build", "review")
BR = os.path.join(HERE, "..", "brimmer")
WALL, INK = (50, 46, 44, 255), (235, 225, 205, 255)
Z, PZ = 3, 5


def mod(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


n1a = mod("rn1a", os.path.join(BR, "review_n1a.py"))
hand = mod("hforge", os.path.join(HERE, "hand_forge.py"))
kf, rs, TS, px = n1a.kf, n1a.rs, n1a.TS, hand.px
PRE = "int-dwarf-"
LIT = ("lamp", "dwarf-wall-lamp-0", "forge-lamp-0", "hearth", "hearth-wide", "furnace")


def key(n):
    return n if n.startswith("int-") else PRE + n


def seq(v):
    return [v[str(i)] for i in range(256)] if isinstance(v, dict) else v


def game(data, pics, builtins=True):
    """A dwarf map from its dumped cells: faces with the vault, pilasters (`rib`) and their shade (`dim`)."""
    rim = [pics[PRE + "rim"].getpixel((i, 0)) for i in range(pics[PRE + "rim"].width)]
    img = Image.new("RGBA", (data["width"] * TS, data["height"] * TS), rim[5])
    for k, a in data["cells"].items():
        x, y = map(int, k.split(","))
        cell = Image.new("RGBA", (TS, TS), (0, 0, 0, 0))
        if a.get("cover"):
            c = a["cover"]
            cell.alpha_composite(pics[c["key"]].crop((c["sx"], c["sy"], c["sx"] + TS, c["sy"] + TS)))
        elif a.get("face"):
            f = a["face"]
            for c in range(TS):
                d = f["drops"][c] if f["drops"] else 0
                for r in range(TS):
                    q = f["row"] * TS + r
                    src = q if not d else -1 if q < d else q - d if q < d + 15 else q
                    if src >= 0:
                        cell.putpixel((c, r), pics[key(f"{f['strip']}-{src >> 4}")].getpixel((c, src & 15)))
            for i, v in enumerate(seq(a.get("dim")) or []):
                if v:
                    cell.putpixel((i % TS, i // TS), pics[key(f"{f['strip']}-dn-{f['row']}")].getpixel((i % TS, i // TS)))
        elif a["base"]:
            cell.alpha_composite(pics[key(a["base"])])
        for layer in ("rib", "rule"):
            for i, v in enumerate(seq(a.get(layer)) or []):
                if v != 255:
                    cell.putpixel((i % TS, i // TS), rim[v])
        for o in a["overlays"]:
            cell.alpha_composite(pics[PRE + o])
        if a["shade"]:
            sh = Image.new("RGBA", (TS, TS), (0, 0, 0, 0))
            for i, v in enumerate(a["shade"]):
                if v:
                    sh.putpixel((i % TS, i // TS), (*rim[5][:3], 77))
            cell.alpha_composite(sh)
        img.alpha_composite(cell, (x * TS, y * TS))
    for name, bx, foot, *rest in data["builtins"] if builtins else []:
        p = pics[key(name + "-lit" if name in LIT else name)]
        p = p.transpose(Image.FLIP_LEFT_RIGHT) if len(rest) > 1 and rest[1] == 1 else p
        img.alpha_composite(p, (int(bx * TS), (foot + 1) * TS - p.height - (rest[0] if rest else 0)))
    return img


def korvi():
    """Korvi from `villager-looks.json`: each layer tinted by its shades (a stand in for the game's recolour)."""
    look = json.load(open(os.path.join(ROOT, "src", "content", "villager-looks.json")))
    look = (look.get("looks") or look.get("villagers") or look)["korvi"]
    out = Image.new("RGBA", (16, 36))
    for layer, col in ((f"hair-{look['hair']}-back", "hairColour"), ("body", None), ("eyes", "eyes"),
                       ("trousers", "pants"), ("shirt", "shirt"), ("boots", "boots"),
                       (f"hair-{look['hair']}-front", "hairColour")):
        a = np.asarray(kf.person(look["body"], [layer])).astype(float)
        if col:
            rgb = np.array([int(look[col][i:i + 2], 16) for i in (1, 3, 5)])
            lum = a[..., :3].mean(-1)
            on = (a[..., 3] > 0) & (lum > 45)
            if on.any():
                a[on, :3] = np.clip(rgb * (lum[on] / lum[on].mean())[:, None], 0, 255)
        out.alpha_composite(Image.fromarray(a.astype(np.uint8), "RGBA"))
    return out


def stand(im, who, tx, row):
    cx, ground = tx * TS + TS // 2, (row + 1) * TS - 2
    rs.under(im, cx, ground, rs.figure_size(), "dirt", 1)
    im.alpha_composite(who, (cx - who.width // 2, ground - who.height))


def night(im, lights):
    """A stand in for the light map: the dusk tint, lifted round each light (px x, y, radius)."""
    a = np.asarray(im.convert("RGB")).astype(float)
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    g = np.zeros(a.shape[:2])
    for x, y, r in lights:
        g = np.maximum(g, np.clip(1 - np.hypot(xx - x, yy - y) / r, 0, 1) ** .7)
    tint = np.array([.36, .28, .62]) * (1 - g[..., None]) + np.array([1.08, .95, .8]) * g[..., None]
    return Image.fromarray(np.clip(a * tint, 0, 255).astype(np.uint8)).convert("RGBA")


def zoom(im, z):
    return im.resize((im.width * z, im.height * z), Image.NEAREST)


def indexed(path):
    return Image.fromarray(px.to_rgba(px.read_indexed(path), px.variant_palette("home")), "RGBA")


def designs(folder, room):
    """Both designs of each main piece on the empty room's own wall and floor, at 1x and 3x."""
    spots = {"furnace-lit": ("furnace-b", 13, 7), "tool-wall": ("tool-wall-b", 1, 10), "ore-bins": ("ore-bins-b", 7, 10),
             "smith-counter": ("smith-counter-b", 3, 12), "arms-display": ("arms-display-b", 9, 15),
             "anvil-block": ("anvil-block-b", 15, 11)}
    out = Image.new("RGBA", (6 * 350, 2 * 420), WALL)
    d = ImageDraw.Draw(out)
    for i, (a, (b, x, foot)) in enumerate(spots.items()):
        for j, n in enumerate((a, b)):
            im, p = room.copy(), indexed(os.path.join(folder, n + ".png"))
            top = (foot + 1) * TS - p.height
            im.alpha_composite(p, (x * TS, top))
            im = im.crop((x * TS - 8, top - 8, x * TS + p.width + 8, (foot + 2) * TS))
            d.text((i * 350 + 6, j * 420 + 4), n, fill=INK)
            out.alpha_composite(im, (i * 350 + 6, j * 420 + 20))
            out.alpha_composite(zoom(im, 3), (i * 350 + 6, j * 420 + 120))
    out.save(os.path.join(OUT, "n3b-designs.png"))


def main():
    v3a = mod("rv3a", os.path.join(BR, "review_v3a.py"))
    pics = v3a.load_v2().pictures()
    v3a.MAPS = ["forge", "library"]
    data = v3a.dumps()
    if "--designs" in sys.argv:
        designs(sys.argv[sys.argv.index("--designs") + 1], game(data["forge"], pics, False))
    hair = ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots", "hair-short-front"]
    people = {"human": kf.person("human-m", hair), "korvi": korvi(),
              "brimmer": kf.person("halfling-m", [h.replace("hair-", "hair-curls-") for h in hair])}
    forge = game(data["forge"], pics)
    for who, x, row in (("korvi", 4, 11), ("human", 4, 13), ("brimmer", 7, 14), ("human", 14, 9)):
        stand(forge, people[who], x, row)
        if who == "korvi":  # Korvi stands behind the counter
            forge.alpha_composite(pics[PRE + "smith-counter"], (3 * TS, 11 * TS))
    library = game(data["library"], pics)
    stand(library, people["human"], 19, 27)
    library = library.crop((5 * TS, 16 * TS, 28 * TS, 34 * TS))
    lights = [(14 * TS + 2, 7 * TS, 88), (5 * TS, 9 * TS, 40), (7 * TS, 9 * TS, 40), (5.5 * TS, 2 * TS, 44),
              (17.5 * TS, 6 * TS, 34)]
    big = zoom(forge, Z)
    side = [("approved: the library", zoom(library, 2)),
            ("approved outside", zoom(indexed(os.path.join(ROOT, "art-source", "objects", "forge-hut.png")), 2)),
            ("night, a stand in for the light map (2x)", zoom(night(forge, lights), 2))]
    new = [(n, zoom(pics[PRE + n], PZ)) for n in hand.NAMES]
    pad, lab = 16, 16
    # the library over the outside, the night beside the outside
    x1 = pad * 2 + big.width
    x2 = x1 + max(side[0][1].width, side[1][1].width + pad + side[2][1].width) + pad
    top = max(big.height, side[0][1].height + side[2][1].height + pad + lab)
    lines, x, ln = [], pad, []
    for n, p in new:
        w = max(p.width, len(n) * 7)
        if x + w + pad > x2:
            lines.append(ln)
            x, ln = pad, []
        ln.append((x, n, p))
        x += w + pad
    lines.append(ln)
    hs = [lab + max(p.height for _, _, p in r) + pad for r in lines]
    out = Image.new("RGBA", (x2, pad * 2 + lab + top + sum(hs)), WALL)
    d = ImageDraw.Draw(out)
    d.text((pad, pad), "the forge (3x)", fill=INK)
    out.alpha_composite(big, (pad, pad + lab))
    y2 = pad * 2 + lab + side[0][1].height
    for (label, im), (xx, yy) in zip(side, ((x1, pad), (x1, y2), (x1 + side[1][1].width + pad, y2))):
        d.text((xx, yy), label, fill=INK)
        out.alpha_composite(im, (xx, yy + lab))
    y = pad * 2 + lab + top
    for r, h in zip(lines, hs):
        for x, n, p in r:
            d.text((x, y), n, fill=INK)
            g = Image.new("RGBA", p.size, (138, 120, 112, 255))
            g.alpha_composite(p)
            out.alpha_composite(g, (x, y + h - pad - p.height))
        y += h
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, "n3b-forge.png"))
    print("wrote art-source/build/review/n3b-forge.png", out.size)


if __name__ == "__main__":
    main()
