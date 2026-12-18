"""coop-review: the F1a base coop beside the approved cottage (note 137), for review only.

Writes build/review/f1a-coop-3x.png and f1a-coop-winter-3x.png: a grass strip, the cottage on
the left, the coop to its right at true relative scale, a human and a Brimmer (halfling) by the
coop door, a cow and a hen at game size, every standing sprite on the game ground shadow
(placed-machines/redraw/review_shadow.py). Composed at 1x, scaled 3x nearest. The animals are
painted from their code grids in src/scenes/art-animals.ts (parsed, review use only).
Run from art-source/: python3 objects/coop-review.py [prefix]  (prefix default f1a)
With --tiers (note 137 F2): the cottage, the base coop and the big coop side by side, the people
by the big coop's door; writes build/review/{prefix}-coop-big-3x.png and -winter-3x.png.
With --tiers3 (note 137 F2d): the cottage and all three coops (base, big, deluxe), the people by
the deluxe coop's door; writes build/review/{prefix}-coop-deluxe-3x.png and -winter-3x.png.
With --barn (note 137 F2ba): the cottage, the base coop and the base barn, the people by the
barn's doors, the cow in front of them; writes build/review/{prefix}-barn-3x.png and -winter-3x.png.
With --open (F2ch, with --tiers3 or alone): the coops' open hen hatch pictures, names carry -open.
From F2bg on it also writes the open gate pictures, {prefix}-barn-open-3x.png and
-open-winter-3x.png, with the human by the people door and the cow by the gate.
With --barn-tiers (note 137 F2Ba): the cottage, the base barn and the big barn side by side, the
people by the big barn's doors; writes build/review/{prefix}-barn-big-3x.png and -winter-3x.png,
with --open the open gate pictures, {prefix}-barn-big-open-3x.png and -open-winter-3x.png.
With --barn-deluxe (note 137 F2Da): the same with the big barn and the deluxe barn, the people by
the deluxe barn's doors; writes build/review/{prefix}-barn-deluxe-3x.png and -winter-3x.png, with
--open {prefix}-barn-deluxe-open-3x.png and -open-winter-3x.png.
With --silo (note 137 F3sa): the cottage, the base barn and the silo side by side, a human and a
Brimmer by the silo, a hen in front; writes build/review/{prefix}-silo-3x.png and -winter-3x.png.
With --stable (note 137 F3ta): the cottage, the base barn, the silo and the stable side by side, a
human and a Brimmer by the stable and a flat horse size stand-in (34 by 34, review only) on the
stable's horse tile; writes build/review/{prefix}-stable-3x.png and -winter-3x.png.
With --greenhouse (note 137 F4a): the cottage, the repaired greenhouse and the ruin side by side
(greenhouse-v2*.png), a human and a Brimmer either side of the repaired house's door; writes
build/review/{prefix}-greenhouse-3x.png and -winter-3x.png.
With --cabin (note 137 F5a): the cottage, the base barn and the log cabin at tier 0, 1 and 2 side by
side, a human and a Brimmer by the tier 0 cabin; writes build/review/{prefix}-cabin-3x.png and
-winter-3x.png.
With --cabin-stone (note 137 F5c): the approved log cabin at tier 0, the silo, the base barn and the
stone cabin at tier 0, 1 and 2, the people by the tier 0 stone cabin; writes
build/review/{prefix}-cabin-stone-3x.png and -winter-3x.png.
With --cabin-plank (note 137 F5g): the approved log and stone cabins at tier 0, the base barn and
the plank cabin at tier 0, 1 and 2, the people by the tier 0 plank cabin; writes
build/review/{prefix}-cabin-plank-3x.png and -winter-3x.png.
With --site (note 137 F5l): the building sites (site-*.png), each beside its finished base building,
in two rows wholly on the ground colour, a human and a Brimmer in each row; writes
build/review/{prefix}-site-3x.png and -winter-3x.png.
"""
import os
import re
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.dirname(HERE)
ROOT = os.path.dirname(A)
sys.path.insert(0, os.path.join(A, "tools"))
sys.path.insert(0, os.path.join(A, "placed-machines", "redraw"))
import px  # noqa: E402
import review_shadow as rs  # noqa: E402

