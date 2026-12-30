"""Seed (draft) pictures of the eleven hall keepsakes. Outdoor pieces are drawn for the `home`
palette as the standing decor is, wall pieces for the shared palette as the furniture is.

    python3 art-source/keepsakes/seed.py [--force] [names ...]

Writes `<name>-<frame or season>.png` beside this script. After the hand pass the PNGs are the
source: the script refuses to overwrite a picture unless given `--force`.
"""
import os
import sys

import numpy as np

from kit import HERE, IDX, OUT, canvas, dot, layer, mirror, outline, over, part, px, rect

SEASONS = ("spring", "summer", "fall", "winter")


# ---------------------------------------------------------------- batch 1
def snowdrop_pot():
    a = canvas(16, 32)
    part(a, [  # strap leaves fanning out of the soil
        "..=........@..",
        "..&=......@%..",
        "..&&=..@..%&..",
        "...&=..%.@&=..",
        "...&&=.%.%&...",
        "....&=&&&&=...",
    ], 1, 15)
    for x, y in ((5, 17), (6, 19), (10, 17), (9, 19)):
        dot(a, "-", (x, y))
    part(a, [  # the pot: rim, then the belly narrowing to the foot
        ".hhhhhhhhhh.",
        "EEEEEeeeefff",
        "Eeeeeffffggh",
        ".gggggggggg.",
        ".EEeeeeefff.",
        ".Eeeeeefffg.",
        "..Eeeefffg..",
        "..Eeeffffg..",
        "...Eeffgg...",
        "...ffgggg...",
    ], 2, 21)
    for stem in ((4, 8, 14), (8, 5, 14), (11, 10, 16)):  # stems, hooked over at the top
        x, top, bot = stem
        for y in range(top + 1, bot + 1):
            dot(a, "&", (x, y))
    bell = [".P.", "PPp", "PpF", "%.%"]
    for x, y, s in ((4, 8, -1), (8, 5, 1), (11, 10, 1)):
        dot(a, "%", (x, y), (x + s, y))
        part(a, bell, x + s * 2 - 1, y + 1)
    return [a]


def carved_owl():
    frames = []
    for eyes in (0, 1, 2):
        a = canvas(16, 32)
        part(a, [  # the stump: a sawn top with its rings, dark bark, spreading roots
            "..wwwwwwww..",
            ".wwvVVVVvwv.",
            ".vvwwwwwwvV.",
            ".effgefgfgh.",
            ".effgffgfgh.",
            ".eefgefggfh.",
            ".effgefgfghh",
            "eefg.ffg.ghh",
        ], 2, 23)
        for x, y in ((4, 27), (4, 28), (11, 26)):
            dot(a, "%", (x, y))  # moss in the bark
        part(a, [  # the owl: ear tufts, a round head, folded wings, a pale breast
            "Aa........ab",
            "AAa......abb",
            ".AAAaaaaaab.",
            "AAAAAaaaaabb",
            "AWWWWaaWWWWb",
            "WWWWWwwWWWWw",
            "WWWWWwwWWWWw",
            "WWWWWwwWWWWw",
            "awwwwaawwwwb",
            ".aaaaaaaabb.",
            "baaAWWWWaacc",
            "bcaAWwWwaccc",
            "bcaAWWWWacdc",
            "bcaAwWwWacdc",
            ".cdaAWWaacd.",
            "..bbaaaabc..",
        ], 2, 7)
        for x in (3, 10):
            face = (["YYY", "YOO", "yOO"], ["www", "ccc", "YOY"], ["WWW", "www", "ccc"])[eyes]
            layer(a, face, x, 12)
        layer(a, ["yu", "uU", ".U"], 7, 14)
        for x, y in ((6, 17), (8, 18), (10, 19), (7, 20), (9, 21)):
            dot(a, "v", (x, y))  # carved feather nicks
        layer(a, ["yUy..yUy"], 4, 23)  # claws over the stump's edge
        frames.append(a)
    return frames


