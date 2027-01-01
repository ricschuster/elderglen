#!/usr/bin/env python3
"""Review sheet of the first hats and clothes (note 170): clothes-first.png and the walk GIF.

Stacks the layers as src/scenes/art-body.ts does: recolour by ramp, hair trimmed by the hat.
Usage: review_clothes_first.py [out folder]
"""
import importlib.util
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "art-source")
sys.path.insert(0, os.path.join(SRC, "tools"))
import px  # noqa: E402

P = os.path.join(SRC, "people")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(SRC, "build", "review")
spec = importlib.util.spec_from_file_location("hats_sizes", os.path.join(P, "hats-sizes.py"))
SIZES = importlib.util.module_from_spec(spec)
spec.loader.exec_module(SIZES)
META = json.load(open(os.path.join(P, "hats", "hats.json")))
HATS = {"wide-leather-hat": "#8a5a32", "tailored-tricorn": "#3a3a48",
        "jesters-cap": "#7a4fb5", "lantern-hood": "#e8802a"}
CLOTHES = {"stripe-shirt": ("shirt", "#5a6a98"), "rose-vest": ("shirt", "#c85a6a"),
           "cream-breeches": ("trousers", "#d8d0b0")}
LOOK = {"skin": "#f0c8a0", "hair": "#8a4a26", "shirt": "#3f7f6a", "trousers": "#5a4a3a", "boots": "#4a3a2a"}
DIRS = ["down", "right", "up"]
GRASS = (108, 148, 78, 255)
RAMP_MIX = [-0.72, -0.45, -0.22, 0.0, 0.22, 0.42]
SKIN_MIX = [-0.62, -0.42, -0.26, -0.12, 0.0, 0.2]


def rgba(idx, ramp=None, colour=None):
    out = px.to_rgba(idx).copy()
    if ramp:
        c = [int(colour[i:i + 2], 16) for i in (1, 3, 5)]
        for s, f in enumerate(SKIN_MIX if ramp == "skin" else RAMP_MIX):
            to = [255, 250, 235] if f > 0 else [26, 16, 32]
            out[idx == px.INDEX_OF[(ramp, s)], :3] = [round(v + (t - v) * abs(f)) for v, t in zip(c, to)]
    return Image.fromarray(out)


def figure(body, d=0, f=0, hat=None, colour=None, shirt=None, trousers=None, colours=None,
           style="short", size=None):
    """One figure on a 24 by 40 canvas; body column 0 is canvas column 4, body row 0 is row 4.

    `style` is the hairstyle. `size` takes a hat from hats-sizes.py, on a 28 by 43 canvas (2 more
    columns each side, 3 more rows on top)."""
    colours = colours or {}
    ex, ey = (2, 3) if size else (0, 0)
    w, h = 24 + 2 * ex, 40 + ey
    hat_img = None
    if hat:
        cells = SIZES.sheet(hat, size) if size else px.read_indexed(os.path.join(P, "hats", f"{hat}.png"))
        hat_img = Image.new("RGBA", (w, h))
        y = META["head_top"][body] + f % 2 - META["anchor"][1] + 4
        src = rgba(cells[:, d * w:d * w + w], "cloth", colour or HATS[hat])
        hat_img.alpha_composite(src.crop((0, max(0, -y), w, src.height)), (0, max(0, y)))
    out = Image.new("RGBA", (w, h))
    for k, ramp, c in [(f"hair-{style}-back", "hair", "hair"), ("body", "skin", "skin"), ("eyes", None, None),
                       ("boots", "wool", "boots"), ("trousers", "wool", "trousers"), ("shirt", "cloth", "shirt"),
                       (f"hair-{style}-front", "hair", "hair")]:
        worn = {"shirt": shirt, "trousers": trousers}.get(k)
        path = os.path.join(P, "clothes", body, f"{worn}.png") if worn else os.path.join(P, "walk", body, f"{k}.png")
        if not os.path.exists(path):
            continue
        a = px.read_indexed(path)[d * 36:d * 36 + 36, f * 16:f * 16 + 16]
        col = colours.get(k) or (CLOTHES[worn][1] if worn else LOOK[c] if c else None)
        img = np.array(rgba(a, ramp, col))
        if hat_img and k.startswith("hair"):
            n = (np.array(hat_img)[4 + ey:, 4 + ex:20 + ex, 3] > 0).sum(1)
            brim = META["brim"].get(hat)
            last = np.nonzero(n == n.max())[0][-1] if brim is None else y - 4 + brim
            img[:max(0, last + 1)] = 0
            if hat in META["tuck"]:
                lo, hi = (c - META["anchor"][0] for c in META["tuck"][hat])
                img[np.nonzero(n)[0][-1] + 1:] = 0
                img[:, :lo] = img[:, hi + 1:] = 0
        elif hat_img and d != 1 and k == "body" and hat in META["tuck"]:  # an elf's ears
            lo, hi = (c - META["anchor"][0] for c in META["tuck"][hat])
            last = np.nonzero((np.array(hat_img)[4 + ey:, :, 3] > 0).any(1))[0][-1]
            img[:last + 1, :lo] = img[:last + 1, hi + 1:] = 0
        out.alpha_composite(Image.fromarray(img), (4 + ex, 4 + ey))
    if hat_img:
        out.alpha_composite(hat_img)
    return out


def grounded(fig):
    """The figure over the game's soft ground shadow."""
    im = Image.new("RGBA", fig.size)
    x, y = (fig.width - 24) // 2, fig.height - 40
    ImageDraw.Draw(im).ellipse((6 + x, 36 + y, 17 + x, 39 + y), fill=(20, 24, 40, 80))
    im.alpha_composite(fig)
    return im


