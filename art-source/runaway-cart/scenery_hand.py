"""The hand pass on the scenery: shapes and pixels placed by hand over the drafts.

Starts from `scenery_seed.py`'s pictures (frozen) and always gives the same result. After this
pass the PNGs are the source: it refuses to overwrite a picture unless given `--force`.

    python3 art-source/runaway-cart/scenery_hand.py [--force]
"""
from scenery_kit import C, save
from scenery_seed import LIGHT, MID, NEAR, PICS, arch

P = PICS


def tufts(p, ground, c, spots):
    """Grass on a ridge: a few blades here and there, never a line."""
    n = len(ground)
    for x, tall in spots:
        for dx, h in ((-2, tall - 2), (0, tall), (1, tall - 1), (3, tall - 2)):
            g = ground[(x + dx) % n]
            p.rect(c, x + dx, g - h, 1, h + 1)


def top_of(p):
    """The first painted row of each column."""
    a = p.a
    return [int((a[:, x] > 0).argmax()) for x in range(p.w)]


# ---------------------------------------------------------------- 1 The Pit Head
p = P["pit-sky"]
for x, y in ((52, 24), (171, 47), (290, 16), (348, 70)):  # four larger stars, a little cross each
    p.dots("glass0", (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
    p.dots("shoal4", (x, y))
p.dots("glass0", (204, 20), (210, 24), (217, 25), (223, 30), (222, 38), (233, 39), (235, 31))  # the Cart, a star picture
p = P["pit-far"]
for x0, y0, pts in ((185, 8, ((0, 0), (-5, 7), (-3, 11), (-10, 19), (-7, 20), (-3, 15), (1, 24), (2, 9))),
                    (395, 20, ((0, 0), (-5, 6), (-4, 10), (-9, 16), (-3, 12), (0, 19), (1, 8)))):
    p.poly("shoal0", *[(x0 + x, y0 + y) for x, y in pts])  # old snow on the two high tops
for pts in (((60, 60), (54, 70), (57, 72), (50, 84), (60, 73), (58, 69)), ((262, 62), (256, 72), (259, 75), (252, 86), (263, 76)),
            ((340, 66), (348, 76), (345, 79), (354, 88), (343, 80)), ((140, 58), (133, 68), (137, 71), (128, 82), (141, 72)),
            ((440, 66), (447, 74), (444, 78), (452, 86), (440, 79))):
    p.poly("water1", *pts)  # gullies
p = P["pit-near"]
p.swap("water1", "azure0", 0, 0, 512, 80)
g = top_of(p)
for x, n, d in ((8, 14, 3), (130, 9, 5), (176, 16, 3), (252, 10, 4), (336, 11, 5), (396, 15, 3), (440, 9, 4), (490, 13, 3)):
    for k in range(n):  # moonlit turf, broken and short
        if k % 5 != 3:
            p.rect("water1", x + k, g[x + k] + 1, 1, max(1, d - abs(k - n // 2) // 2))
for x, y in ((156, 62), (160, 60), (304, 56), (380, 66), (384, 64), (66, 50), (470, 60)):
    p.poly("water0", (x, y), (x + 4, y - 3), (x + 9, y - 1), (x + 11, y + 1))
p.line("water0", (108, 24), (113, 27), (118, 28), (124, 32))  # a cable down from the shed
p.rect("water0", 291, 14, 2, 8)  # its chimney, and a thread of smoke
p.dots("water1", (292, 11), (293, 9), (293, 8), (292, 6), (291, 5), (292, 3))
p = P["pit-tower"]
p.rect("water0", 30, 0, 8, 3)
p.poly("water0", (26, 4), (34, -3), (42, 4))
p.line("water0", (21, 19), (4, 110))  # the haul rope
p.line("azure1", (22, 10), (26, 6), (31, 4))
p.line("azure1", (20, 16), (20, 19))
p.line("azure1", (28, 36), (17, 100))
p.dots("azure1", (30, 24), (29, 29), (34, 16), (33, 17))
p.rect("gold2", 33, 33, 2, 1)
p = P["pit-shed"]
p.rect("azure1", 24, 3, 4, 1)
p.rect("gold1", 9, 31, 4, 9), p.line("gold0", (8, 30), (13, 30)), p.line("gold0", (8, 30), (8, 39))  # the open door
p.rect("water0", 11, 33, 1, 5)
p.line("azure1", (38, 24), (43, 21))
p.rows(0, 34, ["..aa", ".abb", "abbb", "abbb", "bbbb", "bbbb"], {"a": "azure1", "b": "water0"})
p = P["pit-heap"]
p.poly("_", (0, 0), (20, 0), (9, 10), (0, 20))
p.poly("_", (40, 0), (63, 0), (63, 22), (54, 12))
for x, y in ((13, 9), (6, 16), (18, 4), (48, 9), (56, 16), (41, 2)):  # lumps of rock on its back
    p.oval("water0", x - 3, y - 1, 7, 6)
p.line("_", (0, 0), (63, 0))
for x, y in ((10, 9), (4, 16), (16, 4), (26, 8), (33, 15), (20, 17)):
    p.line("azure1", (x, y), (x + 3, y - 1))

# ---------------------------------------------------------------- 2 The Long Drop
p = P["drop-moon"]
p.poly("shoal2", (23, 20), (32, 17), (37, 21), (33, 27), (36, 31), (27, 32), (21, 27))
p.poly("shoal2", (35, 33), (45, 30), (48, 36), (42, 42), (36, 39))
p.oval("shoal3", 25, 21, 4, 4), p.oval("shoal3", 40, 33, 4, 4)
p.line("shoal4", (12, 27), (14, 21), (18, 16), (23, 13))
p.line("shoal4", (13, 27), (15, 22), (19, 17))
p.dots("shoal2", (17, 33), (18, 40), (29, 47), (48, 25), (31, 13))
p = P["drop-far"]
for pts in (((206, 6), (200, 14), (196, 24), (199, 23), (195, 33), (201, 27), (202, 34), (205, 25), (207, 18)),
            ((40, 30), (34, 39), (35, 41), (29, 50), (35, 46), (36, 52), (40, 43)),
            ((372, 20), (366, 28), (367, 31), (361, 41), (368, 35), (369, 41), (372, 33))):
    p.poly("shoal2", *pts)  # snow fields that run down in tongues
for pts in (((206, 52), (212, 62), (208, 64), (217, 78), (209, 72), (204, 62)), ((300, 72), (306, 82), (303, 84), (311, 96), (302, 90)),
            ((80, 70), (86, 80), (83, 83), (92, 94), (81, 86))):
    p.poly("azure1", *pts)
for pts in (((172, 62), (164, 76), (167, 78), (160, 90), (172, 80)), ((262, 66), (256, 78), (258, 80), (252, 92), (264, 82))):
    p.poly("shoal1", *pts)
p = P["drop-mist"]
for x, y, w, c in ((30, 27, 40, "shoal0"), (150, 24, 52, "shoal0"), (262, 28, 36, "shoal0"), (70, 44, 46, "shoal1"),
                   (206, 46, 40, "shoal1"), (330, 42, 44, "shoal1")):
    p.oval(c, x, y, w, 4)  # wisps
    p.oval(c, x + w // 3, y - 2, w // 2, 4)
p = P["drop-near"]
for pts in (((252, 68), (246, 78), (249, 80), (243, 90), (254, 82)), ((150, 46), (156, 56), (153, 58), (162, 72), (151, 64))):
    p.poly("water0", *pts)
for x, h in ((198, 11), (205, 15), (211, 9), (300, 12), (307, 8), (404, 14), (397, 9), (70, 12), (77, 8)):  # crooked little pines
    y = top_of(p)[x]
    p.rect("azure0", x, y - h, 1, h + 2)
    for k in range(3, h, 3):
        p.line("azure0", (x - 1 - k // 3, y - h + k + 1), (x, y - h + k - 1), (x + 1 + k // 4, y - h + k + 1))
p = P["drop-spire"]
p.poly("azure0", (26, 36), (34, 34), (37, 40), (30, 48))  # a step, a tuft, cracks
p.line("azure1", (27, 36), (34, 34))
p.dots("azure0", (35, 33), (36, 31), (34, 32), (37, 33))
p.line("water0", (28, 52), (31, 60), (29, 66), (33, 76))
p.line("water0", (20, 82), (17, 90), (19, 97))
p.line("water0", (32, 90), (35, 99), (33, 108))
p.line("shoal0", (21, 2), (20, 8), (19, 14))
p = P["drop-hut"]
p.rect("water0", 30, 9, 3, 6), p.dots("shoal1", (31, 7), (32, 5), (32, 4), (31, 2))
p.line("azure1", (13, 24), (9, 31), (11, 33), (5, 41))
p.line("azure1", (42, 27), (40, 33))
p.line("gold1", (26, 28), (24, 33)), p.line("gold0", (28, 28), (29, 32))  # light on the step
p = P["drop-cloud"]
p.poly("shoal0", (18, 18), (30, 14), (52, 15), (66, 13), (82, 18))
p.oval("shoal2", 30, 4, 18, 3), p.oval("shoal2", 60, 9, 16, 3)
p.oval("shoal1", 30, 6, 20, 4), p.oval("shoal1", 60, 11, 18, 4)

# ---------------------------------------------------------------- 3 The Water Wheels
p = P["gorge-wall"]
for x, y, n in ((30, 20, 11), (104, 70, 14), (177, 130, 10), (243, 28, 12), (300, 96, 15), (352, 168, 11), (70, 170, 12), (214, 186, 9)):
    p.line("sage2", (x, y), (x - 1, y + n))  # wet streaks under a crack
    p.line("sage2", (x + 3, y + 4), (x + 3, y + n - 2))
    p.dots("sage3", (x, y + 2), (x - 1, y + n - 3))
for x, y in ((48, 112), (152, 36), (268, 160), (332, 44), (196, 76)):  # moss cushions
    p.rows(x, y, [".aaa...", "aabbaa.", "abbbbba", ".bb.bb.", "..b..b."], {"a": "needle2", "b": "needle1"})
p = P["gorge-far"]
for pts in (((46, 30), (54, 34), (51, 44), (57, 58), (50, 52), (44, 40)), ((240, 96), (250, 101), (247, 112), (254, 126), (244, 118)),
            ((334, 150), (341, 154), (339, 166), (345, 178), (335, 168)), ((138, 176), (145, 180), (142, 192), (136, 186))):
    p.poly("sage0", *pts)
for x, y, n in ((44, 70, 13), (238, 20, 16), (234, 160, 12), (330, 60, 12), (134, 110, 12), (60, 190, 10)):
    p.line("sage1", (x, y), (x + 1, y + n))
    p.dots("sage2", (x, y + 3), (x + 1, y + n - 4))
p = P["gorge-near"]
for x, y, w in ((50, 14, 9), (244, 20, 10), (338, 30, 8), (160, 28, 8), (10, 37, 9), (98, 45, 9)):
    p.line("sage1", (x, y + 3), (x + 2, y + 1), (x + w, y))  # the wet edge, short
    p.dots("sage2", (x + 3, y + 1), (x + 4, y + 1))
for pts in (((66, 30), (70, 40), (66, 46), (71, 56)), ((262, 34), (266, 44), (262, 52)), ((350, 44), (347, 52), (352, 60)),
            ((172, 40), (169, 50), (174, 58)), ((26, 48), (23, 56), (28, 62))):
    p.line("needle0", *pts)
for x in (82, 138, 231, 320):  # reeds between the boulders
    p.line("needle1", (x, 58), (x - 2, 42)), p.line("needle1", (x + 2, 58), (x + 3, 38)), p.line("needle1", (x + 5, 58), (x + 9, 45))
for f in range(3):
    p = P[f"gorge-fall-{f}"]
    for k, (x, y) in enumerate(((2, 5), (17, 12), (2, 21), (17, 29), (3, 38), (16, 44))):
        yy = y + 16 * f
        p.line("_", (x, yy), (x, yy + 4))  # ragged sides
    for x, y, n in ((4, 9, 12), (15, 25, 11), (10, 40, 9)):
        p.line("sage1", (x, y + 16 * f), (x, y + 16 * f + n))  # the rock shows through
    p.dots("sage4", (7, 4 + 16 * f), (12, 27 + 16 * f))
    q = P[f"gorge-foam-{f}"]
    for x, y in (((9, 4), (40, 6)), ((13, 2), (36, 3)), ((6, 6), (43, 4)))[f]:
        q.rect("sage3", x, y, 2, 1), q.dots("sage2", (x + 5, y + 3))
    q.rect("_", 0, 19, 4, 1), q.rect("_", 44, 19, 4, 1)
    q.line("sage4", (16 + 3 * f, 13), (19 + 3 * f, 13)), q.line("sage4", (30 - 2 * f, 15), (32 - 2 * f, 15))
p = P["gorge-lip"]
p.line("needle1", (4, 3), (9, 1), (16, 1)), p.line("sage2", (11, 7), (24, 7)), p.line("sage3", (13, 8), (21, 8))
p.rows(1, 8, ["aba", "a.a", "..a"], {"a": "needle2", "b": "needle1"})
p = P["gorge-fern"]
p.rect("_", 0, 0, 44, 34)
p.poly("sage0", (8, 0), (37, 0), (33, 5), (25, 7), (15, 6))
for c, pts in (("needle1", ((15, 4), (9, 8), (5, 15), (4, 22))), ("needle1", ((30, 4), (36, 9), (39, 16), (39, 22))),
               ("needle2", ((18, 5), (13, 12), (12, 20), (13, 28))), ("needle2", ((27, 5), (31, 12), (32, 21), (30, 29))),
               ("needle2", ((22, 5), (21, 14), (23, 24), (22, 32)))):
    p.line(c, *pts)  # five fronds, leaflets in pairs, shorter to the tip
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for t in (0, .33, .66):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            n = max(1, round(4 - y / 9))
            p.line(c, (x - n, y + 2), (x, y), (x + n, y + 2))
p.dots("sage2", (13, 12), (31, 12), (21, 15), (18, 7), (27, 8))

# ---------------------------------------------------------------- 4 The Bell Line
p = P["hall-wall"]
for x, y in ((48, 10), (240, 10), (192, 118), (0, 118)):  # keystones with a cut knot on every other arch
    p.poly("wool1", (x - 5, y - 4), (x + 5, y - 4), (x + 3, y + 7), (x - 3, y + 7))
    p.poly("limewash0", (x - 3, y - 3), (x + 3, y - 3), (x + 2, y + 5), (x - 2, y + 5))
    p.line("wool1", (x - 1, y - 1), (x + 1, y + 1), (x - 1, y + 3)), p.line("wool1", (x + 1, y - 1), (x - 1, y + 1), (x + 1, y + 3))
for x, y in ((144, 40), (336, 40), (96, 148), (288, 148)):  # far lights, deep in the hall
    p.dots("gold0", (x - 12, y + 24), (x + 12, y + 30), (x - 12, y + 23))
    p.dots("gold1", (x + 12, y + 29))
for x, y in ((240, 10), (96, 118)):  # a statue stands in two of the arches
    p.rows(x - 11, y + 32, [
        "........aaaaaa........", ".......aabbbbaa.......", "......aabbbbbbaa......", "......abbccccbba......",
        "......abbbbbbbba......", "......aabbbbbbaa......", ".......abbbbbba.......", "....aaaaabbbbaaaaa....",
        "...aabbbbbbbbbbbbaa...", "..aabbbbbbbbbbbbbbaa..", "..abbbaabbbbbbaabbba..", "..abbaaaabbbbaaaabba..",
        "..abbba.aabbaa.abbba..", "..aabbbaaaaaaaabbbaa..", "...aabbbbbccbbbbbaa...", "....aabbbbccbbbbaa....",
        ".....abbbbccbbbba.....", ".....abbbbccbbbba....."], {"a": "root0", "b": "wool1", "c": "wool0"})
    for k in range(42):
        p.rect("wool1", x - 6, y + 50 + k, 12, 1), p.rect("wool0", x - 1, y + 50 + k, 2, 1), p.rect("root0", x - 7, y + 50 + k, 1, 1)
for pts in (((92, 30), (95, 38), (92, 43), (97, 52)), ((286, 78), (283, 86), (288, 92)), ((142, 130), (146, 138), (143, 146)),
            ((338, 170), (335, 180), (340, 188))):
    p.line("wool1", *pts)
p = P["hall-pillar"]
for x in (60, 252):
    for y in (52, 82, 160, 192):  # bands cut round the pillar: a broken key pattern
        for k in range(3):
            p.rows(x + 4 + k * 9, y, ["aaaaa.", "a...a.", "a.a.a.", "aaa.a."], {"a": "wool0" if k else "wool1"})
    p.line("wool0", (x + 24, 90), (x + 27, 98), (x + 24, 104), (x + 28, 116))
    p.dots("wool1", (x + 12, 31), (x + 13, 31), (x + 2, 32), (x + 2, 140))
p = P["hall-lantern"]
p.rect("_", 0, 6, 17, 24)
p.rows(1, 6, [
    ".......a.......", "......aba......", ".....abaaa.....", "....abaaaaa....", "...aaaaaaaaa...", "..aabccccdaaa..",
    "...acdeeedca...", "...acdefedca...", "...acefffeca...", "...acefgfeca...", "...acefffeca...",
    "...acdefedca...", "...accdddcca...", "...aaaaaaaaa...", "....abaaaaa....", "......aaa......", ".......a......."],
    {"a": "wool0", "b": "limewash1", "c": "gold0", "d": "gold1", "e": "gold2", "f": "gold3", "g": "gold4"})
P["cellar-lamp"].put(p.a)
p = P["hall-face"]
p.put(p.a * 0)
p.poly("wool1", (10, 22), (32, 14), (54, 22), (56, 46), (48, 68), (32, 83), (16, 68), (8, 46))
p.poly("wool1", (9, 22), (11, 4), (20, 12), (32, 0), (44, 12), (53, 4), (55, 22))  # crown
p.line("limewash0", (11, 5), (20, 13), (32, 1)), p.line("limewash0", (9, 22), (32, 15), (54, 22))
for x in (15, 32, 49):
    p.poly("root0", (x - 2, 15), (x, 12), (x + 2, 15), (x, 18))
p.poly("wool0", (14, 31), (28, 34), (27, 39), (17, 37)), p.poly("wool0", (50, 31), (36, 34), (37, 39), (47, 37))  # eyes under brows
p.line("limewash0", (13, 29), (28, 32)), p.line("limewash0", (36, 32), (51, 29))
p.poly("limewash0", (30, 33), (34, 33), (37, 46), (27, 46)), p.line("wool0", (27, 47), (37, 47))
p.line("wool0", (35, 34), (38, 46))
p.poly("wool0", (18, 49), (30, 50), (34, 50), (46, 49), (40, 54), (24, 54))  # moustache over the plaits
for x, n in ((17, 66), (24, 74), (32, 80), (40, 74), (47, 66)):
    for y in range(55, n, 4):
        p.line("wool0", (x - 2, y), (x, y + 2), (x + 2, y))
        p.dots("limewash0", (x - 1, y - 1))
p.line("wool0", (20, 56), (20, 68)), p.line("wool0", (28, 56), (28, 77)), p.line("wool0", (36, 56), (36, 77)), p.line("wool0", (44, 56), (44, 68))
p.line("root0", (46, 20), (52, 30), (49, 40))
p = P["hall-banner"]
p.rect("wool0", 0, 0, 24, 2)
p.rows(6, 12, [  # a bell in its weave
    "....bb.....", "...bbbb....", "..bbbbbb...", "..bbbbbb...", "..bbbbbb...", ".bbbbbbbb..", "bbbbbbbbbb.", "....bb....."],
    {"b": "limewash0"})
p.line("wool0", (17, 4), (16, 20), (18, 34), (17, 44)), p.line("limewash0", (5, 5), (6, 22), (5, 44))
p.line("root0", (4, 27), (19, 27)), p.line("root0", (4, 31), (19, 31))
for x in (6, 10, 14, 18):
    p.dots("limewash0", (x, 29))

# ---------------------------------------------------------------- 5 The Hanging Track
p = P["cave-wall"]
for x, y in ((40, 60), (122, 150), (190, 34), (262, 118), (330, 190), (90, 200), (300, 30), (214, 172)):  # glints in the rock
    p.rows(x, y, ["..a..", ".ab..", "aabaa", "..a..", ".a..."], {"a": "azure1", "b": "water3"})
for x, y in ((48, 66), (116, 158), (197, 41), (270, 112), (322, 184), (98, 194)):
    p.dots("water3", (x, y)), p.dots("azure2", (x + 3, y + 2))
for pts in (((20, 130), (30, 124), (38, 127), (34, 134), (24, 137)), ((150, 84), (162, 80), (168, 86), (158, 92)),
            ((240, 60), (250, 55), (258, 60), (248, 67)), ((352, 90), (362, 86), (368, 94), (358, 98))):
    p.poly("root0", *pts)
p = P["cave-top"]
for x, y0, y1 in ((22, 20, 46), (94, 16, 60), (206, 18, 52), (280, 14, 42), (320, 18, 66)):
    p.line("root1", (x + 5, y0), (x + 2, (y0 + y1) // 2), (x + 2, y1))
g = [0] * 384
for x, w, d in ((4, 24, 7), (66, 22, 9), (112, 16, 6), (142, 14, 7), (178, 20, 9), (224, 12, 6), (248, 18, 8), (296, 20, 9), (334, 14, 6), (364, 22, 8)):
    p.oval("root0", x, 12 - d, w, d * 2)  # the roof sags between the teeth
p.dots("azure2", (92, 83), (318, 86), (204, 69), (20, 59))  # a drop on the longest
p = P["cave-low"]
for x, w, d in ((26, 30, 8), (64, 26, 10), (116, 24, 7), (158, 26, 9), (210, 22, 8), (284, 24, 9), (328, 24, 8), (366, 24, 7)):
    p.oval("water0", x, 66 - d, w, d * 2)
for x, y0, y1 in ((98, 22, 60), (188, 32, 62), (264, 26, 58), (12, 36, 62)):
    p.line("azure0", (x, y0), (x - 3, (y0 + y1) // 2), (x - 7, y1))
for x, y in ((74, 57), (222, 59), (338, 58)):  # small crystals in the rubble
    p.rows(x, y, ["..a..", "a.ab.", "abab.", "ababb"], {"a": "water3", "b": "azure2"})
p.rect("water0", 0, 81, 384, 3), P["cave-top"].rect("root0", 0, 0, 384, 1)  # the rows the fill goes on from
GLINT = ["..a..", "..b..", "abcba", "..b..", "..a.."]
SPARK = {"a": "water4", "b": "water5", "c": "water6"}
for f in range(3):
    p = P[f"cave-crystal-{f}"]
    p.poly("azure1", (24, 4), (29, 10), (29, 36), (26, 36)), p.poly("azure1", (41, 15), (45, 21), (39, 36), (37, 36))
    p.poly("azure1", (9, 19), (13, 25), (16, 36), (13, 36))  # the far side in shade
    p.line("water2", (20, 30), (23, 27)), p.line("water2", (34, 30), (36, 33)), p.line("water4", (18, 11), (23, 4))
    p.rows(3, 36, ["....aaa.................aaaa.............", "..aaabaa............aaaabbaaaa...........",
                   ".aabbbbaaaaaa...aaaabbbbbbbaaaaaa........"], {"a": "azure0", "b": "water0"})
    p.poly("azure2", (17, 36), (18, 30), (20, 28), (21, 36)), p.line("water3", (18, 35), (18, 31))  # two small ones at the foot
    p.poly("azure2", (31, 37), (32, 32), (34, 31), (35, 37)), p.line("water3", (32, 36), (32, 33))
    q = P[f"cave-shard-{f}"]
    q.poly("azure1", (10, 3), (13, 8), (15, 19), (12, 19)), q.line("water4", (8, 5), (7, 12))
    q.poly("water3", (1, 19), (2, 14), (4, 12), (5, 19)), q.rect("azure0", 0, 19, 18, 1)
    if f:
        x, y = ((18, 7), (36, 17))[f - 1]
        p.rows(x - (f - 1) * 1, y, GLINT, SPARK)
        q.rows(5, 4 + f * 3, GLINT[1:4] if f == 2 else GLINT, SPARK)
p = P["cave-pillar"]
for y0, x in ((8, 27), (40, 24), (70, 28)):
    p.line("azure0", (x, y0), (x + 2, y0 + 8), (x - 1, y0 + 15), (x + 1, y0 + 22))
for y in (26, 58, 88):  # drip rings
    p.line("root1", (12, y), (17, y + 2), (24, y + 2)), p.line("azure0", (12, y + 2), (18, y + 4), (30, y + 3))

# ---------------------------------------------------------------- 6 The Last Mile
CROW = [  # a far scarecrow: hat, straw hands, a patched coat
    ".............aaaaa............", "............aaaaaaa...........", "............abbbbba...........", "........aaaaaaaaaaaaaa........",
    "..........aaaaaaaaa...........", "...........hhhhhhh............", "...........hahhhah............", "...........hhhhhhh............",
    "............hhahh.............", "......ccccc..hhh..cccccc......", ".h.cccccccccbbbbccccccccc.h...", "hhhccccccccccbbcccccccccchhh..",
    ".h.hccdcccccccccccccdccc.hh...", "..h......cccccccccc......h....", ".........cccccccddc...........", ".........ccccccdddc...........",
    ".........ccccccddcc...........", ".........aaaaaaaaaa...........", ".........cccccccccc...........", "........ccccccccccc...........",
    "........ccchccccccc...........", "........cc.hcc.cccc...........", "........c..aa..c.c............"]
for n, L in LIGHT.items():
    key = dict(a=L["nd"], b=L["roof"], c=L["coat"], d=L["roof"], h=L["hay"])
    p = P[f"mile-{n}-scarecrow"]
    p.put(p.a * 0)
    p.rect(L["nd"], 13, 20, 2, 20)
    p.rows(0, 2, CROW, key)
    p = P[f"mile-{n}-sky"]
    for x, y, w in ((40, 62, 60), (212, 70, 70), (318, 30, 46), (120, 104, 54), (290, 112, 50)):  # drawn out clouds
        c = L["s2"] if y < 84 else (L["s3"] if n != "dusk" else "linen1")  # no orange in the play area
        c = L["s1"] if y < 40 else c
        p.oval(c, x, y, w, 5), p.oval(c, x + w // 4, y - 3, w // 2, 6)
    p = P[f"mile-{n}-sun"]
    p.line("linen4" if n != "dusk" else "skin4", (11, 19), (14, 14), (19, 10))
    p = P[f"mile-{n}-near"]
    a = p.a
    a[a == C(L["nl"])] = C(L["nb"])
    p.put(a)
    for x, y, w in ((30, 40, 44), (120, 46, 56), (214, 38, 46), (300, 44, 50)):  # the turn of the ground
        p.poly(L["nd"] if x % 4 else L["nl"], (x, y + 4), (x + w * .3, y), (x + w, y + 3), (x + w * .6, y + 7))
    tufts(p, NEAR, L["nb"], ((14, 4), (22, 3), (61, 5), (105, 3), (112, 4), (158, 5), (196, 4), (244, 3), (251, 5), (290, 4), (338, 3), (345, 5)))
    for x, d in ((44, 7), (88, 6), (140, 8), (182, 6), (228, 9), (274, 6), (322, 8), (366, 7)):
        g = NEAR[x] + d
        p.line(L["nl"], (x, g + 2), (x - 1, g)), p.line(L["nl"], (x + 2, g + 2), (x + 3, g - 1))
    p = P[f"mile-{n}-mid"]
    for x, h in ((222, 7), (232, 6), (288, 7), (400, 8), (62, 6)):  # round trees in the hedges
        g = MID[x] + 2
        p.rect(L["md"], x, g - 3, 1, 4), p.oval(L["md"], x - h // 2, g - h - 2, h, h)
    for x0, x1 in ((222, 262), (62, 118), (384, 434)):
        for x in range(x0, x1):
            if x % 7 not in (2, 3):
                p.rect(L["md"], x, MID[x] + (1 if x % 7 == 0 else 0), 1, 2)
    p = P[f"mile-{n}-far"]
    for x, y in ((240, 33), (243, 33), (222, 33), (424, 21), (406, 23), (428, 22)):  # trees by the farms
        p.oval(L["fd"], x, y - 4, 4, 4)
    p = P[f"mile-{n}-farm"]
    p.rect(L["roof"], 41, 11, 4, 6), p.rect(L["nd"], 41, 11, 4, 1)
    for x, y in ((29, 18), (36, 18), (33, 22), (40, 22), (27, 25), (45, 26), (38, 27)):
        p.rect(L["nd"], x, y, 3, 1)  # tiles
    p.rect(L["nd"], 33, 33, 4, 8), p.dots(L["hay"], (36, 37))
    p.line(L["nd"], (20, 40), (49, 40))
    p.oval(L["nl"], 51, 32, 9, 10), p.rect(L["nd"], 55, 38, 1, 4)
    p.poly("_", (0, 40), (0, 43), (5, 43)), p.poly("_", (63, 40), (63, 43), (57, 43))
    p = P[f"mile-{n}-pines"]
    for x, y, w in ((24, 12, 3), (23, 21, 4), (21, 30, 5), (37, 18, 3), (36, 27, 4), (11, 25, 2), (9, 34, 4), (34, 38, 5), (18, 42, 6), (7, 45, 4)):
        p.line(L["nl"], (x - w, y + 2), (x, y))

# ---------------------------------------------------------------- 7 The Root Cellar
p = P["cellar-wall"]
for x, y in ((34, 40), (118, 96), (206, 30), (270, 140), (344, 76), (160, 182), (60, 156), (310, 200)):  # root hairs in the earth
    p.line("post2", (x, y), (x + 3, y + 5), (x + 2, y + 9), (x + 6, y + 14)), p.line("post2", (x + 3, y + 5), (x + 7, y + 7))
for x, y in ((92, 52), (182, 120), (248, 76), (20, 104), (328, 150), (134, 14)):
    p.rows(x, y, [".aa.", "abba", "aaba", ".aa."], {"a": "post0", "b": "stone1"})
p = P["cellar-top"]
for x, y in ((28, 20), (98, 34), (152, 32), (180, 24), (234, 24), (270, 36), (324, 22)):
    p.line("post3", (x, y), (x + 1, y + 5))
for x, y, n in ((64, 10, 13), (72, 11, 8), (122, 25, 10), (206, 12, 14), (212, 13, 8), (294, 21, 11), (344, 10, 12)):  # thin hairs
    p.line("post2", (x, y), (x - 1, y + n // 2), (x + 1, y + n))
for x, y in ((48, 8), (136, 18), (222, 10), (304, 16), (372, 8)):
    p.oval("stone0", x, y, 9, 5), p.line("stone1", (x + 2, y + 1), (x + 5, y + 1))
p = P["cellar-low"]
for x, y in ((14, 46), (26, 47), (20, 41), (96, 36), (190, 48), (200, 47), (196, 43), (286, 42), (296, 43), (291, 38), (360, 48)):
    p.oval("post1", x, y, 11, 8), p.oval("post2", x + 2, y + 1, 5, 3)  # potatoes that rolled off the heap
p = P["cellar-sacks"]
for x0, x1, y in ((11, 20, 17), (28, 38, 11), (45, 53, 18)):
    p.line("post4", (x0, y), (x1, y))  # the cord
for pts in (((12, 21), (10, 28), (12, 34)), ((28, 14), (25, 22), (27, 33)), ((39, 15), (42, 24), (40, 33)), ((50, 22), (52, 30), (50, 34))):
    p.line("post1", *pts)
p.rows(28, 21, ["a...a", ".aaa.", ".aaa.", "..a.."], {"a": "post1"})  # a turnip stamped on the middle one
p = P["cellar-shelf"]
JARS = [  # what the boards carry; letters are jam, pickles, honey, cloth lids
    "..ccc.....................ccc..", ".ddddd...ccc.....mmm.....ddddd.", ".bJjjb..ddddd...mmmmm....bPppb.",
    "bJjjjjb.bHhhb..mMmmmmm..bPppppb", "bJjjjjb.bHhhb..mMmmmmm..bPppppb", "bjjjjjb.bhhhb..mmmmmmm..bpppppb", ".bbbbb..bbbbb...mmmmm....bbbbb."]
key = {"c": "stone1", "d": "stone1", "b": "void0", "J": "fruit2", "j": "fruit1", "H": "gold1", "h": "gold0", "P": "moss2", "p": "moss1",
       "M": "wall1", "m": "post2"}
p.rows(20, 21, JARS, key), p.rect("post2", 12, 28, 48, 2), p.rect("void0", 12, 30, 48, 1)
p.rows(12, 42, [r[16:] + "..." + r[:16] + ".." + r[7:14] for r in JARS], key), p.rect("post2", 10, 49, 52, 2), p.rect("void0", 10, 51, 52, 1)
for x in (14, 25, 36, 47):  # turnips and heads of cabbage on the floor of the niche
    p.oval("wool1" if x % 2 else "sage0", x, 61, 11, 10), p.oval("linen0" if x % 2 else "sage1", x + 2, 62, 5, 4)
    p.line("moss1", (x + 5, 61), (x + 4, 57)), p.line("moss1", (x + 6, 61), (x + 8, 58))
p = P["cellar-barrel"]
for x0, x1, x2 in ((9, 7, 9), (15, 14, 15), (21, 22, 21), (26, 27, 26)):
    p.line("post1", (x0, 6), (x1, 20), (x2, 37))
p.line("post3", (7, 7), (5, 20), (7, 35)), p.line("post3", (12, 7), (11, 19))
for y in (11, 29):
    p.line("stone0", (3, y), (30, y)), p.line("stone0", (3, y + 1), (30, y + 1)), p.dots("stone2", (8, y), (9, y))
for x, y in ((8, 1), (15, 0), (22, 1), (11, -2), (19, -2)):  # apples on top
    p.oval("cloth0", x, y, 6, 6), p.dots("fruit1", (x + 2, max(0, y + 1)))

# ---------------------------------------------------------------- holders in the play layer
p = P["bell-post"]
p.line("thatch1", (38, 1), (38, 27)), p.line("thatch1", (1, 5), (34, 5)), p.line("thatch1", (25, 11), (35, 21))
p.dots("silver2", (40, 6), (40, 10), (17, 7)), p.rect("_", 0, 4, 1, 1), p.rect("_", 0, 9, 2, 1), p.rect("_", 37, 0, 1, 1)
p.line("thatch1", (41, 14), (41, 20))
p = P["bell-post-down"]
p.line("thatch1", (1, 0), (1, 15)), p.line("thatch1", (4, 3), (4, 7)), p.dots("bark0", (5, 11), (5, 12), (3, 13))
p = P["bell-beam"]
p.line("timber1", (2, 8), (43, 8)), p.line("thatch0", (12, 10), (19, 10)), p.line("thatch0", (27, 11), (33, 11))
for x in (5, 38):  # iron straps
    p.rect("silver0", x - 1, 6, 5, 8), p.rect("silver1", x, 7, 1, 6), p.rect("silver0", x, 0, 3, 7), p.rect("silver1", x + 1, 0, 1, 7)
p = P["bell-beam-up"]
for x in (5, 38):  # a link in each rod
    p.rect("silver0", x - 1, 6, 5, 5), p.rect("_", x + 1, 7, 1, 3), p.rect("silver1", x, 7, 1, 3)
p = P["pie-crag"]
p.poly("shoal0", (20, 1), (24, 1), (20, 8), (14, 14), (13, 23), (9, 20), (9, 14), (14, 7))
p.poly("shoal0", (9, 25), (14, 27), (12, 39), (8, 39))
p.poly("wool0", (30, 6), (35, 13), (38, 24), (35, 39), (32, 30), (33, 18))
p.line("shoal1", (15, 5), (19, 2), (23, 1)), p.line("shoal1", (9, 13), (12, 8))
p.line("wool0", (21, 27), (24, 32), (22, 39)), p.line("wool0", (15, 24), (17, 30))
p.poly("_", (31, 0), (45, 0), (45, 17), (39, 15), (35, 7))  # a broken shoulder, so no two sides match
p.line("wool0", (30, 1), (34, 7), (38, 15), (40, 18))
p.poly("_", (0, 0), (17, 0), (12, 6), (11, 11), (0, 13))
p.line("wool0", (19, 0), (13, 6), (12, 11), (8, 14))
p.rows(24, 0, ["a.a..", "aaa.a", ".aaaa"], {"a": "sage1"})
p.rows(35, 11, [".a.a", "aaa."], {"a": "sage1"})
p = P["pie-crag-down"]
p.poly("shoal0", (8, 0), (12, 0), (14, 9), (11, 16), (8, 13)), p.poly("shoal0", (8, 20), (13, 23), (12, 31), (8, 31))
p.poly("wool0", (35, 0), (38, 0), (38, 31), (35, 31), (32, 20), (34, 10))
p.line("wool0", (22, 0), (20, 7), (24, 14), (21, 22), (22, 31)), p.line("wool0", (16, 14), (18, 20))
p = P["pie-nook"]
arch(p, 23, 14, 24, 33, "wool0"), arch(p, 23, 16, 20, 30, "gold0"), p.oval("gold1", 15, 18, 16, 16), p.rect("gold1", 15, 26, 16, 14)
p.line("gold0", (23, 17), (23, 46)), p.line("gold0", (13, 27), (32, 27))
p.poly("wool1", (2, 9), (43, 9), (40, 4), (6, 4)), p.line("limewash1", (6, 5), (30, 5)), p.line("wool0", (4, 10), (41, 10))
p.line("wool0", (1, 8), (6, 3), (40, 3), (44, 8))
p.line("limewash1", (6, 12), (6, 30)), p.line("limewash0", (6, 31), (6, 51))
for x, y in ((6, 24), (36, 20), (36, 36), (6, 42)):
    p.line("wool0", (x, y), (x + 4, y))
p = P["pie-nook-down"]
p.line("limewash0", (6, 0), (6, 15))
p.line("wool0", (5, 3), (17, 3)), p.line("wool0", (17, 3), (17, 10)), p.line("wool0", (26, 11), (40, 11)), p.line("wool0", (27, 4), (27, 11))

if __name__ == "__main__":
    save({n: p.a for n, p in PICS.items()})
