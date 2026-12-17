"""V6r7 (note 136, ruined hall key frame): the hand draw round on the ruined pieces. Run once (the PNGs in `ruin/` and
`marks-v6r7.json` are the source afterwards; `hand_v6r6.py` and earlier scripts stay FROZEN).

Refuses to run twice: it only runs while the V6r6 pieces it reads still hash to the V6r6 result and no V6r7 piece exists.
Everything below is written out: pixel rows (a glyph per palette step, see GL), explicit stroke and dash lists, explicit pixel
lists. No noise, no random, existing palette indices only. The old pieces stay in `ruin/` untouched (the compose no longer uses
the replaced ones); the new pieces are added next to them. `keyframe_hall_ruined.py` assigns them by hand, one per placement.

Writes (n = how many drawn):
  rubble-d .. rubble-j (7 heaps), bh-a .. bh-l (12 broken-board pits), hp-a .. hp-c (3 plank holes), hl-a (the long hole),
  tg-a .. tg-d (4 missing chequer tiles), vw-a .. vw-f (6 wall vine runs), vc-a .. vc-d (4 corner vines),
  weed-c .. weed-g (5 grass tufts), wg-a .. wg-e (5 wall gaps), cw-a .. cw-d (4 cobwebs, d torn),
  table-wreck-r7 (hand grain), hearth-cold-r7 and hearth-wide-cold-r7 (ash and soot), marks-v6r7.json (the Last Seat chequer).
"""
import hashlib
import json
import os
import sys

import numpy as np

import hand_v6r2 as h2

R, px, OUT, sr = h2.R, h2.px, h2.OUT, h2.sr
HERE = os.path.dirname(os.path.abspath(__file__))
V6R6_NAMES = ["table-wreck", "hearth-cold", "hearth-wide-cold", "rubble-a", "rubble-b", "rubble-c", "hole-plank", "hole-long",
              "board-gap-a", "board-gap-b", "board-gap-c", "tile-gone", "wall-gap", "cobweb-l", "weed-a", "vine-wall", "vine-corner"]
V6R6_HASH = "0ead59bdecfbd8b4b8efe163ec6e8c09d5e9a776d5312723dee5e9a9f701e975"

# one glyph per palette step used below
GL = {"o": ("stone", 0), "d": ("stone", 1), "a": ("stone", 2), "b": ("stone", 3), "c": ("stone", 4),
      "j": ("soil", 0), "s": ("soil", 1), "t": ("timber", 1), "p": ("timber", 2), "q": ("timber", 3), "r": ("timber", 0),
      "f": ("bark", 1), "g": ("bark", 2), "h": ("bark", 3), "i": ("bark", 4), "e": ("bark", 0),
      "v": ("leaf", 1), "u": ("leaf", 2), "l": ("leaf", 3), "k": ("leaf", 4),
      "J": ("wool", 3), "K": ("wool", 4), "W": ("timber", 0)}
COUNT = {}


def v6r6_hash():
    hh = hashlib.sha256()
    for n in sorted(V6R6_NAMES):
        hh.update(n.encode())
        hh.update(open(os.path.join(OUT, n + ".png"), "rb").read())
    return hh.hexdigest()


def art(rows, name):
    w = max(len(r) for r in rows)
    a = np.zeros((len(rows), w), np.uint8)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != ".":
                a[y, x] = R[GL[ch]]
    k = name.split("-")[0]
    COUNT[k] = COUNT.get(k, 0) + 1
    return a


OUTS = {}


def out(name, a):
    OUTS[name] = a


