# Writes elderglen.gpl, the shared palette, from the rule-built ramps (note 99, rules 1
# to 3: hue bends to yellow in light, saturation stays high, step 0 is the darkest tone
# and doubles as the outline). The ramps here are the source; never sample colours from
# reference images into this file (ADR 0002).
# Run: python3 make_palette.py [--allow-change]
#
# Append only: palette indices are the contract between the PNGs, Aseprite and px. The
# script refuses to write when an existing entry would change its index, name or colour,
# checked against elderglen.lock (index, name, colour), or against the current
# elderglen.gpl when there is no lock yet. --allow-change writes anyway and prints what
# changed; every PNG using a changed index changes colour with it, so lint them after.
import argparse
import colorsys
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# name, text letter (used by tools/px.py), hues, saturations, values (0 = darkest).
# LEAF and BARK are the tree study's versions (objects/legacy/tree.py); the rest come
# from style-target/make_basics.py.
RAMPS = [
    ("grass", "G", [158, 146, 124, 106, 96, 88], [88, 86, 76, 84, 82, 70], [24, 36, 50, 62, 75, 87]),
    ("dirt", "D", [20, 27, 34, 39, 46], [84, 86, 86, 84, 48], [44, 60, 78, 91, 97]),
    ("grain", "N", [39, 40, 38], [84, 85, 85], [89, 93, 95]),
    ("leaf", "L", [164, 156, 146, 134, 120, 104, 90], [92, 94, 94, 92, 90, 88, 80],
     [18, 28, 40, 54, 70, 86, 98]),
    ("bark", "B", [356, 10, 20, 27, 32, 37, 42], [84, 86, 90, 90, 88, 84, 72],
     [22, 33, 46, 60, 74, 86, 94]),
    ("wall", "W", [350, 8, 24, 30, 34, 42], [90, 88, 88, 86, 72, 56], [34, 50, 64, 80, 96, 100]),
    ("roof", "R", [344, 356, 6, 12, 16, 24], [90, 92, 88, 88, 80, 56], [34, 48, 62, 74, 92, 98]),
    # trim 0 sits at value 32, not 34, so it is not the same colour as roof 0 (every entry
    # must be distinct for the RGB to index mapping in px.py).
    ("trim", "T", [344, 352, 2, 8], [90, 92, 90, 86], [32, 48, 58, 70]),
    ("glass", "Q", [236, 226, 216, 206], [38, 34, 22, 12], [64, 82, 94, 100]),
    ("soil", "S", [22, 26, 29, 30, 32], [84, 84, 84, 82, 78], [36, 52, 60, 64, 72]),
    ("post", "P", [6, 16, 26, 34, 44], [42, 60, 52, 54, 68], [24, 34, 41, 50, 66]),
    ("crop", "C", [182, 172, 164, 156, 146, 132], [92, 88, 84, 80, 70, 52], [22, 36, 48, 60, 78, 94]),
    ("stone", "K", [20, 30, 36, 40, 44], [40, 30, 28, 24, 18], [22, 36, 50, 64, 80]),
    # Append only from here: palette indices are the contract between the PNGs, Aseprite
    # and px, so new ramps go after the existing entries and old ones never change.
    # SIDING and SHINGLE: eight step house wall and roof (rule 9: buildings use seven to
    # nine tones per material); hue still bends to yellow in the light (rule 1). Step 0
    # sits a touch off WALL 0 and ROOF 0 so every entry is a distinct colour.
    ("siding", "H", [352, 4, 16, 24, 30, 35, 41, 48], [90, 88, 88, 88, 84, 74, 60, 44],
     [35, 46, 60, 72, 84, 95, 100, 100]),
    ("shingle", "F", [344, 350, 356, 4, 10, 15, 20, 28], [90, 92, 92, 90, 88, 86, 76, 58],
     [36, 42, 52, 62, 74, 86, 95, 99]),
    # PAINT: the painted door and shutters, a softer red (lower saturation in the light).
    ("paint", "A", [346, 354, 2, 8, 14, 22], [90, 82, 70, 60, 50, 36], [36, 52, 70, 82, 92, 98]),
    # EMERALD: two cool bright steps for the tree crown's light cap (tree round 6), so the
    # cap reads emerald rather than lime. They replace leaf 5 and 6 in the cap by hand
    # patch; the hue still sits a little yellower than the leaf mids (rule 1). Not an
    # outline ramp: its pixels stay inside the crown, never on the edge.
    ("emerald", "E", [126, 118], [82, 66], [86, 97]),
    # Ground tiles (note 116). TURF: the grass ground's own eight step ramp, so the tone
    # zones, the grass lip and cast shadows are plain step shifts (one down for shade, one
    # up for sunlit, two down for a cast shadow) with headroom at both ends. GRASS has no
    # step below 0 or above 5 and its bulk (50, 62) sits a touch under rule 4's 52 to 64.
    # The swatch uses U2 to U5 (bulk U3 and U4 at 52 and 64, U5 the light tenth at 77).
    # Hue bends from teal to yellow green (rule 1), saturation high to the darkest (rule 2).
    ("turf", "U", [166, 158, 146, 126, 108, 96, 86, 80], [90, 88, 86, 80, 84, 82, 68, 54],
     [14, 26, 38, 52, 64, 77, 89, 96]),
    # EARTH: two near tones either side of DIRT 2 (value 78) for field earth's fine grain
    # (rule 4: two or three tones about 0.02 to 0.04 apart in value). The path is one step
    # lighter, on DIRT 3 and GRAIN, which already are its near tones.
    ("earth", "Y", [33, 35], [86, 85], [75, 81]),
    # WET: tilled soil watered, the SOIL hue darker, step for step (S0 to V0 and so on),
    # so the wet bed is the dry pieces recoloured (note 115 decision 6).
    ("wet", "V", [20, 24, 27, 28, 30], [88, 88, 86, 86, 84], [26, 38, 44, 48, 54]),
    # TRACK: the path, half a step over the field earth (owner, swatch round 2): DIRT 2 is
    # 78 and DIRT 3 is 91, and no dirt tone sits between; mixing the two speckles or seams.
    # J1 is the bulk, J0 and J2 its fine grain (rule 4: about 0.03 apart), warm hue 34 to 37.
    ("track", "J", [34, 35, 37], [86, 85, 84], [82, 85, 88]),
    # WATER (style target v8, note 99): the pond. Rule 1's water track runs hue 228 in the
    # shade to 204 in the light; it is stretched a little either side (236 to 184) so deep
    # water reads ink blue and the shallows over the stone shelf lean cyan. Saturation stays
    # high down to the deepest tone (rule 2). Steps: X0 deepest and the edge ink against the
    # bank, X1 to X2 deep water, X3 to X4 the open surface (bulk), X5 shallows over the
    # shelf, X6 ripple light, X7 foam (only the top drops saturation, as rule 2 allows).
    # Letter X because W is wall.
    ("water", "X", [236, 230, 222, 214, 206, 198, 190, 184], [90, 88, 86, 80, 74, 62, 42, 18],
     [26, 38, 52, 64, 76, 86, 94, 99]),
    # Core ramps (style target v8, note 99): the shared core, the same in every ring, so a
    # person looks the same everywhere. Lower case letters mark the core ramps (the land
    # ramps are upper case). Rule 1: each bends toward yellow in the light and toward wine
    # red in the shade; rule 2: saturation stays high to the darkest step; rule 3: step 0 is
    # the outline. SKIN: warm peach; it runs a little less saturated in the mids than wood
    # (a face at saturation 80 reads orange), the outline a saturated dark wine brown.
    ("skin", "s", [350, 4, 12, 18, 24, 30], [74, 66, 58, 48, 38, 26], [30, 48, 66, 82, 93, 99]),
    # HAIR: chestnut to auburn (the villager's), shine near gold, shade to aubergine.
    ("hair", "h", [336, 350, 6, 16, 26, 36], [78, 84, 84, 80, 74, 60], [20, 32, 46, 62, 78, 91]),
    # CLOTH: the dyed cloth of a dress or shirt, a rose red apart from the house reds (cooler
    # in the shade, hue 332), lit toward coral.
    ("cloth", "c", [332, 342, 350, 358, 8, 18], [86, 86, 82, 76, 66, 50], [28, 42, 58, 74, 88, 97]),
    # LINEN: undyed cloth (apron, collar, eye whites); a near white, its shade a dusty rose
    # lilac (rule 1 for a white: away from yellow in the shade), its top warm cream.
    ("linen", "n", [322, 338, 352, 24, 40], [40, 28, 18, 12, 8], [44, 62, 80, 92, 99]),
    # TIMBER (fence fix, 2026-11-30): sunlit weathered fence wood, replacing POST on the
    # fence (POST stays for history; append only). Step for step with POST (M0 the outline,
    # M1 the rims, M2 the body, M3 the lit band, M4 the cut top), so the fence PNGs were
    # remapped P to M. Honey tan in the light, warm brown in the shade, M0 a warm deep
    # brown (value 30, not near black). Rule 1: hue 12 to 43. Rule 2's weathered wood
    # exception keeps it at saturation 46 to 74, below SIDING (84 to 88 in the mids) and
    # BARK (86 to 90), so fence, cottage and stump read as three materials.
    ("timber", "M", [12, 20, 30, 37, 43], [74, 68, 66, 60, 46], [30, 48, 68, 82, 94]),
    # ROOT (crops fix, 2026-11-30): the second crop kind's root, a violet beet whose shoulder
    # shows above the soil at the last stage, and its leaf stems. Rule 1: hue 276 in the shade
    # bends toward red and yellow, 334 in the light; rule 2: saturation 80 down at the
    # darkest step, only the top drops to 34. It stays apart from the house reds (SIDING,
    # SHINGLE, PAINT: hue 344 to 48), the pot flowers and CLOTH (332 to 18, coral lit) and
    # LINEN's dusty lilac shade (saturation 18 to 40): violet in the mids, hue 298 to 322.
    ("root", "Z", [276, 286, 298, 310, 322, 334], [80, 78, 72, 62, 50, 34], [24, 36, 50, 64, 80, 92]),
    # SHOAL (shallows fix, 2026-11-30): the pond bottom seen through clear shallow water,
    # sand and pebbles tinted by the water. No water step works: they are all saturated
    # blue (74 to 90 in the mids), so a shelf on them read as blue cobbles, not a bottom.
    # A muted grey cyan, lighter than the open water's X3 in the light steps: saturation 18
    # to 46 (rule 2's exception for a thing seen through a tinted layer), hue 222 in the
    # shade to 194 in the light, so it leans toward the water's own light end. O0 the
    # darkest pebble (rarely used), O1 dark pebbles, O2 the bottom far from shore, O3 the
    # bottom near shore, O4 a pale pebble or sand at the edge. Letter O (shoal; free).
    ("shoal", "O", [222, 214, 206, 200, 194], [46, 36, 28, 22, 18], [36, 50, 62, 73, 84]),
    # MEADOW (grass ramp, 2026-11-30): the grass ground's warmer ramp. The grass pieces are
    # drawn on TURF and recoloured to MEADOW step for step (rules `recolour.grass`), so the
    # swatch's U2 to U6 land on I2 to I6, base I3. TURF's U4 was a bluer green (hue 108) with
    # no step between it and U5 (96, value 77), so open grass read cooler than version 7's
    # (mean hue 110 against 101). Each step is about a TURF step one up, 6 to 10 degrees
    # warmer: I3 the base at hue 99, value 66; I2 the shade (one down), I1 the bank contact
    # (two down from the base), I4 the sunlit patches (one up), I5 and I6 the blade lights.
    # Rule 1: hue bends from 152 in the shade to 70 in the light; rule 2: saturation 78 or
    # more from the darkest step to I4, only the blade lights and the top drop. Letter I:
    # the last free upper case letter (land ramps are upper case).
    ("meadow", "I", [152, 134, 116, 99, 89, 82, 76, 70], [88, 84, 82, 82, 78, 66, 52, 40],
     [26, 39, 54, 66, 78, 88, 95, 98]),
    # THATCH and LIMEWASH (cottage, style target v10, note 117 owner answers): the new
    # cottage's straw roof and its limewashed cob walls (P6). Upper case letters ran out at
    # MEADOW's I, so land ramps from here take lower case letters (thatch t, limewash w);
    # the core ramps stay the four named ones (s, h, c, n), not every lower case letter.
    # THATCH: straw gold, eight steps for the courses, the eave's butt ends and the ridge;
    # rule 1, hue bends from a brown wine shade (8) to pale straw (52). Its home variant is
    # muted (P1: a roof is land).
    ("thatch", "t", [8, 18, 26, 32, 37, 41, 46, 52], [78, 78, 76, 72, 66, 58, 46, 32],
     [24, 36, 48, 60, 72, 83, 92, 98]),
    # LIMEWASH: cream walls; the shade steps lean cool lilac grey (rule 1 for a white, as
    # LINEN), the light steps warm cream. The worn ochre foot is DIRT (the material group).
    ("limewash", "w", [262, 280, 300, 30, 38, 44, 50], [26, 20, 14, 16, 20, 18, 12],
     [34, 48, 62, 76, 87, 94, 99]),
    # BLOOM (grass round, style target v10, note 117 owner answers): the yellow of the
    # wildflowers in the grass, a core ramp (life saturated, P1; never in a variant). No
    # existing step fits: HAIR 5 is ochre (hue 36) and DIRT 4, the old pot gold, is land and
    # muted in `home`. Three steps, buttercup yellow: y0 the warm shade under a petal, y1
    # the body, y2 the lit petal (hue bends to pale lemon, rule 1). Letter y (yellow).
    ("bloom", "y", [30, 44, 52], [80, 82, 60], [62, 90, 99]),
    # SILVER (growable beech, style target v10, note 117 "Next" item 3): the beech's smooth
    # pale silver grey bark (elephant skin), apart from the brown fissured BARK of the oaks
    # and from STONE's warm grey (rocks, walls, the arch). A land ramp, letter v. Rule 1 for
    # a grey: the shade steps lean cool blue grey, the mids a faint olive (lichen and the
    # green cast of beech bark), the light a pale warm grey.
    ("silver", "v", [222, 212, 196, 96, 70, 52], [30, 22, 14, 10, 9, 8],
     [26, 40, 56, 71, 85, 94]),
    # NEEDLE (Scots pine and yew, style target v10, note 118): conifer foliage, a cool blue
    # green apart from LEAF's broadleaf greens. The yew sits on the dark steps (e0 to e3,
    # near black green, lit tips on e4), the Scots pine on the mids and lights (its glaucous
    # blue green crown, lit pad tops on e5 and e6). Rule 1: the hue bends from a deep teal
    # shade to a pale sage light; saturation falls in the light (the bloom on pine needles).
    # A land ramp, letter e (evergreen).
    ("needle", "e", [192, 184, 176, 166, 156, 146, 132], [78, 72, 64, 56, 48, 40, 32],
     [14, 23, 34, 46, 58, 70, 82]),
    # LAWN (note 120 decision 2 and ruling 5, package 1): the mown lawn's own ramp, split
    # from MEADOW. The grass ground pieces (recoloured TURF to LAWN, rules `recolour.grass`)
    # and the zone rows base, shade and sunlit move onto it, so a season can turn the
    # meadows and path edges to straw (MEADOW) while the lawn stays green. Same eight steps
    # as MEADOW; each season variant gives the two their own colours (package 2). The
    # base entry below is MEADOW's with each hue 1 degree off only so that px.py's RGB to
    # index mapping stays unique (the base palette is not drawn with: every sheet takes a
    # variant). A land ramp, letter l (lawn).
    ("lawn", "l", [153, 135, 117, 100, 90, 83, 77, 71], [88, 84, 82, 82, 78, 66, 52, 40],
     [26, 39, 54, 66, 78, 88, 95, 98]),
    # WOOL (the player on the note 15 body, issue #1056 package 3): a neutral warm grey
    # core ramp for trousers and boots, which the game recolours step for step to a look's
    # colour (note 115 decision 6), so it is drawn near grey and stays apart from HAIR and
    # CLOTH. Rule 1: the shade leans plum, the light a warm putty. Core, never in a variant.
    # Letter o.
    ("wool", "o", [300, 330, 10, 24, 32, 40], [30, 26, 22, 20, 17, 16], [20, 32, 45, 58, 71, 84]),
    # The crop produce ramps (note 123 ruling 6, package C1): core ramps, never in a
    # variant, so a crop keeps its colours in every season and region. Five steps each,
    # step 0 the outline; rule 1, the shade bends warm or cool and the light pales. Life
    # saturated (P1) but under the wildflower bloom, so produce reads against CROP's muted
    # foliage without glowing. Shared by all 27 crops; purple produce (beet, eggplant, red
    # cabbage) stays on ROOT, the white and pink flowers on LINEN and CLOTH.
    # FRUIT, letter r: tomato, hot pepper, radish, cranberry, ember berry, the poppy.
    ("fruit", "r", [348, 354, 2, 8, 18], [78, 80, 76, 66, 46], [30, 48, 66, 82, 95]),
    # AMBER, letter a: pumpkin, sweet potato, the zinnia, orange peppers.
    ("amber", "a", [6, 14, 22, 30, 38], [80, 82, 80, 70, 50], [32, 52, 72, 88, 97]),
    # GOLD, letter g: corn, the sunflower, melon flesh, wheat ears (GRAIN is land and turns
    # with the season, so the wheat crop does not use it).
    ("gold", "g", [24, 34, 42, 48, 54], [78, 78, 72, 60, 38], [38, 58, 78, 91, 99]),
    # CREAM, letter m: pale roots and tubers (parsnip, potato, garlic, the cauliflower curd)
    # and the green bean's stake: a brown outline, tan, buff, cream, ivory.
    ("cream", "m", [16, 26, 34, 40, 46], [56, 44, 32, 20, 9], [30, 50, 68, 85, 97]),
    # SAGE, letter k: the second crop green, a glaucous blue green for kale, cauliflower and
    # cabbage leaves, apart from CROP (never LEAF, which turns with the season).
    ("sage", "k", [204, 194, 184, 172, 160], [52, 42, 32, 24, 16], [18, 32, 48, 64, 80]),
    # AZURE, letter b: the cornflower's blue and other blue flowers.
    ("azure", "b", [240, 230, 222, 214, 206], [74, 70, 62, 48, 28], [30, 48, 68, 84, 96]),
    # OLIVE, letter d (owner ruling 2026-12-11, note 115 Package FT1f): one near black warm
    # olive for the fruit trees' crowns, the gaps between leaves and the crown's outline, so
    # the leaves on `turf` and `meadow` pop. Its value sits just under `turf` 0 (12 against 14)
    # and its luminance about the same, so it reads as near black beside it; hue 66, olive,
    # not teal. Core, never in a variant: the crowns keep their gaps in every season.
    ("olive", "d", [66], [80], [12]),
    # BLOSSOM, letter p (owner ruling 2026-12-11, note 115 Package FT3c): one clear cherry
    # pink for fruit tree blossom (the cherry's spring first): a saturated cherry pink, a
    # light pink and a near white pink highlight. Hues 338 to 350 keep it rose, never lilac
    # (`root` leans violet) nor dusty (`linen`). Core, never in a variant.
    ("blossom", "p", [338, 344, 350], [56, 30, 10], [90, 98, 100]),
    # VOID, letter u (note 133 ruling 3, I1): the warm near black outside an interior's walls,
    # with a slight brown lean so it sits with the night colours and the oak and vellum UI.
    # Its value sits under `olive` (9 against 12). Core, never in a variant: the void is the
    # same in every region and season.
    ("void", "u", [18], [52], [9]),
    # MOSS, letter j (owner ruling 2026-12-20, note 141 C1e): a muted olive moss for the
    # Mossbeetle's shell, so it reads as true moss and not a second bright green. Five steps,
    # dark to light, m0 the outline. Hues 64 to 54 sit between `olive` (66) and straw, warmer
    # than `grass` and `meadow` (158 to 88) and never teal like `needle`; saturation 62 down to
    # 38 (muted, under the grass 76 to 88); values 20 to 76 so it sits beside stone and timber
    # browns. A creature colour: core, never in a variant.
    ("moss", "j", [64, 62, 60, 57, 54], [62, 56, 50, 44, 38], [20, 34, 48, 62, 76]),
]

