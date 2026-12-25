#!/usr/bin/env python3
"""ui-frame: the calm menu frame of note 146 (G3, ruling 2) and the menu's tab icons.

Replaces the frame pieces of note 124 (ui-seed.py, frozen). One visual weight in every piece:
one dark outline, one highlight, one shadow line, light from the top left. The rim is five
pixels of smooth oak, the corners carry a small gold cap, and knotwork is left only in the
crest (`ui-crest`), a short braid that the kit sets in the middle of a window's top edge.
The icons are 16 by 16 grids placed by hand below, one letter a pixel.

Writes art-source/ui/<key>.png on the shared palette; art/ui/ui.png comes from
scripts/art/export_glimpse.py, whose UI table holds the nine slice borders.

    python3 art-source/ui/ui-frame.py [--only ui-panel,ui-tabicon-map]
"""
import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402


def col(token):
    """"bark3" to a palette index; "." to transparent."""
    return 0 if token in (None, ".") else px.INDEX_OF[(token[:-1], int(token[-1]))]


VELLUM = "cream3"
# The page darkens softly where it goes under the rim.
EDGE = ["cream2", "wool4", "limewash3"]
OAK_LIT = ["bark0", "bark5", "bark4", "bark4", "bark1"]
OAK_SHD = ["bark0", "bark2", "bark4", "bark4", "bark1"]
# The dialogue box: the same rim with one line of gold leaf laid in.
GILT_LIT = ["bark0", "bark5", "bark4", "gold2", "bark1"]
GILT_SHD = ["bark0", "bark2", "bark4", "gold2", "bark1"]


def blank(w, h):
    return np.zeros((h, w), np.uint8)


def frame(w, h, lit, shd, fill, y0=0, y1=None):
    """Lines by depth from the nearest edge: `lit` at the top and left, `shd` at the others."""
    p = blank(w, h)
    y1 = h if y1 is None else y1
    for y in range(y0, y1):
        for x in range(w):
            d, prof = min(((y - y0, lit), (x, lit), (y1 - 1 - y, shd), (w - 1 - x, shd)),
                          key=lambda e: e[0])
            p[y, x] = col(prof[d] if d < len(prof) else fill)
    return p


def round_corners(p, y0=0, bottom=True):
    for x in (0, p.shape[1] - 1):
        p[y0, x] = 0
        if bottom:
            p[-1, x] = 0
    return p


# The gold cap on a rim corner, top left; the others are turned copies with their own light.
CAP = ["kkkkkkkk",
       "khhhhmdk",
       "khmmmmdk",
       "khmccmdk",
       "khmccddk",
       "kmmmdkkk",
       "kddddk..",
       "kkkkkk.."]


def caps(p, centre):
    h, w = p.shape
    for right in (False, True):
        for low in (False, True):
            pal = {"k": "bark0", "h": "gold3" if low or right else "gold4", "m": "gold2",
                   "d": "gold1" if not low else "gold0", "c": centre}
            for y, row in enumerate(CAP):
                for x, ch in enumerate(row):
                    if ch != ".":
                        p[h - 1 - y if low else y, w - 1 - x if right else x] = col(pal[ch])
    return round_corners(p)


def panel():
    return caps(frame(32, 32, OAK_LIT + EDGE, OAK_SHD + EDGE[1:], VELLUM), "gold3")


def dialogue():
    return caps(frame(32, 32, GILT_LIT + EDGE, GILT_SHD + EDGE[1:], VELLUM), "cloth3")


def inset():
    p = frame(12, 12, ["cream1", "wool4"], ["cream2", "limewash5"], "limewash4")
    for y, x in ((0, 0), (0, 11), (11, 0), (11, 11)):
        p[y, x] = col("cream3")
    return p


def slot(kind):
    if kind == "selected":
        p = frame(16, 16, ["bark0", "gold3", "gold2"], ["bark0", "gold2", "gold1"], "limewash5")
        p[1, 1] = col("gold4")
    elif kind == "hover":
        p = frame(16, 16, ["bark2", "cream4"], ["bark2", "cream4"], "limewash5")
    else:
        p = frame(16, 16, ["bark2", "cream2"], ["bark2", "limewash5"], "limewash4")
    return round_corners(p)


