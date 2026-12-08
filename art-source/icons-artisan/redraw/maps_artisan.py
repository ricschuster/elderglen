"""IR7: hand-placed role maps for the artisan goods and green tea (note 115, "Icon drawing rules").

A map is 16 strings of 16 characters, '.' clear; its legend gives each letter a (ramp, step).
Letters are local to one map. Round bodies (mead, oil) are drawn with the IR5 shape kit in
`draw_artisan.py`; the cheese wheel is drawn there from its geometry.
"""

# beer: a glass tankard of amber beer, foam heaped over the rim and dripping, a handle on the right
BEER = [
    "................",
    "...ooo..ooo.....",
    "..ollsoolllmo...",
    ".olssslllllmmo..",
    ".olllllllmmmdo..",
    ".omllmllmmmddo..",
    "..OlSLlMMdOOOO..",
    "..OlSLLMMDOLMMO.",
    "..OMLMMDDDOOLMO.",
    "..OLSLLMMDO.LDO.",
    "..OLSLLMMDO.LDO.",
    "..OLSLLMMDOOLDO.",
    "..OMLMMDDDOMMDO.",
    "..OLSLLMMDOOOO..",
    "..OMMMMDDDO.....",
    "...OOOOOOO......",
]
BEER_LEG = {"O": ("amber", 0), "D": ("amber", 1), "M": ("amber", 2), "L": ("amber", 3), "S": ("amber", 4),
            "o": ("cream", 1), "d": ("cream", 2), "m": ("cream", 3), "l": ("linen", 3), "s": ("linen", 4)}

# wine: a tall dark bottle with shoulders and a long neck, a red wax seal and a cream label
WINE = [
    "......oooo......",
    "......olmo......",
    "......odmo......",
    "......OLMO......",
    "......OSMO......",
    "......OLMO......",
    ".....OLSMDO.....",
    "....OLSLMMDO....",
    "...OLSLLMMMDO...",
    "...OLSLLMMMDO...",
    "...OL444443DO...",
    "...OL422243DO...",
    "...OL333332DO...",
    "...OLSLLMMMDO...",
    "...OMLMMMDDDO...",
    "....OOOOOOOO....",
]
WINE_LEG = {"O": ("root", 0), "D": ("root", 1), "M": ("root", 2), "L": ("root", 3), "S": ("root", 4),
            "o": ("cloth", 0), "d": ("cloth", 1), "m": ("cloth", 2), "l": ("cloth", 3),
            "2": ("cloth", 2), "3": ("cream", 3), "4": ("cream", 4)}

# juice: a clear tumbler of orange juice, the surface seen from above; an orange wheel on the rim
JUICE = [
    "................",
    "..GGGGGGGGGG....",
    ".GwwgggggggwG...",
    ".GSSLLLLLLMMG...",
    ".GwLLLLLMMMDG...",
    ".GwLMMMMMMDDG...",
    "..GwMMMMMMDG....",
    "..GwLMMMMDDG....",
    "..GwLMMMMDDG....",
    "..GwMMMMDDDG....",
    "..GwMMMMDDDG....",
    "...GwMMMDDG.....",
    "...GwMMDDDG.....",
    "...GgwwgggG.....",
    "...GgggggGG.....",
    "....GGGGGG......",
]
JUICE_LEG = {"G": ("glass", 0), "g": ("glass", 2), "w": ("glass", 3),
             "D": ("wall", 2), "M": ("wall", 3), "L": ("wall", 4), "S": ("wall", 5)}
WHEEL = [  # an orange wheel stamped on the rim, top left at (10, 0)
    ".ooo.",
    "orlro",
    "olcmo",
    "ormro",
    ".ooo.",
]
WHEEL_LEG = {"o": ("amber", 0), "r": ("amber", 3), "l": ("gold", 4), "m": ("gold", 3), "c": ("cream", 4)}

# jam: a short jar of red jam, a checked cloth cap tied with twine over the lid
JAM = [
    "................",
    ".....oooooo.....",
    "...oslxlxlmo....",
    "..oslxlxlxlmo...",
    ".olxlxlxlxlxmo..",
    ".oxlxlxlxlxlxdo.",
    "..t4444444433t..",
    ".olxlxlxlxlxmdo.",
    "..OwLLLMMMMDDO..",
    "..OwLLMMMMMDDO..",
    "..OwLMMMMMDDDO..",
    "..OwMMMMMDDDDO..",
    "..OwMMMMMDDDDO..",
    "..OwMMMMDDDDDO..",
    "..OMMMDDDDDDDO..",
    "...OOOOOOOOOO...",
]
JAM_LEG = {"O": ("fruit", 0), "D": ("fruit", 1), "M": ("fruit", 2), "L": ("fruit", 3), "w": ("fruit", 4),
           "o": ("cloth", 0), "x": ("cloth", 3), "l": ("linen", 3), "s": ("linen", 4), "m": ("linen", 2),
           "d": ("linen", 1), "t": ("thatch", 2), "3": ("thatch", 4), "4": ("thatch", 6)}