# ============================== 1. rubble heaps: o contact shadow, d/a/b stone, c lit top, loose chips ==============================
out("rubble-d", art([
    "....cb.....",
    "...cbbd....",
    ".d.abbcbd.a",
    "dabbbcbbbad",
    ".oddooooddo",
], "rubble-d"))
out("rubble-e", art([
    ".cb..........",
    "cbbab....c...",
    "dabbbad.cbad.",
    "dabbcbbadbbbd",
    ".dabbbbbbaadd",
    "..ooodddooooo",
], "rubble-e"))
out("rubble-f", art([
    ".....cb.........",
    "....cbbb...cb...",
    "...cbbabd.cbbd..",
    "..dabbbbabdabbad",
    ".dabbcbbbbaabbbd",
    "dabbbbbbbaabbabd",
    ".ddaabbbbddaaadd",
    "..ooodddddooodoo",
], "rubble-f"))
out("rubble-g", art([
    "........cc.......a...",
    ".......cbbb.....dab..",
    "..a...cbbbabd..dabbbd",
    ".dab.dabbcbbbadabbcbd",
    "dabbddabbbbabbbaabbbd",
    ".dabbbbbcbbbaabbbbddo",
    "..dabbbabbbbddabbaad.",
    "...dddaabbbaaddddddo.",
    "....oooddddddooooooo.",
], "rubble-g"))
out("rubble-h", art([
    ".........cc..............",
    "........cbbd......c......",
    ".......cbbbbad...cbd.....",
    "...a...dabbbbbd.dabbad.a.",
    "..dab.dabbcbbbadabbbbbdad",
    ".dabbbdabbbbbbbaabbcbbbbd",
    "dabbbbaabbbabbbbbabbbbbbd",
    ".ddabbbbbbbbaabbbbbaabbdd",
    "..dddaabbbbbddabbbbdaadd.",
    "....oddddaaddddddddddoo..",
    ".....ooooodoooooodooo....",
], "rubble-h"))
out("rubble-i", art([
    "..cb.....",
    ".cbbad...",
    "dabbbbad.",
    ".dddabbdd",
    "..ooddooo",
], "rubble-i"))
out("rubble-j", art([
    ".....c.......",
    "....cbd......",
    "...cbbbd..c..",
    "..dabbcbad...",
    ".dabbbbbbad.a",
    "dabbbbbbbbbad",
    ".ddabbbbaaddd",
    "..ooddddddoo.",
], "rubble-j"))

