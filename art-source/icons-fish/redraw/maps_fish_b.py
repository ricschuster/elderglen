"""IR4b fish specs (note 115, "Icon drawing rules"): the second 26 fish, alphabetically `herring`
to `velvet-koi`, as specs for `fishkit.draw()`, on the IR4a2 kit. Silhouette first (size in the
cell, body depth, tail), then hue, then markings. The small silver sea fish step down in size
(mackerel, herring, sardine, skiff sprat) and differ in back colour and marks; the legends
(valley king, moonlit mother) get a crown dorsal or a moon and glints. Also the two IR4a
leftovers that replace their IR4a specs: great hearthfin and cold quill."""
import numpy as np

from fishkit import DEEP, EEL, GAR, SQUID, TORPEDO, WHISKERED, I, R, cover, preset, segdist, stamp
from maps_fish import TRIM, dot, line_px

BLOOM = I("bloom", 2)


# ---- extras ----------------------------------------------------------------------------------
def tentacles(f, cv):
    """Lantern squid arms, drawn after the outline: each a two pixel stroke, lit on the back side
    and dark on the belly side; the two long outer arms end in lantern lights."""
    arms = [[(0.8, 0.2), (-1.0, 0.2), (-2.6, 0.6)],
            [(0.8, 1.6), (-0.8, 2.6), (-2.0, 3.6)],
            [(0.8, -1.4), (-0.8, -2.4), (-2.0, -3.4)]]
    for pts in arms:
        line_px(f, cv, [(s, v - 0.45) for s, v in pts], I("cloth", 1), 1.0)
        line_px(f, cv, [(s, v + 0.45) for s, v in pts], I("cloth", 3), 1.0)
    for sgn in (1, -1):
        pts = [(0.8, sgn * 0.9), (-2.4, sgn * 1.4), (-4.4, sgn * 1.6), (-5.4, sgn * 1.0)]
        line_px(f, cv, pts, I("cloth", 1) if sgn < 0 else I("cloth", 2), 1.0)
        x, y = f.xy(-5.6, sgn * 0.8)
        x, y = int(round(x)), int(round(y))
        cv.idx[y - 1:y + 1, x - 1:x + 1] = I("bloom", 1)
        cv.idx[y - 1, x - 1] = I("cream", 4)


def moss_back(f, cv):
    """Old mossback: moss over the whole back band, lumps of it on the ridge."""
    t = f.Sp / f.L
    vn = f.vn(f.Sp, f.Vp)
    rng = np.random.default_rng(3)
    m = cv.body & (vn > 0.25) & (t > 0.05) & (t < 0.78) & (cv.z == cv.bz)
    cv.idx[m] = I("lawn", 3)
    cv.idx[m & (rng.random(m.shape) < 0.35)] = I("lawn", 5)
    cv.idx[m & (vn > 0.75)] = I("lawn", 2)


def king_crown(f, cv):
    """Valley king: a wide gold crown of three points with a red gem, standing on the back."""
    x, y = f.xy(0.48 * f.L, f.hb(0.48) + 0.4)
    x, y = int(round(x)) - 3, int(round(y)) - 5
    stamp(cv, x, y, ["o..o..o", "So.S.oS", "SLoSoLS", "LMLRLML", "ooooooo"],
          {"o": I("gold", 0), "S": I("gold", 4), "L": I("gold", 3), "M": I("gold", 2), "R": I("cloth", 3)})


def crescent(f, cv):
    """Moonlit mother: a pale crescent moon on the flank, horns toward the tail."""
    cs, cv_ = 0.5 * f.L, 0.3 * f.hb(0.5)
    d1 = np.hypot(f.Sp - cs, f.Vp - cv_)
    d2 = np.hypot(f.Sp - cs + 1.4, f.Vp - cv_ - 0.7)
    m = cv.body & (d1 < 2.8) & (d2 > 2.2)
    cv.idx[m] = I("cream", 4)
    cv.idx[m & (f.Sp < cs - 1.2)] = I("cream", 3)


