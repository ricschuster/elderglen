"""I1e (note 133): pack the human cottage set into game sheets.

Reads the hand drawn PNGs of `art-source/interiors/human/` (`seed.load()`) and writes, on the
`home` palette variant as RGBA, 16 cells to a row:

    art/interiors/interior-human-16x16.png/.json   the shell pieces, cut to 16 by 16 cells
    art/interiors/interior-human-16x32.png/.json   the fixtures (counter, sink, larder, weather-glass, stove, fridge, divorce-chest)
    art/interiors/interior-human-32x32.png/.json   the 2 by 2 nursery pieces (crib, child-bed)

The Brimmer set (note 136 V2, `brimmer/*.png`, frozen) packs the same way as `int-brimmer-<piece>`:
`interior-brimmer-16x16` (face strips cut to rows, plank and quarry blocks to ninths, doorway,
passage, step, the named rim pieces of `src/content/interior-rooms.json` drawn by the seed's
`render` on its sample rooms, transparent off the rim, and `int-brimmer-rim`, the swatch of
the timber rim, void and cream rim), `-16x48` (the whole face strips for the vault, shelves,
island, range, larder, child bed), `-16x32` (counters, bins, kitchen strip, stand) and
`-32x48` (display, crates); tall pieces sit on the cell's foot.

The elf set (note 136 V4e, `elf/*.png`, frozen) packs the same way as `int-elf-<piece>`: face strips
cut to rows, board blocks to ninths, doorway, passage, the named rim pieces (the seed's `render`
on its sample room with the ribs left out, transparent off the rim), `int-elf-rim` (the swatch: the
silver rim classes, void, then the rib vine greens) and `void`; the built-ins, the healer hearth and
the elf core set pieces the healer plan places (`furniture/elf/<id>-0.png`), tall pieces on the
cell's foot.

The dwarf set (note 136 V5e, `dwarf/*.png`, frozen) packs as `int-dwarf-<piece>`: face strips cut to
rows plus `<face>-dn-<row>` (the same rows one ramp step down, clear where the strip is the outline,
for the shade a pilaster throws), flag blocks to ninths, doorway, passage, the named rim pieces (the
seed's `render` on its sample room without pilasters, transparent off the rim), `int-dwarf-rim` (the
swatch: the rim classes, void, then the pilaster colours) and `void`; the built-ins and the dwarf core
set pieces the key frame places (`furniture/dwarf/<id>-0.png`) by their own size, tall ones on the foot.

Keys are `int-human-<piece>`; the cellar's stone set (`stone/seed_stone.py`) is `interior-stone-16x16`, keys
`int-stone-<piece>`. A face strip (16 by 48) gives `int-human-face-<kind>-<row>` for
rows 0 (top) to 2; a flag block (48 by 48) gives `int-human-flag-<block>-<i>`, i = row * 3 +
column. `int-human-rim` is a swatch: column c (0 to 5) is the colour of rim class c (the lip,
the inner bevel, the bevel, the lit edge, the outline, void), for cells the rule draws that no
named piece covers (`src/core/interior-shell.ts`).

    python3 art-source/interiors/export.py all      (every set but the farm's, the wizard's, the tent's, the shore's, the greenhouse's, the cave's and the doors'; also rewrites the baked hall)
    python3 art-source/interiors/export.py hall     (only the baked hall, note 136 V6s1)
    python3 art-source/interiors/export.py dwarf    (only the dwarf set with the forge's and the mine hall's pieces, note 142 N3b, N3d)
    python3 art-source/interiors/export.py wizard   (only the hermit's tower, note 142 N4b)
    python3 art-source/interiors/export.py farm     (only the barn and coop set, note 142 N2f)
    python3 art-source/interiors/export.py tent     (only Marl's tent, note 142 N6b)
    python3 art-source/interiors/export.py shore    (only Thalwen's cottage, note 142 N5a)
    python3 art-source/interiors/export.py glasshouse   (only the greenhouse, note 142 N7a)
    python3 art-source/interiors/export.py cave     (only the farm cave, note 142 N7a)
    python3 art-source/interiors/export.py doors    (only the doors of private rooms, note 146 G6)
"""
import importlib.util
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "human"))
import seed  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "stone"))
import seed_stone  # noqa: E402
from seed import px, TS  # noqa: E402

OUT = os.path.join(ROOT, "art", "interiors")
COLS = 16
PREFIX = "int-human-"
TALL = ["counter", "sink", "larder", "weather-glass", "stove", "fridge", "divorce-chest"]
WIDE = ["crib", "child-bed"]  # 32 by 32: the 2 by 2 nursery pieces (I2c)


def cells(tiles, rows=None, rim_ids=None):
    """Name to 16 by 16 index array, every piece of the set cut to cells."""
    out = {}
    for row in rows or seed.SHEET_ROWS:
        for n in row:
            if n in TALL or n in WIDE:
                continue
            a = tiles[n]
            if n.startswith("face-"):
                for r in range(3):
                    out[f"{n}-{r}"] = a[r * TS:(r + 1) * TS]
            elif n.startswith("flag-"):
                for i in range(9):
                    r, c = divmod(i, 3)
                    out[f"{n}-{i}"] = a[r * TS:(r + 1) * TS, c * TS:(c + 1) * TS]
            else:
                out[n] = a
    rim = np.zeros((TS, TS), np.uint8)
    for c, i in enumerate(rim_ids or [seed.C(0), seed.C(1), seed.C(2), seed.C(3), seed.O, seed.VOID]):
        rim[:, c] = i
    out["rim"] = rim
    return out