# Palette variants (note 117, regional palettes): the same entries at the same indices, with
# new colours for the land ramps of one region. A picture drawn on `meadow` takes the region's
# grass colours when its sheet is exported or rendered with that variant; the core ramps
# (lower case letters: people and cloth) are never overridden, so a person looks the same in
# every region. Variants are drafts: they are not in the lock and may change freely; the
# index contract (the entry list above) is what stays append only.
# HOME: the home valley's pastoral palette (note 117, rules P1 to P5): land muted, olive and
# sage greens, umber and ochre earth, stone slate roof, weathered oak, slate blue water; light
# still bends warm (rule 1), shade bends cool, saturation low but not grey at the dark end.
VARIANTS = {
    "home": {
        # Spring keeps its colours as built (note 120 decision 3): the lawn as the grass
        # ground was; the meadows the same ramp with each hue 1 degree warmer (2 at I1), only so that
        # every entry keeps a colour of its own (package 2).
        "meadow": ([159, 138, 117, 95, 85, 77, 69, 61], [55, 55, 54, 55, 52, 46, 40, 32],
                   [22, 33, 45, 56, 66, 76, 85, 92]),
        "lawn": ([160, 140, 118, 96, 86, 78, 70, 62], [55, 55, 54, 55, 52, 46, 40, 32],
                 [22, 33, 45, 56, 66, 76, 85, 92]),
        # Field earth (note 119 step 10.3, owner 2026-12-02): dirt 2 and the earth grain
        # lifted about 6 in value and a touch warmer (hue 30 to 32), still muted (P1);
        # dirt 0, 1, 3 and 4 kept. Was dirt 2 (30, 48, 56), earth (29, 31) (47, 46) (53, 59).
        "dirt": ([18, 24, 32, 34, 40], [55, 52, 48, 44, 30], [30, 42, 62, 66, 76]),
        "earth": ([31, 33], [47, 46], [59, 65]),
        # The path stays half a step over the lifted field earth, its pebbles over the
        # path (step 10.3; was track (32, 33, 35) (44, 43, 42) (62, 65, 68), grain
        # (37, 38, 36) (38, 36, 36) (69, 72, 74)).
        "track": ([33, 34, 36], [42, 41, 40], [68, 71, 74]),
        "grain": ([37, 38, 36], [36, 34, 34], [75, 78, 80]),
        # Dry tilled soil a clear step darker and browner than the field earth (step 10.3):
        # bulk soil 2 at value 40, soil 3 the soft rim; soil 4 is only the field earth's
        # lip under the grass now, lifted with the earth to stay about 6 under it.
        # Was (18, 22, 25, 26, 28) (55, 55, 52, 50, 46) (24, 34, 40, 43, 49).
        "soil": ([18, 22, 24, 26, 28], [56, 56, 55, 52, 46], [24, 34, 40, 44, 55]),
        # Wet beds a clearer step darker than dry (step 11.8a, owner 2026-12-02), so
        # watering reads under crops at zoom 2: bulk wet 2 at value 22 against dry soil 2
        # at 40 (was 29), a touch more saturated. Was (58, 56, 54, 52, 50) (17, 25, 29, 32, 36).
        # Too dark in play (owner, note 146 G18): bulk wet 2 lifted from value 22 to 28
        # and less red, so it reads as dark damp earth, not near black.
        "wet": ([22, 27, 30, 31, 32], [52, 48, 46, 44, 42], [17, 24, 28, 32, 38]),
        "leaf": ([170, 158, 140, 118, 100, 86, 74], [60, 62, 60, 58, 56, 52, 44],
                 [14, 22, 32, 43, 55, 68, 80]),
        "emerald": ([92, 80], [46, 36], [74, 86]),
        "bark": ([350, 4, 16, 24, 30, 36, 42], [50, 50, 48, 44, 40, 34, 26],
                 [16, 24, 34, 45, 56, 67, 77]),
        "siding": ([350, 8, 22, 30, 35, 39, 43, 47], [56, 54, 52, 50, 46, 40, 32, 24],
                   [20, 30, 41, 52, 63, 73, 82, 89]),
        "shingle": ([230, 215, 195, 170, 140, 110, 85, 65], [24, 20, 16, 14, 14, 14, 16, 20],
                    [18, 26, 35, 45, 55, 65, 74, 82]),
        "paint": ([350, 356, 4, 10, 16, 24], [60, 56, 50, 44, 38, 30], [20, 30, 40, 50, 60, 70]),
        "trim": ([350, 0, 10, 18], [50, 48, 44, 40], [15, 25, 33, 43]),
        "glass": ([226, 216, 206, 196], [30, 24, 16, 10], [44, 60, 74, 86]),
        "roof": ([350, 4, 12, 18, 22, 28], [62, 60, 56, 52, 44, 32], [26, 38, 50, 62, 74, 84]),
        "timber": ([20, 26, 32, 38, 44], [30, 26, 22, 18, 14], [22, 36, 50, 62, 74]),
        "stone": ([230, 40, 45, 48, 50], [20, 16, 14, 12, 10], [20, 34, 48, 62, 76]),
        "water": ([218, 210, 200, 192, 186, 180, 170, 160], [60, 56, 52, 46, 40, 32, 22, 12],
                  [16, 24, 34, 44, 54, 64, 76, 88]),
        "shoal": ([210, 200, 190, 182, 174], [34, 28, 22, 18, 14], [28, 38, 48, 58, 68]),
        "crop": ([180, 170, 160, 150, 140, 126], [70, 66, 62, 56, 48, 36],
                 [18, 30, 42, 54, 70, 84]),
        "root": ([276, 286, 298, 310, 322, 334], [66, 64, 60, 52, 42, 30],
                 [22, 32, 44, 56, 70, 82]),
        # The cottage (v10): straw thatch weathered to a muted gold (P1, saturation 36 to 50
        # in the mids), its shade a cool brown; cream limewash a step under the ground's top
        # (P5), its shade a cool lilac grey (P4).
        "thatch": ([340, 4, 20, 30, 36, 40, 44, 48], [34, 38, 44, 48, 48, 44, 38, 30],
                   [17, 26, 36, 47, 58, 69, 79, 87]),
        "limewash": ([250, 262, 280, 32, 38, 42, 46], [22, 18, 12, 18, 20, 17, 12],
                     [30, 44, 58, 71, 81, 88, 93]),
        # The growable beech (v10): silver grey bark a touch lighter and cooler than the
        # home stone (P4: cool shade, not grey mud), its top a step under the ground's (P5).
        "silver": ([222, 214, 198, 100, 72, 54], [26, 18, 12, 9, 8, 8],
                   [18, 30, 44, 58, 70, 80]),
        # The conifers (v10, note 118): needle greens muted as the home leaf (P1), the shade
        # a cool dark teal (P4), the lit pad tops a dusty sage a step under the ground's top.
        "needle": ([196, 186, 176, 164, 152, 140, 124], [50, 46, 42, 38, 34, 30, 26],
                   [12, 19, 28, 38, 49, 60, 70]),
    },
}
# HOME-SUMMER (note 120 decision 1, package 2, 2026-12-03; first built in note 119 step
# 12.11): high summer on an English pasture, the same pictures recoloured (ADR 0019, seasons
# as variants). Warm ground, deep trees: the lawn turns about 26 degrees toward yellow at its
# base (hue 96 to 72) and about 5 values lighter, a warm sun-dried green, not lime (its
# saturation a few points under spring's); its sunlit steps stay warm green (hue 68 and
# up), not straw (decision 2). The meadows (the
# meadow tone row, I2, and the tufts) turn straw from I2 up. Leaf, emerald and needle keep
# spring's values and go about 5 degrees cooler, so the contrast is the gap between ground
# and canopy (12.11's "trees darker" is gone). Water a touch more cyan; the dry path and
# its pebbles toward straw (12.11). Every other ramp is home's.
VARIANTS["home-summer"] = dict(
    VARIANTS["home"],
    lawn=([146, 124, 98, 72, 68, 64, 60, 56], [56, 54, 52, 50, 46, 40, 34, 28],
          [26, 38, 50, 61, 71, 80, 88, 94]),
    meadow=([132, 96, 58, 50, 46, 44, 42, 40], [50, 50, 50, 48, 44, 38, 32, 26],
            [26, 38, 52, 63, 73, 82, 89, 94]),
    leaf=([176, 164, 146, 124, 106, 92, 80], [62, 64, 62, 60, 58, 54, 46],
          [14, 22, 32, 43, 55, 68, 80]),
    emerald=([98, 86], [48, 38], [74, 86]),
    needle=([200, 190, 180, 168, 156, 144, 128], [52, 48, 44, 40, 36, 32, 28],
            [12, 19, 28, 38, 49, 60, 70]),
    water=([210, 202, 192, 185, 179, 173, 163, 153], [60, 56, 52, 46, 40, 32, 22, 12],
           [17, 25, 35, 45, 55, 65, 77, 89]),
    shoal=([204, 194, 184, 176, 168], [34, 28, 22, 18, 14], [29, 39, 49, 59, 69]),
    track=([38, 39, 41], [40, 39, 37], [70, 73, 76]),
    grain=([41, 42, 40], [34, 32, 31], [77, 80, 82]),
)
# HOME-FALL (note 120 ruling 6, package 2, 2026-12-03): the muted old world fall, tawny and
# russet, not orange (note 117, land muted). The pasture (lawn) tawny, its base about 15
# degrees yellower and a step lighter than the earth (hue 40 against 22 to 25) so grass and bare earth still part;
# the meadows paler, bleached tawny. The field earth, path and pebbles a little redder and
# darker (hue about 8 lower, values 6 to 12 down), the soil lip (soil 4) down with them.
# Broadleaf (leaf, emerald: oak, birch, hedges, lilies) russet and brown; the needles a
# little darker, the one cool note left; water greyer, its shoal with it.
VARIANTS["home-fall"] = dict(
    VARIANTS["home"],
    lawn=([46, 42, 38, 40, 43, 46, 48, 50], [40, 42, 46, 46, 44, 40, 34, 28],
          [22, 32, 46, 58, 67, 75, 83, 90]),
    meadow=([40, 36, 34, 38, 42, 45, 47, 49], [38, 42, 44, 44, 40, 34, 28, 22],
            [22, 32, 46, 58, 68, 77, 85, 92]),
    dirt=([10, 16, 22, 26, 32], [58, 56, 54, 50, 36], [24, 35, 50, 56, 66]),
    earth=([23, 25], [52, 50], [50, 56]),
    track=([28, 29, 31], [44, 43, 42], [63, 66, 69]),
    grain=([31, 32, 31], [38, 36, 36], [70, 73, 75]),
    soil=([18, 22, 24, 26, 24], [56, 56, 55, 52, 50], [24, 34, 40, 44, 44]),
    leaf=([350, 4, 12, 20, 28, 36, 44], [58, 62, 64, 62, 58, 52, 44],
          [16, 24, 35, 46, 58, 70, 82]),
    emerald=([44, 50], [52, 42], [82, 90]),
    needle=([196, 186, 174, 160, 146, 132, 116], [50, 46, 42, 38, 34, 30, 26],
            [11, 17, 26, 35, 45, 55, 65]),
    water=([222, 216, 208, 202, 196, 190, 182, 174], [50, 46, 42, 36, 30, 24, 16, 8],
           [16, 24, 34, 44, 54, 64, 75, 86]),
    shoal=([214, 206, 198, 190, 184], [28, 22, 18, 14, 10], [28, 38, 48, 58, 68]),
)
# HOME-WINTER (note 120 ruling 7, package 2, 2026-12-03): snow lies all winter, one look.
# Snow redo (note 120 rulings 1 and 4, package 31, 2026-12-04): a pale cyan white base
# (lawn 3, hue 188, value 96), the brightest ground on screen, lighter than the cob walls;
# lawn 2 (the grass tones' shade zone) a breath bluer, so the zones stay near flat; lawn 1
# the pale sky blue of the sparse dots (the flat winter grass sibling,
# terrain/grass-spring-winter.png); lawn 0 a soft blue shadow; the steps above toward white
# for snow caps. The meadows the same snow, their floor tone (meadow 2, the zone ramp's
# base one step down) a hair lighter than the lawn (drifts are package 32); the field earth, path and pebbles (earth, track, grain) the base snow, so
# anything of them that still shows vanishes; dirt (the pond bank) soft blue shade steps.
# Needles dark teal; water dark navy, its light steps pale as ice, the shoal pale ice at the
# edges. Stone, bark, wood, thatch and cob unchanged (snow caps are pictures, ruling 9).
# Broadleaf leaf and emerald, until the bare trees exist (package 5): dry dead brown,
# dark and grey, the oak and beech leaves that hang on through winter, so the canopies read
# as winter against the snow without turning to white blobs.
VARIANTS["home-winter"] = dict(
    VARIANTS["home"],
    lawn=([214, 200, 192, 188, 186, 184, 182, 180], [22, 16, 10, 8, 6, 4, 2, 1],
          [76, 90, 94, 96, 97, 98, 99, 100]),
    meadow=([212, 198, 188, 191, 180, 183, 190, 180], [20, 14, 6, 5, 5, 3, 3, 0],
            [78, 91, 97, 97, 98, 99, 99, 100]),
    dirt=([220, 214, 204, 194, 188], [23, 18, 13, 9, 7], [67, 76, 86, 92, 95]),
    earth=([189, 190], [9, 7], [96, 96]),
    track=([187, 189, 186], [9, 8, 7], [96, 95, 97]),
    grain=([199, 191, 185], [14, 9, 5], [90, 95, 97]),
    leaf=([10, 18, 24, 28, 32, 36, 40], [30, 34, 36, 36, 34, 30, 24],
          [14, 22, 30, 39, 48, 58, 68]),
    emerald=([36, 40], [24, 18], [62, 72]),
    needle=([200, 194, 186, 178, 170, 162, 152], [54, 50, 46, 42, 38, 34, 30],
            [10, 16, 24, 33, 42, 51, 60]),
    water=([228, 224, 220, 216, 212, 206, 200, 195], [62, 60, 56, 50, 40, 28, 14, 6],
           [12, 18, 25, 32, 42, 56, 74, 92]),
    shoal=([218, 212, 206, 204, 202], [24, 18, 12, 8, 4], [50, 62, 74, 83, 91]),
)

