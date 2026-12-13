"""FW1 (note 130): pack the furniture pictures into game sheets.

Reads every `art-source/furniture/<style>/<id>-<rot>.png` and `<id>-<rot>-lit.png` (rot 0 to 3) and writes

    art/placed/furniture-<W>x<H>.png/.json    one sheet per picture size, cells named `<id>-<rot>[-lit]`

Safe to run again: the sheets it wrote before are replaced, and a size with no pictures any more has
its old sheet removed. With no source pictures it writes nothing (and removes nothing but stale
`furniture-<W>x<H>` sheets). For a test, point `FURNITURE_SRC` at another folder of the same layout.

    python3 art-source/furniture/export.py
"""
import glob
import json
import os
import re

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.environ.get("FURNITURE_SRC", HERE)
PLACED = os.path.join(ROOT, "art", "placed")
COLS = 10
NAME = re.compile(r"^(?P<id>.+)-(?P<rot>[0-3])(?P<lit>-lit)?\.png$")
SHEET = re.compile(r"^furniture-\d+x\d+\.(png|json)$")



def prettier_json(w, h, names):
    """The sheet index in Prettier's JSON layout (arrays inline when they fit 80 columns)."""
    inline = "  \"names\": [" + ", ".join(json.dumps(n) for n in names) + "]"
    if len(inline) <= 80:
        body = inline
    else:
        body = "  \"names\": [\n" + ",\n".join("    " + json.dumps(n) for n in names) + "\n  ]"
    return "{\n  \"cell\": [%d, %d],\n%s\n}\n" % (w, h, body)

def main():
    groups = {}
    seen = {}
    for path in sorted(glob.glob(os.path.join(SRC, "*", "*.png"))):
        base = os.path.basename(path)
        m = NAME.match(base)
        if not m:
            print("skipped (name is not <id>-<rot>[-lit].png):", path)
            continue
        name = base[:-4]
        if name in seen:
            raise SystemExit(f"duplicate picture {name}: {seen[name]} and {path}")
        seen[name] = path
        im = Image.open(path).convert("RGBA")
        groups.setdefault(im.size, []).append((name, im))

    written = set()
    for (w, h), items in sorted(groups.items()):
        items.sort(key=lambda t: t[0])
        cols = min(COLS, len(items))
        rows = -(-len(items) // cols)
        sheet = Image.new("RGBA", (cols * w, rows * h), (0, 0, 0, 0))
        for i, (_, im) in enumerate(items):
            sheet.paste(im, ((i % cols) * w, (i // cols) * h))
        stem = f"furniture-{w}x{h}"
        sheet.save(os.path.join(PLACED, stem + ".png"))
        with open(os.path.join(PLACED, stem + ".json"), "w") as f:
            f.write(prettier_json(w, h, [n for n, _ in items]))
        written.update({stem + ".png", stem + ".json"})
        print(stem, sheet.size, len(items))

    for old in sorted(os.listdir(PLACED)):
        if SHEET.match(old) and old not in written:
            os.remove(os.path.join(PLACED, old))
            print("removed stale", old)
    if not groups:
        print("no furniture pictures found, nothing written")


if __name__ == "__main__":
    main()
