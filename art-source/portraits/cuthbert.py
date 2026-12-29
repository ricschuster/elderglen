"""Cuthbert, the reeve (docs/portrait-sheets/cuthbert.md)."""
from folk import collar, ear, head, key, neck, shirt, vest
from paintbox import Portrait, oval, shape, stroke, tone

p = Portrait()
NAVY = ("azure0", "azure0", "azure1", "azure2")
neck(p, "fair", 27, 39)
shirt(p, NAVY, 9, 56, 58.5)
vest(p, ("silver0", "silver0", "silver1", "silver2"), 16, 50)
collar(p, NAVY, (25, 50), (40, 50), (32, 57))
ear(p, "fair", [(20, 40, 1), (11, 39), (4, 32, 1), (10, 29.5), (20, 30.5, 1)], [(16, 37.5), (11, 36.5), (7, 32.5), (11, 32), (16, 33)])
ear(p, "fair", [(45, 40, 1), (54, 39), (61, 32, 1), (55, 29.5), (45, 30.5, 1)], [(49, 37.5), (54, 36.5), (58, 32.5), (54, 32), (49, 33)])
head(p, "fair", [(32, 12), (41, 14), (46.5, 22), (47.3, 32), (45.5, 41), (41, 48), (36, 51.5), (29, 51.5), (24, 48), (19, 41), (17, 32), (18, 22), (23, 14)],
     ((14, 8, 1), (38, 8, 1), (40, 22), (37, 33), (32, 40), (28, 46), (23, 52, 1), (12, 50, 1)))
# Hair swept straight back, not a strand out of office.
p.part(shape((17.5, 33, 1), (14.5, 26), (15, 17), (20, 10), (28, 6.5), (37, 6), (45, 9), (50, 16), (50.5, 26), (47.5, 33, 1), (47, 27), (45, 21.5), (40, 18.5), (33, 18), (28, 20.5), (23.5, 25, 1), (22, 23), (19, 28)), "silver5", [
    (shape((45, 5, 1), (54, 14, 1), (52, 35, 1), (46.5, 34, 1), (47.5, 22)), "silver4"),
    (stroke((28, 19), (29, 13), (34, 9), width=1), "silver4"),
    (stroke((36, 17), (37, 12), (43, 10), width=1), "silver4"),
    (stroke((20, 20), (21, 15), (25, 10), width=1), "silver4"),
    (stroke((17, 22), (18, 16), (22, 11.5), width=1.6), "linen4"),
    (stroke((29, 13), (32, 10.5), width=1.4), "linen4"),
], "silver2")
# Side whiskers, brushed forward and level with each other.
skin = (p.idx == tone("skin5")) | (p.idx == tone("skin4"))
p.fill(shape((16, 30, 1), (20.5, 31, 1), (21, 36), (24, 41), (25, 45, 1), (18, 45, 1)), "silver5", skin)
p.fill(shape((49, 30, 1), (44.5, 31, 1), (44, 36), (41.5, 41), (40, 45, 1), (47, 45, 1)), "silver4", skin)
FACE = key("fair", "azure0", "azure0", "azure2", "azure3", "wool3", s="skin3", m="skin4", l="skin5", h="linen4")
p.rows(20, 25, FACE, "..BBBBB.", "BBBBBBBB")
p.rows(36, 25, FACE, ".BBBBB..", "BBBBBBBB")
# Eyes: lids half down, looking over the rim of the matter.
p.rows(19, 29, FACE, "..mmmmm..", ".smmmmms.", ".KKKKKKK.", "KWIPPIWWK", ".wwiiww..", "..mmmm...")
p.rows(36, 29, FACE, "..mmmmm..", ".smmmmms.", ".KKKKKKK.", "KWIPPIWWK", ".wwiiww..", "..mmmm...")
p.dots("linen4", (22, 32), (39, 32))
p.rows(28, 30, FACE, "....m...", "....m...", "...hm...", "...hms..", "...hms..", "..hhms..", ".mhhmms.", ".smmdms.", "..s.ss..")
# Mouth: small and official.
p.rows(28, 43, FACE, "ddddddd", ".FFFFF.", "..mmm..")
# The chain of office: broad links and the seal.
for x, y in [(15, 57), (18.5, 60), (22.5, 62.5), (50, 57), (46.5, 60), (42.5, 62.5)]:
    p.part(oval(x, y, 2.6, 2.2), "gold2", [(oval(x - 0.8, y - 0.8, 1, 1), "gold4"), (oval(x + 0.4, y + 0.4, 0.8, 0.7), "gold1")], "gold0")
# The letter, never far from its pocket.
p.part(shape((36, 58, 1), (41, 57, 1), (42, 65, 1), (37, 65, 1)), "cream4", [], "cream1")
p.save("cuthbert")