def button(kind):
    """Sixteen square, slice 3, 3, 3, 4. Raised: a two row foot; pressed: one row lower."""
    danger = kind.startswith("danger")
    o = "roof0" if danger else "bark0"
    if kind.endswith("pressed"):
        a, f, z = ("roof1", "roof2", "roof3") if danger else ("cream2", "cream3", "limewash4")
        return round_corners(frame(16, 16, [o, a], [o, z], f, y0=1), y0=1)
    if kind == "disabled":
        p = frame(16, 16, ["wool3", "limewash4"], ["wool3", "wool4"], "cream3")
        p[14, 1:15] = col("wool4")
        return round_corners(p)
    a, f, z, foot = (("roof4", "roof3", "roof2", "roof1") if danger
                     else ("limewash6", "limewash5", "limewash4", "bark4"))
    p = frame(16, 16, [o, a], [o, z], f)
    p[13, 1:15] = col(z)
    p[14, 1:15] = col(foot)
    return round_corners(p)


def tab(on):
    """Slice 4, 4, 4 and 5 (on) or 2 (off). The open tab's foot lies over the panel's rim, so
    its walls turn into the rim's own lines and the page runs up into the tab."""
    p = blank(16, 16)
    if on:
        left, right = ["bark0", "bark5"], ["bark0", "bark2"]
        for y in range(16):
            for x in range(16):
                k, wall = (x, left) if x < 8 else (15 - x, right)
                r = y - 11  # the row in the rim, from its outline
                if y < 2 and y <= k:
                    p[y, x] = col(["bark0", "bark5"][y])
                elif k < 2:
                    # In the rim the wall's lines run out sideways into the rim's.
                    p[y, x] = col(wall[k] if r <= k
                                  else "bark1" if r == 4
                                  else "bark5" if r == 1 else "bark4")
                else:
                    p[y, x] = col("cream2" if y == 2 else "limewash3" if y == 3 else VELLUM)
    else:
        p = frame(16, 16, ["bark0", "limewash3"], ["bark0", "cream1"], "cream2")
        p[15, 1:15] = col("cream1")
    return round_corners(p, bottom=False)


def close(pressed):
    y0 = int(pressed)
    lit, shd, f = ((["roof0", "roof1"], ["roof0", "roof2"], "roof2") if pressed
                   else (["roof0", "roof4"], ["roof0", "roof1"], "roof3"))
    p = round_corners(frame(12, 12, lit, shd, f, y0=y0), y0=y0)
    for y, row in enumerate(("xx..xx", ".xxxx.", "..xx..", ".xxxx.", "xx..xx")):
        for x, ch in enumerate(row):
            if ch == "x":
                p[3 + y0 + y, 3 + x] = col("cream4")
    return p


def tooltip():
    return round_corners(frame(12, 12, ["bark0", "bark4", "limewash3"],
                               ["bark0", "bark3", "limewash4"], "limewash4"))


def nameplate():
    p = frame(16, 14, ["bark0", "bark4"], ["bark0", "bark1"], "bark2")
    for x in (2, 13):
        for y in (6, 7):
            p[y, x] = col("gold3" if y == 6 else "gold1")
    return round_corners(p)


# A short gilded braid of two strands for the middle of a top edge: three loops, open enough
# to read as a knot and not as a checker. The outline is laid round it.
CREST = [
    "..hhhh....mmmm....hhhh..",
    ".hhhhhh..mmmmmm..hhhhhh.",
    "hhgggghhmmggggmmhhgggghh",
    "hgggggghhgggggghhggggggh",
    "mmggggmmhhgggghhmmggggmm",
    ".dddddd..dddddd..dddddd.",
    "..dddd....dddd....dddd..",
]


def grid(rows, pal):
    w = len(rows[0])
    assert all(len(r) == w for r in rows), [len(r) for r in rows]
    return np.array([[0 if ch == "." else col(pal[ch]) for ch in r] for r in rows], np.uint8)


def crest():
    inner = np.pad(grid(CREST, {"h": "gold3", "m": "gold2", "d": "gold1", "g": "bark1"}), 1)
    p = inner.copy()
    h, w = p.shape
    for y in range(h):
        for x in range(w):
            near = inner[max(0, y - 1):y + 2, max(0, x - 1):x + 2]
            if not inner[y, x] and near.any():
                p[y, x] = col("bark0")
    return p