def write_names(name, names, cw, ch):
    """The sheet's name file in Prettier's layout (the names on one line when they fit 80 columns)."""
    body = '  "names": [' + ", ".join(json.dumps(n) for n in names) + "]"
    if len(body) > 80:
        body = '  "names": [\n' + ",\n".join("    " + json.dumps(n) for n in names) + "\n  ]"
    with open(os.path.join(OUT, name + ".json"), "w") as f:
        f.write('{\n  "cell": [%d, %d],\n%s\n}\n' % (cw, ch, body))


def write(name, pics, cw, ch, pal, prefix=PREFIX, foot=False):
    n = len(pics)
    cols = min(COLS, n)
    rows = (n + cols - 1) // cols
    sheet = np.zeros((rows * ch, cols * cw), np.uint8)
    for i, a in enumerate(pics.values()):
        r, c = divmod(i, cols)
        y0 = r * ch + (ch - a.shape[0] if foot else 0)
        sheet[y0:y0 + a.shape[0], c * cw:c * cw + a.shape[1]] = a
    Image.fromarray(px.to_rgba(sheet, pal), "RGBA").save(os.path.join(OUT, name + ".png"))
    write_names(name, [prefix + k for k in pics], cw, ch)
    print(f"wrote art/interiors/{name}.png: {n} cells")


def main():
    os.makedirs(OUT, exist_ok=True)
    pal = px.variant_palette("home")
    tiles = seed.load()
    write("interior-human-16x16", cells(tiles), TS, TS, pal)
    write("interior-human-16x32", {n: tiles[n] for n in TALL}, TS, 2 * TS, pal)
    write("interior-human-32x32", {n: tiles[n] for n in WIDE}, 2 * TS, 2 * TS, pal)
    # the cellar's stone set (I2e): the same pieces in its own frozen PNGs
    stone = seed_stone.load()
    write("interior-stone-16x16", cells(stone, seed_stone.ROWS, seed_stone.RIM), TS, TS, pal,
          "int-stone-")
    # the Brimmer set (note 136 V2)
    brimmer(pal)
    # the elf set (note 136 V4e)
    elf(pal)
    # the dwarf set (note 136 V5e)
    dwarf(pal)
    # the kingdom stone set (note 136 V6k1)
    kingdom(pal)
    # the village hall's baked region pictures (note 136 V6s1)
    hall()



B16_32 = ["counter-left", "counter-mid", "counter-mid-b", "counter-scales", "counter-right",
          "bin-0", "bin-1", "bin-2", "bin-3", "bin-4", "kcounter", "ksink", "stand-human"]
B16_48 = [f"shelf-{i}" for i in range(9)] + ["island-left", "island-mid", "island-mid-b", "island-right",
                                             "krange", "klarder", "child-bed"]
B32_48 = ["display", "crates"]
# the trade pieces (V3b, `brimmer/seed_trades.py`) packed behind the above: sheet size -> names
TRADES = {
    (16, 16): ["bar-front-left", "bar-front-mid", "bar-front-mid-b", "bar-front-right"],
    (16, 32): ["ore-bin-0", "ore-bin-1", "sewing-machine", "dye-pots"],
    (16, 48): ["bar-rack", "lumber-rack-side"],
    (32, 32): ["anvil", "quench-tub", "hat-display-0", "hat-display-1", "sewing-table", "lumber-stack",
               "mill-gear-base"],
    (32, 48): ["grinder", "hat-table", "tool-rack-2", "cask-stack", "log-rack-tall", "mill-gear-top"],
    (48, 48): ["forge", "tool-rack-3", "bottle-rack-0", "bottle-rack-1", "lumber-rack-0", "lumber-rack-1",
               "hat-bench", "log-rack-low"],
    (64, 48): ["inn-table-0", "inn-table-1", "saw-bench"],
}

# the household furniture (H1, note 136 proposal 5): the approved core set of
# `art-source/furniture/brimmer/<stem>.png` (the single source) packed behind the trade pieces
HOUSEHOLD = {
    (16, 16): ["brimmer-table-lamp-0", "brimmer-table-lamp-0-lit"],
    (16, 32): ["armchair-0", "armchair-1", "armchair-2", "burrow-chair-0", "burrow-chair-1", "burrow-chair-2",
               "burrow-plant-0", "round-window-0", "brimmer-wall-lamp-0", "hat-peg-lamp-0", "ledger-painting-0"],
    (32, 32): ["favour-shelf-0"],
    (32, 48): ["round-table-0", "round-burrow-table-0", "burrow-hearth-0", "burrow-rug-1"],
    (48, 48): ["quilt-bed-0", "braided-rug-0"],
    (48, 32): ["burrow-rug-0", "burrow-rug-2"],
    (32, 64): ["quilt-bed-1"],
}


# the household pieces the core set lacks (H2, `brimmer/seed_household.py`), packed behind HOUSEHOLD
HOUSEHOLD_SEED = {
    (16, 32): ["pantry-shelf-0", "pantry-shelf-1", "pantry-shelf-2", "sun-shelf"],
    (16, 48): ["bookcase-0", "bookcase-1"],
    (32, 32): ["drawers", "toy-crate", "potting-bench-0", "potting-bench-1", "sun-display"],
    (32, 48): ["dresser", "guest-cabinet", "garden-shed"],
}