OUT = os.path.join(A, "build", "review")
K = 3


def pic(name, variant):
    idx = px.read_indexed(os.path.join(HERE, name))
    return Image.fromarray(px.to_rgba(idx, px.variant_palette(variant)), "RGBA")


def figure(people):
    out = Image.new("RGBA", (16, 36))
    for name in ["hair-short-back", "body", "eyes", "trousers", "shirt", "boots", "hair-short-front"]:
        im = Image.open(os.path.join(ROOT, "art", "people", people,
                                     f"people-{people}-{name}.png")).convert("RGBA")
        out.alpha_composite(im.crop((0, 0, 16, 36)))
    return out


def animal(key):
    """Paint a GRIDS entry of art-animals.ts as paintGrid does (lit and shade edges, outline)."""
    src = open(os.path.join(ROOT, "src", "scenes", "art-animals.ts")).read()
    block = src[src.index(f'"{key}": {{'):]
    block = block[:block.index("\n  },")]
    pal = dict(re.findall(r'(\w):\s*"(#[0-9a-f]{6})"', block.split("rows:")[0].split("ramp:")[0]))
    ramp = {}
    if "ramp:" in block:
        for ch, lit, shade in re.findall(r'(\w):\s*\["(#[0-9a-f]{6})",\s*"(#[0-9a-f]{6})"\]', block):
            ramp[ch] = (lit, shade)
    rows = re.findall(r'"([^"]+)",', block.split("rows:")[1])
    h, w = len(rows), max(len(r) for r in rows)
    at = lambda x, y: rows[y][x] if 0 <= y < h and 0 <= x < len(rows[y]) else "."
    im = Image.new("RGBA", (w + 2, h + 2))
    hexc = lambda s: tuple(int(s[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
    for y in range(-1, h + 1):
        for x in range(-1, w + 1):
            ch = at(x, y)
            if ch == ".":
                if any(at(x + dx, y + dy) != "." for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    im.putpixel((x + 1, y + 1), hexc("#2a1d17"))
                continue
            col = pal.get(ch)
            if ch in ramp:
                if at(x, y - 1) == "." or at(x - 1, y) == ".":
                    col = ramp[ch][0]
                elif at(x, y + 1) == "." or at(x + 1, y) == ".":
                    col = ramp[ch][1]
            if col:
                im.putpixel((x + 1, y + 1), hexc(col))
    return im


def barn_scene(winter, stem="barn"):
    v = "home-winter" if winter else "home"
    sfx = "-winter" if winter else ""
    cot, coop, barn = (pic(f"{n}{sfx}.png", v) for n in ("cottage", "coop", stem))
    G = 160
    Wd, Hd = 6 + cot.width + 14 + coop.width + 22 + barn.width + 40, G + 14
    out = Image.new("RGBA", (Wd, Hd), (200, 214, 220, 255) if winter else (150, 196, 214, 255))
    grass = (226, 232, 236, 255) if winter else (96, 148, 62, 255)
    out.paste(Image.new("RGBA", (Wd, Hd - (G - 60)), grass), (0, G - 60))
    out.alpha_composite(cot, (6, G - cot.height + 1))
    kx = 6 + cot.width + 14
    out.alpha_composite(coop, (kx, G - coop.height + 1))
    bx = kx + coop.width + 22
    out.alpha_composite(barn, (bx, G - barn.height + 1))
    human, brim = figure("human-m"), figure("halfling-m")
    hen, cow = animal("animal-chicken"), animal("animal-cow")
    stand = [(hen, kx + 70, G + 6, "ani"), (brim, bx + 84, G + 3, "fig"),
             (human, bx - 9, G + 6, "fig"), (cow, bx + 46, G + 9, "ani")]
    for im, x, b, kind in stand:
        size = rs.figure_size() if kind == "fig" else rs.figure_size(im.width * 0.7)
        rs.under(out, x + im.width / 2, b, size, "grass", 1)
        out.alpha_composite(im, (x, b - im.height + 1))
    return out.resize((Wd * K, Hd * K), Image.NEAREST)


def barn_tiers(winter, opened, stems=("barn", "barn-big")):
    v = "home-winter" if winter else "home"
    sfx = ("-open" if opened else "") + ("-winter" if winter else "")
    cot = pic(f"cottage{'-winter' if winter else ''}.png", v)
    barn, big = (pic(f"{n}{sfx}.png", v) for n in stems)
    G = 160
    Wd, Hd = 6 + cot.width + 14 + barn.width + 22 + big.width + 30, G + 14
    out = Image.new("RGBA", (Wd, Hd), (200, 214, 220, 255) if winter else (150, 196, 214, 255))
    grass = (226, 232, 236, 255) if winter else (96, 148, 62, 255)
    out.paste(Image.new("RGBA", (Wd, Hd - (G - 60)), grass), (0, G - 60))
    out.alpha_composite(cot, (6, G - cot.height + 1))
    ax = 6 + cot.width + 14
    out.alpha_composite(barn, (ax, G - barn.height + 1))
    bx = ax + barn.width + 22
    out.alpha_composite(big, (bx, G - big.height + 1))
    human, brim = figure("human-m"), figure("halfling-m")
    cow = animal("animal-cow")
    stand = [(human, bx + 16, G + 6, "fig"), (brim, bx + 84, G + 3, "fig"),
             (cow, bx + 46, G + 9, "ani")]
    for im, x, b, kind in stand:
        size = rs.figure_size() if kind == "fig" else rs.figure_size(im.width * 0.7)
        rs.under(out, x + im.width / 2, b, size, "grass", 1)
        out.alpha_composite(im, (x, b - im.height + 1))
    return out.resize((Wd * K, Hd * K), Image.NEAREST)


def silo_scene(winter):
    v = "home-winter" if winter else "home"
    sfx = "-winter" if winter else ""
    cot, barn, silo = (pic(f"{n}{sfx}.png", v) for n in ("cottage", "barn", "silo"))
    G = 160
    Wd, Hd = 6 + cot.width + 14 + barn.width + 20 + silo.width + 30, G + 14
    out = Image.new("RGBA", (Wd, Hd), (200, 214, 220, 255) if winter else (150, 196, 214, 255))
    grass = (226, 232, 236, 255) if winter else (96, 148, 62, 255)
    out.paste(Image.new("RGBA", (Wd, Hd - (G - 60)), grass), (0, G - 60))
    out.alpha_composite(cot, (6, G - cot.height + 1))
    bx = 6 + cot.width + 14
    out.alpha_composite(barn, (bx, G - barn.height + 1))
    sx = bx + barn.width + 20
    out.alpha_composite(silo, (sx, G - silo.height + 1))
    human, brim = figure("human-m"), figure("halfling-m")
    hen = animal("animal-chicken")
    stand = [(human, sx - 14, G + 6, "fig"), (brim, sx + 50, G + 4, "fig"),
             (hen, sx + 18, G + 7, "ani")]
    for im, x, b, kind in stand:
        size = rs.figure_size() if kind == "fig" else rs.figure_size(im.width * 0.7)
        rs.under(out, x + im.width / 2, b, size, "grass", 1)
        out.alpha_composite(im, (x, b - im.height + 1))
    return out.resize((Wd * K, Hd * K), Image.NEAREST)


def horse_standin():
    """A flat horse size silhouette (34 long, 34 tall incl. the head), head to the left."""
    from PIL import ImageDraw
    im = Image.new("RGBA", (34, 34))
    d = ImageDraw.Draw(im)
    col = (74, 46, 30, 235)
    d.ellipse((7, 11, 31, 23), fill=col)                     # body
    for lx in (9, 12, 26, 29):                               # legs
        d.rectangle((lx, 19, lx + 1, 33), fill=col)
    d.polygon([(8, 17), (13, 13), (7, 2), (3, 5)], fill=col)  # neck
    d.ellipse((0, 0, 8, 7), fill=col)                        # head
    d.polygon([(0, 4), (3, 3), (2, 11), (0, 10)], fill=col)  # muzzle
    d.polygon([(30, 13), (33, 15), (33, 26), (31, 25)], fill=col)   # tail
    return im


def stable_scene(winter):
    v = "home-winter" if winter else "home"
    sfx = "-winter" if winter else ""
    cot, barn, silo, st = (pic(f"{n}{sfx}.png", v) for n in ("cottage", "barn", "silo", "stable"))
    G = 160
    Wd = 6 + cot.width + 14 + barn.width + 16 + silo.width + 24 + st.width + 30
    Hd = G + 14
    out = Image.new("RGBA", (Wd, Hd), (200, 214, 220, 255) if winter else (150, 196, 214, 255))
    grass = (226, 232, 236, 255) if winter else (96, 148, 62, 255)
    out.paste(Image.new("RGBA", (Wd, Hd - (G - 60)), grass), (0, G - 60))
    out.alpha_composite(cot, (6, G - cot.height + 1))
    bx = 6 + cot.width + 14
    out.alpha_composite(barn, (bx, G - barn.height + 1))
    sx = bx + barn.width + 16
    out.alpha_composite(silo, (sx, G - silo.height + 1))
    tx = sx + silo.width + 24
    out.alpha_composite(st, (tx, G - st.height + 1))
    # the horse on the horse tile (1, 1): x 16 to 31 of the stable's front row
    horse = horse_standin()
    rs.under(out, tx + 26, G - 1, rs.figure_size(horse.width * 0.7), "grass", 1)
    out.alpha_composite(horse, (tx + 10, G - 1 - horse.height + 1))
    human, brim = figure("human-m"), figure("halfling-m")
    stand = [(human, tx - 15, G + 6, "fig"), (brim, tx + 46, G + 8, "fig")]
    for im, x, b, kind in stand:
        rs.under(out, x + im.width / 2, b, rs.figure_size(), "grass", 1)
        out.alpha_composite(im, (x, b - im.height + 1))
    return out.resize((Wd * K, Hd * K), Image.NEAREST)


def greenhouse_scene(winter):
    v = "home-winter" if winter else "home"
    sfx = "-winter" if winter else ""
    cot = pic(f"cottage{sfx}.png", v)
    rep, ruin = pic(f"greenhouse-v2{sfx}.png", v), pic(f"greenhouse-v2-ruin{sfx}.png", v)
    G = 160
    Wd = 6 + cot.width + 14 + rep.width + 24 + ruin.width + 12
    Hd = G + 14
    out = Image.new("RGBA", (Wd, Hd), (200, 214, 220, 255) if winter else (150, 196, 214, 255))
    grass = (226, 232, 236, 255) if winter else (96, 148, 62, 255)
    out.paste(Image.new("RGBA", (Wd, Hd - (G - 60)), grass), (0, G - 60))
    out.alpha_composite(cot, (6, G - cot.height + 1))
    gx = 6 + cot.width + 14
    out.alpha_composite(rep, (gx, G - rep.height + 1))
    rx = gx + rep.width + 24
    out.alpha_composite(ruin, (rx, G - ruin.height + 1))
    human, brim = figure("human-m"), figure("halfling-m")
    # the door is the 3rd tile, x 32 to 47 (leaves 33 to 46); the human and the Brimmer either
    # side of it, so the door stays in view
    stand = [(human, gx + 16, G + 4, "fig"), (brim, gx + 49, G + 6, "fig")]
    for im, x, b, kind in stand:
        rs.under(out, x + im.width / 2, b, rs.figure_size(), "grass", 1)
        out.alpha_composite(im, (x, b - im.height + 1))
    return out.resize((Wd * K, Hd * K), Image.NEAREST)


# what stands left of each cabin style, for comparison: (picture, gap to the next)
CABIN_SIDE = {"log": (("cottage", 14), ("barn", 28)),
              "stone": (("cabin-log", 16), ("silo", 16), ("barn", 28)),
              "plank": (("cabin-log", 16), ("cabin-stone", 16), ("barn", 28))}


def cabin_scene(winter, style="log"):
    v = "home-winter" if winter else "home"
    sfx = "-winter" if winter else ""
    side = [(pic(f"{n}{sfx}.png", v), gap) for n, gap in CABIN_SIDE[style]]
    cabins = [pic(f"cabin-{style}{t}{sfx}.png", v) for t in ("", "-t1", "-t2")]
    G = 160
    cw = cabins[0].width
    tx = 6 + sum(im.width + gap for im, gap in side)
    Wd = tx + 3 * cw + 2 * 22 + 10
    Hd = G + 14
    out = Image.new("RGBA", (Wd, Hd), (200, 214, 220, 255) if winter else (150, 196, 214, 255))
    grass = (226, 232, 236, 255) if winter else (96, 148, 62, 255)
    out.paste(Image.new("RGBA", (Wd, Hd - (G - 60)), grass), (0, G - 60))
    x = 6
    for im, gap in side:
        out.alpha_composite(im, (x, G - im.height + 1))
        x += im.width + gap
    for i, cab in enumerate(cabins):
        out.alpha_composite(cab, (tx + i * (cw + 22), G - cab.height + 1))
    human, brim = figure("human-m"), figure("halfling-m")
    # either side of the tier 0 cabin, so its door and window stay in view
    stand = [(human, tx - 15, G + 4, "fig"), (brim, tx + 62, G + 5, "fig")]
    for im, x, b, kind in stand:
        rs.under(out, x + im.width / 2, b, rs.figure_size(), "grass", 1)
        out.alpha_composite(im, (x, b - im.height + 1))
    return out.resize((Wd * K, Hd * K), Image.NEAREST)


def site_scene(winter):
    """Two rows, all on the ground: coop and barn, then stable and silo, the site at the left of
    its finished building; a human and a Brimmer between the pairs."""
    v = "home-winter" if winter else "home"
    sfx = "-winter" if winter else ""
    rows = [(("coop", "barn"), 138), (("stable", "silo"), 280)]
    Wd, Hd = 578, 294
    grass = (226, 232, 236, 255) if winter else (96, 148, 62, 255)
    out = Image.new("RGBA", (Wd, Hd), grass)
    human, brim = figure("human-m"), figure("halfling-m")
    for names, G in rows:
        x = 24
        for i, n in enumerate(names):
            for stem in (f"site-{n}", n):
                im = pic(f"{stem}{sfx}.png", v)
                out.alpha_composite(im, (x, G - im.height + 1))
                x += im.width + 12
            if i == 0:
                for fig, b in ((human, G + 4), (brim, G + 6)):
                    rs.under(out, x + 8, b, rs.figure_size(), "grass", 1)
                    out.alpha_composite(fig, (x, b - fig.height + 1))
                    x += 20
                x += 8
    return out.resize((Wd * K, Hd * K), Image.NEAREST)


def scene(winter, tiers=0):
    v = "home-winter" if winter else "home"
    sfx = "-winter" if winter else ""
    osf = "-open" if OPEN else ""     # --open: the hen hatches open (F2ch)
    cot, coop = pic(f"cottage{sfx}.png", v), pic(f"coop{osf}{sfx}.png", v)
    G = 160                       # the ground row the pictures stand on
    Wd, Hd = (340 + 110 * tiers), G + 14
    out = Image.new("RGBA", (Wd, Hd), (200, 214, 220, 255) if winter else (150, 196, 214, 255))
    grass = (226, 232, 236, 255) if winter else (96, 148, 62, 255)
    out.paste(Image.new("RGBA", (Wd, Hd - (G - 60)), grass), (0, G - 60))
    cx0 = 6
    out.alpha_composite(cot, (cx0, G - cot.height + 1))
    kx = cx0 + cot.width + 14
    out.alpha_composite(coop, (kx, G - coop.height + 1))
    for stem in ("coop-big", "coop-deluxe")[:tiers]:   # the next tiers; people by the last
        kx += coop.width + 16
        coop = pic(f"{stem}{osf}{sfx}.png", v)
        out.alpha_composite(coop, (kx, G - coop.height + 1))
    human, brim = figure("human-m"), figure("halfling-m")
    hen, cow = animal("animal-chicken"), animal("animal-cow")
    # (sprite, left x, bottom row, kind)
    hx = kx + 17 if tiers == 2 else kx + 1   # the deluxe's feeder bay kept in view
    stand = [(brim, kx - 17, G + 3, "fig"), (human, hx, G + 5, "fig"),
             (hen, kx + 60, G + 6, "ani"), (cow, kx + 100, G + 4, "ani")]
    for im, x, b, kind in stand:
        size = rs.figure_size() if kind == "fig" else rs.figure_size(im.width * 0.7)
        rs.under(out, x + im.width / 2, b, size, "grass", 1)
        out.alpha_composite(im, (x, b - im.height + 1))
    return out.resize((Wd * K, Hd * K), Image.NEAREST)


os.makedirs(OUT, exist_ok=True)
OPEN = "--open" in sys.argv
TIERS = 2 if "--tiers3" in sys.argv else (1 if "--tiers" in sys.argv else 0)
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
PREFIX = ARGS[0] if ARGS else "f1a"
STEM = ("coop", "coop-big", "coop-deluxe")[TIERS]
for flag, style, stem in (("--cabin", "log", "cabin"), ("--cabin-stone", "stone", "cabin-stone"),
                          ("--cabin-plank", "plank", "cabin-plank")):
    if flag in sys.argv:
        for winter, name in ((False, f"{PREFIX}-{stem}-3x.png"), (True, f"{PREFIX}-{stem}-winter-3x.png")):
            cabin_scene(winter, style).save(os.path.join(OUT, name))
            print("wrote", os.path.join("build", "review", name))
        sys.exit(0)
if "--site" in sys.argv:
    for winter, name in ((False, f"{PREFIX}-site-3x.png"), (True, f"{PREFIX}-site-winter-3x.png")):
        site_scene(winter).save(os.path.join(OUT, name))
        print("wrote", os.path.join("build", "review", name))
    sys.exit(0)
if "--greenhouse" in sys.argv:
    for winter, name in ((False, f"{PREFIX}-greenhouse-3x.png"),
                         (True, f"{PREFIX}-greenhouse-winter-3x.png")):
        greenhouse_scene(winter).save(os.path.join(OUT, name))
        print("wrote", os.path.join("build", "review", name))
    sys.exit(0)
if "--stable" in sys.argv:
    for winter, name in ((False, f"{PREFIX}-stable-3x.png"), (True, f"{PREFIX}-stable-winter-3x.png")):
        stable_scene(winter).save(os.path.join(OUT, name))
        print("wrote", os.path.join("build", "review", name))
    sys.exit(0)
if "--silo" in sys.argv:
    for winter, name in ((False, f"{PREFIX}-silo-3x.png"), (True, f"{PREFIX}-silo-winter-3x.png")):
        silo_scene(winter).save(os.path.join(OUT, name))
        print("wrote", os.path.join("build", "review", name))
    sys.exit(0)
if "--barn-deluxe" in sys.argv:
    OS = "-open" if OPEN else ""
    for winter, name in ((False, f"{PREFIX}-barn-deluxe{OS}-3x.png"),
                         (True, f"{PREFIX}-barn-deluxe{OS}-winter-3x.png")):
        barn_tiers(winter, OPEN, ("barn-big", "barn-deluxe")).save(os.path.join(OUT, name))
        print("wrote", os.path.join("build", "review", name))
    sys.exit(0)
if "--barn-tiers" in sys.argv:
    OS = "-open" if OPEN else ""
    for winter, name in ((False, f"{PREFIX}-barn-big{OS}-3x.png"),
                         (True, f"{PREFIX}-barn-big{OS}-winter-3x.png")):
        barn_tiers(winter, OPEN).save(os.path.join(OUT, name))
        print("wrote", os.path.join("build", "review", name))
    sys.exit(0)
if "--barn" in sys.argv:
    shots = [(False, "barn", f"{PREFIX}-barn-3x.png"), (True, "barn", f"{PREFIX}-barn-winter-3x.png")]
    if os.path.exists(os.path.join(HERE, "barn-open.png")):
        shots += [(False, "barn-open", f"{PREFIX}-barn-open-3x.png"),
                  (True, "barn-open", f"{PREFIX}-barn-open-winter-3x.png")]
    for winter, stem, name in shots:
        barn_scene(winter, stem).save(os.path.join(OUT, name))
        print("wrote", os.path.join("build", "review", name))
    sys.exit(0)
OS = "-open" if OPEN else ""
for winter, name in ((False, f"{PREFIX}-{STEM}{OS}-3x.png"), (True, f"{PREFIX}-{STEM}{OS}-winter-3x.png")):
    scene(winter, TIERS).save(os.path.join(OUT, name))
    print("wrote", os.path.join("build", "review", name))
