"""IR5 specs for the 18 fish sheet goods and shellfish (note 115, icon drawing rules), drawn by
`draw_goods.py`. Shape specs list parts back to front (see `draw_goods.py`); the three fish are
fish kit specs (`fishkit.py`), kept apart from the 52 fish by colour and one mark each.

What each item is (content data): brook, tide and glow jelly are water finds (`waterfinds.json`,
kind jelly); gloop jelly and gilded jelly drop from the gloops (`creatures.json`, gilded from the
Golden Gloop). Frostfin is the ice fishing prize fish (`ice-fishing.json`); lamp minnow and
midnight gar are Night Market pier fish (`market-pier.json`), as is the pearl. Shell drops from
the Rock Crab (`creatures.json`). The eight shellfish come from the shellfish pot (`pots.json`).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "icons-fish", "redraw"))
from fishkit import GAR, TORPEDO, I, R, preset  # noqa: E402,F401


def ell(cx, cy, rx, ry, ang=0.0):
    return ("ell", cx, cy, rx, ry, ang)


def tube(*pts):
    return ("tube", list(pts))


# ---- jellies: one moulded jelly, told apart by hue and one mark each ------------------------
def jelly(ramp, px=(), glints=(), glintcol=("gold", 4), lines=()):
    """A moulded jelly seen a little from above: a flat lit top, fluted sides, a wide foot, a
    glossy shine down the left and light through it at the bottom right."""
    name, o, d, m, li, sh = ramp
    base = [
        (4, 6, ("cream", 4)), (4, 7, ("cream", 4)), (3, 9, (name, sh)), (3, 10, (name, sh)),  # gloss
        (12, 12, (name, li)), (11, 13, (name, li)),  # light through the jelly
    ]
    flutes = [([(6, 6), (6, 13)], (name, d)), ([(10, 6), (10, 13)], (name, d))]
    return dict(
        parts=[
            dict(shape=("poly", [(3.4, 4), (12.6, 4), (14.2, 7), (15.6, 13.2), (14.6, 15), (1.4, 15),
                                 (0.4, 13.2), (1.8, 7)]), ramp=ramp),
            dict(shape=ell(8, 4.4, 4.6, 2.0), ramp=(name, o, li, li, sh, sh), seam=False),
        ],
        px=base + list(px), glints=list(glints), glintcol=glintcol, lines=flutes + list(lines),
    )


ICONS = {
    # river and marsh lake in spring: a pale water blue jelly with two bubbles inside
    "good-brook-jelly": jelly(("water", 1, 3, 4, 6, 7), px=[
        (8, 8, ("water", 7)), (8, 9, ("water", 2)), (12, 10, ("water", 7)), (12, 11, ("water", 2)),
        (8, 12, ("water", 7)), (8, 13, ("water", 2)),
    ]),
    # sea in summer: a coral pink jelly with a pale wave across it
    "good-tide-jelly": jelly(("cloth", 0, 2, 3, 4, 5), lines=[
        ([(1, 10), (2, 9), (4, 9), (5, 10), (6, 10), (7, 9), (9, 9), (10, 10), (11, 10), (12, 9),
          (14, 9), (15, 10)], ("cream", 4)),
        ([(1, 11), (2, 10), (4, 10), (5, 11), (6, 11), (7, 10), (9, 10), (10, 11), (11, 11), (12, 10),
          (14, 10), (15, 11)], ("cloth", 1)),
    ]),
    # cave pool in winter: a dark violet jelly with glowing gold spots
    "good-glow-jelly": jelly(("root", 0, 1, 2, 3, 4), px=[
        (8, 8, ("gold", 4)), (4, 12, ("gold", 4)), (12, 10, ("gold", 4)), (8, 13, ("gold", 3)),
        (13, 13, ("gold", 3)),
    ]),
    # a drop from the gloops: a green slime jelly with a drip running off its foot
    "good-gloop-jelly": jelly(("meadow", 0, 2, 3, 5, 6), px=[
        (13, 15, None), (14, 15, None), (12, 15, ("meadow", 3)), (11, 15, ("meadow", 0)), (13, 14, ("meadow", 0)),
        (14, 14, ("meadow", 0)), (15, 12, ("meadow", 0)), (15, 13, ("meadow", 0)), (15, 14, ("meadow", 4)),
        (15, 15, ("meadow", 0)),
    ]),
    # the Golden Gloop's rare drop: a gold jelly with a sparkle
    "good-gilded-jelly": jelly(("gold", 0, 1, 2, 3, 4), glints=[(13, 2)], glintcol=("gold", 4)),
    # a round pearl, lilac white with a cool sheen
    "good-pearl": dict(
        parts=[dict(shape=ell(8, 8.4, 6.2, 6.2), ramp=("limewash", 1, 3, 4, 5, 6))],
        px=[(5, 5, ("cream", 4)), (6, 5, ("cream", 4)), (5, 6, ("cream", 4)),
            (11, 12, ("skin", 4)), (12, 11, ("skin", 4))],
    ),
    # the Rock Crab's shell: an empty brown carapace seen from above, its thick rim below, eye
    # notches and spikes along the front edge, dark mottles and the H groove
    "good-shell": dict(
        parts=[
            dict(shape=("poly", [(2, 6.4), (5, 4.8), (11, 4.8), (14, 6.4), (15.8, 8.2), (14.4, 9.8), (12.6, 13.6),
                                 (9.6, 15.4), (6.4, 15.4), (3.4, 13.6), (1.6, 9.8), (0.2, 8.2)]),
                 ramp=("dirt", 0, 1, 1, 1, 1)),
            dict(shape=("poly", [(2, 5), (5, 3.4), (11, 3.4), (14, 5), (15.8, 6.8), (14.4, 8.4), (12.6, 12.2),
                                 (9.6, 14), (6.4, 14), (3.4, 12.2), (1.6, 8.4), (0.2, 6.8)]),
                 ramp=("dirt", 0, 1, 2, 3, 4), seam=False),
        ],
        lines=[([(5, 6), (6, 8), (10, 8), (11, 6)], ("dirt", 1)), ([(8, 8), (8, 11)], ("dirt", 1))],
        px=[(6, 3, ("dirt", 0)), (9, 3, ("dirt", 0)), (5, 4, ("cream", 4)), (3, 5, ("dirt", 4)),
            (0, 5, ("dirt", 0)), (15, 5, ("dirt", 0)), (0, 9, ("dirt", 0)), (15, 9, ("dirt", 0)),
            (1, 11, ("dirt", 0)), (14, 11, ("dirt", 0)),
            (4, 9, ("bark", 3)), (11, 10, ("bark", 3)), (12, 7, ("bark", 3)), (6, 11, ("bark", 3))],
    ),
    # ---- shellfish ----
    # crab: wide orange body, two raised claws, eyes on stalks, legs at the sides
    "shell-crab": dict(
        parts=[
            dict(shape=tube((3, 10, 0.7), (0.6, 13, 0.6)), ramp=("amber", 0, 1, 1, 2, 2)),
            dict(shape=tube((4, 11, 0.7), (1.8, 14.6, 0.6)), ramp=("amber", 0, 1, 1, 2, 2)),
            dict(shape=tube((13, 10, 0.7), (15.4, 13, 0.6)), ramp=("amber", 0, 1, 1, 2, 2)),
            dict(shape=tube((12, 11, 0.7), (14.2, 14.6, 0.6)), ramp=("amber", 0, 1, 1, 2, 2)),
            dict(shape=tube((5, 8, 1.0), (3.2, 5, 1.0)), ramp=("amber", 0, 1, 2, 3, 4)),
            dict(shape=tube((11, 8, 1.0), (12.8, 5, 1.0)), ramp=("amber", 0, 1, 2, 3, 4)),
            dict(shape=ell(8, 10.2, 6.6, 3.9), ramp=("amber", 0, 1, 2, 3, 4)),
            dict(shape=ell(3, 3.2, 2.5, 2.6), ramp=("amber", 0, 1, 2, 3, 4)),
            dict(shape=ell(13, 3.2, 2.5, 2.6), ramp=("amber", 0, 1, 2, 3, 4)),
        ],
        px=[(3, 1, None), (3, 2, None), (13, 1, None), (13, 2, None), (3, 3, ("amber", 0)), (13, 3, ("amber", 0)),
            (6, 6, ("amber", 0)), (9, 6, ("amber", 0)), (6, 5, ("cream", 4)), (9, 5, ("cream", 4))],
    ),
}

# crayfish and pearl lobster: long, head top right with two claws, tail fan bottom left


def longclaw(ramp, k, pearl=False):
    """A crayfish or lobster on the diagonal, tail fan at the bottom left, two claws side by side
    ahead of the head at the top right with a gap between them; k scales its length (s along the
    body from the tail tip, q across it)."""
    r2 = 2 ** 0.5

    def P(s, q):
        s, q = s * k + (1 - k) * 9.5, q * (0.6 + 0.4 * k)
        return 0.5 + (s + q) / r2, 15.5 + (q - s) / r2

    def T(*pts):
        return tube(*[(*P(s, q), r * (0.7 + 0.3 * k)) for s, q, r in pts])

    leg = (ramp[0], ramp[1], ramp[2], ramp[2], ramp[3], ramp[3])
    parts = [
        dict(shape=("poly", [P(0.2, -2.6), P(3.4, -1.0), P(3.4, 1.0), P(0.2, 2.6), P(-0.4, 0)]), ramp=ramp),
        dict(shape=T((9, 1, 0.5), (8, 4.2, 0.5)), ramp=leg),
        dict(shape=T((10.6, 1, 0.5), (10.6, 4.2, 0.5)), ramp=leg),
        dict(shape=T((11.4, -1.6, 0.7), (13.6, -3.2, 0.8)), ramp=ramp),
        dict(shape=T((11.4, 1.6, 0.7), (13.6, 3.2, 0.8)), ramp=ramp),
        dict(shape=T((2.6, 0, 1.3), (6.4, 0, 1.7), (10.0, 0, 2.3), (13.2, 0, 1.8)), ramp=ramp,
             rings=[(*P(14.0, 0), 2.2, 0.7, ramp[2])]),
        dict(shape=T((13.4, -3.4, 1.4), (15.6, -3.6, 1.8), (17.6, -3.2, 1.1)), ramp=ramp),
        dict(shape=T((13.4, 3.4, 1.4), (15.6, 3.6, 1.8), (17.6, 3.2, 1.1)), ramp=ramp),
    ]
    spec = dict(parts=parts, px=[], lines=[([tuple(round(v) for v in P(13.8, -0.6)), tuple(round(v) for v in P(18.6, -0.4))],
                                            (ramp[0], ramp[1]))])
    for q in (-3.3, 3.3):  # the pincer slit at each claw tip
        x, y = (round(v - 0.5) for v in P(17.8, q))
        spec["px"].append((x, y, None))
    if pearl:
        spec["lines"] = []  # the pearl, held between the claws, in place of the antennae
        spec["parts"].append(dict(shape=ell(*P(17.0, 0), 1.8, 1.8, 0), ramp=("limewash", 1, 4, 5, 6, 6)))
        x, y = (round(v - 1.2) for v in P(17.0, 0))
        spec["px"] += [(x, y, ("cream", 4))]
    return spec


ICONS["shell-crayfish"] = longclaw(("bark", 0, 2, 3, 4, 5), 0.86)
ICONS["shell-pearl-lobster"] = longclaw(("cloth", 0, 1, 2, 3, 4), 1.0, pearl=True)

ICONS.update({
    # spiny shrimp: a pink curled C, head at the top right, spines along the back, a tail fan
    "shell-spiny-shrimp": dict(
        parts=[
            dict(shape=("poly", [(8.6, 11.2), (12.8, 10.2), (14.0, 13.6), (12.6, 15.4), (9.0, 15.0)]),
                 ramp=("skin", 0, 2, 3, 4, 5)),
            dict(shape=tube((12.4, 4.6, 2.6), (8.6, 3.4, 2.8), (4.8, 4.8, 2.6), (3.4, 8.6, 2.3),
                            (4.8, 12.0, 1.9), (8.4, 13.0, 1.6)), ramp=("skin", 0, 2, 3, 4, 5)),
        ],
        lines=[([(8, 1), (8, 5)], ("skin", 1)), ([(4, 3), (6, 6)], ("skin", 1)), ([(1, 8), (5, 8)], ("skin", 1)),
               ([(3, 12), (6, 10)], ("skin", 1)), ([(14, 4), (15, 2)], ("skin", 0))],
        px=[(13, 3, ("skin", 0)), (13, 4, ("cream", 4)),
            (10, 0, ("skin", 0)), (6, 0, ("skin", 0)), (2, 2, ("skin", 0)), (0, 6, ("skin", 0)), (0, 10, ("skin", 0))],
    ),
    # river mussel: a long blue black shell on the diagonal, pointed end bottom left, growth rings
    "shell-river-mussel": dict(
        parts=[dict(shape=tube((1.6, 14.4, 1.3), (5.2, 10.6, 3.2), (9.8, 5.8, 3.9), (12.6, 3.2, 2.9)),
                    ramp=("shingle", 0, 1, 2, 3, 4), rings=[(1.4, 14.6, 2.6, 0.8, 1)])],
        px=[(4, 9, ("azure", 3)), (6, 7, ("azure", 3)), (8, 5, ("azure", 4)), (9, 4, ("azure", 4))],
    ),
    # marsh clam: a wide rounded sage clam, the hinge beak at the top left of centre, concentric
    # growth ribs
    "shell-marsh-clam": dict(
        parts=[dict(shape=("poly", [(6.4, 2.2), (9.6, 3.0), (13.2, 5.0), (15.4, 8.4), (15.2, 11.4), (12.4, 13.8),
                                    (8, 14.4), (3.6, 13.8), (0.8, 11.4), (0.6, 8.4), (2.2, 5.0), (4.4, 3.2)]),
                    ramp=("sage", 0, 1, 2, 3, 4), rings=[(6.4, 1.4, 2.4, 1.0, 1)])],
        px=[(6, 2, ("sage", 0)), (6, 3, ("sage", 4)), (3, 6, ("cream", 4)), (4, 5, ("sage", 4))],
    ),
    # ladle snail: a brown coiled shell on a pale foot, eye stalks to the left
    "shell-ladle-snail": dict(
        parts=[
            dict(shape=tube((1.4, 7.8, 0.6), (2.6, 11.4, 0.7)), ramp=("limewash", 1, 2, 3, 4, 5)),
            dict(shape=tube((3.6, 8.2, 0.6), (3.8, 11.4, 0.7)), ramp=("limewash", 1, 2, 3, 4, 5)),
            dict(shape=tube((2.2, 12.4, 1.8), (14.8, 13.6, 1.3)), ramp=("limewash", 1, 2, 3, 4, 5)),
            dict(shape=ell(9.6, 7.0, 5.6, 5.4), ramp=("bark", 1, 2, 3, 4, 5), spiral=[(10.0, 7.2, 2.6, 0.9, 2)]),
        ],
    ),
    # reef periwinkle: a bright coral top shell, a squat cone of four stepped whorls, teal spots
    # along each whorl, a pale mouth at the bottom right
    "shell-reef-periwinkle": dict(
        parts=[
            dict(shape=ell(8.0, 2.2, 1.5, 1.3), ramp=("cloth", 0, 2, 3, 4, 5)),
            dict(shape=ell(8.0, 4.8, 3.1, 1.9), ramp=("cloth", 0, 2, 3, 4, 5)),
            dict(shape=ell(8.0, 8.0, 5.0, 2.4), ramp=("cloth", 0, 2, 3, 4, 5)),
            dict(shape=ell(8.0, 11.6, 7.1, 3.0), ramp=("cloth", 0, 2, 3, 4, 5)),
            dict(shape=ell(11.4, 12.8, 2.6, 1.6), ramp=("linen", 1, 3, 3, 4, 4)),
            dict(shape=ell(11.6, 13.0, 1.4, 0.8), ramp=("cloth", 0, 0, 0, 1, 1), outline=False),
        ],
        px=[(9, 5, ("water", 5)), (6, 8, ("water", 5)), (10, 8, ("water", 5)),
            (4, 12, ("water", 5)), (8, 12, ("water", 5)), (6, 2, ("cream", 4))],
    ),
    # ---- fish goods: three fish kept apart from the 52 ----
    # frostfin, the ice fishing prize: a deep blue fish under white frost fins
    "good-frostfin": dict(
        body=preset(TORPEDO, L=11.0, hb=3.0, hl=2.7),
        back=R("azure", 0, 1, 2, 3, 4), belly=R("silver", 0, 2, 4, 5, 5), fin=R("limewash", 2, 4, 5, 6, 6),
        tail=("fork", 3.4, 2.8), fins=["dorsal", "anal"],
        glints=[(2, 2)], glintcol=("azure", 4),
    ),
    # lamp minnow, Night Market: a small night blue minnow with a glowing gold belly
    "good-lamp-minnow": dict(
        body=preset(TORPEDO, L=10.0, hb=2.8, hl=2.2), size=12,
        back=R("azure", 0, 1, 1, 2, 3), belly=R("gold", 1, 3, 4, 4, 4), fin=R("azure", 0, 1, 2, 3, 3),
        tail=("fork", 3.0, 2.4), fins=["dorsal"], glints=[(12, 12)],
    ),
    # midnight gar, Night Market: a long night blue gar with star speckles and a beak
    "good-midnight-gar": dict(
        body=preset(GAR, L=12.0, hb=2.4, hl=2.2), depth=0.4,
        back=R("shingle", 0, 0, 1, 2, 3), belly=R("azure", 0, 1, 2, 3, 4), fin=R("shingle", 0, 1, 2, 3, 4),
        tail=("round", 2.6, 2.2), fins=["dorsal_back", "anal"],
        marks=[("speckle", I("cream", 4), 0.1, 7, -0.2, 1.0)],
    ),
})

ICONS = dict(sorted(ICONS.items()))