# the household signature pieces (P3a, `brimmer/seed_signature.py`), packed behind HOUSEHOLD_SEED; the
# 64x16, 64x32, 80x32 and 80x48 sheets are new (80x16 came with P3f2), every older sheet only gains cells at its end
SIGNATURE = {
    (16, 16): ["floor-cushion"],
    (16, 32): ["settle", "turned-chair"],
    (32, 32): ["sketch-desk", "staging-bench-0", "staging-bench-1", "window-seat", "settle-2"],
    (32, 48): ["box-bed", "cook-hearth", "round-stove", "cook-range"],
    (48, 48): ["work-stove", "inglenook"],
    (64, 48): ["forge-hearth"],
    (64, 32): ["diner-table-l", "diner-table-r", "trestle-table"],
    (64, 16): ["diner-bench-0", "diner-bench-1"],
    (48, 32): ["smithy-table", "hatter-table", "young-table", "rag-runner"],
    (80, 16): ["kitchen-bench-5"],
    (80, 32): ["kitchen-table"],
    (80, 48): ["carved-hearth"],
}


# the Brimmer window pictures (W1, `furniture/brimmer/seed_windows.py`) and their night glass, packed last
WINDOWS = {
    (16, 32): ["round-window-painted-0", "timber-window-0", "round-window-0-night", "round-window-painted-0-night",
               "timber-window-0-night", "timber-window-1", "timber-window-1-night"],
}

FISHER = {
    (16, 32): ["net-tub", "creel-stack"],
    (32, 32): ["rod-rack", "fish-tank", "sea-chest"],
    (32, 48): ["loft-ladder"],
    (64, 32): ["fish-counter"],
}

# the forest farmstead (note 142 N1f)
FARMSTEAD = {
    (16, 32): ["byre-sill", "byre-post"],
    (32, 16): ["hearth-bench"],
    (32, 32): ["egg-basket", "milk-churns", "dairy-shelf"],
    (32, 48): ["hay-barrow", "hay-trusses"],
    (48, 32): ["pump-trough", "straw-drift"],
    (48, 48): ["halter-rack", "feed-sacks", "keepers-hearth"],
    (80, 32): ["keepers-counter"],
}


# the store's pack display (note 146 G10), `brimmer/pack-stand*.png`, packed last of all
PACK_STAND = {
    (16, 32): ["pack-stand", "pack-stand-pack"],
}


