"""N4c (note 142): the hermit's tower before and after its review round.

    python3 art-source/interiors/wizard/review_n4c.py

Before is the state of commit 56826bb2, read from git. Both at 3x and at 1x, then every changed piece at 8x, before
above after. Writes `art-source/build/review/n4c-tower.png`.
"""
import importlib.util
import json
import os
import subprocess
import tempfile

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("rn4b", os.path.join(HERE, "review_n4b.py"))
r = importlib.util.module_from_spec(_s)
_s.loader.exec_module(r)
b, REV = r.b, "56826bb2"


def show(path):
    return subprocess.run(["git", "show", f"{REV}:{path}"], cwd=r.ROOT, capture_output=True, check=True).stdout


def plan(text):
    return json.loads(text)["maps"]["hermit-tower"]["builtins"]


def main():
    rel = os.path.relpath(HERE, r.ROOT)
    rooms = os.path.join("src", "content", "interior-rooms.json")
    after = r.tower(plan(open(os.path.join(r.ROOT, rooms)).read()), [])
    new = {n: r.pic(n) for n in r.hand.PIECES}
    with tempfile.TemporaryDirectory() as old_dir:
        names = subprocess.run(["git", "ls-tree", "--name-only", REV, rel + "/"], cwd=r.ROOT, capture_output=True, text=True, check=True)
        for f in names.stdout.split():
            if f.endswith(".png"):
                open(os.path.join(old_dir, os.path.basename(f)), "wb").write(show(f))
        r.HERE = old_dir
        before = r.tower(plan(show(rooms)), [])
        old = {n: r.pic(n) for n in new if os.path.exists(os.path.join(old_dir, n + ".png"))}
    out = Image.new("RGBA", (368 * 8 + 80, 30 + 576 * 3 + 2600), b.WALL)
    d = ImageDraw.Draw(out)
    x = 16
    for name, im, z in (("before (3x)", before, 3), ("after (3x)", after, 3), ("before (1x)", before, 1), ("after (1x)", after, 1)):
        d.text((x, 10), name, fill=b.INK)
        out.alpha_composite(b.zoom(im, z), (x, 28))
        x += 368 * z + 16
    x, y, high = 16, 28 + 576 * 3 + 30, 0
    for n, p in new.items():
        if n in old and old[n].tobytes() == p.tobytes():
            continue
        w, h = p.width * 8, p.height * 8
        if x + w > out.width:
            x, y, high = 16, y + high + 30, 0
        d.text((x, y - 13), n + ("" if n in old else " (new)"), fill=b.INK)
        for i, q in enumerate((old.get(n), p)):
            if q:
                g = Image.new("RGBA", (w, h), (138, 120, 112, 255))
                g.alpha_composite(b.zoom(q, 8))
                out.alpha_composite(g, (x, y + i * (h + 6)))
        x, high = x + w + 14, max(high, h * 2 + 6)
    out.crop((0, 0, out.width, y + high + 16)).save(os.path.join(b.OUT, "n4c-tower.png"))
    print("wrote art-source/build/review/n4c-tower.png")


if __name__ == "__main__":
    main()
