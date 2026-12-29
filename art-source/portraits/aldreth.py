"""Lane, the courier (docs/portrait-sheets/aldreth.md)."""
from folk import collar, ear, head, key, neck, shirt
from paintbox import Portrait, shape, stroke

p = Portrait()
AUBURN = ("bark0", "hair1", "soil2", "hair3")
COAT = ("bark1", "timber2", "bark4", "bark5")
BLUE = ("azure0", "azure1", "azure2", "azure3")
neck(p, "warm", 26, 39)
shirt(p, BLUE, 16, 50, 58)
collar(p, BLUE, (25, 50), (40, 50), (32, 57))
p.fill(shape((22, 52, 1), (43, 52, 1), (43, 65, 1), (22, 65, 1)), "azure1", p.idx == p.idx[0, 0])
# A carrier's coat, dusty and much mended.
p.part(shape((3, 65, 1), (5, 59), (12, 54.5), (23, 50.5, 1), (24, 57), (29, 65, 1)), COAT[2], [
    (stroke((8, 59), (14, 56), (21, 53), width=1.8), COAT[3]), (shape((22, 50, 1), (25, 50, 1), (30, 66, 1), (25, 66, 1)), COAT[1])], COAT[0])
p.part(shape((61, 65, 1), (59, 59), (52, 54.5), (42, 50.5, 1), (41, 57), (36, 65, 1)), COAT[1], [
    (shape((41, 50, 1), (44, 51, 1), (42, 66, 1), (36, 66, 1)), COAT[2])], COAT[0])
p.part(shape((9, 60, 1), (16, 58.5, 1), (17, 65, 1), (9, 65, 1)), "timber3", [], "timber1")
p.dots("cream3", (10, 59), (13, 58), (16, 60), (17, 62), (8, 62), (49, 57), (51, 58), (53, 59), (55, 60))
ear(p, "warm", [(20, 36, 1), (15, 35), (13.5, 30), (16, 26), (20, 27, 1)], [(17, 33), (15.5, 30), (17, 29)])
head(p, "warm", [(32, 7), (41, 9), (46.5, 17), (47, 27), (45.3, 36), (40.8, 42.3), (34.8, 48.5), (30.3, 48.5), (24.4, 42.3), (19.6, 36), (17.5, 27), (18, 17), (23, 9)])
# The bowl: one round cap and one straight line.
p.part(shape((32, 2, 1), (42, 3.5), (49.5, 9.5), (52, 19), (51.5, 28), (49.5, 32, 1), (46, 31, 1), (46, 21.5, 1), (19, 21.5, 1), (19, 31, 1), (15, 32, 1), (12.8, 27), (12.8, 18), (15.5, 9), (23, 3)), AUBURN[2], [
    (shape((44, 1, 1), (55, 12, 1), (54, 34, 1), (47.5, 33, 1), (48, 19)), AUBURN[1]),
    (stroke((19, 20), (46, 20), width=1.4), AUBURN[1]),
    (stroke((31, 4), (28, 11), (27, 20), width=1), AUBURN[1]), (stroke((34, 4), (39, 11), (40, 20), width=1), AUBURN[1]),
    (stroke((16, 15), (19, 9), (26, 6), width=2), AUBURN[3]), (stroke((31, 11), (36, 11), width=1.2), AUBURN[3])], AUBURN[0])
FACE = key("warm", "bark0", "leaf0", "leaf3", "leaf5", "hair1")
p.rows(20, 23, FACE, "..BBBBB.", "BB.....B")
p.rows(36, 23, FACE, ".BBBBB..", "B.....BB")
# Eyes: level, one sharp glance.
p.rows(19, 26, FACE, ".mmmmmm..", ".KKKKKKK.", "KWWIPPIWK", ".WWIPPIW.", "..wwiiw..", "...mmm...")
p.rows(35, 26, FACE, "..mmmmmm.", ".KKKKKKK.", "KWWIPPIWK", ".WWIPPIW.", "..wwiiw..", "...mmm...")
p.dots("bark0", (19, 27), (43, 27))
p.dots("linen4", (22, 28), (38, 28))
p.rows(28, 27, FACE, "...m...", "...m...", "..hm...", "..hm...", "..hmm..", "..hhm..", ".hhhms.", ".hhbmms", ".mbbmms", "..sds..")
# Mouth: level, with something dry behind it.
p.rows(27, 41, FACE, ".........d", "ddddddddd.", ".FFFFFFF..", "..FFFFF...", "...mmm....")
p.idx[22, 12] = p.idx[0, 0]
p.dots(AUBURN[0], (13, 22))
p.save("aldreth")
