"""IR15b review (note 115): the 17 person-height machines of art/placed/placed-machines-tall.png.

Rows: the 17 before (the sheet at git `HEAD`, or `--ref=<commit>`) and after at 3x on the farm
green; the after row on a shed floor brown; five machines beside the player (the player crop from
art-source/build/review/ir15b1-farm.png, brought to the same 3x) and three machines with
`machine-ready` lifted 16 px over them; then the 17 at 1x on grass beside a row of the redrawn tool
icons at 1x. Writes art-source/build/review/ir15b2-machines-3x.png (or `--out=<name.png>`).

    python3 art-source/placed-machines/redraw/review_ir15b.py [--ref=<commit>] [--out=<name.png>]
"""
import io
import json
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TALL = "art/placed/placed-machines-tall.png"
SMALL = "art/placed/placed-machines.png"
REVIEW = os.path.join(ROOT, "art-source", "build", "review")
GRASS = (120, 140, 70, 255)
FLOOR = (110, 80, 55, 255)
Z = 3
GAP = 6
ARGS = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
REF = ARGS.get("ref", "HEAD")
OUTNAME = ARGS.get("out", "ir15b2-machines-3x.png")


def cells(img, meta):
    cw, ch = meta["cell"]
    cols = img.width // cw
    return {n: img.crop(((k % cols) * cw, (k // cols) * ch, (k % cols) * cw + cw, (k // cols) * ch + ch))
            for k, n in enumerate(meta["names"])}


def load(path):
    with open(os.path.join(ROOT, path.replace(".png", ".json"))) as f:
        return json.load(f)


def z(img, k=Z):
    return img.resize((img.width * k, img.height * k), Image.NEAREST)


def strip(pics, bg, k=Z, gap=GAP):
    w = sum(p.width * k + gap for p in pics) + gap
    h = max(p.height for p in pics) * k + 2 * gap
    out = Image.new("RGBA", (w, h), bg)
    x = gap
    for p in pics:
        out.alpha_composite(z(p, k), (x, h - gap - p.height * k))
        x += p.width * k + gap
    return out


def main():
    meta = load(TALL)
    names = meta["names"]
    before = cells(Image.open(io.BytesIO(subprocess.check_output(
        ["git", "-C", ROOT, "show", f"{REF}:{TALL}"]))).convert("RGBA"), meta)
    after = cells(Image.open(os.path.join(ROOT, TALL)).convert("RGBA"), meta)
    small = cells(Image.open(os.path.join(ROOT, SMALL)).convert("RGBA"), load(SMALL))
    rows = [strip([before[n] for n in names], GRASS), strip([after[n] for n in names], GRASS),
            strip([after[n] for n in names], FLOOR)]

    # five machines beside the player, then three with the ready mark lifted 16 px
    farm = Image.open(os.path.join(REVIEW, "ir15b1-farm.png")).convert("RGBA")
    person = farm.crop((72, 30, 168, 222)).resize((16, 32), Image.NEAREST)
    side = [person] + [after[n] for n in ("machine-keg", "machine-furnace", "machine-loom",
                                          "machine-bee-house", "machine-worm-bin")]
    ready = []
    for n in ("machine-keg", "machine-preserves-jar", "machine-cheese-press"):
        c = after[n].copy()
        c.alpha_composite(small["machine-ready"], (0, 0))
        ready.append(c)
    rows.append(strip(side + [Image.new("RGBA", (16, 32))] + ready, GRASS))

    # the 17 at 1x beside the redrawn tool icons at 1x (shown at 1x, then the same at 2x)
    tools = Image.open(os.path.join(ROOT, "art", "items", "items-tools.png")).convert("RGBA")
    icons = [tools.crop((k * 16, 0, k * 16 + 16, 16)) for k in range(min(10, tools.width // 16))]
    one = [after[n] for n in names] + [Image.new("RGBA", (8, 32))] + icons
    rows.append(strip(one, GRASS, k=1, gap=2))
    rows.append(strip(one, GRASS, k=2, gap=4))

    w = max(r.width for r in rows)
    out = Image.new("RGBA", (w, sum(r.height for r in rows) + 4 * len(rows)), (40, 40, 40, 255))
    y = 0
    for r in rows:
        out.alpha_composite(r, (0, y))
        y += r.height + 4
    path = os.path.join(REVIEW, OUTNAME)
    out.convert("RGB").save(path)
    print("wrote", path)


if __name__ == "__main__":
    main()
