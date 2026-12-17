"""V6r1 (note 136, V6 ruling on the ruined room): the ruin pieces for the ruined hall key frame.

    python3 art-source/interiors/kingdom/seed_ruin.py

FROZEN = True. Writes `art-source/interiors/kingdom/ruin/*.png`: flat floor pieces (holes, dust, cracks, planks), rubble
heaps and fallen beams, broken trestles, weeds, vines and cobwebs, and ruined variants of the existing hall pieces (torn
hangings, the six reward objects, the tank, the board, the plaque, the hearths, the high seat). Shapes are explicit ASCII
and hand lists in the established palette; the variants derive from the restored PNGs by greying, erasing rects and
painting pixels, so a ruined piece keeps the restored piece's footprint. No noise. A hand draw round replaces the
textures later. Refuses to overwrite without --force.
"""
import importlib.util
import os
import sys

import numpy as np

FROZEN = True
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "ruin")
_spec = importlib.util.spec_from_file_location("kseed", os.path.join(HERE, "seed.py"))
ks = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ks)
px = ks.px

R = px.INDEX_OF
LEG = {}
for i in range(5):
    LEG[str(i)] = R[("stone", i)]
for ch, r, s in [("A", "bark", 0), ("a", "bark", 1), ("b", "bark", 2), ("c", "bark", 3), ("d", "bark", 4), ("e", "bark", 5),
                 ("P", "timber", 0), ("p", "timber", 1), ("q", "timber", 2), ("r", "timber", 3), ("s", "timber", 4),
                 ("d", "bark", 4), ("D", "dirt", 2), ("E", "dirt", 3), ("F", "dirt", 4), ("f", "dirt", 1),
                 ("L", "leaf", 1), ("l", "leaf", 2), ("m", "leaf", 3), ("n", "leaf", 4), ("o", "leaf", 5),
                 ("w", "linen", 3), ("x", "linen", 2), ("y", "linen", 4), ("U", "soil", 0), ("u", "soil", 1)]:
    LEG[ch] = R[(r, s)]
LEG["K"] = R[("stone", 0)]
LEG["D"], LEG["E"], LEG["F"] = R[("stone", 2)], R[("stone", 3)], R[("stone", 4)]  # dust is pale stone grit
LEG["N"] = R[("stone", 4)]
LEG["M"] = R[("stone", 3)]
LEG["."] = 0


def art(rows):
    w = max(len(r) for r in rows)
    return np.array([[LEG[c] for c in r.ljust(w, ".")] for r in rows], np.uint8)


PIECES = {}
PIECES["hole-a"] = art([
    "....22333322....", "..2233111133222.", ".23311KKKK11332.", "2331KKUUUKKK1332", "231KKUUUUUUKK132",
    "231KUUUUUUUUK132", "2331KKUUUUKKK132", ".2331KKKKKK1332.", "..22331111332...", "....2233332....."])
PIECES["hole-plank"] = art([
    "...a.bb.....c.....", "..bcdd.KKK.dcb....", ".bcd.KKKKKKK.dcb..", ".cd.KKUUUUUKK.dc..", "bcd.KKUUUUUUKKdcb.",
    "cd..KUUUUUUUUKK.d.", ".cd.KKUUUUUUKKKdcb", ".bcd.KKUUUUKK.dcb.", "..bcd.KKKKKK.dcb..", "...bcdd...dddcb...",
    ".....bb..b........"])
PIECES["hole-long"] = art([
    "..2233333322222233332.........", ".23311111111KKK11111132.......", "2311KKKKKKKKKUUKKKKKK1132.....",
    "231KKUUUUUUUUUUUUUUUKK132....", "2311KKUUUUUUUUUUUUUKKK1332....", ".2331KKKKKKUUUUKKKKK11332.....",
    "..22331111KKKKK111133222.....", "....2233332233333322........."])
PIECES["hole-big"] = np.kron(PIECES["hole-a"], np.ones((2, 2), np.uint8))
PIECES["wall-gap"] = art([
    "..11111...", ".1KKKKK1..", "1KKUUKKK11", "1KKUUUKK1.", ".1KKKK11..", "..2111322.", "...23.2..."])
PIECES["rubble-a"] = art([
    "....2332....", "...233432...", ".2.1233321..", ".1223344322.", "12333344333211", "0112233322110", ".000111110000"])
PIECES["rubble-b"] = art([
    "......23.........", ".....2343...23...", "...2.23332.2432..", "..2332233322332..", ".233433233433321.",
    "12334443233444321", "1233344433344433221", ".11223333223333211", "..0001122111122100", "....00000000000000"])
