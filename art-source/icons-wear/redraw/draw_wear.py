"""IR13a: the 21 single wear icons of `art/items/items-wear.png` (14 rings, 6 boots, the ring box)
redrawn by the icon drawing rules (note 115): a solid object seen a little from above, lit from the
top left in four bands of its own ramp, outlined in the darkest step of its own hue, one bold shape
and one telling detail.

Rings (coordinator's ruling): ONE shared band, drawn once as a step map (`BAND`, ramp steps 0 to 4:
outline, shadow, mid, light, shine) and recoloured per ring with that ring's metal ramp (`METALS`).
Everything that tells a ring apart lives in one fixed setting box at the top of the band:
`BOX` = x 4 to 10, y 1 to 7 (7 by 7), the same for all 14. Each identity is a 7 by 7 grid
(`GEMS`), laid over the band; its `.` pixels let the band show through.

Forged pairs (IR13b composes the 91 pair cells later; no pair cell is written here): `PAIR_BAND`, a
16 wide step map with a seam at x 7 and 8, carries two boxes of the same size, `PAIR_BOXES` = A at
x 1 to 7 and B at x 8 to 14, both y 1 to 7. Its left half (x < 8) takes A's metal, the right half
B's. `pair(a, b)` composes one.

Boots: one shared boot step map (`BOOT`, side view, toe right, the opening showing at the top of the
shaft) recoloured per boot, then one detail each. The ring box is a hand placed map.

Built on the IR5 shape kit through the misc redraw helpers (`art-source/icons-misc/redraw/
draw_misc.py`, imported only, that script is frozen).

--write writes art-source/icons-wear/icon-<name>.png for the 21 singles, pastes only those cells
into art/items/items-wear.png (the 91 pair cells and items-wear.json unchanged), and writes
art-source/icons-wear/pair-band.png (the pair step map as a grey preview) and pair-preview.png
(4 sample pairs).

    python3 art-source/icons-wear/redraw/draw_wear.py [--write]
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "icons-misc", "redraw"))
from draw_misc import I, put, px  # noqa: E402

SHEET = os.path.join(ROOT, "art", "items", "items-wear.png")
SHEET_JSON = os.path.join(ROOT, "art", "items", "items-wear.json")


def grid(rows, legend, a=None):
    """A hand placed pixel map: one string per row, each character a (ramp, step) in `legend`."""
    a = np.zeros((16, 16), np.uint8) if a is None else a
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in legend:
                a[y, x] = I(*legend[ch])
    return a


# ---- the shared ring band: steps 0 outline, 1 shadow, 2 mid, 3 light, 4 shine ----

BAND = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "...000000000....",
    ".0444433333220..",
    "044111111111210.",
    "0431.......1210.",
    "033.........210.",
    "03333.....22210.",
    "023444333322210.",
    ".0223333322210..",
    "..02222221110...",
    "....0000000.....",
]
BOX = (4, 1)  # the setting box: x 4 to 10, y 1 to 7

# the forged pair band: the single band widened by one column, a seam at x 7 / 8 ("s": step 1 in
# A's metal on the left, "S": step 0 in B's metal on the right)
PAIR_BAND = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "..000000000000..",
    ".04444333333220.",
    "0441111111111210",
    "0431........1210",
    "033..........210",
    "03333......22210",
    "0234443sS3322210",
    ".022333sS322210.",
    "..022222S111100.",
    "....00000000....",
]
PAIR_BOXES = ((1, 1), (8, 1))
SEAM_X = 8  # x < 8 takes A's metal

METALS = {  # step map 0..4 -> ramp steps
    "gold": ("gold", (0, 1, 2, 3, 4)),
    "silver": ("silver", (0, 2, 3, 4, 5)),
    "iron": ("shoal", (0, 1, 2, 3, 4)),
    "copper": ("amber", (0, 1, 2, 3, 4)),
    "brass": ("post", (0, 1, 2, 3, 4)),
}


def metal(name, step):
    r, s = METALS[name]
    return (r, s[step])


# ---- the identities: 7 by 7, digits are the ring's metal steps, letters per gem ----

def L(ramp, *steps):
    """Gem letters a b c d e -> the given steps of one ramp (outline, shadow, mid, light, shine)."""
    return {k: (ramp, s) for k, s in zip("abcde", steps)}


W = {"w": ("cream", 4)}

GEMS = {
    # a small pale yellow stone in silver prongs, two glow sparks
    "icon-forge-small-glow-ring": ("silver", [
        ".......",
        ".y...y.",
        "..aaa..",
        ".awec3.",
        ".adcb2.",
        "..aaa..",
        ".......",
    ], {**L("gold", 1, 2, 3, 4, 4), **W, "y": ("bloom", 2)}),
    # the full size stone, brighter, a halo of glow at the corners
    "icon-forge-glow-ring": ("silver", [
        "y.aaa.y",
        ".awedc.",
        "aweddca",
        "addddba",
        "adcccba",
        "y.aba.y",
        "...0...",
    ], {**L("gold", 1, 2, 3, 4, 4), **W, "y": ("bloom", 2)}),
    # a small red horseshoe charm, silver tips
    "icon-forge-small-magnet-ring": ("iron", [
        ".......",
        ".AE.EA.",
        ".ad.ca.",
        ".adcba.",
        "..aaa..",
        "...0...",
        ".......",
    ], {**L("cloth", 0, 1, 2, 3, 4), "A": ("silver", 1), "E": ("silver", 5)}),
    "icon-forge-magnet-ring": ("iron", [
        "AEB.EBA",
        "AEB.EBA",
        "adb.dba",
        "adb.cba",
        "adccbba",
        ".abbba.",
        "..aaa..",
    ], {**L("cloth", 0, 1, 2, 3, 4), "A": ("silver", 1), "B": ("silver", 3), "E": ("silver", 5)}),
    # a blue shield shaped stone
    "icon-forge-defense-ring": ("gold", [
        "aaaaaaa",
        "aeeddca",
        "aedddba",
        "adddcba",
        ".adcba.",
        "..aba..",
        "...a...",
    ], L("azure", 0, 1, 2, 3, 4)),
    # a ridged orange red crab shell plate, two eye stalks
    "icon-forge-crabshell-ring": ("gold", [
        ".a...a.",
        ".aaaaa.",
        "aebdbda",
        "adbdbca",
        "acbcbba",
        ".a.a.a.",
        ".......",
    ], L("wall", 0, 1, 2, 3, 4)),
    # a green drop stone
    "icon-forge-slime-proof-ring": ("silver", [
        "...a...",
        "..aea..",
        ".aedca.",
        "aewdcba",
        "addccba",
        ".acbba.",
        "..aaa..",
    ], {**L("grass", 0, 2, 3, 4, 5), **W}),
    # a dark smoky cut gem, a gold glint
    "icon-forge-burglar-ring": ("gold", [
        ".aaaaa.",
        "aYccbba",
        "acbcbba",
        ".abcba.",
        "..aba..",
        "...a...",
        ".......",
    ], {**L("root", 0, 1, 2, 3, 4), "a": ("trim", 0), "b": ("stone", 1), "c": ("stone", 2), "Y": ("gold", 4)}),
    # a crimson round gem, two pale fangs below it
    "icon-forge-vampire-ring": ("silver", [
        "..aaa..",
        ".aedca.",
        "aeddcba",
        "adccbba",
        ".aWbWa.",
        "..W.W..",
        "..V.V..",
    ], {**L("fruit", 0, 1, 2, 3, 4), "W": ("cream", 4), "V": ("cream", 2)}),
    # an amber claw, hooked down to the right
    "icon-forge-savage-ring": ("silver", [
        ".aaaa..",
        "aeddca.",
        "aedccba",
        "adcaaba",
        "adca.a.",
        "abba...",
        ".aa....",
    ], {**L("amber", 0, 1, 2, 3, 4), **W}),
    # a square red ruby, a cut table
    "icon-forge-warrior-ring": ("gold", [
        "aaaaaaa",
        "aeeddca",
        "aewddba",
        "adddcba",
        "adccbba",
        "acbbbba",
        "aaaaaaa",
    ], {**L("cloth", 0, 1, 2, 3, 4), **W}),
    # a round ice blue stone
    "icon-forge-protection-ring": ("copper", [
        "..aaa..",
        ".awdca.",
        "aeddcba",
        "adddcba",
        "adccbba",
        ".abbba.",
        "..aaa..",
    ], {"a": ("azure", 1), "b": ("glass", 1), "c": ("glass", 2), "d": ("glass", 3), "e": ("linen", 4), **W}),
    # a dark green bramble knot with pale thorn points
    "icon-forge-thorns-ring": ("copper", [
        "t..t..t",
        ".aaaaa.",
        "taedcat",
        ".adcba.",
        "tabcbat",
        ".aaaaa.",
        "t..t..t",
    ], {**L("leaf", 0, 2, 3, 4, 5), "t": ("meadow", 6)}),
    # no gem: a raised ridged boss in the band's own metal
    "icon-forge-sturdy-band": ("iron", [
        ".......",
        ".00000.",
        "0434340",
        "0343430",
        "0232320",
        "0121210",
        ".00000.",
    ], {}),
}


def ring_band(metal_name, band=BAND, right=None):
    """Recolour a band step map with one metal (or two: `right` for x >= SEAM_X)."""
    a = np.zeros((16, 16), np.uint8)
    for y, row in enumerate(band):
        for x, ch in enumerate(row):
            m = right if (right and x >= SEAM_X) else metal_name
            if ch in "01234":
                a[y, x] = I(*metal(m, int(ch)))
            elif ch == "s":
                a[y, x] = I(*metal(metal_name, 1))
            elif ch == "S":
                a[y, x] = I(*metal(right or metal_name, 0))
    return a


def set_gem(a, name, at):
    """Lay one ring's identity grid into a box at `at` (x, y), its digits in that ring's metal."""
    m, rows, legend = GEMS[name]
    bx, by = at
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in "01234":
                a[by + y, bx + x] = I(*metal(m, int(ch)))
            elif ch in legend:
                a[by + y, bx + x] = I(*legend[ch])
    return a


def ring(name):
    return set_gem(ring_band(GEMS[name][0]), name, BOX)


def pair(a, b):
    """A forged pair cell: A's metal and identity on the left, B's on the right (IR13b uses this)."""
    out = ring_band(GEMS[a][0], PAIR_BAND, right=GEMS[b][0])
    set_gem(out, a, PAIR_BOXES[0])
    return set_gem(out, b, PAIR_BOXES[1])


# ---- boots: one shared form, steps 0..4 of the boot's ramp, `o` the opening, `s` sole ----

BOOT = [
    "................",
    "..00000000......",
    ".0444444430.....",
    ".04oooooo30.....",
    ".0433333320.....",
    ".0433322210.....",
    ".0333222210.....",
    ".0332222210.....",
    ".03322222100....",
    ".033222223300...",
    ".0332222233330..",
    ".03322222222330.",
    ".03322222222210.",
    ".0ssssssssssss0.",
    "..000000000000..",
    "................",
]


def boot(ramp, steps, sole=("bark", 1), inner=None):
    leg = {str(k): (ramp, s) for k, s in enumerate(steps)}
    leg["o"] = inner or (ramp, steps[0])
    leg["s"] = sole
    return grid(BOOT, leg)


def worn_boots():
    """Faded brown leather, a square patch stitched on the shaft."""
    a = boot("bark", (1, 3, 4, 5, 6), sole=("bark", 2))
    put(a, [(x, y) for x in range(4, 8) for y in range(6, 9)], ("siding", 3))
    put(a, [(4, 6), (5, 6), (4, 7)], ("siding", 4))
    put(a, [(3, 6), (3, 8), (8, 6), (8, 8), (5, 9), (7, 5)], ("bark", 2))
    return a


def padded_boots():
    """Quilted blue grey cloth, diamond stitches, a cream padded cuff."""
    a = boot("sage", (0, 1, 2, 3, 4), sole=("sage", 0))
    for y in range(6, 13):
        for x in range(2, 14):
            if a[y, x] in (I("sage", 2), I("sage", 3)) and (x + y) % 3 == 0:
                a[y, x] = I("sage", 1)
    grid([
        "",
        "..00000000",
        ".0444444430",
        ".04oooooo30",
        ".0433333320",
        ".0322222210",
    ], {"0": ("cream", 1), "2": ("cream", 2), "3": ("cream", 3), "4": ("cream", 4),
        "o": ("sage", 0)}, a)
    return a


def sturdy_boots():
    """Dark leather, an iron toe cap."""
    a = boot("paint", (0, 2, 3, 4, 5), sole=("paint", 1))
    grid([""] * 9 + [
        "..........00....",
        ".........0430...",
        "........043320..",
        "........0322210.",
    ], {"0": ("shoal", 0), "2": ("shoal", 2), "3": ("shoal", 3), "4": ("shoal", 4)}, a)
    put(a, [(12, 10)], ("linen", 4))
    return a


def delvers_boots():
    """A miner's boot in tan leather, a dark strap and a brass buckle across the shaft."""
    a = boot("siding", (2, 3, 4, 5, 6), sole=("siding", 1))
    put(a, [(x, 7) for x in range(2, 10)] + [(x, 8) for x in range(2, 10)], ("paint", 1))
    put(a, [(x, 7) for x in range(2, 6)], ("paint", 2))
    put(a, [(6, 6), (7, 6), (8, 6), (6, 9), (7, 9), (8, 9), (6, 7), (6, 8), (8, 7), (8, 8)], ("gold", 1))
    put(a, [(6, 6), (7, 6), (6, 7)], ("gold", 4))
    put(a, [(7, 7), (7, 8)], ("gold", 2))
    return a


