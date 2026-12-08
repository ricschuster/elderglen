"""IR4a fish specs (note 115, "Icon drawing rules"): the first 26 fish, alphabetically
`arctic-char` to `hermit-trout`, as specs for `fishkit.draw()`. Silhouette first, then hue,
then markings; the rare fish and the legends get one stronger feature (a crown, a glow, a sail,
glints) and stay fish. Edit a spec and rerun `draw_fish.py`."""
import numpy as np

from fishkit import (DEEP, EEL, GAR, RAY, TORPEDO, WHISKERED, I, R, cover, inpoly,
                     poly_part, preset, segdist, stamp)

TRIM = I("trim", 0)


def line_px(f, cv, pts, col, w=1.0, keep_z=True):
    """A stroke in fish coordinates (s, v), drawn after the outline in one colour."""
    m = cover(segdist(f.S, f.V, pts) <= w / 2, 0.3)
    cv.idx[m] = col
    cv.z[m] = np.maximum(cv.z[m], 0)


def dot(f, cv, s, v, col, size=1):
    x, y = f.xy(s, v)
    x, y = int(x), int(y)
    cv.idx[y:y + size, x:x + size] = col


def head_pts(f, pts, side=1):
    """(t, h) above the back edge (or below the belly) to (s, v)."""
    return [(t * f.L, side * ((f.hb(t) if side > 0 else f.hl(t)) + h)) for t, h in pts]


# ---- extras ----------------------------------------------------------------------------------
def crown(f, cv):
    """An upright gold crown with a red gem sitting on the head."""
    x, y = f.xy(0.72 * f.L, f.hb(0.72) + 0.6)
    x, y = int(round(x)) - 2, int(round(y)) - 4
    stamp(cv, x, y, ["o.o.o", "SoSoS", "SLSLS", "LMRML", "ooooo"],
          {"o": I("gold", 0), "S": I("gold", 4), "L": I("gold", 3), "M": I("gold", 2), "R": I("cloth", 3)})


def lure(f, cv):
    line_px(f, cv, [(0.8 * f.L, f.hb(0.8) + 0.3), (0.9 * f.L, f.hb(0.8) + 2.2), (1.05 * f.L, f.hb(0.9) + 2.6),
                    (1.12 * f.L, f.hb(0.9) + 1.8)], I("root", 1), 1.1)
    x, y = f.xy(1.14 * f.L, f.hb(0.9) + 1.3)
    x, y = int(round(x)), int(round(y))
    cv.idx[y - 1:y + 2, x - 1:x + 2] = I("bloom", 1)
    cv.idx[y - 1:y + 1, x - 1:x + 1] = I("bloom", 2)
    cv.idx[y - 1, x - 1] = I("cream", 4)


def fangs(f, cv):
    dot(f, cv, f.L - 1.0, -0.2, I("cream", 4))
    dot(f, cv, f.L - 2.0, -0.5, I("cream", 4))


def ray_tail(f, cv):
    line_px(f, cv, [(0.3, 0.0), (-2.2, 0.4), (-3.8, 1.6)], I("dirt", 0), 1.2)
    dot(f, cv, 0.78 * f.L, 1.2, TRIM)
    dot(f, cv, 0.78 * f.L, -1.4, TRIM)
    dot(f, cv, 0.78 * f.L - 1.0, 1.2, I("cream", 3))


def kype(f, cv):
    o = R("wool", 0, 1, 2, 3, 4)
    poly_part(f, cv, [(f.L - 2.6, -0.6), (f.L + 0.4, -0.8), (f.L + 1.4, 0.2), (f.L + 1.6, 1.2), (f.L + 0.6, 0.0),
                      (f.L - 0.2, -1.9), (f.L - 2.4, -2.1)], o, lit=False)


def moss(f, cv):
    for t, h in ((0.5, -0.8), (0.58, -0.7)):
        dot(f, cv, t * f.L, f.hb(t) + h, I("needle", 3))



