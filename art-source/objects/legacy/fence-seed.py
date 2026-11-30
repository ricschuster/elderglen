# Fence seed (style target v8, note 99): the structure pass of objects/fence-post.png and
# objects/fence-rail.png, moved from the style basics fence panel (make_basics.py,
# panel_fence) onto the shared palette's `post` ramp. A one character grid per pixel
# (digit = post step, '.' transparent) turned into px text. Run once
# (python3 objects/legacy/fence-seed.py post.txt rail.txt, then px png); the PNGs are the
# source from then on and are not rewritten from here.
#
# Both pieces are 16 by 24 and tile aligned: the post stands on x 4 to 11 of its tile, its
# foot on the bottom row; a rail joins two posts side by side, drawn at the left post's
# tile x + 8, under the posts (rails first, posts over them, as in the panel).
import sys

W, H = 16, 24
# Rule 8: round things are lit in a band, dark rims both sides, the light band just off
# centre (to the left, light from the top left). Rule 3: P0 is the outline.
POST = """
..0000..
.034430.
03444320
01222210
01232210
01232210
01232210
01242210
01242210
01232110
01232110
01232210
01222210
01232210
01232210
01232210
01231210
01231210
01232210
01232210
01222210
01222110
01121110
00000000
""".strip().split("\n")


def rail_rows():
    """Rails 6 rows deep (P0 top, P4 lit top, P3, P2, P1, P0), at post rows 5 and 14, with
    a grain mark one step down every few pixels and the left post's shadow at x 4."""
    g = [["."] * W for _ in range(H)]
    for top, phase in ((5, 0), (14, 3)):
        for x in range(W):
            for k, t in enumerate((0, 4, 3, 2, 1, 0)):
                if 0 < k < 5 and (x * 3 + k * 2 + phase) % 7 == 0:
                    t = max(1, t - 1)
                if x in (0, W - 1):
                    t = 0  # hidden under the posts; keeps the outline check quiet
                if x == 4 and 0 < k < 5:
                    t = max(0, t - 2)  # the left post's shadow on the rail
                elif x == 5 and 0 < k < 5:
                    t = max(1, t - 1)
                g[top + k][x] = str(t)
    return ["".join(r) for r in g]


def post_rows():
    assert len(POST) == H, len(POST)
    out = []
    for r in POST:
        assert len(r) == 8, r
        out.append("...." + r + "....")
    return out


def conv(rows, path):
    with open(path, "w") as f:
        f.write(f"# px size={W}x{H} region=0,0,{W},{H}\n")
        for y, r in enumerate(rows):
            f.write(f"{y:3d} " + "".join(".." if c == "." else "P" + c for c in r) + "\n")


if __name__ == "__main__":
    conv(post_rows(), sys.argv[1])
    conv(rail_rows(), sys.argv[2])
