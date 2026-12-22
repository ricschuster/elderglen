"""W2b (note 136): check every hung piece on the eight Brimmer maps against the wall it hangs on.

    python3 art-source/interiors/brimmer/check_hung.py

A hung piece is a built-in whose foot cell is the bottom row of a top wall face, or one with a lift (windows,
wall lamps, paintings). From the rooms picker's real cells (`dump-rooms.ts`, as `review_v3a.py`) it finds the
continuous run of bottom row face cells the piece hangs on (a room's top wall; a passage gap, doorway, void, cap or
the front face of a partition end breaks the run) and flags:

    (a) a piece column that is not on a room's top wall face;
    (b) fewer than 2 face columns between the piece and either end of its run (1 where the end meets a passage opening, W4) (rounded corners and rims), or a
        piece column where the vault cap drops below the picture's top (the curve);
    (c) its picture box (opaque pixels) overlapping a standing piece's picture box;
    (d) another hung piece in the same or an adjacent column on the same wall (touching `timber-window` pieces
        are a window run, W ruling 2, and pass);
    (e) a `bface-window` strip cell (a painted window, set by column for the lintel behind a hung window) on a
        bottom face row with no window hung on it: strips go by column, so a stray shows in every plain room and
        passage of that column.

A `brimmer-table-lamp` (W4) is neither: it must stand with its foot inside exactly one standing piece's picture
box and overlap no other standing or hung piece (f).

Prints one line per flag and a total; exits 1 when there are flags.
"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TS = 16
MAPS = ["general-store", "smithy", "hatter", "sawmill", "inn", "burrow-gardener", "burrow-retired", "burrow-young",
        "fisher-hut", "fisher-loft", "forest-farmstead"]


def mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def face(cells, x, y):
    """The face of cell (x, y) as (row, drops) or None."""
    v = cells.get(f"{x},{y}")
    f = v and v.get("face")
    return (f["row"], f["drops"]) if f else None


def box(pic, x, foot, lift, flip):
    """The opaque pixel box of a built-in's picture in map pixels (x0, y0, x1, y1), exclusive ends."""
    bb = pic.getchannel("A").getbbox() or (0, 0, 0, 0)
    if flip:
        bb = (pic.width - bb[2], bb[1], pic.width - bb[0], bb[3])
    ox, oy = x * TS, (foot + 1) * TS - pic.height - lift
    return (ox + bb[0], oy + bb[1], ox + bb[2], oy + bb[3])


