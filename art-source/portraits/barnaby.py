"""Barnaby, the hat-maker's brother (docs/portrait-sheets/barnaby.md)."""
from folk import collar, ear, head, key, neck, shirt, vest
from paintbox import Portrait, shape, stroke

p = Portrait()
TEAL = ("water0", "water2", "water3", "water4")
neck(p, "fair", 27, 38)
shirt(p, TEAL, 11, 54, 59)
vest(p, ("paint1", "paint2", "paint3", "paint4"), 17, 48)
collar(p, TEAL, (25, 51), (40, 51), (32, 58))
ear(p, "fair", [(20, 41, 1), (11, 40), (4, 34, 1), (10, 31), (20, 31.5, 1)], [(16, 38.5), (11, 37.5), (7, 34), (11, 33.5), (16, 34)])
ear(p, "fair", [(45, 41, 1), (54, 41), (61, 36.5, 1), (55, 31.5), (45, 31.5, 1)], [(49, 38.5), (54, 38.5), (58, 36), (54, 34), (49, 34)])
head(p, "fair", [(32, 13), (41, 15), (46.8, 23), (47.3, 33), (45, 41.5), (40, 48.5), (34.5, 52.5), (30.5, 52.5), (25, 48.5), (19.5, 41.5), (17, 33), (17.5, 23), (23, 15)])
# Short gold hair at the sides, and the quiff.
p.part(shape((17.5, 36, 1), (15, 30), (15, 20, 1), (22, 18, 1), (21, 24), (19, 29, 1)), "gold2", [(stroke((17, 22), (17, 30), width=1.2), "gold3")], "gold0")
p.part(shape((47, 36, 1), (50, 30), (50, 20, 1), (42, 18, 1), (44, 24), (46, 29, 1)), "gold1", [], "gold0")
# The quiff, sprung out from under the brim and swept across.
p.part(shape((20, 17, 1), (45, 16, 1), (46.5, 18.5), (51, 19.5, 1), (47, 22.5), (40, 23), (34, 25), (27, 27, 1), (28, 25), (22, 25.5, 1), (20.5, 22)), "gold3", [
    (stroke((24, 24), (31, 23), (37, 21.5), width=1), "gold2"), (stroke((38, 21.5), (43, 21), (48, 20), width=1), "gold2"),
    (stroke((24, 21), (30, 20.5), (35, 22.5), width=1.4), "gold4")], "gold0")
# The hat: narrow, sat well back.
p.part(shape((17, 17, 1), (17.5, 9), (21, 3.5), (31, 5), (41, 2), (46, 8), (47.5, 15, 1), (32, 19)), "shingle3", [
    (shape((39, 1, 1), (49, 4, 1), (49, 17, 1), (40, 19, 1), (42, 9)), "shingle2"), (stroke((21, 11), (23, 6.5), width=1.8), "shingle4")], "shingle1")
p.part(shape((17, 10.5, 1), (32, 13), (47, 9, 1), (47.5, 13.5, 1), (32, 18), (17, 16, 1)), "cloth1", [], "cloth0")
p.part(shape((9, 14, 1), (18, 15), (32, 16.5), (46, 13.5), (55, 9, 1), (54, 14), (45, 18), (32, 20.5), (18, 19.5), (10, 17.5)), "shingle3", [
    (stroke((12, 17), (30, 19.5), (46, 17), (53, 12.5), width=1.4), "shingle2")], "shingle1")
# The pencil stub, where it was lost this morning.
p.part(shape((43.5, 15, 1), (48, 3, 1), (51, 4, 1), (47, 15.5, 1)), "cloth4", [(stroke((47, 14), (50, 5), width=1), "cloth3")], "cloth0")
p.rows(48, 0, {"k": "bark0", "a": "siding5", "b": "dirt2"}, "..k.", ".aab", ".aab", ".aab")
FACE = key("fair", "bark1", "root0", "root2", "root4", "bloom0", s="skin3", m="skin4", l="skin5", h="linen4")
p.rows(20, 28, FACE, "..BBBB.", "BBB..BB")
p.rows(37, 27, FACE, ".BBBB..", "BB..BBB")
# Eyes: perfectly innocent.
p.rows(19, 32, FACE, "..mmmmm..", ".KKKKKKK.", "KWIPPIWWK", ".WIPPIWW.", ".WIiiIw..", "..wiiw...", "...mm....")
p.rows(36, 32, FACE, "..mmmmm..", ".KKKKKKK.", "KWWIPPIWK", ".WWIPPIW.", "..wIiiIW.", "...wiiw..", "....mm...")
p.dots("linen4", (21, 34), (39, 34))
p.rows(29, 34, FACE, "..m...", "..m...", ".hm...", ".hms..", "hhhms.", ".hmms.", "..sds.")
# Mouth: not innocent at all.
p.rows(26, 43, FACE, "..........d.", ".........dd.", "ddddddddd...", ".FFFFFF.....", "..FFF.......")
p.save("barnaby")