def warded_boots():
    """Deep blue, silver studs down the shaft and a silver ward mark on the instep."""
    a = boot("azure", (0, 1, 2, 3, 4), sole=("silver", 1))
    put(a, [(3, 6), (3, 8), (3, 10)], ("silver", 5))
    put(a, [(10, 9), (9, 10), (10, 10), (11, 10), (10, 11)], ("silver", 5))
    put(a, [(10, 10)], ("azure", 1))
    return a


def ember_boots():
    """Red leather, an orange flame trim licking up from the sole."""
    a = boot("cloth", (0, 1, 2, 3, 4), sole=("wet", 2))
    put(a, [(2, 12), (3, 11), (4, 12), (5, 11), (5, 10), (6, 12), (7, 11), (8, 12), (9, 11),
            (9, 10), (10, 12), (11, 11), (12, 12), (13, 12)], ("amber", 3))
    put(a, [(3, 12), (5, 12), (7, 12), (9, 12), (11, 12)], ("bloom", 2))
    put(a, [(5, 9), (9, 9), (3, 10)], ("amber", 4))
    return a


def ring_box():
    """A small hinged wooden box, the lid open behind, a red lining, a gold ring in the slot."""
    return grid([
        "................",
        "..000000000000..",
        "..0kkLLLLLLLl0..",
        "..0kLLLxxxxLl0..",
        "..0kLLxGggyxl0..",
        "..0kLLxgLLqxl0..",
        ".00000xgLLqx000.",
        ".0CCccxyqqqxcl0.",
        ".0hWWWWdxxdWWv0.",
        ".0WWwwwwwwwwwv0.",
        ".0Wwwwwwwwwwvv0.",
        ".0Wwwwwwwwwwvv0.",
        ".0wvvvvvvvvvvv0.",
        "..000000000000..",
        "................",
        "................",
    ], {"0": ("siding", 1), "v": ("siding", 2), "w": ("siding", 3), "W": ("siding", 4),
        "h": ("siding", 6), "k": ("cloth", 3), "L": ("cloth", 2), "l": ("cloth", 1),
        "C": ("cloth", 4), "c": ("cloth", 3), "d": ("cloth", 0),
        "x": ("gold", 0), "G": ("gold", 4), "g": ("gold", 3), "y": ("gold", 2), "q": ("gold", 1)})