# ============================== 2. pits: broken-board and broken-flag holes (j hole, t/p rim, q lit far lip, splinters) =============
# bh: the Hearth room and Shelf board holes (12). Far (top) lip lit with q and p, ragged near edge, splinters across the hole.
out("bh-a", art([
    "..oqqpp.pqpppo.....",
    ".optjjjjjjjjjjpo...",
    "otjjjjjjtjjjjjjpo..",
    "ojjjjjjjjjjjjtjjjo.",
    ".ojjjtjjjjjjjjjpo..",
    "..ootjjjjojjpoo....",
    "....t.oooo.ot......",
], "bh-a"))
out("bh-b", art([
    "..opqqppo.......",
    ".otjjjjjjpo.....",
    "ojjjtjjjjjjpo...",
    "ojjjjjjjjjjjjpo.",
    ".otjjjjjjjtjjjo.",
    "..oojjjjjjjooo..",
    "....ooptooo.....",
], "bh-b"))
out("bh-c", art([
    ".opqpppqpppqqpppo..........",
    "ojjjjjjjjjjjjjjjjjpo.......",
    "otjjjjjtjjjjjjjjjjjjpo.....",
    ".ojjjjjjjjjjjjjtjjjjjjpo...",
    "..ootjjjjjjjjjjjjjjjjjjjo..",
    "....oooooptojjjjjjjooooo...",
    "...........t.oooooo.o......",
], "bh-c"))
out("bh-d", art([
    ".opqppo....",
    "ottjjjjpo..",
    "ojjjjjjjjo.",
    "ojtjjjjjjpo",
    ".ojjjjtjjo.",
    "..oojjjoo..",
    "....oto....",
], "bh-d"))
out("bh-e", art([
    "..ppqqpppo.pppo....",
    ".opjjjjjjjtjjjppo..",
    "ojjjjjjjjjjjjjjjjpo",
    ".ojtjjjjjjjjjtjjjo.",
    "..ojjjjjjjjjjjjoo..",
    "....oootpooojoo....",
], "bh-e"))
out("bh-f", art([
    "...opqpppqqpo......",
    "..optjjjjjjjjpo....",
    ".otjjjjjjjtjjjjpo..",
    "otjjjjjjjjjjjjjjjpo",
    "ojjjjtjjjjjjjjjjjo.",
    ".oojjjjjjjjtjjjjoo.",
    "...ooojjjjjoooo....",
    ".......ot.o........",
], "bh-f"))
out("bh-g", art([
    ".oppqqppo....",
    "ojjjjjjjjpo..",
    "otjjjtjjjjjpo",
    ".ojjjjjjjjjo.",
    "..ootjjjjoo..",
    ".....oooo....",
], "bh-g"))
out("bh-h", art([
    "..oqqpppqqppppo......",
    ".otjjjjjjjjjjjjpo....",
    "ojjjjjjjtjjjjjjjjpo..",
    "ojjjjjjjjjjjjjjjjjjo.",
    ".ojtjjjjjjjjjjtjjjjo.",
    "..oojjjjjjjjjjjjjjoo.",
    "....ooootjooojooooo..",
    "..........t..o.......",
], "bh-h"))
out("bh-i", art([
    ".opqpqppo...",
    "ojjjjjjjjpo.",
    ".otjjjjjjjjo",
    "..ojjtjjjjo.",
    "...ooojjjoo.",
    "......oto...",
], "bh-i"))
out("bh-j", art([
    "..opppqqppppqppo..",
    ".ojjjjjjjjjjjjjjpo",
    "otjjjjtjjjjjjjjjjo",
    ".ojjjjjjjjjjjjtjjo",
    "..oojjjjjjjjjjjjo.",
    "....oootjjoooooo..",
], "bh-j"))
out("bh-k", art([
    "...opqqpo........",
    "..otjjjjjpo......",
    ".otjjjjjjjjpo....",
    "otjjjtjjjjjjjpo..",
    ".ojjjjjjjjjjjjjo.",
    "..ojjjjjjjtjjjoo.",
    "...oootjjjooooo..",
    ".......o.t.......",
], "bh-k"))
out("bh-l", art([
    ".opqqppppo..",
    "otjjjjjjjpo.",
    "ojjjjjjjjjjo",
    "ojjjtjjjjjo.",
    ".oojjjjjjoo.",
    "...ooojoo...",
], "bh-l"))
# hp: broken flag/board holes with a bark rim (3), replacing hole-plank
out("hp-a", art([
    ".....hh..i....g...",
    "..gh.ifffffhi.hg..",
    ".gh.ffjjjjjjfffh..",
    "gh.ffjjjjjjjjjffh.",
    "hi.fjjjjjjjjjjjfhi",
    ".hi.fjjjjtjjjjfff.",
    "..hgfjjjjjjjjffhg.",
    "...ghffjjjjjjfhi..",
    "....gh.ffffffh.i..",
    ".....i.gg..gh.....",
], "hp-a"))
out("hp-b", art([
    "..i.hh......g....",
    ".ghi.ffffhi.hg...",
    "ghi.ffjjjjjfffh..",
    "hi.ffjjjjjjjjfh..",
    "i.ffjjtjjjjjjfhi.",
    "..fjjjjjjjjjjffi.",
    ".hifjjjjjjjjfhg..",
    "..ghffjjjjfffh...",
    "...ihffffffhi....",
    "....g.hg..i......",
], "hp-b"))
out("hp-c", art([
    "...g.hh.......g.",
    "..gh.iffffhhi.hg",
    ".gh.fffjjjjffh..",
    "gh.fjjjjjjjjjffi",
    "h.ffjjjjjjtjjffh",
    "i.fjjjjjjjjjjffh",
    ".hifjjjjjjjjfhg.",
    "..hgffjjjjjfhi..",
    "...ighfffffgh...",
    "....i..g.g......",
], "hp-c"))
out("hl-a", art([
    "..oqqpppqoopppqqp........",
    ".optjjjjjjjtjjjjjppo.....",
    "otjjjjjjjjjjjjjjjjjppo...",
    "ojjjtjjjjjjjjjtjjjjjjpo..",
    ".ojjjjjjjjtjjjjjjjjjjjo..",
    "..oojjjjjjjjjjjjjtjjjoo..",
    "....oootpoojjjjjjoooo....",
    "........t.o.oooo.o.......",
], "hl-a"))
# tg: the four missing chequer tiles (d rim, o dark edge, M/N floor beams -> t, p, rubble chips), each its own outline
out("tg-a", art([
    "................",
    "....c.d.........",
    "...dddddd..d.c..",
    "..dddddddddddd..",
    ".ddddpppppppdd..",
    ".dddpooooooppdd.",
    ".dddpoooottooppd",
    "..ddpoooooooppd.",
    "..dddpooooooopd.",
    "...ddpppooopddd.",
    "..d.dddppppdddd.",
    "....dddddddd.d..",
    ".....d.dddd.....",
], "tg-a"))
out("tg-b", art([
    "...d.....c......",
    "..ddd..dddd.....",
    ".ddddddddddddd..",
    ".dddppppppppddd.",
    "dddpoooooooopddd",
    "ddpooootoooooppd",
    ".ddpoooooooopdd.",
    "..dppooooooopd..",
    "..ddppooooppdd..",
    "...dddpppppdd...",
    ".....dddd.ddc...",
    "......c.........",
], "tg-b"))
out("tg-c", art([
    "..c.........c..",
    ".dd.dddddd..dd.",
    ".dddddddddddddd",
    "ddppppppppppddd",
    "dpoooooooooopdd",
    "dpooootooooopd.",
    ".dpoooooooopdd.",
    ".ddppoooopppdd.",
    "..dddppppdddd..",
    "....dddddd.d...",
    "...c.......c...",
], "tg-c"))
out("tg-d", art([
    ".......dd.......",
    "..d..dddddd..c..",
    "..ddddddddddd...",
    ".dddpppppppdddd.",
    ".ddpooooooopddd.",
    "ddpoooooooooppd.",
    "ddpooootoooooopd",
    ".dpoooooooooopd.",
    ".ddpooooooopdd..",
    "..dddpppppddd...",
    "....dddddddd.c..",
    "......d.d.......",
], "tg-d"))

