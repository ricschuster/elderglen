"""The hand pass on the track and the things on it: pixels placed by hand over the drafts.

Starts from `things_seed.py`'s pictures (frozen) and always gives the same result. After this
pass the PNGs are the source: it refuses to overwrite a picture unless given `--force`.

    python3 art-source/runaway-cart/things_hand.py [--force]
"""
from things_kit import IDX, canvas, dot, layer, rows
from things_seed import PICS, save

# Sleepers and planks, each slope drawn on its own: the block leans with the rail, and its
# light stays on the upper left whichever way it leans. The rail covers the top two rows.
BLOCKS = {
    "level": ["...........", "...........", "..OaaaaaO..", "..ObbbcdO..", "..ObcccdO..", "..OddddeO..", "...OOOOO..."],
    "up-1": ["...........", ".......aO..", "..OaaabdO..", "..ObbccdO..", "..ObcccdO..", "...OdddeO..", "....OOOO..."],
    "up-2": [".......aO..", ".....aabO..", "..OaabbcdO.", "..ObbcccdO.", "...ObccdeO.", "...OdddeO..", "....OOOO..."],
    "down-1": ["...........", "..Oa.......", "..ObaaaaO..", "..ObbccdO..", "..ObccddO..", "..OdddeO...", "...OOOO...."],
    "down-2": ["..Oa.......", "..Obaa.....", ".ObbcaaaO..", ".ObbcccdO..", ".OdbccdO...", "..OdddeO...", "...OOOO...."],
}
for kind, tones in (("sleeper", "33221"), ("plank", "k5432")):
    for name, text in BLOCKS.items():
        t = str.maketrans("abcde", tones)
        PICS[f"{kind}-{name}"] = rows([r.translate(t) for r in text])

# The chain: one long link seen flat, one seen edge on; 12 rows that repeat.
PICS["chain"] = rows([".OKJO.", "OOLJOO", "OLLKJO", "OLOOJO", "OK..JO", "OK..IO", "OK..IO",
                      "OKOOIO", "OJKJIO", "OOLJOO", ".OLJO.", ".OKJO."])
PICS["chain-hook"] = rows([
    "...OOOO...", "..OLLKJO..", "..OLOOJO..", "..OKOOIO..", "..OJKJIO..", "...OLJO...", "...OKJO...",
    ".O.OOKJO..", "OLO.OKJO..", "OKJOOKJO..", ".OKKJJIO..", "..OOOOO..."])
PICS["chain-snap-0"] = layer(canvas(17, 20), [
    "......OKJO.......", ".....OOLJOO......", ".....OLLKJO......", ".....OLOOJO......", "..n..OK..JO..n...",
    "...n.OK.nIO.n....", ".......WWn.......", "....n.WWWW.n.....", ".nnn..nWWWn..nnn.", ".......nWW.......",
    "...n.OKn.IO.n....", "..n..OK..IO..n...", ".....OKOOIO......", ".....OJKJIO......", ".....OOLJOO......",
    "......OLJO.......", "......OKJO......."], 0, 1)
PICS["chain-snap-1"] = layer(canvas(17, 20), [
    "......OKJO.......", ".....OOLJOO......", ".....OLLKJO......", ".....OLOOJO......", ".....OK..OO......",
    ".....OO..........", "..n...........n..", ".......n.........", ".............n...", "....n............",
    ".................", "..OO.............", ".OKKO............", ".OKOOOO..........", ".OJOOLKO.........",
    "..OJKJOO.........", "...OOOO.........."], 0, 1)

# The hinge: a golden eye on an iron plate, its foot running back under the rail.
PICS["bell-hinge"] = rows([
    "...OOOO....", "..OyyzgO...", ".OyzOOguOOO", ".OyOKJOuKJO", ".OgOJIOuKIO", ".OguOOuUKIO", "..OguuUOIIO",
    "...OOOOOOO."])

# The trestles stand back: one step darker than the track they carry.
for n in ("top", "post", "foot"):
    a = PICS["trestle-" + n]
    b = a.copy()
    for old, new in (("3", "2"), ("2", "1"), ("1", "m")):
        b[a == IDX[old]] = IDX[new]
    PICS["trestle-" + n] = b
# Sawn ends, pegs and a split in the trestles.
dot(PICS["trestle-top"], "2", (2, 2), (6, 2))
dot(PICS["trestle-top"], "m", (6, 5), (6, 6))
dot(PICS["trestle-post"], "m", (3, 11), (3, 12), (2, 3))
dot(PICS["trestle-post"], "1", (2, 12), (3, 2))
dot(PICS["trestle-foot"], "2", (2, 4), (3, 3))
for x, y in ((23, 15), (22, 15), (24, 15), (23, 14), (23, 16)):
    dot(PICS["trestle-brace"], "2" if (x, y) == (23, 15) else "1", (x, y))

