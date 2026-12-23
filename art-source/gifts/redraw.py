"""The second round: twelve pictures that read as something else, drawn again whole."""


def inside(x, y, pts):
    hit = False
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def polys(*parts, marks=()):
    """Flat polygons in paint order, (points, fill ink, rim ink): the rim is every pixel of the
    part that touches outside it. `marks` are (x, y, ink) pixels on top."""
    rows = [["."] * 16 for _ in range(16)]
    for pts, fill, rim in parts:
        on = {(x, y) for x in range(16) for y in range(16) if inside(x + 0.5, y + 0.5, pts)}
        for x, y in on:
            edge = any((x + dx, y + dy) not in on for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            rows[y][x] = rim if edge else fill
    for x, y, c in marks:
        rows[y][x] = c
    return ["".join(r) for r in rows]


def cord(path, width=1):
    """A thin pale line through the points, with a dark rim all round (inks H and O)."""
    on = set()
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            on.add((round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)))
    rim = {(x + dx, y + dy) for x, y in on for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} - on
    return ["".join("L" if (x, y) in on else "O" if (x, y) in rim else "." for x in range(16))
            for y in range(16)]


PICS = {
    # One flat plank on the diagonal: square sawn ends showing end grain, a label mid way.
    "dunmar-token": ("straw paper dark", polys(
        ([(0, 10), (11, 0), (16, 5), (5, 15)], "M", "O"),
        ([(0, 10), (5, 15), (5, 16), (0, 12)], "D", "O"),
        ([(5, 15), (16, 5), (16, 7), (5, 16)], "D", "O"),
        ([(11, 0), (16, 5), (14, 7), (9, 2)], "H", "O"),
        ([(4, 6), (12, 6), (12, 11), (4, 11)], "h", "o"),
        marks=[(12, 3, "D"), (13, 4, "D"), (6, 8, "0"), (7, 8, "0"), (9, 8, "0"), (10, 8, "0"),
               (3, 11, "D"), (4, 12, "D"), (9, 4, "D"), (10, 4, "D")],
    )),
    # A butt hinge opened flat: two leaves, the knuckled pin upright between, two screws each.
    "bramwell-token": ("tin iron", [
        "................",
        "......ooo.......",
        "OOOOOOohoOOOOOO.",
        "OHHHHLohoHHHHLO.",
        "OHooLLodoLLooMO.",
        "OHooLLohoLLooMO.",
        "OHLLLLohoLLLLMO.",
        "OHLLLLodoLLLLMO.",
        "OHooLLohoLLooMO.",
        "OHooLLohoLLooMO.",
        "OLMMMModoMMMMDO.",
        "OOOOOOohoOOOOOO.",
        "......ooo.......",
    ]),
    # A loose curl of flat red tape, and crumbs of dark wax beside it.
    "cuthbert-ribbon": ("red wine", [
        "................",
        "....OOOOOO......",
        "..OOHHHHHHOO....",
        ".OHHLOOOOOLLO...",
        ".OHLO.....OHLO..",
        ".OLLO......OLO..",
        ".OMLLOOO..OHLO..",
        "..OMMLLLOOHLO...",
        "...OOOMMLHLO....",
        "......OOHLLOOOO.",
        ".....OMMOOLLLHHO",
        "......OO..OOMMMO",
        ".oo.........OOO.",
        "ohlo...oo.......",
        ".oo...ohlo..oo..",
        ".......oo...oo..",
    ]),
    # A hank of brown twine on the slant: long loops, a tight wrap round the middle, a tail.
    "aldreth-ribbon": ("wood wood", [
        "..........OOOO..",
        ".........OHHLLO.",
        "........OHOOOLMO",
        ".......OHOHLOOMO",
        "......OHOHOOMOMO",
        "....ooOHOHOMOOO.",
        "...ohhloOOOMOO..",
        "...ollhhloMO....",
        "....oollhhlo....",
        "..OOOOoollloo...",
        ".OHOHOOOooooHO..",
        "OHOHOOMO.oO.OLO.",
        "OLOOOMOO.oO..OLO",
        "OLOOMOO..oO...O.",
        ".OMMOO..........",
        "..OOO...........",
    ]),
    # Pale fishing line in two loops with sharp kinks, rimmed dark, a small hook at its end.
    "rushie-ribbon": ("tin", cord([
        (1, 3), (5, 1), (10, 2), (9, 5), (3, 8), (1, 12), (5, 14), (13, 9), (13, 14),
    ], width=2)),
    # A flat band lying level, a small raised loop on it, a stub of pencil through the loop.
    "barnaby-ribbon": ("sage gold wood red", [
        "................",
        "................",
        "................",
        "........vv......",
        "........yx......",
        ".......Oml......",
        "OOOOOOOHomlOOOO.",
        "OHHHHHOHomlOHHLO",
        "OLLLLOOOOOOOOLMO",
        "OLLLLOLomlLDOLMO",
        "OMMMMOOOOOOOOMDO",
        "OOOOOOOomlOOOOO.",
        "........23......",
        "........00......",
    ]),
    # A wren's nest of dead grass and moss: a ragged round wall, a shaded cup, loose twig ends.
    "wren-token": ("wood straw green", [
        "................",
        "................",
        "............O...",
        "..O..OOOOOOOH...",
        "...HOMLHMLHOO.O.",
        "..OMLDDDDDDLHOO.",
        ".OLMDOOOOOODMHO.",
        "OHMDOOOOOOOOLML.",
        "OOLDDOOOOOODDLOO",
        ".OMLDDDDDDDDHMO.",
        ".ODMHLMHDLHMDMHO",
        "HOMDLMDLHMD3MDO.",
        "..OODMHDMD34OO..",
        ".O...OOOOOOO..O.",
        "................",
    ]),
    # A rocker blotter tipped to one side: flat knob, wooden deck, curved belly of inked paper.
    "thistle-token": ("leather paper blue", [
        "........OOO.....",
        "........OHHOO...",
        "..O.....OOHHHOO.",
        "..OOO....OOOHHO.",
        ".OLLLOO.OMMOOO..",
        ".OOLLLLOOOO.....",
        ".ooOOLLLLOO.....",
        ".ohhoOOLLLLOO...",
        ".oh2hhoOOLLLLO..",
        ".oh2hh2hoOOLLLOO",
        "..ohhhh2hhoOOLLO",
        "..oh2hhhhhhhoOO.",
        "...ooh2hh22hhoO.",
        ".....oohhhhho...",
        ".......ooooo....",
        "................",
    ]),
    # A long narrow strip of grey silk with a swallow tail, a sheen down one side.
    "dunmar-ribbon": ("tin", [
        ".....OOOOOO.....",
        ".....OHLLMO.....",
        ".....OHLMMO.....",
        ".....OHLMMO.....",
        ".....OLHLMO.....",
        ".....OLHLMO.....",
        ".....OMLHMO.....",
        ".....OMLHDO.....",
        ".....OHLMDO.....",
        ".....OHLMMO.....",
        ".....OHLMMO.....",
        ".....OHLMMO.....",
        ".....OHLOMO.....",
        ".....OHO.OO.....",
        ".....OO.........",
    ]),
    # A flat strip of green cloth folded over once, frayed ends, a row of pale stitches.
    "rundahl-ribbon": ("green linen", polys(
        ([(0, 11), (10, 1), (14, 5), (4, 15)], "M", "O"),
        ([(10, 1), (15, 1), (15, 13), (10, 13), (10, 5)], "L", "O"),
        ([(10, 1), (15, 1), (10, 6)], "H", "O"),
        marks=[(3, 11, "h"), (5, 9, "h"), (7, 7, "h"), (9, 5, "h"), (12, 6, "h"), (12, 8, "h"),
               (12, 10, "h"), (0, 13, "M"), (1, 15, "M"), (3, 15, "M"), (10, 14, "L"),
               (12, 14, "L"), (14, 14, "L"), (12, 13, "L"), (14, 13, "L")],
    )),
    # A linen strip tied round in a loop with one knot, its two short soft tails curling.
    "aurelle-ribbon": ("paper", [
        "................",
        "....OOOOOOOO....",
        "..OOHHHHHHHLOO..",
        ".OHHOOOOOOOOLMO.",
        ".OHO........OLO.",
        ".OHLO......OLMO.",
        "..OHLOOOOOOLMO..",
        "...OOHHHLLMOO...",
        ".....OHLLMO.....",
        "....OOOLMOOO....",
        "...OHLOOOHLLO...",
        "..OHLO...OOLMO..",
        ".OHHLO.....OLMO.",
        ".OLLO......OLLO.",
        "..OO........OO..",
    ]),
    # A thick twisted rope from the top corner down to a round knot, a small frayed tuft.
    "pim-token": ("straw", [
        ".............OO.",
        "............OHHO",
        "...........OOOHO",
        "..........OHHOO.",
        ".........OOOHO..",
        "........OHHOO...",
        ".....OOOOOHO....",
        "...OOHHHHOO.....",
        "..OHHLLOOLLO....",
        "..OHLOOLLOLLO...",
        ".OHLOLLLLLOLO...",
        ".OLOLLLLLLOMO...",
        ".OOHLLLLOOMMO...",
        "..OHOOOOMMMO....",
        ".OHOHOOOOOO.....",
        ".O.O.O..........",
    ]),
}
