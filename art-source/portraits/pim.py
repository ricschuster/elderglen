"""Pim, the inn keepers' daughter, a child (docs/portrait-sheets/pim.md)."""
from folk import ear, head, key, neck, shirt
from paintbox import Portrait, shape, stroke

p = Portrait()
GINGER = ("hair1", "hair3", "hair4", "hair5")


def tail(points, light, shade):
    p.part(shape(*points), GINGER[2], [(stroke(*light, width=1.8), GINGER[3]), (stroke(*shade, width=1.6), GINGER[1])], GINGER[0])


# Pigtails in full flight, one up, one down.
tail([(17, 22, 1), (11, 20), (5, 14), (1, 14, 1), (3, 20), (1, 25, 1), (6, 27), (6, 31, 1), (12, 29), (18, 27, 1)], [(4, 17), (9, 21), (15, 23)], [(6, 26), (11, 26), (16, 26)])
tail([(47, 25, 1), (53, 27), (58, 33), (63, 35, 1), (60, 39), (61, 44, 1), (56, 42), (53, 45, 1), (51, 38), (46, 32, 1)], [(50, 28), (55, 33), (59, 37)], [(50, 33), (54, 38), (56, 41)])
neck(p, "warm", 28, 37)
shirt(p, ("linen0", "root4", "root5", "linen2"), 15, 50, 60, (27, 38))
ear(p, "warm", [(20, 45, 1), (11, 45), (4, 42, 1), (9, 36.5), (20, 36, 1)], [(16, 43), (11, 43), (7, 41), (11, 38.5), (16, 38.5)])
ear(p, "warm", [(44, 45, 1), (52, 46), (57, 48), (61, 46, 1), (57, 40), (44, 36, 1)], [(48, 43), (52, 44), (57, 46), (54, 41), (48, 38.5)])
head(p, "warm", [(32, 19), (42, 21), (47.5, 29), (48, 38), (46, 45.5), (40, 51), (34, 55), (30, 55), (24.5, 51.5), (18.5, 45.5), (16.5, 38), (17, 29), (22, 21)])
p.part(shape((17, 36, 1), (14.5, 29), (17, 20), (24, 15), (33, 14), (43, 16.5), (49, 23), (50, 30), (47.5, 36, 1), (46, 30), (42, 25), (37, 27, 1), (33, 22), (29, 27, 1), (25, 25), (21, 30, 1), (19, 31)), GINGER[2], [
    (shape((44, 15, 1), (52, 22, 1), (50, 37, 1), (47, 35, 1), (47, 27)), GINGER[1]),
    (stroke((33, 22), (33, 15), width=1), GINGER[1]),
    (stroke((18, 26), (21, 20), (27, 17), width=2), GINGER[3]),
], GINGER[0])
# Ribbons.
p.rows(14, 21, {"a": "root3", "b": "root4", "k": "root0"}, ".kk.", "kabk", "kabk", "kaak", ".kk.")
p.rows(47, 25, {"a": "root3", "b": "root4", "k": "root0"}, ".kk.", "kbak", "kaak", ".kk.")
FACE = key("warm", "hair0", "leaf0", "leaf3", "leaf5", "hair3", r="cloth5", T="siding7")
p.rows(20, 29, FACE, "..BBBBB", ".BB....", "B......")
p.rows(37, 29, FACE, "BBBBB..", "....BB.", "......B")
# Eyes: a dare in both.
p.rows(20, 34, FACE, "..KKKKK..", ".KWIPPIK.", "KKWIPPIWK", "..WIPPIW.", "..wIiiI..", "...mmm...")
p.rows(36, 34, FACE, "..KKKKK..", ".KIPPIWK.", "KWIPPIWKK", ".WIPPIW..", "..IiiIw..", "...mmm...")
p.dots("linen4", (23, 35), (38, 35))
p.rows(19, 41, FACE, ".rrr.", "rrrrr", ".rrr.")
p.rows(41, 41, FACE, ".rrr.", "rrrrr", ".rrr.")
p.rows(30, 40, FACE, ".hm.", "hhbm", "mbbm", ".ss.")
# Mouth: a grin with room for one more tooth.
p.rows(26, 46, FACE, "d...........", ".ddddddddddd", "..TTTTdTTTd.", "...ddddddd..", "....FFFF....")
p.save("pim")