def finders_shelf():
    a = canvas(32, 32)
    part(a, [  # cornice
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAA",
        "aaaaaaaaaaaaaaaaaaaaaaaaaaaaab",
    ], 1, 3)
    part(a, ["a" * 27 + "b"] + ["a" + "g" * 26 + "b"] * 20 + ["b" * 27 + "c"], 2, 6)
    rect(a, "h", 3, 7, 28, 8)
    for y in (16, 26):  # the two shelf boards
        rect(a, "A", 3, y, 28, y)
        rect(a, "b", 3, y + 1, 28, y + 1)
    rect(a, "h", 3, 18, 28, 18)
    # top shelf: an ammonite, a blue crystal, an old coin
    part(a, [".WWww.", "WvvvWw", "WvWWvw", "wvWvvv", "wwvvvV", ".VVVV."], 4, 10)
    part(a, ["...B..", ".B.Bn.", ".Bnnn.", "BnnmnM", "nmnmmM", "jjjjJJ"], 13, 10)
    part(a, [".YY.", "YyyY", "Yuyu", "yyuU", ".uU."], 22, 11)
    # bottom shelf: a green bottle, an iron key, a red geode
    part(a, [".aa.", ".SS.", ".Ss.", "SSss", "Sstt", "Sstt", "sttT"], 5, 19)
    part(a, ["LL......", "L.L.....", "lLlllliI", "lIl..i.i", ".....I.I"], 11, 21)
    part(a, ["..kkk.", ".kj!jk", "kj?!:j", "jj!!:J", "Jj::jJ", ".JJJJ."], 21, 20)
    for x, y in ((6, 8), (5, 9), (4, 10), (25, 8), (24, 9), (27, 12), (26, 13)):
        dot(a, "B", (x, y))  # the light on the glass
    rect(a, "a", 15, 27, 16, 27)
    return [a]


def scarecrow():
    frames = []
    for arm in (0, 1, 2):
        a = canvas(32, 32)
        part(a, ["ef", "ef", "ef", "fg"], 15, 27)  # the stake
        part(a, ["qqoozzZ", "qooozzZ", "qoz.ozZ", "HX+.HX+", "H.+..+*"], 13, 24)
        # the still arm, level, with a straw hand
        part(a, ["mmmmmmmm", "mMMMMMMM", "MMMMMMMM"], 6, 16)
        part(a, ["H.H..", "HHXX.", "XHX++", "X.+.."], 2, 15)
        if arm == 0:
            part(a, ["mmmmmmmm", "mMMMMMMM", "MMMMMMMM"], 18, 16)
            part(a, ["..H.H", ".XXHH", "++XHX", "..+.X"], 25, 15)
        elif arm == 1:
            part(a, ["......mm", "....mmmM", "..mmmMMM", "mmmMMM..", "mMMM....", "MM......"],
                 18, 13)
            part(a, ["H.H.H", ".HXH.", ".XX+.", "..+.."], 25, 9)
        else:
            part(a, ["....mmm", "....mmM", "...mmMM", "...mmM.", "..mmMM.", ".mmMM..",
                     "mmMM...", "mMM...."], 18, 11)
            part(a, ["H.H.H", ".HXH.", ".XX+.", "..+.."], 22, 7)
        part(a, [  # the Sunday coat: lapels over a white shirt, gold buttons, a pocket flower
            "nnnmPPPPmmmm",
            "nnmmmPPmmmMM",
            "nmmmMmmMmmMM",
            "nmPPmMyMmmMM",
            "nm53mMmMmmMM",
            "nmm=mMyMmmMM",
            "nmmmmMmMmmMM",
            "nmmmMmyMmmMM",
            "nmmMM..MmmMM",
        ], 10, 15)
        part(a, [  # the round sack head: button eyes, a rosy cheek, a stitched smile
            "..HHHX..",
            ".HHHXXX+",
            "HHXXXXX+",
            "HXOXXOX+",
            "H3XXXX3+",
            "HXgXXgX+",
            ".XXggX+.",
            "..X++*..",
        ], 12, 7)
        part(a, [  # the scarf, striped, one end hanging
            ".43443443.",
            "4332332221",
            "......543.",
            "......WwW.",
            "......432.",
            "......3.2.",
        ], 11, 15)
        part(a, [  # the hat: a felt crown, red band, a daisy and a wide brim
            "...qqooo....",
            "..qqqooooz..",
            "..qqooooozz.",
            "..54443332..",
            "qqqqooooozzz",
            ".zzzzzzzzzz.",
        ], 10, 2)
        layer(a, [".P.", "PYP", ".P."], 17, 3)
        frames.append(a)
    return frames