PIECES["rubble-c"] = art([
    ".........23......................", "........2343...........23.......", ".......234432.........2343......",
    "...2..2344432....2...233432.....", "..232.23444332..232.2334432.2...", ".2343223444433222343223333322332.",
    "233433234443343334432333233343321", "2334433344333344333433332333443321", "12334433323333443333333433334333221",
    ".112334432233334433234433334433221", "..11233332223333333233333333332211", "...011223321122333322112233322110",
    "....000112211001122111001122110..", "......00000000000000000000000000."])
PIECES["dust-a"] = art([
    "...DDEEEEDD...", ".DDEEEFFEEEDD.", "DDEEEFFFFEEDD.", ".DDEEEEEEEDD..", "...DDDDDDD...."])
PIECES["dust-b"] = art([
    "....DDEEDD..........DDD.......", "..DDEEEEEEDD...DDDDEEEEEDD....", ".DDEEEFFEEEDDDDEEEEEFFEEEEDD..",
    "DDEEEEEEEEEEEEEEEEEEEEEEEDDD..", ".DDDEEEEDDDDDDEEEEDDDDDDD....."])
PIECES["beam-a"] = art([
    "....................................", "..PppppqqqqqqqqrrrqqqqqqqqqqqppP.....", ".PpqqqqqrrrrrrrrrrrrrrrrrrrrrqqpPP...",
    "PpqqrrrrrrrssrrrrrrrrrsrrrrrrrqqpP...", "PPqqqqqqqqqqqqqqqqqqqqqqqqqqqqqpP.P..", ".PPppppppppppppppppppppppppppppPP.pP.",
    "..PPPPPPPPPPPPPPPPPPPPPPPPPPPPP...PP.", "....0000000000000000000000000000...."])
PIECES["beam-b"] = art([
    "......PppP........", ".....PpqqpP.......", "....PpqrrqpP......", "...PpqrrrqpP......", "..PpqrrrrqpP......",
    ".PpqrrsrrqpP......", "PpqrrrrrrqpP......", "PqrrrrrqpPP.......", ".PqrrqqpP.........", "..PqqpPP..00......",
    "...PpPP....00.....", "....PP...000......"])
PIECES["plank-a"] = art([
    ".PppppqqqqqqqqrrqqqqpP..", "PpqqqqrrrrrrrrrrrrqqqpPP", ".PPppppppppppppppppPP...", "...000000000000000000..."])
PIECES["plank-b"] = art([
    "PppqqqrrrqqqpP..", ".PppppppppppppPP", "..00000000000000"])
PIECES["plank-c"] = art([
    ".PpqqrrP......", "PpqrrrqpP.....", ".PpqqqpPP.....", "..000000......"])
PIECES["trestle-a"] = art([
    "..........................", ".....PppqqqqqqqqpP........", "...PpqqrrrrrrrrqqpP.......",
    "..PPppppppppppppPP........", "..Pq..............qP......", "..Pq...............qP.....",
    "..Pq................qP....", ".PPq.................qP...", ".Pq...................qP..",
    ".Pq....................qP.", "PPq.....................PP", "0000.....................00"])
PIECES["trestle-b"] = art([
    "......................", "..PppP................", ".PpqqpP...............", ".PqrrqpP..PppppP......",
    "..PqqqpPPPqqqqqpP.....", "...PPPpqqqqrrrrqqpP...", ".....PPppppppppppPP...",
    "....Pq...PPP...Pq.....", "...Pq...........Pq....", "..PPq............PP...", "..0000..........000...."])
PIECES["stool-broken"] = art([
    "..PppppP..", ".PqrrrrqP.", ".PPppppPP.", "...Pq.....", "..Pq..PqP.", "..Pq...Pq.", "..00....00"])
PIECES["barrel-staves"] = art([
    "..PppP.....PppP..", ".PqqqpP..PqqqpP..", ".PqrrqpPPPqrrqpP.", "..PqrqpP.PqrqpP..", "...PPPP...PPPP...",
    "..0000000000000.."])
PIECES["weed-a"] = art([
    "....n..", "..n.n.m", ".nmlnlm", "nmllmll", ".lmLlL.", "..lLL..", "...L..."])
PIECES["weed-b"] = art([
    "..n......n..", ".nmn..n.nm..", "nmlmn.mnlmn.", ".lmLmnmLLml.", "..lLLlLLLl.."])
PIECES["weed-tall"] = art([
    "...n....n.", "..nm...nm.", ".nml..nmln", "..lm.nml..", ".nlLmmlL..", "..mlLlL.n.", ".nlLLlLnm.", "..LlLLLl..", "...LLLL..."])
PIECES["vine-wall"] = art([
    ".n.....m....", ".ml....lm...", ".lL...nml...", "..L...mlL...", "..Lm..lL....", ".mlL..LL.n..", ".lLL..L.nm..",
    "..LL..Lm.ml.", "..L.m.Ll.lL.", "..Lnml.L..L.", "..LmlL.L....", "...lL..LL...", "...L...L....", "...Lm..Ll...",
    "......m.L...", ".......lL...", ".......L....", "............"])
