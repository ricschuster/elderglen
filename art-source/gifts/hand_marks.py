"""The hand pass's marks on the keepsakes and ribbons (see gift-hand.py)."""

from redraw import PICS as SECOND

REDRAWN = {
    # The mouth opens onto a dark inside, so it reads empty.
    "alder-token": ("clay", [
        "....OOOOOOOO....",
        "..OOHHHLLLLMOO..",
        ".OHHOOOOOOOOMMO.",
        ".OHOOOOOOOOOODO.",
        ".OLHOOOOOOOOMDO.",
        "..OOLHHHLLMMOO..",
        "..OHLLLMMMMMDO..",
        ".OHHLMMMMMMMMDO.",
        ".OHLLMMMMMMMMDO.",
        ".OHLMMMMMMMMDDO.",
        "..OLMMMMMMMMDO..",
        "...ODMMMMMDDO...",
        "....OOOOOOOO....",
    ]),
    # Letters of three, three, two and three pixels, so the word fits and reads.
    "hattie-token": ("paper red dark", [
        ".......00.......",
        "......0..0......",
        ".....0....0.....",
        "....0......0....",
        "OOOOOOOOOOOOOOOO",
        "OHHHHHHHHHHHHHHO",
        "OdddHddhHddHddHO",
        "OdHdHdHdHdHHdHdO",
        "OdHdHddhHddHdHdO",
        "OdHdHdHHHdHHdHdO",
        "OdddHdHHHddHdHdO",
        "OHHHHHHHHHHHHHMO",
        "OMMMMMMMMMMMMMDO",
        "OOOOOOOOOOOOOOOO",
    ]),
    # A squat purple topped turnip with a pale tail, sat on a turned peg.
    "maren-token": ("wood linen plum green", [
        "...ww......ww...",
        "..wxxw.ww.wxxw..",
        "...wxxwxxwxxw...",
        ".....vwyywv.....",
        "....ooooooo.....",
        "..oohllllldoo...",
        ".ohlllllllmmdo..",
        ".o43333333322o..",
        ".o43444333221o..",
        "..o1333333221...",
        "...oo333322oo...",
        "......o32o......",
        ".....OOOOOO.....",
        "......OHLO......",
        ".....OHLMMO.....",
        "....OOOOOOOO....",
    ]),
    # A keystone: a sloped top face and a front that narrows to the foot.
    "marl-token": ("iron", [
        "................",
        "................",
        "................",
        ".....OOOOOOOOOO.",
        "....OHHHHHHHHHO.",
        "...OHHHHHHHHHLO.",
        "..OHHHHHHHHHLMO.",
        ".OOOOOOOOOOOMMO.",
        ".OLLLLLLLLLOMDO.",
        "..OLLLMLLLLOMDO.",
        "..OLLLLLLLOMDO..",
        "...OLLMLLLOMDO..",
        "...OLLLLLOMDO...",
        "....OMMMMODO....",
        "....OOOOOOO.....",
    ]),
    # A shapeless grey tuft, strands sticking out, a small blue button caught in it and a red thread.
    "fitch-token": ("wool red blue", [
        ".....O..........",
        "....OHO...O.....",
        ".O..OHLO.OHO....",
        "OHOOHLLLOHLO.O..",
        ".OHHLLMLLLLOOHO.",
        "..OLMLLLMLLLLO..",
        ".OHLLLHLL00LMMO.",
        "OHLMLLLL0430MO..",
        ".OOLLMLL0310MMO.",
        "..OMMLMMM00MDOO.",
        ".OMOMMMoMMMMDO..",
        ".O..OOMMoMDOOMO.",
        "......OOOoO...O.",
        "...........o....",
        "............ooo.",
    ]),
    # A split stick: the flat split face up, one deep notch in its edge.
    "rosmarin-token": ("wood paper", [
        "...........OOO..",
        "..........OHHLO.",
        ".........OollmO.",
        "........OollmMO.",
        ".......OollmMO..",
        "......OollmMO...",
        "......OoOmMO....",
        ".......OOOO.....",
        "....OOoOMO......",
        "...OollmMO......",
        "..OollmMO.......",
        ".OollmMO........",
        ".OhlmMO.........",
        ".OMMMO..........",
        "..OOO...........",
    ]),
    # A sketch on a sheet: a tall hat with a band and a wide brim, nobody under it.
    "barnaby-token": ("paper wool", [
        ".OOOOOOOOOOOOO..",
        ".OHHHHHHHHHHHHO.",
        ".OHHHHHHHHHHHHO.",
        ".OHHHoooooHHHHO.",
        ".OHHHoHHHHoHHHO.",
        ".OHHHoHHHHoHHHO.",
        ".OHHHoooooohHHO.",
        ".OHHHooooooHHHO.",
        ".OooooHHHHooooO.",
        ".OHHooooooooHHO.",
        ".OHHHHHHHHHHHHO.",
        ".OHHHhHhhHhHLLO.",
        ".OLLLLLLLLLLMMO.",
        ".OOOOOOOOOOOOOO.",
    ]),
}

EDITS = {
    # A shine along the felt and a weave fleck on the rolled end.
    "cordelia-ribbon": [(7, 12, ["H L"])],
    # Creases catch the light.
    "fitch-ribbon": [(3, 6, ["H"]), (12, 7, ["H"])],
    # A chip out of the tin rim, showing dark iron.
    "rundahl-token": [(8, 5, ["od"]), (8, 6, ["o "])],
    # A dent in the bell's side.
    "dilly-token": [(5, 8, ["DD"])],
    # The shell's ribs, fanned from the hinge.
    "thalwen-token": [(2, 2, ["O"]), (4, 1, ["O"]), (3, 3, ["O"]), (4, 4, ["O"]), (6, 2, ["O"]),
                (6, 3, ["O"]), (6, 4, ["O"]), (8, 4, ["O"]), (7, 5, ["O"])],
}

# The second round: twelve that read as something else (see redraw.py).
REDRAWN.update(SECOND)