# ---------------------------------------------------------------- batch 2
def prize_ribbon():
    a = canvas(16, 32)
    for x, y in ((7, 3), (8, 3), (6, 4), (9, 4), (5, 5), (10, 5)):
        dot(a, "O", (x, y))  # the cord
    part(a, ["AAAAAAAAAAAAAa"] + ["AaWWWWWWWWWWab"] * 18 + ["abbbbbbbbbbbbc"], 1, 7)
    rect(a, "c", 3, 9, 12, 9)
    rect(a, "c", 3, 9, 3, 24)
    part(a, [  # the two tails, spreading, ends cut in a swallow tail
        "..5443321.",
        ".543..321.",
        ".543..321.",
        "543....321",
        "5.3....3.1",
    ][0:5], 3, 19)
    part(a, [  # the pleated rosette
        "..Bn.nm...",
        ".BnnnnnmM.",
        "BnnYYyumMM",
        ".nYYyyuUm.",
        "BnYyyuuUMM",
        ".nyyuuUUm.",
        "nnmuUUUmMM",
        ".mmmmmMMM.",
        "..mM.MM...",
    ], 3, 11)
    for x, y in ((5, 12), (10, 12), (4, 16), (11, 16)):
        dot(a, "M", (x, y))  # the pleats
    return [a]


def weathercock():
    def post(a):
        part(a, ["ef"] * 17, 7, 28)
        part(a, ["..eeff..", ".eeeffg.", "Eeeeffgg"], 4, 44)
        part(a, ["L......L", "liiiiiiI", "I......I"], 4, 25)  # the four way cross
        part(a, [".Yu.", "yuuU"], 6, 22)

    side = [  # facing right: comb, beak, breast, the tail plumes arching back
        ".........55...",
        "..YYY...5555..",
        ".YyyyY..AAaa..",
        "Yy...yy.AOayy.",
        "y.YY..yAAaa4..",
        "..yyy.yAab43..",
        ".yu.uyAAaab...",
        ".u..uuAAAaab..",
        ".....aAAaaab..",
        "......aaaab...",
        ".......bbc....",
        ".......yu.....",
        "......uuUU....",
    ]
    arrow = [
        "lI.........L..",
        ".lI........LL.",
        "..liiiiiiiiLLl",
        ".lI........ll.",
        "lI.........l..",
    ]
    quarter = [
        ".......55...",
        "..YY..5555..",
        ".YyyY.AAaa..",
        ".y..yyAOaOy.",
        ".yYY.yAayab.",
        ".u.yyAAAaa4.",
        "..u.uAAAaab.",
        "....aAAaaab.",
        "....aaaaabb.",
        ".....aaabb..",
        "......bbc...",
        ".....yu.....",
        "....uuUU....",
    ]
    front = [
        "..55..",
        "..55..",
        ".AAaa.",
        "AOaaOb",
        ".ayya.",
        ".a44a.",
        "YAaaau",
        "yAaaau",
        "uAaabU",
        ".aabb.",
        "..bc..",
        "..yu..",
        ".uuUU.",
    ]
    back = [
        "..55..",
        "..55..",
        ".aabb.",
        ".aaab.",
        ".uyyu.",
        "uYyyuu",
        "YyuUyu",
        "yuYyUu",
        "uyuuUU",
        ".uUUU.",
        "..bc..",
        "..yu..",
        ".uuUU.",
    ]
    frames = []
    for name in ("r", "qr", "front", "ql", "l", "back"):
        a = canvas(16, 48)
        post(a)
        b = canvas(16, 48)
        if name in ("r", "l"):
            part(b, arrow, 1, 17)
            part(b, side, 1, 6)
        elif name in ("qr", "ql"):
            part(b, ["I.......L.", "liiiiiiiLl", "I.......l."], 3, 18)
            part(b, quarter, 2, 6)
        else:
            part(b, [".LL.", "LiiI", ".II."] if name == "front" else
                    ["L..I", ".ii.", "L..I"], 6, 18)
            part(b, front if name == "front" else back, 5, 6)
        over(a, mirror(b) if name in ("l", "ql") else b)
        frames.append(a)
    return frames


