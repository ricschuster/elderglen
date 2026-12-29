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
# The top edge of the book.
p.part(shape((16, 65, 1), (15, 61, 1), (23, 59), (31, 61.5, 1), (32, 65, 1)), "cream3", [(stroke((17, 62), (23, 60.5), (30, 63), width=1.2), "cream4")], "gold0")
p.part(shape((32, 65, 1), (33, 61.5, 1), (41, 59), (49, 61, 1), (48, 65, 1)), "cream3", [(stroke((35, 64), (41, 62), (47, 63), width=1), "cream2")], "gold0")
p.save("thistle")