# ============================== 3. vines (leaf ramp: v darkest stem, u, l, k lit) and grass tufts =================================
out("vw-a", art([
    ".k.....l....",
    ".lu....ul...",
    ".uv...klu...",
    "..v...luv...",
    "..vl..uv....",
    ".lvu..vv.k..",
    ".uvv..v.kl..",
    "..vv..vl.lu.",
    "..v.l.vu.uv.",
    "..vklu.v..v.",
    "..vluv.v....",
    "...uv..vv...",
    "...v...v....",
    "...vl..vu...",
    "......l.v...",
    ".......uv...",
    ".......v....",
    "............",
], "vw-a"))
out("vw-b", art([
    "....k.l.",
    "...kluul",
    "...luv.u",
    "....v...",
    "...kv...",
    "..kluv..",
    "..luv...",
    "...vv.k.",
    "....v.lu",
    "...lv.uv",
    "..lulvv.",
    "...uv...",
    "....v...",
    "....vl..",
], "vw-b"))
out("vw-c", art([
    "k.......l..k",
    "lk.....kl.lu",
    "ulv...kluuvv",
    ".uv..luvv...",
    ".vv..uvv.k..",
    "..vkluv.klu.",
    "..vluv..luv.",
    "...vv...uv..",
    "...v....v...",
    "...vl...vl..",
    "...vu...vu..",
    "....v...v...",
    "....vk..v...",
    "....v...vu..",
    "....vu..v...",
    ".....v......",
    ".....vu.....",
    ".....v......",
    ".....v......",
    "......v.....",
    "......v.....",
    ".....uv.....",
], "vw-c"))
out("vw-d", art([
    ".k..l..k..",
    ".lu.ul.ul.",
    "..vuv.vuk.",
    "...v..v...",
    "..lv.lv...",
    "..uvluv...",
    "...vuv....",
    "...v.v....",
    "..kv.vk...",
    "..luvvul..",
    "...uvv....",
    "....v.....",
], "vw-d"))
out("vw-e", art([
    "....kl.....",
    "...kluk....",
    "...luvl.k..",
    "....v.uvl..",
    ".k..v..vu..",
    ".lu.vl.v...",
    "..uvvu.vk..",
    "...vl..vlu.",
    "...v...vuv.",
    "...vk..v...",
    "..lvu..vl..",
    "..uvv..vu..",
    "...v...v...",
    "...vl..v...",
    "...v...vl..",
    "...vu..v...",
    "..lv...v...",
    "..uv.......",
    "...v.......",
    "...vk......",
], "vw-e"))
out("vw-f", art([
    "...k..",
    "..klk.",
    "..luu.",
    "...vl.",
    "...v..",
    "..lv..",
    "..uvk.",
    "...vl.",
    "...vu.",
    "..lv..",
    "..uv..",
    "...v..",
    "...vk.",
    "...v..",
    "..lv..",
    "..uv..",
], "vw-f"))
# corner vines: a run along the wall foot and a hanging strand
out("vc-a", art([
    "...k..l.......k....",
    "..kluklu...l.klu...",
    ".kluvvluk.kluvvu...",
    ".luvv.vvuluvvv.vu..",
    "..vvk.v.vvv..lvv...",
    "..vlu.v..v..lvu....",
    "..vuv.v..v..uv.....",
    "...v..v..v..v......",
    "...vl.vl.vl.v......",
    "........v...vu.....",
    "........v..........",
], "vc-a"))
out("vc-b", art([
    "........k..l.........",
    ".......kluklu..k.....",
    "..k..kluvvluvlkluk...",
    ".kluklvvv.vvuvluvvl..",
    ".luvvuv...v..vv.vvu..",
    "..vvv.v...v..v...vv..",
    "..vv..vl..vl.v....v..",
    "..v...vu...u.vl.......",
    "..v...v.....vu........",
    "..vl..v......v........",
    "..vu..................",
    "..v...................",
], "vc-b"))
out("vc-c", art([
    "..k...kl.....",
    ".kluklvuk.k..",
    ".luvvuvvluluk",
    "..vv.vv.vvvul",
    "..v..v..vv.vv",
    "..vl.vl.v..v.",
    "..vu.vu.vl.v.",
    "..v..v..vu.v.",
    "..v..vk.v..vl",
    ".....v..v..vu",
    "............v",
], "vc-c"))
out("vc-d", art([
    "k....l....k..l..",
    "lk..kluk.klk.lu.",
    "uvkkluvv.lvvkluk",
    ".vvluv.vvuv.luvv",
    ".vvuv..v.v..uvv.",
    "..vv...v.vl..v..",
    "..vl...vl.vu.vl.",
    "...v...vu..v.vu.",
    "...vk..v...v.v..",
    "...vl....kl.vl..",
    ".........vu.....",
    "..........v.....",
], "vc-d"))
out("weed-c", art([
    "..k.k..",
    ".klvlk.",
    "..luvu.",
    "...vv..",
], "weed-c"))
out("weed-d", art([
    "k.....k..",
    "lk..k.lk.",
    ".luklul..",
    "..uvuuv..",
    "...vvv...",
], "weed-d"))
out("weed-e", art([
    "...k.......",
    "..kl..k.k..",
    ".kluk.kl.lk",
    "..uvlklul..",
    "...uvvuv...",
    "....vv.v...",
], "weed-e"))
out("weed-f", art([
    ".k..",
    ".lk.",
    "kul.",
    "luv.",
    ".vv.",
], "weed-f"))
out("weed-g", art([
    "..k...k....",
    ".klk.kl.k..",
    ".luvkluk.l.",
    "..uvluvukl.",
    "...vvuvvuv.",
    "....vv.vv..",
], "weed-g"))