ICONS = {
    # A canvas and leather backpack with a buckled flap.
    "pack": ({"k": "bark0", "a": "amber3", "b": "amber2", "c": "amber1", "l": "amber4",
              "g": "gold3", "p": "bark2"}, """
................
.....kkkkkk.....
....kppkkppk....
...kkkkkkkkkk...
..klllaaaaabck..
..klaaaaaaabck..
..klaaaaaaabck..
.kkcaaaaaabbckk.
kakkccccccccckbk
kakbkkkggkkkkkbk
kakbaakggkaabkbk
kakbaaakkaaabkbk
kckbaaaaaaabckck
.kkcbbbbbbbcckk.
..kkkkkkkkkkkk..
................"""),
    # A gold star.
    "skills": ({"k": "bark0", "h": "gold4", "m": "gold3", "d": "gold2", "s": "gold1"}, """
................
.......kk.......
......khdk......
......khdk......
.....khmmdk.....
.kkkkkhmmdkkkkk.
.khhhhmmmmmmdsk.
..khmmmmmmmdsk..
...khmmmmmdsk...
....khmmmdsk....
....khmmmmdk....
...khmmddmmdk...
...khmdkksddk...
...kddkk.kksk...
...kkk.....kk...
................"""),
    # A heart.
    "social": ({"k": "fruit0", "h": "fruit4", "m": "fruit3", "d": "fruit2", "s": "fruit1"}, """
................
................
...kkk....kkk...
..kmmmk..kmmmk..
.kmhhmmkkmmmmdk.
.khhmmmmmmmmmdk.
.khmmmmmmmmmddk.
.kmmmmmmmmmmddk.
.kdmmmmmmmmddsk.
..kdmmmmmmddsk..
...kdmmmmddsk...
....kdmmddsk....
.....kdddsk.....
......kdsk......
.......kk.......
................"""),
    # A folded map with a road and a cross.
    "map": ({"k": "bark0", "h": "cream4", "m": "limewash5", "d": "cream2", "f": "cream3",
             "r": "cloth3", "g": "meadow3", "w": "azure2", "p": "bark3"}, """
................
.kkk........kkk.
.khhkkk..kkkhmk.
.khhhffkkffhhmk.
.khgghffffhrhrk.
.khgghffffhhrmk.
.khhhhffffhrhrk.
.khhhpfpffhhhmk.
.khphhffpfphhmk.
.kphhhffffhphmk.
.khhhhffffhhhmk.
.khwwhffffhhhmk.
.kwwwwwfffhhgmk.
.kkkhffkkffhggk.
...kkk....kkkmk.
............kkk."""),
    # A smith's hammer.
    "crafting": ({"k": "bark0", "h": "stone4", "m": "stone3", "d": "stone2", "s": "stone1",
                  "w": "bark4", "v": "bark3", "u": "bark2"}, """
................
.....kkkkk......
....khhhmdk.....
...khhmmmddk....
..khmmmmddsk....
.khmmmmddskkk...
.khmmmddskwvk...
.kmmmddskwvuk...
.kdmddskwvuk....
..kddskkkvvuk...
...kkk..kwvvuk..
.........kwvvuk.
..........kwvvuk
...........kwvuk
............kkk.
................"""),
    # A white hen.
    "animals": ({"k": "bark0", "h": "cream4", "m": "limewash5", "d": "cream2", "s": "wool3",
                 "r": "cloth3", "y": "gold2", "o": "amber2"}, """
................
.........krkrk..
........krrrrk..
........khhhhk..
.kk.....khhkhkk.
khhk....khhhhyyk
khhhk..khhhhrkk.
khhhhkkhhhhhrk..
khmhhhhhhhhhhk..
.khmhhddhhhhhk..
.kmhhhhddhhhmk..
..kmhhhhhhhmk...
...kddmmmddk....
....kkokokk.....
.....ko.ko......
....koo.koo....."""),
    # A brass key with a red ribbon.
    "special": ({"k": "bark0", "h": "gold4", "m": "gold3", "d": "gold2", "s": "gold1",
                 "r": "cloth3", "q": "cloth2"}, """
................
...kkkk.........
..khhmmk........
.khhkkmdk.......
.khk..kdk.......
.kmk..kdk.......
.kmdkkdsk.......
..kddddmmk......
..krqskkmmk.....
.krrqk.kdmmk....
.krqk...kdmmk...
.kqk.....kdmmkk.
..k.....kmkdmmdk
........kdmkkdsk
.........kdsk.kk
..........kk...."""),
    # A cut blue gem.
    "collections": ({"k": "azure0", "h": "azure4", "m": "azure3", "d": "azure2",
                     "s": "azure1", "w": "cream4"}, """
................
................
...kkkkkkkkkk...
..kwhhmmmmddsk..
.kwhhmhhmmdddsk.
kwhhmhhhhmmdddsk
kkkkkkkkkkkkkkkk
khhmkhhmmmkddssk
.khhmkhmmdkdssk.
..khhkhmmdkdsk..
...khmkmmkdsk...
....khkmdkdk....
.....kkmdkk.....
......kdsk......
.......kk.......
................"""),
    # An open book with a red ribbon.
    "guide": ({"k": "bark0", "h": "cream4", "m": "limewash5", "d": "cream2", "t": "cream1",
               "c": "azure2", "s": "azure1", "r": "cloth3"}, """
................
................
..kkkk....kkkk..
kkhhhhkkkkhhhhkk
kchhhhmdkhhhmmsk
kchtthmdkhttmmsk
kchhhhmdkhhhmmsk
kchtttmdkhtttmsk
kchhhhmdkhhhmmsk
kchtthmdkhttmmsk
kchhhhmdkhhhmmsk
kcmmmmmdkmmmrdsk
kccccccckssrrssk
.kkkkkkkkkkrrkk.
...........krk..
............k..."""),
    # An iron cog.
    "options": ({"k": "bark0", "h": "stone4", "m": "stone3", "d": "stone2", "s": "stone1"}, """
................
......kkkk......
..kk..khdk..kk..
.khhkkhmmdkkmdk.
.khmhhmmmmmmmdk.
..khmmmmmmmmdk..
..khmmdkkhmmdk..
kkhmmdk..khmmdkk
khmmmk....kmmmdk
kdmmmk....kmmdsk
kkkmmhk..khmdkkk
..khmmhkkhmmdk..
..khmmmmmmmmdk..
.khmmddmmddmmdk.
.kddkkkmdkkkdsk.
..kk..kkkk..kk.."""),
    # A door standing open, and the way out.
    "exit": ({"k": "bark0", "h": "bark5", "m": "bark4", "d": "bark3", "s": "bark2",
              "n": "wool0", "g": "gold3", "a": "meadow4", "e": "meadow2"}, """
................
..kkkkkkkk......
.khhmmmmmdk.....
.kmkkkkkkkk.....
.kmkhmdsknk.....
.kmkhmdsknk.kk..
.kmkhmdsknkkak..
.kmkhmdskkkkaak.
.kmkhmdskaaaaaak
.kmkhmgskeeeeeek
.kmkhmdskkkkeek.
.kmkhmdsknkkek..
.kmkhmdsknk.kk..
.kmkhmdsknk.....
.kkkkkkkkkk.....
................"""),
}


