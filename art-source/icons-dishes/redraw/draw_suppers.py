"""Note 146 G4: the four heart suppers, first batch of 16, on the dish kit of `draw_dishes.py`.

Two steps a dish: the build on the shape kit, then marks placed by hand (`put`, `stamp`). The
dishes the kit could not carry are hand-placed maps (`hand`, one letter a pixel from `LEG`). Each
dish has its own vessel or outline, so the 16 differ in shape: a hung cook pot, a skillet, a
casserole, a footed glass, a pie slice, a pasty, a shell pie and so on.

    python3 art-source/icons-dishes/redraw/draw_suppers.py [--write]

It always writes the review sheet art-source/build/review/pc-G04-dishes-sheet.png, and the
icons only with --write.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import draw_dishes as dd  # noqa: E402
from draw_dishes import P, R, dg, ell, plate, poly, put, px, shapes, stamp, tube  # noqa: E402

KALE = R("lawn", 0, 2, 3, 5, 6)
CORN = R("gold", 0, 2, 3, 4, 4)
CRUST = R("amber", 0, 1, 2, 3, 4)
WOODEN = R("bark", 0, 2, 3, 4, 5)
CREAM = R("cream", 0, 2, 3, 4, 4)


LEG = {
    "o": ("amber", 0), "n": ("amber", 1), "d": ("amber", 2), "c": ("amber", 3), "C": ("amber", 4),
    "h": ("gold", 1), "g": ("gold", 2), "l": ("gold", 3), "G": ("gold", 4),
    "O": ("root", 0), "v": ("root", 1), "w": ("root", 2), "W": ("root", 3), "V": ("root", 4),
    "k": ("lawn", 0), "D": ("lawn", 2), "M": ("lawn", 3), "L": ("lawn", 5), "u": ("lawn", 6),
    "q": ("skin", 1), "r": ("skin", 2), "s": ("skin", 3), "p": ("skin", 4), "P": ("skin", 5),
    "R": ("fruit", 0), "S": ("fruit", 2), "T": ("fruit", 3),
    "a": ("glass", 0), "b": ("glass", 1), "e": ("glass", 2), "f": ("glass", 3),
    "0": ("moss", 0), "1": ("moss", 1), "3": ("moss", 3), "4": ("moss", 4),
    "x": ("bark", 0), "y": ("bark", 2), "z": ("bark", 3), "Y": ("bark", 4), "Z": ("bark", 5),
    "i": ("cream", 0), "I": ("cream", 2), "j": ("cream", 3), "J": ("cream", 4),
}


def hand(a, rows, y0=0):
    """Hand-placed pixels over `a` (None: a clear icon), rows from y0 down; '.' keeps `a`."""
    a = np.zeros((16, 16), np.uint8) if a is None else a
    assert all(len(r) <= 16 for r in rows), [r for r in rows if len(r) > 16]
    return stamp(a, 0, y0, rows, LEG)


def alder():
    # Alder's Plate: three stuffed kale rolls in a stack, honey running over them
    a = plate([
        P(ell(4.6, 10.0, 3.8, 2.9), KALE),
        P(ell(11.4, 10.0, 3.8, 2.9), KALE),
        P(ell(8.0, 6.0, 4.4, 3.3), KALE),
    ])
    put(a, [(6, 3), (7, 3), (8, 3), (9, 3), (6, 4), (7, 4), (9, 4), (6, 5), (9, 5), (9, 6)], ("gold", 3))
    put(a, [(6, 6), (9, 7), (9, 8)], ("gold", 2))
    put(a, [(6, 3), (7, 3)], ("gold", 4))
    put(a, [(7, 6), (8, 7)], ("lawn", 5))
    put(a, [(3, 9), (4, 10), (5, 11), (12, 9), (11, 10), (12, 11)], ("lawn", 2))
    return put(a, [(3, 11), (13, 10)], ("lawn", 4))


def aldreth():
    # Lane's Pot: a black cook pot hung by its hoop, a fried egg on top of potato
    iron = R("stone", 0, 1, 2, 3, 4)
    a = shapes(
        P(tube((1.8, 7.0, 0.6), (3.4, 2.6, 0.6), (8.0, 0.8, 0.6), (12.6, 2.6, 0.6), (14.2, 7.0, 0.6)),
          R("stone", 0, 0, 1, 2, 3)),
        P(ell(8.0, 8.2, 7.2, 7.0), iron, clip=(0, 8.0, 16, 16)),
        P(ell(8.0, 8.2, 7.4, 2.8), iron),
        P(ell(4.8, 7.0, 2.6, 2.2), R("bark", 0, 2, 3, 4, 6)),
        P(ell(9.8, 7.0, 4.4, 2.6), R("cream", 1, 3, 4, 4, 4)),
    )
    hand(a, [".......iiiii....", "......iJllcJi...", "......iJlcdJji..", "...ZYy.iJJJjji..",
             "...Yzy..iiiii..."], 4)
    put(a, [(5, 5), (4, 5)], ("bark", 6))
    put(a, [(3, 11), (3, 12), (4, 13)], ("stone", 4))
    return put(a, [(4, 15), (11, 15)], ("stone", 0))


def barnaby():
    # Barnaby's Pie: one slice, the wine dark filling on its cut face, corn on the crust and in it
    return hand(None, [
        "................",
        "...........ooo..",
        ".........ooCCco.",
        ".......oolGcCco.",
        ".....ooCcglccdo.",
        "...oolGcCcccGgdo",
        ".ooCCglcclGccddo",
        "oCCcccccccglcddo",
        "ooooooooooooocdo",
        "oWVWwwWVwwwwodco",
        "oWwlGwwwWwGlodco",
        ".ovglvWwwvgvodo.",
        ".oovvvvvlgvvodo.",
        "..oCccccccddddo.",
        "...ooooooooooo..",
    ])


def bramwell():
    # Bramwell's Hash: a forged skillet from above, handle up to the right, wheat hash in it
    iron = R("silver", 0, 1, 2, 3, 4)
    a = shapes(
        P(tube((10.6, 5.6, 1.5), (14.2, 1.8, 1.6)), iron),
        P(ell(6.8, 9.8, 6.8, 5.8), iron),
        P(ell(6.8, 9.2, 5.6, 4.4), R("silver", 0, 0, 0, 1, 1), outline=False),
        P(ell(6.6, 8.6, 4.8, 3.8), R("gold", 0, 1, 2, 3, 4)),
    )
    # diced and browned lumps, a green herb leaf
    stamp(a, 3, 5, ["..GlnCc.", "Gllgnccd", "lgnnLDnG", "nnCCnngl", "GlCcdnll", "lgnddGlg", ".nGlnlg."], LEG)
    return put(a, [(14, 1), (13, 2), (12, 3)], ("silver", 4))


def cuthbert():
    # Cuthbert's Plate: two thick leeks side by side, white root ends and green tops, honey over them
    return hand(plate([]), [
        "................",
        "...........kk.kk",
        "..........kLLkMk",
        "......iiikuLMLDk",
        "...iiiJJJuuLLMk.",
        "..iJJGlJjuLLMkk.",
        ".iJJjlljjkkMDk..",
        "i.ijjgjiiikkkkkk",
        ".i.iiiiiiikuLMLk",
        "..iiJJJJJuuLLMk.",
        ".iJJGlJjjuLMMkk.",
        "i.iJlgjjjkkkk...",
        ".i.iigiii.......",
    ])


def dorrie():
    # Dorrie's Bowl: a footed glass with two peach halves, honey running down between them
    return hand(None, [
        "................",
        "....qqq.........",
        "..qqPPpqqqqq....",
        ".qPJppsqPPppqq..",
        ".qPpplGlJpppsq..",
        ".qppsllglppssTq.",
        ".qpssqlqplpsTTq.",
        ".aqssTgqplsTTqa.",
        "aaaaaaaagaaaaaaa",
        "afebblbbbbbbbbba",
        ".afebbbbbbbbbba.",
        "..aaebbbbbbbaa..",
        "....aaabbaaa....",
        "......aeba......",
        "....aafebbaa....",
        "....aaaaaaaa....",
    ])


def fitch():
    # Fitch's Hash: a baked apple with its top cut off, kale hash heaped out of it
    return plate([
        P(ell(5.2, 9.4, 4.4, 4.0), R("fruit")),
        P(ell(10.8, 9.4, 4.4, 4.0), R("fruit"), seam=False),
        P(ell(8.0, 6.8, 5.4, 1.8), R("cream", 1, 3, 4, 4, 4)),
        P(ell(5.4, 5.0, 2.4, 2.2), KALE),
        P(ell(10.6, 5.0, 2.4, 2.2), KALE),
        P(ell(8.0, 3.6, 2.8, 2.8), KALE),
    ], [(6, 5, ("cream", 4)), (10, 4, ("cream", 4)), (11, 5, ("fruit", 3)), (7, 4, ("fruit", 3)),
        (8, 2, ("lawn", 6)), (9, 6, ("gold", 3)), (3, 8, ("cream", 4)), (13, 10, ("fruit", 1))])


def hattie():
    # Hattie's Supper: a corn cob leaning over the plate in its husk, half a boiled egg before it
    a = plate([
        P(tube((4.6, 8.8, 2.4), (9.4, 5.4, 2.8), (13.4, 2.6, 1.6)), CORN),
        dd.leaf((0.6, 4.2), (5.4, 9.8), 1.9, KALE),
        dd.leaf((9.4, 9.6), (1.4, 10.4), 1.6, KALE),
        P(ell(10.8, 9.8, 4.2, 3.4, -10), R("cream", 1, 3, 4, 4, 4)),
    ])
    put(a, [(6, 6), (8, 7), (8, 5), (10, 4), (9, 6), (12, 4), (12, 2), (6, 7), (10, 5)], ("gold", 2))
    put(a, [(7, 7), (11, 5), (13, 3)], ("gold", 1))
    return hand(a, ["..........ll....", ".........lGlc...", ".........llcd...", "..........cd...."], 8)


def hester():
    # Hester's Plate: wheat noodles wound up like a ball of wool, a loose end, a fork standing in it
    return hand(plate([]), [
        "............aa..",
        "...........afa..",
        "....ooooo..afa..",
        "..ooGllllgafo...",
        ".oGlhhhhllaeo...",
        ".olhGGllhhllo...",
        "oGhGlhhlghlhlo..",
        "olhlhGllhlhlho..",
        "oGlhGlhhglhlgo..",
        "olhGlhGlhlhlho..",
        "oglhhGlhhlhlgo..",
        ".oghGlhglhlgo...",
        "..ooggghggoooll.",
        "....oooooo.oggo.",
    ])


def linnet():
    # Linnet's Bowl: a wide shallow sage dish, a peach half with its stone up, leek rings beside it
    sg = R("sage", 0, 1, 2, 3, 4)
    a = shapes(
        P(poly((5.4, 13.0), (10.6, 13.0), (10.0, 15.2), (6.0, 15.2)), sg),
        P(ell(8.0, 8.8, 7.8, 5.4), sg, clip=(0, 9.0, 16, 16)),
    )
    put(a, [(x, 9) for x in range(1, 15)], ("sage", 3))
    put(a, [(2, 9), (3, 9), (5, 9)], ("sage", 4))
    return hand(a, [
        ".....qqqqqq.....",
        "...qqPPpppsqq...",
        "..qPJppqqpppsq..",
        "..qPppqnnyqpTq..",
        "..qpppqdnnqsTq..",
        ".kkkppqnyyqsTkk.",
        "kuJukpsqqqsTkJuk",
        "kJLJLksssTTkuLJk",
        "kuJukkkqqqkkuJuk",
    ])


def pim():
    # Pim's Plate: one big frilly kale leaf to dip in a small pot of honey
    a = plate([
        P(ell(11.0, 9.6, 4.2, 4.2), WOODEN),
        P(ell(11.0, 6.8, 4.2, 1.8), R("bark", 0, 3, 4, 5, 6)),
    ])
    put(a, [(9, 6), (10, 6), (11, 6), (12, 6), (9, 7), (10, 7), (11, 7), (12, 7), (12, 8), (12, 9)], ("gold", 3))
    put(a, [(9, 6), (10, 6)], ("gold", 4))
    put(a, [(12, 10), (11, 7)], ("gold", 2))
    return hand(a, [
        "...kk.kk........",
        "..kLLkLMk.......",
        ".kuLLuLMMk......",
        ".kLMLuMLk.......",
        "kLLLuLLMMk......",
        "kMLMuLMLk.......",
        ".kLuLLMDk.......",
        "kLMuMLMk........",
        "kMDuMDk.........",
        ".kkuLk..........",
        "...kuuk.........",
        "....kkk.........",
    ])


def podge():
    # Podge's Pot: a clay casserole with two ears, a chanterelle and a corn cob standing out of it
    clay = R("dirt", 0, 1, 1, 2, 3)
    a = shapes(
        P(ell(1.6, 10.8, 1.6, 1.6), clay),
        P(ell(14.4, 10.8, 1.6, 1.6), clay),
        P(poly((1.6, 8.4), (14.4, 8.4), (13.2, 15.2), (2.8, 15.2)), clay),
    )
    put(a, [(x, 9) for x in range(2, 14)], ("dirt", 3))
    put(a, [(3, 9), (4, 9), (6, 9)], ("dirt", 4))
    put(a, [(x, 10) for x in range(3, 13)], ("dirt", 0))
    put(a, [(5, 12), (8, 13), (10, 12)], ("dirt", 3))
    return hand(a, [
        "...........oo...",
        "nnn..nnn..oGlo..",
        "nCCnnCCcn.olgo..",
        "nCcCCccdnoGllgo.",
        ".nccdcddnolGlho.",
        "..ndcndn.oGlggo.",
        "..nCcdn..ollGho.",
        "...nCdn..oGglgo.",
        "...nCdn..olghgo.",
    ])


def rufus():
    # Rufus's Pie: a half moon pasty with a crimped rim, bitten end open on creamed corn
    a = shapes(
        P(ell(8.0, 12.4, 7.8, 9.0), CRUST, clip=(0, 0, 16, 12.4)),
        P(tube((1.4, 12.2, 1.4), (8.0, 13.2, 1.5), (14.6, 12.2, 1.4)), R("amber", 0, 2, 3, 4, 4)),
        P(ell(12.6, 9.2, 2.8, 3.6, -20), CREAM),
    )
    put(a, [(11, 7), (11, 8), (13, 9), (11, 10)], ("gold", 3))
    put(a, [(12, 8), (13, 10)], ("gold", 2))
    put(a, [(5, 7), (6, 6), (8, 8), (9, 7), (3, 9), (4, 8)], ("amber", 1))
    put(a, [(2, 13), (5, 12), (7, 13), (10, 12), (13, 13)], ("amber", 0))
    return put(a, [(7, 4), (4, 6), (3, 7)], ("gold", 4))


def tilda():
    # Tilda's Bowl: a deep turned wooden bowl of kale, a wooden spoon standing in it
    a = shapes(
        P(tube((10.0, 7.0, 0.9), (13.0, 2.6, 0.9)), WOODEN),
        P(ell(13.2, 2.2, 1.9, 2.0), WOODEN),
        P(ell(4.6, 6.0, 3.0, 2.6), KALE),
        P(ell(8.4, 4.6, 3.2, 3.0), KALE),
        P(ell(11.0, 6.8, 2.4, 1.8), KALE),
        P(poly((0.8, 7.4), (15.2, 7.4), (13.0, 14.0), (10.6, 15.4), (5.4, 15.4), (3.0, 14.0)), WOODEN),
        P(poly((0.6, 7.0), (15.4, 7.0), (15.2, 9.2), (0.8, 9.2)), R("bark", 0, 3, 4, 5, 6)),
    )
    put(a, [(x, 8) for x in range(2, 14)], ("bark", 5))
    put(a, [(2, 8), (3, 8), (5, 8)], ("bark", 6))
    put(a, [(5, 11), (6, 11), (7, 12), (8, 12), (10, 10), (11, 10)], ("bark", 2))
    return put(a, [(6, 4), (8, 5), (4, 5), (10, 4)], ("lawn", 6))


def toby():
    # Toby's Pie: a small pie baked as a ribbed cockle shell, corn spilling at the hinge
    return hand(None, [
        ".....oo..oo.....",
        "...ooCCooCCoo...",
        "..oCCCdCCdccco..",
        ".ooCCcdCcdccdoo.",
        "oCCdCcdCcdcdccco",
        "oCCcdcdCcdcdccdo",
        "oCcccdcccccdccdo",
        ".oodcdcdcdcdcoo.",
        ".oCcdccdcdcddno.",
        "..oocdcdcdcnoo..",
        "...ooGloGloo....",
        "..oGlohlgoGlo...",
        "..olgoGlhoghoo..",
        ".oCccccccccddno.",
        "..oooooooooooo..",
    ])


def walter():
    # Walter's Hash: a whole striped perch on a bed of wheat, across a long wooden board
    return hand(None, [
        ".....00.000....R",
        "..00001331300.RT",
        ".044441441440RTS",
        "04x4441441433RSR",
        "044j0j1jj1j30RTS",
        ".000jjjjjj00..RT",
        ".oloRS000RSolo.R",
        "oGlgGRlGgRlGglgo",
        "xoohooohoohooohx",
        "xZZYYYZYYYYzYzzx",
        "xYzzzYzzzzyzzyyx",
        "xxxxxxxxxxxxxxxx",
    ], 3)


NAMES = {"alder": "Alder's Plate", "aldreth": "Lane's Pot", "barnaby": "Barnaby's Pie",
         "bramwell": "Bramwell's Hash", "cuthbert": "Cuthbert's Plate", "dorrie": "Dorrie's Bowl",
         "fitch": "Fitch's Hash", "hattie": "Hattie's Supper", "hester": "Hester's Plate",
         "linnet": "Linnet's Bowl", "pim": "Pim's Plate", "podge": "Podge's Pot",
         "rufus": "Rufus's Pie", "tilda": "Tilda's Bowl", "toby": "Toby's Pie",
         "walter": "Walter's Hash"}
APPROVED = ["baked-potato", "bread", "cheese-melt", "fisher-stew", "fried-egg", "garden-salad",
            "harvest-hotpot", "hearty-omelette", "herb-tea", "honey-cake", "inn-custard",
            "innkeepers-roast", "market-pie", "mayo-slaw", "mushroom-stew", "pumpkin-soup"]


def build():
    return {k: np.asarray(globals()[k](), np.uint8) for k in NAMES}


def review(built):
    pal = px.variant_palette("home")
    def pic(a):
        return Image.fromarray(px.to_rgba(a, pal), "RGBA")
    cells = [(n, pic(built[k])) for k, n in NAMES.items()]
    cells += [(k, pic(px.read_indexed(os.path.join(dd.OUT, f"icon-good-{k}.png")))) for k in APPROVED]
    cw, ch, per = 128, 118, 8
    im = Image.new("RGBA", (per * cw + 8, 4 * ch + 112), (235, 218, 206, 255))
    d = ImageDraw.Draw(im)
    ink = (60, 40, 30, 255)
    y0 = 18
    for k, (n, p) in enumerate(cells):
        if k in (0, 16):
            d.text((8, y0 + (k // per) * ch - 14 + (18 if k else 0)), ("New" if k == 0 else "Approved, to compare") + ", 6x and 1x", fill=ink)
        x, y = 8 + (k % per) * cw, y0 + (k // per) * ch + (18 if k > 15 else 0)
        im.alpha_composite(p.resize((96, 96), Image.NEAREST), (x, y))
        im.alpha_composite(p, (x + 100, y + 40))
        d.text((x, y + 98), n, fill=ink)
        im.alpha_composite(p, (8 + (k % 16) * 20, 4 * ch + 64 + (k // 16) * 20))
        im.alpha_composite(p.resize((32, 32), Image.NEAREST), (340 + (k % 16) * 40, 4 * ch + 40 + (k // 16) * 35))
    out = os.path.join(dd.ROOT, "art-source", "build", "review")
    os.makedirs(out, exist_ok=True)
    im.convert("RGB").save(os.path.join(out, "pc-G04-dishes-sheet.png"))


if __name__ == "__main__":
    done = build()
    review(done)
    if "--write" in sys.argv:
        for key, art in done.items():
            px.write_indexed(art, os.path.join(dd.OUT, f"icon-good-{key}-supper.png"))
        print("wrote", len(done))