# COLOUR VERSION 3 (note 125 step 1, owner 2026-12-05: earthy with rich shade, rule S7, K7,
# K8). The home ramps above are the note 117 and 120 drafts; this pass grades them by rule,
# never from a picture: walkable ground lifted (the field earth light, the path and its
# pebbles lightest, grass a step under the earth and a touch yellower), built things (walls,
# fences, cottage, stones) a little darker with more contrast, trees keeping their values.
# Then every step under value 0.62 gains saturation as it darkens (up to +45, at most 96), greens bend
# toward teal (up to +21.6 degrees, broadleaf capped at hue 182) and warm materials toward
# wine (up to -18 degrees); lights over 0.8 lose a tenth of their saturation (muted, golden).
# Trees: no step under value 0.18 (K7); conifers take a quarter of the hue bend, half the
# saturation and stop at hue 176, so they stay dark green, never blue. Not graded: water,
# shoal, glass, crops and roots (strong colour stays on living and usable things), and the
# core ramps (people). Stones and the door paint take half the saturation and warm bend (a
# stone stays stone coloured; paint 0 would otherwise merge with siding 0). Kind per ramp:
DIRT_LIFT = {"dirt": (0.40, 0.62), "earth": (0.40, 0.62), "track": (0.45, 0.70),
             "grain": (0.62, 0.45)}
