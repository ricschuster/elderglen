"""Marl, the stonekeeper (docs/portrait-sheets/marl.md)."""
from folk import bib, collar, ear, head, key, neck, shirt
from paintbox import Portrait, shape, stroke

p = Portrait()
DARK = ("trim0", "stone0", "stone1", "stone2")
MID = ("stone0", "silver2", "glass1", "glass2")
neck(p, "stone", 20, 45)
shirt(p, MID, 0, 64, 59, (21, 44))
collar(p, MID, (21, 51), (44, 51), (32, 59))
bib(p, ("bark1", "soil1", "bark3", "bark4"), 11, 54, 62)
ear(p, "stone", [(19, 41, 1), (12, 40), (10, 34), (12, 29.5), (19, 30, 1)], [(16, 38), (13, 37), (12.5, 33), (16, 33)])
ear(p, "stone", [(46, 41, 1), (53, 40), (55, 34), (53, 29.5), (46, 30, 1)], [(49, 38), (52, 37), (52.5, 33), (49, 33)])
head(p, "stone", [(32, 12), (43, 13), (48.5, 20), (49.5, 30), (50, 40), (48, 48.5), (41, 53.5), (32, 54.5), (23, 53.5), (16.5, 48.5), (14.5, 40), (15, 30), (16, 20), (21, 13)],
     ((14, 8, 1), (24, 8, 1), (26, 22), (22, 33), (20, 44), (18, 50, 1), (12, 50, 1)))
# Shaved sides, then the long top, pushed over in one heavy sweep.
p.part(shape((17, 17, 1), (15.5, 24), (15.5, 31, 1), (18.5, 29, 1), (20, 19, 1)), "stone1", [], "stone0")
p.part(shape((48, 17, 1), (49.5, 24), (49.5, 31, 1), (46.5, 29, 1), (45, 19, 1)), "stone1", [], "stone0")
p.part(shape((15.5, 26, 1), (13.5, 19), (15, 12), (20, 7), (28, 4), (37, 4.2), (45, 7), (50.5, 12), (53.5, 18), (54, 25), (51, 31, 1), (49, 26), (46.5, 29, 1), (43.5, 23.5), (40, 25.5, 1), (35, 20.5), (30, 21.5, 1), (26, 17.5), (21, 18.5), (18, 21.5)), DARK[2], [
    (shape((46, 5, 1), (56, 12, 1), (56, 33, 1), (48, 31, 1), (49, 20)), "stone0"),
    (stroke((24, 16.5), (32, 14), (41, 17), (47, 25), width=1), "stone0"),
    (stroke((36, 8), (43, 11), (49, 19), width=1), "stone0"),
    (stroke((16.5, 17), (19, 11.5), (26, 7.5), (32, 6.5), width=1.8), DARK[3])], DARK[0])
FACE = key("stone", "stone0", "stone0", "silver2", "glass2", "stone1", c="stone4", L="silver5")
# One heavy brow.
p.rows(18, 26, FACE, "", "..BBBBBBBBB.", ".BBBBBBBBBB.")
p.rows(35, 26, FACE, "", ".BBBBBBBBB..", ".BBBBBBBBBB.")
# Eyes: mild and steady.
p.rows(20, 30, FACE, "mmmmmmmmm", ".KKKKKKK.", "KWIPPIWWK", ".WIPPIWw.", "..wiiww..", "..mmmmm..")
p.rows(36, 30, FACE, "mmmmmmmmm", ".KKKKKKK.", "KWWIPPIWK", ".wWIPPIW.", "..wwiiw..", "..mmmmm..")
p.dots("linen4", (22, 32), (39, 32))
p.rows(26, 30, FACE, "....cbm.....", "....cbm.....", "...ccbmm....", "...ccbmm....", "..ccLcbmm...", ".cccLccbmmm.", ".ccccccbmmm.", "mbccbbbbmmms", ".ssmmmmmmss.", "...ssssss...")
p.rows(25, 44, FACE, "d...........d", ".ddddddddddd.", "..FFFFFFFFF..", "...mmmmmmm...")
p.save("marl")
