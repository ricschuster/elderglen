"""Thistle, who works at the inn (docs/portrait-sheets/thistle.md)."""
from folk import ear, head, key, neck, shirt
from paintbox import Portrait, oval, shape, stroke

p = Portrait()
BLACK = ("bark0", "wool0", "wool1", "limewash1")
LAV = ("root0", "linen0", "limewash2", "limewash3")
neck(p, "dark", 26, 39)
shirt(p, LAV, 10, 55, 60)
# Two round buns.
for x, y, r in ((12.5, 15.5, 7.6), (51.5, 15.5, 7.6)):
    bun = oval(x, y, r, r - 0.5)
    p.part(bun, BLACK[1], [
        (stroke((x + 5, y - 3), (x + 4, y + 4), (x - 2, y + 6), width=2), "timber0"),
        (stroke((x - 4, y + 1), (x, y - 1), (x + 3, y + 2), width=1), "timber0"),
        (stroke((x - 5, y - 1), (x - 2, y - 4.5), width=1.6), BLACK[3])], BLACK[0])
ear(p, "dark", [(20, 43, 1), (10, 42), (3, 37.5, 1), (9, 33), (20, 33, 1)], [(15, 40), (10, 40), (6, 37.5), (10, 35), (15, 35.5)])
ear(p, "dark", [(45, 43, 1), (55, 42), (62, 37, 1), (56, 33), (45, 33, 1)], [(50, 40), (55, 39.5), (59, 37), (55, 35), (50, 35.5)])
head(p, "dark", [(32, 15), (42, 17), (48.3, 25), (49.3, 34), (47, 43), (42, 49), (36, 52.5), (29, 52.5), (23, 49), (17, 43), (15, 34), (16, 25), (22, 17)])
p.part(shape((15.5, 36, 1), (13, 28), (15, 19), (22, 12), (32, 10), (42, 12), (49, 19), (51.5, 28), (49, 36, 1), (47, 29), (42, 23), (32, 19, 1), (23, 23), (18, 29)), BLACK[1], [
    (stroke((32, 19), (32, 10), width=1), "timber0"), (stroke((38, 21), (42, 15), width=1), "timber0"), (stroke((25, 21), (21, 16), width=1), "timber0"),
    (stroke((17, 24), (20, 18), (27, 13.5), width=1.8), BLACK[3])], BLACK[0])
FACE = key("dark", "bark0", "trim0", "bark2", "bark4", "bark0")
p.rows(20, 28, FACE, "..BBBB.", "BB....B")
p.rows(37, 28, FACE, ".BBBB..", "B....BB")
# Eyes: just up from the page, not quite arrived.
p.rows(19, 32, FACE, "..mmmmm..", ".mmmmmmm.", "KKKKKKKKK", ".KWIPPIWK", "..WIPPIW.", "..wwiiw..", "...mmm...")
p.rows(37, 32, FACE, "..mmmmm..", ".mmmmmmm.", "KKKKKKKKK", "KWIPPIWK.", ".WIPPIW..", ".wwiiw...", "..mmm....")
p.dots("linen4", (22, 35), (40, 35))
p.rows(29, 35, FACE, "..lm..", "..lm..", ".llmm.", "lhlmms", "llhmms", "smmsms", ".ssss.")
p.rows(27, 45, FACE, "d.........", ".ddddddddd", "..FFFFFF..", "...FFF....")
# The book, held up open: page edges above, the cover towards us, a thumb over the side.
p.part(shape((20, 65, 1), (19, 58, 1), (26, 56.5), (32, 58, 1), (38, 56.5), (45, 58, 1), (44, 65, 1)), "water3", [
    (shape((32, 57, 1), (46, 55, 1), (46, 66, 1), (32, 66, 1)), "water2"),
    (stroke((20, 58.5), (26, 57.5), (32, 59), (38, 57.5), (44, 58.5), width=1.8), "cream4"),
    (stroke((32, 59), (32, 65), width=1), "water0"),
    (stroke((22, 62), (22, 65), width=1), "water5")], "water0")
p.rows(41, 59, FACE, ".ddd.", "dhbbd", "dbbbd", ".ddbd")
p.save("thistle")