def sail_flame(f, cv):
    """Recolour the hearthfin sail by height: red at the root, amber, gold tips."""
    hb = f.hb(np.clip(f.Sp / f.L, 0, 1))
    up = f.Vp - hb
    sail = (cv.idx > 0) & ~cv.body & (f.Vp > 0) & (f.Sp > 0.15 * f.L) & (f.Sp < 0.85 * f.L) & (up > 0.3)
    edge = sail & (cv.idx == I("fruit", 0))
    rays = sail & ~edge & (np.round(f.Sp * 0.7) % 2 == 0)
    cv.idx[sail & (up > 2.2)] = I("amber", 3)
    cv.idx[sail & (up > 4.0)] = I("gold", 4)
    cv.idx[rays & (up < 2.2)] = I("fruit", 1)
    cv.idx[rays & (up >= 2.2) & (up < 4.0)] = I("amber", 2)
    cv.idx[edge & (up > 2.2)] = I("amber", 1)
    cv.idx[edge & (up > 4.0)] = I("gold", 1)


def flame_fins(f, cv):
    hb = f.hb(np.clip(f.Sp / f.L, 0, 1))
    fin = (cv.idx > 0) & ~cv.body
    cv.idx[fin & (f.Vp - hb > 1.5) & (f.Sp > 0)] = I("amber", 3)
    cv.idx[fin & (f.Sp < -2.4)] = I("amber", 3)


def fronds(f, cv):
    """Fern frond fins: a dark midrib along each fin and the tail, the lit leaflets either side."""
    hb = f.hb(np.clip(f.Sp / f.L, 0, 1))
    hl = f.hl(np.clip(f.Sp / f.L, 0, 1))
    fin = (cv.idx > 0) & ~cv.body & (cv.idx != I("leaf", 0))
    cv.idx[fin & (f.Vp > 0) & (np.abs(f.Vp - hb - 1.3) < 0.5)] = I("leaf", 2)
    cv.idx[fin & (f.Vp < 0) & (np.abs(-f.Vp - hl - 1.1) < 0.5) & (f.Sp > 0)] = I("leaf", 2)
    cv.idx[fin & (f.Sp < -0.6) & (np.abs(f.Vp) < 0.5)] = I("leaf", 2)


def quills(f, cv):
    """Cold-quill's dorsal as a comb of pale quills: dark gaps between the spines."""
    hb = f.hb(np.clip(f.Sp / f.L, 0, 1))
    fin = (cv.idx > 0) & ~cv.body & (f.Vp > hb + 0.6) & (f.Sp > 0.2 * f.L)
    cv.idx[fin & (np.round(f.Sp * 0.75) % 2 == 1) & (cv.idx != I("silver", 0))] = I("azure", 1)


def spine(f, cv):
    m = cv.body & (np.abs(f.Vp + 0.1) < 0.45) & (f.Sp > 0.6) & (f.Sp < 0.8 * f.L)
    cv.idx[m] = I("water", 4)