# The bell: a maker's band, a nick in the lip, shingles set unevenly; spikes off the lip.
for n in ("still", "swing-0", "swing-1", "swing-2", "rung"):
    a = PICS["bell-" + n]
    dot(a, "3", (11, 6), (12, 6), (8, 7), (19, 5))
    dot(a, "m", (22, 7), (16, 4), (26, 8))
    dot(a, "1", (13, 7), (18, 6))
for n in ("still", "swing-1"):
    a = PICS["bell-" + n]
    dot(a, "z", (11, 27), (12, 27), (13, 29), (12, 29))
    dot(a, "g", (10, 29))

# The pie: two curved cuts with fruit showing, a pinched rim, a chip of light on the dish.
a = PICS["pie"]
for x, y in ((7, 3), (8, 3), (13, 3), (14, 3), (7, 4), (8, 4), (13, 4), (14, 4), (4, 5), (5, 5), (17, 5), (18, 5)):
    dot(a, "T", (x, y))
dot(a, "r", (8, 3), (7, 4), (7, 5), (13, 3), (12, 4), (12, 5), (17, 4), (17, 5))
dot(a, "R", (8, 4), (13, 4))
dot(a, "V", (9, 3), (14, 3), (18, 4))
dot(a, "Y", (5, 4), (10, 2))
# Its shelf: a dull board under a checked cloth, on one carved bracket.
PICS["pie-ledge"] = rows([
    ".OOOOOOOOOOOOOOOOOOOOOOOOOOOO.", "O4433OWWxxWWxxWWxxWWxxWO33222O", "O2222OWWxxWWxxWWxxWWxxsO21111O",
    ".OOOOOxxWWxxWWxxWWxxWWxOOOOOO.", ".....OxxWWxxWWxxWWxxssXO......", ".....OWWxxWWxxWWxxWsxXsO......",
    ".....OOWOOxOOWOOxOOWOOxO......", "......O.O3O2O2O2O1O1O.O.......", ".........O322211mO............",
    "..........O3221mO.............", "...........O321O..............", "............OOO..............."])

# The small bucket: staves, a hoop, a dark mouth.
PICS["bucket-small"] = rows([
    ".OOOOOOOOOOOO.", "OLKmmmmmmmmJIO", "OLLLKKKKKJJJIO", "OO5443343322OO", ".O5443343322O.", ".OLKKKKJJJIIO.",
    ".OO44334322OO.", "..O33223211O..", "..OOOOOOOOOO.."])

# The big bucket: grain, worn edge, a drip, rivets on the straps.
a = PICS["bucket-big-front"]
dot(a, "k", (6, 4), (7, 4), (8, 4), (18, 8), (19, 8))
dot(a, "2", (20, 9), (21, 9), (22, 9), (30, 5), (31, 5), (9, 13), (10, 13))
dot(a, "1", (26, 14), (27, 14), (40, 10), (41, 10), (17, 17))
for x in (12, 36):
    dot(a, "L", (x, 5), (x, 17))
    dot(a, "O", (x + 1, 6), (x + 1, 18))
a = PICS["bucket-big-back"]
dot(a, "2", (8, 56), (8, 57), (17, 58), (26, 56), (35, 59), (35, 60))

# Wagon boards: nails, grain, straw hanging over the edge and a few loose stalks on top.
a = PICS["hay-wagon-front"]
for x in (17, 48, 79):
    dot(a, "K", (x, 42), (x, 46), (x, 50))
dot(a, "2", (28, 42), (29, 42), (30, 42), (56, 46), (57, 46), (38, 50), (39, 50), (64, 43), (65, 43))
for x, y, n in ((20, 41, 3), (22, 41, 2), (37, 41, 4), (53, 41, 3), (55, 41, 5), (68, 41, 3), (83, 41, 4)):
    dot(a, "T", *[(x, y + k) for k in range(n)])
    dot(a, "t", (x + 1, y), (x, y + n))
for x, y in ((60, 28), (69, 23), (78, 26)):
    dot(a, "Y", (x, y), (x + 1, y - 1), (x + 2, y - 2))
a = PICS["hay-wagon-back"]
for x, y in ((66, 9), (74, 10), (50, 17), (22, 26)):
    dot(a, "Y", (x, y), (x + 1, y - 1), (x + 2, y - 2))

if __name__ == "__main__":
    save(PICS)