# ============================== 4. wall gaps: rim stone1/2/3, dark interior stone0, soil0 centre, own outline each ==================
out("wg-a", art([
    "..ddaad...",
    ".dabbbbad.",
    "dbooooobdd",
    "dojjjjoob.",
    ".dojjjood.",
    "..doojood.",
    "..ad.ood..",
    "...a.d....",
], "wg-a"))
out("wg-b", art([
    "...dab.....",
    ".ddabbadd..",
    "dabooooabd.",
    "dojjjjoood.",
    "dojjjjjjod.",
    ".dojjjjood.",
    ".dojjjjod..",
    "..dooojod..",
    "...dd.ood..",
    "....a..d...",
], "wg-b"))
out("wg-c", art([
    "dabbd........",
    "dbooabbdd....",
    "dojjooooabd..",
    ".dojjjjjood..",
    ".dojjjjjjjod.",
    "..dooojjjjod.",
    "....doojjood.",
    ".....dooood..",
    "......a.dd...",
], "wg-c"))
out("wg-d", art([
    "....dd......",
    "..ddabbd.d..",
    ".dabooobadd.",
    "dabojjjoood.",
    "dbojjjjjjod.",
    "dojjjjjjjjod",
    ".dojjjjjjjod",
    ".dooojjjjod.",
    "..ad.ooojd..",
    "...a..dd.a..",
], "wg-d"))
out("wg-e", art([
    ".ddab..dd..",
    "dabbbaabbd.",
    "dboooooobd.",
    "dojjjjjood.",
    ".dojjjjood.",
    "..doojood..",
    "...dd.od...",
    "....a.d....",
], "wg-e"))

# ============================== 8. cobwebs (b strands, c joints): four spans and sags, d torn ===========================================
out("cw-a", art([
    "cbbbbbbbbbbbbbbbbbbc",
    "bb.b....b....b..bbb.",
    "b.bb.b..b...b.bb....",
    "b..b.bb.b..bbb......",
    "b...bbcbbbbb.b......",
    "b..bb.b.bb..b.......",
    "bbbb.bb..bb.........",
    "b.b.bb.b..b.........",
    "bb..b.b.b...........",
    "b.bbc.cb............",
    "bbb.................",
], "cw-a"))
out("cw-b", art([
    "cbbbbbbbc...",
    "bb.b..b.bb..",
    "b.bb.b..b.b.",
    "b..bb.b.b.b.",
    "b.b..bb.bb..",
    "bb.b.b.cb...",
    "b..bbcb.b...",
    "b.b.b.bb....",
    "bb..bb.b....",
    "b.bb.cb.....",
    "b..bb.b.....",
    "bb.b.bb.....",
    "b..cbb......",
    "bbb.b.......",
    "b.b.b.......",
    "b...c.......",
    "bb..b.......",
    "bb..........",
], "cw-b"))
out("cw-c", art([
    "cbbbbbbbbbbbc..",
    "bb.b.bb.b.bbbb.",
    "b.bb.b.bb..b.bb",
    "b..bbbcbb.bb...",
    "bb.b.bbb.bb....",
    "b.bb.bb.bb.....",
    "bb.cbb.bb......",
    "b.bb.bbb.......",
    "bbb..bb........",
    "b.bbbb.........",
], "cw-c"))
out("cw-d", art([
    "cbbbbbcb........",
    "bb.b..b.b.......",
    "b.bb.b.b..b.....",
    "b..bbb.b...b....",
    "b.b..bb.....c...",
    "bb.b.b..........",
    "b..bbc..b.......",
    "b.b..b...b......",
    "bb.......b......",
    "b.bb.....c......",
    "b..b............",
    "b...............",
    "bb..............",
    "b.b.............",
], "cw-d"))


