"""Wren, the carpenter's daughter, a child (docs/portrait-sheets/wren.md)."""
from folk import ear, head, key, neck, shirt
from paintbox import Portrait, shape, stroke

p = Portrait()
BROWN = ("bark0", "hair1", "soil2", "skin2")
# The bob, behind.
p.part(shape((13, 28, 1), (11, 40), (11, 52, 1), (17, 53.5), (23, 52, 1), (42, 52, 1), (48, 53.5), (53, 51, 1), (52.5, 40), (51, 28, 1)), BROWN[1], [], BROWN[0])
neck(p, "tan", 28, 37)
shirt(p, ("leaf1", "leaf4", "leaf5", "leaf6"), 16, 49, 60, (27, 38))
head(p, "tan", [(32, 18), (42, 20), (47.5, 28), (47.5, 38), (45, 46), (39.5, 51.5), (34, 54), (30, 54), (24.5, 51.5), (19, 46), (16.5, 38), (17, 28), (22, 20)])
# The bob, in front: straight sides and one hard line of fringe.
p.part(shape((32, 11, 1), (42, 12), (50, 18), (53, 28), (53, 42), (52, 50, 1), (47, 48, 1), (47, 38), (46.5, 30, 1), (18, 30, 1), (17, 38), (17.5, 48, 1), (12, 51, 1), (11, 42), (11, 28), (14, 18), (22, 12)), BROWN[2], [
    (shape((46, 10, 1), (56, 20, 1), (55, 52, 1), (49, 50, 1), (50, 32), (47, 22)), BROWN[1]),
    (stroke((18, 28), (46, 28), width=1.6), BROWN[1]),
    (stroke((15, 24), (19, 18), (27, 15), width=2), BROWN[3]),
    (stroke((14, 33), (14, 44), width=1), BROWN[3]),
], BROWN[0])
ear(p, "tan", [(18, 44, 1), (9, 43.5), (2, 38, 1), (8, 34.5), (18, 35.5, 1)], [(14, 42), (9, 41.5), (5, 38.5), (9, 37), (14, 38)])
ear(p, "tan", [(47, 44, 1), (55, 43), (62, 36.5, 1), (55, 34), (47, 35.5, 1)], [(51, 41.5), (55, 40.5), (59, 37), (55, 36.5), (51, 38)])
# Twigs, still in from the last bush.
p.fill(stroke((40, 15), (44, 9), (46, 5), width=1), "bark1")
p.fill(stroke((44, 10), (49, 7), width=1), "bark1")
p.fill(stroke((20, 15), (17, 10), width=1), "bark1")
p.rows(47, 3, {"a": "leaf5", "b": "leaf3"}, ".aa", "aab", "ab.")
FACE = key("tan", "bark0", "trim0", "bark2", "bark4", "bark2", r="cloth5")
# Eyes: large and grave, on something nobody else has noticed.
p.rows(19, 34, FACE, "...KKKKK.", ".KKWIPPIK", "KKWWIPPIW", "..WWIPPIW", "..WWIPPIw", "...wwiiw.", "....mmm..")
p.rows(36, 34, FACE, "..KKKKK..", ".KWIPPIK.", ".WWIPPIWK", ".WWIPPIW.", ".WWIPPIw.", "..wwiiw..", "...mmm...")
p.dots("linen4", (23, 36), (39, 36))
p.rows(20, 42, FACE, ".rrr", "rrrr", ".rr.")
p.rows(42, 42, FACE, "rrr.", "rrrr", ".rr.")
p.rows(30, 41, FACE, ".hm.", ".hbm", "hbbm", ".ss.")
p.rows(29, 48, FACE, "dddddd", ".FFFF.", "..mm..")
p.idx[53:, 50:] = p.idx[53, 47] = p.idx[0, 0]
p.save("wren")