def zoom(im, z):
    return im.resize((im.width * z, im.height * z), 0)


def icon(name):
    kind = "hat" if name in HATS else "wear"
    a = px.read_indexed(os.path.join(SRC, "icons-wear", f"icon-{kind}-{name}.png"))
    return rgba(a, "cloth", HATS.get(name) or CLOTHES[name][1])


def have(name):
    return name in HATS or os.path.exists(os.path.join(P, "clothes", "human-m", f"{name}.png"))


def worn(name, body, d=0, f=0, colour=None):
    if name in HATS:
        return figure(body, d, f, hat=name, colour=colour)
    k = CLOTHES[name][0]
    return figure(body, d, f, colours={k: colour} if colour else None, **{k: name})


def old_hat(body, d):
    fig = figure(body, d)
    a = Image.open(os.path.join(ROOT, "art", "people", body, f"people-{body}-hat.png")).convert("RGBA")
    n, cols = d * 4, a.width // 16
    fig.alpha_composite(a.crop((n % cols * 16, n // cols * 36, n % cols * 16 + 16, n // cols * 36 + 36)), (4, 4))
    return fig


def main():
    os.makedirs(OUT, exist_ok=True)
    pieces = [n for n in [*HATS, *CLOTHES] if have(n)]
    bodies = [b for b in ("human-f", "elf-f", "dwarf-m", "halfling-f")]
    rows = (len(pieces) + 1) // 2
    top = 24 + rows * 178
    im = Image.new("RGBA", (1000, top + 24 + len(pieces) * 88 + 330), GRASS)
    dr = ImageDraw.Draw(im)
    put = lambda a, x, y, z: im.alpha_composite(zoom(a, z), (x, y))
    dr.text((8, 6), "Worn by human-m at 4x: front, side, back, and the icon", fill="white")
    for i, n in enumerate(pieces):
        x, y = i % 2 * 500, 24 + i // 2 * 178
        for d in range(3):
            put(grounded(worn(n, "human-m", d)), x + 8 + d * 100, y, 4)
        dr.rectangle((x + 320, y + 50, x + 391, y + 121), fill=(226, 204, 160), outline=(90, 60, 40))
        put(icon(n), x + 324, y + 54, 4)
        put(icon(n), x + 410, y + 78, 1)
        dr.text((x + 320, y + 128), n, fill="white")
    dr.text((8, top + 6), "Other bodies at 2x: " + ", ".join(bodies) + "; then the walk steps (front, side) on human-m", fill="white")
    for i, n in enumerate(pieces):
        y = top + 24 + i * 88
        for j, b in enumerate(bodies):
            for d in range(3):
                put(grounded(worn(n, b, d)), 8 + j * 150 + d * 48, y, 2)
        for f in range(4):
            for d in range(2):
                put(grounded(worn(n, "human-m", d, f)), 616 + d * 192 + f * 46, y, 2)
    y = top + 24 + len(pieces) * 88
    dr.text((8, y + 4), "Game size", fill="white")
    dr.text((420, y + 4), "Outline test, 1x and 3x", fill="white")
    for i, n in enumerate(pieces):
        for d in range(3):
            put(grounded(worn(n, "human-m", d)), 8 + (i * 3 + d) * 19, y + 24, 1)
    for i, n in enumerate(HATS):
        a = px.read_indexed(os.path.join(P, "hats", f"{n}.png"))[:, :24]
        flat = np.zeros((28, 24, 4), np.uint8)
        flat[a != 0] = (40, 30, 50, 255)
        put(Image.fromarray(flat), 420 + i * 30, y + 24, 1)
        put(Image.fromarray(flat), 560 + i * 90, y + 4, 3)
    y += 100
    dr.text((8, y), "Dyed: the same pictures, other cloth colours", fill="white")
    for i, (n, c) in enumerate([("wide-leather-hat", "#3f8a5a"), ("tailored-tricorn", "#a83a3a"), ("jesters-cap", "#3a78b8"),
                                ("lantern-hood", "#5a7a4a"), ("stripe-shirt", "#b84a3a"), ("rose-vest", "#4a8a6a"), ("cream-breeches", "#6a5a9a")]):
        if have(n):
            put(grounded(worn(n, "human-m", 0, 0, c)), 8 + i * 76, y + 14, 2)
    dr.text((560, y), "Approved today: the one shared hat, and our icons", fill="white")
    for d in range(3):
        put(grounded(old_hat("human-m", d)), 560 + d * 52, y + 14, 2)
    for i, n in enumerate(["warrior-ring", "ember-boots", "padded-boots", "magnet-ring"]):
        put(Image.open(os.path.join(SRC, "icons-wear", f"icon-forge-{n}.png")).convert("RGBA").crop((0, 0, 16, 16)), 730 + i * 60, y + 40, 3)
    im = im.crop((0, 0, 1000, y + 104))
    im.convert("RGB").save(os.path.join(OUT, "clothes-first.png"))
    frames = []
    for f in range(4):
        g = Image.new("RGBA", (3 * 100, 2 * 164), GRASS)
        for i, n in enumerate([p for p in ("jesters-cap", "lantern-hood", "cream-breeches") if have(p)]):
            for d in range(2):
                g.alpha_composite(zoom(grounded(worn(n, "human-m", d, f)), 4), (i * 100, d * 164))
        frames.append(g.convert("P"))
    frames[0].save(os.path.join(OUT, "clothes-first-walk.gif"), save_all=True, append_images=frames[1:], duration=150, loop=0)


if __name__ == "__main__":
    main()
