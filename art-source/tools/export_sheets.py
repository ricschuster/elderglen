#!/usr/bin/env python3
"""export_sheets: packs source pictures into a sprite sheet with headless Aseprite.

Writes three files per sheet into art-source/build/ (git ignored, a staging area; the
game will read art/<family>/, note 115):

  <sheet>.png         indexed PNG on the shared palette, a grid of fixed cells, 16 to a
                      row, filled left to right, each picture bottom centre in its cell
  <sheet>.json        the note 115 name file: { "cell": [w, h], "names": [...] }
  <sheet>.atlas.json  Aseprite's JSON array data, which Phaser loads directly with
                      this.load.atlas(key, "<sheet>.png", "<sheet>.atlas.json")

Frame names are the source file names without extension (tree.png gives "tree"); name a
file after the texture key the game asks for. Sources are indexed PNGs or layered
.aseprite files (visible layers are flattened). With no sources given, the sheet is
"objects" from art-source/objects/: every PNG except zoomed renders (-4x) and working
layers (-mass, -wood), plus any .aseprite with no PNG beside it.

  python3 art-source/tools/export_sheets.py                 # the objects sheet
  python3 art-source/tools/export_sheets.py --sheet demo a.aseprite b.png
  python3 art-source/tools/export_sheets.py --flatten tree.aseprite   # writes tree.png

Aseprite runs headless only (-b); its window never opens.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
GPL = os.path.join(ART, "palette", "elderglen.gpl")
BUILD = os.path.join(ART, "build")
WORKING = ("-mass", "-wood")  # working layers beside an object, not pictures of their own
COLUMNS = 16  # note 115: 16 cells to a row


def aseprite():
    exe = shutil.which("aseprite") or os.path.expanduser("~/Apps/aseprite/build/bin/aseprite")
    if not os.path.exists(exe):
        sys.exit("aseprite not found on PATH or at ~/Apps/aseprite/build/bin/aseprite")
    return exe


def run(args):
    r = subprocess.run([aseprite(), "-b", *args], capture_output=True, text=True)
    if r.returncode or "error" in (r.stderr + r.stdout).lower():
        sys.exit(f"aseprite failed:\n{r.stdout}{r.stderr}")
    return r.stdout


def default_sources():
    d = os.path.join(ART, "objects")
    names = sorted(os.listdir(d))
    out = []
    for n in names:
        stem, ext = os.path.splitext(n)
        if ext not in (".png", ".aseprite") or re.search(r"-\d+x$", stem) or stem.endswith(WORKING):
            continue
        path = os.path.join(d, n)
        if ext == ".aseprite":
            png = os.path.join(d, stem + ".png")
            if os.path.exists(png):
                if os.path.getmtime(path) > os.path.getmtime(png):
                    print(f"warning: {stem}.aseprite is newer than {stem}.png; the PNG is "
                          f"exported. Run --flatten objects/{n} to update it")
                continue
        out.append(path)
    return out


def flatten(src):
    """A layered .aseprite to the indexed PNG beside it (visible layers merged)."""
    png = os.path.splitext(src)[0] + ".png"
    run([src, "--save-as", png])
    sys.path.insert(0, HERE)
    import px  # noqa: E402
    faults = [f for f in px.palette_drift(png) if not f.startswith("older palette")]
    if faults:
        sys.exit(f"{png}: palette drift after flatten: {faults[0]}")
    print(f"wrote {png}")


def export(sheet, sources, cell, fmt):
    names = [os.path.splitext(os.path.basename(s))[0] for s in sources]
    dupes = {n for n in names if names.count(n) > 1}
    if dupes:
        sys.exit(f"duplicate frame names: {', '.join(sorted(dupes))}")
    os.makedirs(BUILD, exist_ok=True)
    png = os.path.join(BUILD, sheet + ".png")
    atlas = os.path.join(BUILD, sheet + ".atlas.json")
    with tempfile.TemporaryDirectory() as d:
        packed = os.path.join(d, sheet + ".aseprite")
        msg = run(["--script-param", "sources=" + ";".join(os.path.abspath(s) for s in sources),
                   "--script-param", "names=" + ";".join(names),
                   "--script-param", "gpl=" + GPL,
                   "--script-param", "cell=" + cell,
                   "--script-param", "out=" + packed,
                   "--script", os.path.join(HERE, "sheet.lua")])
        print(msg.strip())
        run([packed, "--sheet", png, "--data", atlas,
             "--format", "json-array" if fmt == "array" else "json-hash",
             "--sheet-type", "rows", "--sheet-columns", str(COLUMNS),
             "--filename-format", "{tag}", "--list-tags"])
    with open(atlas) as f:
        data = json.load(f)
    data["meta"]["image"] = os.path.basename(png)  # relative, as Phaser expects
    with open(atlas, "w") as f:
        json.dump(data, f, indent=1)
        f.write("\n")
    frames = data["frames"]
    got = [fr["filename"] for fr in frames] if isinstance(frames, list) else list(frames)
    if got != names:
        sys.exit(f"atlas frames {got} do not match the sources {names}")
    first = frames[0] if isinstance(frames, list) else frames[got[0]]
    cw, ch = first["sourceSize"]["w"], first["sourceSize"]["h"]
    with open(os.path.join(BUILD, sheet + ".json"), "w") as f:
        json.dump({"cell": [cw, ch], "names": names}, f, indent=1)
        f.write("\n")
    # The palette must survive: the sheet is indexed and matches the .gpl by index.
    sys.path.insert(0, HERE)
    import px  # noqa: E402
    faults = px.palette_drift(png)
    status = "indexed, palette matches by index" if not faults else "PALETTE: " + faults[0]
    print(f"wrote {os.path.relpath(png, ART)} ({len(names)} cells of {cw}x{ch}; {status}), "
          f"{sheet}.json, {sheet}.atlas.json")
    if faults:
        sys.exit(1)


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("sources", nargs="*", help="PNG or .aseprite files (default: objects/)")
    p.add_argument("--sheet", default="objects", help="sheet name (default objects)")
    p.add_argument("--cell", default="auto", help="WxH, or auto: the largest picture "
                   "rounded up to 16 (default)")
    p.add_argument("--format", choices=("array", "hash"), default="array",
                   help="Aseprite JSON data layout; Phaser's load.atlas reads both")
    p.add_argument("--flatten", metavar="ASEPRITE", help="write the PNG beside a layered "
                   ".aseprite file and stop")
    a = p.parse_args()
    if a.flatten:
        flatten(a.flatten)
        return
    sources = a.sources or default_sources()
    if not sources:
        sys.exit("no sources")
    export(a.sheet, sources, a.cell, a.format)


if __name__ == "__main__":
    main()
