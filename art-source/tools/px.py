#!/usr/bin/env python3
"""px: the Elderglen pixel art tool (note 99, "How art is made from now on").

Indexed PNGs on the shared palette (art-source/palette/elderglen.gpl) are the source of
truth. The owner edits them in LibreSprite or Aseprite; Claude edits them through a
lossless text view. Run `px.py -h` for the commands; art-source/README.md has the loop.

Text grid format: two characters per pixel, a ramp letter and a step digit, so `L0` is
leaf step 0 (darkest, the outline tone) and `L6` leaf step 6 (lightest). `..` is
transparent (index 0). Lines starting with `#` are comments: the header names the size
and region, and a legend line per ramp lists its letter and steps. One character per
pixel cannot cover 13 ramps of up to 7 steps readably, hence two.

Never point `compare` at a path outside docs/reference/stardew/screenshots/: its output
holds reference pixels (ADR 0002). The command refuses other paths.
"""
import argparse
import colorsys
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
GPL = os.path.join(ROOT, "art-source", "palette", "elderglen.gpl")
LOCK = os.path.join(ROOT, "art-source", "palette", "elderglen.lock")
MATERIALS = os.path.join(ROOT, "art-source", "palette", "materials.txt")
SHOTS = os.path.join(ROOT, "docs", "reference", "stardew", "screenshots")
sys.path.insert(0, os.path.join(ROOT, "art-source", "palette"))
from make_palette import RAMPS  # noqa: E402  (letters per ramp)

LETTER = {name: letter for name, letter, *_ in RAMPS}


# ---- palette ------------------------------------------------------------------------
def load_palette():
    """Returns colours (list of RGB), names (list), tokens (list of 2-char codes)."""
    cols, names = [], []
    with open(GPL) as f:
        for line in f:
            m = re.match(r"\s*(\d+)\s+(\d+)\s+(\d+)\s+(.*)$", line)
            if m:
                cols.append(tuple(int(m.group(i)) for i in (1, 2, 3)))
                names.append(m.group(4).strip())
    tokens = []
    for n in names:
        if n == "transparent":
            tokens.append("..")
        else:
            ramp, step = n.rsplit(" ", 1)
            tokens.append(LETTER[ramp] + step)
    if len(set(cols[1:])) != len(cols) - 1:
        sys.exit("palette has duplicate colours; RGB to index mapping would be ambiguous")
    return cols, names, tokens


PAL, NAMES, TOKENS = load_palette()
TOKEN_INDEX = {t: i for i, t in enumerate(TOKENS)}
RAMP_OF = [None] + [n.rsplit(" ", 1)[0] for n in NAMES[1:]]
STEP_OF = [None] + [int(n.rsplit(" ", 1)[1]) for n in NAMES[1:]]
INDEX_OF = {(RAMP_OF[i], STEP_OF[i]): i for i in range(1, len(NAMES))}
HSV = [colorsys.rgb_to_hsv(*(c / 255 for c in p)) for p in PAL]


def flat_palette():
    flat = [v for c in PAL for v in c]
    return flat + [0] * (768 - len(flat))


# ---- image io -----------------------------------------------------------------------
def read_indexed(path):
    """Any PNG to an index array on our palette; exits on a colour not in it."""
    img = Image.open(path)
    if img.mode == "P" and list(img.getpalette()[:len(PAL) * 3]) == flat_palette()[:len(PAL) * 3]:
        return np.array(img, np.uint8)
    rgba = np.array(img.convert("RGBA"))
    if img.mode == "P":  # an older palette, saved without its clear flag: index 0 is always clear
        rgba[np.array(img) == 0, 3] = 0
    out = np.zeros(rgba.shape[:2], np.uint8)
    lut = {c: i for i, c in enumerate(PAL) if i}
    bad = {}
    for y in range(rgba.shape[0]):
        for x in range(rgba.shape[1]):
            r, g, b, a = rgba[y, x]
            if a == 0:
                continue
            i = lut.get((int(r), int(g), int(b)))
            if i is None or a != 255:
                bad.setdefault((int(r), int(g), int(b), int(a)), (x, y))
            else:
                out[y, x] = i
    if bad:
        for c, (x, y) in list(bad.items())[:10]:
            print(f"not in palette: rgba{c} first at {x},{y}")
        raise SystemExit(f"{path}: {len(bad)} colours not in the palette")
    return out


def write_indexed(idx, path):
    img = Image.fromarray(idx.astype(np.uint8), "P")
    img.putpalette(flat_palette())
    img.save(path, transparency=0, optimize=False)


def variant_palette(name):
    """Colours of palette variant `name` (palette/elderglen-<name>.gpl, note 117): the same
    entries at the same indices as the shared palette, the land ramps recoloured."""
    path = os.path.join(os.path.dirname(GPL), f"elderglen-{name}.gpl")
    cols = []
    with open(path) as f:
        for line in f:
            m = re.match(r"\s*(\d+)\s+(\d+)\s+(\d+)\s+(.*)$", line)
            if m:
                cols.append(tuple(int(m.group(i)) for i in (1, 2, 3)))
    if len(cols) != len(PAL):
        raise SystemExit(f"{path}: {len(cols)} entries, the palette has {len(PAL)}; rerun make_palette.py")
    return cols


def to_rgba(idx, pal=None):
    pal = np.array([(*c, 255) for c in (pal or PAL)], np.uint8)
    out = pal[idx]
    out[idx == 0] = 0
    return out


def parse_region(s, w, h):
    if not s:
        return 0, 0, w, h
    x, y, rw, rh = (int(v) for v in s.split(","))
    return x, y, min(rw, w - x), min(rh, h - y)


# ---- txt / png ----------------------------------------------------------------------
def legend_lines(used=None):
    lines = []
    for name, letter, hs, *_ in RAMPS:
        if used is not None and name not in used:
            continue
        lines.append(f"# {letter}0..{letter}{len(hs) - 1} {name}")
    return lines


def to_text(idx, full_size, region):
    x, y, w, h = region
    sub = idx[y:y + h, x:x + w]
    used = {RAMP_OF[i] for i in np.unique(sub) if i}
    head = [f"# px size={full_size[0]}x{full_size[1]} region={x},{y},{w},{h}",
            "# .. transparent; letter = ramp, digit = step (0 darkest, the outline tone)"]
    head += legend_lines(used)
    cols = "".join(f"{(x + c) % 100:02d}" for c in range(w))
    head.append(f"#    {cols}")
    rows = [f"{y + r:3d} " + "".join(TOKENS[i] for i in sub[r]) for r in range(h)]
    return "\n".join(head + rows) + "\n"


def from_text(text):
    """Returns (index array, full size or None, region or None)."""
    size = region = None
    rows = []
    for line in text.splitlines():
        if line.startswith("#"):
            m = re.search(r"size=(\d+)x(\d+)", line)
            if m:
                size = (int(m.group(1)), int(m.group(2)))
            m = re.search(r"region=(\d+),(\d+),(\d+),(\d+)", line)
            if m:
                region = tuple(int(m.group(i)) for i in range(1, 5))
            continue
        if not line.strip():
            continue
        body = re.sub(r"^\s*\d+ ", "", line.rstrip())  # optional row number
        # `L6*12` repeats a token 12 times (handy for flat zones such as mass maps)
        body = re.sub(r"(..)\*(\d+)", lambda m: m.group(1) * int(m.group(2)), body)
        if len(body) % 2:
            raise SystemExit(f"odd row length: {line!r}")
        row = []
        for k in range(0, len(body), 2):
            t = body[k:k + 2]
            if t not in TOKEN_INDEX:
                raise SystemExit(f"unknown token {t!r} in row {len(rows)}")
            row.append(TOKEN_INDEX[t])
        rows.append(row)
    widths = {len(r) for r in rows}
    if len(widths) != 1:
        raise SystemExit(f"rows differ in width: {sorted(widths)}")
    return np.array(rows, np.uint8), size, region


def cmd_txt(a):
    idx = read_indexed(a.png)
    h, w = idx.shape
    sys.stdout.write(to_text(idx, (w, h), parse_region(a.region, w, h)))


def cmd_png(a):
    with open(a.txt) as f:
        sub, size, region = from_text(f.read())
    h, w = sub.shape
    if region and size and (region[2], region[3]) != size and os.path.exists(a.png):
        idx = read_indexed(a.png)  # a region view patches into the existing image
        x, y = region[:2]
        idx[y:y + h, x:x + w] = sub
        write_indexed(idx, a.png)
        print(f"patched {w}x{h} at {x},{y} into {a.png}")
    else:
        write_indexed(sub, a.png)
        print(f"wrote {a.png} ({w}x{h})")


def cmd_selftest(a):
    import tempfile
    rng = np.random.default_rng(1)
    idx = rng.integers(0, len(PAL), (37, 23)).astype(np.uint8)
    with tempfile.TemporaryDirectory() as d:
        p, t = os.path.join(d, "a.png"), os.path.join(d, "a.txt")
        write_indexed(idx, p)
        with open(t, "w") as f:
            f.write(to_text(read_indexed(p), (23, 37), (0, 0, 23, 37)))
        os.remove(p)
        cmd_png(argparse.Namespace(txt=t, png=p))
        back = read_indexed(p)
        assert np.array_equal(back, idx), "round trip changed pixels"
        # region patch round trip
        with open(t, "w") as f:
            f.write(to_text(back, (23, 37), (3, 4, 5, 6)))
        cmd_png(argparse.Namespace(txt=t, png=p))
        assert np.array_equal(read_indexed(p), idx), "region patch changed pixels"
        # RGBA input maps back to the same indices
        Image.fromarray(to_rgba(idx), "RGBA").save(p)
        assert np.array_equal(read_indexed(p), idx), "RGBA read changed pixels"
        # list placements: a grid and a diagonal step line
        lst = os.path.join(d, "a.list")
        with open(lst, "w") as f:
            f.write("s.png 1 2 0 2 3 2 5  # grid\ns.png 0 9 1 step 3 4 -4\n")
        got = [(x, y, sh) for _, x, y, sh in placements(lst)]
        assert got == [(1, 2, 0), (4, 2, 0), (1, 7, 0), (4, 7, 0),
                       (0, 9, 1), (4, 5, 1), (8, 1, 1)], f"placements {got}"
        assert palette_drift(p)  # the RGBA file is not indexed
        write_indexed(idx, p)
        assert not palette_drift(p), "fresh file drifts"
        assert is_terrain(os.path.join(TERRAIN, "x.png")) and not is_terrain(p)
        terrain = terrain_selftest(d)
    print(f"selftest ok: {len(PAL)} palette entries, txt/png round trip byte identical, "
          f"list placements and palette drift checked; terrain: {terrain}")


# ---- lint ---------------------------------------------------------------------------
def boundary_violations(idx, groups=()):
    """Edge pixels that are not step 0 or 1. groups: lists of ramp names that count as one
    material (leaf and emerald), so a seam between them is not an edge."""
    h, w = idx.shape
    pad = np.zeros((h + 2, w + 2), np.int32)
    pad[1:-1, 1:-1] = idx
    # Two ramps are one material when some group holds both. A ramp may sit in more than
    # one group (stone with leaf for moss on a rock, stone with siding for a barrel's hoops)
    # without joining those groups to each other.
    names = [r[0] for r in RAMPS]
    same = np.eye(len(names) + 1, dtype=bool)
    for g in groups:
        ids = [names.index(n) for n in g]
        for a in ids:
            for b in ids:
                same[a, b] = True
    ramp_id = np.array([-1] + [names.index(RAMP_OF[i]) for i in range(1, len(PAL))])
    rid = ramp_id[pad]
    centre = rid[1:-1, 1:-1]
    edge_t = np.zeros((h, w), bool)
    edge_o = np.zeros((h, w), bool)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        n = rid[1 + dy:h + 1 + dy, 1 + dx:w + 1 + dx]
        edge_t |= n == -1
        edge_o |= (n != -1) & ~same[n, centre]
    steps = np.array([99] + STEP_OF[1:])[idx]
    opaque = idx > 0
    vt = opaque & edge_t & (steps > 1)
    vo = opaque & edge_o & ~edge_t & (steps > 1)
    return vt, vo, opaque & (edge_t | edge_o)


def stats(idx_or_rgb, mask=None):
    """Value and saturation of opaque (or masked) pixels, as fractions 0..1."""
    if idx_or_rgb.ndim == 2:
        sel = idx_or_rgb[(idx_or_rgb > 0) if mask is None else mask]
        hsv = np.array([HSV[i] for i in sel])
    else:
        px = idx_or_rgb.reshape(-1, 3) if mask is None else idx_or_rgb[mask]
        hsv = np.array([colorsys.rgb_to_hsv(*(c / 255)) for c in px])
    return hsv[:, 1], hsv[:, 2]


