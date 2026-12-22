"""N3f (note 142): the mine's entrance hall before and after its hand draw round.

    python3 art-source/interiors/dwarf/review_n3f.py [--before REF]

The room as the game composes it (`review_n3b.py`), empty, at 3x and 1x, before (pieces and plan from git, default
`68aa6f9f`) and after; then each changed piece at 8x. Writes `art-source/build/review/n3f-mine-hall.png`.
"""
import copy
import importlib.util
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("rn3b", os.path.join(HERE, "review_n3b.py"))
b = importlib.util.module_from_spec(_s)
_s.loader.exec_module(b)
CHANGED = ["mine-lift", "mine-stairs", "trainer-bench", "ore-cart", "practice-dummy", "pick-peg", "prop-set",
           "side-sill", "floor-slab-a", "floor-slab-b", "beam-lantern"]


def git(ref, rel):
    r = subprocess.run(["git", "show", f"{ref}:{rel}"], cwd=b.ROOT, capture_output=True)
    return r.stdout if r.returncode == 0 else None


def old_pictures(ref):
    out = {}
    with tempfile.TemporaryDirectory() as d:
        for n in CHANGED:
            raw = git(ref, f"art-source/interiors/dwarf/{n}.png")
            if raw:
                p = os.path.join(d, n + ".png")
                with open(p, "wb") as f:
                    f.write(raw)
                out[b.PRE + n] = b.indexed(p).copy()
    return out


def on_floor(p):
    g = Image.new("RGBA", p.size, (138, 120, 112, 255))
    g.alpha_composite(p)
    return g


def main():
    ref = sys.argv[sys.argv.index("--before") + 1] if "--before" in sys.argv else "68aa6f9f"
    v3a = b.mod("rv3a", os.path.join(b.BR, "review_v3a.py"))
    pics = v3a.load_v2().pictures()
    v3a.MAPS = ["mine"]
    new = v3a.dumps()["mine"]
    was = copy.deepcopy(new)
    was["builtins"] = json.loads(git(ref, "src/content/interior-rooms.json"))["maps"]["mine"]["builtins"]
    old = old_pictures(ref)
    a, z = b.game(was, {**pics, **old}), b.game(new, pics)
    rows = [[("before (3x)", b.zoom(a, 3)), ("after (3x)", b.zoom(z, 3))], [("before (1x)", a), ("after (1x)", z)]]
    row, x = [], 0
    for n in CHANGED:
        k = b.PRE + n
        ps = [on_floor(b.zoom(p, 8)) for p in (old.get(k), pics[k]) if p]
        im = Image.new("RGBA", (sum(p.width + 8 for p in ps), ps[0].height), b.WALL)
        at = 0
        for p in ps:
            im.paste(p, (at, 0))
            at += p.width + 8
        if x + im.width > 1700:
            rows.append(row)
            row, x = [], 0
        row.append((n + (" (before, after)" if k in old else " (new)"), im))
        x += im.width + 16
    rows.append(row)
    w = 16 + max(sum(p.width + 16 for _, p in r) for r in rows)
    out = Image.new("RGBA", (w, 16 + sum(max(p.height for _, p in r) + 32 for r in rows)), b.WALL)
    d = ImageDraw.Draw(out)
    y = 16
    for r in rows:
        x = 16
        for n, p in r:
            d.text((x, y), n, fill=b.INK)
            out.alpha_composite(p, (x, y + 16))
            x += p.width + 16
        y += max(p.height for _, p in r) + 32
    os.makedirs(b.OUT, exist_ok=True)
    out.save(os.path.join(b.OUT, "n3f-mine-hall.png"))
    print("wrote art-source/build/review/n3f-mine-hall.png", out.size)


if __name__ == "__main__":
    main()
