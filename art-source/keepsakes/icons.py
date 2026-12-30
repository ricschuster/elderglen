"""The 16 by 16 pack icons of the hall keepsakes, each drawn for its size (nothing scaled).

    python3 art-source/keepsakes/icons.py

Writes `icon-<name>.png` beside this script: fills placed by hand, the dark outline added
around them. Drawn on the shared palette and shown on `home`, as the other item icons are.
"""
import os

from kit import HERE, canvas, layer, outline, over, px

ICONS = {}


def icon(name, *parts):
    """`parts` are (rows, x, y); each gets its own outline and lies over the ones before."""
    a = canvas(16, 16)
    for rows, x, y in parts:
        over(a, outline(layer(canvas(16, 16), rows, x, y)))
    ICONS[name] = a


icon("snowdrop-pot",
     (["...&&&....&.",
       "..&...&..&..",
       ".....&.&.&..",
       "...&&.&&&&&."], 2, 3),
     ([".P.", "PPP", "PPp", "P.p"], 1, 4),
     ([".PP.", "PPPp", "PPPp", "P%%p"], 6, 1),
     ([".P.", "PPP", "PPp", "P.p"], 12, 5),
     (["EEEEEeeefff.", ".gggggggggg.", ".Eeeeeefff..", "..Eeeefff...", "..effffgg..."], 2, 10))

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
       "agSsSgg?!!:gYb",
       "agSsTgg!!::Yyb",
       "agsttggj::jyub",
       "aAAAAAAAAAAAbb",
       "bbbbbbbbbbbbbc"], 1, 1))

icon("scarecrow",
     (["mmmmmmmmmmmmmm", "MM..mmmmmm..MM"], 1, 11),
     (["H.H........H.H", "XXX........XXX"], 1, 10),
     ([".HHHHXXX.",
       "HHXXXXXX+",
       "HXOXXXOX+",
       "H3XXXXX3+",
       ".XOOOOO+."], 3, 5),
     (["5443344332", "4332233221", ".....543..", ".....432.."], 3, 11),
     (["...qqooz...",
       "..qqooozz..",
       "..5544332..",
       "qqooooozzzZ"], 2, 1),
     ([".P.", "PYP"], 9, 1))

icon("prize-ribbon",
     ([".54...43.", "543...432", "54.....32", "5.3...3.1"], 3, 10),
     (["...BBnn...",
       ".nBnnnnnM.",
       ".BnYYYynm.",
       "BnYYyyyuMm",
       "nnYyyyuUmM",
       "BnyyyuuUMm",
       "nnyuuuUUmM",
       ".nmuUUUmM.",
       ".mMmmmmMM.",
       "...mmMM..."], 3, 1))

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

icon("barrel-fountain",
     (["AAabbc", "a^>><b", "lliiIx", "AAabbc", "Aaabbc", "lliiIx", "Aaabcc"], 1, 1),
     (["KKkkjj", "jjJJJJ", "Kkkkjj", "jjJJJJ"], 1, 10),
     (["AAAAAAAA", "a^>>))<b", "lliiiIIx", "AAaabbbc", "lliiiIIx", ".aaabbc."], 7, 8),
     (["Yy.", ".uy"], 8, 3),
     (["^>", ">)", "^>", ">)"], 10, 6))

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

icon("bunting",
     (["YY", "ef", "ef", "ef", "ef", "ef", "ef", "ef", "ef", "ef", "ef", "ef", "ef"], 1, 1),
     (["5544433", ".54443.", "..543..", "...4..."], 2, 4),
     (["YYyyyuu", ".YyyyU.", "..yyu..", "...y..."], 7, 8),
     (["BnnnM", ".nnm.", "..n.."], 10, 3),
     (["OOOOO"], 2, 2))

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
