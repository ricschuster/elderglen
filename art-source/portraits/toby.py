"""Toby, Hester and Walter's grandson (docs/portrait-sheets/toby.md)."""
from folk import bib, collar, ear, head, key, neck, shirt
from paintbox import Portrait, shape, stroke

p = Portrait()
SAND = ("cream0", "thatch4", "thatch5", "thatch6")
RED = ("cloth0", "cloth2", "cloth3", "cloth4")
neck(p, "warm", 29, 36)
shirt(p, RED, 17, 48, 61, (28, 37))
collar(p, RED, (27, 55), (38, 55), (32, 60))
bib(p, ("azure0", "glass0", "glass1", "glass2"), 21, 44, 63)
ear(p, "warm", [(21, 48, 1), (11, 47.5), (3, 41, 1), (9, 37.5), (21, 38, 1)], [(17, 45.5), (11, 45), (6, 41.5), (10, 40), (17, 40.5)])
ear(p, "warm", [(44, 48, 1), (54, 47.5), (62, 41, 1), (56, 37.5), (44, 38, 1)], [(48, 45.5), (54, 45), (59, 41.5), (55, 40), (48, 40.5)])
head(p, "warm", [(32, 21), (41, 23), (46, 30), (46.8, 39), (44.5, 46.5), (39, 52), (34, 55), (30.5, 55), (25.5, 52), (20, 46.5), (17.5, 39), (18, 30), (23, 23)])
# Hair in tufts over the ears, and one that will not lie down.
p.part(shape((18.5, 41, 1), (14, 38, 1), (15, 35), (11, 32, 1), (14, 28), (12, 24, 1), (17, 22), (21, 17), (29, 15), (30, 9, 1), (34, 14.5), (42, 16.5), (47, 21), (52, 23, 1), (50, 28), (54, 32, 1), (49.5, 35), (50.5, 39, 1), (46, 41, 1), (45.5, 33), (43, 28, 1), (39, 29), (36, 26, 1), (32, 30), (28, 26, 1), (25, 30), (21, 29, 1), (19.5, 34)), SAND[2], [
    (shape((44, 15, 1), (56, 24, 1), (54, 42, 1), (46, 40, 1), (47, 26)), SAND[1]),
    (stroke((28, 26), (29, 20), (32, 15), width=1), SAND[1]), (stroke((37, 26), (40, 20), width=1), SAND[1]), (stroke((21, 28), (22, 22), width=1), SAND[1]),
    (stroke((17, 29), (20, 22), (26, 18), width=1.8), SAND[3])], SAND[0])
FACE = key("warm", "bark1", "azure0", "azure2", "azure4", "thatch4", r="cloth5")
p.rows(21, 33, FACE, "..BBBB", "BBB...")
p.rows(37, 33, FACE, "BBBB..", "...BBB")
# Eyes: big and solemn.
p.rows(20, 36, FACE, "..KKKKK..", ".KWIPPIK.", "KWWIPPIWK", ".WWIPPIW.", ".WWIPPIw.", "..wIiiw..", "...mmm...")
p.rows(35, 36, FACE, "..KKKKK..", ".KWIPPIK.", "KWWIPPIWK", ".WWIPPIW.", ".WWIPPIw.", "..wIiiw..", "...mmm...")
p.dots("linen4", (23, 38), (38, 38))
p.rows(20, 44, FACE, ".rrr", "rrrr")
p.rows(41, 44, FACE, "rrr.", "rrrr")
p.rows(30, 42, FACE, "hm.", "hhm", "hbm", ".s.")
p.rows(29, 49, FACE, "ddddd", ".FFF.")
p.save("toby")