# ============================== 5. table wreck grain ====================================================================================
def table_wreck(a):
    """Reset the repeated grain streaks (a removal, not a mark), then place hand grain per slab.
    J wool3 body, K wool4 lit, l timber2 grain streak, i timber0 dark."""
    J, K, L, I = int(R[("wool", 3)]), int(R[("wool", 4)]), 145, int(R[("timber", 0)])
    body = (a == J) | (a == K) | (a == L)
    for y in range(a.shape[0]):  # undo: interior streaks (lit k and grain l with body on both sides) back to the body fill
        for x in range(1, a.shape[1] - 1):
            if a[y, x] in (K, L) and body[y, x - 1] and body[y, x + 1] and 0 < y < 63 and body[y - 1, x] and body[y + 1, x]:
                a[y, x] = J

    def put(x, y, v):
        if 0 <= y < a.shape[0] and 0 <= x < a.shape[1] and body[y, x] and not (a[y, x] != J and v == K and False):
            a[y, x] = v
            COUNT["grain"] = COUNT.get("grain", 0) + 1

    def top(slab, x):
        x0, y0, sl = slab
        return int(round(y0 + sl * (x - x0)))

    # slab A (the long left slab): top edge (24,30) rising 0.121 per x; strokes (x0, x1, offset below the top edge, colour)
    A = (24, 30, -0.121)
    for x0, x1, o, v in [(26, 41, 2, L), (50, 66, 4, K), (72, 79, 3, L), (84, 112, 6, L), (30, 38, 7, K), (44, 61, 9, L), (67, 76, 8, K),
                         (80, 99, 11, L), (104, 119, 4, K), (112, 138, 8, L), (122, 130, 12, K), (138, 152, 5, L), (146, 153, 10, K),
                         (28, 33, 11, L), (55, 58, 6, K), (99, 103, 9, L)]:
        for x in range(x0, x1 + 1):
            put(x, top(A, x) + o, v)
    for x, o in [(46, 5), (47, 5), (47, 6), (48, 6), (105, 7), (106, 7), (106, 8)]:  # two knots
        put(x, top(A, x) + o, I)
    put(47, top(A, 47) + 5 + 0, 145)
    put(106, top(A, 106) + 7, 145) if False else None
    for x, o in [(92, 1), (93, 2), (93, 3), (94, 4), (94, 5), (95, 6), (96, 7), (96, 8), (116, 5), (117, 6), (118, 7), (118, 8), (119, 9),
                 (60, 3), (61, 4), (61, 5)]:  # three splits, drawn as dark diagonal runs
        put(x, top(A, x) + o, I)
    # slab U (the thin upper slab): top (36,8) falling 0.07 per x, six rows deep
    U = (36, 8, 0.07)
    for x0, x1, o, v in [(40, 55, 1, K), (60, 71, 3, L), (74, 98, 2, K), (80, 90, 4, L), (100, 124, 3, L), (46, 52, 4, L), (108, 119, 1, K)]:
        for x in range(x0, x1 + 1):
            put(x, top(U, x) + o, v)
    for x, o in [(66, 1), (67, 2), (67, 3), (68, 4), (112, 2), (113, 3), (113, 4)]:
        put(x, top(U, x) + o, I)
    # slab B (the long right slab): top (300,23) falling 0.042 per x
    B = (300, 23, 0.042)
    for x0, x1, o, v in [(302, 316, 3, L), (322, 340, 2, K), (344, 351, 5, L), (352, 376, 4, L), (306, 312, 8, K), (318, 333, 9, L),
                         (338, 358, 7, K), (362, 392, 10, L), (380, 396, 2, K), (396, 408, 6, L), (330, 337, 11, K), (372, 379, 12, K),
                         (308, 313, 12, L), (350, 356, 1, K)]:
        for x in range(x0, x1 + 1):
            put(x, top(B, x) + o, v)
    for x, o in [(328, 5), (329, 5), (329, 6), (330, 6), (385, 8), (386, 8), (386, 9)]:  # two knots
        put(x, top(B, x) + o, I)
    for x, o in [(344, 1), (345, 2), (345, 3), (346, 4), (346, 5), (347, 6), (347, 7), (348, 8), (399, 3), (400, 4), (400, 5), (401, 6)]:
        put(x, top(B, x) + o, I)  # two splits
    # slab T (the thin top right slab) and the stub: top (264,2) rising 0.04 per x
    T = (264, 2, -0.04)
    for x0, x1, o, v in [(268, 284, 2, L), (290, 310, 1, K), (296, 322, 3, L), (316, 334, 2, K), (272, 279, 4, K)]:
        for x in range(x0, x1 + 1):
            put(x, top(T, x) + o, v)
    for x, y, v in [(266, 41, L), (267, 41, L), (268, 41, L), (270, 45, K), (271, 45, K), (272, 45, K), (273, 45, K), (266, 48, L), (267, 48, L),
                    (268, 48, L), (269, 48, L), (276, 40, K), (277, 40, K), (279, 43, L), (280, 43, L), (281, 43, L), (282, 43, L)]:
        put(x, y, v)  # the broken stub at x 262..290
    for x, y, v in [(125, 10, K), (126, 10, K), (127, 10, K), (130, 14, L), (131, 14, L), (150, 30, K), (151, 30, K), (152, 30, K)]:
        put(x, y, v)  # the ends of slab A and U, a few chips
    return a