def palette_drift(path):
    """Faults of a PNG's embedded palette against the .gpl, compared by index: not
    indexed, a used index past the palette, or an entry whose colour differs. Index 0 is
    transparency, so its colour is not compared."""
    img = Image.open(path)
    if img.mode != "P":
        return [f"not indexed (mode {img.mode}): source PNGs keep the palette"]
    emb = img.getpalette() or []
    emb = [tuple(emb[k:k + 3]) for k in range(0, len(emb), 3)]
    faults = []
    used = np.unique(np.array(img))
    if used.max() >= len(PAL):
        faults.append(f"uses index {int(used.max())}, past the {len(PAL)} palette entries")
    # An older file stops early: its entries past the palette it was written with are
    # black padding. That is safe while unused (append only), so lint only warns, but
    # Aseprite would offer black there. `px repalette` refreshes it with the indices unchanged.
    end = len(emb)
    while end > 1 and emb[end - 1] == (0, 0, 0):
        end -= 1
    for i in range(1, len(PAL)):
        if i >= end:
            if i in used:
                faults.append(f"index {i} ({NAMES[i]}) used but missing from the embedded palette")
        elif emb[i] != PAL[i]:
            faults.append(f"index {i} is rgb{emb[i]}, the palette has {NAMES[i]} rgb{PAL[i]}")
    if end < len(PAL):
        faults.append(f"older palette: entries {end} to {len(PAL) - 1} ({NAMES[end]} on) are "
                      f"missing; run `px repalette {os.path.basename(path)}`")
    return faults


def cmd_repalette(a):
    """Rewrites PNGs with the current embedded palette, indices unchanged. Refuses a file
    whose existing entries differ in colour (that is real drift, not an older palette)."""
    for path in a.png:
        real = [f for f in palette_drift(path) if not f.startswith("older palette")]
        if real:
            raise SystemExit(f"{path}: not refreshed, real drift: {real[0]}")
        write_indexed(np.array(Image.open(path)), path)
        print(f"repaletted {path}")


def load_materials():
    """Material groups from palette/materials.txt: one comma separated group per line."""
    if not os.path.exists(MATERIALS):
        return []
    with open(MATERIALS) as f:
        return [ln.split("#")[0].strip().replace(" ", "").split(",") for ln in f
                if ln.split("#")[0].strip()]


def lock_drift():
    """Entries of elderglen.gpl that differ from elderglen.lock (append only check)."""
    if not os.path.exists(LOCK):
        return ["palette/elderglen.lock is missing: run palette/make_palette.py"]
    faults = []
    with open(LOCK) as f:
        for line in f:
            if not line.strip() or line.startswith("#"):
                continue
            i, name, col = line.rstrip("\n").split("\t")
            i = int(i)
            if i >= len(PAL):
                faults.append(f"lock entry {i} {name} is missing from the .gpl")
            elif (NAMES[i], "#%02x%02x%02x" % PAL[i]) != (name, col):
                faults.append(f"gpl entry {i} is {NAMES[i]} #%02x%02x%02x, the lock has "
                              f"{name} {col}" % PAL[i])
    return faults


def lint(path, groups=(), show=False, quiet=False):
    """Prints the lint of one PNG; returns (palette faults, outline violation count)."""
    say = (lambda *_: None) if quiet else print
    faults = palette_drift(path)
    warn = [f for f in faults if f.startswith("older palette")]
    faults = [f for f in faults if f not in warn]
    for f in warn:  # append only: the entries it has match by index, so a warning
        print(f"{path}: warning: {f}")
    if faults:
        print(f"{path}: palette drift against elderglen.gpl, by index:")
        for f in faults[:8]:
            print(f"  {f}")
        if len(faults) > 8:
            print(f"  ... and {len(faults) - 8} more")
        return faults, 0
    idx = read_indexed(path)
    opaque = idx > 0
    n = int(opaque.sum())
    say(f"{path}: {idx.shape[1]}x{idx.shape[0]}, {n} opaque pixels, palette matches by index")
    used = np.bincount(idx[opaque], minlength=len(PAL))
    for name, letter, hs, *_ in RAMPS:
        counts = [used[INDEX_OF[(name, s)]] for s in range(len(hs))]
        if sum(counts):
            parts = " ".join(f"{letter}{s}:{c / n:4.0%}" for s, c in enumerate(counts))
            say(f"  {name:6s} {sum(counts) / n:4.0%}  {parts}")
    if n:
        s, v = stats(idx)
        say(f"  dark (value < 42) {np.mean(v < 0.42):.0%}, bright (value > 78) "
            f"{np.mean(v > 0.78):.0%}, saturation > 70: {np.mean(s > 0.70):.0%}")
    if is_terrain(path):  # terrain has no outline (note 99)
        say("  outline: not checked (terrain)")
        return [], 0
    vt, vo, edge = boundary_violations(idx, groups)
    say(f"  outline: {int(edge.sum())} edge pixels; {int(vt.sum())} on transparency and "
        f"{int(vo.sum())} against another material are not step 0 or 1")
    if show:
        ys, xs = np.nonzero(vt | vo)
        print("  violations:", " ".join(f"{x},{y}" for x, y in list(zip(xs, ys))[:60]))
    return [], int(vt.sum() + vo.sum())


def lint_groups(a):
    groups = ([] if a.no_materials else load_materials()) + [g.split(",") for g in (a.group or [])]
    for g in groups:
        bad = [n for n in g if n not in LETTER]
        if bad:
            raise SystemExit(f"unknown ramp in a material group: {', '.join(bad)}")
    return groups


def cmd_lint(a):
    faults, nv = lint(a.png, lint_groups(a), a.show)
    if faults or (a.strict and nv):
        raise SystemExit(1)


def is_render(path):
    """Zoomed renders (tree-4x.png) are views, not sources."""
    return re.search(r"-\d+x\.png$", path) is not None


def cmd_check_all(a):
    """Lints every source PNG under objects/, stamps/, terrain/ and crops/ (renders and
    objects/legacy/ skipped; terrain without the outline check) and the .gpl against the lock; exit 1 on any palette fault, or with
    --strict on any outline violation."""
    groups = lint_groups(a)
    bad = 0
    for f in lock_drift():
        print(f"palette: {f}")
        bad += 1
    files = []
    for sub in ("objects", "stamps", "terrain", "crops", "ui"):
        d = os.path.join(ROOT, "art-source", sub)
        if not os.path.isdir(d):
            continue
        files += sorted(os.path.join(d, n) for n in os.listdir(d)
                        if n.endswith(".png") and not is_render(n))
    for path in files:
        rel = os.path.relpath(path, ROOT)
        faults, nv = lint(path, groups, quiet=True)
        status = "FAIL palette" if faults else ("FAIL outline" if a.strict and nv else "ok")
        bad += status != "ok"
        print(f"{status:12s} {rel}" + (f"  ({nv} outline violations)" if nv else ""))
    print(f"check-all: {len(files)} PNGs, {bad} failing")
    if bad:
        raise SystemExit(1)


# ---- render / compare ---------------------------------------------------------------
def background(spec, w, h):
    name, _, step = spec.partition(":")
    i = INDEX_OF[(name, int(step) if step else 3)]
    return np.full((h, w, 4), (*PAL[i], 255), np.uint8)


def composite(idx, bg, pal=None):
    rgba = to_rgba(idx, pal)
    if bg:
        base = background(bg, idx.shape[1], idx.shape[0])
        if pal:
            base[:, :, :3] = pal[INDEX_OF[(bg.partition(":")[0], int(bg.partition(":")[2] or 3))]]
        base[idx > 0] = rgba[idx > 0]
        return base
    return rgba


def zoom(arr, z):
    img = Image.fromarray(arr)
    return img.resize((img.width * z, img.height * z), Image.NEAREST)


def cmd_render(a):
    idx = read_indexed(a.png)
    out = a.out or os.path.splitext(a.png)[0] + f"-{a.zoom}x.png"
    pal = variant_palette(a.palette) if a.palette else None
    zoom(composite(idx, a.bg, pal), a.zoom).save(out)
    print(f"wrote {out}")


def hist(x, bins=5):
    c, _ = np.histogram(x, bins=bins, range=(0, 1))
    return c / max(1, len(x))


def cmd_compare(a):
    out = os.path.abspath(a.out or os.path.join(
        SHOTS, "compare-" + os.path.splitext(os.path.basename(a.png))[0]
        + ("-crop" if a.region else "") + ".png"))
    if not out.startswith(SHOTS + os.sep):
        raise SystemExit(f"compare writes only under {SHOTS} (it holds reference pixels)")
    idx = read_indexed(a.png)
    ref = np.array(Image.open(a.ref).convert("RGB"))
    z = a.zoom
    comp = composite(idx, a.bg)
    if a.region:  # crop both to the same box before zooming
        x, y, w, h = parse_region(a.region, idx.shape[1], idx.shape[0])
        comp, ref = comp[y:y + h, x:x + w], ref[y:y + h, x:x + w]
        idx = idx[y:y + h, x:x + w]
    ours = zoom(comp, z).convert("RGB")
    refz = zoom(ref, z)
    W = refz.width + ours.width + 30
    img = Image.new("RGB", (W, max(refz.height, ours.height) + 24), (40, 36, 44))
    ImageDraw.Draw(img).text((10, 4), "reference (study only) | ours", fill="white")
    img.paste(refz, (10, 18))
    img.paste(ours, (20 + refz.width, 18))
    img.save(out)
    print(f"wrote {out}")
    # Stats: our opaque pixels; on the reference the same positions when sizes match.
    mask = idx > 0
    rmask = mask if ref.shape[:2] == idx.shape else None
    s1, v1 = stats(idx)
    s2, v2 = stats(ref, rmask)
    print("pixels: ours opaque" + (", ref at the same positions" if rmask is not None
                                  else ", ref whole image"))
    print(f"{'bin':10s} {'value ours':>10s} {'value ref':>10s} {'sat ours':>10s} {'sat ref':>10s}")
    for k, (a1, a2, b1, b2) in enumerate(zip(hist(v1), hist(v2), hist(s1), hist(s2))):
        print(f"{k * 20:3d}-{k * 20 + 20:<6d} {a1:10.0%} {a2:10.0%} {b1:10.0%} {b2:10.0%}")


# ---- stamp --------------------------------------------------------------------------
def shifted(st, shift, floor=0):
    if not shift and not floor:
        return st
    out = st.copy()
    for i in np.unique(st):
        if i:
            r, s = RAMP_OF[i], STEP_OF[i]
            top = max(k for (rr, k) in INDEX_OF if rr == r)
            out[st == i] = INDEX_OF[(r, min(top, max(min(s, floor), s + shift)))]
    return out


def shifted_set(st, shift, floor=0):
    """Moves a stamp's steps up or down its ramp as one set (tree round 7): the shift is
    clamped so the stamp's darkest pixel stays at or above floor (unless it already sat
    below it) and its lightest at or below the ramp top, so the lit edge, the body and the
    dark edge keep their distinct steps instead of collapsing onto one tone."""
    if not shift:
        return st
    out = st.copy()
    for r in {RAMP_OF[i] for i in np.unique(st) if i}:
        ids = [i for i in np.unique(st) if i and RAMP_OF[i] == r]
        lo, hi = min(STEP_OF[i] for i in ids), max(STEP_OF[i] for i in ids)
        top = max(k for (rr, k) in INDEX_OF if rr == r)
        eff = max(min(shift, top - hi), min(0, floor - lo))
        for i in ids:
            out[st == i] = INDEX_OF[(r, min(top, max(0, STEP_OF[i] + eff)))]
    return out


def paste(target, st, x, y, clip=None):
    """Index 0 is skipped; with clip (a mass map), so is every pixel whose mass zone is
    transparent or on another ramp (roof stamps stay on the roof, planks on the wall)."""
    h, w = target.shape
    for dy in range(st.shape[0]):
        for dx in range(st.shape[1]):
            if st[dy, dx] and 0 <= x + dx < w and 0 <= y + dy < h:
                c = None if clip is None else clip[y + dy, x + dx]
                if c is None or (c and RAMP_OF[c] == RAMP_OF[st[dy, dx]]):
                    target[y + dy, x + dx] = st[dy, dx]


# Mass map zone (its step on a 7 step ramp, 0 to 6) to (shift, floor) for every stamp
# pixel: the light cap lifts the stamp a step, the mid zones keep or drop it, and nothing
# goes below step 1 (so the gaps stay a step above the outline) except in the deep shadow
# (zone 0 or 1), where the highlights go and the gaps merge into the darkest tone.
MASS_SHIFT = [(-4, 0), (-4, 0), (-2, 1), (-1, 1), (-1, 1), (0, 1), (1, 1)]
# Stamps placed by their centre (leaves) move as a set, see shifted_set: (shift, floor,
# merge). Only the deep shadow (zone 0 or 1) merges the tones (old per pixel clamp).
MASS_SET = [(-4, 0, True), (-4, 0, True), (-2, 0, False), (-1, 1, False), (-1, 1, False),
            (0, 1, False), (1, 1, False)]


