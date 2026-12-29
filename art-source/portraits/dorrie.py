"""Dorrie, the store keeper's partner (docs/portrait-sheets/dorrie.md)."""
from folk import curls, ear, head, key, neck, shirt
from paintbox import Portrait, shape, stroke

p = Portrait()
curls(p, ("bark0", "timber0", "wool0", "wool1"), [(17, 30, 6, 7), (48, 29, 6, 7), (18, 39, 5, 5), (47, 39, 5, 5)])
neck(p, "deep")
shirt(p, ("gold0", "gold1", "gold2", "gold3"), 11, 55, 60)
ear(p, "deep", [(19, 42, 1), (10, 41), (3, 36.5, 1), (9, 32), (19, 32.5, 1)], [(15, 39.5), (10, 39), (6, 36.5), (10, 34), (15, 35)])
ear(p, "deep", [(46, 41, 1), (55, 39), (61, 33, 1), (55, 30.5), (46, 32, 1)], [(50, 38.5), (54, 37), (58, 33.5), (54, 33), (50, 34.5)])
head(p, "deep", [(32, 15), (41, 17), (46.5, 24), (47.5, 33), (45.5, 41), (40, 47.5), (34, 51.5), (30.5, 51.5), (24.5, 48), (19.5, 41.5), (17, 33), (18, 24), (23, 17)])
curls(p, ("bark0", "timber0", "wool0", "wool1"), [
    (32, 13, 7, 5), (23, 15, 6, 5), (41, 14, 6, 5), (16.5, 21, 5, 5), (48, 21, 5, 5), (28, 18, 4, 3.5), (37, 17.5, 4, 3.5), (21, 21, 4, 4),
    (45, 21, 3.5, 4), (15.5, 28, 3.5, 4), (49, 28, 3.5, 4)])
FACE = key("deep", "bark0", "trim0", "bark2", "bark4", "bark0")
# Brows: one always a little higher than the other.
p.rows(21, 27, FACE, ".BBBBB.", "BB...BB")
p.rows(36, 26, FACE, ".BBBBB.", "BB...BB")
# Eyes: composed, all attention.
p.rows(19, 31, FACE, "...mmmmm.", ".KKKKKKKK", "KKWIPPIWK", "..WIPPIW.", "..wwiiw..", "...mmm...")
p.rows(36, 31, FACE, ".mmmmm...", "KKKKKKKK.", "KWIPPIWKK", ".WIPPIW..", ".wwiiw...", "..mmm....")
p.dots("linen4", (22, 33), (39, 33))
# Nose: soft and rounded.
p.rows(29, 34, FACE, "..lm..", "..lm..", "..lm..", ".llmm.", ".hllmm", "lllbmm", "dmbmdm", ".mmmm.")
# Mouth: closed and even.
p.rows(26, 45, FACE, "d..........", ".ddddddddd.", "...FFFFF...", "....FFF....")
p.save("dorrie")
