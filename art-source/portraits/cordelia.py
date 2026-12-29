"""Cordelia, the hat-maker (docs/portrait-sheets/cordelia.md)."""
from folk import ear, head, key, neck, shirt
from paintbox import Portrait, oval, shape, stroke, tilt

p = Portrait()
GOLD = ("amber0", "bloom0", "gold2", "gold3")
PLUM = ("root0", "root1", "root2", "root3")
# Long waves behind the shoulders.
p.part(shape((14, 24, 1), (9, 34), (11, 42), (7, 50), (9, 58), (7, 65, 1), (57, 65, 1), (56, 57), (58, 49), (54, 42), (55, 33), (50, 24, 1)), GOLD[1], [
    (stroke((12, 34), (13, 43), (10, 51), (12, 62), width=2.4), GOLD[2])], GOLD[0])
neck(p, "fair", 28, 38)
shirt(p, PLUM, 13, 53, 60, (26, 40))
with tilt(5, 32, 52):
    head(p, "fair", [(32, 14), (42, 17), (47.5, 25), (48, 34), (45.5, 42), (40, 48), (34.5, 52), (31, 52), (25, 48), (19, 42), (16.5, 34), (17, 25), (22, 17)])
    # Waves drawn over the near temple.
    p.part(shape((33, 13, 1), (24, 16), (16, 21), (12, 27), (15, 34), (11.5, 41), (14, 47, 1), (18.5, 42), (17.5, 35), (20, 29), (27, 25), (33, 20, 1)), GOLD[2], [
        (stroke((30, 18), (22, 22), (17, 29), (16, 36), width=1), GOLD[1]), (stroke((16, 24), (20, 18), (27, 15), width=1.8), GOLD[3])], GOLD[0])
    p.part(shape((31, 11, 1), (42, 13), (50, 20), (52.5, 29), (50.5, 36), (53, 43), (50, 48, 1), (47, 42), (47.5, 33), (45, 26), (39, 23), (32, 20, 1)), GOLD[2], [
        (shape((47, 14, 1), (56, 28, 1), (54, 49, 1), (49, 48, 1), (50, 36), (50, 27)), GOLD[1])], GOLD[0])
    ear(p, "fair", [(17, 41, 1), (10, 41), (3, 36.5, 1), (9, 31.5), (17, 32, 1)], [(15, 38.5), (10, 38.5), (6, 36), (10, 34), (15, 35)])
    ear(p, "fair", [(46, 41, 1), (55, 39), (61, 32.5, 1), (55, 30.5), (46, 32, 1)], [(50, 38.5), (55, 36.5), (58, 33.5), (54, 33.5), (50, 35)])
    # One bold hat, tipped, with a plum band and a feather.
    p.part(shape((5, 20, 1), (13, 21), (24, 19.5), (38, 16.5), (50, 11.5), (56, 6, 1), (55, 13), (47, 19), (34, 23), (20, 25), (9, 24)), "cloth2", [
        (stroke((10, 23), (24, 23.5), (40, 20), (52, 13.5), width=1.8), "cloth1")], "cloth0")
    p.part(shape((16, 21, 1), (17, 11), (22, 4), (32, 1), (41, 4), (45, 14, 1), (32, 19)), "cloth2", [
        (shape((37, 0, 1), (47, 6, 1), (46, 16, 1), (39, 18, 1), (40, 9)), "cloth1"),
        (stroke((20, 12), (24, 6.5), (30, 4), width=2), "cloth3")], "cloth0")
    p.part(shape((16.5, 16, 1), (30, 15), (44, 10.5, 1), (45, 14, 1), (31, 19.5), (16, 21, 1)), "root2", [(stroke((19, 18), (28, 17), width=1.2), "root3")], "root0")
    p.part(shape((41, 14, 1), (46, 5), (54, 0), (60, 1, 1), (57, 7), (50, 11), (45, 15, 1)), "cream3", [
        (stroke((44, 13), (50, 6), (57, 2), width=1), "cream2"), (stroke((46, 7), (52, 2.5), width=1), "cream4")], "cream1")
FACE = key("fair", "bark1", "root0", "root2", "root4", "bloom0", s="skin3", m="skin4", l="skin5", h="linen4")
p.rows(21, 27, FACE, "..BBBBB", "BBB....")
p.rows(37, 28, FACE, "BBBBB..", ".....BB")
# Eyes: sparkling, already taking your measure.
p.rows(19, 31, FACE, "...mmmmm.", "..KKKKKK.", "KKWIPPIWK", ".KWIPPIW.", "..WIiiIw.", "...wiiw..", "....mm...")
p.rows(36, 32, FACE, "..mmmmm..", ".KKKKKK..", "KWIPPIWKK", ".WIPPIWK.", ".wIiiIW..", "..wiiw...", "...mm....")
p.dots("linen4", (22, 33), (39, 34), (24, 35), (41, 36))
p.rows(29, 35, FACE, "..m..", "..m..", ".hm..", ".hms.", "hhmm.", ".sds.")
# Mouth: closed, amused at the hem it has found.
p.rows(26, 44, FACE, "d.........", "ddddddddd.", "..FFFFFF..", "...FFFF...")
# Pins to hand, in the hat's band.
p.rows(24, 13, {"a": "silver5", "b": "gold4", "c": "cloth4"}, "b..c", "a..a", "a..a")
p.dots("cloth0", (54, 12), (52, 13))
p.save("cordelia")
