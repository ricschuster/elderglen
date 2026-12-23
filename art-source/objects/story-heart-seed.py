#!/usr/bin/env python3
"""story-heart-seed: the heart event props held or seen up close, and the five emotes
(note 143 A1, note 145).

One indexed picture per prop kind, objects/story-<kind>.png, at about the size of the
stand-in rectangles in src/scenes/story-props.ts, so the events' marks still fit. Inks are
the hall props' (story-hall-seed.py) with a few more colours. The shape pass
(story-heart-shape-pass.py) follows. Run from art-source/:
    python3 objects/story-heart-seed.py --force && python3 objects/story-heart-shape-pass.py
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("hall", os.path.join(HERE, "story-hall-seed.py"))
hall = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hall)
px, INK, pic, lines = hall.px, hall.INK, hall.pic, hall.lines
for chars, name, steps in (("567", "sage", (1, 2, 4)), ("789", "azure", (1, 3, 4)), ("NO", "blossom", (0, 2)),
                           ("IJ", "root", (2, 5)), ("fQ@", "fruit", (1, 3, 4))):
    for c, n in zip(chars, steps):
        INK[c] = px.INDEX_OF[(name, n)]
INK["7"] = px.INDEX_OF[("azure", 1)]


def hat(dark, mid, light, band="1"):
    return [
        "...kkkkk...",
        "..k" + light * 3 + mid * 2 + "k..",
        "..k" + mid * 4 + dark + "k..",
        "..k" + band * 5 + "k..",
        ".kk" + mid * 4 + dark + "kk.",
        "k" + light * 3 + mid * 4 + dark * 2 + "k",
        ".kkkkkkkkk.",
    ]


def apple(dark, mid, light, stem="x"):
    return ["...h" + stem + "..", "...h...", ".kk.kk.", "k" + light + mid + "k" + mid * 2 + "k",
            "k" + light + mid * 4 + "k", "k" + mid * 4 + dark + "k", ".k" + mid + dark * 2 + "k.", "..kkk.."]


def jar(lid, body, label):
    return [".kkkk.", "k" + lid * 4 + "k", ".kkkk.", "kZ" + body * 2 + body + "k", "k" + label * 4 + "k",
            "kZ" + body * 3 + "k", "k" + body * 4 + "k", ".kkkk."]


# A speech balloon nine wide, a tail under it; the mark is drawn inside.
def bubble(a, b, c, d, e):
    return [".kkkkkkk.", "kFFFFFFFk", "kF" + a + "Fk", "kF" + b + "Fk", "kF" + c + "Fk", "kF" + d + "Fk",
            "kF" + e + "Fk", "kEEEEEEEk", ".kkkEkkk.", "...kEk...", "....k...."]


PROPS = {
    # -- the emotes
    "emote-smile": bubble("FFFFF", "FkFkF", "FFFFF", "kFFFk", "FkkkF"),
    "emote-content": bubble("FFFFF", "kkFkk", "FFFFF", "FkFkF", "FFkFF"),
    "emote-surprise": bubble("FfQfF", "FfQfF", "FfQfF", "FFFFF", "FfQfF"),
    "emote-think": bubble("FFFFF", "FFFFF", "FFFFF", "kFkFk", "FFFFF"),
    "emote-sweat": bubble("FF7FF", "F787F", "79887", "79887", "F777F"),
    # -- the climbing tree's limb and rungs, the nest and who is in it
    # five nailed cleats of split oak up the trunk, none quite level with the next
    "rungs": lines(14, 40, [(x, y + dy, run) for x, y in ((1, 2), (0, 11), (1, 20), (2, 29), (1, 37))
                            for dy, run in ((0, "{{{{{{{{{{{{"), (1, "{((]]]]]]](}"), (2, "{{{{{{{{{{{{"))
                            if y + dy < 40]),
    "nest": [
        "..kk.kkk.kk..",
        ".kokkkkkkkmk.",
        "komkhhhhhkomk",
        "kmokmomomkmok",
        "komomkomomomk",
        ".kmomomkomkk.",
        "..kkkkkkkkk..",
    ],
    "chick": [
        "..{.{...",
        ".{]([{..",
        "X{]{][{.",
        "V{[]][}{",
        ".{}[[[}{",
        ".{}((][{",
        "..{}}}{.",
        "...k.k..",
    ],
    "potato": [
        "...{{{{...",
        ".{{((]]{{.",
        "{((]]]][[{",
        "{(]{]]]][{",
        "{]]]]][{}{",
        "{[]][[[[}{",
        ".{}[[}}}{.",
        "..{{{{{{..",
    ],
    "shut": [
        "..kkkkk..",
        ".kFEFEFk.",
        "kEFDFDFEk",
        "kFEDEDEFk",
        "kEDEDEDEk",
        ".kDEDEDk.",
        "..kDDDk..",
        "..kCECk..",
        "...kkk...",
    ],
    "parcelcake": [
        "....{{..{{....",
        "...{EE{{EE{...",
        "....{EEEE{....",
        "{{{{{{EE{{{{{{",
        "{((((]EE((((]{",
        "{]]]]]EE]]]]]{",
        "{EEEEEEEEEEEE{",
        "{]]]]]EE]]]]]{",
        "{]]]]]EE]]]][{",
        "{[[[[[EE[[[[}{",
        "{{{{{{{{{{{{{{",
    ],
    "nesteggs": [
        "...kk.kkk....",
        "..kEEkcccEk..",
        ".kEEDkccDEEk.",
        "kokEDkkkkDkmk",
        "komkkhhhkkomk",
        "kmokmomomkmok",
        "komomkomomomk",
        ".kmomomkomkk.",
        "..kkkkkkkkk..",
    ],
    "bird": [
        "..kkk......",
        ".knnmk.....",
        "XkknmmKkk..",
        ".kmmmmmjjk.",
        "..kEmjjjjkk",
        "..kEEmmjjhk",
        "...kEEEkkk.",
        "....kkkk...",
        "....h..h...",
        "...hh..hh..",
    ],
    "wrenbird": [
        "........kk.",
        "........kmk",
        "..kkk...kmk",
        ".kEEnk.kmk.",
        "XkknnmkkmK.",
        ".kEnnnnmmk.",
        ".kEEjnjnmk.",
        "..kEEnnmk..",
        "...kkkkk...",
        "...h...h...",
    ],
    "gull": [
        "..kkkk.....",
        ".kFFFWk....",
        "XXkFFWkkk..",
        "..kFFFLLLk.",
        "...kFFLLLLk",
        "...kFFFllkk",
        "....kkkkk..",
        ".....V..V..",
        "....VV.VV..",
    ],
    "snail": [
        "....kkkk.",
        "...koqonk",
        "...kqjqnk",
        "D.DkoqjmK",
        "D.Dkkommk",
        "DDDDDkkkD",
        "kkkkkkkkk",
    ],
    "beetle": [
        ".k..k.",
        "..kk..",
        "k5668k",
        "k6968k",
        "k5678k",
        ".kkkk.",
    ],
    "feather": [
        "..kk.",
        ".kEEk",
        ".kEmk",
        "kEEmk",
        "kEmEk",
        "kDmDk",
        ".kmk.",
        ".kmk.",
        "..m..",
        "..m..",
    ],
    "egg": [".kkk..", "kFFEk.", "kFEEDk", "kEEEDk", "kEEDDk", "kDDDCk", ".kkkk."],
    # -- plants
    "fern": [
        "........x........",
        ".......xzx.......",
        "....xx.xyx.xx....",
        "...xzyx.y.xyzx...",
        ".xx.xyyxyxyyx.xx.",
        "xzyx..xyyyx..xyzx",
        ".xzyyx..y..xyyzx.",
        "..xxyyyxyxyyyxx..",
        "......xyyyx......",
        "..xxx..xyx..xxx..",
        ".xzyyyxxyxxyyyzx.",
        "....xxxyyyxxx....",
        ".......kyk.......",
        "........k........",
    ],
    "fernbud": [
        "...xxx...",
        "..xzzyx..",
        "..xzxxyx.",
        "..xyxzyx.",
        "...x.xyx.",
        "xx...xy..",
        "xzx..xy..",
        "xyzx.xy..",
        ".xyyxxy..",
        "..xxyyx..",
        "....xx...",
    ],
    "sprout": [
        "......kk.",
        ".kk..kzzk",
        "kzzk.kzyk",
        "kzyykyyk.",
        ".kkkyxk..",
        "kkkkyxkkk",
        "kqppppppk",
        ".konnnmk.",
        ".konnnmk.",
        "..kkkkk..",
    ],
    "apple": apple("f", "Q", "@"),
    "apple-old": apple("h", "m", "o", "m"),
    "peach": apple("V", "X", "Y", "y"),
    "melon": [
        "......x......",
        "....kkkkk....",
        "..kkyzyzykk..",
        ".kyzxzyzxzyk.",
        "kyyzxzyzxzyxk",
        "kyyzxzyyxzyxk",
        "kyyzxyyyxzyxk",
        "kxyyxyyyxyxxk",
        ".kxyxyyyxyxk.",
        "..kkxyxyxkk..",
        "....kkkkk....",
    ],
    # -- food and drink
    "cake": [
        "......Qk......",
        "..kkkk@Qkkkk..",
        ".kFFFFFFFFFEk.",
        "kFFFFFFFFFFEDk",
        "kDkEDkkEDkkDkk",
        "kqqppppppppnnk",
        "kEEEEEEEEEEDDk",
        "kqqppppppppnnk",
        "kkkkkkkkkkkkkk",
        ".LLLLLLLLLLLL.",
    ],
    "pie": [
        "....kkkkkk....",
        "..kkqpqpqpkk..",
        ".kqpnpqpnpqpk.",
        "kpqqpnpqpnqqnk",
        "kkkkkkkkkkkkkk",
        "kLMMLLLLLLLllk",
        ".kLLLLLLLllk..",
        "..kkkkkkkkk...",
    ],
    "burnt": [
        ".....E...E....",
        "....E...E.....",
        ".....E...E....",
        "....kkkkkk....",
        "..kktktktkkk..",
        ".kttkkKkttkkk.",
        "kkkkkkkkkkkkkk",
        "kLMMLLLLLLLllk",
        ".kLLLLLLLllk..",
        "..kkkkkkkkk...",
    ],
    "omelette": [
        "...kkkkkkk....",
        ".kk3443433kk..",
        "k34443344433k.",
        "k33233332332k.",
        "kMkkkkkkkkkMLk",
        ".kLLLLLLLLLlk.",
    ],
    "omelettelit": [
        "......Y.......",
        ".....YXY......",
        ".....XVXY.....",
        "......E.......",
        "......E.......",
        "......E.......",
        "......E.......",
        "...kkkEkkk....",
        ".kk3443433kk..",
        "k34443344433k.",
        "k33233332332k.",
        "kMkkkkkkkkkMLk",
        ".kLLLLLLLLLlk.",
    ],
    "bowl": [
        "...E..E....",
        "....E..E...",
        "..kkkkkkk..",
        ".kXYXYXXVk.",
        "k9kkkkkkk9k",
        ".k9888877k.",
        "..kkkkkkk..",
    ],
    "tidebowl": [
        "..kkkkkkkk..",
        ".kbccddcbbk.",
        "kkbbcccbbbkk",
        "kEkkkkkkkkEk",
        ".kEEEEEEEDk.",
        "..kDDDDDCk..",
        "...kkkkkk...",
    ],
    "cup": [
        "..E.E...",
        ".E.E....",
        "kkkkkk..",
        "kmmmmkk.",
        "kEEEDk.k",
        "kEEEDkk.",
        ".kkkk...",
    ],
    "teamug": ["kkkkk.", "kjjjkk", "k998kk", "k988k.", "k887kk", ".kkk.."],
    "seacup": [".kkkkk.", "kOOOFOk", "kOFOONk", "kOOOONk", ".kOONk.", "..kNk..", ".kkkkk."],
    "tray": [
        "..kk.......kk...",
        ".kFEk.....kFEk..",
        "kkqqkk...kkqqkk.",
        "kEEEEk...kEEEEk.",
        "kDDDDk...kDDDDk.",
        "kkkkkkkkkkkkkkkk",
        "kqppppppppppppnk",
        "knnnnnnnnnnnnnjk",
        "kkkkkkkkkkkkkkkk",
    ],
    "pot": [
        ".....kkkk.....",
        "....kLLllk....",
        "..kkkkkkkkkk..",
        ".kMMMLLLLLLlk.",
        "kkkkkkkkkkkkkk",
        "kkMLllllllllkk",
        ".kMLllllllllk.",
        ".kMlllllllllk.",
        ".kLlllllllllk.",
        "..kllllllllk..",
        "...kkkkkkkk...",
    ],
    "bucket": [
        "...kkkkk...",
        "..k.....k..",
        ".k.......k.",
        "kkkkkkkkkkk",
        "kbccbbbbbbk",
        "kkkkkkkkkkk",
        ".kqpnnmmjk.",
        ".klllllllk.",
        ".kqpnnmmjk.",
        ".klllllllk.",
        "..kkkkkkk..",
    ],
    "tin": [
        ".kkkkkkkkk.",
        "kMMMMMMMMLk",
        "kkkkkkkkkkk",
        "k99888888 7k".replace(" ", ""),
        "k9kkkkkk87k",
        "k9kEEEEk87k",
        "k9kkkkkk87k",
        "k98888877 7k".replace(" ", ""),
        ".kkkkkkkkk.",
    ],
    "jamjar": jar("Q", "f", "E"),
    "bottle": [
        "..nn..", "..mm..", ".kkkk.", ".kZk..", ".kGk..", "kZ66gk", "k6666k", "kEEEEk", "kEuuEk", "k6655k", ".kkkk.",
    ],
    # -- paper and books
    "draft": [
        "kkkkkkkkkkkkk.",
        "kFFFFFFFFFFFEk",
        "kFF7777777FFEk",
        "kFF7FFFFF7FFEk",
        "kFF7FYFFF7FFEk",
        "kFF7FFFFF7FFEk",
        "kFF7777777FFEk",
        "kFuuFFFuuFFkkk",
        "kFFFFFFFFFFkDk",
        "kkkkkkkkkkkkk.",
    ],
    "letter": [
        "kkkkkkkkk",
        "kEkFFFkEk",
        "kFEkFkEfk".replace("f", "F"),
        "kFFEkEFFk",
        "kFFFQfFFk",
        "kEFFffFEk",
        "kkkkkkkkk",
    ],
    "sketch": [
        "kkkkkkkkkkk.",
        "kFFFFFFFFFEk",
        "kFFFuuuFFFEk",
        "kFFuFFFuFFEk",
        "kFuFFFFFuFEk",
        "kFuFuFuFuFEk",
        "kFuFFFFFuFEk",
        "kFuFFuuFuFEk",
        "kFFuFFFuFFEk",
        "kFFFuuuFFFEk",
        "kFFuuFuuFFEk",
        "kFuFFFFFuFEk",
        "kEEEEEEEEEDk",
        "kkkkkkkkkkkk",
    ],
    "sketchhat": [
        "kkkkkkkkkkk.",
        "kFFFFFFFFFEk",
        "kFFFuuuuFFEk",
        "kFFFuFFuFFEk",
        "kFFFuFFuFFEk",
        "kFFFuuuuFFEk",
        "kFuuuFFuuuEk",
        "kFFuuuuuuFEk",
        "kFFFFFFFFFEk",
        "kFFFFFFFFFEk",
        "kFFFFFFFFFEk",
        "kFFFFFFFFFEk",
        "kEEEEEEEEEDk",
        "kkkkkkkkkkkk",
    ],
    "crumple": [".kk.k..", "kFEkEk.", "kEDFFEk", "kFFDEDk", "kEDEFCk", ".kkkkk."],
    "ledger": [
        "kkkkkkkkkkk.",
        "kRRRRRRRRRrk",
        "kR3333333Rrk",
        "kRRRRRRRRRrk",
        "kRRRRRRRRRrk",
        "krrrrrrrrrrk",
        "kkkkkkkkkkkk",
        "kEDEDEDEDEDk",
        "kkkkkkkkkkk.",
    ],
    "openbook": [
        ".kkkk...kkkk.",
        "kFFFFk.kFFFFk",
        "kFuuFFkFFuuEk",
        "kFFFFFkFFFFEk",
        "kFuuuFkFuuFEk",
        "kEEEEEkEEEEDk",
        "kRRRkrkrkRRrk",
        ".kkkkkkkkkkk.",
    ],
    "bookstand": [
        ".kkkk....kkkk.",
        "kFFFFk..kFFFFk",
        "kFuuFFkkFFuuEk",
        "kFFFFFkkFFFFEk",
        "kFuuuFkkFuuFEk",
        "kEEEEEkkEEEEDk",
        "kkkkkkkkkkkkkk",
        "kqppppppppppnk",
        "kkkkkkkkkkkkkk",
        "......kpjk....",
        "......kpjk....",
        "......kpjk....",
        "......kpjk....",
        "......kpjk....",
        "......kpjk....",
        ".....kppjjk...",
        "...kkppjjjjkk.",
        "...kkkkkkkkkk.",
    ],
    # -- small things
    "coins": ["...kkkk...", "..k4433k..", "..kk22kk..", "kkkk22kkk.", "k443kk443k", "k222kk222k", ".kkk..kkk."],
    "ribbon": [
        ".kk...kk.", "kQQk.kQQk", "kQ@QkQ@Qk", ".kQQfQQk.", "..kkfkk..", "..kQkQk..", ".kQk.kQk.",
        ".kQk.kQk.", ".kk...kk.",
    ],
    "reevechain": [
        "33......33", "23......32", ".33....33.", ".23....32.", "..33..33..", "..kk33kk..", "..k3443k..",
        "..k2332k..", "...kkkk...",
    ],
    "specs": [
        ".kkk...kkk.", "kZGgk.kZGgk", "kGggkkkGggk", "kgggk.kgggk", ".kkk...kkk.",
    ],
    "sword": [
        "..k..", ".kMk.", ".kMlk", ".kMlk", ".kMlk", ".kMlk", ".kMlk", ".kMlk", ".kMlk", ".kMlk", ".kMlk",
        ".kMlk", "kkkkk", "k343k", "kkmkk", ".kmk.", ".k3k.", "..k..",
    ],
    "lure": [".kkk...", "kY4Xk..", "kXXVVk.", ".kkVk.l", "...k..l", "..lllll"],
    "button": [".kkk.", "kpqnk", "kqknk", "knnmk", ".kkk."],
    "shiny": ["..4..", "..F..", "4FFF4", "..F..", "..4.."],
    "hook": [
        "kkkkkkkkkkkkkkkkkkkk",
        "kFFFFFFFFFFFFFFFFFEk",
        "kFFFFFFFFFFFFFFFFFEk",
        "kFFkkFFkkFFkkFFkkFEk",
        "kFFkkFFkkFFkkFFkkFEk",
        "kFFFFFFFFFFFFFFFFFEk",
        "kEEEEEEEEEEEEEEEEEDk",
        "kkkkkkkkkkkkkkkkkkkk",
        ".........kk.........",
        "........kLLk........",
        ".........kk.........",
        ".........kLk........",
        ".........kLk........",
        ".........kLk........",
        ".........kLk........",
        ".........kLk..kk....",
        ".........kLlkkLlk...",
        "..........kkllkk....",
    ],
    "rod": lines(20, 16, [(k, 15 - k * 3 // 4, "pj") for k in range(19)] + [(k, 14 - k * 3 // 4, "k") for k in range(19)]
                 + [(19, y, "l") for y in range(2, 10)] + [(2, 12, "kMk"), (2, 13, "kLk"), (18, 10, "kXk")]),
    "rope": [
        "...kkkkkk...", ".kkqpnpqpkk.", "kpnkkkkkkqpk", "kqpkpqpnknqk", "knqkkkkkkpnk", ".kknpqpnqkk.",
        "...kkkkkk...",
    ],
    "boot": [
        ".kkkkk.....", "kqppnnk....", "kmmmmmk....", "kopnnmk....", "kopnnmk....", "kopnnmk....",
        "kopnnmkkkk.", "kopnnnppnkk", "kopnnnnnnmk", "kjjjjjjjjjk", "kkkkkkkkkkk",
    ],
    "clamboot": [
        "...kk......", "..kFDk.....", "..kDFk.....", ".kFDFDk....", "kkEkEkkk...", "kqppnnjk...", "kopnnmjk...",
        "kopnnmjk...", "kopnnmjk...", "kopnnmjkkk.", "kopnnnppnjk", "kopnnnnnnmk", "kopnnnnnmmk", "kjjjjjjjjjk",
        "kkkkkkkkkkk",
    ],
    "cloth": [".kkkkkkkkkk.", "kNOOOOOOOONk", "kOOOOOOOOOOk", "kkkkkkkkkkNk", "kOOOOOOOOONk", "kkkkkkkkkkkk"],
    "tinyarch": [
        "......kkkkkk......", "...kkkWWSWWSkkk...", "..kWWSkkkkkkSWSk..", ".kWSkk......kkSsk.", ".kSsk........kSsk.",
        "kWSk..........kSsk", "kkkk..........kkkk",
    ],
    "yarn": ["..kkkk..", ".kQ@QQk.", "kQfQ@QQk", "k@QfQfQk", "kQ@QfQfk", ".kQQQfk.", "..kkkk.Q"],
    "skein": [
        "..kkk....kkk..", ".kQ@QkkkkQ@Qk.", "kQ@QfQQQQfQ@Qk", "kfQQQfffffQQfk", ".kfQfkkkkfQfk.", "..kkk....kkk..",
    ],
    "mitten": [".kkk..", "k999k.", "k988kk", "k988k8", "k8887k", "kEEEk.", "kkkkk."],
    "knit": [
        "l.............l.", ".lkkkkkkkkkkkl..", ".k66666666666k..", ".kEEEEEEEEEEEk..", ".k66666666666k..",
        ".k66666666665k..", ".kEEEEEEEEEEEk..", ".k66666666665k..", ".k65656565655k..", ".kkkkkkkkkkkkk..",
        "...............6",
    ],
    "bag": [
        "....kkkkkk....", "...k......k...", "...k......k...", ".kkkkkkkkkkkk.", "k666666666665k",
        "k655555555555k", "kkkkkk33kkkkkk", "k65555kk55555k", "k6555555555551k".replace("1", ""), "k655555555555k",
        "k555555555555k", ".kkkkkkkkkkkk.",
    ],
    "postbag": [
        ".....kkkkkk.....", "....k......k....", "..kkkkkkkkkkkk..", ".kqppppppppppnk.", "kqpkFFEkppppppnk",
        "kpppkkkkpppppnnk", "kppppppk33kpppnk", "kkkkkkkk22kkkkkk", "kpnnnnnnkknnnnnk", "kpnnnnnnnnnnnnmk",
        "kpnnnnnnnnnnnnmk", "knnnnnnnnnnnnmmk", "kmmmmmmmmmmmmmjk", ".kkkkkkkkkkkkkk.",
    ],
    "hatblock": [
        "..kkkkk..", ".kqqppnk.", "kqqppppnk", "kqpppppnk", "kqpppppnk", "kppppppmk", ".kppppmk.", "..knnmk..",
        "..kkkkk..", "...kpk...", "...kpk...", ".kkpppkk.", ".kkkkkkk.",
    ],
    "mirror": [
        "...kkkkkk...", ".kkqqppnnkk.", "kqpkkkkkknnk", "kpkZZGGGGknk", "kpkZZGGGgknk", "kpkZGGGGgknk",
        "kpkGGGZGgknk", "kpkGGZGGgknk", "kpkGGGGGgknk", "kpkGGGGGgknk", "kpkGGGGZgknk", "kpkGGGZGgknk",
        "kpkGGGGGgknk", "kpkGGGGGgknk", "kpkGGGGggknk", "kpkGGGggggknk".replace("gggg", "ggg"), "kpkggggggknk",
        "kpnkkkkkkmnk", "kknnnnnnnmkk", ".kkkkkkkkkk.", ".kpk....kpk.", ".kpk....kpk.", "kppk....kppk",
        "kkkk....kkkk",
    ],
    "hat-gold": hat("2", "3", "4", "f"),
    "hat-plum": hat("I", "J", "O"),
    "hat-grey": hat("s", "S", "W", "K"),
    "hat-jester": [
        "3k.......k3", "kJk.....kJk", ".kJk.3.kJk.", ".kJJkJkJJk.", "..kJJJJJk..", ".k3333333k.", ".kkkkkkkkk.",
    ],
    # -- furniture and the big things
    "bench": [
        "kkkkkkkkkkkkkkkkkkkkkkkkkk", "kqqqqqppppqqqqqpppqqqqqppk", "kpppnnppppppnnnppppppnnnnk",
        "kmmmmmmmmmmmmmmmmmmmmmmmmk", "kkkkkkkkkkkkkkkkkkkkkkkkkk", "..kpjk..............kpjk..",
        "..kpjk..............kpjk..", "..kpjk..............kpjk..", "..kpjk..............kpjk..",
        "..kkkk..............kkkk..",
    ],
    "oldchair": [
        "..........kkk.", ".........kvUTk", ".........kUTk.", ".........kvTk.", ".........kUTk.", ".........kvTk.",
        ".........kUTk.", "kkkkkkkkkkvTk.", "kvvUUvvUUUUTk.", "kTTTTTTTTTTTk.", "kkkkkkkkkkkkk.", ".kUk.....kUk..",
        ".kUk.....kTk..", ".kkk.....kkk..",
    ],
    "seachair": [
        "..........kkk.", ".........k98k.", ".........k88k.", ".........k87k.", ".........k87k.", ".........k87k.",
        ".........k87k.", "kkkkkkkkkk87k.", "k9999999999 7k".replace(" ", "8"), "k7777777777 7k".replace(" ", "7"),
        "kkkkkkkkkkkkk.", ".k8k.....k8k..", ".k8k.....k7k..", ".kkk.....kkk..",
    ],
    "oar": ["..kkk..", ".kqpnk.", "kqqpnnk", "kqppnnk", "kqppnnk", "kqppnnk", "kqppnnk", "kqppnnk", ".kppnk.",
            ".kpnnk.", "..kpk..", "..kpk.."] + ["..kpk.."] * 19 + [".kpppk.", ".kjjjk.", "..kkk.."],
    "post": [".kk.", "kqnk"] + ["kpmk"] * 7 + ["kkkk", "kpmk"] + ["kpmk"] * 10 + ["kphk"] * 9 + ["kmjk", "kkkk"],
    "beam": lines(44, 8, [(0, 0, "k" * 44), (0, 1, "k" + "q" * 42 + "k"), (0, 6, "k" + "j" * 42 + "k"), (0, 7, "k" * 44)]
                  + [(0, y, "k" + "n" * 42 + "k") for y in range(2, 6)]
                  + [(6, 3, "jjjjjj"), (22, 4, "jjj"), (30, 2, "pppp"), (2, 2, "kmk"), (2, 3, "mjm"), (2, 4, "kmk")]),
    "trunk": [
        "...kkkkkkkkkkkkkkkk...", ".kk9999999999999988kk.", "k99888888888888888877k", "k98888888888888888877k",
        "k88888888888888888877k", "kkkkkkkkkk33kkkkkkkkkk", "k888333888k34k8883338k".replace("34", "33"),
        "k888k3k888kkkk888k3k8k", "k888k3k888888888 8k3k7k".replace(" ", ""), "k888k3k88888888888k3k7k"[:21] + "k",
        "k777k3k77777777777k3k7k"[:21] + "k", "k777333777777777733 37k".replace(" ", "")[:21] + "k",
        "k7777777777777777777k7"[:21] + "k", ".kkkkkkkkkkkkkkkkkkkk.",
    ],
    "curtainbundle": [
        "..kkkkkkkkkk..", ".kcddccccccbk.", "kcdcccbccccbbk", "kkkkkk33kkkkkk", "kcccbbccbbbbak", ".kbbbbbbbaaak.",
        "..kkkkkkkkkk..",
    ],
    "curtain": lines(36, 28, [(0, 0, "k" * 36), (0, 1, "k" + "p" * 34 + "k"), (0, 2, "k" * 36)]
                     + [(x, y, run) for y in range(3, 27) for x, run in
                        ((1, "cccbbak"), (8, "dccbbbak"), (16, "ccbbbak"), (23, "dcccbbak"), (31, "ccba"))]
                     + [(x, 27, "kkk") for x in (2, 9, 17, 24, 31)] + [(0, y, "k") for y in range(3, 26)]
                     + [(35, y, "k") for y in range(3, 26)]),
}

# -- the big flat things, built from shapes (rows of the widest extent, stroke by stroke)
def shape(w, h):
    return [["."] * w for _ in range(h)]


def paint(rows, x, y, run):
    for i, c in enumerate(run):
        if c != " " and 0 <= x + i < len(rows[0]) and 0 <= y < len(rows):
            rows[y][x + i] = c


def hull(w, spans, fill):
    """An outlined body from (row, first column, last column) triples, one per row."""
    rows = shape(w, len(spans))
    for y, (a, b) in enumerate(spans):
        paint(rows, a, y, "k" + fill * (b - a - 1) + "k")
    for y, (a, b) in enumerate(spans):
        for x in range(a, b + 1):
            if y in (0, len(spans) - 1) or not spans[y - 1][0] <= x <= spans[y - 1][1] \
                    or not spans[y + 1][0] <= x <= spans[y + 1][1]:
                rows[y][x] = "k"
    return rows


def join(rows):
    return ["".join(r) for r in rows]


# Tan browns ({ 1, } 3, [ 4, ] 5, ( 6 of the siding ramp) for potato, paper and chick.
INK.update({c: px.INDEX_OF[("siding", n)] for c, n in (("{", 1), ("}", 3), ("[", 4), ("]", 5), ("(", 6))})
# Oak bark (! $ % & * ^ are its six steps) and three oak leaf greens (< > ?).
INK.update({c: px.INDEX_OF[("bark", n)] for n, c in enumerate("!$%&*^")})
INK.update({c: px.INDEX_OF[("leaf", n)] for c, n in (("<", 1), (">", 3), ("?", 5))})


def climbbranch():
    """A limb growing out of the oak to the right: (top, depth) of the wood column by column."""
    cols = [(3, 11), (4, 10), (4, 9), (5, 8), (5, 8), (5, 7), (5, 7), (5, 7), (4, 7), (4, 7), (4, 7), (5, 6),
            (5, 6), (5, 6), (6, 6), (6, 6), (6, 6), (6, 5), (6, 5), (5, 5), (5, 5), (5, 5), (5, 5), (5, 5),
            (5, 4), (6, 4), (6, 4), (6, 4), (6, 4), (5, 4), (5, 3), (4, 3), (4, 3), (4, 3), (3, 3), (3, 2)]
    r = shape(42, 17)
    for x, (top, deep) in enumerate(cols):
        for n in range(deep):
            tone = "^" if n == 0 else "*" if n == 1 and deep > 3 else "%" if n >= deep - 2 else "&"
            paint(r, x, top + n, tone)
        paint(r, x, top - 1, "!")
        paint(r, x, top + deep, "!")
    # a stub of an old twig underneath, and the grain
    for x, y, run in ((20, 11, "!%!"), (21, 12, "!%!"), (22, 13, "!"), (3, 7, "%%%"), (10, 7, "%%"),
                      (15, 9, "$$$"), (25, 7, "%%"), (2, 11, "$$$")):
        paint(r, x, y, run)
    for y, run in enumerate(("  !!   ", " !??!! ", "!?>>??!", "!>><>>!", " !<><! ", "  !<!  ", "   !   ")):
        paint(r, 35, y, run)
    return join(r)


def barge():
    """A river barge seen from above, stern at the top, the pointed bow leading downstream."""
    spans = [(6, 27), (5, 28), (4, 29)] + [(3, 30)] * 33 + [(4, 29), (4, 29), (5, 28), (5, 28), (6, 27),
                                                            (7, 26), (8, 25), (9, 24), (10, 23), (11, 22),
                                                            (12, 21), (13, 20), (14, 19), (15, 18), (16, 17),
                                                            (16, 17)]
    r = hull(34, spans, "n")
    # the open deck inside the gunwale, planked along the boat
    for y in range(3, 45):
        a, b = spans[y]
        paint(r, a + 3, y, "k" + "p" * (b - a - 7) + "k")
        for x in range(a + 7, b - 4, 5):
            paint(r, x, y, "m")
    paint(r, 9, 2, "k" * 16)
    for y in range(3, 45):
        a, b = spans[y]
        paint(r, a + 1, y, "q")
    # the steering oar at the stern
    paint(r, 16, 3, "kk")
    for y in range(3, 12):
        paint(r, 16, y, "jj")
    paint(r, 14, 3, "kkkkkk")
    # the cargo under a roped tarpaulin, humped in the middle of the deck
    for y, (a, b) in enumerate(((10, 23), (8, 25), (7, 26)) + ((7, 26),) * 15 + ((8, 25), (10, 23))):
        paint(r, a, 14 + y, "k" + "E" * 4 + "D" * (b - a - 9) + "C" * 4 + "k")
    paint(r, 11, 13, "k" * 12)
    paint(r, 11, 34, "k" * 12)
    for y in (19, 28):
        paint(r, 7, y, "k" + "m" * 18 + "k")
    for x, y, run in ((13, 16, "FFF"), (12, 22, "FF"), (19, 24, "CC"), (14, 31, "FFFF"), (20, 17, "C")):
        paint(r, x, y, run)
    # a coil of rope and a cask on the foredeck
    for dy, run in enumerate((" kkk ", "kmjmk", "kjmjk", "kmjmk", " kkk ")):
        paint(r, 10, 38 + dy, run)
    paint(r, 19, 38, "kkkk")
    for dy in range(1, 5):
        paint(r, 18, 38 + dy, "kqnnmk")
    paint(r, 18, 40, "kkkkkk")
    paint(r, 19, 43, "kkkk")
    return join(r)


def rug():
    r = shape(56, 24)
    for y in range(2, 22):
        paint(r, 3, y, "k" + "8" * 48 + "k")
    paint(r, 3, 1, "k" * 50)
    paint(r, 3, 22, "k" * 50)
    for y in (3, 20):
        paint(r, 5, y, "E" * 46)
    for y in range(4, 20):
        paint(r, 5, y, "E")
        paint(r, 50, y, "E")
    for x in (13, 27, 41):
        for dy, run in enumerate(("  9  ", " 9E9 ", "9E7E9", " 9E9 ", "  9  ")):
            paint(r, x - 2, 10 + dy, run)
    for y in range(3, 21, 3):
        paint(r, 0, y, "kEE")
        paint(r, 53, y + (y % 2), "EEk")
    for x, y, run in ((8, 7, "999"), (35, 17, "7777"), (20, 16, "99"), (44, 6, "777")):
        paint(r, x, y, run)
    return join(r)


def boat():
    spans = [(8, 35), (5, 38), (3, 40), (2, 41), (1, 42), (0, 43), (0, 43), (0, 43), (0, 43), (0, 43), (1, 42),
             (2, 41), (3, 40), (5, 38), (8, 35)]
    r = hull(44, spans, "n")
    for y, (a, b) in list(enumerate(spans))[2:13]:
        paint(r, a + 3, y, "k" + ("h" if y < 4 else "j") * (b - a - 7) + "k")
    paint(r, 8, 2, "k" * 28)
    paint(r, 8, 12, "k" * 28)
    for x in (13, 28):
        for y in range(3, 12):
            paint(r, x, y, "kqpk")
    paint(r, 4, 7, "kk")
    paint(r, 18, 6, "mmmmm")
    paint(r, 20, 9, "mmmm")
    paint(r, 9, 1, "qqqqqqqq")
    return join(r)


def tangle():
    strands = [[(0, 3), (3, 2), (6, 4), (9, 3), (12, 5), (15, 4), (17, 6)],
               [(1, 9), (4, 6), (7, 8), (10, 7), (13, 10), (16, 9)],
               [(0, 12), (3, 13), (6, 10), (9, 12), (12, 11), (14, 14), (17, 13)],
               [(4, 0), (3, 4), (5, 8), (3, 11), (6, 14), (4, 17)],
               [(10, 1), (8, 5), (11, 8), (9, 13), (11, 17)],
               [(14, 1), (15, 7), (12, 9), (15, 12), (13, 16), (17, 17)]]
    r = shape(18, 18)
    for n, line in enumerate(strands):
        tone = "EDEFDE"[n]
        for (x0, y0), (x1, y1) in zip(line, line[1:]):
            steps = max(abs(x1 - x0), abs(y1 - y0))
            for i in range(steps + 1):
                paint(r, round(x0 + (x1 - x0) * i / steps), round(y0 + (y1 - y0) * i / steps), tone)
    paint(r, 9, 8, "kk")
    paint(r, 5, 11, "k")
    return join(r)


# Sand slid out over the water as the tide draws back: its sea edge wanders, a wet band and a
# line of foam along it, ripples left behind, a few shells. Each row's edge is set by hand.
EDGE = [40, 40, 41, 43, 44, 44, 44, 45, 45, 45, 44, 43, 43, 43, 43, 42, 41, 41, 42, 44, 45, 46, 46, 46,
        46, 45, 45, 45, 44, 43, 41, 40, 40, 40, 41, 41, 41, 42, 42, 43, 45, 45, 45, 44, 44, 44, 44, 44,
        43, 42, 40, 39, 39, 40, 42, 43, 43, 43, 44, 45, 46, 46, 46, 46, 45, 44, 44, 43, 43, 43, 42, 40,
        39, 39, 39, 40, 41, 41, 40, 39]


def tidesand():
    r = shape(48, 80)
    # rounded off where it meets the water above and below, so it has no straight side
    cap = [5, 10, 15, 19, 23, 27, 29, 33, 35, 36, 38, 40, 41, 42]
    for y, e in enumerate(EDGE):
        e = min(e, cap[y] if y < len(cap) else 48, cap[79 - y] if 79 - y < len(cap) else 48)
        paint(r, 0, y, "+" * max(0, e - 6) + "=" * min(5, e - 1) + "d")
    for x, y, run in ((6, 9, "===="), (9, 10, "++=="), (20, 17, "======"), (4, 26, "==="), (26, 31, "====="),
                      (12, 40, "======="), (30, 47, "===="), (7, 55, "====="), (22, 62, "======"),
                      (15, 72, "===="), (31, 70, "===")):
        paint(r, x, y, run)
        paint(r, x + 1, y + 1, ";" * (len(run) - 1))
    for x, y in ((3, 4), (12, 14), (31, 9), (22, 25), (9, 33), (37, 38), (3, 45), (19, 49), (33, 55), (12, 63),
                 (4, 70), (25, 74), (40, 24), (17, 5), (28, 44)):
        paint(r, x, y, "=")
        paint(r, x + 5, y + 3, "-")
    for x, y in ((14, 6), (33, 22), (8, 35), (25, 52), (36, 60), (18, 66)):
        paint(r, x, y, "DC")
        paint(r, x, y + 1, "--")
    return join(r)


PROPS.update({"climbbranch": climbbranch(), "rug": rug(), "boat": boat(), "barge": barge(), "tangle": tangle(), "tidesand": tidesand()})
# "+" dry sand, "=" wet sand, "-" the shade under a ripple
# the cove's own sand (thatch 5), its wet and shaded tones and its glint
INK.update({c: px.INDEX_OF[k] for c, k in (("+", ("thatch", 5)), ("=", ("siding", 4)), ("-", ("thatch", 4)),
                                           (";", ("thatch", 6)))})
# the greens that grow, lighter than the leaf tones
INK.update({"w": px.INDEX_OF[("lawn", 3)], "e": px.INDEX_OF[("lawn", 5)]})
for name in ("fern", "fernbud", "sprout", "melon"):
    PROPS[name] = [row.replace("y", "w").replace("z", "e") for row in PROPS[name]]
PROPS["shiny"] = ["....F.", "..kFFF", ".kMMF.", "kMFMLk", "kMMLlk", ".kllk.", "..kk.."]

if __name__ == "__main__":
    if "--force" not in sys.argv:
        sys.exit("the story-*.png are the source after the shape pass; --force to reseed")
    for name, rows in PROPS.items():
        px.write_indexed(pic(rows), os.path.join(HERE, f"story-{name}.png"))
    print("wrote", len(PROPS), "heart event props")