# pickles: a wide glass jar of pale brine with three green pickles, a metal screw lid
PICKLES = [
    "................",
    "..oooooooooooo..",
    ".osllllllllmmdo.",
    ".olmmmmmmmmdddo.",
    "..oooooooooooo..",
    ".GwbbbbbbbbbbBG.",
    ".GwbtbbbbbbbtbG.",
    ".GwtrqbbtbbtrqG.",
    ".GwtpqbtrqbtpqG.",
    ".GwtrqbtrpbtrqG.",
    ".GwtrpbtqqBtrpG.",
    ".GwtqqbprqBtqqG.",
    ".GwprqbtrqBprqG.",
    ".GwtrqbtpqBtrqG.",
    ".GwBqBBBqBBBqBG.",
    "..GGGGGGGGGGGG..",
]
PICKLES_LEG = {"G": ("sage", 0), "w": ("sage", 4), "b": ("sage", 3), "B": ("sage", 2),
               "p": ("crop", 1), "q": ("crop", 2), "r": ("crop", 3), "t": ("crop", 4),
               "o": ("silver", 0), "d": ("silver", 2), "m": ("silver", 3), "l": ("silver", 4), "s": ("silver", 5)}

# honey: a round brown honeypot, gold honey in the mouth running down the side, a dipper in it
HONEY = [
    "............jkKj",
    "...........jkKj.",
    "..........jkKj..",
    "....OOOOOOkKjO..",
    "...OLgggghhMO...",
    "...OLgLMMgMDO...",
    "....OgMMMgDO....",
    "..OLLgLLMgMMDO..",
    ".OLSLgLLMhMMDDO.",
    ".OLSLhLMMMMMDDO.",
    ".OLLLLMMMMMDDDO.",
    ".OLLLMMMMMDDDDO.",
    ".OMLMMMMMDDDDDO.",
    "..OMMMMMDDDDDO..",
    "...OMMDDDDDDO...",
    "....OOOOOOOO....",
]
HONEY_LEG = {"O": ("roof", 0), "D": ("roof", 1), "M": ("roof", 2), "L": ("roof", 3), "S": ("roof", 4),
             "g": ("gold", 3), "h": ("gold", 4), "j": ("thatch", 2), "k": ("thatch", 6), "K": ("thatch", 4)}

# mayonnaise: a white lidded crock with a knob and an egg yolk band
MAYO = [
    "................",
    "......OOOO......",
    "....OOSLMDOO....",
    "..OOSSLLLMMDOO..",
    ".OSSLLLLLMMMDDO.",
    ".OMMMMMMDDDDDDO.",
    "..OOOOOOOOOOOO..",
    "...OSLLLMMMDO...",
    "...OSLLLMMMDO...",
    "...1443333221...",
    "...OSLLLMMMDO...",
    "...OSLLLMMMDO...",
    "...OLLLMMMDDO...",
    "...OLLMMMDDDO...",
    "...OMMMMDDDDO...",
    "....OOOOOOOO....",
]
MAYO_LEG = {"O": ("cream", 1), "D": ("cream", 2), "M": ("cream", 3), "L": ("linen", 3), "S": ("linen", 4),
            "1": ("gold", 0), "2": ("gold", 1), "3": ("gold", 2), "4": ("gold", 3)}

# cloth: a folded bolt seen a little from above, its folds as scallops on the left, a linen tie
CLOTH = [
    "................",
    "................",
    "..OOOOOOOOOOOO..",
    ".OSSLLLLttLLLMO.",
    ".OSLLLLLttLLLMO.",
    ".OLLLLLLttLLMMO.",
    ".ODDDDDDuuDDDDO.",
    ".OLMMMMMttMMMDO.",
    "..OMMMMMuuMMDDO.",
    ".ODDDDDDuuDDDDO.",
    ".OLMMMMMttMMMDO.",
    "..OMMMMMuuMMDDO.",
    ".ODDDDDDuuDDDDO.",
    ".OLMMMMMttMMMDO.",
    "..OMMMMMuuMMDDO.",
    "...OOOOOOOOOOO..",
]
CLOTH_LEG = {"O": ("azure", 0), "D": ("azure", 1), "M": ("azure", 2), "L": ("azure", 3), "S": ("azure", 4),
             "t": ("linen", 3), "u": ("linen", 2)}

# green tea: a white cup of green tea on a saucer, two tea leaves beside it
TEA = [
    "...ee...........",
    "..ehfe...ee.....",
    "..effe..ehfe....",
    "...ee....efe....",
    "..OOOOOOOOOO....",
    ".OSkggggGGGMO...",
    ".OSLLLLLLMMDOoo.",
    "..OSLLLLMMDOllo.",
    "..OSLLLLMMDO.mo.",
    "..OLLLLMMMDO.mo.",
    "...OLLMMMDOmmo..",
    ".ooOMMMMDDOooo..",
    "oxxyOOOOOOyyzzo.",
    "oxyyyyyyyyyzzzzo",
    ".oqqqqqqqqqqqqo.",
    "..oooooooooooo..",
]
TEA_LEG = {"O": ("cream", 1), "o": ("cream", 1), "S": ("linen", 4), "x": ("linen", 4), "L": ("linen", 3),
           "y": ("linen", 3), "l": ("linen", 3), "M": ("cream", 3), "m": ("cream", 3), "D": ("cream", 2),
           "z": ("cream", 2), "q": ("cream", 2), "g": ("crop", 4), "G": ("crop", 3), "k": ("crop", 5),
           "e": ("leaf", 2), "f": ("leaf", 4), "h": ("leaf", 5)}