V3_KIND = {
    "lawn": "grass", "meadow": "grass",
    "dirt": "dirt", "earth": "dirt", "track": "dirt", "grain": "dirt",
    "soil": "shade", "wet": "shade",
    "leaf": "tree", "emerald": "tree", "bark": "tree", "silver": "tree", "needle": "conifer",
    "siding": "built", "shingle": "built", "paint": "stone", "trim": "built", "roof": "built",
    "timber": "built", "thatch": "built", "limewash": "built", "stone": "stone",
}


def grade_v3(ramp, steps):
    """One ramp graded to colour version 3 (rules above); ungraded kinds come back as given."""
    kind = V3_KIND.get(ramp)
    if kind is None:
        return steps
    out = ([], [], [])
    for h, s, v in zip(*steps):
        v /= 100
        green = 60 <= h % 360 < 190
        if kind == "grass":
            v, s, h = 0.12 + 0.84 * v, s + 5, h - 3.6
        elif kind == "dirt":
            # a + b v for the light steps (the path lightest, standing alone; the field earth
            # a step under it), fading out below 0.55 so the dirt keeps its own dark red
            # brown steps for shade on dirt (K8, note 99 rule 6).
            a, b = DIRT_LIFT[ramp]
            v += (a + (b - 1) * v) * min(max((v - 0.25) / 0.3, 0), 1)
        elif kind in ("built", "stone"):
            v = min(max((v - 0.5) * 1.2 + 0.46, 0.8 * v), 0.97)
        shade = min(max((0.62 - v) / 0.42, 0), 1)
        if s > 8:
            s = min(s + 45 * shade * (0.5 if kind in ("conifer", "stone") else 1), 96)
        if green:
            h += 21.6 * shade * (0.25 if kind == "conifer" else 1)
            h = min(h, 176 if kind == "conifer" else 182)
        elif kind == "conifer":
            h = min(h, 176)
        elif h % 360 < 60 or h % 360 >= 330:
            h -= 18 * shade * (0.5 if kind == "stone" else 1)
        if kind in ("tree", "conifer"):
            v = max(v, 0.18)
        else:
            v -= 0.04 * shade
        if v > 0.8:
            s *= 0.9
        out[0].append(round(h % 360, 1))
        out[1].append(round(s, 1))
        out[2].append(round(v * 100, 1))
    return out


