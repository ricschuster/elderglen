"""Review sheets for the heart gifts: each picture labelled, enlarged and at game size, with
approved icons for comparison. Writes art-source/build/review/gifts-{keepsakes,ribbons}.png.
    python3 art-source/gifts/review.py [keepsakes|ribbons]
"""
import glob
import json
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
from gift_common import px  # noqa: E402

OUT = os.path.join(ROOT, "art-source", "build", "review")
SLOT = (232, 200, 150, 255)
APPROVED = [("items-misc", "icon-good-bouquet"), ("items-misc", "icon-good-old-tools"),
            ("items-misc", "icon-good-hush-lantern"), ("items-misc", "icon-good-rolling-pin"),
            ("items-misc", "icon-good-candle"), ("items-materials", "icon-good-wool")]


def approved(sheet, key):
    with open(os.path.join(ROOT, "art", "items", sheet + ".json")) as f:
        names = json.load(f)["names"]
    im = Image.open(os.path.join(ROOT, "art", "items", sheet + ".png")).convert("RGBA")
    if key not in names:
        return None
    n = names.index(key)
    cols = im.width // 16
    return im.crop(((n % cols) * 16, n // cols * 16, (n % cols) * 16 + 16, n // cols * 16 + 16))


def review(kind, prefix, names):
    pal = px.variant_palette("home")
    pics = []
    for p in sorted(glob.glob(os.path.join(HERE, prefix + "-*.png"))):
        who = os.path.basename(p)[len(prefix) + 1:].rsplit("-", 1)[0]
        im = Image.fromarray(px.to_rgba(px.read_indexed(p), pal), "RGBA")
        pics.append((f"{who}: {names[who]}", im))
    pics += [("approved " + k.replace("icon-good-", ""), a) for s, k in APPROVED
             if (a := approved(s, k)) is not None]
    per, cw, ch = 6, 190, 124
    rows = (len(pics) + per - 1) // per
    sheet = Image.new("RGBA", (per * cw, rows * ch + 90), SLOT)
    d = ImageDraw.Draw(sheet)
    for k, (label, im) in enumerate(pics):
        x, y = (k % per) * cw, (k // per) * ch
        sheet.alpha_composite(im.resize((96, 96), Image.NEAREST), (x + 8, y + 6))
        sheet.alpha_composite(im.resize((32, 32), Image.NEAREST), (x + 120, y + 30))
        sheet.alpha_composite(im, (x + 162, y + 38))
        d.text((x + 6, y + 108), label[:31], fill=(40, 20, 10))
    d.text((6, rows * ch + 6), "game size (2x), all in a row", fill=(40, 20, 10))
    for k, (_, im) in enumerate(pics):
        sheet.alpha_composite(im.resize((32, 32), Image.NEAREST),
                              (6 + (k % 30) * 36, rows * ch + 20 + (k // 30) * 36))
    if kind == "ribbons":
        sheet = with_worn(sheet, names)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"gifts-{kind}.png")
    sheet.save(path)
    print(path)


def with_worn(sheet, names):
    """A strip under the sheet: the worn hat of each ribbon, as src/scenes/art-ribbons.ts paints it."""
    with open(os.path.join(ROOT, "src", "content", "hats.json")) as f:
        colours = {d["id"][:-7]: d["color"] for d in json.load(f)
                   if d["id"].endswith("-ribbon") and d["id"] != "parade-ribbon"}
    hat = Image.open(os.path.join(ROOT, "art", "people", "human-m", "people-human-m-hat.png"))
    hat = hat.convert("RGBA").crop((0, 0, 16, 36))
    top = hat.getbbox()[1]
    hat = hat.crop((0, top, 16, top + 9))
    per, cw, ch = 10, 114, 76
    out = Image.new("RGBA", (sheet.width, sheet.height + 20 + 3 * ch), SLOT)
    out.alpha_composite(sheet)
    d = ImageDraw.Draw(out)
    d.text((6, sheet.height + 4), "worn: the straw hat, band recoloured (6x)", fill=(40, 20, 10))
    for k, who in enumerate(w for w in sorted(names) if w in colours):
        rgb = [int(colours[who][i:i + 2], 16) for i in (1, 3, 5)]
        dark = [round(v + (t - v) * 0.22) for v, t in zip(rgb, (26, 16, 32))]
        swap = {(107, 15, 43): tuple(dark), (148, 27, 47): tuple(rgb)}
        worn = hat.copy()
        worn.putdata([(*swap.get(p[:3], p[:3]), p[3]) for p in hat.get_flattened_data()])
        x, y = (k % per) * cw, sheet.height + 20 + (k // per) * ch
        out.alpha_composite(worn.resize((96, 54), Image.NEAREST), (x + 8, y))
        d.text((x + 8, y + 58), who, fill=(40, 20, 10))
    return out


def main():
    with open(os.path.join(ROOT, "src", "content", "furniture.json")) as f:
        tokens = {d["id"][:-6]: d["name"] for d in json.load(f) if d["id"].endswith("-token")}
    with open(os.path.join(ROOT, "src", "content", "hats.json")) as f:
        ribbons = {d["id"][:-7]: d["name"] for d in json.load(f) if d["id"].endswith("-ribbon") and d["id"] != "parade-ribbon"}
    which = sys.argv[1:] or ["keepsakes", "ribbons"]
    if "keepsakes" in which:
        review("keepsakes", "furniture", tokens)
    if "ribbons" in which:
        review("ribbons", "icon", ribbons)


if __name__ == "__main__":
    main()
