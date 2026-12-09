"""IR13a: the 21 single wear icons of `art/items/items-wear.png` (14 rings, 6 boots, the ring box)
redrawn by the icon drawing rules (note 115): a solid object seen a little from above, lit from the
top left in four bands of its own ramp, outlined in the darkest step of its own hue, one bold shape
and one telling detail.

Rings (coordinator's ruling): ONE shared band, drawn once as a step map (`BAND`, ramp steps 0 to 4:
outline, shadow, mid, light, shine) and recoloured per ring with that ring's metal ramp (`METALS`).
Since IR13a3 the band is a round oval finger ring hoop, 13 wide (x 1 to 13) and 11 tall (y 5 to 15), a
2 px band round a 7 by 5 hole open to the slot colour, its inner face dark at the back and the left. Everything that tells a ring apart lives in one fixed
setting box sitting on the top of the hoop: `BOX` = x 4 to 10, y 1 to 7 (7 by 7), the same for all
14; its lower rows overlap the hoop's far side. Each identity is a 7 by 7 grid (`GEMS`), laid over
the band; its `.` pixels let the band show through.

Forged pairs (IR13b composes the 91 pair cells later; no pair cell is written here): `PAIR_BAND`, a
step map, the hoop widened by one column (x 1 to 14) with a seam at x 7 and 8 on the near rim,
carries two boxes of the same size, `PAIR_BOXES` = A at x 1 to 7 and B at x 8 to 14, both y 1 to 7.
Its left half (x < 8) takes A's metal, the right half B's. `pair(a, b)` composes one.

Boots: one shared boot step map (`BOOT`, side view, toe right, the opening showing at the top of the
shaft) recoloured per boot, then one detail each. The ring box is a hand placed map.

Built on the IR5 shape kit through the misc redraw helpers (`art-source/icons-misc/redraw/
draw_misc.py`, imported only, that script is frozen).

FROZEN since the shape pass (IR13a2, 2026-12-08; refrozen after the hoop fix IR13a3): the 21 `icon-<name>.png` and their cells in
items-wear.png are the source, edited with px; --write refuses. The script stays as the record of how
they were built, and `pair()`, `PAIR_BAND`, `PAIR_BOXES`, `SEAM_X` and `METALS` stay importable for
IR13b (see the README).

--write wrote art-source/icons-wear/icon-<name>.png for the 21 singles, pastes only those cells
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

BAND = [  # a round oval finger ring hoop, 13 wide (x 1 to 13), 11 tall (y 5 to 15), centre column x 7
    "................",
    "................",
    "................",
    "................",
    "................",
    ".....00000......",
    "...044332210....",
    "..04311111320...",
    "..031.....320...",
    ".031.......210..",
    ".031.......210..",
    ".021.......110..",
    "..021.....210...",
    "..02344332210...",
    "...022221110....",
    ".....00000......",
]
BOX = (4, 1)  # the setting box: x 4 to 10, y 1 to 7, its lower rows sit on the hoop's top

# the forged pair band: the single hoop widened by one column (x 1 to 14), a seam at x 7 / 8 on the
# near rim ("s": step 1 in A's metal on the left, "S": step 0 in B's metal on the right)
PAIR_BAND = [
    "................",
    "................",
    "................",
    "................",
    "................",
    ".....000000.....",
    "...0443332210...",
    "..043111111320..",
    "..031......320..",
    ".031........210.",
    ".031........210.",
    ".021........110.",
    "..021......210..",
    "..02344sS32210..",
    "...02222S1110...",
    ".....000000.....",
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
    # a rounded crab shell, ridges fanning down from the crown, no points
    "icon-forge-crabshell-ring": ("gold", [
        ".......",
        "..aaa..",
        ".aedca.",
        "aebdbca",
        "adbcbba",
        ".aaaaa.",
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
    # a crimson round gem, two short pale fang points under it
    "icon-forge-vampire-ring": ("silver", [
        "..aaa..",
        ".aedca.",
        "aeddcba",
        "adccbba",
        ".abbba.",
        ".aWaWa.",
        "..W.W..",
    ], {**L("fruit", 0, 1, 2, 3, 4), "W": ("cream", 4)}),
    # a hooked amber claw: a thick root on the left, curving over and thinning to a point at the right
    "icon-forge-savage-ring": ("silver", [
        ".aaa...",
        "aeeda..",
        "aeddca.",
        "adcbbca",
        "acba.ba",
        "abba..a",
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
    # no gem: a wide ridged brass section wrapping the hoop top, an arch flush with the band
    "icon-forge-sturdy-band": ("iron", [
        ".......",
        ".......",
        ".......",
        ".aaaaa.",
        "aedcdca",
        "acbcbba",
        "ab...ba",
    ], L("gold", 0, 1, 2, 3, 4)),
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

BOOT = [  # curved heel and toe, the shaft narrowing at the ankle, a rounded opening at the top
    "................",
    "...000000.......",
    "..0oooooo0......",
    "..04433320......",
    "..04333210......",
    "..04332210......",
    "...0432210......",
    "...0432210......",
    "...043222330....",
    "..04322222330...",
    "..032222222330..",
    "..0322222222310.",
    "..0222222222210.",
    "...0ssssssssss0.",
    "....0000000000..",
    "................",
]


def boot(ramp, steps, sole=("bark", 1), inner=None):
    leg = {str(k): (ramp, s) for k, s in enumerate(steps)}
    leg["o"] = inner or (ramp, steps[0])
    leg["s"] = sole
    return grid(BOOT, leg)


def recolour(a, ramp, steps, xs, ys):
    """Recolour the boot's own steps inside a box with another ramp (a toe cap, a cuff)."""
    for y in ys:
        for x in xs:
            ch = BOOT[y][x]
            if ch in "01234":
                a[y, x] = I(ramp, steps[int(ch)])
    return a


