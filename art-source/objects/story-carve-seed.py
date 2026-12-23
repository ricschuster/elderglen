#!/usr/bin/env python3
"""story-carve-seed: the ten carvings (note 143 A1, note 144 "Built: C1" and the inscriptions).

Each is one indexed picture, objects/story-carve-<name>.png, standing on the bottom centre of
its tile. They share one sign that there is something to read: a pale dressed face with two or
three short lines of dark cut letters. One letter a pixel below; `#` is a cut stroke. The shape
pass (story-carve-shape-pass.py) follows. Run from art-source/:
    python3 objects/story-carve-seed.py --force && python3 objects/story-carve-shape-pass.py
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("props", os.path.join(HERE, "story-props-seed.py"))
props = importlib.util.module_from_spec(spec)
spec.loader.exec_module(props)
px, INK, pic = props.px, props.INK, props.pic
INK["#"] = INK["K"]
INK.update(props.ramp("gold", "01234"))  # 2, 3 and 4 are read through these digits
INK.update({"A": px.INDEX_OF[("amber", 2)], "B": px.INDEX_OF[("amber", 3)],
            "M": px.INDEX_OF[("leaf", 1)], "N": px.INDEX_OF[("leaf", 2)], "O": px.INDEX_OF[("leaf", 3)],
            "F": px.INDEX_OF[("water", 3)], "G": px.INDEX_OF[("water", 5)]})

CARVINGS = {
    # The beam over the door (46 wide, the doorway's breadth and a corbel each side): an oak
    # board with the words cut into it.
    "lintel": [
        "kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk",
        "kqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqk",
        "kooooooooooooooooooooooooooooooooooooooooooook",
        "koooohhhohhhohohohhhooohhhohohhhoooohoohhhooik",
        "koooohooohohohhhohhoooohhoohoohoooohhhoohoooik",
        "koooohhhohhhohohohhhoooohhohoohoooohohoohoooik",
        "koooooooooooooooooooooooooooooooooooooooooooik",
        "kjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjk",
        "kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk",
        "..kWWSk................................kWWSk..",
        "..kSSsk................................kSSsk..",
        "...ksk..................................ksk...",
    ],
    # The hearth stone: a tall tablet let into the wall, a plate cut above the words.
    "plaque": [
        "..kkkkkkkkkk..",
        ".kWWWWWWWWWWk.",
        "kWSSSSSSSSSSsk",
        "kWSSSs##sSSSsk",
        "kWSSs#WW#sSSsk",
        "kWSSSs##sSSSsk",
        "kWSSSSSSSSSSsk",
        "kWS#s#S##S#Ssk",
        "kWS#S#s#S##Ssk",
        "kWSSSSSSSSSSsk",
        "kWSS##S#s#SSsk",
        "kWSS#SS##S#Ssk",
        "kWSSSSSSSSSSsk",
        "kssssssssssssk",
        "kkkkkkkkkkkkkk",
    ],
    # The hat pegs: a rail with three pegs, one bent nail at the end, a word cut under it.
    "nail": [
        ".............................k..",
        "............................kSk.",
        "kkkkkkkkkkkkkkkkkkkkkkkkkkkkSkk.",
        "kqqqqqqqqqqqqqqqqqqqqqqqqqqqkqqk",
        "kooooooooooooooooooooooooooooook",
        "kjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjk",
        "kkkppkkkkkkkppkkkkkkkppkkkkkkkkk",
        "..kpnk.....kpnk.....kpnk........",
        "..kpnk.....kpnk.....kpnk........",
        "...kk.......kk.......kk.........",
        "......................kkkkkkkkkk",
        "......................kWWWWWWWWk",
        "......................kW#W##W#Sk",
        "......................kW#S#S##Sk",
        "......................kkkkkkkkkk",
    ],
    # A slab on the mine hall's wall: the last word goes off where the corner broke away.
    "mine": [
        "kkkkkkkkkkkkkk..",
        "kWWWWWWWWWWWWSk.",
        "kWSSSSSSSSSSSSk.",
        "kW#S##S#S##S#sk.",
        "kW#s#SS##S#S#sk.",
        "kWSSSSSSSSSSSsk.",
        "kW##S#S##S#SSk..",
        "kW#SS#S#SS#sk...",
        "kWSSSSSSSSSk....",
        "kW##S#S#SSk.....",
        "kW#sS##SSk..kk..",
        "ksssssssk..kWsk.",
        "kkkkkkkkk..kkkk.",
    ],
    # The same deep down: a darker slab with a seam of the warm metal running through it.
    "deep": [
        ".kkkkkkkkkkkkkk.",
        "kSSSSSSSSSSSSSSk",
        "kSSSSSSSSSSSSSKk",
        "kSS#SS#S##S#SSKk",
        "kSS##S#S#SS##SKk",
        "kSSSSSSSSSSSAAKk",
        "kSS##S##S#AABSKk",
        "kSS#SS#SAABS#SKk",
        "kSSSSSAABSSSSSKk",
        "kSSAAAB#S##S#SKk",
        "kAABS#SS#SS##SKk",
        "kKKKKKKKKKKKKKKk",
        "kkkkkkkkkkkkkkkk",
    ],
    # A stone older than the oaks over it, moss on its crown and in its foot.
    "oak": [
        "....MMMMM.....",
        "..MMNOONNMk...",
        ".kNNOONNNNNk..",
        ".kNWWNMWWMSsk.",
        "kWWSSWWSSSNMk.",
        "kWS#S##S#SMNk.",
        "kWS#s#SS#SSsk.",
        "kWSSSSSSSSSsk.",
        "kWS##S#S##SsKk",
        "kWS#SS##S#SsKk",
        "kWSSSSSSSSSsKk",
        "kWS#S##S#SssKk",
        "kWSSSSSSSsssKk",
        "kMNSSSSSSssKKk",
        "MNOMssssssKNMk",
        "NMNNMkkkkkMNNM",
    ],
    # A milestone that has leaned a long while; a candle chalked under the words.
    "milestone": [
        "......kkkkk...",
        "....kkWWWWWk..",
        "...kWWSSSSSSk.",
        "...kWSSSSSSsk.",
        "...kW#S##S#sk.",
        "...kW#S#SS#sk.",
        "..kWSSSSSSSsk.",
        "..kW##S#S#Ssk.",
        "..kW#SS##S#sk.",
        "..kWSSSSSSssk.",
        "..kWSSSSSSsk..",
        ".kWSSSeSSSsk..",
        ".kWSSSSSSSsk..",
        ".kWSSeeeSSsk..",
        ".kWSSeSeSssk..",
        "kWSSSeeeSsk...",
        "kWSSSSSSssk...",
        "kssssssssKk...",
        ".kkkkkkkkk....",
    ],
    # The sixty stones from the bridge, stacked and covered, each with its number on the end.
    "stack": [
        ".....kkkkkkkkkkkkk......",
        "...kkmppppppppppmmkk....",
        "..kmppppppppppppppmmk...",
        ".kmppmmmmmmmmmmmppmmmk..",
        ".kmmmk.kmmmmmmk.kmmkmk..",
        ".kmkkkkkkkmkkkkkkkkkkk..",
        ".kkWWWWWkkWWWWWWkkWWWWk.",
        ".kWSS#S#kkWS#SSSkkWS#Ssk",
        ".kWSS#S#kkWS##SSkkWS##sk",
        ".kssssskkksssssskksssssk",
        "kkkkkkkkkkkkkkkkkkkkkkkk",
        "kWWWWWWkkWWWWWWkkWWWWWWk",
        "kWSS##SkkWSS#S#kkWS##SSk",
        "kWSSS#SkkWSS###kkWSS#SSk",
        "kWSSS#SkkWSSSS#kkWS##SSk",
        "kssssssKKssssssKKssssssk",
        "kkkkkkkkkkkkkkkkkkkkkkkk",
    ],
    # A dressed stone in the footbridge's side, a little taller than the deck's edge.
    "footbridge": [
        ".kkkkkkkkkkkk.",
        "kWWWWWWWWWWWWk",
        "kSSSSSSSSSSSsk",
        "kkkkkkkkkkkkkk",
        "kWWWWWWWWWWWsk",
        "kW#S##S#S#SSsk",
        "kW#s#SS##s#Ssk",
        "kWSSSSSSSSSSsk",
        "kW##S#S##SSSsk",
        "kW#SS#S#SSSSsk",
        "kssssssssssssk",
        "kkkkkkkkkkkkkk",
    ],
    # The mooring stone: a squat post in the water with an iron ring.
    "delta": [
        "....kkkkkk....",
        "..kkWWWWWWkk..",
        ".kWWSSSSSSSSk.",
        ".kkkSSSSSSkkk.",
        ".kWWkkkkkkWSk.",
        ".kW#S##S#S#sk.",
        ".kW#s#SS##Ssk.",
        ".kWSSSSSSSSsk.",
        ".kW##S#S##Ssk.",
        ".kWSSSSSSSSsk.",
        ".kWSSSkkSSSsk.",
        ".kWSSk..kSSsk.",
        ".kWSSk..kSssk.",
        ".kssSSkkSSsKk.",
        "FkssssssssKKkF",
        "GFkkkkkkkkkkFG",
        ".GG.FFF..FGG..",
    ],
}

if __name__ == "__main__":
    if "--force" not in sys.argv:
        sys.exit("the story-carve-*.png are the source after the shape pass; --force to reseed")
    for name, rows in CARVINGS.items():
        px.write_indexed(pic(rows), os.path.join(HERE, f"story-carve-{name}.png"))
    print("wrote", len(CARVINGS), "carvings")
