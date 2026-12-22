"""N1d (note 142): the fisher pieces after the hand draw round, in their rooms and beside their N1b state.

    python3 art-source/interiors/brimmer/review_n1d.py

Top: the N1a review layout (`review_n1a.py`: hut, loft and the approved burrow at 3x, a human and a Brimmer
in each; its own 6x row is cut off). Below: each piece before (N1b, at `BEFORE`) and after at 6x, in the
game's `home` colours. Writes `art-source/build/review/n1d-fisher.png`.
"""
import importlib.util
import io
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "art-source", "build", "review", "n1d-fisher.png")
BEFORE = "9e93b712"

spec = importlib.util.spec_from_file_location("rn1a", os.path.join(HERE, "review_n1a.py"))
n1a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(n1a)
px = n1a.fisher.px


def picture(a):
    im = Image.fromarray(px.to_rgba(a, px.variant_palette("home")), "RGBA")
    ground = Image.new("RGBA", im.size, (150, 120, 90, 255))
    ground.alpha_composite(im)
    return ground.resize((im.width * n1a.PZ, im.height * n1a.PZ), Image.NEAREST)


def seed_of(name):
    name = {"net-tub": "net-post"}.get(name, name)  # the net tub took its place in N1e
    rel = os.path.relpath(os.path.join(HERE, name + ".png"), ROOT)
    data = subprocess.run(["git", "show", f"{BEFORE}:{rel}"], cwd=ROOT, check=True, capture_output=True).stdout
    return np.array(Image.open(io.BytesIO(data)))


def main():
    n1a.OUT = OUT
    n1a.main()
    full = Image.open(OUT).convert("RGBA")
    pad, lab = 16, 16
    names = n1a.fisher.NAMES
    after = n1a.fisher.load()
    pairs = [(n, picture(seed_of(n)), picture(after[n])) for n in names]
    tallest = max(p.height for _, p, _ in pairs)
    # the rooms keep the top of the N1a sheet; its row of single pieces is the last `tallest + lab + pad`
    rooms = full.crop((0, 0, full.width, full.height - tallest - lab - pad))
    rows, x, row = [], pad, []
    for n, old, new in pairs:
        w = old.width + new.width + pad // 2
        if x + w + pad > rooms.width and row:
            rows.append(row)
            x, row = pad, []
        row.append((x, n, old, new))
        x += w + pad * 2
    rows.append(row)
    heights = [lab + max(p.height for _, _, p, _ in r) + pad for r in rows]
    out = Image.new("RGBA", (rooms.width, rooms.height + sum(heights) + pad), (50, 46, 44, 255))
    out.alpha_composite(rooms, (0, 0))
    d = ImageDraw.Draw(out)
    y = rooms.height
    for r, h in zip(rows, heights):
        for x, n, old, new in r:
            d.text((x, y), n + ": before, after", fill=(235, 225, 205, 255))
            out.alpha_composite(old, (x, y + h - pad - old.height))
            out.alpha_composite(new, (x + old.width + pad // 2, y + h - pad - new.height))
        y += h
    out.save(OUT)
    print(f"wrote {os.path.relpath(OUT, ROOT)} {out.size}")


if __name__ == "__main__":
    main()
