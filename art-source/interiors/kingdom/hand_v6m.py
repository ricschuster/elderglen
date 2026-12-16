"""V6m (note 136, V6): redraws `part-leaf` so it reads as a gate. Run once (the PNG is the source after).
A half open oak gate leaf hinged on the north jamb post, 24x24: two stiles, a top and a bottom rail, three
slats with gaps showing the floor, an iron hinge strap and pin at the post, a latch at the free end, a
stipple shadow under it. The leaf is drawn face on and sags a little toward the free end (a skew of one
pixel in five) so it reads as swung out of the doorway.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_v6i as g  # noqa: E402

Sd, Au, O, O1 = g.Sd, g.Au, g.O, g.O1
save, pts, new = g.save, g.pts, g.new

H = 11  # leaf height in px
X0, X1 = 1, 22  # leaf spans columns X0..X1
STILES = (range(1, 4), range(20, 23))
SLATS = (range(6, 9), range(11, 14), range(16, 19))


def dy(x):
    return (x - X0) // 7


def leaf():
    a = new(24, 24)
    for x in range(X0, X1 + 1):
        t = 1 + dy(x)
        # the shadow of the leaf on the floor, stippled, just south of it
        for k in range(2):
            if (x + k) % 2 == 0:
                a[t + H + k, x] = Sd(1)
        in_stile = any(x in s for s in STILES)
        in_slat = any(x in s for s in SLATS)
        for r in range(H):
            y = t + r
            rail = r in (0, 1, H - 2, H - 1)
            if not (rail or in_stile or in_slat):
                if r >= 2 and (x + r) % 2 == 0 and r > H - 4:
                    a[y, x] = Sd(1)  # floor seen through the gap, in shadow low down
                continue
            if r == 0:
                a[y, x] = Sd(4)
            elif r == H - 1:
                a[y, x] = O
            elif r == 1:
                a[y, x] = Sd(3)
            elif r == H - 2:
                a[y, x] = Sd(2)
            else:
                lit = (in_stile and x == min(s for s in STILES if x in s)[0] if False else False)
                a[y, x] = Sd(3)
        # slat and stile edges: lit west edge, dark east edge, between the rails
    for grp in STILES + SLATS:
        xs = list(grp)
        for r in range(2, H - 2):
            a[1 + dy(xs[0]) + r, xs[0]] = Sd(4)
            a[1 + dy(xs[-1]) + r, xs[-1]] = Sd(2)
    # a diagonal brace shows as a darker line running down toward the hinge across the slats
    for x in range(4, 20):
        pass
    # grain and nail heads
    for x in (7, 12, 17):
        pts(a, Sd(2), [(x, 1 + dy(x) + 4), (x, 1 + dy(x) + 5)])
        pts(a, Au(3), [(x, 1 + dy(x) + 2)])
    pts(a, Sd(4), [(7, 1 + dy(7) + 6), (12, 1 + dy(12) + 7)])
    # the iron hinge strap across the top rail at the post, and the pin
    for x in range(1, 7):
        a[1 + dy(x) + 1, x] = O1
    a[1 + dy(1) + 2, 1] = O1
    pts(a, Au(3), [(1, 1 + dy(1) + 1)])
    for x in range(1, 7):
        if x > 1:
            a[1 + dy(x) + H - 2, x] = O1
    # the latch at the free end: a dark bar over the stile and a brass keeper
    for x in (19, 20, 21):
        a[1 + dy(x) + 4, x] = O1
    pts(a, Au(3), [(22, 1 + dy(22) + 4), (21, 1 + dy(21) + 5)])
    return a


def main():
    save("part-leaf", leaf())
    print("V6m piece written")


if __name__ == "__main__":
    main()