# ============================== 7. cold hearths: hand shaped ash and soot ('_' keeps the old pixel) =====================================
HG = {"a": ("stone", 0), "b": ("stone", 1), "c": ("stone", 2), "d": ("stone", 3), "e": ("stone", 4)}


def stamp(a, x0, y0, rows):
    for dy, r in enumerate(rows):
        for dx, ch in enumerate(r):
            if ch not in "_ ":
                a[y0 + dy, x0 + dx] = R[HG[ch]]
                COUNT["ash"] = COUNT.get("ash", 0) + 1


def hearth_narrow(a):
    # ash spills left from the firebox and runs thin to the right, a sooty smear above the hood lip and a fallen cinder
    stamp(a, 2, 41, [
        "_ccddeddddddddedd___dc_ccc_",
        "cccdddddeddddddddddddddddc_",
        "_cccdddddddddedddddddc__c__",
        "___ccccddddeddddddddc_____c",
        "_____cccdddddddccc_____c___",
    ])
    stamp(a, 4, 7, ["bbbb___bbb", "__bb____b_"])  # soot on the hood face, left of centre
    stamp(a, 17, 6, ["__b_bbbb", "_bbb__bb"])
    stamp(a, 19, 21, ["bb", "b_"])
    return a


def hearth_wide(a):
    # a central heap with a toppled stone, scatter to the right; soot rising up the right of the hood
    stamp(a, 2, 41, [
        "__ccddeddddddddddddddddeddddddddddddddddccc",
        "_cccddddddddddddddddddddddddddddddddedddddc",
        "__ccddddddddedddddddddddeddddddddddddd_cc__",
        "____cccddddddddddddddddddddedddddddddcc____",
        "_______cccccddddddddeddddddddddccccc_______",
    ])
    stamp(a, 30, 36, ["_bb", "bbb"])
    stamp(a, 24, 7, ["bbb_bb_____bbbb", "_bb____b_bbb___"])
    stamp(a, 34, 14, ["bb", "_b", "bb"])
    stamp(a, 8, 21, ["b_bb"])
    return a


