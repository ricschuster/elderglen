"""Rufus, the sawmill hand (docs/portrait-sheets/rufus.md)."""
from folk import collar, ear, head, key, neck, shirt
from paintbox import Portrait, shape, stroke

p = Portrait()
RUST = ("bark1", "soil2", "dirt1", "roof4")
neck(p, "tan", 26, 40)
shirt(p, RUST, 9, 56, 59)
collar(p, RUST)
ear(p, "tan", [(19, 41, 1), (10, 40), (3, 33, 1), (9, 30), (19, 31, 1)], [(15, 38.5), (10, 37), (6, 33.5), (10, 32.5), (15, 34)])
ear(p, "tan", [(46, 41, 1), (55, 41.5), (62, 37, 1), (56, 31), (46, 31, 1)], [(50, 39), (55, 39), (59, 36.5), (55, 33.5), (50, 34)])
head(p, "tan", [(32, 15), (42, 17), (48, 24), (48.7, 33), (47, 42), (42, 49.5), (35.5, 53), (29, 53), (22.5, 49.5), (17, 42), (15.5, 33), (16.5, 24), (22, 17)])
# Hair that was combed once, on a feast day.
p.part(shape((16, 34, 1), (13.5, 28), (11, 24, 1), (14, 22), (12, 16, 1), (18, 16.5), (18, 10, 1), (24, 12), (27, 5, 1), (31, 10.5), (36, 3, 1), (38, 10), (44, 7, 1), (44, 13), (51, 13, 1), (49, 18), (54, 22, 1), (51, 26), (49.5, 34, 1), (47.5, 28), (45, 23, 1), (41, 24), (39, 20, 1), (35, 24.5), (32, 21, 1), (28, 24), (25, 21, 1), (22, 26), (19, 25, 1)), "fruit2", [
    (shape((46, 8, 1), (56, 20, 1), (52, 36, 1), (47, 30, 1), (47, 20)), "hair2"),
    (stroke((25, 21), (26, 16), (29, 13), width=1), "hair2"),
    (stroke((39, 20), (39, 15), (42, 12), width=1), "hair2"),
    (stroke((16, 22), (19, 18), (24, 15), width=1.8), "fruit3"),
    (stroke((32, 14), (35, 9), width=1.6), "fruit3"),
], "hair0")
# A curl of shaving, caught at the edge of the hair and not noticed.
p.rows(46, 10, {"a": "dirt4", "b": "dirt2", "k": "soil2"}, "..kkkk...", ".kaaaak..", "kaakkbak.", "kak..kak.", "kbk.kbak.", ".k.kbak..", "...kak...", "...kbakk.", "....kbaak", ".....kkk.")
FACE = key("tan", "bark1", "azure0", "azure2", "azure4", "hair2", T="siding7")
# Brows: carried off by the story.
p.rows(19, 27, FACE, "...BBBBB", ".BBBBBBB", "BBB.....")
p.rows(37, 26, FACE, "BBBBB...", "BBBBBBB.", ".....BBB")
p.rows(19, 32, FACE, "..lllll..", ".KKKKKKK.", "KKWIPPIWK", "..WIPPIW.", "..wwiiw..", "...mmm...")
p.rows(37, 32, FACE, "..mmmmm..", ".KKKKKKK.", "KWIPPIWKK", ".WIPPIW..", ".wwiiw...", "..mmm....")
p.dots("linen4", (22, 34), (40, 34))
p.rows(28, 34, FACE, "...hm...", "...hm...", "..lhm...", "..lhhm..", ".lhbbmm.", ".hhbbbmm", ".mbbbbms", "..smmss.")
# Mouth: wide, lopsided, in full flow.
p.rows(23, 42, FACE, "...............dd.", "d...........dddd..", ".dddddddddddTTd...", "..dTTTTTTTTTTd....", "...dssssssssd.....", "....dFFFFFdd......", ".....ddddd........")
p.save("rufus")
