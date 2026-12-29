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
# Shaved sides, then the slab.
p.part(shape((17, 17, 1), (15.5, 24), (15.5, 31, 1), (18.5, 29, 1), (20, 19, 1)), "stone1", [], "stone0")
p.part(shape((48, 17, 1), (49.5, 24), (49.5, 31, 1), (46.5, 29, 1), (45, 19, 1)), "stone1", [], "stone0")
p.part(shape((14, 20, 1), (14, 11), (19, 5.5), (32, 4), (45, 5), (51, 10), (52, 20), (50, 26, 1), (47, 22, 1), (43, 24, 1), (40, 21.5, 1), (34, 24.5, 1), (30, 21.5, 1), (24, 23.5, 1), (21, 20.5, 1), (16, 22.5, 1)), DARK[2], [
    (shape((45, 3, 1), (54, 8, 1), (53, 28, 1), (47, 22, 1), (46, 14)), "stone0"),
    (stroke((24, 20), (27, 13), (35, 8), width=1), "stone0"),
    (stroke((35, 21), (37, 14), (43, 9), width=1), "stone0"),
    (stroke((17, 14), (20, 9), (29, 7), width=2), DARK[3])], DARK[0])
FACE = key("stone", "stone0", "stone0", "silver2", "glass2", "stone1", c="stone4", L="silver5")
# One heavy brow.
p.rows(18, 26, FACE, "..BBBBBBBBB.", ".BBBBBBBBBBB", "BBBBBBBBBBBB")
p.rows(35, 26, FACE, ".BBBBBBBBB..", "BBBBBBBBBBB.", "BBBBBBBBBBBB")
# Eyes: mild and steady.
p.rows(20, 30, FACE, "mmmmmmmmm", ".KKKKKKK.", "KWIPPIWWK", ".WIPPIWw.", "..wiiww..", "..mmmmm..")
p.rows(36, 30, FACE, "mmmmmmmmm", ".KKKKKKK.", "KWWIPPIWK", ".wWIPPIW.", "..wwiiw..", "..mmmmm..")
p.dots("linen4", (22, 32), (39, 32))
p.rows(26, 30, FACE, "....cbm.....", "....cbm.....", "...ccbmm....", "...ccbmm....", "..ccLcbmm...", ".cccLccbmmm.", ".ccccccbmmm.", "mbccbbbbmmms", ".ssmmmmmmss.", "...ssssss...")
p.rows(25, 45, FACE, "ddddddddddddd", "..FFFFFFFFF..", "...mmmmmmm...")
p.save("marl")
