"""Linnet, who works at the inn (docs/portrait-sheets/linnet.md)."""
from folk import ear, head, key, neck, shirt
from paintbox import Portrait, shape, stroke, tilt

p = Portrait()
DARK = ("bark0", "bark1", "trim3", "bark3")
AMBER = ("amber0", "amber2", "amber3", "amber4")
# The ponytail, swung wide as they turn.
p.part(shape((40, 11, 1), (47, 4), (55, 4), (61, 11), (62, 22), (59, 31), (61, 40, 1), (55, 38), (52, 33, 1), (54, 25), (53, 17), (48, 14), (42, 17, 1)), DARK[2], [
    (stroke((57, 14), (58, 23), (56, 34), width=2.4), DARK[1]), (stroke((47, 8), (53, 7.5), (57, 11), width=1.4), DARK[3])], DARK[0])
neck(p, "tan", 27, 38)
shirt(p, AMBER, 12, 54, 59.5)
with tilt(-4, 32, 52):
    ear(p, "tan", [(19, 41, 1), (10, 40), (3, 33, 1), (9, 30.5), (19, 31.5, 1)], [(15, 38.5), (10, 37.5), (6, 33.5), (10, 33), (15, 34)])
    ear(p, "tan", [(45, 41, 1), (53, 41), (59, 37, 1), (54, 31.5), (45, 31.5, 1)], [(49, 38.5), (53, 38.5), (56, 36.5), (53, 34), (49, 34)])
    head(p, "tan", [(31, 14), (41, 16), (46.5, 24), (47, 33), (44.5, 41.5), (39, 48), (33.5, 52), (29.5, 52), (24, 48), (18.5, 41.5), (16, 33), (16.5, 24), (22, 16)])
    p.part(shape((17, 34, 1), (13.5, 26), (15.5, 17), (22, 11), (31, 8.5), (41, 9.5), (48, 15), (50.5, 24), (48, 34, 1), (46, 26), (42, 20.5), (36, 18), (30, 21), (23, 23), (19, 27)), DARK[2], [
        (shape((44, 9, 1), (54, 20, 1), (50, 36, 1), (46, 33, 1), (47, 22)), DARK[1]),
        (stroke((21, 22), (29, 17), (40, 12), width=1), DARK[1]), (stroke((35, 18), (42, 14), width=1), DARK[1]),
        (stroke((18, 20), (23, 15), (31, 11.5), width=1.8), DARK[3])], DARK[0])
p.rows(39, 9, {"k": "leaf1", "a": "leaf4", "b": "leaf3"}, ".kkk.", "kaabk", "kaabk", "kabbk", ".kkk.")
# A loose strand, left behind by the turn.
p.fill(stroke((15, 32), (16, 38), (18, 42), width=1), DARK[1])
FACE = key("tan", "bark0", "leaf0", "leaf3", "leaf5", "bark1")
p.rows(18, 27, FACE, "...BBBBB", ".BBB....", "B.......")
p.rows(35, 26, FACE, "BBBBB...", "...BBBB.", ".......B")
# Eyes: keen, staying with you while the rest goes.
p.rows(17, 32, FACE, "..mmmmm..", ".KKKKKKK.", "KIPPIWWWK", ".IPPIWWK.", ".IiiIww..", "..mmmm...")
p.rows(34, 31, FACE, "..mmmmm..", ".KKKKKKKK", "KWIPPIWWK", ".WIPPIWW.", ".wIiiIw..", "...mmm...")
p.dots("linen4", (18, 34), (36, 33))
p.rows(26, 34, FACE, "..hm..", "..hm..", ".lhm..", ".lhhm.", ".hhbm.", ".hbbms", ".mssm.")
p.rows(25, 43, FACE, ".........d", "dddddddddd", ".FFFFFFF..", "...FFF....")
p.idx[23, 48] = p.idx[0, 0]
p.save("linnet")