# ---- the fish --------------------------------------------------------------------------------
FISH = {
    # mountain lake char: slim trout shape, teal grey back, orange red belly, pale spots,
    # white leading edges on the lower fins
    "arctic-char": dict(
        body=preset(TORPEDO, L=12.0, hb=2.5, hl=2.6),
        back=R("water", 0, 1, 2, 3, 5), belly=R("amber", 0, 1, 2, 3, 4), fin=R("fruit", 0, 1, 2, 3, 4),
        tail=("fork", 3.6, 2.6), fins=["dorsal", "anal"], pecramp=R("fruit", 0, 1, 3, 4, 4),
        marks=[("spots", I("cream", 3), [(0.2, 0.4), (0.35, 0.6), (0.45, 0.2), (0.6, 0.5), (0.3, 0.1)])],
    ),
    # marsh loach: slim, bent, olive with a row of dark spots, three stubby barbels
    "bogwhisker": dict(
        body=preset(EEL, L=12.5, hb=2.3, hl=2.1, bend=0.45, tm=0.62, ped=0.4, nose=2.2), depth=0.44,
        back=R("post", 0, 1, 2, 3, 4), belly=R("thatch", 1, 3, 5, 6, 7), fin=R("post", 0, 1, 2, 3, 4),
        tail=("round", 2.6, 2.2), fins=["dorsal_low", "anal"], pectoral=None, gill=0.8,
        marks=[("spots", I("post", 0), [(0.12, 0.0), (0.27, 0.1), (0.42, 0.1), (0.57, 0.1)])],
        whiskers=[([(0.0, -0.2), (0.8, -1.0)], I("post", 1), 0.9), ([(0.0, 0.4), (0.9, 0.9)], I("post", 1), 0.9)],
        eye=(0.88, 0.35, "small"),
    ),
    # river minnow: small slim fish, olive back, silver belly, one bold dark side stripe
    "brookslip": dict(
        body=preset(TORPEDO, L=10.5, hb=1.9, hl=1.9),
        back=R("post", 0, 1, 2, 3, 4), belly=R("silver", 0, 2, 3, 5, 5), fin=R("silver", 0, 2, 3, 4, 5),
        tail=("fork", 3.0, 2.2), fins=["dorsal", "anal"], pectoral=None,
        marks=[("stripe", I("stone", 1), -0.15, 0.25, 0.02, 0.8)], shine=(0.55, 0.85, 0.3, 0.55),
    ),
    # marsh bullhead: a tadpole, huge flat head, short body, round tail, mottled brown
    "bullhead": dict(
        body=preset(WHISKERED, L=10.5, hb=3.0, hl=2.6, tm=0.75, tmb=0.7, ped=0.3, nose=3.5),
        back=R("bark", 0, 1, 3, 4, 5), belly=R("dirt", 0, 1, 2, 3, 4), fin=R("bark", 0, 1, 2, 3, 4),
        tail=("round", 3.0, 2.2), fins=["dorsal_low", "anal"], pectoral=(0.7, 3.0),
        marks=[("speckle", I("bark", 1), 0.3, 4, 0.0, 1.0)],
        whiskers=[([(0.0, -0.5), (1.3, -1.6)], I("bark", 0), 1.1), ([(-0.3, 0.6), (1.0, 1.7)], I("bark", 0), 1.1),
                  ([(-0.6, -1.4), (0.2, -2.9)], I("bark", 0), 1.0)],
    ),
    # forest lake carp: deep bronze body, scale lattice, one small barbel, plain fins
    "carp": dict(
        body=preset(DEEP, L=11.0, hb=3.6, hl=3.2),
        back=R("thatch", 1, 2, 4, 5, 7), belly=R("gold", 0, 1, 2, 3, 4), fin=R("thatch", 1, 2, 3, 4, 5),
        tail=("fork", 3.4, 3.0), fins=["dorsal", "anal"], fingrow=1.9,
        marks=[("scales", I("thatch", 3), -0.4, 0.9)],
        whiskers=[([(-0.2, -0.6), (0.9, -1.6)], I("thatch", 1), 1.0)],
    ),
    # marsh catfish: long, flat broad head, slate, two long sweeping whiskers, long anal fin
    "catfish": dict(
        body=preset(WHISKERED, L=13.0, hb=2.5, hl=2.2, tmb=0.4, noseb=4.0),
        back=R("shoal", 0, 1, 1, 2, 3), belly=R("limewash", 1, 3, 4, 5, 6), fin=R("shoal", 0, 1, 2, 3, 4),
        tail=("fork", 3.0, 2.4),
        fins=["dorsal_low", (-1, [(0.05, -0.8), (0.08, 0.9), (0.45, 0.6), (0.48, -0.8)], R("shoal", 0, 1, 2, 3, 4))],
        whiskers=[([(-0.4, -0.7), (0.8, -1.8), (1.0, -3.2)], I("shoal", 0), 1.0),
                  ([(-0.4, 0.6), (1.0, 1.6), (2.0, 2.0)], I("shoal", 0), 1.0)],
    ),
    # sea cod: heavy body, three dorsal fins, pale lateral line, speckles, one chin barbel
    "cod": dict(
        body=preset(DEEP, L=12.0, hb=3.0, hl=2.9, tm=0.6, ped=0.3, nose=1.7),
        back=R("siding", 1, 2, 3, 4, 6), belly=R("limewash", 1, 3, 5, 6, 6), fin=R("siding", 1, 2, 3, 4, 5),
        tail=("fan", 3.2, 2.4),
        fins=[(1, [(0.46, -0.8), (0.52, 1.9), (0.64, 1.3), (0.68, -0.8)], R("siding", 1, 2, 3, 4, 5)),
              (1, [(0.14, -0.8), (0.2, 1.6), (0.36, 1.0), (0.4, -0.8)], R("siding", 1, 2, 3, 4, 5)),
              "anal"], fingrow=1.8,
        marks=[("speckle", I("siding", 2), 0.25, 7, 0.3, 1.0), ("stripe", I("cream", 4), -0.12, 0.12, 0.08, 0.68)],
        whiskers=[([(-1.3, -1.8), (-1.6, -3.6)], I("siding", 1), 1.0)],
    ),
    # mountain minnow: slim icy blue body with a tall row of pale quill spines
    "cold-quill": dict(
        body=preset(TORPEDO, L=11.0, hb=1.8, hl=1.8),
        back=R("azure", 0, 1, 2, 3, 4), belly=R("water", 1, 4, 5, 6, 7), fin=R("azure", 0, 1, 2, 3, 4),
        tail=("fork", 3.2, 2.4),
        fins=[(1, [(0.2, -0.8), (0.26, 3.0), (0.44, 3.6), (0.6, 3.0), (0.7, 1.0), (0.72, -0.8)],
               R("silver", 0, 2, 3, 5, 5)), "anal"], fingrow=1.0, after=quills,
        pectoral=None,
    ),
    # cove angler: a round purple body, big mouth with teeth, a glowing lure on a stalk
    "cove-lantern": dict(
        body=preset(DEEP, L=9.5, hb=3.5, hl=3.6, tm=0.55, nose=2.8, ped=0.3),
        back=R("root", 0, 1, 2, 3, 4), belly=R("linen", 0, 1, 2, 3, 4), fin=R("root", 0, 1, 2, 3, 4),
        tail=("fan", 2.8, 2.2), fins=["dorsal_low", "anal"], eye=(0.78, 0.4, "big"), gill=0.62,
        after=lambda f, cv: (lure(f, cv), fangs(f, cv)),
    ),
    # sea tuna, rare: big torpedo, navy back, silver belly, moon tail, gold finlets, a gold crown
    "crowned-tunny": dict(
        body=preset(TORPEDO, L=11.5, hb=3.1, hl=3.0, tm=0.55, ped=0.18, nose=1.7),
        back=R("azure", 0, 1, 1, 2, 4), belly=R("silver", 0, 2, 4, 5, 5), fin=R("azure", 0, 1, 2, 3, 4),
        tail=("lunate", 3.6, 3.4), fins=[(1, [(0.42, -0.8), (0.46, 1.4), (0.55, -0.8)], R("azure", 0, 1, 2, 3, 4)),
                                         (-1, [(0.3, -0.8), (0.34, 1.2), (0.42, -0.8)], R("azure", 0, 1, 2, 3, 4))],
        marks=[("plates", I("gold", 3), 1.4, 0.85, 0.02, 0.3), ("plates", I("gold", 3), 1.4, -0.85, 0.02, 0.28)],
        after=crown,
    ),
    # cove deep fish, rare: dark teal, fangs, a glowing eye and a row of green glow spots
    "deepglow": dict(
        body=preset(DEEP, L=10.5, hb=3.3, hl=3.4, nose=2.4),
        back=R("water", 0, 1, 1, 2, 3), belly=R("water", 0, 1, 2, 3, 4), fin=R("water", 0, 1, 2, 3, 4),
        tail=("fork", 3.2, 2.6), fins=["dorsal_low", "anal"], eye=(0.8, 0.35, "glow"),
        marks=[("spots", I("emerald", 1), [(0.15, -0.5), (0.3, -0.55), (0.45, -0.55), (0.6, -0.55), (0.3, 0.3),
                                            (0.5, 0.3)])],
        after=fangs,
    ),
    # cove opal, rare: rounded body, dusk purple back to coral belly, opal glints on the flank
    "dusk-opal": dict(
        body=preset(DEEP, L=10.5, hb=3.4, hl=3.1, tm=0.5),
        back=R("root", 0, 1, 2, 3, 5), belly=R("cloth", 0, 2, 4, 5, 5), fin=R("amber", 0, 1, 2, 3, 4),
        tail=("fan", 3.2, 2.6), fins=["dorsal", "anal"],
        marks=[("spots", I("azure", 4), [(0.25, 0.3), (0.5, -0.2)]), ("spots", I("emerald", 1), [(0.38, 0.0), (0.2, -0.4)]),
               ("spots", I("cream", 4), [(0.62, 0.0), (0.4, 0.5)])],
    ),
    # mountain pike: long, duck bill, dorsal far back, green with pale bean spots
    "echo-pike": dict(
        body=preset(GAR, L=12.5, hb=2.3, hl=2.1, beak=2.0, tm=0.4),
        back=R("needle", 0, 1, 2, 3, 5), belly=R("meadow", 1, 3, 5, 6, 7), fin=R("needle", 0, 1, 2, 3, 4),
        tail=("fork", 3.2, 2.4), fins=["dorsal_back", "anal"], gill=0.8, eye=(0.88, 0.4, "small"),
        marks=[("spots", I("meadow", 6), [(0.15, 0.4), (0.3, 0.6), (0.45, 0.3), (0.6, 0.6), (0.25, 0.0)])],
    ),
    # mountain trout: red body, square tail, glowing gold and dark spots
    "ember-trout": dict(
        body=preset(TORPEDO, L=12.0, hb=2.6, hl=2.4),
        back=R("fruit", 0, 1, 2, 3, 4), belly=R("amber", 0, 1, 3, 4, 4), fin=R("amber", 0, 1, 2, 3, 4),
        tail=("fan", 3.4, 2.6), fins=["dorsal", "anal"],
        marks=[("spots", I("gold", 4), [(0.2, 0.4), (0.4, 0.6), (0.55, 0.2), (0.32, 0.0)]),
               ("spots", I("fruit", 0), [(0.28, 0.6), (0.48, 0.4), (0.12, 0.2)])],
    ),
    # forest lake: slim green body under a tall frond dorsal and a frond tail
    "fernfin": dict(
        body=preset(TORPEDO, L=11.0, hb=2.1, hl=2.1),
        back=R("crop", 0, 1, 2, 3, 5), belly=R("meadow", 1, 4, 6, 7, 7), fin=R("leaf", 0, 2, 4, 5, 6),
        tail=("veil", 3.0, 2.6),
        fingrow=1.0, pectoral=None, after=fronds,
        fins=[(1, [(0.14, -0.8), (0.18, 2.0), (0.3, 2.6), (0.36, 1.8), (0.46, 3.6), (0.54, 2.4), (0.64, 3.2),
                   (0.72, 1.4), (0.76, -0.8)], R("leaf", 0, 2, 4, 5, 6)),
              (-1, [(0.2, -0.8), (0.26, 2.4), (0.36, 1.6), (0.46, 2.6), (0.54, -0.8)], R("leaf", 0, 2, 4, 5, 6))],
    ),
    # woods pond, unique: deep yellow green body with fern leaf chevrons
    "fernscale": dict(
        body=preset(DEEP, L=10.5, hb=3.6, hl=3.2),
        back=R("leaf", 0, 2, 3, 4, 6), belly=R("lawn", 1, 4, 6, 7, 7), fin=R("leaf", 0, 1, 2, 3, 5),
        tail=("fan", 3.2, 2.8), fins=["dorsal", "anal"], fingrow=1.9,
        marks=[("chevrons", I("lawn", 6), 2.2, 0.08, 0.68)],
    ),
    # river sturgeon: long, pointed snout, a row of pale plates, whiskers under the snout,
    # the tail's upper lobe longer
    "ferrywhisker": dict(
        body=preset(TORPEDO, L=13.0, hb=2.6, hl=2.3, tm=0.45, nose=1.2, ped=0.3),
        back=R("timber", 0, 1, 2, 3, 4), belly=R("cream", 0, 1, 2, 3, 4), fin=R("timber", 0, 1, 2, 3, 4),
        tail=("heter", 3.6, 2.4), fins=["dorsal_back", "anal"], gill=0.74,
        marks=[("plates", I("cream", 3), 1.8, 0.6, 0.05, 0.7), ("plates", I("cream", 3), 1.8, -0.35, 0.05, 0.6)],
        whiskers=[([(-1.0, -1.2), (-0.6, -3.6)], I("timber", 0), 1.0), ([(-2.2, -1.8), (-2.0, -4.0)], I("timber", 0), 1.0)],
    ),
    # mountain lake, rare: pale icy ghost, trailing veil fins, a faint spine, frost glints
    "glacier-ghost": dict(
        body=preset(DEEP, L=10.5, hb=3.1, hl=2.9),
        back=R("water", 2, 4, 5, 6, 7), belly=R("limewash", 2, 4, 5, 6, 6), fin=R("azure", 1, 2, 3, 4, 4),
        tail=("veil", 3.4, 2.8), fins=["dorsal", "anal"], extra=spine, eyecol=I("azure", 0),
        glints=[(1, 2), (14, 13)],
    ),
    # marsh glass eel, rare: a clear bent ribbon with its spine showing, a dark eye
    "glassy-elver": dict(
        body=preset(EEL, L=16.5, hb=1.45, hl=1.4, bend=1.2),
        back=R("water", 2, 4, 5, 6, 7), belly=R("glass", 0, 1, 2, 3, 3), fin=R("glass", 0, 1, 2, 3, 3),
        tail=("round", 1.6, 1.0), fins=["fringe_b", "fringe_l"], pectoral=None, gill=0.85,
        marks=[("stripe", I("water", 3), -0.2, 0.2, 0.05, 0.85)], shine=(0.55, 0.85, 0.4, 0.8), eye=(0.9, 0.3, "small"),
        glints=[(2, 3)],
    ),
    # forest lake legend: a big old matriarch, lilac grey, long pale veil fins, pearl spots
    "grandmother-hush": dict(
        body=preset(DEEP, L=11.5, hb=4.0, hl=3.6),
        back=R("limewash", 0, 1, 2, 3, 5), belly=R("linen", 0, 2, 3, 4, 4), fin=R("linen", 0, 1, 3, 4, 4),
        tail=("veil", 3.8, 3.2), fins=["dorsal", "anal"], pectoral=(0.62, 3.6),
        marks=[("spots", I("cream", 4), [(0.2, -0.1), (0.35, 0.0), (0.5, 0.0), (0.62, -0.05)])],
        glints=[(1, 1), (14, 14)],
    ),
    # mountain gudgeon: stout grey bottom fish, flat belly, salt and pepper granite speckle
    "granite-gudgeon": dict(
        body=preset(TORPEDO, L=10.5, hb=2.6, hl=2.0, tm=0.6, nose=2.2, ped=0.35),
        back=R("stone", 0, 1, 2, 3, 4), belly=R("limewash", 1, 3, 4, 5, 6), fin=R("stone", 0, 1, 2, 3, 4),
        tail=("fan", 3.0, 2.2), fins=["dorsal", "anal"],
        marks=[("speckle", I("stone", 0), 0.22, 11, -0.6, 1.0), ("speckle", I("cream", 4), 0.12, 5, -0.6, 1.0)],
    ),
    # sea legend: a sailfish, deep blue, a towering flame sail and moon tail, a bill
    "great-hearthfin": dict(
        body=preset(GAR, L=10.0, hb=2.6, hl=2.6, beak=1.6, tm=0.6, ped=0.22, nose=1.7), depth=0.52,
        back=R("azure", 0, 1, 2, 3, 4), belly=R("silver", 0, 2, 4, 5, 5), fin=R("fruit", 0, 1, 2, 3, 4),
        tail=("lunate", 3.0, 3.0), fingrow=1.25, tailramp=R("azure", 0, 1, 2, 3, 4),
        fins=[(1, [(0.08, -0.8), (0.1, 1.6), (0.2, 3.2), (0.36, 4.2), (0.54, 4.2), (0.7, 3.2), (0.8, 1.6), (0.84, -0.8)],
               R("fruit", 0, 1, 2, 3, 4)), ("anal", R("azure", 0, 1, 2, 3, 4))], pecramp=R("azure", 0, 1, 2, 3, 4),
        after=sail_flame, glints=[(14, 13)],
    ),
    # sea ray: seen from above, a broad sandy diamond with spots, eyes on top, a whip tail
    "harbour-ray": dict(
        body=preset(RAY, L=9.5, hb=6.0, tm=0.5), angle=90.0,
        back=R("dirt", 0, 1, 2, 3, 4), belly=R("dirt", 0, 1, 1, 2, 3), tail=None, fins=[], pectoral=None,
        gill=None, eye=None,
        marks=[("spots", I("cream", 3), [(0.4, 0.5), (0.55, -0.4), (0.35, -0.6), (0.62, 0.35)]),
               ("spots", I("dirt", 1), [(0.5, 0.1), (0.3, 0.1), (0.48, -0.75)])],
        after=ray_tail,
    ),
    # river dace: small slim bright fish, gold back, white belly, red orange fins
    "hearthside-dace": dict(
        body=preset(TORPEDO, L=10.5, hb=2.0, hl=2.0),
        back=R("gold", 0, 1, 2, 3, 4), belly=R("cream", 0, 1, 3, 4, 4), fin=R("fruit", 0, 1, 2, 3, 4),
        tail=("fork", 3.2, 2.6), fins=["dorsal", "anal"],
    ),
    # cove legend: a big golden carp, scales, fins and tail flaring red to amber like flame,
    # glints
    "hearthwell-carp": dict(
        body=preset(DEEP, L=11.0, hb=4.1, hl=3.7),
        back=R("gold", 0, 1, 2, 3, 4), belly=R("cream", 0, 2, 3, 4, 4), fin=R("fruit", 0, 1, 2, 3, 4),
        tail=("fan", 3.2, 3.0), fins=["dorsal", "anal"], fingrow=1.7, pectoral=None,
        marks=[("scales", I("amber", 2), 0.15, 0.9)],
        whiskers=[([(-0.2, -0.6), (1.0, -1.6)], I("amber", 1), 1.0)],
        glints=[(1, 1), (14, 14)],
    ),
    # forest lake, rare: an old hump backed trout with a hooked jaw, big dark spots, moss on the hump
    "hermit-trout": dict(
        body=preset(TORPEDO, L=11.0, hb=4.2, hl=2.4, tm=0.62, tmb=0.6, nose=1.6, noseb=1.3), depth=0.6,
        back=R("wool", 0, 2, 3, 4, 5), belly=R("cream", 0, 1, 3, 4, 4), fin=R("wool", 0, 1, 2, 3, 4),
        tail=("fan", 3.0, 2.8), fins=["anal"], pectoral=None,
        marks=[("spots", I("wool", 0), [(0.25, 0.3), (0.45, 0.1), (0.35, -0.3)])],
        extra=kype, after=moss,
    ),
}