def hung_pieces(data, plan, pics):
    """Split a map's built-ins into hung, standing and table lamps (W4), each (index, name, x, foot, lift, cols, box)."""
    hung, standing, lamps = [], [], []
    for i, b in enumerate(plan["builtins"]):
        name, x, foot = b[:3]
        lift = b[3] if len(b) > 3 else 0
        flip = len(b) > 4 and b[4] == 1
        pic = pics[name if name.startswith("int-") else "int-brimmer-" + name]
        cols = range(x, x + (pic.width + TS - 1) // TS)
        f = face(data["cells"], x, foot)
        item = (i, name, x, foot, lift, cols, box(pic, x, foot, lift, flip))
        if name == "loft-ladder":  # stands on the floor and fills the wall up to its hatch (note 142 N1a)
            standing.append(item)
        elif name.startswith("brimmer-table-lamp"):
            lamps.append(item)
        else:
            (hung if lift or (f and f[0] == 2) else standing).append(item)
    return hung, standing, lamps


def run_of(data, plan, x, y):
    """The continuous run of bottom row face columns at row y through column x, within one room's top wall."""
    cells = data["cells"]

    def wall(c):
        f = face(cells, c, y)
        return f is not None and f[0] == 2 and any(r["rect"][1] - 1 == y and r["rect"][0] <= c <= r["rect"][2]
                                                   for r in plan["rooms"])

    if not wall(x):
        return None
    a = b = x
    while wall(a - 1):
        a -= 1
    while wall(b + 1):
        b += 1
    return a, b


def check(m, data, plan, pics):
    flags = []
    hung, standing, lamps = hung_pieces(data, plan, pics)
    for i, name, x, foot, lift, cols, bx in lamps:  # W4: a table lamp stands on one furniture top and touches nothing else
        tag = f"{m}: {name} x{x} y{foot}"
        cx, by = (bx[0] + bx[2]) // 2, bx[3] - 1  # the middle of the foot
        under = [s for s in standing if s[6][0] <= cx < s[6][2] and s[6][1] <= by < s[6][3]]
        if len(under) != 1:
            flags.append(f"{tag} (f) foot at ({cx}, {by}) is on {len(under)} furniture pieces, not one")
        for _, sname, sx, sfoot, *_r, sb in standing:
            if (sname, sx, sfoot) not in {(u[1], u[2], u[3]) for u in under}:
                if bx[0] < sb[2] and sb[0] < bx[2] and bx[1] < sb[3] and sb[1] < bx[3]:
                    flags.append(f"{tag} (f) overlaps {sname} x{sx} y{sfoot}, not the piece it stands on")
        for _, hname, hx, _hf, _hl, _hc, hb in hung:
            if bx[0] < hb[2] and hb[0] < bx[2] and bx[1] < hb[3] and hb[1] < bx[3]:
                flags.append(f"{tag} (f) overlaps hung {hname} x{hx}")
    for i, name, x, foot, lift, cols, bx in hung:
        tag = f"{m}: {name} x{x} y{foot}"
        runs = [run_of(data, plan, c, foot) for c in cols]
        if any(r is None for r in runs) or len(set(runs)) > 1:
            flags.append(f"{tag} (a) not on a room's top wall face")
        else:
            a, b = runs[0]
            left, right = cols[0] - a, b - cols[-1]

            def open_end(c):  # a run end that meets a passage opening has no rounded corner (W4)
                return any(r["rect"][0] <= c <= r["rect"][2] and r["rect"][1] <= foot <= r["rect"][3]
                           for r in plan["passages"])

            if left < (1 if open_end(a - 1) else 2) or right < (1 if open_end(b + 1) else 2):
                flags.append(f"{tag} (b) run x{a} to x{b}: {left} column(s) left, {right} right")
            top = bx[1] - (foot - 2) * TS  # px below the top of the 3 row face
            for c in cols:
                f = face(data["cells"], c, foot - 2)
                if f and f[1]:
                    px = range(max(bx[0], c * TS), min(bx[2], (c + 1) * TS))
                    if any(f[1][p - c * TS] > top for p in px):
                        flags.append(f"{tag} (b) the vault cap curves into the picture at x{c}")
                        break
        for _, sname, sx, sfoot, *_r, sb in standing:
            if bx[0] < sb[2] and sb[0] < bx[2] and bx[1] < sb[3] and sb[1] < bx[3]:
                flags.append(f"{tag} (c) overlaps {sname} x{sx} y{sfoot}")
        for j, oname, ox, ofoot, _l, ocols, _b in hung:
            run = name.startswith("timber-window") and oname.startswith("timber-window")  # a window run (ruling 2)
            if j > i and ofoot == foot and ocols[0] <= cols[-1] + 1 and cols[0] <= ocols[-1] + 1 and not run:
                flags.append(f"{tag} (d) next to {oname} x{ox}")
    wins = {(c, h[3]) for h in hung if "window" in h[1] for c in h[5]}
    for key, v in data["cells"].items():
        f = v.get("face")
        if not f or f["row"] != 2 or f["cover"]:
            continue
        x, y = map(int, key.split(","))
        if not f["strip"].startswith("bface-"):  # timber faces: `tface-window` is a painted shop window of its own
            continue
        if f["strip"] == "bface-window" and (x, y) not in wins:
            flags.append(f"{m}: x{x} y{y} (e) window strip with no window")
    return flags


def main():
    v3a = mod("rv3a", os.path.join(HERE, "review_v3a.py"))
    v3a.MAPS = MAPS
    pics = v3a.load_v2().pictures()
    plans = json.load(open(os.path.join(ROOT, "src", "content", "interior-rooms.json")))["maps"]
    total = 0
    for m, data in v3a.dumps().items():
        for line in check(m, data, plans[m], pics):
            print(line)
            total += 1
    print(f"total flags: {total}")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