def _barrel(w, h):
    """A barrel `w` by `h`: bulging staves, seams and two iron hoops, lit from the left."""
    b = canvas(w, h)
    for y in range(h):
        inset = 1 if y < 2 or y >= h - 2 else 0
        for x in range(inset, w - inset):
            t = (x - inset) / max(1, w - 2 * inset - 1)
            ch = "A" if t < 0.22 else "a" if t < 0.55 else "b" if t < 0.82 else "c"
            b[y, x] = IDX[ch]
        for x in range(inset + 3, w - inset - 1, 3):
            if b[y, x]:
                b[y, x] = IDX["b" if x < w * 0.55 else "c"]
    for y in (2, h - 4):
        for x in range(w):
            if b[y, x]:
                b[y, x] = IDX["l" if x < w * 0.3 else "i" if x < w * 0.7 else "I"]
                b[y + 1, x] = IDX["I" if x < w * 0.7 else "x"]
    return b


def barrel_fountain():
    frames = []
    for f in range(4):
        a = canvas(32, 32)
        part(a, [  # the stone plinth under the high barrel
            "KKKKKKKKKKKk",
            "kkkkkkkkkjjj",
            "JJJJJJJJJJJJ",
            ".KkkkJKkkj..",
            ".kkkjJkkjj..",
            ".JJJJJJJJJ..",
            ".KKJKkkkkj..",
            ".kkJkkkjjj..",
            ".jjJjjjjJJ..",
            "KKKkkkkkkjjj",
            "kkjjjjjjjJJJ",
        ], 2, 20)
        b = canvas(32, 32)
        b[5:19, 2:14] = _barrel(12, 14)
        layer(b, ["..AAAAAAAA..", ".A<<))))<<b.", "..bbbbbbbb.."], 2, 4)
        over(a, outline(b))
        low = canvas(32, 32)
        low[20:31, 15:31] = _barrel(16, 11)
        layer(low, ["...AAAAAAAAAA...", ".AA<<<<<<<<<<aa.", "AA<))))))))))<bb",
                    ".aa))))))))))bb.", "...bbbbbbbbbb..."], 15, 18)
        over(a, outline(low))
        part(a, ["YYyy.", "uuUyy", "...uU"], 13, 9)  # the brass spout
        for y in range(12, 22):  # the falling water
            dot(a, "^" if (y - f) % 4 == 0 else ">" if (y - f) % 4 in (1, 3) else ")",
                (17, y))
            dot(a, ">" if (y - f) % 4 == 2 else ")", (18, y))
        splash = [((16, 21), (19, 21)), ((15, 21), (20, 21)), ((15, 20), (20, 20)),
                  ((16, 20), (19, 20))][f]
        dot(a, "^", *splash)
        ring = [(21, 21), (22, 21), (23, 22), (24, 21)]
        dot(a, ">", ring[f], (ring[f][0] + 3, ring[f][1]))
        glint = [(6, 5), (7, 5), (9, 5), (8, 5)][f]
        dot(a, ">", glint)
        frames.append(a)
    return frames


