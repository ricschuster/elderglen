"""N1g (note 142): the forest farmstead's inside after the hand draw round.

    python3 art-source/interiors/brimmer/review_n1g.py [REV]

The whole map at 3x as `review_n1f.py` composes it, a human and a Brimmer in it, an approved burrow beside it;
below, each changed piece at 6x before (as drawn at REV, the N1f commit by default) and after, and the new
pieces. Writes `art-source/build/review/n1g-farmstead.png`.
"""
import importlib.util
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "art-source", "build", "review", "n1g-farmstead.png")
CHANGED = ["halter-rack", "hay-barrow", "keepers-hearth", "egg-basket", "milk-churns", "keepers-counter", "byre-sill"]
ADDED = ["byre-post", "hearth-bench", "dairy-shelf", "hay-trusses", "straw-drift"]


def mod(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


f = mod("rn1f", os.path.join(HERE, "review_n1f.py"))
px, INK, WALL, PZ = f.hand.px, f.INK, f.WALL, f.PZ


def picture(path):
    im = Image.fromarray(px.to_rgba(px.read_indexed(path), px.variant_palette("home")), "RGBA")
    ground = Image.new("RGBA", im.size, (190, 135, 105, 255))
    ground.alpha_composite(im)
    return f.zoom(ground, PZ)


def before(name, rev, folder):
    path = os.path.join(folder, name + ".png")
    data = subprocess.run(["git", "show", f"{rev}:art-source/interiors/brimmer/{name}.png"], cwd=ROOT, check=True,
                          capture_output=True).stdout
    with open(path, "wb") as h:
        h.write(data)
    return picture(path)


def main():
    rev = sys.argv[1] if len(sys.argv) > 1 else "70d44f68"
    f.hand.NAMES = ["feed-sacks", "pump-trough"]  # left as they were; the changed ones come below
    f.OUT = OUT
    f.main()
    top = Image.open(OUT).convert("RGBA")
    pad, lab = 16, 16
    with tempfile.TemporaryDirectory() as d:
        items = [(n + ": before, after", [before(n, rev, d), picture(os.path.join(HERE, n + ".png"))]) for n in CHANGED]
    items += [(n + ": new", [picture(os.path.join(HERE, n + ".png"))]) for n in ADDED]
    lines, x, line = [], pad, []
    for label, ims in items:
        w = max(sum(i.width + 6 for i in ims), len(label) * 7)
        if x + w + pad > top.width:
            lines.append(line)
            x, line = pad, []
        line.append((x, label, ims))
        x += w + pad
    lines.append(line)
    heights = [lab + max(i.height for _, _, ims in r for i in ims) + pad for r in lines]
    out = Image.new("RGBA", (top.width, top.height + sum(heights)), WALL)
    out.alpha_composite(top)
    draw = ImageDraw.Draw(out)
    y = top.height
    for r, h in zip(lines, heights):
        for x, label, ims in r:
            draw.text((x, y), label, fill=INK)
            for i in ims:
                out.alpha_composite(i, (x, y + h - pad - i.height))
                x += i.width + 6
        y += h
    out.save(OUT)
    print(f"wrote {os.path.relpath(OUT, ROOT)} {out.size}")


if __name__ == "__main__":
    main()