# Every home season inherits the graded home ramps; summer and fall grade their own ramps
# by the same rule. Winter keeps its own snow ramps as they are (the snow is already the
# lightest ground, and its blue shade steps would be lifted away).
_HOME_DRAFT = VARIANTS["home"]
for _vname in ("home-summer", "home-fall", "home-winter"):
    _own = {k: r for k, r in VARIANTS[_vname].items() if r is not _HOME_DRAFT.get(k)}
    if _vname != "home-winter":
        _own = {k: grade_v3(k, r) for k, r in _own.items()}
    VARIANTS[_vname] = dict({k: grade_v3(k, r) for k, r in _HOME_DRAFT.items()}, **_own)
VARIANTS["home"] = {k: grade_v3(k, r) for k, r in _HOME_DRAFT.items()}
# HOME-UI: the UI kit (note 124, approved before version 3) keeps the ungraded home ramps,
# so art/ui and the named colours in src/scenes/ui-kit.ts stay as approved.
VARIANTS["home-ui"] = _HOME_DRAFT

# HOME-SHORE (note 147 A2): the wild ground sheets (terrain/wild/). The shared palette has four
# free entries left, too few for sand, sea, quarry grit, mud and dune grass, so those sheets are
# drawn on existing land ramps that no ground piece uses together, and this variant gives the
# ramps their shore colours (ADR 0019: the same entries, recoloured). thatch = sand, water = sea,
# siding = quarry grit, soil = marsh mud, needle = dune grass; every other ramp is the season's own.
# Sand is yellower than the field earth (hue 42 to 46 against 30) and a step under the path in
# value, so the peach path still reads as the lightest ground. The sea is the pond's ramp a
# step deeper and bluer, its light end kept for foam. Sand and sea move only a little in fall and
# winter: the sea never freezes. Drawn colours, set by rule, not graded and never sampled.
_SHORE = {
    "thatch": ([25, 29, 33, 36, 39, 42, 44, 46], [44, 40, 36, 33, 30.5, 28, 24, 16],
               [44, 58, 69, 79, 87, 91, 94, 97.5]),
    "water": ([222, 214, 207, 202, 196, 190, 180, 168], [64, 62, 60, 56, 46, 33, 19, 6],
              [18, 28, 39, 49, 58, 68, 82, 96]),
    "siding": ([16, 22, 28, 32, 35, 38, 42, 46], [38, 33, 29, 27, 25, 22, 17, 14],
               [24, 36, 47, 56, 62.5, 67, 73, 81]),
    "soil": ([14, 20, 25, 29, 34], [44, 42, 39, 35, 28], [23, 32, 40, 48, 60]),
    "needle": ([160, 128, 98, 78, 66, 57, 50], [58, 48, 42, 38, 36, 33, 27],
               [24, 36, 48, 60, 72, 83, 92]),
}
_SHORE_OWN = {
    "home": {},
    "home-summer": {
        "needle": ([160, 130, 98, 74, 62, 54, 49], [56, 48, 44, 43, 41, 36, 29],
                   [22, 35, 48, 60, 72, 82, 90]),
    },
    "home-fall": {
        "thatch": ([24, 28, 32, 36, 39, 41, 43, 45], [44, 40, 36, 33, 31, 28, 24, 16],
                   [42, 56, 67, 75, 82, 86.5, 90, 95]),
        "water": ([224, 217, 211, 206, 200, 194, 184, 170], [60, 57, 54, 49, 40, 28, 16, 5],
                  [17, 27, 38, 48, 57, 67, 81, 95]),
        "needle": ([40, 38, 36, 38, 41, 44, 47], [52, 50, 48, 46, 42, 36, 28],
                   [22, 35, 49, 62, 73, 83, 91]),
    },
    "home-winter": {
        "thatch": ([24, 28, 33, 37, 40, 42, 44, 46], [38, 33, 29, 26, 23, 21, 17, 10],
                   [43, 57, 68, 77, 84, 88, 92, 97]),
        "water": ([226, 219, 213, 208, 203, 197, 188, 176], [62, 58, 53, 47, 37, 25, 13, 4],
                  [16, 25, 35, 44, 54, 66, 81, 96]),
        "siding": ([14, 20, 26, 30, 33, 36, 40, 44], [32, 26, 22, 19, 17, 15, 12, 9],
                   [24, 36, 47, 56, 62.5, 67, 73, 81]),
        "soil": ([12, 18, 23, 27, 32], [36, 34, 30, 26, 20], [23, 32, 40, 48, 60]),
        "needle": ([36, 34, 34, 37, 40, 43, 46], [42, 40, 38, 36, 32, 27, 20],
                   [24, 38, 52, 65, 76, 85, 92]),
    },
}
for _vname, _own in _SHORE_OWN.items():
    VARIANTS[_vname.replace("home", "home-shore")] = dict(VARIANTS[_vname], **_SHORE)
    VARIANTS[_vname.replace("home", "home-shore")].update(_own)