PIECES["vine-corner"] = art([
    ".....................", "................n....", "...............nm....", "..............nml....",
    "..........n..nmlL....", ".........nm.nmlL.....", "....n...nml.mlL..m...", "...nm..nmlLmlL..nm...",
    "..nml.mlLlLL..nml....", ".nmlLmlLL.LL.mnmL....", "nmlLLlLL...LnmlLL....", ".lLLLL.....lLLL......"])
PIECES["crack-a"] = art([
    "1...........1...........", ".11.........11...111....", "...1.....111.....1..11..", "....1111.1.....11.....1.",
    ".........1..111........."])
PIECES["crack-b"] = art([
    "..1.", "..1.", ".11.", ".1..", ".11.", "..1.", "..11", "...1", "..11", "..1.", ".11.", ".1.."])
PIECES["crack-wall"] = art([
    "..1.....", "..1.....", ".11.....", ".1..11..", ".11..1..", "..1..1..", "..11.11.", "...1..1.", "...1..11", "...11.1."])
PIECES["cobweb-l"] = art([
    "NMNMNM..", "NM..N...", "NN.M....", "MNM.....", "NM.N....", "N..MN...", "M.......", "N.......", "M.......", "N......."])
PIECES["cobweb-r"] = PIECES["cobweb-l"][:, ::-1].copy()
PIECES["bracket-broken"] = art([
    "..KKK.", ".KcdK.", ".KbbK.", "..KbKK", "..KKb."])


def shift(a, n):
    out = a.copy()
    for y, x in zip(*np.nonzero(a)):
        i = int(a[y, x])
        r, s = px.RAMP_OF[i], px.STEP_OF[i]
        top = max(st for (rr, st) in R if rr == r)
        out[y, x] = R[(r, min(top, max(0, s + n)))]
    return out


GREY_FROM = {"cloth", "gold", "glass", "water", "linen", "cream", "paint", "blossom", "emerald", "silver", "root", "wall",
             "lawn", "leaf", "soil"}


def grey(a, n=0, dry=False):
    """Accent colours become dusty stone (leaf and lawn become dry bark when dry), proportional steps, then shifted n."""
    out = a.copy()
    for y, x in zip(*np.nonzero(a)):
        i = int(a[y, x])
        r, s = px.RAMP_OF[i], px.STEP_OF[i]
        if r not in GREY_FROM:
            continue
        top = max(st for (rr, st) in R if rr == r)
        k = s / max(1, top)
        if dry and r in ("leaf", "lawn"):
            out[y, x] = R[("bark", int(round(k * 4)))]
        else:
            out[y, x] = R[("stone", int(round(k * 3)))]
    return shift(out, n) if n else out


def erase(a, rects):
    a = a.copy()
    for x0, y0, x1, y1 in rects:
        a[y0:y1, x0:x1] = 0
    return a


def paint(a, spots):
    a = a.copy()
    for x, y, ch in spots:
        a[y, x] = LEG[ch]
    return a


def ragged(a, lens, top=0):
    """Cut each column at its own length from the top (a torn lower edge); lens is one number per column."""
    a = a.copy()
    for x, n in enumerate(lens):
        a[top + n:, x] = 0
    return a


def load(name):
    return px.read_indexed(os.path.join(HERE, name + ".png"))


