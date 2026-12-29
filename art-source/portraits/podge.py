"""Podge, the inn cook (docs/portrait-sheets/podge.md)."""
from folk import collar, ear, head, key, neck, shirt, vest
from paintbox import Portrait, oval, shape, stroke

p = Portrait()
CREAM = ("cream1", "cream2", "cream3", "cream4")
neck(p, "warm", 21, 44)
shirt(p, CREAM, 2, 62, 59, (22, 43))
vest(p, ("bark1", "bark2", "bark3", "bark4"), 11, 54)
collar(p, CREAM, (22, 51), (43, 51), (32, 59))
ear(p, "warm", [(17, 43, 1), (8, 43), (2, 40, 1), (6, 34), (17, 33, 1)], [(13, 41), (8, 41), (5, 39), (8, 36), (13, 35.5)])
ear(p, "warm", [(48, 43, 1), (57, 42.5), (62.5, 38, 1), (58, 33), (48, 33, 1)], [(52, 41), (57, 40), (60, 37.5), (57, 35.5), (52, 35.5)])
head(p, "warm", [(32, 10), (42, 12), (48, 20), (50, 30), (52, 40), (49, 48.5), (41, 53.5), (32, 54.8), (23, 53.5), (15, 48.5), (12.5, 40), (14.5, 30), (16.5, 20), (22, 12)])
# The bare crown shines; hair keeps to the sides.
p.fill(shape((21, 17), (26, 13), (31, 13), (27, 16), (22, 21)), "skin5")
p.part(shape((14.5, 40, 1), (11.5, 34), (12, 26), (16.5, 21, 1), (17.5, 26), (19, 30, 1), (17, 33), (17.5, 38, 1)), "bark4", [(stroke((14, 29), (15, 25), width=1.4), "bark5")], "bark2")
p.part(shape((50, 40, 1), (53, 34), (52.5, 26), (48.5, 21, 1), (47, 26), (46, 30, 1), (48, 33), (47, 38, 1)), "bark3", [], "bark2")
FACE = key("warm", "bark1", "azure0", "azure2", "azure3", "bark3")
p.rows(21, 25, FACE, "..BBBBB", "BBBBBB.")
p.rows(37, 24, FACE, "BBBBB..", ".BBBBBB")
# Eyes: placid, and asking.
p.rows(20, 29, FACE, "..mmmm...", ".KKKKKKK.", "KWIPPIWWK", ".WIPPIWW.", ".wwiiww..", "..mmmmm..")
p.rows(36, 29, FACE, "...mmmm..", ".KKKKKKK.", "KWWIPPIWK", ".WWIPPIW.", "..wwiiww.", "..mmmmm..")
p.dots("linen4", (22, 31), (39, 31))
p.rows(27, 32, FACE, "....hm....", "....hm....", "...hhbm...", "..hhhbmm..", ".hhhhbbmm.", ".hhhbbbmm.", ".mbbbbmms.", "..smmmss..")
p.rows(26, 43, FACE, "dddddddddddd", "..FFFFFFFF..", "....mmmm....")
p.fill(stroke((23, 50), (32, 52), (41, 50), width=1), "skin3")
# The spoon, held up for a verdict.
p.fill(stroke((8, 64), (9, 52), width=3), "bark1")
p.part(oval(9.5, 48.5, 4, 5.5), "dirt2", [(oval(9.8, 48.8, 2, 3.4), "dirt1"), (stroke((7.5, 49), (8.5, 45.5), width=1), "dirt3")], "bark1")
p.fill(stroke((8, 64), (9, 54), width=1), "dirt2")
p.save("podge")