def icon(name):
    pal, art = ICONS[name]
    return grid(art.strip("\n").split("\n"), pal)


PIECES = {
    "ui-panel": panel,
    "ui-dialogue": dialogue,
    "ui-crest": crest,
    "ui-inset": inset,
    "ui-slot": lambda: slot("empty"),
    "ui-slot-selected": lambda: slot("selected"),
    "ui-slot-hover": lambda: slot("hover"),
    "ui-button": lambda: button("normal"),
    "ui-button-pressed": lambda: button("pressed"),
    "ui-button-disabled": lambda: button("disabled"),
    "ui-button-danger": lambda: button("danger"),
    "ui-button-danger-pressed": lambda: button("danger-pressed"),
    "ui-tab-on": lambda: tab(True),
    "ui-tab-off": lambda: tab(False),
    "ui-close": lambda: close(False),
    "ui-close-pressed": lambda: close(True),
    "ui-tooltip": tooltip,
    "ui-nameplate": nameplate,
    **{f"ui-tabicon-{n}": (lambda n=n: icon(n)) for n in ICONS},
}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--only", help="comma separated keys")
    a = ap.parse_args()
    keys = a.only.split(",") if a.only else list(PIECES)
    for k in keys:
        px.write_indexed(PIECES[k](), os.path.join(HERE, k + ".png"))
    print(f"wrote {len(keys)} PNGs in art-source/ui/")


if __name__ == "__main__":
    main()
