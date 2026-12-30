"""The 16 by 16 pack icons of the hall keepsakes, each drawn for its size (nothing scaled).

    python3 art-source/keepsakes/icons.py

Writes `icon-<name>.png` beside this script: fills placed by hand, the dark outline added
around them. Drawn on the shared palette and shown on `home`, as the other item icons are.
"""
import os

from kit import HERE, canvas, layer, outline, over, px

ICONS = {}


def drawn(name, rows):
    """A picture placed pixel by pixel, outline and all (the shape pass)."""
    assert len(rows) == 16 and all(len(r) == 16 for r in rows), name
    ICONS[name] = layer(canvas(16, 16), rows, 0, 0)


def icon(name, *parts):
    """`parts` are (rows, x, y); each gets its own outline and lies over the ones before."""
    a = canvas(16, 16)
    for rows, x, y in parts:
        over(a, outline(layer(canvas(16, 16), rows, x, y)))
    ICONS[name] = a


drawn("snowdrop-pot", [
    "......OOO.......",
    ".....O&&&O......",
    "..OOOO&OPPO.....",
    ".O&&OO&OPPPOOO..",
    "O&PPO@&OPPPpO&O.",
    "OPPPP@&OP%P%OPPO",
    "OPPPpO&OOOO.OPPp",
    "OP%P%&@&OOOOP%P%",
    ".OOOO&@=&=OOOOO.",
    ".OEEEEEeeefffO..",
    ".OgggggggggggO..",
    "..OEeeeeefffO...",
    "..OEeeeefffgO...",
    "...OEeefffgO....",
    "...OeffffggO....",
    "....OOOOOOO.....",
])

icon("carved-owl",
     (["Aa........ab",
       "AAAaaaaaaabb",
       "AWWWWaaWWWWb",
       "WWYYWaaWYYWW",
       "WWYOWUUWOYWW",
       "WWWWWUUWWWWW",
       "aWWWWaaWWWWb",
       "baaaaaaaaabb",
       "bcaAWWWWaacc",
       "bcaAWwWwaacc",
       ".baAWWWWaab.",
       "..yu....yu..",
       ".effgefgfgh.",
       ".effffffggh."], 2, 1))

icon("finders-shelf",
     (["AAAAAAAAAAAAAA",
       "aggggggggggggb",
       "agWWggggBgggbb",
       "aWvvWggBBnggbb",
       "aWvWWgBnnmmgbb",
       "agwwggnnmmMgbb",
       "aAAAAAAAAAAAbb",
       "aggggggggggggb",
       "aggSgggg??gggb",
       "agSsSg?!!:gYgb",
       "agSsTg!!::Yyub",
       "agsttgj::jgugb",
       "aAAAAAAAAAAAbb",
       "bbbbbbbbbbbbbc"], 1, 1))

drawn("scarecrow", [
    ".....OOOOO......",
    "....OqqooOOO....",
    "....OqqooOPO....",
    "....O5544PYPO...",
    "..OOOqooooOPOOO.",
    ".OqqqqooooozzzZO",
    "..OOOOOOOOOOOOO.",
    "...OHHHXXXX+O...",
    "...OHOOXXOOXO...",
    "...OHOOXXOOXO...",
    "OOOO3XXXXXX3OOOO",
    "H.HOXOXXXXOXOH.H",
    "OXXOOXggggXOOXXO",
    "O5443344332211O.",
    "OmmmO54OO33OmMO.",
    "OmmmO43OPPOmMMO.",
])

drawn("prize-ribbon", [
    ".....OOOOOO.....",
    "...OOBBnnnnOO...",
    "..OBBnnnnnnnMO..",
    "..OBnYYYyynnMO..",
    ".OBnYYyyyuunmMO.",
    ".OnnYyyyyuuUmMO.",
    ".OnnyyyuuuUUmMO.",
    "..OnnuuuUUUmMO..",
    "..OmnmmmmmmMMO..",
    "...OOMMMMMMOO...",
    "...O543OO332O...",
    "..O543O..O332O..",
    "..O543O..O332O..",
    ".O5432O..O4321O.",
    ".O43O2O..O3O21O.",
    "..OO.O....O.OO..",
])

