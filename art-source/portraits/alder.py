"""Alder, the gardener (docs/portrait-sheets/alder.md)."""
from folk import bib, collar, ear, head, key, neck, shirt
from paintbox import Portrait, shape, stroke, tone

p = Portrait()
GRASS = ("leaf1", "leaf3", "leaf4", "leaf5")
# Hair behind the jaw.
p.part(shape((14, 24, 1), (12, 38), (12, 47, 1), (16, 46), (18, 51, 1), (24, 47, 1), (42, 47, 1), (47, 51, 1), (49, 46), (53, 47, 1), (52, 36), (50, 24, 1)), "timber1", [], "bark1")
neck(p, "tan", 25, 40)
shirt(p, GRASS, 8, 57, 59)
collar(p, GRASS)
bib(p, ("bark1", "soil2", "bark3", "bark4"), 15, 50)
head(p, "tan", [(32, 13), (42, 15), (47.5, 23), (48, 34), (46.8, 43), (44, 49.8), (38, 53.2), (27, 53.2), (21, 49.8), (17.4, 43), (16, 34), (16.5, 23), (22, 15)])
# Shaggy locks to the jaw, a side fringe.
p.part(shape((34, 8, 1), (24, 9), (15, 14), (11.5, 24), (11, 36), (13, 45, 1), (16, 42), (18, 47, 1), (19.5, 38), (19, 30), (22, 27, 1), (23, 24), (28, 25, 1), (31, 20), (36, 15, 1)), "timber2", [
    (stroke((25, 14), (19, 21), (15.5, 34), width=1.2), "timber1"),
    (stroke((31, 13), (26, 18), (24, 23), width=1), "timber1"),
    (stroke((15, 24), (18, 16), (25, 11.5), width=1.8), "post3"),
], "bark1")
p.part(shape((31, 9, 1), (41, 9), (49, 14), (53, 24), (53, 36), (50, 46, 1), (48, 41), (46, 45, 1), (45.5, 36), (46, 28), (42, 25, 1), (41, 21), (37, 20, 1), (33, 14)), "timber2", [
    (shape((47, 10, 1), (56, 22, 1), (54, 48, 1), (49, 46, 1), (50, 30)), "timber1"),
    (stroke((36, 13), (44, 18), (48, 28), width=1), "timber1"),
], "bark1")
ear(p, "tan", [(18, 41, 1), (10, 41), (4, 38.5), (1, 34, 1), (8, 31.5), (18, 32.5, 1)], [(14, 39), (9, 38.5), (5, 35.5), (9, 34), (14, 35)])
ear(p, "tan", [(46, 41, 1), (54, 42), (59, 41), (63, 37, 1), (56, 32), (46, 32, 1)], [(50, 39), (54, 39.5), (59, 37.5), (55, 34.5), (50, 35)])
# A seedling behind the ear, forgotten.
p.fill(stroke((47, 31), (51, 24), (52, 19), width=1), "leaf3")
p.rows(48, 14, {"a": "leaf5", "b": "leaf4", "c": "leaf2"}, ".aa...bb", "aabc.abb", ".abcabbc", "..bcbbc.", "...cbc..")
# A day or two without a razor.
jaw = shape((16, 41, 1), (22, 43), (27, 44), (32, 42.5), (37, 44), (43, 43), (48, 41, 1), (48, 54, 1), (16, 54, 1))
for y in range(41, 53):
    for x in range(17 + y // 2 % 2, 48, 2):
        if jaw[y, x] and y % 2 and p.idx[y, x] in (tone("skin3"), tone("skin4")):
            p.idx[y, x] -= 1
FACE = key("tan", "bark1", "leaf0", "leaf3", "leaf5", "timber1")
p.rows(20, 28, FACE, "..BBBBBB", "BBBBBBB.")
p.rows(36, 28, FACE, "BBBBBB..", ".BBBBBBB")
# Eyes: drowsy, creased in good humour.
p.rows(19, 32, FACE, "..mmmmm..", ".KKKKKKKK", "KKWIPPIWK", "..wIPPIw.", "...llll..")
p.rows(36, 32, FACE, "..mmmmm..", "KKKKKKKK.", "KWIPPIWKK", ".wIPPIw..", "..mmmm...")
p.dots("linen4", (22, 34), (39, 34))
p.rows(28, 34, FACE, "...hm...", "...hm...", "..lhm...", "..lhhm..", ".lhhhmm.", "llhhlmmm", "mllbbmms", ".smmmss.")
p.rows(26, 45, FACE, "d.........d", ".ddddddddd.", "...mmmmm...")
p.save("alder")
