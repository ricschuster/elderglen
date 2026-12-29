"""Hester, retired (docs/portrait-sheets/hester.md)."""
from folk import ear, head, key, neck, shirt
from paintbox import Portrait, oval, shape, stroke

p = Portrait()
WHITE = ("silver2", "silver4", "silver5", "linen4")
# A low bun, showing past the neck.
p.part(oval(48, 45, 7.5, 6.5), WHITE[1], [(stroke((44, 43), (48, 40.5), (52, 42), width=1.6), WHITE[2]), (stroke((43, 47), (48, 48), (53, 45), width=1), "wool4")], WHITE[0])
neck(p, "fair", 27, 39)
shirt(p, ("silver0", "glass0", "glass1", "glass2"), 11, 55, 59)
ear(p, "fair", [(20, 43, 1), (10, 43), (3, 39, 1), (9, 33.5), (20, 33.5, 1)], [(16, 40.5), (10, 40.5), (6, 38.5), (10, 36), (16, 36)])
ear(p, "fair", [(45, 43, 1), (55, 42), (62, 37, 1), (56, 33), (45, 33.5, 1)], [(49, 40.5), (55, 39.5), (59, 37), (55, 35.5), (49, 36)])
head(p, "fair", [(32, 15), (41, 17), (47, 24), (48, 34), (47, 42), (42, 49), (35.5, 52.3), (29.5, 52.3), (23, 49), (18, 42), (16.5, 34), (17.5, 24), (23, 17)])
p.part(shape((16.5, 38, 1), (13.5, 30), (15, 20), (21, 13), (31, 10), (42, 12), (49, 19), (51.5, 29), (49, 39, 1), (47.5, 31), (44, 25), (38, 21), (33, 18, 1), (27, 23), (20, 27), (18, 32)), WHITE[2], [
    (shape((44, 11, 1), (54, 20, 1), (52, 40, 1), (48, 38, 1), (48, 27)), WHITE[1]),
    (stroke((33, 18), (30, 13), width=1), "wool4"), (stroke((25, 23), (20, 18), width=1), WHITE[1]), (stroke((40, 21), (42, 15), width=1), "wool4"),
    (stroke((17, 27), (19, 20), (26, 14.5), width=2), WHITE[3])], WHITE[0])
FACE = key("fair", "azure0", "azure0", "azure2", "azure3", "wool3", s="skin3", m="skin4", l="skin5", h="linen4")
p.rows(20, 28, FACE, "..BBBBB", "BBB....")
p.rows(36, 27, FACE, ".BBBBB..", "BB...BBB")
# Eyes: sideways, knowing.
p.rows(19, 32, FACE, "..mmmmm..", ".KKKKKKK.", "KWWIPPIWK", ".WWIPPIW.", ".swwiiws.", "..sssss..")
p.rows(36, 32, FACE, "..mmmmm..", ".KKKKKKK.", "KWWIPPIWK", ".WWIPPIW.", ".swwiiws.", "..sssss..")
p.dots("linen4", (22, 34), (39, 34))
p.rows(29, 34, FACE, "..m...", "..m...", ".hm...", ".hms..", "hhhms.", "mhhmms", ".sdds.")
# One soft line each side, and the smile kept behind the lips.
p.dots("skin3", (24, 42), (23, 43), (23, 44), (41, 42), (42, 43), (42, 44))
p.rows(27, 45, FACE, ".......dd", "dddddddd.", "..FFFF...")
# Needles crossed over a ball of wool.
p.part(oval(33, 64, 8, 5.5), "cloth3", [(stroke((28, 63), (34, 60), width=1), "cloth4"), (stroke((29, 65), (37, 61), width=1), "cloth2")], "cloth1")
for a, b, c in (((22, 50.5), (40, 64), (21, 50)), ((45, 51.5), (27, 64), (46, 51))):
    p.fill(stroke(a, b, width=1.6), "soil3")
    p.part(oval(*c, 1.7, 1.7), "dirt2", [], "bark1")
p.save("hester")