def valley_tapestry():
    """One woven picture of the valley; the season swaps the wools."""
    wools = {  # sky, far hill, mid hill, field, field stripe, river, tree, tree light, roof
        "spring": dict(k="B", h="6", m="7", f="6", g="7", r="n", t="8", T="7", c="5"),
        "summer": dict(k="B", h="7", m="8", f="y", g="u", r="m", t="9", T="8", c="4"),
        "fall": dict(k="w", h="c", m="a", f="u", g="U", r="m", t="3", T="a", c="c"),
        "winter": dict(k="n", h="p", m="P", f="P", g="p", r="n", t="T", T="t", c="3"),
    }
    W, H = 42, 22
    out = []
    for season in SEASONS:
        w = wools[season]
        a = canvas(48, 32)
        cloth = canvas(48, 32)
        rect(cloth, "3", 3, 5, 44, 27)  # the madder border
        for x in range(4, 44, 4):
            dot(cloth, "y", (x, 6), (x + 1, 26))
            dot(cloth, "u", (x + 2, 6), (x + 3, 26))
        for y in range(8, 26, 4):
            dot(cloth, "y", (4, y), (43, y + 1))
        x0, y0, x1, y1 = 6, 8, 41, 24
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                far = 12 + int(round(2.2 * np.sin((x - 2) / 5.2)))
                mid = 16 + int(round(1.8 * np.sin((x + 9) / 4.3)))
                ch = w["k"]
                if y >= far:
                    ch = w["h"]
                if y >= mid:
                    ch = w["m"]
                if y >= 20:
                    ch = w["f"] if (x + 2 * y) % 5 else w["g"]
                cloth[y, x] = IDX[ch]
        for i, (x, width) in enumerate(((24, 1), (24, 1), (23, 2), (22, 2), (22, 2), (23, 3),
                                        (25, 3), (26, 4), (25, 5), (23, 6), (22, 7))):
            y = 14 + i
            if y <= y1:
                rect(cloth, w["r"], x, y, x + width - 1, y)
                dot(cloth, "B" if season != "winter" else "P", (x, y)) if i % 3 == 1 else None
        for x, y in ((9, 16), (13, 17), (31, 16)):  # the village
            layer(cloth, ["." + w["c"] + w["c"] + ".", w["c"] * 4, "WWWw", "WeWw"], x, y)
            if season == "winter":
                layer(cloth, [".PP.", "P..p"], x, y)
        for x, y in ((7, 13), (18, 14), (35, 13), (37, 19), (16, 19)):
            hi, lo = w["T"], w["t"]
            layer(cloth, ["..%s.." % hi, ".%s%s%s." % (hi, hi, lo), hi + hi + lo * 3,
                          "." + lo * 3 + ".", "..g.."], x, y)
            if season == "spring":
                dot(cloth, "P", (x + 2, y + 1), (x + 1, y + 2), (x + 3, y + 3))
            if season == "winter":
                dot(cloth, "P", (x + 2, y), (x + 1, y + 1), (x, y + 2))
        for x, y in ((8, 9), (14, 11), (33, 9), (20, 18), (8, 21), (34, 23), (13, 23),
                     (30, 21), (39, 10), (25, 10)):
            if y < 11 or season != "winter":  # loose weft threads
                dot(cloth, "p" if season == "winter" else w["m" if y > 15 else "k"],
                    (x, y), (x + 1, y))
        if season == "winter":
            for x, y in ((9, 9), (15, 10), (22, 9), (29, 11), (35, 9), (39, 11), (12, 12)):
                dot(cloth, "P", (x, y))
        else:  # a sun or a cloud
            layer(cloth, [".YY.", "YYyy", ".yy."] if season != "spring" else
                  ["..PP..", ".PPPPp", "PPPppp"], 29, 9)
        over(a, outline(cloth))
        rect(a, "e", 6, 24 + 1, 41, 25)
        for x in range(4, 44, 3):  # the fringe
            dot(a, "y", (x, 28), (x, 29))
            dot(a, "u", (x + 1, 28))
            dot(a, "O", (x, 30), (x + 2, 28))
        part(a, ["e" * 44], 2, 3)
        part(a, ["YY", "yu", "uU"], 1, 2)
        part(a, ["YY", "yu", "uU"], 45, 2)
        for x in (10, 36):
            dot(a, "O", (x, 1), (x + 1, 0))
        out.append(a)
    return out