def worn_boots():
    """Faded brown leather, a clear lighter square patch stitched on the shaft."""
    a = boot("bark", (1, 3, 4, 5, 6), sole=("bark", 2))
    put(a, [(x, y) for x in range(5, 9) for y in range(4, 8)], ("siding", 5))
    put(a, [(5, 4), (6, 4), (5, 5)], ("siding", 6))
    put(a, [(8, 6), (8, 7), (7, 7)], ("siding", 4))
    put(a, [(5, 4), (7, 4), (8, 5), (8, 7), (6, 7), (5, 6)], ("bark", 1))
    return a


def padded_boots():
    """Quilted blue grey cloth, two quiet stitched seams, a cream padded cuff."""
    a = boot("sage", (0, 1, 2, 3, 4), sole=("sage", 0))
    for y in (6, 9):
        for x in range(3, 13):
            if BOOT[y][x] in "23":
                a[y, x] = I("sage", 1)
    recolour(a, "cream", (1, 2, 2, 3, 4), range(2, 10), range(1, 4))
    return a


def sturdy_boots():
    """Dark leather, an iron toe cap."""
    a = boot("paint", (0, 2, 3, 4, 5), sole=("paint", 1))
    recolour(a, "shoal", (0, 1, 2, 3, 4), range(10, 15), range(9, 13))
    put(a, [(10, 10), (10, 11), (10, 12), (11, 9)], ("shoal", 0))
    put(a, [(12, 10)], ("linen", 4))
    return a


def delvers_boots():
    """A miner's boot in tan leather, a dark strap and a brass buckle across the ankle."""
    a = boot("siding", (2, 3, 4, 5, 6), sole=("siding", 1))
    put(a, [(x, 7) for x in range(4, 9)] + [(x, 8) for x in range(4, 9)], ("paint", 1))
    put(a, [(4, 7), (5, 7)], ("paint", 2))
    put(a, [(5, 6), (6, 6), (7, 6), (5, 9), (6, 9), (7, 9), (5, 7), (5, 8), (7, 7), (7, 8)], ("gold", 1))
    put(a, [(5, 6), (6, 6), (5, 7)], ("gold", 4))
    put(a, [(6, 7), (6, 8)], ("gold", 2))
    return a


def warded_boots():
    """Deep blue, silver studs down the shaft and a silver ward cross on the instep."""
    a = boot("azure", (0, 1, 2, 3, 4), sole=("silver", 1))
    put(a, [(5, 4), (5, 6)], ("silver", 5))
    put(a, [(9, 9), (8, 10), (9, 10), (10, 10), (9, 11)], ("silver", 5))
    put(a, [(9, 10)], ("azure", 1))
    return a


def ember_boots():
    """Red leather, an orange flame trim licking up from the sole."""
    a = boot("cloth", (0, 1, 2, 3, 4), sole=("wet", 2))
    put(a, [(x, 12) for x in range(3, 13)] + [(3, 11), (5, 11), (5, 10), (7, 11), (9, 11), (9, 10), (11, 11)],
        ("amber", 3))
    put(a, [(4, 12), (6, 12), (8, 12), (10, 12)], ("bloom", 2))
    put(a, [(5, 9), (9, 9)], ("amber", 4))
    return a


def ring_box():
    """A small rounded jewellery box in crimson velvet, the domed lid open behind with a dark velvet
    inside, the gold ring standing in the cushion slot."""
    return grid([
        "................",
        "................",
        ".....000000.....",
        "...00344443200..",
        "..03dddxxddd20..",
        "..03ddxGgxdd20..",
        "..03ddGddqdd20..",
        "..02DDgDDqDD10..",
        "..0kkkqKKqkkk0..",
        "..044444433320..",
        "..033222222110..",
        "..022222221110..",
        "...0111111110...",
        "....00000000....",
        "................",
        "................",
    ], {"0": ("fruit", 0), "1": ("fruit", 1), "2": ("fruit", 2), "3": ("fruit", 3), "4": ("fruit", 4),
        "d": ("fruit", 1), "D": ("fruit", 0), "k": ("fruit", 2), "K": ("fruit", 0),
        "x": ("gold", 0), "G": ("gold", 4), "g": ("gold", 3), "q": ("gold", 1)})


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
    if "--write" in sys.argv:
        sys.exit("FROZEN since the shape pass (IR13a2, 2026-12-08; refrozen after the hoop fix IR13a3): the 21 PNGs and their cells in "
                 "items-wear.png are the source, edited with px; --write refuses")
    built = build()
    if "--write" in sys.argv:
        for n, a in built.items():
            px.write_indexed(a, os.path.join(OUT, n + ".png"))
        paste(built)
        write_pair_sources()
        print("wrote", len(built), "icons; pasted into items-wear.png; wrote pair-band and pair-preview")
    else:
        print("built", len(built), "(no --write)")
