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


def to_rgba(idx):
    pal = np.array([(*c, 255) for c in PAL], np.uint8)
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
    print(f"selftest ok: {len(PAL)} palette entries, txt/png round trip byte identical, "
          "list placements and palette drift checked")


# ---- lint ---------------------------------------------------------------------------
def boundary_violations(idx, groups=()):
    """Edge pixels that are not step 0 or 1. groups: lists of ramp names that count as one
    material (leaf and emerald), so a seam between them is not an edge."""
    h, w = idx.shape
    pad = np.zeros((h + 2, w + 2), np.int32)
    pad[1:-1, 1:-1] = idx
    names = [r[0] for r in RAMPS]
    alias = {n: n for n in names}
    for g in groups:
        for n in g:
            alias[n] = g[0]
    ramp_id = np.array([-1] + [names.index(alias[RAMP_OF[i]]) for i in range(1, len(PAL))])
    rid = ramp_id[pad]
    centre = rid[1:-1, 1:-1]
    edge_t = np.zeros((h, w), bool)
    edge_o = np.zeros((h, w), bool)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        n = rid[1 + dy:h + 1 + dy, 1 + dx:w + 1 + dx]
        edge_t |= n == -1
        edge_o |= (n != -1) & (n != centre)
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
    """Lints every source PNG under objects/ and stamps/ (renders and objects/legacy/
    skipped) and the .gpl against the lock; exit 1 on any palette fault, or with
    --strict on any outline violation."""
    groups = lint_groups(a)
    bad = 0
    for f in lock_drift():
        print(f"palette: {f}")
        bad += 1
    files = []
    for sub in ("objects", "stamps"):
        d = os.path.join(ROOT, "art-source", sub)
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


def composite(idx, bg):
    rgba = to_rgba(idx)
    if bg:
        base = background(bg, idx.shape[1], idx.shape[0])
        base[idx > 0] = rgba[idx > 0]
        return base
    return rgba


def zoom(arr, z):
    img = Image.fromarray(arr)
    return img.resize((img.width * z, img.height * z), Image.NEAREST)


def cmd_render(a):
    idx = read_indexed(a.png)
    out = a.out or os.path.splitext(a.png)[0] + f"-{a.zoom}x.png"
    zoom(composite(idx, a.bg), a.zoom).save(out)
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
    base = os.path.dirname(os.path.abspath(list_path))
    out = []
    with open(list_path) as f:
        for k, line in enumerate(f, 1):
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
    s = sub.add_parser("check-all", help="lint every PNG under objects/ and stamps/ and the "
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
