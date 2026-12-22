"""N3c (note 142): Korvi's forge after its hand draw round, with before and after of each changed piece.

    python3 art-source/interiors/dwarf/review_n3c.py [--before REF]

Uses `review_n3b.py`'s drawing of the picker's cells. The whole map at 3x with a human, a Brimmer and Korvi, the
approved library beside it, a night stand in, then each changed picture before (from git, default `f4388890`)
and after at 5x, with the 1x between. The game draws no leaf on a gated doorway, so the nook's opening looks
the same shut and open. Writes `art-source/build/review/n3c-forge.png`.
"""
import importlib.util
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("rn3b", os.path.join(HERE, "review_n3b.py"))
b = importlib.util.module_from_spec(_s)
_s.loader.exec_module(b)
TS, PRE, INK, WALL = b.TS, b.PRE, b.INK, b.WALL
CHANGED = ["quench-trough", "nook-table", "smith-bench", "bed-korvi", "coal-bunker", "anvil-block", "tool-wall",
           "furnace-lit", "mat-worn-long", "face-join-l", "face-rock", "rough-a", "rough-b", "rough-c", "rough-d",
           "mat-worn", "nook-sill", "first-hammer"]


def picture(folder, n):
    """A piece from a folder of indexed PNGs (the six rock strips as one wall), or None."""
    names = [f"face-rock-{i}" for i in range(6)] if n == "face-rock" else [n]
    if not all(os.path.exists(os.path.join(folder, m + ".png")) for m in names):
        return None
    ps = [b.indexed(os.path.join(folder, m + ".png")) for m in names]
    out = Image.new("RGBA", (sum(p.width for p in ps), ps[0].height))
    x = 0
    for p in ps:
        out.alpha_composite(p, (x, 0))
        x += p.width
    return out


def before(folder, ref):
    rel = os.path.relpath(HERE, b.ROOT)
    for n in CHANGED:
        for m in [f"face-rock-{i}" for i in range(6)] if n == "face-rock" else [n]:
            r = subprocess.run(["git", "show", f"{ref}:{rel}/{m}.png"], cwd=b.ROOT, capture_output=True)
            if r.returncode == 0:
                with open(os.path.join(folder, m + ".png"), "wb") as f:
                    f.write(r.stdout)


def on_floor(p):
    g = Image.new("RGBA", p.size, (138, 120, 112, 255))
    g.alpha_composite(p)
    return g


def main():
    ref = sys.argv[sys.argv.index("--before") + 1] if "--before" in sys.argv else "f4388890"
    v3a = b.mod("rv3a", os.path.join(b.BR, "review_v3a.py"))
    pics = v3a.load_v2().pictures()
    v3a.MAPS = ["forge", "library"]
    data = v3a.dumps()
    hair = ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots", "hair-short-front"]
    people = {"human": b.kf.person("human-m", hair), "korvi": b.korvi(),
              "brimmer": b.kf.person("halfling-m", [h.replace("hair-", "hair-curls-") for h in hair])}
    forge = b.game(data["forge"], pics)
    for who, x, row in (("korvi", 4, 11), ("human", 4, 13), ("brimmer", 8, 14), ("human", 14, 9)):
        b.stand(forge, people[who], x, row)
        if who == "korvi":  # Korvi stands behind the counter
            forge.alpha_composite(pics[PRE + "smith-counter"], (3 * TS, 11 * TS))
    library = b.game(data["library"], pics)
    b.stand(library, people["human"], 19, 27)
    library = library.crop((5 * TS, 16 * TS, 28 * TS, 34 * TS))
    lights = [(14 * TS + 2, 7 * TS, 88), (8 * TS, 8 * TS, 40), (10 * TS, 8 * TS, 40), (5.5 * TS, 2 * TS, 44),
              (17.5 * TS, 6 * TS, 34)]
    big, lib, dark = b.zoom(forge, 3), b.zoom(library, 2), b.zoom(b.night(forge, lights), 2)
    pad, lab = 16, 16
    x1 = pad * 2 + big.width
    wide = x1 + max(lib.width, dark.width) + pad
    top = pad + max(big.height + lab, lib.height + dark.height + 2 * lab + pad) + pad
    cells = []
    with tempfile.TemporaryDirectory() as d:
        before(d, ref)
        for n in CHANGED:
            old, new = picture(d, n), picture(HERE, n)
            if n == "mat-worn":
                new = None
            z = 3 if n == "face-rock" else 5
            parts = [on_floor(b.zoom(old, z)) if old else None, on_floor(new) if new else None,
                     on_floor(b.zoom(new, z)) if new else None]
            cells.append((n + (" (new)" if not old else " (dropped)" if not new else ""), [p for p in parts if p]))
    lines, ln, x = [], [], pad
    for n, ps in cells:
        w = max(sum(p.width + 6 for p in ps), len(n) * 7)
        if x + w + pad > wide:
            lines.append(ln)
            ln, x = [], pad
        ln.append((x, n, ps))
        x += w + pad
    lines.append(ln)
    hs = [lab + max(p.height for _, _, ps in r for p in ps) + pad for r in lines]
    out = Image.new("RGBA", (wide, top + lab + sum(hs)), WALL)
    d = ImageDraw.Draw(out)
    for (px_, py), label, im in (((pad, pad), "the forge (3x); the nook's gate has no leaf in the game, shut or open", big),
                                 ((x1, pad), "approved: the library", lib),
                                 ((x1, pad * 2 + lab + lib.height), "night, a stand in for the light map (2x)", dark)):
        d.text((px_, py), label, fill=INK)
        out.alpha_composite(im, (px_, py + lab))
    d.text((pad, top), "changed pieces: before, after at 1x, after", fill=INK)
    y = top + lab
    for r, h in zip(lines, hs):
        for x, n, ps in r:
            d.text((x, y), n, fill=INK)
            for p in ps:
                out.alpha_composite(p, (x, y + h - pad - p.height))
                x += p.width + 6
        y += h
    os.makedirs(b.OUT, exist_ok=True)
    out.save(os.path.join(b.OUT, "n3c-forge.png"))
    print("wrote art-source/build/review/n3c-forge.png", out.size)


if __name__ == "__main__":
    main()