def pearls(f, cv):
    """Pearlback: a row of pearl beads along the ridge of the back, each lit on the top left."""
    for t in (0.22, 0.38, 0.54):
        x, y = f.xy(t * f.L, f.hb(t) + 0.3)
        x, y = int(round(x)), int(round(y))
        cv.idx[y:y + 2, x:x + 2] = I("linen", 4)
        cv.idx[y, x] = I("cream", 4)
        cv.idx[y + 1, x + 1] = I("limewash", 4)


def boot(f, cv):
    """Sunk boot loach: an old boot behind the fish, the loach nosing out of it."""
    x, y = f.xy(0.0, 0.0)
    x, y = int(round(x)) - 3, int(round(y)) - 1
    stamp(cv, x, y, ["ooooo..", "oLLMo..", "oLMMo..", "oLMMo..", "oLMMooo", "oLLMMMo", "ooooooo"],
          {"o": I("bark", 1), "L": I("bark", 4), "M": I("bark", 3)})


def lamp(f, cv):
    """Marshlight: a soft lamp glow in the flank."""
    x, y = f.xy(0.45 * f.L, 0.0)
    x, y = int(round(x)), int(round(y))
    cv.idx[y - 1:y + 1, x - 1:x + 1] = I("bloom", 2)
    cv.idx[y - 1, x] = I("cream", 4)
    cv.idx[y, x - 1] = I("bloom", 1)


def thread(f, cv):
    """Silverthread: one bright thread along the flank, from the gill to the tail."""
    line_px(f, cv, [(0.1 * f.L, -0.1), (0.72 * f.L, 0.1)], I("cream", 4), 0.9)


def sail_rays(f, cv):
    """Great hearthfin's sail: red at the root, amber then gold to the tips, dark red rays."""
    hb = f.hb(np.clip(f.Sp / f.L, 0, 1))
    up = f.Vp - hb
    sail = (cv.idx > 0) & ~cv.body & (f.Vp > 0) & (f.Sp > 0.05 * f.L) & (f.Sp < 0.9 * f.L) & (up > 0.4)
    edge = sail & (cv.idx == I("fruit", 0))
    inner = sail & ~edge
    cv.idx[inner] = I("fruit", 3)
    cv.idx[inner & (up > 2.2)] = I("amber", 3)
    cv.idx[inner & (up > 3.8)] = I("gold", 4)
    rays = inner & (np.round(f.Sp * 0.75) % 2 == 0) & (up < 3.8)
    cv.idx[rays] = np.where(up[rays] > 2.2, I("amber", 2), I("fruit", 2))
    cv.idx[edge] = I("fruit", 1)
    cv.idx[edge & (up > 2.2)] = I("amber", 1)


def quill_spines(f, cv):
    """Cold quill: a dorsal of three separate quill spines leaning back, gaps between them."""
    for t in (0.24, 0.44, 0.64):
        b = f.hb(t) - 0.3
        line_px(f, cv, [(t * f.L, b), (t * f.L - 0.9, b + 3.6)], I("azure", 1), 1.0)
        x, y = f.xy(t * f.L - 0.9, b + 3.4)
        cv.idx[int(round(y)), int(round(x))] = I("silver", 5)


def eye_ring(f, cv):
    """Hush: a soft dark ring round the eye, a pale glint at its top left (IR4b2)."""
    x, y = f.xy(0.84 * f.L, 0.3 * f.hb(0.84))
    x, y = int(x), int(y)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if (dx or dy) and cv.idx[y + dy, x + dx]:
                cv.idx[y + dy, x + dx] = I("limewash", 1)
    cv.idx[y - 1, x - 1] = I("linen", 4)


# ---- the fish --------------------------------------------------------------------------------
SILVER = R("silver", 0, 2, 4, 5, 5)
SILVERFIN = R("silver", 0, 2, 3, 4, 5)

