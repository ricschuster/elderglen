# Fence leftovers patch (style target v8, note 99 "Fence leftovers (2026-11-30)").
#
# ONE-OFF PATCH, already applied. objects/fence-post.png, fence-post-v2.png and
# fence-rail.png are the source (the seed objects/legacy/fence-seed.py is frozen). This
# script edits those PNGs in place from their state after the fence fix (the P to M remap);
# it does not regenerate anything from the seed. It is kept only as a record of what
# changed. Rerunning it would lift the posts a second time, so it refuses unless the posts
# still have their old lit side rim (M1 down column 5).
#
#   python3 objects/legacy/fence-leftovers-patch.py
#
# 1. Posts (body cols 4 to 11): the lit side rim goes (col 5 two steps up, cols 6 to 8 one
#    step up), so the outline stays on the silhouette and the shade side keeps one M1 rim.
#    Hand marks (knot, chip) are lifted with their column, so they keep their shape.
# 2. Cut top: the top face is lit M4 across, the row under it a step darker than the body,
#    so the cut edge reads.
# 3. Rail (visible cols 4 to 11 between two posts): the even vertical grain marks and the
#    two lit nail dots are replaced by one knot on the upper rail, horizontal streaks of
#    different length and place on both rails, and a single nail on the lower rail.
import os
import sys

A = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(A, "tools"))
import px  # noqa: E402

OBJ = os.path.join(A, "objects")


def c(tok):
    return px.INDEX_OF[("timber", int(tok[1:]))]


def tok(i):
    return px.TOKENS[i]


def step(i):
    return px.STEP_OF[i]


def put(img, y, x0, row):
    for k, t in enumerate(row.split()):
        img[y, x0 + k] = c(t)


SHIFT = {5: 2, 6: 1, 7: 1, 8: 1}  # body columns lifted; 9 and 10 (shade side) kept

for name, cap in [
    ("fence-post", [(1, 5, "M0 M4 M4 M4 M0"), (2, 4, "M0 M4 M4 M4 M4 M3 M0")]),
    ("fence-post-v2", [(1, 6, "M0 M4 M4 M4 M0"), (2, 5, "M0 M3 M4 M4 M4 M4 M0")]),
]:
    path = os.path.join(OBJ, name + ".png")
    img = px.read_indexed(path)
    if sum(tok(img[y, 5]) == "M1" for y in range(4, 22)) < 12:
        sys.exit(f"{name}: lit side rim already gone; already patched?")
    out = img.copy()
    for y in range(4, 23):
        lift = SHIFT if y < 22 else {5: 1, 6: 1, 7: 1, 8: 1}
        for x, s in lift.items():
            out[y, x] = c("M%d" % min(4, step(img[y, x]) + s))
    for y, x0, row in cap:
        put(out, y, x0, row)
    put(out, 3, 4, "M0 M2 M2 M2 M2 M1 M1 M0")
    px.write_indexed(out, path)
    print("wrote", path)

path = os.path.join(OBJ, "fence-rail.png")
img = px.read_indexed(path)
put(img, 6, 4, "M4 M4 M4 M4 M3 M4 M4 M4")
put(img, 7, 4, "M3 M2 M2 M3 M3 M2 M3 M3")
put(img, 8, 4, "M2 M2 M2 M2 M1 M0 M1 M2")
put(img, 9, 4, "M1 M1 M1 M1 M1 M1 M1 M1")
put(img, 15, 4, "M4 M4 M3 M4 M4 M4 M4 M4")
put(img, 16, 4, "M3 M1 M3 M3 M2 M2 M2 M3")
put(img, 17, 4, "M2 M2 M2 M2 M2 M1 M2 M2")
put(img, 18, 4, "M1 M1 M1 M1 M1 M1 M1 M1")
px.write_indexed(img, path)
print("wrote", path)