def variant_entries(name):
    """The variant's (colour, name) list: every entry, the overridden ramps recoloured."""
    over = VARIANTS[name]
    yield TRANSPARENT, "transparent"
    for ramp, letter, hs, ss, vs in RAMPS:
        if ramp in over:
            hs, ss, vs = over[ramp]
            if not len(hs) == len(ss) == len(vs) == len(RAMPS_LEN[ramp]):
                sys.exit(f"variant {name}: ramp {ramp} needs {len(RAMPS_LEN[ramp])} steps")
        for i, (h, s, v) in enumerate(zip(hs, ss, vs)):
            yield rgb(h, s, v), f"{ramp} {i}"


RAMPS_LEN = {name: hs for name, _, hs, *_ in RAMPS}

# Entry 0 is a placeholder for transparency, so palette indices match the indexed PNGs
# (whose index 0 is transparent) when the .gpl is loaded in LibreSprite or Aseprite.
TRANSPARENT = (255, 0, 255)


def rgb(h, s, v):
    r, g, b = colorsys.hsv_to_rgb((h % 360) / 360, s / 100, v / 100)
    return round(r * 255), round(g * 255), round(b * 255)


def entries():
    yield TRANSPARENT, "transparent"
    for name, letter, hs, ss, vs in RAMPS:
        for i, (h, s, v) in enumerate(zip(hs, ss, vs)):
            yield rgb(h, s, v), f"{name} {i}"