FISH_B = {
    # mountain minnow (IR4a leftover): slim icy blue body under four separate quill spines
    "cold-quill": dict(
        body=preset(TORPEDO, L=11.0, hb=1.8, hl=1.8),
        back=R("azure", 0, 1, 2, 3, 4), belly=R("water", 1, 4, 5, 6, 7), fin=R("azure", 0, 1, 2, 3, 4),
        tail=("fork", 3.2, 2.4), fins=["anal"], pectoral=None, after=quill_spines, angle=28.0,
    ),
    # sea legend (IR4a leftover): a blue sailfish, the flame sail as tall as the body
    "great-hearthfin": dict(
        body=preset(GAR, L=10.0, hb=2.6, hl=2.6, beak=1.8, tm=0.6, ped=0.22, nose=1.7), depth=0.55,
        back=R("azure", 0, 1, 2, 3, 4), belly=R("silver", 0, 2, 4, 5, 5), fin=R("azure", 0, 1, 2, 3, 4),
        tail=("lunate", 3.0, 2.6), fingrow=1.0, pectoral=None,
        fins=[(1, [(0.06, -0.8), (0.08, 2.4), (0.16, 4.6), (0.3, 5.8), (0.48, 6.0), (0.64, 5.2), (0.76, 3.2),
                   (0.84, 0.6), (0.86, -0.8)], R("fruit", 0, 1, 2, 3, 4)), "anal"],
        after=sail_rays, glints=[(14, 14)], angle=15.0,
    ),
    # sea, all year at night: a mid size silver fish, plain blue back, deep fork tail
    "herring": dict(
        body=preset(TORPEDO, L=11.0, hb=2.5, hl=2.6), size=14,
        back=R("azure", 0, 1, 3, 4, 4), belly=SILVER, fin=SILVERFIN,
        tail=("fork", 3.8, 2.8), fins=["dorsal", "anal"], pectoral=None,
        marks=[("spots", I("azure", 0), [(0.68, 0.2)])],
    ),
    # cove, rare: the quiet small cousin of grandmother hush, dusk slate, a pale mauve belly band
    # and a soft dark ring round the eye (IR4b2)
    "hush": dict(
        body=preset(TORPEDO, L=11.0, hb=2.4, hl=2.3), size=13,
        back=R("shoal", 0, 1, 2, 3, 4), belly=R("linen", 0, 1, 2, 3, 4), fin=R("limewash", 0, 1, 2, 3, 4),
        tail=("fork", 3.2, 2.4), fins=["dorsal_low", "anal"], pectoral=None,
        marks=[("stripe", I("linen", 3), -0.8, -0.15, 0.1, 0.75)], eye=(0.84, 0.3, "small"), after=eye_ring,
    ),
    # sea: a long bent kelp green ribbon under a gold frill, gold bands
    "kelp-ribbon": dict(
        body=preset(EEL, L=16.5, hb=1.5, hl=1.4, bend=1.2, waves=1.0), size=16,
        back=R("crop", 0, 1, 2, 3, 4), belly=R("meadow", 1, 3, 4, 5, 6), fin=R("amber", 0, 1, 2, 3, 4),
        tail=("round", 1.6, 1.0), fins=["fringe_b", "fringe_l"], pectoral=None, gill=None,
        marks=[("bars", I("amber", 3), 2.6, 0.9, -0.6, 0.06, 0.85)], eye=(0.9, 0.3, "small"),
    ),
    # sea, autumn and winter nights: a red squid, pointed mantle with fins at the top right, a
    # big eye, arms trailing to the bottom left, the two long arms tipped with lantern lights
    "lantern-squid": dict(
        body=preset(SQUID, L=9.0, hb=3.0, hl=3.0, tm=0.28, ped=0.65, nose=0.8),
        back=R("cloth", 0, 1, 3, 4, 5), belly=R("cloth", 0, 1, 2, 3, 4), fin=R("cloth", 0, 1, 2, 3, 4),
        tail=None, pectoral=None, gill=None, fingrow=1.0,
        fins=[(1, [(0.66, -0.8), (0.76, 1.3), (0.98, 0.2), (1.0, -0.6)], R("cloth", 0, 1, 2, 3, 4)),
              (-1, [(0.66, -0.8), (0.76, 1.3), (0.98, 0.2), (1.0, -0.6)], R("cloth", 0, 1, 2, 3, 4))],
        after=tentacles, eye=(0.2, 0.1, "big"),
        marks=[("spots", I("bloom", 2), [(0.45, 0.35), (0.62, 0.3), (0.38, -0.4)])],
    ),
    # sea, summer and autumn: the biggest of the small sea fish, green blue back with black tiger bars,
    # a sharp moon tail
    "mackerel": dict(
        body=preset(TORPEDO, L=12.0, hb=2.5, hl=2.4, ped=0.2),
        back=R("needle", 0, 1, 3, 4, 6), belly=SILVER, fin=R("needle", 0, 1, 2, 3, 4),
        tail=("lunate", 3.4, 2.8), fins=[(1, [(0.36, -0.8), (0.4, 1.2), (0.5, -0.8)], R("needle", 0, 1, 2, 3, 4)),
                                         "anal"], pectoral=None,
        marks=[("bars", I("needle", 0), 1.9, 0.9, 0.0, 0.05, 0.72)],
    ),
    # marsh lake, daytime: a pale drifting fish, pale marsh green, clear fins, a lamp in its flank
    "marshlight": dict(
        body=preset(DEEP, L=10.5, hb=3.0, hl=2.8), size=13,
        back=R("meadow", 2, 3, 5, 6, 7), belly=R("cream", 1, 2, 3, 4, 4), fin=R("glass", 0, 1, 2, 3, 3),
        tail=("fan", 2.8, 2.4), fins=["dorsal", "anal"], extra=lamp,
    ),
    # river, summer: a sturdy chub, grey green back, brass flank, scale lattice, orange fins
    "millrun": dict(
        body=preset(TORPEDO, L=11.0, hb=2.9, hl=2.6, nose=2.2),
        back=R("sage", 0, 1, 2, 3, 4), belly=R("gold", 0, 1, 2, 3, 4), fin=R("amber", 0, 1, 2, 3, 4),
        tail=("fork", 3.2, 2.6), fins=["dorsal", "anal"],
        marks=[("scales", I("sage", 1), -0.3, 0.9)],
    ),
    # mountain lake legend: a big night blue fish, silver belly, a pale crescent moon on the
    # flank, long fins, cool glints
    "moonlit-mother": dict(
        body=preset(DEEP, L=11.5, hb=4.0, hl=3.6),
        back=R("azure", 0, 1, 1, 2, 4), belly=R("silver", 0, 2, 4, 5, 5), fin=R("azure", 0, 2, 3, 4, 4),
        tail=("fork", 3.8, 3.0), fins=["dorsal", "anal"], fingrow=1.9, extra=crescent,
        glints=[(1, 1), (14, 14), (2, 13)], glintcol=("azure", 4),
    ),
    # forest lake, night: a round silver-white moonfish, big eye, short fork tail, a mirror patch on
    # the flank holding a pale reflected crescent moon (IR4b2, drawn by hand)
    "moonmirror": dict(
        rows=[
            "................",
            ".......oooo.....",
            "...ffoosssloo...",
            "..fFsssssllllo..",
            "..fFsssslllgEo..",
            "...osMMMMllEEmo.",
            "...osMwwMlllmmo.",
            "...oMwwwcMlmmdo.",
            "...oMwwccMmmddo.",
            "....oMccMmmddo..",
            "....olMMmmdddof.",
            ".ff..oommdddoFf.",
            ".fFFFf.oooo..ff.",
            "..fFFf..........",
            "..fFf...........",
            "...ff...........",
        ],
        cols={"o": ("silver", 1), "s": ("limewash", 6), "l": ("silver", 5), "m": ("silver", 4), "d": ("silver", 3),
              "F": ("silver", 3), "f": ("silver", 1), "M": ("shoal", 1), "w": ("cream", 4), "c": ("cream", 3),
              "E": ("trim", 0), "g": ("cream", 4)},
    ),
    # sea, spring dawn: a grey fish with a blunt broad head, dark lines along the flank
    "mullet": dict(
        body=preset(WHISKERED, L=11.5, hb=2.6, hl=2.4, nose=3.0),
        back=R("stone", 0, 1, 2, 3, 4), belly=R("limewash", 1, 3, 5, 6, 6), fin=R("stone", 0, 1, 2, 3, 4),
        tail=("fork", 3.4, 2.6), fins=["dorsal_low", "anal"], pectoral=None,
        marks=[("stripe", I("stone", 1), 0.55, 0.75, 0.05, 0.78), ("stripe", I("stone", 1), 0.05, 0.25, 0.05, 0.78),
               ("stripe", I("stone", 2), -0.45, -0.3, 0.05, 0.7)],
    ),
    # forest lake, autumn dusk: a bent loach, red cap colour with white spots like a toadstool
    "mushroom-loach": dict(
        body=preset(EEL, L=12.5, hb=2.3, hl=2.1, bend=0.5, tm=0.62, ped=0.4, nose=2.2), depth=0.44,
        back=R("cloth", 0, 1, 2, 3, 4), belly=R("linen", 1, 2, 3, 4, 4), fin=R("cloth", 0, 1, 2, 3, 4),
        tail=("round", 2.6, 2.2), fins=["dorsal_low", "anal"], pectoral=None, gill=0.8,
        marks=[("spots", I("cream", 4), [(0.18, 0.4), (0.34, 0.6), (0.5, 0.3), (0.64, 0.6), (0.28, 0.0)])],
        whiskers=[([(0.0, -0.3), (0.8, -1.0)], I("cloth", 1), 0.9)], eye=(0.88, 0.35, "small"),
    ),
    # river, rare: a big heavy dark fish, its back grown over with moss, lumps on the ridge
    "old-mossback": dict(
        body=preset(DEEP, L=12.0, hb=3.8, hl=2.8, tm=0.55, nose=2.0),
        back=R("bark", 0, 1, 2, 3, 4), belly=R("dirt", 0, 1, 2, 3, 4), fin=R("bark", 0, 1, 2, 3, 4),
        tail=("round", 3.2, 2.6), fingrow=1.0,
        fins=[(1, [(0.18, -0.8), (0.22, 1.3), (0.3, 0.7), (0.38, 1.6), (0.46, 0.7), (0.54, 1.4), (0.62, 0.5),
                   (0.66, -0.8)], R("lawn", 0, 1, 3, 4, 5)), "anal"],
        extra=moss_back,
    ),
    # cove, daytime: a slim mauve fish, blush belly, a row of white pearls along its back
    "pearlback": dict(
        body=preset(TORPEDO, L=11.0, hb=2.6, hl=2.4), size=14,
        back=R("linen", 0, 1, 1, 2, 4), belly=R("cloth", 0, 3, 4, 5, 5), fin=R("linen", 0, 1, 2, 3, 4),
        tail=("fork", 3.2, 2.6), fins=["anal"], after=pearls,
    ),
    # forest lake, spring: a deep perch, olive gold with dark bars, a spiny dorsal, red fins
    "perch": dict(
        body=preset(TORPEDO, L=11.0, hb=3.2, hl=2.6),
        back=R("meadow", 0, 1, 3, 4, 6), belly=R("cream", 0, 2, 3, 4, 4), fin=R("fruit", 0, 1, 2, 3, 4),
        tail=("fork", 3.2, 2.6), fingrow=1.0,
        fins=[(1, [(0.24, -0.8), (0.26, 2.8), (0.36, 1.0), (0.44, 3.0), (0.53, 1.0), (0.6, 2.2), (0.66, 0.8),
                   (0.68, -0.8)], R("meadow", 0, 1, 3, 4, 5)), "anal"],
        marks=[("bars", I("meadow", 0), 2.2, 0.9, -0.4, 0.1, 0.7)],
    ),
    # marsh lake, night: a small catfish, ochre with dark reed stripes and long whiskers
    "reed-cat": dict(
        body=preset(WHISKERED, L=12.0, hb=2.4, hl=2.2, tmb=0.45, noseb=3.5),
        back=R("wall", 0, 1, 2, 3, 4), belly=R("cream", 1, 2, 3, 4, 4), fin=R("wall", 0, 1, 2, 3, 4),
        tail=("round", 2.8, 2.2), fins=["dorsal_low", "anal"],
        marks=[("stripe", I("wall", 1), 0.45, 0.7, 0.05, 0.75), ("stripe", I("wall", 1), -0.05, 0.15, 0.05, 0.7)],
        whiskers=[([(-0.4, -0.7), (0.8, -1.8), (1.2, -3.0)], I("wall", 0), 1.0),
                  ([(-0.4, 0.6), (1.0, 1.6), (2.0, 1.8)], I("wall", 0), 1.0)],
    ),
    # river, all year: a small quick fish, bright reed green back, dark reed bars on the back
    "reedling": dict(
        body=preset(TORPEDO, L=10.5, hb=2.2, hl=2.0), size=12,
        back=R("grass", 0, 1, 2, 3, 5), belly=R("cream", 0, 2, 3, 4, 4), fin=R("grass", 0, 1, 2, 3, 4),
        tail=("fork", 3.0, 2.4), fins=["dorsal", "anal"], pectoral=None,
        marks=[("bars", I("grass", 1), 1.6, 0.6, 0.35, 0.08, 0.66)],
    ),
    # river, autumn run: a big fish, blue grey back with dark spots, a rose red flank, square tail
    "salmon": dict(
        body=preset(TORPEDO, L=12.5, hb=2.8, hl=2.7),
        back=R("silver", 0, 1, 2, 3, 5), belly=R("cloth", 0, 2, 3, 4, 5), fin=R("silver", 0, 1, 2, 3, 4),
        tail=("fan", 3.4, 2.6), fins=["dorsal", "anal"],
        marks=[("spots", I("silver", 0), [(0.2, 0.5), (0.35, 0.7), (0.5, 0.5), (0.62, 0.8), (0.28, 0.2)])],
    ),
    # sea, all year: small, teal back, light silver flank, bright belly, a row of dark spots (IR4b2)
    "sardine": dict(
        body=preset(TORPEDO, L=10.5, hb=2.2, hl=2.2), size=13,
        back=[I("crop", 0), I("crop", 1), I("crop", 2), I("sage", 3), I("silver", 5)],
        belly=R("silver", 1, 3, 4, 5, 5), fin=SILVERFIN, bands=(0.55, 0.25, -0.3, -0.8),
        tail=("fork", 3.2, 2.6), fins=["dorsal", "anal"], pectoral=None,
        marks=[("spots", I("crop", 0), [(0.2, 0.15), (0.35, 0.2), (0.5, 0.2), (0.64, 0.15)])],
    ),
    # cove, rain: a pale ghost with a shell's ridges over its back and clear fins
    "shell-ghost": dict(
        body=preset(DEEP, L=10.5, hb=3.6, hl=2.9, tm=0.5),
        back=R("skin", 1, 2, 3, 4, 5), belly=R("limewash", 2, 4, 5, 6, 6), fin=R("glass", 0, 1, 2, 3, 3),
        tail=("fan", 3.0, 2.6), fins=["dorsal_low", "anal"], eyecol=I("limewash", 1),
        marks=[("bars", I("skin", 2), 1.5, 0.6, 0.05, 0.08, 0.72)], glints=[(14, 13)], glintcol=("limewash", 6),
    ),
    # river, rare: a long slim all silver fish with a bright thread along its flank
    "silverthread": dict(
        body=preset(TORPEDO, L=12.5, hb=1.9, hl=1.9), depth=0.38,
        back=R("silver", 0, 2, 3, 4, 5), belly=R("limewash", 1, 4, 5, 6, 6), fin=R("silver", 0, 2, 3, 4, 5),
        tail=("fork", 3.8, 2.6), fins=["dorsal", "anal"], pectoral=None, after=thread,
        glints=[(2, 13)], glintcol=("silver", 5),
    ),
    # sea, all year: the tiniest, a chubby sprat with a gold back
    "skiff-sprat": dict(
        body=preset(TORPEDO, L=10.0, hb=2.6, hl=2.6), size=10,
        back=R("gold", 0, 1, 2, 3, 4), belly=SILVER, fin=SILVERFIN,
        tail=("fork", 3.0, 2.4), fins=["dorsal"], pectoral=None,
    ),
    # cove: a full olive gar, a long toothy beak of two jaws (upper and lower line), dark spots, a
    # round tail (IR4b2, drawn by hand)
    "still-water-gar": dict(
        rows=[
            "..............oo",
            ".............oUo",
            "............oUXo",
            "...........oUXto",
            "..........oUXWo.",
            ".........oUXto..",
            "......ooMLXbo...",
            ".....oMLELbbco..",
            "....oMsLLLbbco..",
            "..FoMLLsLbbco...",
            ".FoMsLLbbcoF....",
            "..oMLLbbcoFF....",
            ".TToLbco........",
            "oTTTooo.........",
            "oTTTo...........",
            ".ooo............",
        ],
        cols={"o": ("post", 0), "M": ("post", 3), "L": ("post", 4), "b": ("cream", 3), "c": ("cream", 2),
              "s": ("post", 1), "U": ("post", 4), "X": ("post", 0), "W": ("post", 3), "t": ("cream", 4),
              "E": ("trim", 0), "F": ("post", 3), "T": ("post", 3)},
    ),
    # marsh lake: an old brown boot lying on its side, a little grey green loach nosing out of its top
    # (IR4b2, drawn by hand)
    "sunk-boot-loach": dict(
        rows=[
            "...........aaa..",
            "..........adEda.",
            ".........adccdaw",
            "........adbcbnaw",
            "........OabcbO.w",
            ".......OSXaXXLO.",
            ".......OLXXXLDO.",
            "......OSLLLMMDO.",
            "......OLWMMMDDO.",
            ".....OLWMMMMDO..",
            ".OOOOLWMMMMDDO..",
            "OSLLLLMMMMMDDO..",
            "OLMMMMMMMMDDDO..",
            "OqqqqqqqqqqqqO..",
            ".kkkkkk..kkkkk..",
            "................",
        ],
        cols={"O": ("timber", 0), "D": ("timber", 1), "M": ("timber", 2), "L": ("timber", 3), "S": ("timber", 4),
              "k": ("bark", 0), "q": ("bark", 1), "W": ("cream", 4), "X": ("trim", 0),
              "a": ("sage", 0), "b": ("sage", 2), "c": ("sage", 3), "d": ("sage", 4), "e": ("cream", 4),
              "E": ("trim", 0), "n": ("sage", 1), "w": ("sage", 1)},
    ),
    # river, winter nights: a thick candle-tan eel in an S, a round head with eye and mouth, a fin
    # ribbon along back and belly meeting at a pointed tail, a waxy shine (IR4b2, drawn by hand)
    "tallow-eel": dict(
        rows=[
            "...........oooo.",
            "......ffoollsEmo",
            ".....folllmmmnno",
            ".....follmmbbbpo",
            "....folmmbooooo.",
            "....fombof......",
            "....folmbof.....",
            "....folmbbof....",
            ".....folmbof....",
            ".....folmbof....",
            "....folmbbof....",
            "...folmbbof.....",
            "..folmbof.......",
            ".folmbof........",
            "fowmoff.........",
            "foff............",
        ],
        cols={"o": ("thatch", 1), "f": ("thatch", 3), "p": ("thatch", 4), "b": ("thatch", 5), "m": ("thatch", 6),
              "l": ("thatch", 7), "s": ("cream", 4), "w": ("cream", 4), "E": ("trim", 0), "n": ("thatch", 2)},
    ),
    # river legend: the king, a big green fish, pale belly, a gold crown dorsal of three points
    "valley-king": dict(
        body=preset(DEEP, L=11.5, hb=3.8, hl=3.4),
        back=R("lawn", 0, 1, 2, 3, 5), belly=R("cream", 0, 2, 3, 4, 4), fin=R("gold", 0, 1, 2, 3, 4),
        tail=("fork", 3.6, 3.0),
        fins=["dorsal_low", "anal"], fingrow=1.0,
        marks=[("scales", I("lawn", 1), 0.2, 0.9)], glints=[(14, 14), (1, 13)], after=king_crown,
    ),
    # cove, rare: a velvet red koi with black patches, long flowing fins and barbels
    "velvet-koi": dict(
        body=preset(DEEP, L=11.0, hb=3.3, hl=3.0),
        back=R("cloth", 0, 1, 2, 3, 4), belly=R("cloth", 0, 1, 3, 4, 5), fin=R("cloth", 0, 1, 3, 4, 5),
        tail=("veil", 3.6, 3.0), fins=["dorsal", "anal"], fingrow=1.7,
        marks=[("spots", TRIM, [(0.3, 0.5), (0.32, 0.3), (0.5, 0.6), (0.52, 0.4), (0.2, -0.2), (0.7, 0.1)])],
        whiskers=[([(-0.2, -0.6), (0.9, -1.6)], I("cloth", 1), 1.0)],
    ),
}