# ============================== 6. Last Seat chequer: chipped corners, cracked tiles, grime in the joints ================================
# tile (cx, cy) has its top left at (736 + 16 cx, 112 + 16 cy). ops: d one darker, s two darker, k crack, u lighter
def last_seat_marks():
    m = []

    def tp(cx, cy, *ps):
        for dx, dy, op in ps:
            m.append([736 + 16 * cx + dx, 112 + 16 * cy + dy, op])

    # chipped corners (dark L bites and a lit rim next to them)
    tp(0, 0, (0, 0, "s"), (1, 0, "s"), (0, 1, "s"), (2, 0, "d"))
    tp(2, 1, (15, 0, "s"), (14, 0, "s"), (15, 1, "s"), (13, 0, "d"), (15, 2, "d"))
    tp(4, 0, (0, 15, "s"), (1, 15, "s"), (0, 14, "d"), (2, 15, "d"), (1, 14, "u"))
    tp(5, 3, (15, 15, "s"), (14, 15, "s"), (15, 14, "s"), (13, 15, "d"), (14, 14, "u"))
    tp(1, 4, (0, 0, "s"), (1, 0, "s"), (2, 0, "s"), (0, 1, "s"), (0, 2, "d"), (3, 0, "d"))
    tp(3, 5, (15, 0, "s"), (14, 0, "d"), (15, 1, "d"))
    tp(6, 6, (0, 15, "s"), (1, 15, "s"), (0, 14, "s"), (0, 13, "d"), (2, 15, "d"))
    tp(2, 8, (15, 15, "s"), (14, 15, "s"), (15, 14, "s"), (13, 15, "d"), (15, 13, "d"))
    tp(5, 8, (0, 0, "s"), (1, 0, "d"), (0, 1, "d"))
    tp(0, 6, (15, 0, "s"), (14, 0, "s"), (15, 1, "s"), (15, 2, "d"), (12, 0, "d"), (13, 0, "d"))
    tp(4, 9, (0, 15, "s"), (1, 15, "s"), (0, 14, "d"), (3, 15, "d"))
    # cracked tiles: crack lines (k) across a tile, each its own path
    tp(1, 1, (3, 3, "k"), (4, 4, "k"), (5, 4, "k"), (6, 5, "k"), (6, 6, "k"), (7, 7, "k"), (8, 8, "k"), (8, 9, "k"), (9, 10, "k"), (10, 10, "k"), (5, 5, "k"), (4, 6, "k"))
    tp(3, 2, (12, 2, "k"), (11, 3, "k"), (11, 4, "k"), (10, 5, "k"), (10, 6, "k"), (9, 7, "k"), (8, 7, "k"), (7, 8, "k"), (7, 9, "k"), (6, 10, "k"), (9, 8, "k"), (10, 9, "k"))
    tp(5, 5, (2, 9, "k"), (3, 9, "k"), (4, 10, "k"), (5, 10, "k"), (6, 11, "k"), (7, 11, "k"), (8, 12, "k"), (9, 12, "k"), (10, 13, "k"), (7, 12, "k"), (7, 13, "k"))
    tp(0, 8, (4, 2, "k"), (4, 3, "k"), (5, 4, "k"), (5, 5, "k"), (6, 6, "k"), (6, 7, "k"), (7, 8, "k"), (8, 8, "k"), (9, 9, "k"), (9, 10, "k"), (3, 4, "k"))
    tp(3, 7, (13, 4, "k"), (12, 5, "k"), (11, 5, "k"), (10, 6, "k"), (10, 7, "k"), (9, 8, "k"), (8, 8, "k"), (8, 9, "k"), (7, 10, "k"), (9, 9, "k"))
    # grime in the joints: darker runs on the joint lines (the joint is the 16th and 1st pixel of neighbouring tiles)
    for x0, x1, y in [(752, 759, 128), (790, 800, 128), (816, 824, 128), (760, 767, 160), (808, 815, 176), (744, 751, 192), (776, 791, 208),
                      (824, 833, 224), (752, 761, 240), (800, 809, 256), (768, 775, 144), (792, 799, 240), (736, 743, 176), (832, 839, 192)]:
        for x in range(x0, x1 + 1):
            m.append([x, y, "d"])
    for x, y0, y1 in [(752, 114, 121), (768, 150, 160), (784, 176, 185), (800, 208, 214), (816, 130, 138), (832, 240, 249), (784, 252, 259),
                      (768, 118, 124), (816, 194, 201), (752, 226, 233), (800, 112, 118)]:
        for y in range(y0, y1 + 1):
            m.append([x, y, "d"])
    for x, y in [(755, 128), (756, 128), (795, 128), (762, 160), (810, 176), (748, 192), (779, 208), (828, 224), (757, 240), (805, 256),
                 (752, 117), (768, 154), (784, 181), (800, 211), (816, 133), (832, 244)]:
        m.append([x, y, "s"])
    COUNT["chequer marks"] = len(m)
    return m


def main():
    if v6r6_hash() != V6R6_HASH or any(os.path.exists(os.path.join(OUT, n + ".png")) for n in ("rubble-d", "bh-a", "table-wreck-r7")):
        sys.exit("hand_v6r7: the V6r6 pieces are not as expected, or V6r7 already ran. Refusing.")
    for n, a in OUTS.items():
        px.write_indexed(a, os.path.join(OUT, n + ".png"))
    t = sr.load_all()
    px.write_indexed(table_wreck(t["table-wreck"].copy()), os.path.join(OUT, "table-wreck-r7.png"))
    px.write_indexed(hearth_narrow(t["hearth-cold"].copy()), os.path.join(OUT, "hearth-cold-r7.png"))
    px.write_indexed(hearth_wide(t["hearth-wide-cold"].copy()), os.path.join(OUT, "hearth-wide-cold-r7.png"))
    json.dump(last_seat_marks(), open(os.path.join(HERE, "marks-v6r7.json"), "w"))
    print(len(OUTS) + 3, "pieces;", COUNT)


if __name__ == "__main__":
    main()
