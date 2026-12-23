#!/usr/bin/env python3
"""story-carve-seed: the ten carvings (and the sill of the hall door) (note 143 A1, note 144 "Built: C1" and the inscriptions).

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
INK["w"] = px.INDEX_OF[("cream", 4)]  # chalk
# a dull weathered cloth for the tarp
INK.update({d: px.INDEX_OF[("wool", n)] for d, n in (("6", 1), ("7", 2), ("8", 3), ("9", 4))})
INK.update(props.ramp("gold", "01234"))  # 2, 3 and 4 are read through these digits
INK.update({"A": px.INDEX_OF[("amber", 2)], "B": px.INDEX_OF[("amber", 3)],
            "M": px.INDEX_OF[("leaf", 1)], "N": px.INDEX_OF[("leaf", 2)], "O": px.INDEX_OF[("leaf", 3)],
            "L": px.INDEX_OF[("wool", 3)], "F": px.INDEX_OF[("water", 3)], "G": px.INDEX_OF[("water", 5)]})

CARVINGS = {
    # The beam over the door (46 wide, the doorway's breadth and a corbel each side): an oak
    # The door case of the hall: two posts on stone feet, braces, and the beam with its cut words.
    "lintel": [
        "kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk",
        "kqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqk",
        "koooooooooooooooooooooooooooooooooooooooooooik",
        "koooooooooojojjoojojojjooojjojojjoooooooooooik",
        "kookooooooojojooojjoojoooojoojojooooooooookoik",
        "kooWooooooooooooooooooooooooooooooooooooooWoik",
        "koooooooooooojjoojojjoojojoojjojooooooooooooik",
        "koooooooooooooooooooooooooooooooooooooooooooik",
        "koooooooooooooooooooooooooooooooooooooooooooik",
        "kjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjk",
        "kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk",
        "......kqoojkkooojk..........kjoookkqoojk......",
        "......kqoojkkoojk............kjookkqoojk......",
        "......kqoojkkojk..............kjokkqoojk......",
        "......kqoojkkjk................kjkkqoojk......",
        "......kqoojkkk..................kkkqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqojjk......................kqojjk......",
        "......kqojjk......................kqojjk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqojjk......................kqojjk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        "......kqoojk......................kqoojk......",
        ".....kkkkkkkk....................kkkkkkkk.....",
        ".....kWWWWWSk....................kWWWWWSk.....",
        ".....kWSSSSsk....................kWSSSSsk.....",
        ".....kWSSSSsk....................kWSSSSsk.....",
        ".....kWSSSSsk....................kWSSSSsk.....",
        ".....kkkkkkkk....................kkkkkkkk.....",
    ],
    # The hearth stone: a tall tablet let into the wall, three lines cut in it.
    "plaque": [
        "..kkkkkkkkkk..",
        ".kWWWWWWWWWWk.",
        "kWSSSSSSSSSSsk",
        "kWSSSSSSSSSSsk",
        "kWS#S##S##SSsk",
        "kWS##S#S#S#Ssk",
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
    # The hat pegs: a short rail with three pegs, the bent iron nail apart at peg height, the word under it.
    "nail": [
        "kkkkkkkkkkkkkkkkkkk.........",
        "kmmmmmmmmmmmmmmmmmk.........",
        "kjjjjjjjjjjjjjjjjjk.........",
        "kkkppkkkkkkppkkkkppk......k.",
        "..kpnk....kpnk..kpnk......ks",
        "..kpnk....kpnk..kpnk...kkkkk",
        "...kk......kk....kk.....jjjj",
        "............................",
        "............................",
        "..................kkkkkkkkk.",
        "..................kSSSSSSSk.",
        "..................kS#S##SSk.",
        "..................kS#s#S#sk.",
        "..................kkkkkkkkk.",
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
    # The same deep down: a pale slab that carries through the dark, the warm metal along its foot.
    "deep": [
        ".kkkkkkkkkkkkkk.",
        "kddddddddddddddk",
        "kWWWWWWWWWWWWWsk",
        "kWW#WW#W#W##WWsk",
        "kWW##W#W#WW##Wsk",
        "kWWWWWWWWWWWWWsk",
        "kWW##W##W#W##Wsk",
        "kWW#WW#WW##W#Wsk",
        "kWWWWWWWWWWWWWsk",
        "kWWWWWWWWWWWAAsk",
        "k4AWWWWWWWAA4Bsk",
        "ksBB4AAAA4BsssKk",
        "kkkkkkkkkkkkkkkk",
    ],
    # A low flat slab older than the oaks over it, seen from above, moss round its edges.
    "oak": [
        "..MMNkkkkkkkMk..",
        ".MNOWWWWWWWWNNk.",
        "kNWWSSSSSSSSSNMk",
        "kWWS#S#SS##SSMNk",
        "kWSS##SS#S#SSSsk",
        "kWSSSSSSSSSSSSsk",
        "kMSS#SS##S#SSOsk",
        "kNNssssssssssNMk",
        "kMNMKKKKKKKMNNMk",
        ".kkkkkkkkkkkkkk.",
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
        ".kWSSSSSSSsk..",
        ".kWSSSSSSSsk..",
        ".kWSSSSSSSsk..",
        ".kWSSSSSSssk..",
        "kWSSSSSSSsk...",
        "kWSSSSSSssk...",
        "kssssssssKk...",
        ".kkkkkkkkk....",
    ],
    # The sixty stones from the bridge under a dull tarp, the courses bonded, each with its number on the end.
    "stack": [
        "......kkkkkkkkkkkk......",
        "....kk888888887888kk....",
        "...k8887888888678888k...",
        "..k888876788887678877k..",
        "..k777677777677677776k..",
        "..k66k776kkk677kkk66kk..",
        "...kWWWWWWWkkWWWWWWWk...",
        "...kWSS#SSskkWSS#S#sk...",
        "...kWSS##SskkWSS##Ssk...",
        "...ksssssssKKsssssssk...",
        "kkkkkkkkkkkkkkkkkkkkkkkk",
        "kWWWWWWkkWWWWWWkkWWWWWWk",
        "kWSS##SkkWSS#S#kkWS##SSk",
        "kWSSS#SkkWSS###kkWSS#SSk",
        "kWSSS#SkkWSSSS#kkWS##SSk",
        "kssssssKKssssssKKssssssk",
        "kkkkkkkkkkkkkkkkkkkkkkkk",
    ],
    # A dressed stone on the stump of the old footbridge's pier: broken courses and the waterline.
    "footbridge": [
        ".kkkkkkkkkkkk.....",
        "kWWWWWWWWWWWWk....",
        "kSSSSSSSSSSSssk...",
        "kkkkkkkkkkkkkkk...",
        ".kWWWWWWWWWWWsk...",
        ".kW#S##S#S#SSsk...",
        ".kWSSSSSSSSSSsk...",
        ".kW##S#S##SSSskkk.",
        ".kW#SS#S#SSSSkWSsk",
        "kkssssssssssskSssk",
        "kWSSskWWSSSskkkkk.",
        "kSsskkSSssskWSSsk.",
        ".kkkkkkkkkkkssKkk.",
        "GFkssKkFksssKkkFFG",
        ".FFGGFFFGGGFFF.G..",
    ],
    # The mooring stone: a squat post in the water, an iron ring on a staple.
    "delta": [
        "....kkkkkk....",
        "..kkWWWWWWkk..",
        ".kWWSSSSSSSSk.",
        ".kkkSSSSSSkkk.",
        ".kWWkkkkkkWSk.",
        ".kW#S##S#S#sk.",
        ".kW#s#SS##Ssk.",
        ".kWSSSSSSSSsk.",
        ".kWSSSSSSSSsk.",
        ".kWSSSSSSSSsk.",
        ".kWSSSSSSSSsk.",
        ".kWSSSSSSSSsk.",
        ".kWSSSSSSSSsk.",
        ".kWSSSSSSSSsk.",
        ".kWSSSSSSSssk.",
        ".kssSSSSSSsKk.",
        "FkssssssssKKkF",
        "GFkkkkkkkkkkFG",
        ".GG.FFF..FGG..",
    ],
    # The stone sill that cuts the wall open between the posts, and the step down outside.
    "threshold": [
        "LLLLLLLLLLLLLLLLLLLLLL",
        "SSSSSSSsSSSSSSSsSSSSSS",
        "SSSSSSSsSSSSSSSsSSSSSS",
        "SSSSSSSsSSSSSSSsSSSSSS",
        "ssssssssssssssssssssss",
        "kkkkkkkkkkkkkkkkkkkkkk",
        "SSSSSSSSSSSsSSSSSSSSSS",
        "sssssssssssKssssssssss",
        "KKKKKKKKKKKKKKKKKKKKKK",
        "kkkkkkkkkkkkkkkkkkkkkk",
    ],
}

if __name__ == "__main__":
    if "--force" not in sys.argv:
        sys.exit("the story-carve-*.png are the source after the shape pass; --force to reseed")
    for name, rows in CARVINGS.items():
        px.write_indexed(pic(rows), os.path.join(HERE, f"story-carve-{name}.png"))
    print("wrote", len(CARVINGS), "carvings")
