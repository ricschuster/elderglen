"""coop-deluxe-seed: the deluxe coop (note 137, F2d), the third coop tier, grown from the big coop.

Writes objects/coop-deluxe.png and objects/coop-deluxe-winter.png (96 by 100), the same size,
anchor and door spot as the base and big coops, so the game's footprint and door tile hold.
Proposal 2: "the deluxe with a dovecote gable and the feeder chute". The big coop as drawn by
its F2h hand round (read with `git show` at BASE, so a rerun gives the same picture) is the
body: the front gable house under oak shingles, the nest box lean-to, door, peg, window, hatch.
The deluxe adds what makes it the grandest of the three while staying a hen house:
- A dovecote on the nest box wing: a small limewashed box between oak corner posts, standing on
  the lean-to roof, with two tiers of pigeonholes over oak landing ledges, a grey dove on a
  ledge, its own little front gable in oak shingle with a carved bargeboard, an apex drop and a
  round vent (the family's), and an iron hen weathervane on the apex. It gives the tier its own
  silhouette: a third gable rising at the right.
- A feeder in the left bay: a boxed oak hopper with a lidded top hung under the wall plate, a
  boxed oak chute down the wall, and an oak trough with grain on the plinth at its foot.
Light from the upper left, as the cottage. Roof colours the same all year (note 137 proposal
3); winter: snow as shape on the dovecote roof, ledges, hopper lid and trough, on the big
coop's winter picture.

Footprint 6 by 3 tiles: the bottom 48 rows (52 to 99), anchor bottom centre (48, 99). Door
opening x 17 to 31, rows 63 to 95 (door tile (1, 2)), doorstep rows 96 to 99, as the base.
Numbers in objects/coop-deluxe-spec.json.

Structure pass only (F2d); a shape pass, review and hand draw round follow, then the PNGs are
the source. Run from art-source/:  python3 objects/coop-deluxe-seed.py
(refuses to overwrite once FROZEN, --force)
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

FROZEN = False
BASE = "3412b1c1"           # the F2h big coop commit
I = px.INDEX_OF
for _s in (".png", "-winter.png"):
    if FROZEN and os.path.exists(os.path.join(HERE, "coop-deluxe" + _s)) and "--force" not in sys.argv:
        sys.exit(f"coop-deluxe{_s} exists; it is the source now (use --force to reseed)")


def c(ramp, s):
    return I[(ramp, s)]


def base(name):
    blob = subprocess.run(["git", "show", f"{BASE}:art-source/objects/{name}"], cwd=HERE,
                          check=True, capture_output=True).stdout
    with tempfile.NamedTemporaryFile(suffix=".png") as f:
        f.write(blob)
        f.flush()
        return px.read_indexed(f.name)


O = c("timber", 0)          # the warm dark outline the coop uses
V = c("void", 0)
IRON = c("silver", 1)

# ---------------------------------------------------------------- dovecote geometry
DX0, DX1 = 80, 94           # the dovecote body's outer columns (outline included)
DY0, DY1 = 41, 62           # body rows: under the eave to the sole plate
APX, APY = 87, 32           # its gable's apex (rake underside)
EL, ER = 78, 95             # its eave ends
ROOF_D = 5                  # how far its roof planes rise behind the bargeboard
TIER_A = (45, 48)           # pigeonhole top row, ledge row
TIER_B = (52, 55)
HOLES_A = (83, 86, 89)      # each hole 2 wide
HOLES_B = (83, 86)
DOVE = (89, 53)
# ---------------------------------------------------------------- feeder geometry
HOP = (5, 14, 64, 70)       # hopper lid x0, x1, lid row, taper row
CHUTE = (9, 10, 71, 88)
TROUGH = (4, 15, 88, 94)


def rake(x):
    return APY + abs(x - APX)


def put(idx, x, y, v):
    if 0 <= x < idx.shape[1] and 0 <= y < idx.shape[0]:
        idx[y, x] = v


SNOW = {I[k] for k in I if k[0] == "lawn"}


def is_snow(v):
    return v in SNOW


def dovecote(idx, winter):
    # cast shadow on the lean-to roof under the sole plate, falling right (light upper left)
    for x in range(DX0 + 1, DX1 + 2):
        for y in (DY1 + 1, DY1 + 2):
            cur = idx[y, x]
            if not cur:
                continue
            put(idx, x, y, c("lawn", 3) if winter and is_snow(cur) else c("timber", 1))
    # body
    for y in range(DY0, DY1 + 1):
        for x in range(DX0, DX1 + 1):
            if x in (DX0, DX1):
                v = O
            elif x == DX0 + 1:
                v = c("siding", 5) if y > DY0 + 1 else c("siding", 3)
            elif x == DX1 - 1:
                v = c("siding", 2)
            elif y == DY0:
                v = c("limewash", 1)        # the eave's shadow line
            elif y == DY0 + 1:
                v = c("limewash", 3)
            elif x >= DX1 - 3:
                v = c("limewash", 4)        # shade by the right post
            else:
                v = c("limewash", 5)
            idx[y, x] = v
    for x in range(DX0, DX1 + 1):         # the sole plate
        idx[DY1, x] = O if x in (DX0, DX1) else (c("siding", 4) if x < DX1 - 3 else c("siding", 3))
    idx[DY1 - 1, DX0 + 2:DX1 - 1] = c("siding", 5)
    # pigeonholes over ledges
    for (top, ledge), holes in ((TIER_A, HOLES_A), (TIER_B, HOLES_B)):
        for hx in holes:
            for y in range(top, ledge):
                for x in (hx, hx + 1):
                    idx[y, x] = c("siding", 1) if y == top else V
        for x in range(DX0 + 2, DX1 - 1):
            idx[ledge, x] = c("lawn", 7) if winter else c("timber", 3)
            idx[ledge + 1, x] = c("timber", 1)
            if winter:
                idx[ledge - 1, x] = idx[ledge - 1, x] if idx[ledge - 1, x] == V else c("lawn", 6)
        idx[ledge, DX0 + 2] = c("timber", 2)
        idx[ledge + 2, DX0 + 3:DX1 - 1] = c("limewash", 3)   # soft shade under the ledge
    # a grey dove on the lower ledge
    dx, dy = DOVE
    for (x, y, v) in ((dx + 2, dy - 1, c("silver", 3)), (dx + 3, dy - 1, c("silver", 3)),
                      (dx + 4, dy - 1, c("siding", 4)), (dx, dy, c("silver", 1)),
                      (dx + 1, dy, c("silver", 2)), (dx + 2, dy, c("silver", 3)),
                      (dx + 3, dy, c("silver", 2)), (dx + 1, dy + 1, c("silver", 1)),
                      (dx + 2, dy + 1, c("silver", 1))):
        idx[y, x] = v
    # the gable roof: planes behind, bargeboard on the rake, gable infill under it
    for x in range(EL, ER + 1):
        r = rake(x)
        top = r - 2 - ROOF_D
        for y in range(top, r - 1):
            d = (y - top) / ROOF_D            # 0 by the ridge, 1 by the bargeboard
            v = c("timber", 3) if d < 0.3 else (c("timber", 2) if d < 0.75 else c("timber", 1))
            if (x + (y - top) * 2) % 4 == 0 and 0 < y - top < ROOF_D:
                v = c("timber", 1)            # shingle joints
            if winter:
                v = c("lawn", 7) if d < 0.4 else (c("lawn", 6) if d < 0.75 else v)
                if d >= 0.75 and (x % 3 == 0):
                    v = c("lawn", 5)
            idx[y, x] = v
        put(idx, x, top - 1, O)
        idx[r - 1, x] = c("siding", 5)        # bargeboard, lit edge
        idx[r, x] = c("siding", 3) if x <= APX else c("siding", 2)
        put(idx, x, r + 1, O if x in (EL, ER) or not (DX0 < x < DX1) else c("limewash", 1))
        if DX0 < x < DX1:
            for y in range(r + 2, DY0):
                idx[y, x] = c("limewash", 5) if x < DX1 - 3 else c("limewash", 4)
    for x in (EL, ER):                        # outline the eave ends
        idx[rake(x) - 1:rake(x) + 2, x] = O
    for y in range(rake(APX) - 2 - ROOF_D, rake(APX) - 1):
        idx[y, APX] = c("siding", 4)          # the ridge line over the apex
    # apex drop and the family's round vent
    idx[APY + 1, APX] = c("siding", 3)
    idx[APY + 2, APX] = c("siding", 2)
    vx, vy = APX, APY + 5
    for (x, y) in ((vx - 1, vy - 1), (vx + 1, vy - 1), (vx - 1, vy + 1), (vx + 1, vy + 1)):
        idx[y, x] = c("siding", 2)
    for (x, y) in ((vx, vy - 1), (vx - 1, vy), (vx + 1, vy), (vx, vy + 1)):
        idx[y, x] = c("siding", 4)
    idx[vy, vx] = V
    # iron hen weathervane on the apex
    ty = rake(APX) - 2 - ROOF_D - 1
    for y in range(ty - 7, ty):
        idx[y, APX] = IRON
    idx[ty - 1, APX - 1:APX + 2] = IRON                 # collar
    idx[ty - 4, APX - 3:APX + 4] = IRON                 # the arrow
    idx[ty - 4, APX + 3] = V
    idx[ty - 5, APX + 2] = IRON
    idx[ty - 3, APX + 2] = IRON
    idx[ty - 5, APX - 3] = IRON
    for (x, y) in ((1, -12), (2, -12), (0, -11), (1, -11), (2, -11), (3, -11),
                   (-3, -10), (-2, -10), (-1, -10), (0, -10), (1, -10), (2, -10),
                   (-3, -9), (-1, -9), (0, -9), (1, -9), (-1, -8), (0, -8)):
        idx[ty + y, APX + x] = V                        # the hen
    idx[ty - 12, APX + 2] = c("cloth", 3)               # a red comb
    if winter:
        for x in range(EL + 1, ER):           # a snow lip on the bargeboard
            idx[rake(x) - 1, x] = c("lawn", 6) if x % 4 else c("siding", 5)


def feeder(idx, winter):
    x0, x1, y0, ty = HOP
    # the lid: a little pitched lid, wider than the box, lit on the left slope
    mid = (x0 + x1) / 2
    for x in range(x0, x1 + 1):
        top = y0 - 4 + int(abs(x - mid))
        idx[top - 1, x] = O
        for y in range(top, y0 + 2):
            if y == y0 + 1:
                v = O if x in (x0, x1) else c("siding", 2)
            elif y == top:
                v = (c("lawn", 7) if winter else (c("siding", 5) if x <= mid else c("siding", 3)))
            else:
                v = c("siding", 4) if x <= mid else c("siding", 2)
            idx[y, x] = v
    # the box: oak boards, a step in from the lid each side
    for y in range(y0 + 2, ty):
        for x in range(x0 + 1, x1):
            if x in (x0 + 1, x1 - 1):
                v = O
            elif x == x0 + 2:
                v = c("siding", 4)
            elif x == x1 - 2:
                v = c("siding", 2)
            elif x in (x0 + 4, x0 + 6):
                v = c("siding", 2)            # board joints
            else:
                v = c("siding", 3)
            idx[y, x] = v
    idx[y0 + 2, x0 + 2:x1 - 1] = c("siding", 1)   # shadow under the lid
    # the taper into the chute
    for x in range(x0 + 2, x1 - 1):
        idx[ty, x] = O if x in (x0 + 2, x1 - 2) else c("siding", 2)
    # the boxed chute
    cx0, cx1, cy0, cy1 = CHUTE
    for y in range(cy0, cy1 + 1):
        idx[y, cx0 - 1] = O
        idx[y, cx0] = c("siding", 4)
        for x in range(cx0 + 1, cx1):
            idx[y, x] = c("siding", 3)
        idx[y, cx1] = c("siding", 2)
        idx[y, cx1 + 1] = O
        if idx[y, cx1 + 2] in (c("limewash", 5), c("limewash", 4)):
            idx[y, cx1 + 2] = c("limewash", 3)   # its shadow on the wall
    for y in (cy0 + 4, cy0 + 9):
        idx[y, cx0:cx1 + 1] = c("siding", 1)     # strap bands
        idx[y + 1, cx0 + 1:cx1] = c("siding", 4)
    # the trough on the plinth
    tx0, tx1, ty0, ty1 = TROUGH
    for x in range(tx0, tx1 + 1):
        for y in range(ty0, ty1 + 1):
            if x in (tx0, tx1) or y == ty1:
                v = O
            elif y == ty0:
                v = c("lawn", 7) if winter else c("siding", 5)
            elif y == ty0 + 1:
                v = (c("lawn", 6) if winter else c("thatch", 5)) if tx0 + 1 < x < tx1 - 1 \
                    else c("siding", 4)
            elif y == ty1 - 1:
                v = c("siding", 1)
            else:
                v = c("siding", 3) if x < tx1 - 2 else c("siding", 2)
            idx[y, x] = v
    idx[ty0 - 1, tx0 + 1:tx1] = O               # the rim's top edge
    for x in range(cx0, cx1 + 1):                # the chute drops into the trough
        idx[ty0 - 1, x] = c("siding", 3)
        idx[ty0, x] = c("siding", 3) if x < cx1 else c("siding", 2)
    if not winter:
        for x in (tx0 + 3, tx0 + 6, tx1 - 3):
            idx[ty0 + 1, x] = c("thatch", 6)    # grain glints
        for x in range(tx0 + 1, tx1 + 2):        # a little ground shadow to the right
            put(idx, x, ty1 + 1, idx[ty1 + 1, x] if not idx[ty1 + 1, x] else c("soil", 2))


def build(winter):
    idx = base("coop-big-winter.png" if winter else "coop-big.png").copy()
    dovecote(idx, winter)
    feeder(idx, winter)
    return idx


if __name__ == "__main__":
    for winter, name in ((False, "coop-deluxe.png"), (True, "coop-deluxe-winter.png")):
        px.write_indexed(build(winter), os.path.join(HERE, name))
        print("wrote", os.path.join("objects", name))