def derived():
    d = {}
    for n in ("hang-forager", "hang-larder", "hang-hearth"):  # 24 wide: tom to ragged strips, greyed two steps
        a = grey(load(n), -2)
        w = a.shape[1]
        base = [18, 22, 13, 10, 20, 8, 16, 21, 12, 24, 9, 19, 23, 11, 17, 25, 14, 9, 20, 15, 22, 10, 18, 13, 16, 12, 21, 8,
                19, 14, 23, 11, 17, 9][:w]
        d[n + "-ruin"] = ragged(a, base, 0)
    for n in ("banner-seat", "banner-hall"):
        a = grey(load(n), -2)
        w = a.shape[1]
        d[n + "-ruin"] = ragged(a, [9, 13, 7, 16, 11, 5, 14, 18, 10, 6, 15, 12, 8, 17, 9, 13][:w] + [10] * max(0, w - 16), 0)
    a = grey(load("hang-stitch"), -1)
    d["hang-stitch-ruin"] = erase(a, [(0, 17, 12, 32), (22, 11, 32, 32), (12, 24, 22, 32)])
    # the six reward objects, each broken or empty
    f = load("reward-forager")  # the empty basket: rushes gone to two snapped stubs, a hole in the weave
    f = erase(f, [(0, 0, 24, 11)])
    f = paint(f, [(8, 9, "n"), (9, 10, "m"), (14, 10, "l"), (20, 9, "n"), (21, 10, "m"), (7, 10, "c")])
    f = erase(f, [(8, 13, 12, 17), (15, 18, 18, 20)])
    d["reward-forager-ruin"] = shift(f, -1)
    h = grey(load("reward-hearth"), -1)  # the cartwheel: a chunk of rim and three spokes gone
    h = erase(h, [(2, 1, 12, 8), (14, 14, 24, 24), (0, 9, 6, 15)])
    d["reward-hearth-ruin"] = h
    l = load("reward-larder")  # the cloche: glass shattered, the plant dead in a cracked pot
    l = erase(l, [(3, 0, 26, 8), (15, 8, 22, 14), (3, 8, 5, 14)])
    l = paint(l, [(11, 8, "d"), (12, 9, "c"), (11, 10, "d"), (12, 11, "c"), (13, 8, "d")])
    d["reward-larder-ruin"] = grey(l, -1, True)
    s = grey(load("reward-seat"), -1)  # the crown stand: the crown gone, the dais step cracked
    s = erase(s, [(8, 10, 16, 15), (0, 24, 5, 32), (24, 24, 29, 32)])
    d["reward-seat-ruin"] = paint(s, [(10, 28, "1"), (11, 28, "1"), (11, 29, "1"), (12, 29, "1"), (12, 30, "1")])
    w = load("reward-water")  # the model boat: mast snapped, the water row dried to bare boards
    w = erase(w, [(5, 2, 12, 7), (0, 16, 16, 20)])
    w = paint(w, [(6, 6, "p"), (7, 5, "q"), (8, 4, "p")])
    w = paint(w, [(x, 16, "K") for x in range(16)])
    d["reward-water-ruin"] = grey(w, -1)
    g = grey(load("reward-guests"), -1, True)  # the wreath: dead and dry, the ribbons torn
    g = erase(g, [(3, 6, 8, 9), (20, 4, 26, 8), (10, 20, 32, 32), (5, 26, 11, 32)])
    d["reward-guests-ruin"] = g
    t = load("tank")  # no water, cracked glass, a dull green film
    t = grey(t, 0)
    for y, x in zip(*np.nonzero(load("tank"))):
        if px.RAMP_OF[int(load("tank")[y, x])] == "water":
            t[y, x] = R[("stone", 1 + (x + y) % 2)]
    d["tank-ruin"] = paint(t, [(14, 9 + i, "K") for i in range(8)] + [(15, 16, "K"), (16, 17, "K"), (17, 18, "K"),
                                                                   (18, 19, "K"), (18, 20, "K"), (19, 21, "K")])
    b = load("guests-board")  # a bare board: the notes gone, a few torn scraps
    b2 = b.copy()
    for y, x in zip(*np.nonzero(b)):
        if px.RAMP_OF[int(b[y, x])] in ("cream", "linen", "paint", "cloth", "gold"):
            b2[y, x] = R[("bark", 1)]
    d["board-ruin"] = paint(shift(b2, -1), [(8, 12, "x"), (9, 13, "w"), (8, 14, "x"), (20, 17, "w"), (21, 18, "x"), (15, 23, "w")])
    d["plaque-ruin"] = grey(load("plaque"), -2)
    for n in ("hearth", "hearth-wide"):  # cold: no fire, soot black inside, the brass tarnished
        a = grey(load("../dwarf/" + n), -1)
        h, w = a.shape
        a2 = a.copy()
        for y in range(8, h - 6):
            for x in range(8, w - 8):
                if a2[y, x]:
                    a2[y, x] = R[("stone", 0 if (x + y) % 5 else 1)]
        d["hearth-cold" if n == "hearth" else "hearth-wide-cold"] = a2
    hs = grey(load("high-seat"), -1)  # the high seat: cushion gone, one arm broken
    hs = erase(hs, [(0, 22, 6, 28), (30, 2, 40, 10)])
    d["high-seat-ruin"] = hs
    return d


def main():
    out = dict(PIECES)
    out.update(derived())
    os.makedirs(OUT, exist_ok=True)
    there = [n for n in out if os.path.exists(os.path.join(OUT, n + ".png"))]
    if there and "--force" not in sys.argv:
        sys.exit("seed_ruin.py: %d PNGs already exist and are the source now (use --force)" % len(there))
    for n, a in out.items():
        px.write_indexed(a, os.path.join(OUT, n + ".png"))
    print("wrote %d ruin pieces to art-source/interiors/kingdom/ruin" % len(out))


def load_all():
    return {n[:-4]: px.read_indexed(os.path.join(OUT, n)) for n in sorted(os.listdir(OUT)) if n.endswith(".png")}


if __name__ == "__main__":
    main()