BOOTS = {
    "icon-forge-worn-boots": worn_boots,
    "icon-forge-padded-boots": padded_boots,
    "icon-forge-sturdy-boots": sturdy_boots,
    "icon-forge-delvers-boots": delvers_boots,
    "icon-forge-warded-boots": warded_boots,
    "icon-forge-ember-boots": ember_boots,
}
PREVIEW_PAIRS = (("glow-ring", "magnet-ring"), ("defense-ring", "vampire-ring"),
                 ("sturdy-band", "thorns-ring"), ("crabshell-ring", "burglar-ring"))


def build():
    out = {n: ring(n) for n in GEMS}
    out.update({n: f() for n, f in BOOTS.items()})
    out["icon-good-ring-box"] = ring_box()
    return out


def paste(built):
    """Write the built cells into art/items/items-wear.png in place on the `home` palette."""
    with open(SHEET_JSON) as f:
        names = json.load(f)["names"]
    pal = px.variant_palette("home")
    sheet = np.array(Image.open(SHEET).convert("RGBA"))
    cols = sheet.shape[1] // 16
    for n, a in built.items():
        k = names.index(n)
        x, y = (k % cols) * 16, (k // cols) * 16
        sheet[y:y + 16, x:x + 16] = px.to_rgba(a, pal)
    Image.fromarray(sheet, "RGBA").save(SHEET, optimize=False)


def write_pair_sources():
    """pair-band.png: the pair step map in greys (A side and B side alike); pair-preview.png: 4 pairs."""
    greys = [(40, 40, 48, 255), (90, 90, 98, 255), (130, 130, 136, 255), (175, 175, 178, 255),
             (225, 225, 222, 255)]
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(PAIR_BAND):
        for x, ch in enumerate(row):
            if ch != ".":
                im.putpixel((x, y), greys[{"s": 1, "S": 0}.get(ch, int(ch) if ch.isdigit() else 0)])
    for bx, by in PAIR_BOXES:  # the two setting boxes as faint frames
        for k in range(7):
            for x, y in ((bx + k, by), (bx + k, by + 6), (bx, by + k), (bx + 6, by + k)):
                if im.getpixel((x, y))[3] == 0:
                    im.putpixel((x, y), (200, 60, 60, 160))
    im.save(os.path.join(OUT, "pair-band.png"))
    pal = px.variant_palette("home")
    prev = Image.new("RGBA", (len(PREVIEW_PAIRS) * 20 - 4, 16), (0, 0, 0, 0))
    for k, (a, b) in enumerate(PREVIEW_PAIRS):
        cell = px.to_rgba(pair("icon-forge-" + a, "icon-forge-" + b), pal)
        prev.alpha_composite(Image.fromarray(cell, "RGBA"), (k * 20, 0))
    prev.save(os.path.join(OUT, "pair-preview.png"))


if __name__ == "__main__":
    built = build()
    if "--write" in sys.argv:
        for n, a in built.items():
            px.write_indexed(a, os.path.join(OUT, n + ".png"))
        paste(built)
        write_pair_sources()
        print("wrote", len(built), "icons; pasted into items-wear.png; wrote pair-band and pair-preview")
    else:
        print("built", len(built), "(no --write)")
