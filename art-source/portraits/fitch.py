"""Fitch, the store keeper's son, six (docs/portrait-sheets/fitch.md)."""
from folk import collar, curls, ear, head, key, neck, shirt
from paintbox import Portrait

p = Portrait()
SKY = ("azure0", "azure2", "azure3", "azure4")
MOP = ("hair0", "soil2", "bark3", "soil4")
neck(p, "tan", 28, 37)
shirt(p, SKY, 15, 50, 60, (27, 38))
collar(p, SKY, (27, 53), (38, 53), (32, 59))
ear(p, "tan", [(21, 46, 1), (12, 45.5), (4, 41, 1), (10, 36.5), (21, 37, 1)], [(17, 44), (12, 43.5), (7, 41), (11, 38.5), (17, 39.5)])
ear(p, "tan", [(44, 46, 1), (53, 44.5), (60, 38, 1), (53, 35.5), (44, 37, 1)], [(48, 43.5), (53, 42), (57, 38.5), (53, 38), (48, 39.5)])
head(p, "tan", [(32, 20), (42, 22), (48, 30), (48.5, 39), (46, 46.5), (39.5, 52), (33, 54.5), (30.5, 54), (24.5, 51.5), (18.5, 46), (16, 39), (17, 30), (23, 22)],
     ((14, 18, 1), (39, 18, 1), (41, 30), (38, 41), (33, 48), (27, 53, 1), (12, 52, 1)))
curls(p, MOP, [(32, 16, 8, 6), (22, 18, 7, 6), (42, 17, 7, 6), (16, 26, 5, 6), (48.5, 25, 5, 6), (27, 22, 5, 4.5), (37, 22.5, 5, 4.5), (20, 27, 3.5, 4), (45, 27, 3.5, 4),
               (15.5, 33, 3, 3.5), (49.5, 32, 3, 3.5)])
FACE = key("tan", "bark1", "trim0", "bark2", "bark4", "soil2", r="cloth5")
p.dots("hair0", (42, 23))
p.dots("bark3", (42, 22), (44, 22), (45, 22), (43, 23), (43, 22))
p.rows(21, 32, FACE, ".BBBBB.", "B....BB")
p.rows(36, 32, FACE, ".BBBBB.", "BB....B")
# Eyes: big, weighing the offer.
p.rows(19, 35, FACE, "..KKKKKK.", ".KWWIPPIK", "KKWWIPPIW", "..WWIPPIW", "..wWIiiI.", "...mmmm..")
p.rows(36, 35, FACE, ".KKKKKK..", "KWWIPPIK.", ".WWIPPIWK", ".WWIPPIW.", ".wWIiiI..", "..mmmm...")
p.dots("linen4", (23, 36), (39, 36))
p.rows(19, 42, FACE, ".rrr.", "rrrrr", ".rrr.")
p.rows(41, 42, FACE, ".rrr", "rrrr", ".rrr")
p.rows(30, 40, FACE, ".hm.", ".hm.", "hhbm", ".ss.")
# Mouth: small, giving nothing away.
p.rows(28, 48, FACE, "ddddddd.", "..FFF...", "...m....")
p.save("fitch")