def paste_zoned(target, st, x, y, mass, shift, clip):
    """Like paste, but every pixel takes the shift of the mass zone under it, so a thin
    shade band (under an eave or a beam) crosses a tall stamp such as a plank."""
    h, w = target.shape
    for dy in range(st.shape[0]):
        for dx in range(st.shape[1]):
            ty, tx = y + dy, x + dx
            if not (st[dy, dx] and 0 <= tx < w and 0 <= ty < h and mass[ty, tx]):
                continue
            m = MASS_SHIFT[min(6, STEP_OF[mass[ty, tx]])]
            px = shifted(st[dy:dy + 1, dx:dx + 1], shift + m[0], m[1])
            paste(target, px, tx, ty, clip)


def mass_shift(mass, st, x, y):
    """Shift from the mass zone under the stamp's centre; None outside the mass."""
    cx, cy = x + st.shape[1] // 2, y + st.shape[0] // 2
    if not (0 <= cy < mass.shape[0] and 0 <= cx < mass.shape[1]) or not mass[cy, cx]:
        return None
    return MASS_SET[min(6, STEP_OF[mass[cy, cx]])]


def zoned(st, shift, m):
    """A stamp moved by its zone m = (shift, floor, merge) plus its own shift."""
    if m[2]:
        return shifted(st, shift + m[0], m[1])
    return shifted_set(st, shift + m[0], m[1])


def placements(list_path):
    """(stamp path, x, y, shift) for every placement in a list file. Lines:
        stamp.png x y [shift]                    one placement
        stamp.png x y shift nx dx ny dy          an nx by ny grid, dx and dy apart, rows
                                                 top to bottom (planks, shingle courses)
        stamp.png x y shift step n dx dy         n placements in a line, each dx,dy on
                                                 from the last (diagonals: a rake edge)
    '#' starts a comment; stamp paths are relative to the list file."""
    with open(list_path) as f:
        return placement_lines(f, os.path.dirname(os.path.abspath(list_path)), list_path)


def placement_lines(lines, base, list_path, first=1):
    """placements() for lines already read; base is the folder stamp paths are relative to."""
    out = []
    for k, line in enumerate(lines, first):
        w = line.split("#")[0].split()
        if not w:
            continue
        p = os.path.join(base, w[0])
        try:
            x0, y0 = int(w[1]), int(w[2])
            shift = int(w[3]) if len(w) > 3 else 0
            if len(w) > 4 and w[4] == "step":
                n, dx, dy = (int(v) for v in w[5:8])
                if len(w) != 8:
                    raise ValueError
                out += [(p, x0 + i * dx, y0 + i * dy, shift) for i in range(n)]
                continue
            if len(w) not in (3, 4, 8):
                raise ValueError
            nx, dx, ny, dy = (int(v) for v in w[4:8]) if len(w) == 8 else (1, 0, 1, 0)
        except (ValueError, IndexError):
            raise SystemExit(f"{list_path}:{k}: bad line {line.strip()!r}; see px stamp -h")
        out += [(p, x0 + i * dx, y0 + j * dy, shift) for j in range(ny) for i in range(nx)]
    return out


def cmd_stamp(a):
    target = read_indexed(a.target)
    mass = read_indexed(a.mass) if a.mass else None
    clip = mass if a.clip else None
    if a.clip and mass is None:
        raise SystemExit("--clip needs --mass")
    if a.list:
        cache, n = {}, 0
        for p, x, y, base_shift in placements(a.list):
            if p not in cache:
                cache[p] = read_indexed(p)
            m = (0, 0, True)
            if mass is not None:
                m = mass_shift(mass, cache[p], x, y)
                if m is None:  # the mass map is also the silhouette
                    continue
            if a.pixel:  # each pixel takes the zone under it
                paste_zoned(target, cache[p], x, y, mass, base_shift, clip)
            else:
                paste(target, zoned(cache[p], base_shift, m), x, y, clip)
            n += 1
        print(f"stamped {n} times into {a.target}")
    else:
        st = read_indexed(a.stamp)
        m = (0, 0, True)
        if mass is not None:
            m = mass_shift(mass, st, a.x, a.y) or m
        paste(target, zoned(st, a.shift, m), a.x, a.y, clip)
        print(f"stamped {a.stamp} at {a.x},{a.y} into {a.target}")
    write_indexed(target, a.target)


def cmd_outline(a):
    """Sets every opaque pixel touching transparency to step 0 of its own ramp."""
    idx = read_indexed(a.png)
    vt, _, _ = boundary_violations(idx)
    if a.all:  # also step 1 pixels on the edge
        h, w = idx.shape
        pad = np.pad(idx, 1)
        edge = np.zeros_like(idx, bool)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            edge |= pad[1 + dy:h + 1 + dy, 1 + dx:w + 1 + dx] == 0
        vt = edge & (idx > 0)
    ys, xs = np.nonzero(vt)
    for y, x in zip(ys, xs):
        if a.ramp is None or RAMP_OF[idx[y, x]] == a.ramp:
            idx[y, x] = INDEX_OF[(RAMP_OF[idx[y, x]], 0)]
    write_indexed(idx, a.png)
    print(f"outlined {len(ys)} pixels in {a.png}")


def cmd_recolour(a):
    """Maps tokens to other tokens (L6=E1,L5=E0), optionally only inside a region and only
    where a mass map shows one of the given zones."""
    idx = read_indexed(a.png)
    h, w = idx.shape
    pairs = {}
    for item in a.map.split(","):
        src, _, dst = item.partition("=")
        if src not in TOKEN_INDEX or dst not in TOKEN_INDEX or "." in src + dst:
            raise SystemExit(f"bad mapping {item!r}: use tokens such as L6=E1")
        pairs[TOKEN_INDEX[src]] = TOKEN_INDEX[dst]
    sel = np.zeros((h, w), bool)
    x, y, rw, rh = parse_region(a.region, w, h)
    sel[y:y + rh, x:x + rw] = True
    if a.mass:
        mass = read_indexed(a.mass)
        if a.zone:
            zones = [TOKEN_INDEX[t] for t in a.zone.split(",")]
            sel &= np.isin(mass, zones)
        else:
            sel &= mass > 0
    out = idx.copy()
    n = 0
    for src, dst in pairs.items():
        hit = sel & (idx == src)
        out[hit] = dst
        n += int(hit.sum())
    write_indexed(out, a.png)
    print(f"recoloured {n} pixels in {a.png}")


# ---- terrain: wrap, compose, dualgrid (note 116) ---------------------------------------
TERRAIN = os.path.join(ROOT, "art-source", "terrain")
RULES = os.path.join(TERRAIN, "dualgrid-rules.json")
CELL = 16
SEAM_LIMIT = 1.5  # a wrap seam may be this many times as busy as interior neighbours


def is_terrain(path):
    """Terrain sources have no outline (note 99), so lint skips the outline check."""
    return os.path.abspath(path).startswith(TERRAIN + os.sep)


def value_of(idx):
    return np.array([h[2] for h in HSV])[idx]