def household_tiles():
    src = os.path.join(HERE, "..", "furniture", "brimmer")
    out = {n: px.read_indexed(os.path.join(src, n + ".png"))
           for names in (*HOUSEHOLD.values(), *WINDOWS.values()) for n in names}
    spec = importlib.util.spec_from_file_location("bhouse", os.path.join(HERE, "brimmer", "seed_household.py"))
    bh = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bh)
    spec = importlib.util.spec_from_file_location("bsig", os.path.join(HERE, "brimmer", "seed_signature.py"))
    bg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bg)
    spec = importlib.util.spec_from_file_location("bfish", os.path.join(HERE, "brimmer", "seed_fisher.py"))
    bf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bf)
    spec = importlib.util.spec_from_file_location("bfarmstead", os.path.join(HERE, "brimmer", "hand_farmstead.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    return {**out, **bh.load(), **bg.load(), **bf.load(), **bs.load()}


def brimmer_seed():
    spec = importlib.util.spec_from_file_location("bseed", os.path.join(HERE, "brimmer", "seed.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    return bs


def sentinel_render(bs, grid, info, face_at):
    """The seed's `render` with every picture one plain colour: what is not that colour is rim."""
    s = bs.I("stone", 0)

    class Plain(dict):
        def __missing__(self, k):
            return np.full((3 * TS, TS), s, np.uint8)

    tiles = Plain(doorway=np.full((TS, TS), s, np.uint8), step=np.full((TS, TS), s, np.uint8))
    out = bs.render(grid, info, face_at, lambda x, y: np.full((TS, TS), s, np.uint8), tiles)
    return out, s


def trade_tiles():
    spec = importlib.util.spec_from_file_location("btrades", os.path.join(HERE, "brimmer", "seed_trades.py"))
    bt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bt)
    return bt.load()


def brimmer(pal):
    bs = brimmer_seed()
    tiles = bs.load()
    trades = {**trade_tiles(), **household_tiles()}
    for n in PACK_STAND[(16, 32)]:
        trades[n] = px.read_indexed(os.path.join(HERE, "brimmer", n + ".png"))
    data = json.load(open(os.path.join(ROOT, "src", "content", "interior-rooms.json")))["sets"]["brimmer"]
    out = {}
    faces = [n for n in tiles if n[1:].startswith("face-")]
    for n in faces:
        for r in range(3):
            out[f"{n}-{r}"] = tiles[n][r * TS:(r + 1) * TS]
    for fam in ("plank", "quarry"):
        for b in data["blocks"]:
            a = tiles[f"{fam}-{b}"]
            for i in range(9):
                r, c = divmod(i, 3)
                out[f"{fam}-{b}-{i}"] = a[r * TS:(r + 1) * TS, c * TS:(c + 1) * TS]
    for n in ("doorway", "passage", "bpassage", "step"):
        out[n] = tiles[n]
    renders = {}
    for look, rows in data["samples"].items():
        cols = [x for r in rows for x, ch in enumerate(r) if ch == "F"]
        span = (min(cols), max(cols))
        face = "bface-plain-0" if look == "b" else "tface-plain-0"
        renders[look] = sentinel_render(bs, rows, lambda x, y, lk=look, sp=span: (lk, sp, None),
                                        lambda x, y, f=face: f)
    for name, (look, cx, cy) in data["named"].items():
        a, s = renders[look]
        cell = a[cy * TS:(cy + 1) * TS, cx * TS:(cx + 1) * TS].copy()
        cell[cell == s] = 0
        out[name] = cell
    rim = np.zeros((TS, TS), np.uint8)
    H, C = bs.H, bs.C
    for c, i in enumerate([H(2), H(3), H(4), H(5), bs.O, bs.VOID, C(0), C(1), C(2), C(3), bs.O]):
        rim[:, c] = i
    out["rim"] = rim
    out["void"] = np.full((TS, TS), bs.VOID, np.uint8)
    pre = "int-brimmer-"

    def more(size):
        return {n: trades[n] for n in TRADES.get(size, []) + HOUSEHOLD.get(size, [])
                + HOUSEHOLD_SEED.get(size, []) + SIGNATURE.get(size, []) + WINDOWS.get(size, []) + FISHER.get(size, [])
                + FARMSTEAD.get(size, []) + PACK_STAND.get(size, [])}
    write("interior-brimmer-16x16", {**out, **more((16, 16))}, TS, TS, pal, pre)
    write("interior-brimmer-16x48", {**{n: tiles[n] for n in faces}, **{n: tiles[n] for n in B16_48},
                                     **more((16, 48))}, TS, 3 * TS, pal, pre, foot=True)
    write("interior-brimmer-16x32", {**{n: tiles[n] for n in B16_32}, **more((16, 32))}, TS, 2 * TS, pal,
          pre, foot=True)
    write("interior-brimmer-32x48", {**{n: tiles[n] for n in B32_48}, **more((32, 48))}, 2 * TS, 3 * TS,
          pal, pre, foot=True)
    for size in ((32, 32), (48, 48), (64, 48), (48, 32), (32, 64), (64, 32), (64, 16), (80, 32), (80, 48),
                 (80, 16), (32, 16)):
        write(f"interior-brimmer-{size[0]}x{size[1]}", more(size), size[0], size[1], pal, pre, foot=True)


# the elf set (V4e): sheet size -> names, from `elf/*.png`; `-0` names are the elf core set pieces
# of `art-source/furniture/elf/` the healer plan places as built-ins
ELF = {
    (16, 32): ["counter-left", "counter-mid", "counter-mid-b", "counter-right", "herb-rack", "kcounter", "ksink",
               "kstove", "stand-elf", "window", "window-night", "grown-chair-0", "moonpetal-lamp-0",
               "moonpetal-lamp-0-lit", "potted-fern-0", "living-vine-0", "elf-wall-lamp-0", "elf-wall-lamp-0-lit",
               "bark-painting-0", "woven-screen-window-0"],
    (16, 48): ["herb-shelf-0", "herb-shelf-1", "herb-shelf-2", "remedy-shelf-0", "remedy-shelf-1", "linen-shelf",
               "klarder", "plant-stand", "willow-screen"],
    (32, 48): ["ward-bed", "ward-bed-b", "hearth-healer", "hearth-healer-lit", "curved-table-0", "grown-bed-0"],
    (32, 32): ["curved-shelf-0", "window-bench-0"],
    (48, 32): ["reed-mat", "leaf-rug-0"],
    (64, 16): ["reed-runner"],
}


def elf_seed():
    spec = importlib.util.spec_from_file_location("eseed", os.path.join(HERE, "elf", "seed.py"))
    es = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(es)
    return es


def elf(pal):
    es = elf_seed()
    tiles = es.load()
    furn = os.path.join(HERE, "..", "furniture", "elf")
    for names in ELF.values():
        for n in names:
            if n not in tiles:
                src = os.path.join(HERE, "elf", n + ".png")
                tiles[n] = px.read_indexed(src if os.path.exists(src) else os.path.join(furn, n + ".png"))
    data = json.load(open(os.path.join(ROOT, "src", "content", "interior-rooms.json")))["sets"]["elf"]
    out = {}
    faces = [n for n in tiles if n.startswith("face-")]
    for n in faces:
        for r in range(3):
            out[f"{n}-{r}"] = tiles[n][r * TS:(r + 1) * TS]
    for b in data["blocks"]:
        a = tiles[f"board-{b}"]
        for i in range(9):
            r, c = divmod(i, 3)
            out[f"board-{b}-{i}"] = a[r * TS:(r + 1) * TS, c * TS:(c + 1) * TS]
    for n in ("doorway", "passage"):
        out[n] = tiles[n]
    # the named rim pieces: the sample room's rim only (the ribs left out, every picture plain)
    s = es.I("stone", 0)

    class Plain(dict):
        def __missing__(self, k):
            return np.full((3 * TS, 3 * TS) if k.startswith("board-") else (3 * TS, TS), s, np.uint8)

    rib, es.rib = es.rib, lambda face_px, *a: face_px
    renders = {}
    for look, rows in data["samples"].items():
        renders[look] = es.render(rows, lambda x, y: "face-plain-0", lambda x, y: np.full((TS, TS), s, np.uint8),
                                  Plain(doorway=np.full((TS, TS), s, np.uint8)))
    es.rib = rib
    for name, (look, cx, cy) in data["named"].items():
        cell = renders[look][cy * TS:(cy + 1) * TS, cx * TS:(cx + 1) * TS].copy()
        cell[cell == s] = 0
        out[name] = cell
    rim = np.zeros((TS, TS), np.uint8)
    S, N = es.S, es.N
    for c, i in enumerate([S(2), S(3), S(4), S(5), es.O, es.VOID, N(1), N(2), N(3), N(4)]):
        rim[:, c] = i
    out["rim"] = rim
    out["void"] = np.full((TS, TS), es.VOID, np.uint8)
    pre = "int-elf-"
    write("interior-elf-16x16", out, TS, TS, pal, pre)
    write("interior-elf-16x48", {**{n: tiles[n] for n in faces}, **{n: tiles[n] for n in ELF[(16, 48)]}}, TS,
          3 * TS, pal, pre, foot=True)
    for size, names in ELF.items():
        if size != (16, 48):
            write(f"interior-elf-{size[0]}x{size[1]}", {n: tiles[n] for n in names}, size[0], size[1], pal, pre,
                  foot=True)


# the dwarf set (V5e): sheet size -> names, from `dwarf/*.png`; `-0` names are dwarf core set pieces of
# `art-source/furniture/dwarf/` the library plan places; `slab-table-library` and `stone-chair-cushion`
# are the key frame's interior variants (in `dwarf/`)
DWARF = {
    (16, 24): ["lamp", "lamp-lit"],
    (16, 32): ["counter-left", "counter-mid", "counter-mid-b", "counter-right", "kcounter", "ksink", "kstove",
               "low-shelf", "shelf-side", "stand-dwarf", "window", "window-night", "stone-chair-0",
               "stone-chair-cushion", "forge-lamp-0", "forge-lamp-0-lit", "cave-moss-plant-0", "rune-painting-0",
               "dwarf-wall-lamp-0", "dwarf-wall-lamp-0-lit"],
    (16, 36): ["shelf-books-0", "shelf-books-1", "shelf-scrolls", "shelf-ledgers", "shelf-mixed", "shelf-half",
               "shelf-door", "pantry-shelf-0", "pantry-shelf-1"],
    (16, 48): ["klarder", "stack-books-0", "stack-books-1", "stack-scrolls", "stack-ledgers", "stack-candle",
               "stack-slab"],
    (32, 32): ["iron-shelf-0"],
    (32, 44): ["display-case"],
    (32, 48): ["hearth", "hearth-lit", "slab-table-library", "stone-bed-0"],
    (48, 32): ["rug-room"],
    (48, 48): ["hearth-wide", "hearth-wide-lit"],
    (64, 40): ["reading-table"],
    (64, 64): ["rug-hall"],
    (80, 32): ["rug-long"],
    (192, 14): ["rug-runner"],
}


# the forge (note 142 N3b): `dwarf/hand_forge.py`, packed behind the library's pieces; `forged-rug-0` is the core
# set's rug for the nook. Its shell strips and slabs (`dwarf/seed_forge.py`) go behind the 16x16 cells
FORGE = {
    (16, 32): ["quench-trough", "first-hammer"],
    (16, 40): ["coal-bunker", "nook-table"],
    (32, 16): ["nook-sill"],
    (32, 32): ["anvil-block", "smith-bench", "ingot-stack"],
    (32, 48): ["arms-display", "bed-korvi"],
    (48, 32): ["forged-rug-0"],
    (48, 64): ["furnace", "furnace-lit"],
    (64, 32): ["ore-bins", "smith-counter", "mat-worn-long"],
    (64, 40): ["tool-wall"],
}

# the mine's entrance hall (note 142 N3d): `dwarf/hand_mine.py`, packed behind the forge's pieces
MINE = {
    (16, 32): ["ore-cart", "slayer-board", "practice-dummy", "pick-peg", "beam-lantern"],
    (32, 16): ["floor-slab-a", "floor-slab-b"],
    (32, 48): ["mine-stairs", "trainer-bench"],
    (32, 64): ["mine-lift"],
    (32, 80): ["rail-run"],
    (48, 48): ["prop-set"],
}


# Maren's room (note 142 N3g): `dwarf/hand_maren.py`, packed behind the mine hall's pieces
MAREN = {
    (16, 32): ["chest-maren", "water-butt", "practice-post", "lifting-stones", "crag-lantern"],
    (32, 32): ["chalk-tally"],
    (32, 40): ["bed-maren", "table-maren"],
    (48, 32): ["rug-maren"],
    (48, 40): ["sword-rack"],
    (64, 32): ["mat-woven"],
}


def dwarf_seed():
    spec = importlib.util.spec_from_file_location("dseed", os.path.join(HERE, "dwarf", "seed.py"))
    ds = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ds)
    return ds


def dwarf(pal):
    ds = dwarf_seed()
    tiles = ds.load()
    furn = os.path.join(HERE, "..", "furniture", "dwarf")
    sizes = {size: DWARF.get(size, []) + FORGE.get(size, []) + MINE.get(size, []) + MAREN.get(size, [])
             for size in {**DWARF, **FORGE, **MINE, **MAREN}}
    for names in sizes.values():
        for n in names:
            if n not in tiles:
                src = os.path.join(HERE, "dwarf", n + ".png")
                tiles[n] = px.read_indexed(src if os.path.exists(src) else os.path.join(furn, n + ".png"))
    data = json.load(open(os.path.join(ROOT, "src", "content", "interior-rooms.json")))["sets"]["dwarf"]
    out = {}
    faces = [n for n in tiles if n.startswith("face-")]
    for n in faces:
        dn = np.vectorize(ds.step_down)(tiles[n]).astype(np.uint8)
        dn[tiles[n] == ds.O] = 0
        for r in range(3):
            out[f"{n}-{r}"] = tiles[n][r * TS:(r + 1) * TS]
            out[f"{n}-dn-{r}"] = dn[r * TS:(r + 1) * TS]
    for b in data["blocks"]:
        a = tiles[f"flag-{b}"]
        for i in range(9):
            r, c = divmod(i, 3)
            out[f"flag-{b}-{i}"] = a[r * TS:(r + 1) * TS, c * TS:(c + 1) * TS]
    for n in ("doorway", "passage"):
        out[n] = tiles[n]
    # the named rim pieces: the sample room's rim only (no pilasters, every picture plain)
    s = ds.I("stone", 0)

    class Plain(dict):
        def __missing__(self, k):
            return np.full((3 * TS, TS), s, np.uint8)

    keep, ds.pilaster = ds.pilaster, lambda face_px, c0, cols: face_px
    renders = {}
    for look, rows in data["samples"].items():
        renders[look], _ = ds.render(rows, lambda x, y: "face-plain-0", lambda x, y: np.full((TS, TS), s, np.uint8),
                                     Plain(doorway=np.full((TS, TS), s, np.uint8)))
    ds.pilaster = keep
    for name, (look, cx, cy) in data["named"].items():
        cell = renders[look][cy * TS:(cy + 1) * TS, cx * TS:(cx + 1) * TS].copy()
        cell[cell == s] = 0
        out[name] = cell
    rim = np.zeros((TS, TS), np.uint8)
    K, Lw = ds.K, ds.Lw
    for c, i in enumerate([K(2), K(3), K(2), K(4), ds.O, ds.VOID, Lw(5), Lw(4), K(1)]):
        rim[:, c] = i
    out["rim"] = rim
    out["void"] = np.full((TS, TS), ds.VOID, np.uint8)
    spec = importlib.util.spec_from_file_location("dforge", os.path.join(HERE, "dwarf", "seed_forge.py"))
    df = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(df)
    for n, a in df.load().items():
        for i in range(3 if n.startswith("face-") else 9):
            r, c = divmod(i, a.shape[1] // TS)
            out[f"{n}-{i}"] = a[r * TS:(r + 1) * TS, c * TS:(c + 1) * TS]
    out["side-sill"] = px.read_indexed(os.path.join(HERE, "dwarf", "side-sill.png"))  # the mine hall (N3d)
    pre = "int-dwarf-"
    write("interior-dwarf-16x16", out, TS, TS, pal, pre)
    for size, names in sizes.items():
        write(f"interior-dwarf-{size[0]}x{size[1]}", {n: tiles[n] for n in names}, size[0], size[1], pal, pre,
              foot=True)


# the kingdom stone set (V6k1): sheet size -> names, every frozen `kingdom/*.png` the Outpost and steward
# key frames use; faces, flags, doorway, passage, the named rim pieces, rim and void are the 16x16 sheet
KINGDOM_FACES = ["face-plain-0", "face-plain-1", "face-plain-2", "face-window", "face-arch-l", "face-arch-m",
                 "face-arch-r", "face-pier", "face-pier-s"]
KINGDOM = {
    (16, 16): ["part-cap-a", "part-cap-b", "part-cap-c"],
    (16, 24): ["lamp", "lamp-lit"],
    (16, 32): ["window", "window-night", "notice-side", "notice-side-b", "notice-side-c", "kcounter-latch",
               "kcounter-open", "crock-shelf-a", "crock-shelf-b", "part-sill"],
    (24, 24): ["part-leaf"],
    (24, 32): ["board-news", "board-orders"],
    (32, 16): ["hang-stitch"],
    (32, 32): ["crates-a", "crates-b", "crates-c", "ledger-desk", "sack-stack"],
    (32, 40): ["display-trader"],
    (32, 48): ["door-rooms"],
    (48, 32): ["notice-wall"],
    (48, 48): ["mat-rush-steward"],
    (64, 24): ["mat-rush"],
    (64, 28): ["bench"],
    (64, 48): ["pigeonholes", "pigeonholes-r"],
    (96, 32): ["counter-outpost", "rug-runner"],
}


def kingdom(pal):
    spec = importlib.util.spec_from_file_location("kseed", os.path.join(HERE, "kingdom", "seed.py"))
    ks = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ks)
    kd = os.path.join(HERE, "kingdom")
    tiles = {n: px.read_indexed(os.path.join(kd, n + ".png"))
             for n in [*KINGDOM_FACES, "flag-a", "flag-b", "flag-c", "flag-d", "doorway", "passage",
                       *[n for v in KINGDOM.values() for n in v]]}
    data = json.load(open(os.path.join(ROOT, "src", "content", "interior-rooms.json")))["sets"]["kingdom"]
    out = {}
    for n in KINGDOM_FACES:
        for r in range(3):
            out[f"{n}-{r}"] = tiles[n][r * TS:(r + 1) * TS]
    for b in data["blocks"]:
        a = tiles[f"flag-{b}"]
        for i in range(9):
            r, c = divmod(i, 3)
            out[f"flag-{b}-{i}"] = a[r * TS:(r + 1) * TS, c * TS:(c + 1) * TS]
    for n in ("doorway", "passage"):
        out[n] = tiles[n]
    # the named rim pieces: the dwarf `render` (no pilasters, `seed.py` turns them off) on the sample room
    s = ks.I("stone", 0)

    class Plain(dict):
        def __missing__(self, k):
            return np.full((3 * TS, TS), s, np.uint8)

    renders = {}
    for look, rows in data["samples"].items():
        renders[look], _ = ks.render(rows, lambda x, y: "face-plain-0", lambda x, y: np.full((TS, TS), s, np.uint8),
                                     Plain(doorway=np.full((TS, TS), s, np.uint8)))
    for name, (look, cx, cy) in data["named"].items():
        cell = renders[look][cy * TS:(cy + 1) * TS, cx * TS:(cx + 1) * TS].copy()
        cell[cell == s] = 0
        out[name] = cell
    rim = np.zeros((TS, TS), np.uint8)
    K = ks.K
    for c, i in enumerate([K(2), K(3), K(2), K(4), ks.O, ks.VOID]):
        rim[:, c] = i
    out["rim"] = rim
    out["void"] = np.full((TS, TS), ks.VOID, np.uint8)
    for n in KINGDOM[(16, 16)]:
        out[n] = tiles[n]
    pre = "int-kingdom-"
    write("interior-kingdom-16x16", out, TS, TS, pal, pre)
    for size, names in KINGDOM.items():
        if size != (16, 16):
            write(f"interior-kingdom-{size[0]}x{size[1]}", {n: tiles[n] for n in names}, size[0], size[1], pal,
                  pre, foot=True)


def write_rgba(name, pics, cw, ch, prefix):
    """As `write`, for pictures already in RGBA (the baked hall: washes and seams are not palette steps)."""
    n = len(pics)
    cols = min(COLS, n)
    rows = (n + cols - 1) // cols
    sheet = np.zeros((rows * ch, cols * cw, 4), np.uint8)
    for i, a in enumerate(pics.values()):
        r, c = divmod(i, cols)
        sheet[r * ch:r * ch + a.shape[0], c * cw:c * cw + a.shape[1]] = a
    Image.fromarray(sheet, "RGBA").save(os.path.join(OUT, name + ".png"))
    write_names(name, [prefix + k for k in pics], cw, ch)
    print(f"wrote art/interiors/{name}.png: {n} cells")


HALL_FRONT = (64, 48)  # the fronts' cell: each front sits at the cell's top left


def hall():
    """V6s1 (note 136, ruling V6s): the hall's key frames as baked region pictures (`kingdom/bake_hall.py`).

    `interior-hall-<region>` holds `int-hall-<region>-restored` and `-ruined` (the region rect, "shared" the whole
    map with the six room rects clear), `interior-hall-seams` the seam pictures (`int-hall-seam-<room>`),
    `interior-hall-fronts` the pieces a person stands behind (`int-hall-front-<i>`). Where each goes is
    `src/content/hall-art.json`.
    """
    sys.path.insert(0, os.path.join(HERE, "kingdom"))
    import bake_hall
    b = bake_hall.bake()
    data = {"size": list(b["size"]), "regions": {}, "seams": [], "fronts": [], "lamps": b["lamps"], "windows": b["windows"],
            "blocks": b["blocks"]}
    for n, r in b["regions"].items():
        x0, y0, x1, y1 = r["rect"]
        write_rgba(f"interior-hall-{n}", {f"{n}-{st}": r["pics"][st] for st in ("restored", "ruined")}, x1 - x0, y1 - y0,
                   "int-hall-")
        data["regions"][n] = {"rect": [x0, y0, x1, y1], **({"room": r["room"]} if r["room"] else {})}
    seams = b["seams"]
    cw = max(c.shape[1] for _, _, c in seams.values())
    ch = max(c.shape[0] for _, _, c in seams.values())
    write_rgba("interior-hall-seams", {f"seam-{n}": c for n, (_, _, c) in seams.items()}, cw, ch, "int-hall-")
    data["seams"] = [{"key": f"int-hall-seam-{n}", "region": n, "x": x, "y": y} for n, (x, y, _) in seams.items()]
    fr = {}
    for i, f in enumerate(b["fronts"]):
        fr[f"front-{i}"] = f["pic"]
        data["fronts"].append({"key": f"int-hall-front-{i}", "region": f["region"], "state": f["state"], "x": f["x"],
                               "y": f["y"], "foot": f["foot"]})
    write_rgba("interior-hall-fronts", fr, *HALL_FRONT, "int-hall-")
    mk = b["marks"]
    write_rgba("interior-hall-marks", {"unlit": mk["unlit"], **{f"lit-{i}": a for i, a in enumerate(mk["lit"])}}, 9, 9,
               "int-hall-mark-")
    data["plaque"] = {"rect": mk["plaque"], "spots": mk["spots"], "unlit": "int-hall-mark-unlit",
                      "lit": [f"int-hall-mark-lit-{i}" for i in range(6)]}
    with open(os.path.join(ROOT, "src", "content", "hall-art.json"), "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    print("wrote src/content/hall-art.json")


def farm():
    """N2f (note 142): the barn and coop set (`farm/`) as `int-farm-<piece>`, a sheet for each picture size
    (`interior-farm-<w>x<h>`): face strips cut to rows, cobble blocks to ninths, the rest whole. The wall
    tops, rim and void of these maps are the human set's."""
    spec = importlib.util.spec_from_file_location("farm_seed", os.path.join(HERE, "farm", "seed.py"))
    fs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fs)
    sizes = {}
    for n, a in fs.load().items():
        if n.startswith("face-"):
            parts = {f"{n}-{r}": a[r * TS:(r + 1) * TS] for r in range(3)}
        elif n.startswith("cobble-"):
            parts = {f"{n}-{i}": a[(i // 3) * TS:(i // 3 + 1) * TS, (i % 3) * TS:(i % 3 + 1) * TS] for i in range(9)}
        else:
            parts = {n: a}
        for k, v in parts.items():
            sizes.setdefault((v.shape[1], v.shape[0]), {})[k] = v
    pal = px.variant_palette("home")
    for (w, h), pics in sorted(sizes.items()):
        write(f"interior-farm-{w}x{h}", pics, w, h, pal, "int-farm-")


def wizard():
    """N4b (note 142): the hermit's tower (`wizard/`) as `int-wizard-<piece>`, a sheet for each picture size
    (`interior-wizard-<w>x<h>`). The shell is one picture (`wizard/shell.py`), no cells; `-0` names are wizard
    core set pieces of `art-source/furniture/wizard/` the plan places."""
    spec = importlib.util.spec_from_file_location("wtower", os.path.join(HERE, "wizard", "hand_tower.py"))
    ht = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ht)
    furn = os.path.join(HERE, "..", "furniture", "wizard")
    sizes = {}
    for n in ["tower-shell", *ht.PIECES, *ht.CORE]:
        a = px.read_indexed(os.path.join(furn if n in ht.CORE else os.path.join(HERE, "wizard"), n + ".png"))
        sizes.setdefault((a.shape[1], a.shape[0]), {})[n] = a
    pal = px.variant_palette("home")
    for (w, h), pics in sorted(sizes.items()):
        write(f"interior-wizard-{w}x{h}", pics, w, h, pal, "int-wizard-")


def tent():
    """N6b (note 142): Marl's tent (`tent/hand_tent.py`) as `int-tent-<piece>`, a sheet for each picture size. The
    shell is one picture, as the tower's."""
    spec = importlib.util.spec_from_file_location("hand_tent", os.path.join(HERE, "tent", "hand_tent.py"))
    ht = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ht)
    sizes = {}
    for n, a in ht.load().items():
        sizes.setdefault((a.shape[1], a.shape[0]), {})[n] = a
    pal = px.variant_palette("home")
    for (w, h), pics in sorted(sizes.items()):
        write(f"interior-tent-{w}x{h}", pics, w, h, pal, "int-tent-")


def shore():
    """N5a (note 142): Thalwen's cottage (`shore/hand_shore.py`, `shore/shell.py`) as `int-shore-<piece>`, a sheet for
    each picture size. The shell is one picture, as the tower's."""
    spec = importlib.util.spec_from_file_location("hand_shore", os.path.join(HERE, "shore", "hand_shore.py"))
    hs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hs)
    sizes = {}
    for n, a in hs.load().items():
        sizes.setdefault((a.shape[1], a.shape[0]), {})[n] = a
    pal = px.variant_palette("home")
    for (w, h), pics in sorted(sizes.items()):
        write(f"interior-shore-{w}x{h}", pics, w, h, pal, "int-shore-")


def doors():
    """G6 (note 146): the doors of private rooms (`doors/hand_doors.py`) as `int-door-<piece>`, a sheet for each picture size."""
    hand_set("doors", "door")


def hand_set(folder, prefix):
    """N7a (note 142): a set whose `hand_<folder>.py` has a `load()`, as `int-<prefix>-<piece>`, a sheet for each picture
    size. The shell is one picture and `<shell>-over` the part above the map's edge."""
    spec = importlib.util.spec_from_file_location("hand_" + folder, os.path.join(HERE, folder, f"hand_{folder}.py"))
    hs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hs)
    sizes = {}
    for n, a in hs.load().items():
        sizes.setdefault((a.shape[1], a.shape[0]), {})[n] = a
    pal = px.variant_palette("home")
    for (w, h), pics in sorted(sizes.items()):
        write(f"interior-{prefix}-{w}x{h}", pics, w, h, pal, f"int-{prefix}-")


SETS = {"hall": lambda: hall(), "dwarf": lambda: dwarf(px.variant_palette("home")), "farm": farm, "wizard": wizard, "tent": tent,
        "shore": shore, "glasshouse": lambda: hand_set("glasshouse", "glass"), "cave": lambda: hand_set("cave", "cave"),
        "doors": doors}


def run(args):
    """One set by name, or `all` in full: a bare or misspelled call must not rewrite the hall by accident."""
    if len(args) != 1 or args[0] not in (*SETS, "all"):
        sys.exit("usage: export.py " + " | ".join((*SETS, "all")))
    os.makedirs(OUT, exist_ok=True)
    main() if args[0] == "all" else SETS[args[0]]()


if __name__ == "__main__":
    run(sys.argv[1:])