def read_existing():
    """(index, name, hex colour) from the lock file, else from the current .gpl."""
    lock = os.path.join(HERE, "elderglen.lock")
    if os.path.exists(lock):
        out = []
        with open(lock) as f:
            for line in f:
                if line.strip() and not line.startswith("#"):
                    i, name, col = line.rstrip("\n").split("\t")
                    out.append((int(i), name, col))
        return out, "elderglen.lock"
    gpl = os.path.join(HERE, "elderglen.gpl")
    out = []
    if os.path.exists(gpl):
        with open(gpl) as f:
            for line in f:
                m = re.match(r"\s*(\d+)\s+(\d+)\s+(\d+)\s+(.*)$", line)
                if m:
                    col = "#%02x%02x%02x" % tuple(int(m.group(k)) for k in (1, 2, 3))
                    out.append((len(out), m.group(4).strip(), col))
    return out, "elderglen.gpl"


def changes(old, new):
    """Entries of old whose name or colour differ at the same index in new (or are gone)."""
    out = []
    for i, name, col in old:
        if i >= len(new):
            out.append(f"  {i:3d} {name} {col} -> removed")
        elif new[i][1:] != (name, col):
            out.append(f"  {i:3d} {name} {col} -> {new[i][1]} {new[i][2]}")
    return out