# ---------------------------------------------------------------- batch 3
def bunting():
    frames = []
    cols = [("5", "4", "3"), ("Y", "y", "u"), ("B", "n", "m"), ("W", "w", "v"),
            ("@", "%", "&"), ("?", "!", ":")]
    sag = lambda x: 6 + int(round(7 * (1 - ((x - 23.5) / 20.5) ** 2)))
    for f in range(4):
        a = canvas(48, 32)
        for x in (2, 43):
            part(a, [".YY.", "yuuU"], x - 1, 1)
            part(a, ["ef"] * 26, x, 4)
            part(a, ["..ef..", ".KKkj.", "KkkjjJ"], x - 2, 28)
        for x in range(4, 43):
            y = sag(x)
            dot(a, "O", (x, y))
            if abs(sag(x + 1) - y) > 1:
                dot(a, "O", (x, y + 1))
        for i, (hi, mid, lo) in enumerate(cols):
            x = 6 + i * 6
            y = sag(x + 2) + 1
            s = [0, 1, 0, -1][(f + i) % 4]
            flag = canvas(48, 32)
            for row, width in enumerate((5, 5, 4, 3, 2, 1, 1)):
                dx = 0 if row < 2 else s if row < 5 else 2 * s
                off = x + (5 - width) // 2 + dx
                for k in range(width):
                    ch = hi if k == 0 else lo if k == width - 1 and width > 2 else mid
                    flag[y + row, off + k] = IDX[ch]
            over(a, outline(flag))
        frames.append(a)
    return frames


def _bird(name, x, y, flip=False, w=24, h=32):
    b = px.read_indexed(os.path.join(HERE, "..", "objects", f"bird-{name}.png"))
    if flip:
        b = mirror(b)
    a = canvas(w, h)
    a[y:y + b.shape[0], x:x + b.shape[1]] = b
    return a


def bird_table():
    def table():
        a = canvas(24, 32)
        part(a, ["ef"] * 11, 11, 20)
        part(a, ["eeefffgg", "..effg..", "...ef..."], 8, 20)
        part(a, ["...efff...", ".eeeeffgg.", "eee....ggg"], 7, 28)
        part(a, [  # the tray seen from a little above, with seed in it
            ".aaaaaaaaaaaaaaaaaa.",
            "Aacccccccccccccccccb",
            "Aacddddddddddddddccb",
            "Aaddddddddddddddddcb",
            "AAAAAAAAAAAAAAAAAaab",
            "bbbbbbbbbbbbbbbbbccc",
        ], 2, 14)
        for x, y in ((5, 16), (7, 17), (9, 16), (14, 17), (16, 16), (18, 17), (12, 16), (6, 17)):
            dot(a, "y", (x, y))
        for x, y in ((8, 17), (15, 17), (11, 17)):
            dot(a, "u", (x, y))
        return a

    frames = []
    for who in ([], [("down", 1, 2, False)], [("sit", 3, 7, False)], [("peck", 3, 7, False)],
                [("sit", 1, 7, False), ("peck", 12, 7, True)]):
        a = table()
        for name, x, y, flip in who:
            over(a, _bird(name, x, y, flip))
        frames.append(a)
    return frames