def seam_report(idx, tile=CELL):
    """Wrap seam contrast of a swatch: (rows of (label, seam, interior, ratio), worst).
    seam = mean value difference of the pixel pairs across the edge, interior = mean
    difference of neighbouring pixels across every other column (or row), ratio their
    quotient. 'wrap' is the swatch's own edge; 'any window' is the worst pairing of any
    tile-wide window's right (bottom) edge with any window's left (top) edge."""
    v = value_of(idx)
    h, w = v.shape
    rows = []
    for axis, label in ((1, "left/right"), (0, "top/bottom")):
        a = v if axis == 1 else v.T  # columns run along axis 1
        n = a.shape[1]
        interior = float(np.abs(np.diff(a, axis=1)).mean()) or 1e-6
        own = float(np.abs(a[:, -1] - a[:, 0]).mean())
        rows.append((f"wrap {label}", own, interior, own / interior))
        if n % tile == 0 and n > tile:
            worst = max(float(np.abs(a[:, r * tile + tile - 1] - a[:, l * tile]).mean())
                        for r in range(n // tile) for l in range(n // tile))
            rows.append((f"any window {label}", worst, interior, worst / interior))
    return rows, max(r[3] for r in rows)


def cmd_wrap(a):
    idx = read_indexed(a.png)
    h, w = idx.shape
    if (idx == 0).any():
        print(f"warning: {int((idx == 0).sum())} transparent pixels; a swatch is opaque")
    rows, worst = seam_report(idx, a.tile)
    print(f"{a.png}: {w}x{h}, tile {a.tile}" +
          ("" if w % a.tile == 0 and h % a.tile == 0 else f" (size is not a multiple of {a.tile})"))
    print(f"  {'edge':24s} {'seam':>6s} {'interior':>9s} {'ratio':>6s}")
    for label, seam, inner, ratio in rows:
        flag = "" if ratio <= SEAM_LIMIT else "  SEAM"
        print(f"  {label:24s} {seam:6.3f} {inner:9.3f} {ratio:6.2f}{flag}")
    out = a.out or os.path.splitext(a.png)[0] + f"-wrap-{a.zoom}x.png"
    zoom(to_rgba(np.tile(idx, (3, 3))), a.zoom).save(out)
    print(f"wrote {out} (3 by 3)")
    if worst > SEAM_LIMIT:
        raise SystemExit(f"seam: worst ratio {worst:.2f} is over {SEAM_LIMIT}")


def names_path(png):
    return os.path.splitext(png)[0] + ".json"


def read_sheet(png):
    """(index array, cell size (w, h), names) of a sheet with a note 115 name file."""
    import json
    with open(names_path(png)) as f:
        meta = json.load(f)
    idx = read_indexed(png)
    cw, ch = meta["cell"]
    names = meta["names"]
    per_row = idx.shape[1] // cw
    rows = -(-len(names) // per_row) if per_row else 0
    if not per_row or idx.shape[1] % cw or idx.shape[0] < rows * ch:
        raise SystemExit(f"{png}: {idx.shape[1]}x{idx.shape[0]} does not hold "
                         f"{len(names)} cells of {cw}x{ch}")
    if len(set(names)) != len(names):
        raise SystemExit(f"{names_path(png)}: duplicate names")
    return idx, (cw, ch), names


def sheet_cells(idx, cell, names):
    cw, ch = cell
    per_row = idx.shape[1] // cw
    return {n: idx[(k // per_row) * ch:(k // per_row + 1) * ch,
                   (k % per_row) * cw:(k % per_row + 1) * cw] for k, n in enumerate(names)}


def split_variant(name):
    m = re.match(r"^(.*)-v(\d+)$", name)
    return (m.group(1), int(m.group(2)) - 1) if m else (name, 0)


def swatch_window(name, sw, cell):
    """Top left of the swatch window for a cell: stable per base name (crc32), and each
    variant (-v2, -v3) moves on one window, so variants of a piece always differ. A
    `full` cell's window is also moved off the 16 px grid by a hashed 0 to 15 px each way
    (read wrapping): the swatch keeps its blade groups off the window edges, which would
    show as a lattice of quiet rows and columns if every open cell used aligned windows."""
    import zlib
    cw, ch = cell
    nx, ny = sw.shape[1] // cw, sw.shape[0] // ch
    base, k = split_variant(name)
    i = (zlib.crc32(base.encode()) + k) % (nx * ny)
    x, y = (i % nx) * cw, (i // nx) * ch
    if base == "full" and k:
        j = zlib.crc32(name.encode())
        x, y = x + j % cw, y + (j >> 8) % ch
    return x, y


def window(sw, x, y, cell):
    """The cell sized window of the swatch at x, y, wrapping past its edges."""
    cw, ch = cell
    return sw.take(range(y, y + ch), 0, mode="wrap").take(range(x, x + cw), 1, mode="wrap")


def compose(sw, masks, cell, names, stamps=(), literal=()):
    """Piece sheet and shade sheet from a swatch and a mask sheet. Mask encoding: index 0
    is no ground; a pixel on step 0 of any ramp is the shade mask only (the dirt below goes
    one step down, the grass lip, rule 5), not ground; any other opaque pixel is ground.
    A ground pixel on the turf ramp also shifts the swatch pixel by its step minus 4 (U4
    plain, U5 one step up, U3 one down): the tilled bed's two step edge. A mask pixel on
    one of the `literal` ramps (step 0 included) is drawn as itself: the pond's bank,
    ink line, foam and shelf are painted in the water mask (note 116, Water)."""
    out = np.zeros_like(masks)
    shade = np.zeros_like(masks)
    cw, ch = cell
    per_row = masks.shape[1] // cw
    lit = np.array([False] + [r in literal for r in RAMP_OF[1:]])
    step0 = np.array([False] + [s == 0 for s in STEP_OF[1:]]) & ~lit
    for k, n in enumerate(names):
        y, x = (k // per_row) * ch, (k % per_row) * cw
        m = masks[y:y + ch, x:x + cw]
        sx, sy = swatch_window(n, sw, cell)
        win = window(sw, sx, sy, cell)
        ground = (m > 0) & ~step0[m] & ~lit[m]
        out[y:y + ch, x:x + cw][ground] = win[ground]
        out[y:y + ch, x:x + cw][lit[m]] = m[lit[m]]
        for step in range(1, 8):  # a turf mask pixel off step 4 shifts the swatch pixel
            hit = ground & (m == INDEX_OF.get(("turf", step), -1))
            if step != 4 and hit.any():
                cellv = out[y:y + ch, x:x + cw]
                cellv[hit] = shifted(cellv[hit], step - 4)
        shade[y:y + ch, x:x + cw][step0[m]] = m[step0[m]]
    pos = {n: ((k % per_row) * cw, (k // per_row) * ch) for k, n in enumerate(names)}
    cache = {}
    for name, p, sx, sy, shift in stamps:
        if name not in pos:
            raise SystemExit(f"stamp list names cell {name!r}, not in the mask sheet")
        if p not in cache:
            cache[p] = read_indexed(p)
        x, y = pos[name]
        cellv = out[y:y + ch, x:x + cw]  # a view: stamps stay inside their own cell
        paste(cellv, shifted(cache[p], shift), sx, sy)
    return out, shade


def stamp_list(path):
    """Compose stamp lists: px stamp list lines, each led by the cell name and a colon,
    coordinates relative to that cell: `edge-top: tip.png 3 7 0` (grids and steps too)."""
    base = os.path.dirname(os.path.abspath(path))
    out = []
    with open(path) as f:
        for k, line in enumerate(f, 1):
            body = line.split("#")[0].strip()
            if not body:
                continue
            name, sep, rest = body.partition(":")
            if not sep or not rest.strip():
                raise SystemExit(f"{path}:{k}: lines read `cell-name: stamp.png x y [shift]`")
            out += [(name.strip(), *pl) for pl in placement_lines([rest], base, path, k)]
    return out


def cmd_compose(a):
    import json
    import shutil
    sw = read_indexed(a.swatch)
    masks, cell, names = read_sheet(a.masks)
    if sw.shape[0] % cell[1] or sw.shape[1] % cell[0]:
        raise SystemExit(f"{a.swatch}: size is not a multiple of the {cell[0]}x{cell[1]} cell")
    literal = [r for r in (a.literal or "").split(",") if r]
    bad = [r for r in literal if r not in RAMP_OF]
    if bad:
        raise SystemExit(f"--literal: no ramp {', '.join(bad)}")
    out, shade = compose(sw, masks, cell, names, stamp_list(a.stamps) if a.stamps else (),
                         literal)
    write_indexed(out, a.out)
    shutil.copyfile(names_path(a.masks), names_path(a.out))
    print(f"wrote {a.out} and {os.path.basename(names_path(a.out))} ({len(names)} cells)")
    if a.shade_out:
        write_indexed(shade, a.shade_out)
        with open(names_path(a.shade_out), "w") as f:
            json.dump({"cell": list(cell), "names": names}, f, indent=2)
            f.write("\n")
        print(f"wrote {a.shade_out} (shade masks, {int((shade > 0).sum())} pixels)")


# The dual grid rules: one table in art-source/terrain/dualgrid-rules.json, shared with the
# game's terrain painter (note 116).
def load_rules(path=RULES):
    import json
    with open(path) as f:
        r = json.load(f)
    r["pieces"] = {int(k): v for k, v in r["pieces"].items()}
    r["diagonal"]["pieces"] = {int(k): v for k, v in r["diagonal"]["pieces"].items()}
    return r


def diagonal_shape(name, offset, u, v):
    """Ground of a diagonal cell (`diag-...`) at pixel indices u (x), v (y) of its 16 by 16
    piece, cut at 45 degrees through pixel centres (d = v - u, s = u + v). An outer
    corner with offset 0 is a right triangle with 8 px legs (corner-bl d >= 8, corner-tl
    s <= 7) or 7 px legs (corner-tr d <= -9, corner-br s >= 24): a 45 degree band is an
    even 16 px along a row, so its two sides cannot mirror each other. With these every
    45 degree edge, of a band or of a blob, steps exactly 1 px a row across piece seams
    (the first cut, tr d <= -8 and br s >= 23, left a 0 or 2 px step at seams). A
    positive offset grows it along the diagonal by that many pixel diagonals, a negative
    one shrinks it (rules diagonal.offset, per ground type). An inner corner is the exact
    complement of the outer corner of the same name with the opposite offset, a join
    the complement of its across pair with the opposite offset: so a type with offset +o
    under a type with -o fits it exactly, and a 45 degree band of the +o type is 16 + 2o
    px wide along a row ((16 + 2o) / sqrt 2 across)."""
    u, v = np.asarray(u), np.asarray(v)
    d, s = v - u, u + v

    def corner(k, o):
        return {"corner-bl": d >= 8 - o, "corner-tr": d <= -9 + o,
                "corner-tl": s <= 7 + o, "corner-br": s >= 24 - o}[k]
    kind = name[len("diag-"):]
    if kind.startswith("corner-"):
        return corner(kind, offset)
    if kind.startswith("inner-"):
        return ~corner("corner-" + kind[len("inner-"):], -offset)
    if kind == "join-tlbr":
        return ~(corner("corner-tr", -offset) | corner("corner-bl", -offset))
    if kind == "join-trbl":
        return ~(corner("corner-tl", -offset) | corner("corner-br", -offset))
    raise ValueError(f"not a diagonal cell: {name}")


def corner_mask(has, x, y, bits):
    """Corner mask of spot x,y for one ground type; has(cx, cy) says whether a cell has it."""
    return ((bits["tl"] if has(x - 1, y - 1) else 0) | (bits["tr"] if has(x, y - 1) else 0) |
            (bits["bl"] if has(x - 1, y) else 0) | (bits["br"] if has(x, y) else 0))


def choose_piece(has, x, y, rules):
    """(piece names, plain name) for spot x,y, or None for the empty piece. names is the
    diagonal cell (or the across pair for a join) when the note 115 rule asks for it, else
    (plain,); plain is the fallback when a diagonal cell is missing."""
    bits = rules["corner_bits"]
    mask_at = lambda sx, sy: corner_mask(has, sx, sy, bits)  # noqa: E731
    b = mask_at(x, y)
    if not b:
        return None
    plain = rules["pieces"][b]
    dg = rules["diagonal"]
    d = dg["pieces"].get(b)
    if d is None:
        return (plain,), plain

    def run(dx, dy):
        n = 1
        for sgn in (1, -1):
            k = 1
            while mask_at(x + sgn * k * dx, y + sgn * k * dy) == b:
                n += 1
                k += 1
        return n
    dx, dy = d["along"]
    if run(dx, dy) < dg["min_run"]:
        if "across" in d and run(dx, -dy) >= dg["min_run"]:
            return tuple(d["across"]), plain
        return (plain,), plain
    g = dg["guard"]
    if b in g["corners"]:
        for ax, ay in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            s = mask_at(x + ax, y + ay)
            if s in g["straight"] and all(mask_at(x + ax * k, y + ay * k) == s
                                          for k in range(2, g["min_straight_run"] + 1)):
                return (plain,), plain
    return (d["name"],), plain


STRIP_CELLS = {"corner-tl": ((-1, -1),), "corner-tr": ((0, -1),), "corner-bl": ((-1, 0),),
               "corner-br": ((0, 0),), "join-tlbr": ((-1, -1), (0, 0)),
               "join-trbl": ((0, -1), (-1, 0))}


def strip_names(names, has, x, y, ground, rules):
    """Rules diagonal.strip: a diagonal outer corner or join whose own cells of this
    ground are all strip cells (one cell wide along a 45 degree line: no cell of the
    ground beside it, one diagonally) takes the strip cell (name + suffix), cut wider,
    so a one tile diagonal strip of grass is not a thin sliver."""
    st = rules["diagonal"].get("strip", {})
    if ground not in st.get("offset", {}):
        return names

    def strip(cx, cy):
        return (not any(has(cx + ax, cy + ay) for ax, ay in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                and any(has(cx + ax, cy + ay) for ax in (1, -1) for ay in (1, -1)))
    out = []
    for n in names:
        cs = STRIP_CELLS.get(n[len("diag-"):]) if n.startswith("diag-") else None
        if cs and all(strip(x + dx, y + dy) for dx, dy in cs):
            n += st["suffix"]
        out.append(n)
    return tuple(out)


def variant_hash(x, y, salt):
    m = 0xFFFFFFFF
    h = (x * 374761393 + y * 668265263 + salt) & m
    h = ((h ^ (h >> 13)) * 1274126177) & m
    return h ^ (h >> 16)


def string_salt(s):
    h = 0
    for c in s:
        h = (h * 31 + ord(c)) & 0xFFFFFFFF
    return h


def pick_variant(cells, name, x, y, ground, rules):
    opts = [name + suf for suf in rules["variants"]["suffixes"] if name + suf in cells]
    if not opts:
        return None
    if len(opts) >= rules["variants"].get("checker_from", 99):
        opts = opts[(x + y) % 2::2]  # spots side by side never share a variant
    return opts[variant_hash(x, y, string_salt(ground)) % len(opts)]


def read_map(path):
    with open(path) as f:
        rows = [ln.rstrip("\n") for ln in f if ln.strip() and not ln.startswith("#")]
    w = max(len(r) for r in rows)
    return [r.ljust(w, ".") for r in rows]


def recolour_lut(spec):
    """Index map for a {ramp: ramp} recolour, step for step (clamped to the target). A
    value {"shift": n} instead moves that ramp's own steps by n (clamped), as step_lut."""
    lut = np.arange(len(PAL), dtype=np.uint8)
    for src, dst in (spec or {}).items():
        if isinstance(dst, dict):
            lut = step_lut({src: dst})[lut]
            continue
        top = max(k for (r, k) in INDEX_OF if r == dst)
        for i in range(1, len(PAL)):
            if RAMP_OF[i] == src:
                lut[i] = INDEX_OF[(dst, min(top, STEP_OF[i]))]
    return lut


def step_lut(spec):
    """Index map for a per ramp step change: {ramp: {"shift": n}} moves along the ramp
    (clamped), {ramp: {"to": token}} sends every step to one token, and an optional
    "map" {token: token} overrides single steps of that ramp; other ramps stay."""
    lut = np.arange(len(PAL), dtype=np.uint8)
    for i in range(1, len(PAL)):
        rule = spec.get(RAMP_OF[i])
        if rule is None or not isinstance(rule, dict):
            continue
        if TOKENS[i] in rule.get("map", {}):
            lut[i] = TOKEN_INDEX[rule["map"][TOKENS[i]]]
        elif "to" in rule:
            lut[i] = TOKEN_INDEX[rule["to"]]
        elif "shift" in rule:
            top = max(k for (r, k) in INDEX_OF if r == RAMP_OF[i])
            lut[i] = INDEX_OF[(RAMP_OF[i], min(top, max(0, STEP_OF[i] + rule["shift"])))]
    return lut


def hash_grid(x, y, salt):
    """variant_hash over integer arrays (the same numbers, element by element)."""
    m = 0xFFFFFFFF
    h = ((np.asarray(x, np.int64) * 374761393 + np.asarray(y, np.int64) * 668265263
          + salt) & m).astype(np.uint64)
    h = ((h ^ (h >> np.uint64(13))) * np.uint64(1274126177)) & np.uint64(m)
    return h ^ (h >> np.uint64(16))


def zone_noise(w, h, map_id, octaves, res=1):
    """Smooth value noise over a w by h cell map, res samples per tile each way, sampled
    at sample centres ((i + 0.5) / res tiles), seeded by the map id: per octave a lattice
    of hashed values every `size` tiles (sizes under 1 allowed), smoothstep blended,
    weighted and summed. res=1 gives one value per cell centre, res=16 one per pixel."""
    salt = string_salt(map_id)
    fy, fx = np.mgrid[0:h * res, 0:w * res]
    out = np.zeros((h * res, w * res))
    for k, (size, weight) in enumerate(octaves):
        s_ = (salt + k * 977) & 0xFFFFFFFF
        ux, uy = (fx + 0.5) / res / size, (fy + 0.5) / res / size
        ix, iy = np.floor(ux).astype(np.int64), np.floor(uy).astype(np.int64)
        tx, ty = ux - ix, uy - iy
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        lat = lambda a, b: hash_grid(a, b, s_) / 0xFFFFFFFF  # noqa: E731
        top = lat(ix, iy) * (1 - tx) + lat(ix + 1, iy) * tx
        bot = lat(ix, iy + 1) * (1 - tx) + lat(ix + 1, iy + 1) * tx
        out += weight * (top * (1 - ty) + bot * ty)
    return out


BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])


def zone_masks(rows, rules, map_id):
    """{zone type: bool array, one per map pixel}: per pixel noise against the shade
    (below) or sunlit (above) quantile of the noise over the pixels of the map's own `on`
    cells, so the shares hold. Near the threshold an ordered 4 by 4 dither (map pixel
    coordinates) blends in over `dither` of the quantile range, the zone's soft edge. An
    optional `mix` (0 to 1) keeps only that share of the zone's pixels (mix_mask), so the
    zone reads as a part step."""
    z = rules.get("zones")
    if not z:
        return {}
    h, w = len(rows), len(rows[0])
    on = np.array([[z["on"] in rules["letters"].get(rows[cy][cx], []) for cx in range(w)]
                   for cy in range(h)])
    if not on.any():
        return {}
    on = np.kron(on, np.ones((CELL, CELL), bool))
    n = zone_noise(w, h, map_id, z["octaves"], res=CELL)
    yy, xx = np.mgrid[0:h * CELL, 0:w * CELL]
    t = (BAYER4[yy % 4, xx % 4] + 0.5) / 16
    vals = n[on]
    band = z.get("dither", 0.0) / 2
    out = {}
    for name, ty in z["types"].items():
        q = ty["below"] if "below" in ty else ty["above"]
        lo, hi = np.quantile(vals, [max(0, q - band), min(1, q + band)])
        cut = lo + t * (hi - lo)
        out[name] = n < cut if "below" in ty else n > lo + (1 - t) * (hi - lo)
        if "mix" in ty:  # a part step: only that share of the zone's pixels
            out[name] &= mix_mask(n.shape, map_id, z.get("mix_pattern"), on, ty["mix"], t)
    return out


def mix_mask(shape, map_id, pat, on, share, bayer):
    """Pixels kept by a zone's `mix`: without a pattern the Bayer dither (0.5 a
    checkerboard); with zones.mix_pattern a clustered pattern, small value noise (its own
    octaves, seeded by map id + ':mix') plus a per pixel hash jitter (salt + 13, times
    `jitter`, centred), cut at its `share` quantile over the `on` pixels, so the share
    holds but the kept pixels clump in ragged 1 to 4 px groups instead of a screen tone."""
    if not pat:
        return bayer < share
    h, w = shape
    p = zone_noise(w // CELL, h // CELL, map_id + ":mix", pat["octaves"], res=CELL)
    p = p / sum(wt for _, wt in pat["octaves"])
    yy, xx = np.mgrid[0:h, 0:w]
    salt = (string_salt(map_id + ":mix") + 13) & 0xFFFFFFFF
    p = p + pat.get("jitter", 0.0) * (hash_grid(xx, yy, salt) / 0xFFFFFFFF - 0.5)
    return p < np.quantile(p[on], share)


# ---- terrain: field grounds (the pond's free outline, note 116 "Water") --------------
def _box_blur(a, r):
    """Mean over a (2r+1) square, edges replicated (off the map copies the nearest cell)."""
    p = np.pad(a, r, mode="edge").astype(np.float64)
    c = np.cumsum(np.cumsum(np.pad(p, ((1, 0), (1, 0))), 0), 1)
    k = 2 * r + 1
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


def _depth(m, cap=64):
    """Steps from outside a mask, 1 on its rim (octagonal: 4 and 8 neighbour erosions in
    turn); pixels off the image count as the edge pixel (replicated)."""
    d = np.zeros(m.shape, np.int32)
    cur = m.copy()
    for k in range(1, cap + 1):
        d[cur] = k
        p = np.pad(cur, 1, mode="edge")
        nxt = cur & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
        if k % 2 == 0:
            nxt &= p[:-2, :-2] & p[:-2, 2:] & p[2:, :-2] & p[2:, 2:]
        if not nxt.any():
            break
        cur = nxt
    return d


def _voronoi(h, w, spacing, salt, sx=1.0):
    """Cells of points jittered one per spacing square (hash of the square, world pixel
    coordinates): per pixel (dx, dy) to the nearest point and the gap between the nearest
    and second nearest distance (small on a cell border). sx stretches cells sideways."""
    yy, xx = np.mgrid[0:h, 0:w]
    gx, gy = xx // spacing, yy // spacing
    best = np.full((h, w), 1e9)
    second = np.full((h, w), 1e9)
    bdx, bdy = np.zeros((h, w)), np.zeros((h, w))
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            cx, cy = gx + ox, gy + oy
            hv = hash_grid(cx, cy, salt)
            jx = (hv & np.uint64(0xFFFF)).astype(np.float64) / 65535
            jy = ((hv >> np.uint64(16)) & np.uint64(0xFFFF)).astype(np.float64) / 65535
            px_ = (cx + 0.15 + 0.7 * jx) * spacing
            py_ = (cy + 0.15 + 0.7 * jy) * spacing
            dx, dy = (xx + 0.5 - px_) / sx, yy + 0.5 - py_
            dist = np.hypot(dx, dy)
            closer = dist < best
            second = np.where(closer, best, np.minimum(second, dist))
            bdx, bdy = np.where(closer, dx, bdx), np.where(closer, dy, bdy)
            best = np.where(closer, dist, best)
    return bdx, bdy, second - best


def field_mask(rows, ground, spec, letters, map_id):
    """The free outline of a field ground: the cell map of that ground as one pixel per
    map pixel, a box blur of radius `blur` (a straight edge stays on the cell line, a
    corner rounds), plus smooth world noise (zone_noise octaves, seeded by the map id and
    the ground) times `amp`, then cut at 0.5."""
    h, w = len(rows), len(rows[0])
    cells = np.array([[ground in letters.get(rows[cy][cx], []) for cx in range(w)]
                      for cy in range(h)], np.float64)
    cov = _box_blur(np.kron(cells, np.ones((CELL, CELL))), spec.get("blur", 8))
    nz = spec.get("noise", {})
    if nz:
        n = zone_noise(w, h, f"{map_id}:{ground}", nz["octaves"], res=CELL)
        n = n / sum(wt for _, wt in nz["octaves"]) - 0.5
        cov = cov + n * 2 * nz.get("amp", 0.2)
    return cov > 0.5


def _width_map(shape_wh, map_id, key, lo, hi):
    """Per pixel band width from lo to hi by smooth noise (the bands breathe)."""
    w, h = shape_wh
    n = zone_noise(w // CELL, h // CELL, f"{map_id}:{key}", [[1.0, 1.0], [0.4, 0.4]], CELL)
    n = (n - n.min()) / max(1e-9, n.max() - n.min())
    return lo + np.round(n * (hi - lo)).astype(np.int32)


def field_paint(img, rows, ground, spec, letters, map_id, stamp_dir=None):
    """Draw a field ground over img in place (after every piece ground): bank lumps just
    outside its free outline, then from the outline in an ink rim, a shelf of lit pebbles,
    a dotted foam line, the surface with dotted diagonal glint lines, a deep zone, and
    decor stamps scattered on a jittered grid. Every tone is a palette token in spec; all
    hashes and noise are world pixel coordinates, so a painter can draw the same pixels.
    Returns the field mask."""
    T_ = TOKEN_INDEX
    h, w = img.shape
    yy, xx = np.mgrid[0:h, 0:w]
    salt = string_salt(f"{map_id}:{ground}")
    m = field_mask(rows, ground, spec, letters, map_id)
    if not m.any():
        return m
    d_in = _depth(m)
    d_out = _depth(~m)
    cell_letter = np.array([[rows[min(len(rows) - 1, y // CELL)][min(len(rows[0]) - 1, x // CELL)]
                             for x in range(w)] for y in range(h)])

    # bank: rounded lumps lit top left, a dark face just above the water, a contact line
    bk = spec.get("bank")
    if bk:
        bw = _width_map((w, h), map_id, ground + ":bank", *bk["width"])
        no = np.isin(cell_letter, bk.get("none_on", []))
        bank = (~m) & (d_out <= bw) & ~no
        ldx, ldy, gap = _voronoi(h, w, bk["spacing"], salt + 11, sx=bk.get("stretch", 1.3))
        s = -ldx * 0.55 - ldy * 0.65
        tones = [T_[t] for t in bk["tones"]]  # dark to light
        cuts = bk.get("cuts", [-1.6, 0.0, 1.6])
        lvl = np.digitize(s, cuts)
        lvl = np.where(gap < bk.get("crevice", 0.9), 0, lvl)
        img[bank] = np.array(tones)[lvl][bank]
        below = np.zeros_like(m)
        below[:-1] = m[1:]
        img[bank & below] = T_[bk["face"]]
        if "contact" in bk:
            lut = step_lut(bk["contact"])
            c = (~m) & (d_out == bw + 1) & ~no
            img[c] = lut[img[c]]

    # surface: base, deep zone, dotted diagonal glints (x + 2y on a period, noise gated)
    sf = spec["surface"]
    img[m] = T_[sf["base"]]
    n1 = zone_noise(w // CELL, h // CELL, f"{map_id}:{ground}:glint", sf["noise"], CELL)
    n1 = n1 / sum(wt for _, wt in sf["noise"])
    dp = spec.get("deep")
    if dp:
        nd = zone_noise(w // CELL, h // CELL, f"{map_id}:{ground}:deep", [[2.0, 1.0], [0.5, 0.3]],
                        CELL) / 1.3
        t = (BAYER4[yy % 4, xx % 4] + 0.5) / 16
        deep = m & (d_in + nd * dp.get("wobble", 8) + (t - 0.5) * dp.get("dither", 4) > dp["from"])
        img[deep] = T_[dp["base"]]
    else:
        deep = np.zeros_like(m)

    # shallows: the bottom seen through clear water (version 7's look), a band in from the
    # rim of muted stones with water between them, thinning out into the open water: each
    # stone (a Voronoi cell) shows whole or not by its hash against a cover that falls with
    # depth, so the bottom breaks up in clumps, not a checker; no outlines, only tone
    shal = np.zeros_like(m)
    sl = spec.get("shallows")
    if sl:
        slw = _width_map((w, h), map_id, ground + ":shallows", *sl["width"])
        shal = m & (d_in >= 2) & (d_in <= 1 + slw)
        t = (d_in - 2) / np.maximum(1, slw)  # 0 at the rim, toward 1 at the open water
        sp_, sx_ = sl["spacing"], sl.get("stretch", 1.3)
        ldx, ldy, gap = _voronoi(h, w, sp_, salt + 23, sx=sx_)
        cx_ = np.floor((xx + 0.5 - ldx * sx_) / sp_)  # the stone's own square
        cy_ = np.floor((yy + 0.5 - ldy) / sp_)
        hv = hash_grid(cx_, cy_, salt + 29)
        pick = hv % np.uint64(100)  # dark, pale or plain stone
        vis = ((hv >> np.uint64(8)) % np.uint64(100)).astype(np.float64) / 100
        cover = np.clip((1 - t) * sl.get("solid", 1.4), 0, sl.get("max", 0.85))
        bottom = shal & (vis < cover) & (gap >= sl.get("gap", 0.5))
        st = sl["tones"]
        tone = np.where(t < sl.get("near", 0.25), T_[st["near"]], T_[st["far"]])
        tone = np.where(pick < sl.get("dark", 30), T_[st["dark"]], tone)
        tone = np.where(pick >= 100 - sl.get("light", 15), T_[st["pale"]], tone)
        # a lit top left pixel or two on each stone, the water's light on the bottom
        s_ = -ldx * 0.55 - ldy * 0.65
        tone = np.where((s_ > sl.get("lit", 1.2)) & (pick >= sl.get("dark", 30)),
                        T_[st["lit"]], tone)
        img[bottom] = tone[bottom]
        fe = sl.get("edge")  # the drop off: a broken light line just past the band
        if fe:
            edge = m & (d_in == 2 + slw) & ((xx + yy) % fe.get("every", 3) != 0)
            img[edge] = T_[fe["tone"]]

    per = sf["period"]
    line = (xx + 2 * yy) % per
    for ln in sf["lines"]:
        on = m & (line == ln["phase"] % per)
        if not ln.get("over_shallows"):
            on &= ~shal
        if "above" in ln:
            on &= n1 > ln["above"]
        if "below" in ln:
            on &= n1 < ln["below"]
        if "every" in ln:
            on &= (hash_grid(xx, yy, salt + 7) % np.uint64(ln["every"])) == 0
        tone = np.where(deep, T_[ln.get("deep", ln["tone"])], T_[ln["tone"]])
        img[on] = tone[on]

    # rim: ink, then the shelf of lit pebbles, then the dotted foam line
    sh = spec.get("shelf")
    sw = _width_map((w, h), map_id, ground + ":shelf", *sh["width"]) if sh else 0
    if sh:
        shelf = m & (d_in >= 2) & (d_in <= 1 + sw)
        ldx, ldy, gap = _voronoi(h, w, sh["spacing"], salt + 23, sx=sh.get("stretch", 1.2))
        s = -ldx * 0.55 - ldy * 0.65
        tn = sh["tones"]
        tone = np.where(s > sh.get("lit", 0.8), T_[tn["lit"]], T_[tn["body"]])
        tone = np.where(s < sh.get("shade", -1.4), T_[tn["shade"]], tone)
        tone = np.where(gap < sh.get("crevice", 0.8), T_[tn["crevice"]], tone)
        glint = (s > sh.get("glint", 2.0)) & (
            hash_grid(xx // 2, yy // 2, salt + 5) % np.uint64(3) == 0)
        tone = np.where(glint, T_[tn["glint"]], tone)
        img[shelf] = tone[shelf]
        fm = spec.get("foam")
        if fm:
            foam = m & (d_in == 2 + sw) & ((xx + yy) % fm.get("every", 3) != 0)
            img[foam] = T_[fm["tone"]]
    ink = spec.get("ink")
    if ink:
        rim = m & (d_in == 1)
        above = np.ones_like(m)
        above[1:] = m[:-1]
        left = np.ones_like(m)
        left[:, 1:] = m[:, :-1]
        img[rim] = T_[ink["other"]]
        img[rim & ~(above & left)] = T_[ink["top"]]
        if "shadow" in ink:  # the bank's own shadow one more row down on the top edges
            top2 = np.zeros_like(m)
            top2[1:] = rim[:-1] & ~above[:-1]
            img[top2 & m & (d_in == 2)] = T_[ink["shadow"]]

    # decor: one stamp at most per jittered grid square, wholly in deep enough water
    if stamp_dir and spec.get("decor"):
        dc = spec["decor"]
        sp = dc["spacing"]
        stamps = []
        for name in dc["stamps"]:
            st = read_indexed(os.path.join(stamp_dir, name))
            stamps.append(st)
            if dc.get("flip"):
                stamps.append(st[:, ::-1])
        for gy in range(-1, h // sp + 1):
            for gx in range(-1, w // sp + 1):
                hv = int(hash_grid(gx, gy, salt + 31))
                if (hv & 0xFF) / 255 > dc.get("chance", 0.5):
                    continue
                st = stamps[(hv >> 8) % len(stamps)]
                sh_, sw_ = st.shape
                x0 = gx * sp + ((hv >> 16) & 0xFF) * max(1, sp - sw_) // 256
                y0 = gy * sp + ((hv >> 24) & 0xFF) * max(1, sp - sh_) // 256
                if x0 < 0 or y0 < 0 or x0 + sw_ + 1 > w or y0 + sh_ + 1 > h:
                    continue
                if (d_in[y0:y0 + sh_ + 1, x0:x0 + sw_ + 1] < dc.get("min_depth", 8)).any():
                    continue
                if "shadow" in dc:
                    sm = np.zeros((sh_ + 1, sw_ + 1), bool)
                    sm[1:, 1:] = st > 0
                    reg = img[y0:y0 + sh_ + 1, x0:x0 + sw_ + 1]
                    reg[sm] = T_[dc["shadow"]]
                reg = img[y0:y0 + sh_, x0:x0 + sw_]
                reg[st > 0] = st[st > 0]
    return m


def dualgrid(rows, sheets, rules, order, shades=None, map_id="map"):
    """Index image of a ground map: the base type's full piece at every spot, then each
    type in order, piece by corner mask, half a tile up and left (one extra row and
    column of spots). sheets: type to {name: cell array}. shades: type to {name: shade
    cell}; before a type with a shade sheet is drawn, the pixels under its shade cells go
    one step down (rules lip.step_down, the grass lip). Zone types (rules zones) are pixels
    picked by noise (zone_masks), a recolour of what is beneath on the zone's ramp only.
    Returns (image, warnings)."""
    h, w = len(rows), len(rows[0])
    letters = rules["letters"]
    base = rules["base"]
    zones = rules.get("zones", {})
    zmasks = zone_masks(rows, rules, map_id) if any(
        g in zones.get("types", {}) for g in order) else {}
    # Field grounds (rules field) are not drawn by pieces: their cells first take the
    # `under` letter's grounds, then the field is painted over everything (field_paint).
    fields = [g for g in order if g in rules.get("field", {})]
    field_rows = rows
    for g in fields:
        under = rules["field"][g].get("under", ".")
        rows = ["".join(under if g in letters.get(c, []) else c for c in r) for r in rows]
    shades = shades or {}
    down = step_lut(rules.get("lip", {}).get("step_down", {}))
    img = np.zeros((h * CELL, w * CELL), np.uint8)
    warn = {}

    def put(cell, x, y, lut, recolour=False):
        for dy in range(CELL):
            ty = y * CELL - CELL // 2 + dy
            if 0 <= ty < img.shape[0]:
                for dx in range(CELL):
                    tx = x * CELL - CELL // 2 + dx
                    if 0 <= tx < img.shape[1] and cell[dy, dx]:
                        img[ty, tx] = lut[img[ty, tx]] if recolour else lut[cell[dy, dx]]

    for ground in order:
        if ground in fields:
            continue
        zone = zones.get("types", {}).get(ground)
        if zone is not None:  # a per pixel recolour of what is beneath, on its ramp only
            if ground in zmasks:
                lut = step_lut({zone["ramp"]: {"shift": zone["shift"]}})
                img[zmasks[ground]] = lut[img[zmasks[ground]]]
            continue
        cells = sheets.get(ground)
        lut = recolour_lut(rules.get("recolour", {}).get(ground))
        if ground == base:
            has = lambda cx, cy: True  # noqa: E731  (under every cell)
        else:
            def has(cx, cy, g=ground):
                cx, cy = min(w - 1, max(0, cx)), min(h - 1, max(0, cy))
                return g in letters.get(rows[cy][cx], [])
        if not any(has(cx, cy) for cy in range(h) for cx in range(w)):
            continue
        if cells is None:
            warn[f"no sheet for {ground}; skipped"] = 1
            continue
        placed = []
        for y in range(h + 1):
            for x in range(w + 1):
                got = choose_piece(has, x, y, rules)
                if got is None:
                    continue
                suf = rules["diagonal"].get("strip", {}).get("suffix")
                names = [pick_variant(cells, n, x, y, ground, rules) or (
                         suf and n.endswith(suf) and
                         pick_variant(cells, n[:-len(suf)], x, y, ground, rules)) or None
                         for n in strip_names(got[0], has, x, y, ground, rules)]
                if None in names and got[0] != (got[1],):
                    names = [pick_variant(cells, got[1], x, y, ground, rules)]
                if None in names:
                    key = f"{ground}: no cell {got[1]!r}; skipped"
                    warn[key] = warn.get(key, 0) + 1
                    continue
                placed += [(name, x, y) for name in names]
        shade = shades.get(ground)
        if shade is not None:  # the lip first, under every piece of this type
            for name, x, y in placed:
                if name in shade:
                    put(shade[name], x, y, down, recolour=True)
        for name, x, y in placed:
            put(cells[name], x, y, lut)
    for g in fields:
        field_paint(img, field_rows, g, rules["field"][g], letters, map_id,
                    os.path.join(ROOT, "art-source", "stamps"))
    for g, spec in rules.get("decor", {}).items():
        if isinstance(spec, dict) and g in order:
            decor_paint(img, field_rows, g, spec, letters, map_id,
                        os.path.join(ROOT, "art-source", "stamps"))
    return img, [f"{k} ({n} spots)" for k, n in warn.items()]


def decor_paint(img, rows, ground, spec, letters, map_id, stamp_dir):
    """Scatter decor stamps (wildflower clumps) over a piece ground in place, after every
    ground is drawn: one stamp at most per `spacing` square of world pixels, kept with
    `chance` by the square's hash (salt: string hash of map id + ':' + ground + ':decor'),
    the stamp picked by weight, flipped by a hash bit if `flip`, placed anywhere in the
    square, and only where every pixel of it lies at least `min_depth` pixels inside that
    ground's cells (off edges, paths and water). Stamps are final tones (drawn after the
    recolour and the zones), so a painter draws the same pixels from the same hashes."""
    h, w = img.shape
    salt = string_salt(f"{map_id}:{ground}:decor")
    cells = np.array([[ground in letters.get(c, []) for c in r] for r in rows], bool)
    depth = _depth(np.kron(cells, np.ones((CELL, CELL), bool)))
    stamps, weights = [], []
    for name, wt in spec["stamps"].items():
        st = read_indexed(os.path.join(stamp_dir, name))
        stamps.append(st)
        weights.append(wt)
    cum = np.cumsum(weights) / sum(weights)
    sp = spec["spacing"]
    for gy in range(h // sp + 1):
        for gx in range(w // sp + 1):
            hv = int(hash_grid(gx, gy, salt))
            if (hv & 0xFF) / 255 > spec.get("chance", 0.5):
                continue
            st = stamps[int(np.searchsorted(cum, ((hv >> 8) & 0xFF) / 256, side="right"))]
            if spec.get("flip") and hv >> 31 & 1:
                st = st[:, ::-1]
            sh_, sw_ = st.shape
            x0 = gx * sp + ((hv >> 16) & 0xFF) * sp // 256
            y0 = gy * sp + ((hv >> 24) & 0x7F) * sp // 128
            if x0 + sw_ > w or y0 + sh_ > h:
                continue
            if (depth[y0:y0 + sh_, x0:x0 + sw_] < spec.get("min_depth", 6)).any():
                continue
            reg = img[y0:y0 + sh_, x0:x0 + sw_]
            reg[st > 0] = st[st > 0]


def cmd_dualgrid(a):
    rules = load_rules(a.rules)
    sheets = {}
    for spec in a.sheet or []:
        ground, _, png = spec.partition("=")
        idx, cell, names = read_sheet(png)
        if tuple(cell) != (CELL, CELL):
            raise SystemExit(f"{png}: dual grid pieces are {CELL}x{CELL}")
        sheets[ground] = sheet_cells(idx, cell, names)
    shades = {}
    for spec in a.shade or []:
        ground, _, png = spec.partition("=")
        shades[ground] = sheet_cells(*read_sheet(png))
    order = a.order.split(",") if a.order else rules["order"]
    if rules["base"] not in order:
        order = [rules["base"]] + order
    map_id = a.map_id or os.path.splitext(os.path.basename(a.map))[0]
    img, warns = dualgrid(read_map(a.map), sheets, rules, order, shades, map_id)
    for wmsg in warns:
        print(f"warning: {wmsg}")
    zoom(to_rgba(img), a.zoom).save(a.out)
    print(f"wrote {a.out} ({img.shape[1]}x{img.shape[0]} at {a.zoom}x)")


def terrain_selftest(d):
    """Synthetic checks for wrap, compose and dualgrid in the temp dir d."""
    import json
    rng = np.random.default_rng(7)
    turf = [INDEX_OF[("turf", s)] for s in range(2, 6)]
    sw = rng.choice(turf, (64, 64)).astype(np.uint8)
    assert seam_report(sw)[1] < SEAM_LIMIT, "random noise should wrap"
    grad = np.repeat(np.array([turf[k // 16] for k in range(64)], np.uint8)[None], 64, 0)
    assert seam_report(grad)[1] > SEAM_LIMIT, "a hard band edge should be a seam"
    # compose: two cells, a full mask and a top edge with a step 0 shade row under it
    g, s0 = INDEX_OF[("turf", 4)], INDEX_OF[("turf", 0)]
    masks = np.zeros((16, 48), np.uint8)
    masks[:, 0:16] = g
    masks[0:8, 16:32] = g
    masks[8, 16:32] = s0
    masks[:, 32:48] = g
    names = ["full", "edge-top", "full-v2"]
    out, shade = compose(sw, masks, (16, 16), names)
    sx, sy = swatch_window("full", sw, (16, 16))
    assert np.array_equal(out[:, 0:16], sw[sy:sy + 16, sx:sx + 16]), "full is not the window"
    assert (out[8:, 16:32] == 0).all() and (out[:8, 16:32] > 0).all(), "edge mask not applied"
    assert (shade[8, 16:32] == s0).all() and (shade > 0).sum() == 16, "shade row wrong"
    assert swatch_window("full-v2", sw, (16, 16)) != (sx, sy), "variants share a window"
    wx, wy = swatch_window("full-v3", sw, (16, 16))
    assert (wx % 16, wy % 16) != (0, 0), "full variants sit off the 16 px grid"
    assert np.array_equal(window(sw, 60, 2, (16, 16))[:, 4], sw[2:18, 0]), "window wraps"
    vrules = load_rules()
    fulls = {"full" + v: 0 for v in vrules["variants"]["suffixes"]}
    pick = {(x, y): pick_variant(fulls, "full", x, y, "grass", vrules)
            for y in range(12) for x in range(12)}
    assert all(pick[(x, y)] != pick[(x + 1, y)] and pick[(x, y)] != pick[(x, y + 1)]
               for y in range(11) for x in range(11)), "side by side spots share a variant"
    assert len(set(pick.values())) == 8, "every variant gets used"
    few = {"edge-top": 0, "edge-top-v2": 0, "edge-top-v3": 0}
    assert len({pick_variant(few, "edge-top", x, 0, "grass", vrules) for x in range(30)}) == 3
    st = np.zeros((2, 2), np.uint8)
    st[0, 0] = INDEX_OF[("turf", 6)]
    stp = os.path.join(d, "tip.png")
    write_indexed(st, stp)
    lst = os.path.join(d, "c.list")
    with open(lst, "w") as f:
        f.write("edge-top: tip.png 3 9 0\nfull: tip.png 15 15 1  # clipped to its cell\n")
    out2, _ = compose(sw, masks, (16, 16), names, stamp_list(lst))
    assert out2[9, 19] == INDEX_OF[("turf", 6)] and out2[15, 15] == INDEX_OF[("turf", 7)]
    assert np.array_equal(out2[:, 16], out[:, 16]), "a stamp leaked into the next cell"
    # dualgrid: the corner rule and the diagonal rule
    rules = load_rules()

    def pieces(rows, want=True):  # want=False: the other ground type's view
        hh, ww = len(rows), len(rows[0])
        has = lambda cx, cy: (rows[min(hh - 1, max(0, cy))][min(ww - 1, max(0, cx))] == "p") == want  # noqa: E731
        return {(x, y): (choose_piece(has, x, y, rules) or ((None,), None))[0][0]
                for y in range(hh + 1) for x in range(ww + 1)}
    lone = pieces(["...", ".p.", "..."])
    assert lone[(1, 1)] == "corner-br" and lone[(2, 2)] == "corner-tl"
    diag = pieces(["p.....", ".p....", "..p...", "...p..", "....p.", "......"])
    assert diag[(2, 2)] == "diag-join-tlbr" and diag[(3, 2)] == "diag-corner-bl"
    path45 = ["p.....", ".p....", "..p...", "...p..", "....p.", "......"]
    grass = lambda cx, cy: path45[min(5, max(0, cy))][min(5, max(0, cx))] != "p"  # noqa: E731
    assert choose_piece(grass, 2, 2, rules)[0] == ("diag-corner-tr", "diag-corner-bl"), \
        "a join across another type's diagonal draws the complement pair"
    assert pieces(path45, False)[(3, 2)] == "diag-inner-bl"
    short = pieces(["......", ".p....", "..p...", "......"])
    assert short[(2, 2)] == "join-tlbr", "a run of 2 stays plain"
    plaza = pieces(["......", ".ppp..", ".ppp..", ".ppp..", "......"])
    assert plaza[(1, 1)] == "corner-br" and plaza[(2, 1)] == "edge-bottom"
    stair = pieces(["p.....", "pp....", "ppp...", "pppp..", "ppppp.", "ppppp.", "ppppp."])
    assert stair[(3, 2)] == "diag-corner-bl" and stair[(3, 3)] == "diag-inner-tr"
    assert stair[(5, 4)] == "corner-bl", "a corner on a straight edge of 2 stays round"
    assert pieces(["p.....", "pp....", "ppp...", "pppp..", "ppppp.", "ppppp.", "ppppp."],
                  False)[(5, 4)] == "inner-bl", "the guard holds for both ground types"
    # diagonal geometry: complements across types with opposite offsets, band widths
    vv, uu = np.mgrid[0:16, 0:16]
    for o in (0, 3):
        for k in ("bl", "tr", "tl", "br"):
            assert np.array_equal(diagonal_shape("diag-inner-" + k, -o, uu, vv),
                                  ~diagonal_shape("diag-corner-" + k, o, uu, vv))
        assert np.array_equal(diagonal_shape("diag-join-tlbr", o, uu, vv), ~(
            diagonal_shape("diag-corner-tr", -o, uu, vv) |
            diagonal_shape("diag-corner-bl", -o, uu, vv))), "join is its across pair's gap"
    # every 45 degree edge, of a 1 wide path or a blob, either way, offset 0, +3 or -3,
    # steps exactly 1 px a row across piece seams; a band is 16 + 2o px along a row
    sq = {}
    for b_, n_ in rules["pieces"].items():
        c = np.zeros((16, 16), bool)
        for bit, (yy, xx) in (("tl", (0, 0)), ("tr", (0, 8)), ("bl", (8, 0)), ("br", (8, 8))):
            if b_ & rules["corner_bits"][bit]:
                c[yy:yy + 8, xx:xx + 8] = True
        sq[n_] = c
    nn = 12
    maps45 = {k_: ["".join("p" if f(x, y) else "." for x in range(nn)) for y in range(nn)]
              for k_, f in (("d1", lambda x, y: x == y), ("d2", lambda x, y: x == nn - 1 - y),
                            ("b1", lambda x, y: y >= x), ("b2", lambda x, y: x + y >= nn - 1),
                            ("b3", lambda x, y: y <= x), ("b4", lambda x, y: x + y <= nn - 1))}
    for o in (0, 3, -3):
        cs = dict(sq, **{dd["name"]: diagonal_shape(dd["name"], o, uu, vv)
                         for dd in rules["diagonal"]["pieces"].values()})
        cs = {k_: v_.astype(np.uint8) * pcol_ for k_, v_ in cs.items()
              for pcol_ in [INDEX_OF[("dirt", 3)]]}
        for k_, m_ in maps45.items():
            im_, _ = dualgrid(m_, {"earth": {"full": np.ones((16, 16), np.uint8)},
                                   "path": cs}, rules, ["earth", "path"])
            sub = im_[56:-56] > 1  # rows away from the map ends, full width
            first = np.flatnonzero(np.diff(sub[0].astype(int)))
            for r_ in range(sub.shape[0] - 1):
                a_, b_ = (np.flatnonzero(np.diff(sub[q].astype(int))) for q in (r_, r_ + 1))
                ok = len(a_) == len(b_) == len(first) and len(set((b_ - a_).tolist())) == 1
                assert ok and abs(int(b_[0] - a_[0])) == 1, \
                    f"45 degree edge not a clean staircase ({k_}, offset {o}, row {r_})"
            if k_[0] == "d":
                assert first[1] - first[0] == 16 + 2 * o, (k_, o, first)
    off = rules["diagonal"]["offset"]
    assert off["grass"] == -off["path"] == -off["tilled"] == -off["water"], \
        "grass gives what the others take"
    oo = rules["order"]
    assert oo.index("tilled") < oo.index("water") < oo.index("grass"), \
        "water over the dirt grounds, under the grass fringe"
    assert rules["letters"]["~"] == ["water"]
    # strip cells: a one tile diagonal strip of grass between paths is cut at the strip
    # offset (wider), a single 45 degree path through grass keeps its width; both ways
    so = rules["diagonal"]["strip"]["offset"]["grass"]
    suf = rules["diagonal"]["strip"]["suffix"]
    gcs = dict(sq, **{dd["name"]: diagonal_shape(dd["name"], off["grass"], uu, vv)
                      for dd in rules["diagonal"]["pieces"].values()})
    gcs.update({n_ + suf: diagonal_shape(n_, so, uu, vv) for n_ in gcs
                if n_.startswith("diag-corner-") or n_.startswith("diag-join-")})
    gcs = {k_: v_.astype(np.uint8) * INDEX_OF[("turf", 4)] for k_, v_ in gcs.items()}
    glift = recolour_lut(rules.get("recolour", {}).get("grass"))  # the grass recolour (turf to meadow)
    for flip in (False, True):
        for k_, (strip_, want_) in {"strip": (True, 16 + 2 * so),
                                    "path": (False, 16 - 2 * off["grass"])}.items():
            def gc(x, y):
                d_ = (nn - 1 - x if flip else x) - y
                return d_ == 0 if strip_ else d_ != 0
            m_ = ["".join("g" if gc(x, y) else ("p" if strip_ and abs(
                (nn - 1 - x if flip else x) - y) == 1 else "g" if strip_ else "p")
                for x in range(nn)) for y in range(nn)]
            im_, _ = dualgrid(m_, {"earth": {"full": np.ones((16, 16), np.uint8)},
                                   "grass": gcs}, rules, ["earth", "grass"])
            sub = im_[56:-56, 40:-40] == glift[INDEX_OF[("turf", 4)]]
            for r_ in range(sub.shape[0]):
                runs = np.flatnonzero(np.diff(sub[r_].astype(int)))
                assert want_ in np.diff(runs).tolist(), (k_, flip, r_, runs, want_)
    # a full render with flat pieces: base under everything, path cells in path colour
    pcol, ecol = INDEX_OF[("dirt", 3)], INDEX_OF[("earth", 0)]
    flat = {n: np.full((16, 16), pcol, np.uint8) for n in rules["pieces"].values()}
    for b, n in rules["pieces"].items():  # quadrants: set where the corner is path
        c = np.zeros((16, 16), np.uint8)
        for bit, (yy, xx) in (("tl", (0, 0)), ("tr", (0, 8)), ("bl", (8, 0)), ("br", (8, 8))):
            if b & rules["corner_bits"][bit]:
                c[yy:yy + 8, xx:xx + 8] = pcol
        flat[n] = c
    img, warns = dualgrid(["..p", "..p", "ppp"], {"earth": {"full": np.full((16, 16), ecol,
                          np.uint8)}, "path": flat}, rules, ["earth", "path"])
    assert img[4, 4] == ecol and img[4, 36] == pcol and img[40, 4] == pcol, "placement"
    assert img[20, 20] == ecol and not warns, f"placement or warnings {warns}"
    mp = os.path.join(d, "m.txt")
    with open(mp, "w") as f:
        f.write("ggp\nwtp\n")
    for ground, cells in (("earth", {"full": flat["full"]}), ("path", flat)):
        sheet = np.concatenate(list(cells.values()), axis=1)
        write_indexed(sheet, os.path.join(d, f"{ground}.png"))
        with open(os.path.join(d, f"{ground}.json"), "w") as f:
            json.dump({"cell": [16, 16], "names": list(cells)}, f)
    sheets = {g_: sheet_cells(*read_sheet(os.path.join(d, f"{g_}.png")))
              for g_ in ("earth", "path")}
    _, warns = dualgrid(read_map(mp), sheets, rules, rules["order"])
    assert any("no sheet for grass" in w_ for w_ in warns), warns
    # field ground: the pond's free outline is not the cell grid, the same per map id,
    # and a straight edge stays near its cell line
    if "water" in rules.get("field", {}):
        fs = rules["field"]["water"]
        rows_ = ["gggggggg"] * 2 + ["gg~~~~gg"] * 4 + ["gggggggg"] * 2
        m1 = field_mask(rows_, "water", fs, rules["letters"], "selftest")
        m2 = field_mask(rows_, "water", fs, rules["letters"], "selftest")
        grid = np.kron(np.array([[c == "~" for c in r] for r in rows_]), np.ones((16, 16), bool))
        assert (m1 == m2).all(), "field outline not stable"
        assert (m1 != grid).sum() > 100, "field outline follows the grid"
        assert m1[64, 64] and not m1[8, 8], "field outline lost the pond"
    # compose: a turf mask pixel off step 4 shifts the swatch pixel (the bed's soft edge)
    soil = [INDEX_OF[("soil", k)] for k in range(5)]
    sw2 = np.full((16, 16), soil[2], np.uint8)
    m2 = np.full((16, 16), g, np.uint8)
    m2[0, :] = INDEX_OF[("turf", 6)]
    m2[1, :] = INDEX_OF[("turf", 5)]
    m2[2, :] = INDEX_OF[("turf", 3)]
    o2, _ = compose(sw2, m2, (16, 16), ["full"])
    assert list(o2[:4, 0]) == [soil[4], soil[3], soil[1], soil[2]], "mask step shift"
    # compose --literal: mask pixels on listed ramps are drawn as themselves (step 0 too,
    # so the pond's X0 ink is not a shade pixel), other ramps keep their meaning
    m3 = np.full((16, 16), g, np.uint8)
    m3[0, 0], m3[0, 1], m3[0, 2] = TOKEN_INDEX["X0"], TOKEN_INDEX["D3"], s0
    o3, sh3 = compose(sw2, m3, (16, 16), ["full"], literal=("water", "dirt"))
    assert (o3[0, 0], o3[0, 1], o3[0, 2], o3[5, 5]) == (TOKEN_INDEX["X0"], TOKEN_INDEX["D3"],
                                                        0, soil[2]), "literal pixels"
    assert sh3[0, 2] == s0 and sh3[0, 0] == 0, "literal step 0 is not shade"
    # step_lut: shifts clamp on the ramp, `to` sends a ramp to one token
    lut = step_lut(rules["lip"]["step_down"])
    assert lut[INDEX_OF[("dirt", 3)]] == INDEX_OF[("dirt", 2)]
    assert lut[INDEX_OF[("dirt", 2)]] == TOKEN_INDEX["S4"], "map overrides one step"
    assert lut[INDEX_OF[("turf", 0)]] == INDEX_OF[("turf", 0)], "clamped at step 0"
    assert lut[INDEX_OF[("earth", 1)]] == TOKEN_INDEX["S4"], "earth grain goes with D2"
    assert lut[INDEX_OF[("track", 2)]] == TOKEN_INDEX["Y0"], "path drops to field earth"
    assert lut[INDEX_OF[("leaf", 3)]] == INDEX_OF[("leaf", 3)], "other ramps stay"
    # tone zones: noise is stable per map id, the quantiles give the shares, grass only
    n1, n2 = zone_noise(20, 12, "farm", [[8, 1.0]]), zone_noise(20, 12, "farm", [[8, 1.0]])
    assert np.array_equal(n1, n2) and not np.array_equal(n1, zone_noise(20, 12, "town",
                                                                        [[8, 1.0]]))
    assert np.abs(np.diff(n1, axis=1)).max() < 0.2, "noise should be smooth"
    assert np.allclose(zone_noise(20, 12, "farm", [[8, 1.0]], res=16)[8::16, 8::16], n1,
                       atol=0.02), "per pixel noise matches the cell centre noise"
    assert hash_grid(np.array([-3, 5]), np.array([7, -2]), 99).tolist() == [
        variant_hash(-3, 7, 99), variant_hash(5, -2, 99)], "hash_grid is variant_hash"
    zmap = ["g" * 20] * 10 + ["p" * 20] * 2
    zm = zone_masks(zmap, rules, "farm")
    gpx = zm["shade"][:160]
    st = rules["zones"]["types"]["shade"]
    want = st["below"] * st.get("mix", 1.0)  # the share, thinned by a part step mix
    want_sun = 1 - rules["zones"]["types"]["sunlit"]["above"]
    assert abs(gpx.mean() - want) <= 0.03 and abs(zm["sunlit"][:160].mean() - want_sun) <= \
        0.03, (gpx.mean(), zm["sunlit"][:160].mean())
    if "mix_pattern" in rules["zones"]:  # clumped, not a checkerboard: a kept pixel often
        g = gpx[:, :-1] & gpx[:, 1:]      # has a kept neighbour beside it
        assert g.sum() > 0.25 * gpx.sum(), "mix pattern should clump"
    assert recolour_lut({"turf": {"shift": 1}})[INDEX_OF[("turf", 3)]] == \
        INDEX_OF[("turf", 4)], "a recolour shift moves the ramp's own steps"
    assert recolour_lut({"turf": "meadow"})[INDEX_OF[("turf", 6)]] == \
        INDEX_OF[("meadow", 6)], "a ramp to ramp recolour keeps the step"
    for zt in rules["zones"]["types"].values():  # zones shift the ramp grass is drawn on
        assert RAMP_OF[glift[INDEX_OF[("turf", 3)]]] == zt["ramp"], (zt, "grass recolour")
    assert not (zm["shade"] & zm["sunlit"]).any()
    cells = gpx.reshape(10, 16, 20, 16).mean(axis=(1, 3))
    assert ((cells > 0.05) & (cells < 0.95)).sum() >= 8, "zone edges cut through cells"
    assert 0.01 < zm["shade"][:160][(cells.repeat(16, 0).repeat(16, 1) > 0.3) & (
        cells.repeat(16, 0).repeat(16, 1) < 0.7)].mean() < 0.99, "dithered edge"
    # dualgrid: the lip under a grass piece, then a zone recolour on turf pixels only
    ecell = np.full((16, 16), INDEX_OF[("dirt", 2)], np.uint8)
    gfull = np.full((16, 16), INDEX_OF[("turf", 3)], np.uint8)
    gcells = {n_: np.where(flat[n_] > 0, INDEX_OF[("turf", 3)], 0).astype(np.uint8)
              for n_ in flat}
    gcells["full"] = gfull
    shade = {n_: np.zeros((16, 16), np.uint8) for n_ in gcells}
    shade["edge-top"][8:10, :] = s0  # the two rows under a grass top half
    rows2 = ["ggg", "eee", "eee"]
    img, warns = dualgrid(rows2, {"earth": {"full": ecell}, "grass": gcells},
                          rules, ["earth", "grass"], {"grass": shade})
    assert img[17, 24] == TOKEN_INDEX["S4"] and img[18, 24] == INDEX_OF[("dirt", 2)], \
        "the lip goes one step down under the grass edge"
    assert img[4, 4] == glift[INDEX_OF[("turf", 3)]] and not warns, warns
    zramp = rules["zones"]["types"]["shade"]["ramp"]  # the ramp the grass is drawn on
    zr = dict(rules, zones=dict(rules["zones"], types={"shade": {"below": 0.9, "ramp":
                                zramp, "shift": -1}}))
    img2, _ = dualgrid(rows2, {"earth": {"full": ecell}, "grass": gcells}, zr,
                       ["earth", "grass", "shade"], {"grass": shade}, "m")
    zy, zx = np.argwhere(zone_masks(rows2, zr, "m")["shade"][:8])[0]
    assert img2[zy, zx] == glift[INDEX_OF[("turf", 2)]], "shade steps grass down"
    assert img2[40, 40] == INDEX_OF[("dirt", 2)], "a zone leaves other ramps alone"
    return ("wrap, compose (masks, shade, stamps, variants, step shifts) and dualgrid "
            "(corner and diagonal rules, lip, tone zones, field outline)")


def cmd_new(a):
    write_indexed(np.zeros((a.h, a.w), np.uint8), a.png)
    print(f"wrote empty {a.w}x{a.h} {a.png}")


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("txt", help="print an image as a text grid")
    s.add_argument("png")
    s.add_argument("--region", help="x,y,w,h")
    s.set_defaults(f=cmd_txt)
    s = sub.add_parser("png", help="write a text grid back to an indexed PNG "
                       "(a region view patches into the existing PNG)")
    s.add_argument("txt")
    s.add_argument("png")
    s.set_defaults(f=cmd_png)
    s = sub.add_parser("selftest", help="check the txt/png round trip")
    s.set_defaults(f=cmd_selftest)
    s = sub.add_parser("lint", help="palette, ramp shares, dark and bright share, outline")
    s.add_argument("png")
    s.add_argument("--show", action="store_true", help="list outline violation positions")
    s.add_argument("--strict", action="store_true", help="exit 1 on outline violations "
                   "(palette drift always exits 1)")
    s.add_argument("--group", action="append", help="ramps that are one material for the "
                   "outline check, e.g. leaf,emerald (repeatable; adds to palette/materials.txt)")
    s.add_argument("--no-materials", action="store_true", help="ignore palette/materials.txt")
    s.set_defaults(f=cmd_lint)
    s = sub.add_parser("repalette", help="rewrite PNGs with the current palette (indices "
                       "unchanged); fixes an older palette, refuses real drift")
    s.add_argument("png", nargs="+")
    s.set_defaults(f=cmd_repalette)
    s = sub.add_parser("check-all", help="lint every PNG under objects/, stamps/, terrain/ and the "
                       "palette lock; exit 1 on a palette fault")
    s.add_argument("--strict", action="store_true", help="also fail on outline violations")
    s.add_argument("--group", action="append", help="extra material group (repeatable)")
    s.add_argument("--no-materials", action="store_true", help="ignore palette/materials.txt")
    s.set_defaults(f=cmd_check_all)
    s = sub.add_parser("render", help="zoomed PNG, optionally on a flat ramp tone")
    s.add_argument("png")
    s.add_argument("--zoom", type=int, default=4)
    s.add_argument("--bg", help="ramp[:step], e.g. grass or grass:2 (default step 3)")
    s.add_argument("--out")
    s.add_argument("--palette", help="a palette variant, e.g. home (palette/elderglen-home.gpl)")
    s.set_defaults(f=cmd_render)
    s = sub.add_parser("compare", help="side by side with a reference, plus stats")
    s.add_argument("png")
    s.add_argument("ref")
    s.add_argument("--zoom", type=int, default=4)
    s.add_argument("--bg", default="grass")
    s.add_argument("--out", help="must be under docs/reference/stardew/screenshots/")
    s.add_argument("--region", help="x,y,w,h: crop both before zooming (use --zoom 8 or more)")
    s.set_defaults(f=cmd_compare)
    s = sub.add_parser("stamp", help="paste a stamp (index 0 skipped); or --list a file")
    s.add_argument("stamp", nargs="?")
    s.add_argument("target")
    s.add_argument("x", type=int, nargs="?", default=0)
    s.add_argument("y", type=int, nargs="?", default=0)
    s.add_argument("--shift", type=int, default=0, help="move every pixel N steps on its ramp")
    s.add_argument("--list", help="placement file, one per line: stamp.png x y [shift]; "
                   "append 'nx dx ny dy' for a grid or 'step n dx dy' for n placements "
                   "each dx,dy on (diagonals)")
    s.add_argument("--pixel", action="store_true", help="with --mass and --list: shift each "
                   "pixel by the zone under it, not the stamp centre (shade bands on walls)")
    s.add_argument("--clip", action="store_true", help="with --mass: also drop stamp pixels "
                   "outside the mass or on a zone of another ramp (hard edges: roof line, wall)")
    s.add_argument("--mass", help="mass map PNG: each placement adds the shift of the zone "
                   "under the stamp's centre and is skipped where the map is transparent")
    s.set_defaults(f=cmd_stamp)
    s = sub.add_parser("outline", help="set edge pixels (touching transparency) to step 0")
    s.add_argument("png")
    s.add_argument("--ramp", help="only this ramp, e.g. leaf")
    s.add_argument("--all", action="store_true", help="also step 1 edge pixels")
    s.set_defaults(f=cmd_outline)
    s = sub.add_parser("recolour", help="map steps to other steps (L6=E1,L5=E0) in a "
                       "region or mass zone")
    s.add_argument("png")
    s.add_argument("map", help="comma separated token pairs, e.g. L6=E1,L5=E0")
    s.add_argument("--region", help="x,y,w,h (default the whole image)")
    s.add_argument("--mass", help="mass map PNG: only where it is opaque, or in --zone")
    s.add_argument("--zone", help="with --mass: zone tokens, e.g. L6,L5")
    s.set_defaults(f=cmd_recolour)
    s = sub.add_parser("wrap", help="terrain: check a swatch tiles seamlessly (seam "
                       "contrast per wrap edge) and write a 3 by 3 preview")
    s.add_argument("png")
    s.add_argument("--tile", type=int, default=CELL, help="window size every window must "
                   "tile with (default 16)")
    s.add_argument("--out", help="preview path (default <png>-wrap-<zoom>x.png)")
    s.add_argument("--zoom", type=int, default=4)
    s.set_defaults(f=cmd_wrap)
    s = sub.add_parser("compose", help="terrain: swatch clipped by each mask cell, plus "
                       "stamps, to a piece sheet (name file copied)")
    s.add_argument("swatch")
    s.add_argument("masks", help="mask sheet with a name file beside it; index 0 no ground, "
                   "step 0 of any ramp shade mask only, any other opaque pixel ground")
    s.add_argument("out")
    s.add_argument("--stamps", help="list file: `cell-name: stamp.png x y [shift]` "
                   "(px stamp list lines, cell relative)")
    s.add_argument("--shade-out", help="also write the shade mask sheet (step 0 pixels)")
    s.add_argument("--literal", help="comma separated ramps whose mask pixels are drawn "
                   "as themselves, step 0 included (the pond bank: water,stone,dirt,earth)")
    s.set_defaults(f=cmd_compose)
    s = sub.add_parser("dualgrid", help="terrain: a text map of ground letters to a dual "
                       "grid preview (rules in art-source/terrain/dualgrid-rules.json)")
    s.add_argument("map")
    s.add_argument("out")
    s.add_argument("--sheet", action="append", help="type=pieces.png (repeatable), e.g. "
                   "path=terrain/path-spring.png")
    s.add_argument("--shade", action="append", help="type=shade.png (repeatable): the lip "
                   "drawn one step down before that type, e.g. grass=terrain/"
                   "terrain-grass-shade-spring.png")
    s.add_argument("--map-id", help="seed for the tone zone noise (default the map file "
                   "name without extension)")
    s.add_argument("--order", help="draw order, comma separated (default from the rules)")
    s.add_argument("--rules", default=RULES)
    s.add_argument("--zoom", type=int, default=4)
    s.set_defaults(f=cmd_dualgrid)
    s = sub.add_parser("new", help="write an empty (transparent) indexed PNG")
    s.add_argument("png")
    s.add_argument("w", type=int)
    s.add_argument("h", type=int)
    s.set_defaults(f=cmd_new)
    a = p.parse_args()
    if a.cmd == "stamp" and a.list and a.stamp and not a.target:
        a.target = a.stamp
    a.f(a)


if __name__ == "__main__":
    main()