def main():
    ap = argparse.ArgumentParser(description="write elderglen.gpl (append only)")
    ap.add_argument("--allow-change", action="store_true",
                    help="write even if existing entries change; prints the changes")
    args = ap.parse_args()
    new = [(i, name, "#%02x%02x%02x" % c) for i, (c, name) in enumerate(entries())]
    old, source = read_existing()
    diff = changes(old, new)
    if diff:
        print(f"{len(diff)} existing entries would change (checked against {source}):")
        print("\n".join(diff[:40]))
        if not args.allow_change:
            sys.exit("refused: the palette is append only (add new ramps at the end of "
                     "RAMPS); rerun with --allow-change only if every PNG is fixed after")
        print("--allow-change given: writing anyway")
    lines = ["GIMP Palette", "Name: Elderglen", "Columns: 8",
             "# Generated by make_palette.py; edit the ramps there, not here.",
             "# Entry 0 is transparency (index 0 in every indexed PNG)."]
    for (r, g, b), name in entries():
        lines.append(f"{r:3d} {g:3d} {b:3d}\t{name}")
    with open(os.path.join(HERE, "elderglen.gpl"), "w") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(HERE, "elderglen.lock"), "w") as f:
        f.write("# index, name, colour of every palette entry; make_palette.py refuses to\n"
                "# change these (append only). Generated, do not edit.\n")
        f.write("".join(f"{i}\t{name}\t{col}\n" for i, name, col in new))
    for vname in VARIANTS:
        ents = list(variant_entries(vname))
        cols = [c for c, _ in ents[1:]]
        if len(set(cols)) != len(cols):
            sys.exit(f"variant {vname}: two entries share a colour")
        vl = ["GIMP Palette", f"Name: Elderglen {vname}", "Columns: 8",
              f"# Variant {vname} of elderglen.gpl, generated by make_palette.py (note 117).",
              "# Same entries at the same indices; only the land ramps' colours differ."]
        vl += [f"{r:3d} {g:3d} {b:3d}\t{n}" for (r, g, b), n in ents]
        with open(os.path.join(HERE, f"elderglen-{vname}.gpl"), "w") as f:
            f.write("\n".join(vl) + "\n")
        print(f"wrote elderglen-{vname}.gpl")
    added = len(new) - len(old)
    print(f"wrote elderglen.gpl and elderglen.lock, {len(new)} entries ({added} added)")


if __name__ == "__main__":
    main()