FOOD = {
    "bread": ["..AAAAa..", ".AbAAbAab", "AabAabaab", "Aaaaaaabb", ".bbbbbbc."],
    "pie": ["..aaaaa..", ".aAbAbAb.", "aAbAbAbAc", "bbbbbbbbc", ".VVVVVVV."],
    "tart": ["..AAAAA..", ".A3?3?3a.", "A?3?3?3?c", "abbbbbbbc", ".VVVVVVV."],
    "jug": [".P5.Y.", "5Y5PYP", ".=%&=.", "..&=..", ".Bnnm.", ".BnmM.", ".BnmM.", ".nmmM."],
    "radish": ["..@..%..", ".@&%@&..", "%.54&45.", ".5443544P", "WWWwwwvv", ".vvvVVV."],
    "greens": ["..@.%@%..", ".@%@&%&@.", "%&@%&@%&=", "BBBnnnnmm", ".nnmmmmM.", "..MMMMM.."],
    "melon": ["....5.....", "...454....", "..44O44...", ".4O444O3..", "PPPPPPPpp.",
              "&&&&&&&=="],
    "corn": ["..@......", "@%YyYyYy.", ".&yuyuyuU", "@%YyYyYy.", "..=......"],
    "tomato": ["..%...%..", ".5%5.4%4.", "544354432", "WWwwwwwvv", ".vvVVVVV."],
    "pumpkin": ["....g=....", ".AAagaab..", "AAbaAabbc.", "Aabaaabbcc", "Aabaaabbcc",
                ".abbabbcc.", "..bccccc.."],
    "apples": ["..%...%...", ".54..Y4...", "5443y44354", "AaaaaaaaAb", ".bbbbbbbc."],
    "roast": ["...eeee...", "..EEeeef..", "WEEeeeffgW", "WeeeefffgW", "PPPppppFFF",
              ".FFFFFFDD."],
    "stew": ["....l.....", "...l......", ".llllliiI.", "lIbabaabIx", "llIIIIIIxx",
             "lIIIIIIIxx", ".IIIIIxxx."],
    "candle": [".Y.", "Yy.", ".u.", "WWw", "WWv", "Wwv", "Wwv", "YyU", "uuU"],
    "holly": ["=....=", "%&55&%", ".&43&.", "......"],
}


def feast_table():
    spreads = {  # (food, x, bottom row)
        "spring": [("bread", 3, 19), ("greens", 12, 17), ("jug", 22, 17), ("radish", 28, 19),
                   ("pie", 37, 18)],
        "summer": [("melon", 3, 19), ("corn", 14, 20), ("jug", 22, 16), ("tart", 27, 19),
                   ("tomato", 37, 17)],
        "fall": [("pumpkin", 3, 18), ("apples", 13, 20), ("roast", 21, 18), ("bread", 32, 17),
                 ("pie", 36, 21)],
        "winter": [("candle", 4, 17), ("bread", 8, 20), ("stew", 19, 18), ("holly", 29, 20),
                   ("pie", 34, 19), ("candle", 43, 17)],
    }
    out = []
    for season in SEASONS:
        a = canvas(48, 32)
        legs = canvas(48, 32)
        for x in (4, 40):
            layer(legs, ["aabc"] * 8 + ["AAabbc"], x, 22)
        rect(legs, "b", 8, 26, 39, 26)
        over(a, outline(legs))
        top = canvas(48, 32)
        rect(top, "a", 2, 9, 45, 19)
        rect(top, "A", 2, 9, 45, 9)
        rect(top, "A", 1, 20, 46, 20)
        rect(top, "b", 1, 21, 46, 21)
        rect(top, "c", 1, 22, 46, 22)
        for x0, x1, y in ((4, 11, 11), (30, 42, 11), (3, 8, 18), (36, 44, 18), (14, 22, 18)):
            rect(top, "b", x0, y, x1, y)
        over(a, outline(top))
        rect(a, "W", 3, 12, 44, 16)  # the runner
        rect(a, "w", 3, 16, 44, 16)
        rect(a, "3", 3, 15, 44, 15)
        for name, x, bottom in spreads[season]:
            part(a, FOOD[name], x, bottom - 3 - len(FOOD[name]) + 1)
        out.append(a)
    return out


PIECES = {
    "snowdrop-pot": snowdrop_pot, "carved-owl": carved_owl, "finders-shelf": finders_shelf,
    "scarecrow": scarecrow, "prize-ribbon": prize_ribbon, "weathercock": weathercock,
    "barrel-fountain": barrel_fountain, "valley-tapestry": valley_tapestry, "bunting": bunting,
    "bird-table": bird_table, "feast-table": feast_table,
}
SEASONAL = ("valley-tapestry", "feast-table")


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or list(PIECES)
    for n in names:
        for i, a in enumerate(PIECES[n]()):
            path = os.path.join(HERE, f"{n}-{SEASONS[i] if n in SEASONAL else i}.png")
            if os.path.exists(path) and "--force" not in sys.argv:
                sys.exit(f"{path} exists: the PNG is the source (--force to overwrite)")
            px.write_indexed(a, path)
        print(n, a.shape[1], "x", a.shape[0])


if __name__ == "__main__":
    main()