icon("weathercock",
     (["ef", "ef"], 7, 13),
     (["lI.........L.", ".liiiiiiiiLLl", "lI.........l."], 1, 10),
     (["..........33..",
       ".YYY.....333..",
       "YyyyY.....Aa..",
       "Yy..yY...AOaYY",
       "y...yy...AAa3.",
       ".Y..uyy.AAa33.",
       "..yyuuAAAaab..",
       ".....aAaaaab..",
       "......aaabb..."], 1, 1))

drawn("barrel-fountain", [
    ".OOOOOO.........",
    "OAAaabbO........",
    "OlliiIIxOOO.....",
    "OAAaabbOYyyO....",
    "OAAaabbOOOuUO...",
    "OlliiIIxO.O^)O..",
    "OAaabbbcO.O>)O..",
    ".OOOOOOOOOO^>OO.",
    "OKKkkkjJOAA>^AAO",
    "OjjJJJJJO^>^^>bO",
    "OKkkOkkjO>))))bO",
    "OjjJOJJJOlliiIIx",
    "OKKkkkjJOAAaabbc",
    "OjjJJJJJOlliiIIx",
    "OOOOOOOOOAaaabbc",
    ".........OOOOOO.",
])

icon("valley-tapestry",
     (["eeeeeeeeeeeeee"], 1, 1),
     (["33333333333333",
       "3BBBBBBBBBYYB3",
       "3BBB77BBBBYyB3",
       "3B777777BB88B3",
       "377777558888884"[:14],
       "38885555599883",
       "3666WWWw666663",
       "3yyyWeWwyymmy3",
       "3uuyyyyymmyyu3",
       "33333333333333"], 1, 3),
     (["y.y.y.y.y.y.y", "u.u.u.u.u.u.u"], 2, 14))

drawn("bunting", [
    "................",
    "OO............OO",
    "OYOOOOOOOOOOOOYO",
    "OuOOOOOOOOOOOOuO",
    "O5444OYYyyOBBnnO",
    "O5443OYyyuOBnnMO",
    "O5443OYyyuOBnnMO",
    ".O543OOyyUOOnnMO",
    ".O43O.OyuO.OnMO.",
    ".O43O.OyuO.OnMO.",
    "..O4O..OuO..OMO.",
    "..OOO..OOO..OOO.",
    "................",
    "................",
    "................",
    "................",
])

icon("bird-table",
     (["ef", "ef", "ef"], 7, 11),
     ([".eeff.", "eeffgg"], 5, 13),
     ([".aaaaaaaaaaaa.", "AAAAAAAAAAAAAa", "bbbbbbbbbbbbbc"], 1, 8),
     (["....eee..",
       "...eEOee.",
       "f..ee44eY",
       "ffee443..",
       ".ffePPp..",
       "...gPp..."], 3, 2))

icon("feast-table",
     (["ab", "ab", "ab"], 2, 11),
     (["ab", "ab", "ab"], 12, 11),
     (["aaaaaaaaaaaaaa", "AAAAAAAAAAAAAA", "bbbbbbbbbbbbbc"], 1, 8),
     (["..g%.", ".AabA", "AaAabb", "AaAabc", ".bbbc."], 1, 3),
     ([".Y.", "Yy.", "WWw", "WWv", "Wwv"], 7, 2),
     ([".eee..", "eEEeef", "EeeefW", "PPppFF"], 10, 4))


def main():
    for name, a in ICONS.items():
        px.write_indexed(a, os.path.join(HERE, f"icon-{name}.png"))
    print(len(ICONS), "icons")


if __name__ == "__main__":
    main()
