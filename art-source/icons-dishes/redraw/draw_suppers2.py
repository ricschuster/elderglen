"""Note 146 G4: the last 15 dishes, and the garden pot and the refined crystal, as hand-placed maps.

It uses the kit, the letters (`LEG`) and the plate of `draw_suppers.py`; an icon that needs another
ramp brings its own letters. Each dish has a vessel or an outline no other dish has: a fluted tart,
a ladle, an eared cup, a deep red bowl, a mess tin, a tall glass, a tower bottle, an egg cup, a
copper milk pan, a pie block, a crystal cluster, a leaf, a paper cone, a gaping shell, a mould.

    python3 art-source/icons-dishes/redraw/draw_suppers2.py [--write]

It always writes the review sheet art-source/build/review/pc-G04-dishes2-sheet.png, and the icons
only with --write.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import draw_suppers as ds  # noqa: E402
from draw_dishes import OUT, P, R, ROOT, plate, poly, put, px, stamp  # noqa: E402


def ramp(name, letters):
    return {c: (name, i) for i, c in enumerate(letters)}


def hand(rows, *more, base=None):
    """A whole icon from 16 rows of letters over `base` (None: clear)."""
    assert len(rows) == 16 and all(len(r) == 16 for r in rows), [(i, len(r)) for i, r in enumerate(rows)]
    leg = dict(ds.LEG)
    for m in more:
        leg.update(m)
    return stamp(np.zeros((16, 16), np.uint8) if base is None else base, 0, 0, rows, leg)


SILVER = ramp("silver", "ABEFK")
AZURE = ramp("azure", "ABEFK")
FERN = {"B": ("crop", 0), "E": ("crop", 2), "F": ("crop", 4), "K": ("crop", 5)}
SPUD = {"6": ("dirt", 0), "7": ("dirt", 2), "8": ("dirt", 4)}
JAM = {"X": ("fruit", 1), "H": ("fruit", 4)}


def jam_tart():
    # a fluted tart case seen a little from above, red apple jam, a drop of egg custard on it
    return hand([
        "................",
        "................",
        "...ooo.ooo.oo...",
        "..oCCcoCCcoCcoo.",
        ".oCcRRRRRRRRccdo",
        "oCcRTHHTTTTSRcdo",
        "oCRTHTTGGlTSSRco",
        "oCRTTTGlllgSSRdo",
        "oCcRTTTlggSXRcdo",
        "noCcRRRRRRRRcdon",
        "oooCccCccdccdooo",
        ".oCnCcnCcnccndo.",
        ".oCnCcncCndcndo.",
        "..oCncnCcndnno..",
        "...oooooooooo...",
        "................",
    ], JAM)


def farmhouse_stew():
    # an iron ladle just lifted out, kale and big potato lumps heaped in it
    return hand([
        "............AAA.",
        "...........AFAFA",
        "....kk.kk..AFA.A",
        "..kkLLkLMk.AFA..",
        ".kuLLuLMMk.AFA..",
        ".kLMuLMk666AFA..",
        "..kMuMk68876FA..",
        ".66kuk688776FA..",
        "6887k7687776FA..",
        "AAAAAAAAAAAAAA..",
        "AKKFFFFEEEEEBA..",
        ".AKFFEEEEEEBA...",
        ".AFFEEEEEEBBA...",
        "..AFEEEEBBBA....",
        "...AAAAAAAA.....",
        "................",
    ], SPUD, SILVER)


def healing_broth():
    # a pale cup with two ears, a fiddlehead curling high out of green broth, a lump of ginger
    return hand([
        "...BBBB.........",
        "..BFFFEB........",
        ".BFEBBFEB.......",
        ".BFBKFBFB.......",
        ".BEBFBBFB.666...",
        "..BEB.BFB68876..",
        "...B..BFE688776.",
        "..iiiiBFEBiiii..",
        "iiiuuLBFELLLuiii",
        "iJiiiiiiiiiiiiji",
        "i.iJJJjjjjjIIi.i",
        "iJiJJjjjjjjIIiIi",
        ".iiJjjjjjjIIIii.",
        "...iJjjjjIIIi...",
        "....iiIIIIii....",
        ".....iiiiii.....",
    ], FERN, SPUD)


def runners_porridge():
    # a deep red bowl of thick porridge, a honey curl, corn on it, the spoon standing to the left
    return hand([
        ".xx.............",
        "xYzx............",
        "xYzx.RRRRRRR....",
        ".xYzRJJJJJjjRR..",
        "..xYzJgggggjjIR.",
        ".RJxYgGJJJJgjjIR",
        ".RJgJJGlhGlhJgIR",
        ".RJgJlgGlhglgjIR",
        ".RJJggllggllgjIR",
        ".RRJJjjgggjjIIRR",
        ".RTRRjjjjjIIRRXR",
        ".RTHTRRRRRRRSSXR",
        "..RTTTTSSSSSSXR.",
        "...RTTSSSSSSXR..",
        "....RRSSSSXRR...",
        "......RRRRR.....",
    ], JAM)


def camp_scramble():
    # a square mess tin, egg curds heaped in it, one big chanterelle standing up
    return hand([
        "......nnn..nn...",
        ".....nCCCnnCCn..",
        ".....ncCCccCdn..",
        "......nccdcdn...",
        "..ooo..ncdno.oo.",
        ".oGGloonCdnoGGlo",
        "oGllGGlnCdnlGllo",
        "AAAAAAAAAAAAAAAA",
        "AKKKFKFFFFFFEEEA",
        "AAAAAAAAAAAAAAAA",
        ".AKFFAAAAAAEBBA.",
        ".AKFFAEEEEAEBBA.",
        ".AFFEEAAAAEBBBA.",
        ".AFEEEEEEEBBBBA.",
        "..AAAAAAAAAAAA..",
        "................",
    ], SILVER)


def honeyed_milk():
    # a tall glass of milk, honey at the bottom and run down the side, a square of comb on the rim
    return hand([
        "........oooooo..",
        ".......ocGcGcCo.",
        ".......oGcgcgco.",
        "..aaaaaocgcGcgo.",
        ".aJJJJJoGcgcgco.",
        ".aaaaaaocgcgcdo.",
        ".agJgJJJooooooa.",
        ".aglgJJJJjjjjba.",
        ".aglJJJJJjjjjba.",
        "..agJJJJJjjjba..",
        "..aJJJJJjjjjba..",
        "..aJJGJjJgjjba..",
        "...aGllGllgga...",
        "...agglgghhha...",
        "...aaaaaaaaaa...",
        "................",
    ])


def tower_tonic():
    # a bottle like a tower, its stopper the pointed roof; the frost root in it, honey below
    return hand([
        ".......xx.......",
        "......xYzx......",
        ".....xZYzyx.....",
        "....xxxxxxxx....",
        "......afba......",
        "......afba......",
        ".....AAEEAA.....",
        "....AKFJJEBA....",
        "....AKJJFEBA....",
        "...AKFFJKEEBA...",
        "...AKFEJFEEBA...",
        "...AFFEEKEBBA...",
        "..AKGllgKEEBBA..",
        "..AGlllggghhBA..",
        "..AlllggghhhhA..",
        "..AAAAAAAAAAAA..",
    ], AZURE)


def dilly():
    # Dilly's Pot: a boiled egg with its top off in a purple egg cup, honey running down both
    return hand([
        "................",
        ".....ii..ii.....",
        "....iGlilGgi....",
        "...iJGGlllgji...",
        "...iJJggggjIi...",
        "..iJJlJJjljjIi..",
        "..iJJlJjjljjIi..",
        "..iJJgJjjjjIIi..",
        ".OOOOgOOOOOOOOO.",
        ".OVVWgWWwwwwvvO.",
        "..OVWWwwwwwvvO..",
        "...OWwwwwwvvO...",
        "....OOwwvvOO....",
        "......OWvO......",
        "....OOWwwvOO....",
        "....OOOOOOOO....",
    ])


def korvi():
    # Korvi's Pot: a low copper milk pan with a straight handle, the milk boiling up and over
    return hand([
        "................",
        "................",
        "...iii...ii.....",
        "..iJJJiiiJJi....",
        ".iJJJJJJJJjIi...",
        "iJJjJJJJjjJjIi..",
        "iJjJJJJjJjjjIi..",
        "oJJoooJJooooooxx",
        "oCJCccJjcccdoxYz",
        "oCJCcccJccddooxx",
        "oGCccccjccddno..",
        "oGCcccccccddno..",
        "oCcccccccdddno..",
        ".oocccccdddoo...",
        "...oooooooo.....",
        "................",
    ])


def maren():
    # Maren's Pie: a tall raised pie cut across, half an egg set in the yellow omelette
    return hand([
        "................",
        "....oooooooooo..",
        "..ooCClCcCccddo.",
        ".oClCcCccdccdddo",
        "oClCccCccccodddo",
        "occnccnccncconno",
        "ocGGlGGllggconno",
        "ocGMJJJJjlgconno",
        "ocGJJCCcjjgconno",
        "oclJCGCcdjIconno",
        "ocGJCCccdjIconno",
        "oclJJccdjjgconno",
        "ocGlJjjjjTgconno",
        "occgMgllgggconoo",
        "occcccccccdcoo..",
        ".ooooooooooo....",
    ])


def marl():
    # Marl's Hash: quartz points standing in a golden hash on a stone slab, honey over its edge
    return hand([
        ".......a........",
        "......aJa.......",
        "......aJba..a...",
        "..a...aJba.aJa..",
        ".aJa.aJfba.aJba.",
        ".aJfaaJfbaaJfba.",
        ".aJfbaJfbaaJfba.",
        "..aJfaJfbaJfba..",
        "..aJfaJfbaJfba..",
        ".oolGlaGfGlgloo.",
        "oGGllglllGgglhgo",
        "oglGlhgllglghgho",
        "22222l22222g2222",
        "2999777g766l6652",
        "2776666666655552",
        "2222222222222222",
    ], ramp("stone", "25679"))


def rundahl():
    # Greencoat's Hash: a big leaf for a plate, a leek round and a wild garlic bulb on browned hash
    return hand([
        "................",
        ".........i......",
        "........iJi.....",
        "...iiii.iJji....",
        "..iJuuJiJJjIi...",
        ".iJuLLuiJjVjIi.k",
        ".iuLJJLiJjVjIikk",
        "kiuLJuLiJVjjVkMk",
        "kkiJLLuciiVIkLMk",
        "kLkiiidcndokuLMk",
        "kuLkkkkkkkkuLMDk",
        ".kuLLuLLLuLLMDk.",
        "..kMuLLLuLMMDk..",
        "...kkMMuMMDkk...",
        ".....kkkkkk.....",
        "................",
    ])


def rushie():
    # Rushie's Supper: a mackerel, head up, and half an egg in a striped paper cone
    return hand([
        "....AA..........",
        "...AEFA.........",
        "..AEBFKA........",
        "..ABJAFA..iii...",
        ".ABEAAFKAiJJJi..",
        ".AEBEFFKiJGGlji.",
        ".ABEBFKAiJGlgji.",
        ".ABBEFKAiJlggji.",
        "RRBEBFKARRJjjRRR",
        "RJJRRRRRJJRRRjIR",
        ".RJJTJJTjjTjIIR.",
        "..RJTJJTjjTjIR..",
        "...RJTJTjTjIR...",
        "....RJTTTjIR....",
        ".....RJTjIR.....",
        "......RRRR......",
    ], {"A": ("water", 0), "B": ("water", 2), "E": ("water", 4), "F": ("water", 6), "K": ("water", 7)})


def thalwen():
    # Thalwen's Plate: one long razor clam gaping on a plate, pink meat out of it, honey over all
    return hand([
        "...........xxx..",
        ".........xxYZYx.",
        ".......xxYZYzYx.",
        ".....xxYZYzYxxq.",
        "....xYZYzYxxqPPq",
        "..xxYZzYxxqPPGpq",
        ".xYZYzxxqPPpglsq",
        ".xYzxxqPPpGlpsq.",
        "xYxxqPPGlpgssqx.",
        "xxqqqqqlqqgqqxYx",
        "xZYYxxxlxxgxxYZx",
        "ixYZZYYgYZYYZYxi",
        "iJxxxxxxxxxxxxJi",
        ".iJJJjgljjjIIIi.",
        "..iiiiiiiiiiii..",
        "................",
    ])


def wren():
    # Wren's Supper: a fluted milk pudding turned out of its mould, pine nuts on top, a blue plate
    return hand([
        ".......yy.......",
        "...yy.y88y.yy...",
        "..y88yy887y88y..",
        "..y887y877y877y.",
        "..y877yy7yy877y.",
        "..iyyyyyyyyyyyi.",
        "..iJJJJJJjjjIi..",
        ".iJJIjJJIjjIIIi.",
        ".iJJIjJJIjjIIIi.",
        "iJJJIjJJIjjjIIIi",
        "iJJjIjJJIjjjIIIi",
        "iJJjIjJJIjjjIIIi",
        "iiJJiiJJiijjiIii",
        "AiiiFFiiFFiiEiiA",
        ".AAFFEEEEEEBBAA.",
        "...AAAAAAAAAA...",
    ], AZURE, SPUD)


def garden_pot():
    # the placed pot (`garden-pot-placed`) grown to fill the slot: rolled rim, dark soil, narrow foot
    return hand([
        "................",
        "..OOOOOOOOOOOO..",
        ".OSSSLLLLLLMMDO.",
        ".OSOssssssssODO.",
        ".OLssusssusssDO.",
        ".OSLLLLLLLLMMDO.",
        ".OSSLLLLLLMMMDO.",
        ".OLMMMMMMMMDDDO.",
        "..OOOOOOOOOOOO..",
        "..ODDDDDDDDDDO..",
        "..OSLLMMMMMDDO..",
        "...OSLMMMMDDO...",
        "...OLLMMMMDDO...",
        "...OLMMMMDDDO...",
        "....OLMMMDDO....",
        "....OOOOOOOO....",
    ], ramp("amber", "ODMLS"), {"s": ("soil", 0), "u": ("soil", 2)})


def refined_crystal():
    # clear quartz cut clean: upright, a point at both ends, three faces, a glint
    return hand([
        ".......aa.......",
        "......aJea...K..",
        ".....aJJeba.KKK.",
        "....aJJKfebaaK..",
        "...aJJKfffeba...",
        "...aJKKKKKeba...",
        "...aJJKfffeba...",
        "...aJJKffeeba...",
        "...aJJKffeeba...",
        "...aJjKfeeeba...",
        "...aJjKfeeeba...",
        "...ajjKKKKeba...",
        "...afjKfeebba...",
        "....afjKeeba....",
        ".....affeba.....",
        "......aaaa......",
    ], {"K": ("limewash", 6)})


DISHES = {"jam_tart": "Jam tart", "farmhouse_stew": "Farmhouse stew", "healing_broth": "Healing broth",
          "runners_porridge": "Runner's porridge", "camp_scramble": "Camp scramble",
          "honeyed_milk": "Honeyed milk", "tower_tonic": "Tower tonic", "dilly": "Dilly's Pot",
          "korvi": "Korvi's Pot", "maren": "Maren's Pie", "marl": "Marl's Hash",
          "rundahl": "Greencoat's Hash", "rushie": "Rushie's Supper", "thalwen": "Thalwen's Plate",
          "wren": "Wren's Supper"}
GOODS = {"garden_pot": "Garden pot", "refined_crystal": "Refined crystal"}
SUPPERS = ("dilly", "korvi", "maren", "marl", "rundahl", "rushie", "thalwen", "wren")
SRC = os.path.dirname(OUT)
# beside the two goods: the placed pot, and the minerals the crystal must not be taken for
NEAR = {"placed pot": "placed-machines/garden-pot-placed.png", "quartz": "icons-minerals/icon-quartz-crystal.png",
        "diamond": "icons-minerals/icon-diamond.png", "selenite": "icons-minerals/icon-icicle-selenite.png",
        "clay": "icons-minerals/icon-clay.png"}


def path(key):
    if key == "garden_pot":
        return os.path.join(SRC, "icons-materials", "icon-good-garden-pot.png")
    if key == "refined_crystal":
        return os.path.join(SRC, "icons-minerals", "icon-refined-crystal.png")
    return os.path.join(OUT, f"icon-good-{key.replace('_', '-')}{'-supper' if key in SUPPERS else ''}.png")


def build():
    return {k: np.asarray(globals()[k](), np.uint8) for k in (*DISHES, *GOODS)}


def review(built):
    pal = px.variant_palette("home")

    def pic(a):
        return Image.fromarray(px.to_rgba(a, pal), "RGBA")

    new = [(n, pic(built[k])) for k, n in {**DISHES, **GOODS}.items()]
    near = [(n, pic(px.read_indexed(os.path.join(SRC, f)))) for n, f in NEAR.items()]
    old = [(n, pic(a)) for n, a in zip(ds.NAMES.values(), ds.build().values())]
    old += [(k, pic(px.read_indexed(os.path.join(OUT, f"icon-good-{k}.png")))) for k in ds.APPROVED]
    cw, ch, per = 128, 118, 8
    rows = [("New, 6x and 1x", new + near), ("Approved before, to compare, 6x and 1x", old)]
    im = Image.new("RGBA", (per * cw + 8, 7 * ch + 150), (235, 218, 206, 255))
    d = ImageDraw.Draw(im)
    ink = (60, 40, 30, 255)
    y0 = 4
    for title, cells in rows:
        d.text((8, y0), title, fill=ink)
        for k, (n, p) in enumerate(cells):
            x, y = 8 + (k % per) * cw, y0 + 16 + (k // per) * ch
            im.alpha_composite(p.resize((96, 96), Image.NEAREST), (x, y))
            im.alpha_composite(p, (x + 100, y + 40))
            d.text((x, y + 98), n, fill=ink)
        y0 += 20 + -(-len(cells) // per) * ch
    for k, (_, p) in enumerate(new + old):  # all together, 1x and 2x
        im.alpha_composite(p, (8 + (k % 17) * 20, y0 + (k // 17) * 20))
        im.alpha_composite(p.resize((32, 32), Image.NEAREST), (356 + (k % 17) * 38, y0 + (k // 17) * 34))
    out = os.path.join(ROOT, "art-source", "build", "review")
    os.makedirs(out, exist_ok=True)
    im.convert("RGB").save(os.path.join(out, "pc-G04-dishes2-sheet.png"))


if __name__ == "__main__":
    done = build()
    review(done)
    if "--write" in sys.argv:
        for key, art in done.items():
            px.write_indexed(art, path(key))
        print("wrote", len(done))
