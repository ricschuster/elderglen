#!/usr/bin/env python3
"""export_glimpse: the first glimpse sheets (note 119 step 2) from art-source/ into art/.

Reads the indexed source PNGs in art-source/ and writes RGBA sheets with their note 115
name files into art/, rendered on the `home` palette variant
(art-source/palette/elderglen-home.gpl), the same way `px render --palette home` does
(px.read_indexed, px.variant_palette, px.to_rgba). Each sheet is written once per season in
SEASONS: spring on `home`, summer on `home-summer`, fall on `home-fall`, winter on
`home-winter` (note 119 step 12.11, note 120 package 2: the spring pictures recoloured,
ADR 0019 seasons as variants). The tables below name the spring keys; the other seasons'
sheets have the same layout, the season in place of `spring` in every sheet name and key
(art/trees/trees-summer.png, tree-oak-grown-fall, and so on).

Per-season pictures (note 120 package 4): every source is read through source(), so a
source `X.png` with a sibling `X-<season>.png` (objects/oak-winter.png) gives that season's
sheets the sibling instead; the other seasons keep the shared `X.png`, recoloured. A
tree's sibling brings its own gust layers (oak-winter-wood.png, oak-winter-mass.png). A
new season picture is only a new file; keys, cells and anchors stay those of `X.png`
(the cell grows if the sibling is larger). Rerunnable and deterministic: the same
sources always give byte identical files. `npm run art:export` runs it and then Prettier
over the name files.

Sheets (keys carry the season, so no key is in two sheets):

  art/trees/trees-spring.png      tree-<kind>-grown-spring, 48 by 80 cells, each picture
                                  bottom centre, the trunk base anchor at (24, 79)
  art/trees/trees-parts-spring    tree-<kind>-grown-spring-trunk and -crown (note 119
                                  step 12.19): each grown tree as two pictures in the
                                  trees' 48 by 80 cell and anchor, the crown the full
                                  picture where its mass map is painted, the trunk the
                                  rest with the wood layer filled in under the crown (seen
                                  only when the crown bends); the two over each other are
                                  the full picture, pixel for pixel
  art/trees/fruit-trees-spring    tree-fruit-<species>-grown-spring for the six fruit trees (apple,
                                  apricot, cherry, orange, peach, pomegranate; note 115 PT1,
                                  FT1 to FT7), 48 by 80 cells anchored at (24, 79) like the
                                  grown trees, and tree-fruit-orange-plain-spring, the orange's
                                  crown without its summer blossom (FT4: the fruit view keeps
                                  the plain crown), always from plants/orange.png; a sheet of
                                  its own so the trees sheet's layout stays as it is. No gust
                                  parts yet: the fruit trees do not sway. Also
                                  tree-fruit-<species>-young-<0..3>-spring (package YT8): the
                                  young stages, one look all year (the same source, drawn on the
                                  summer palette in every season's sheet); stages 0 to 2 are 16
                                  by 32 anchored at the foot (8, 31), stage 3 is 48 by 56 at (24, 55)
  art/objects/fruit-on-spring     fruit-on-<species>-spring, the six single fruits in 7 by 7
                                  cells, each anchored at its picture's top left (the game
                                  hangs it at the tree's fruit spot)
  art/objects/tea-bush-spring     tea-bush-<0|1|2|bearing>-spring (TB1), 16 by 32 cells anchored
                                  at the foot (8, 31); the bush has one look all year, still
                                  written per season like everything else
  art/trees/young-spring.png      tree-<kind>-<seed|sprout|sapling|bush>-spring (note 119
                                  step 12.9): the young stages 1 to 4 of the four trees,
                                  28 by 40 cells, each picture bottom centre, anchored there;
                                  a sheet of its own so the grown trees' cell stays as it is
  art/buildings/buildings-spring  building-cottage-spring and building-cottage-low-spring (160 by 145,
                                  anchored at the doorstep (80, 144)), and the tier overlays
                                  cottage-chimney2, -windowbox, -hatch and -plinth (note 125 step 6
                                  A4; anchored at their top left pixel), in one 160 by 145 cell
  art/buildings/greenhouse-spring building-greenhouse-ruin-spring and
                                  building-greenhouse-spring (note 119 step 11.1), 96 by
                                  76 cells, anchored at the bottom centre; a sheet of
                                  their own so the cottage's cell and anchor stay as they are
  art/objects/objects-spring      rock-stone-spring-<a..d>, rock-boulder-spring-<a, b>
                                  and weed-spring-<a..d> (step 10.6), stump-felled-spring,
                                  stump-large-spring and log-hollow-spring (step 10.7),
                                  twig-spring-<a..d>, twig-spring-branch-<a..c>, rock-stone-spring-pebbles-<a..c>, mailbox-spring and
                                  mailbox-spring-flag (step 11.8a; the boulders redrawn),
                                  stump-felled-<birch|pine|yew>-spring (step 12.9; the
                                  oak's stump is stump-felled-spring), water-butt-spring
                                  and woodpile-spring (step 12.15; the mailbox is now 19
                                  wide, step 12.20),
                                  32 by 28 cells, each picture bottom centre, anchored
                                  there
  art/objects/cliff-spring        cliff-spring-<a..d>, -foot, -end-l, -end-r (16 by 52) and
                                  cliff-spring-cave (32 by 52), the north edge's rock
                                  face (note 119 step 11.2), each picture bottom centre,
                                  anchored there; a sheet of its own (tall cells)
  art/objects/wildcliff-spring    wildcliff-spring-<piece> and wildcliff-grey-spring-<piece>, the
  and wildcliff-grey-spring       wild maps' cliff faces (note 147 A1; short-, tall- and low-),
                                  each bottom centre in a 32 by 84 cell, anchored there
  art/objects/wildcliff-tiles-spring  the same families' 16 by 16 rims, corners, bare tops and
  and wildcliff-grey-tiles-spring     loose marks; names and placing: src/core/wildcliff.ts
  art/objects/boundary-spring     boundary-spring-wall-<a, b, end-l, end-r> (16 by 24),
                                  -wall-side-<a, b> (16 by 16), -post-<a, b> and -rail
                                  (16 by 24), -hedge-<a, b, end-l, end-r> (16 by 32): the
                                  yard wall, the north fence and the hedgerows (note 119
                                  step 11.3; the wall pictures unused since the yard wall
                                  went at step 11.8a), each bottom centre, anchored there;
                                  a sheet of its own
  art/objects/crops-spring        bin-spring (16 by 18), the shipping bin, bottom centre,
                                  anchored there (the generic crop stages it once held
                                  went with note 123 package C7); a sheet of its own
  art/objects/lilies-spring       lily-spring-<a..e> (note 119 step 11.5): the pond's lily
                                  pads, a large, a medium and a small pad, a large pad
                                  with a flower and a medium one with a bud, anchored at
                                  the leaf's middle; a sheet of its own
  art/objects/ambient-spring      bird-spring-<sit|peck|up|down> and butterfly-spring-<blue|
                                  red|cream>-<open|closed> (note 119 step 12.18): the
                                  songbird and the butterflies, 11 by 10 cells (odd widths,
                                  so a mirrored picture stays on its pixels), each bottom
                                  centre, anchored there (the bird's feet, the butterfly's
                                  tail), smoke-spring-<a..c> (the chimney's puffs) and
                                  cottage-lit-spring (a window's lit panes, anchored at its
                                  top left pixel; step 12.15); a sheet of its own
  art/ground/ground-<g>-spring    ground-<g>-spring-<piece>, 16 by 16 cells, in the
                                  source sheet's order (dual grid pieces 1 to 15 first)

People (issue #1056 package 3), written once on the base palette, not per season:

  art/people/<body>/people-<body>-<layer>
                                  people-<body>-<layer>-<down|right|up>-<0..3>, 16 by 36
                                  cells, 4 walk frames by 3 rows (left is the right row
                                  mirrored at load), from
                                  art-source/people/walk/<body>/<layer>.png, for the ten
                                  bodies (human, elf, wizard, halfling, dwarf; m and f)
                                  and the halfling-child-m and -f villager bodies;
                                  layers hair-short-back, body, eyes (the iris, recoloured
                                  to the eye colour), boots, trousers, shirt,
                                  hair-short-front, and hat (the one hat drawing padded
                                  and moved by the body's head offset). A recolourable
                                  layer's name file adds "ramp" and "tones" (steps 0 to 5).
                                  Also hair-<id>-back|front per hairstyle and acc-<id> per
                                  face item (fixed colours) or facial hair (acc-stubble, -moustache, -beard-short,
                                  -beard-long, -beard-braided, -sideburns, on the hair ramp, so
                                  they carry "ramp" and "tones"), both loaded on demand.

Crop art (note 123 ruling 7), written once on the `home` palette, not per season (the
crops use CROP, ROOT, SOIL and WET, which the season variants leave as home's, and the
core produce ramps, which no variant changes), one entry per group in CROP_GROUPS:

  art/crops/stages-<group>        crop-<id>-g<k> (k from 1 to the crop's stage count),
                                  crop-<id>-ripe, and in the spring sheet the shared
                                  crop-sown and crop-sown-wet (objects/crop-0.png and
                                  crop-0-wet.png): 16 by 32 cells, each picture bottom
                                  centre, anchored at its bottom centre pixel; sources
                                  art-source/crops/<id>-g<k>.png and <id>-ripe.png
  art/items/items-crops           icon-<id>, 16 by 16 cells, the harvested produce, from
                                  art-source/crops/icon-<id>.png (every group's crops)

UI art (note 124, package U2), written once on the `home` palette:

  art/ui/ui                       ui-panel, ui-slot, ui-button and the rest of UI below,
                                  each at its cell's top left with its own size in the
                                  name file's `sizes`; `slices` gives each nine slice's
                                  border [left, right, top, bottom]; from art-source/ui/
  art/ui/marks                    clock, tick, key and the rest of MARKS below (note 167),
                                  the same way; from art-source/ui/mark-<name>.png

The grass pieces are recoloured turf to lawn (note 120 package 1: `lawn`, split from
`meadow`, which keeps the meadow tone, the meadow stamps and the path edging) and
the wet bed is the tilled pieces recoloured soil to wet (dualgrid-rules.json `recolour`), so the sheets hold final tones.
The grass shade sheet is a mask: opaque black where the lip sends the ground beneath one
step down (rules `lip`). RGBA cannot step a palette ramp, so the lip comes pre-coloured:
`ground-<g>-lip-spring` (field earth, path, tilled and wet soil, and the water pieces,
whose earth bank steps down while the water ramps have no step) holds the same pieces under keys
`ground-<g>-lip-spring-<piece>`, every pixel one step down by the rules `lip.step_down`
table. The painter draws them through the shade mask, under the grass (note 119 step 6;
the tilled and wet lips where the live soil layer meets grass, part B; the water lip
where the pond bank meets grass, step 10.4).

Grass tone zones and wildflowers (note 119 step 10.2):

  art/ground/ground-zones-spring  ground-zones-spring-base, -shade, -sunlit and -meadow,
                                  each one row of the zone ramp (rules zones, `lawn`; the meadow row is on `meadow`)
                                  step by step: base, one step down, one step up, and
                                  the meadow tone (art-source/terrain/meadow-stamps.json
                                  `tone`, step 12.1), clamped. The painter recolours a
                                  base colour to the same pixel of the shade, sunlit or
                                  meadow row, as px's zone `step_lut`.
  art/ground/ground-decor-spring  ground-decor-spring-<stamp>, the rules' grass decor
                                  stamps (art-source/stamps/flowers-*.png), final tones,
                                  each at its cell's top left with its own size in the
                                  name file's `sizes`.
  art/ground/ground-meadow-spring ground-meadow-spring-<stamp> (step 12.1): the meadows'
                                  tufts and the flowers the rules' decor lacks
                                  (meadow-stamps.json), cut the same way.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "art-source")
OUT = os.path.join(ROOT, "art")
sys.path.insert(0, os.path.join(SRC, "tools"))
import px  # noqa: E402  (art-source/tools/px.py: palette, reading, recolour tables)

# Season, palette variant: every sheet is written once per season (step 12.11; fall and
# winter since note 120 package 2).
SEASONS = [("spring", "home"), ("summer", "home-summer"), ("fall", "home-fall"),
           ("winter", "home-winter")]
SEASON = "spring"  # the season being written; write() renames the spring keys to it


def seasoned(key):
    """A spring sheet name or key renamed to the season being written."""
    return key if SEASON == "spring" else key.replace("spring", SEASON, 1)


def source(rel):
    """The absolute path of the source picture `rel` (a path under art-source/) for the
    season being written: its sibling `<name>-<season>.png` if there is one (note 120
    package 4, objects/oak-winter.png), else the shared `rel`."""
    stem, ext = os.path.splitext(rel)
    own = os.path.join(SRC, f"{stem}-{SEASON}{ext}")
    return own if os.path.exists(own) else os.path.join(SRC, rel)
with open(os.path.join(SRC, "terrain", "meadow-stamps.json")) as _f:
    MEADOW = json.load(_f)
COLUMNS = 16  # note 115: 16 cells to a row

# Trees, grown stage, spring (note 119: oak, pine; maple draws the birch, mahogany the yew).
# Source anchors (art-source/README.md): the bottom centre of the trunk base.
TREES = [
    ("tree-oak-grown-spring", "objects/oak.png", (24, 71)),
    ("tree-birch-grown-spring", "objects/birch.png", (18, 79)),
    ("tree-pine-grown-spring", "objects/pine.png", (24, 79)),
    ("tree-yew-grown-spring", "objects/yew.png", (24, 63)),
]
# The fruit trees (note 115 PT1 and FT1 to FT7): the six species' grown pictures. A season's
# sibling (cherry-spring.png, orange-summer.png, peach-fall.png, ...) replaces the base one.
FRUIT_SPECIES = ["apple", "apricot", "cherry", "orange", "peach", "pomegranate"]
FRUIT_TREES = [
    (f"tree-fruit-{sp}-grown-spring", f"plants/{sp}.png", (24, 79))
    for sp in FRUIT_SPECIES
] + [("tree-fruit-orange-plain-spring", "plants/orange.png", (24, 79))]
# The young stages 0 to 3 (package YT8): one look all year, so the same source in every
# season's sheet (no siblings are read: the young pictures have none). Stages 0 to 2 are 16 by
# 32, stage 3 is 48 by 56; the anchor is the foot, bottom centre.
FRUIT_YOUNG = [
    (f"tree-fruit-{sp}-young-{n}-spring", f"plants/{sp}-young-{n}.png",
     (24, 55) if n == 3 else (8, 31))
    for sp in FRUIT_SPECIES for n in range(4)
]
FRUIT_TREES = FRUIT_TREES + FRUIT_YOUNG
FRUIT_SHARED = {"tree-fruit-orange-plain-spring"}  # read plants/orange.png, never a sibling
TEA_STAGES = ["0", "1", "2", "bearing"]
# Young trees (step 12.9): the rules' stages 1 to 4 drawn as seed, sprout, sapling and bush
# (young-trees-seed.py), anchored at the bottom centre.
YOUNG = [
    (f"tree-{art}-{look}-spring", f"objects/young-{art}-{look}.png")
    for art in ("oak", "birch", "pine", "yew")
    for look in ("seed", "sprout", "sapling", "bush")
]
# The cottage by house tier (note 125 step 6 A4): the tall base (tiers 2 and 3), the low
# base (tiers 0 and 1), both anchored at the doorstep, and the tier overlays, each anchored
# at its top left pixel and drawn at its spot's top left (cottage2-spec.json `overlays`).
BUILDINGS = [
    ("building-cottage-spring", "objects/cottage.png", (80, 144)),
    ("building-cottage-low-spring", "objects/cottage-low.png", (80, 144)),
    ("cottage-chimney2-spring", "objects/cottage-chimney2.png", (0, 0)),
    ("cottage-windowbox-spring", "objects/cottage-windowbox.png", (0, 0)),
    ("cottage-hatch-spring", "objects/cottage-hatch.png", (0, 0)),
    ("cottage-plinth-spring", "objects/cottage-plinth.png", (0, 0)),
    # Note 125 BR1: the timber road bridge for the village's middle crossing
    # (bridge-road-seed.py), anchored at the bottom centre; winter sibling by source().
    ("bridge-road-spring", "objects/bridge-road.png", (64, 91)),
    # Note 125 BR4, note 126 BD2: the stone humpback bridge (bridge-arch-seed.py, the BR3 B2 pick,
    # redrawn with a 3 row earth deck by bridge-arch3-seed.py for town plan revision 2), 128 by
    # 92, anchored at the bottom centre; winter sibling by source().
    ("bridge-arch-spring", "objects/bridge-arch.png", (64, 91)),
    # Note 126 LT1: the Long Table (long-table-seed.py), the village hall in its two states,
    # 288 by 212, anchored at the bottom centre (the door's foot); winter siblings by source().
    # Note 126 IN1, IN2: the inn and kitchen (inn-seed.py, trimmed by inn2-trim.py for town plan
    # revision 2), 240 by 204, anchored at the bottom centre (the door's foot); winter sibling
    # by source().
    ("inn-spring", "objects/inn.png", (120, 203)),
    # Note 126 OU2: the Outpost at standing-room size (outpost2-seed.py, from the OU1b picture),
    # 192 by 224 (the 12 tile lot wide, the tower 181 px tall), the building only (the stall yard
    # is its own picture), anchored at the door's foot (104, 223), the stone step's bottom row;
    # winter sibling by source().
    ("outpost-spring", "objects/outpost.png", (104, 223)),
    # Note 126 LB1: the dwarf library (library-seed.py, MB2b L1), 160 by 176 (the 10 tile lot),
    # anchored at the door's foot (88, 175); winter sibling by source().
    ("library-spring", "objects/library.png", (88, 175)),
    # Note 126 HL1: the elf healer (healer-seed.py, MB2 healer), 160 by 200 (the 10 tile lot),
    # anchored at the door's foot step (88, 179); winter sibling by source().
    ("healer-spring", "objects/healer.png", (88, 179)),
    # Note 126 ST1: the Brimmer general store (store-seed.py, MB3 store), 160 by 168 (the 10 tile
    # lot), anchored at the door's foot step (88, 167); winter sibling by source().
    ("store-spring", "objects/store.png", (88, 167)),
    # Note 126 HT1: the Brimmer hatter (hatter-seed.py, MB3 hatter), 160 by 168 (the 10 tile
    # lot), anchored at the door's foot step (88, 167); winter sibling by source().
    ("hatter-spring", "objects/hatter.png", (88, 167)),
    # Note 126 SM1: the Brimmer smithy (smithy-seed.py, MB3 smithy), 160 by 168 (the 10 tile
    # lot), anchored at the door's foot step (88, 167); winter sibling by source().
    ("smithy-spring", "objects/smithy.png", (88, 167)),
    # Note 126 SW1: the Brimmer sawmill (sawmill-seed.py, MB3 sawmill), 224 by 208 (the 14 tile
    # lot), anchored at the door's foot step (120, 207); winter sibling by source().
    ("sawmill-spring", "objects/sawmill.png", (120, 207)),
    # Note 126 BY1: the Brimmer young adults' burrow (burrow-young-seed.py, MB3 young), 96 by 88
    # (the 6 tile lot); BY2: redrawn 128 by 112 (the 8 by 6 lot, ruling 6); BY2c: 128 by 128 (standing room), anchored at the door's
    # foot step (72, 127); winter sibling by source().
    ("burrow-young-spring", "objects/burrow-young.png", (72, 127)),
    # Note 126 BR1: the Brimmer retired couple's burrow (burrow-retired-seed.py, MB3 retired), 96 by 88,
    # BR2: redrawn 128 by 128 (standing room, ruling 6), anchored at the door's foot step (72, 127);
    # winter sibling by source().
    ("burrow-retired-spring", "objects/burrow-retired.png", (72, 127)),
    # Note 126 BG1: the Brimmer gardener's burrow (burrow-gardener-seed.py, MB3 gardener), 96 by 86
    # BG2: redrawn 128 by 128 (standing room, ruling 6), anchored at the door's foot step (72, 127);
    # winter sibling by source().
    ("burrow-gardener-spring", "objects/burrow-gardener.png", (72, 127)),
    # Note 138 O6 P1: the seven outlying buildings (O2 to O5), each anchored at the door's foot
    # (the door column's centre x, the bottom row); the base picture is the summer one, the
    # winter sibling comes by source(). Door overlays and props are a later package.
    ("fisher-hut-spring", "objects/fisher-hut.png", (88, 143)),
    ("farmstead-spring", "objects/farmstead.png", (72, 159)),
    ("beach-elf-house-spring", "objects/beach-elf-house.png", (56, 127)),
    ("forge-hut-spring", "objects/forge-hut.png", (56, 149)),
    ("hermit-tower-spring", "objects/hermit-tower.png", (56, 199)),
    ("mine-mouth-spring", "objects/mine-mouth.png", (40, 95)),
    ("quarry-tent-spring", "objects/quarry-tent.png", (24, 63)),
    # Note 138 O6 P2: door overlays (same size and anchor as the picture) and put-out props
    # (one cell each, "#x,y,w,h" crops the prop sheet; anchored at the bottom left, so the prop
    # stands by its left foot). Winter is the summer picture on the winter palette.
    ("fisher-hut-door-shut-spring", "objects/fisher-hut-door-shut.png", (72, 143)),
    ("fisher-hut-door-open-spring", "objects/fisher-hut-door-open.png", (72, 143)),
    ("fisher-hut-prop-0-spring", "objects/fisher-hut-props.png#0,0,16,32", (0, 31)),
    ("fisher-hut-prop-1-spring", "objects/fisher-hut-props.png#16,0,16,32", (0, 31)),
    ("fisher-hut-prop-2-spring", "objects/fisher-hut-props.png#32,16,24,16", (0, 15)),
    ("farmstead-door-shut-spring", "objects/farmstead-door-shut.png", (72, 159)),
    ("farmstead-door-open-spring", "objects/farmstead-door-open.png", (72, 159)),
    ("farmstead-prop-0-spring", "objects/farmstead-props.png#0,0,24,32", (0, 31)),
    ("farmstead-prop-1-spring", "objects/farmstead-props.png#24,0,24,32", (0, 31)),
    ("farmstead-prop-2-spring", "objects/farmstead-props.png#48,0,16,32", (0, 31)),
    ("beach-elf-house-door-shut-spring", "objects/beach-elf-house-door-shut.png", (56, 127)),
    ("beach-elf-house-door-open-spring", "objects/beach-elf-house-door-open.png", (56, 127)),
    ("beach-elf-house-prop-0-spring", "objects/beach-elf-house-props.png#16,0,16,32", (0, 31)),
    ("beach-elf-house-prop-1-spring", "objects/beach-elf-house-props.png#0,0,16,32", (0, 31)),
    ("beach-elf-house-prop-2-spring", "objects/beach-elf-house-props.png#32,16,24,16", (0, 15)),
    ("forge-hut-door-shut-spring", "objects/forge-hut-door-shut.png", (56, 149)),
    ("forge-hut-door-open-spring", "objects/forge-hut-door-open.png", (56, 149)),
    ("forge-hut-prop-0-spring", "objects/forge-hut-props.png#0,0,24,32", (0, 31)),
    ("forge-hut-prop-1-spring", "objects/forge-hut-props.png#24,0,32,32", (0, 31)),
    ("forge-hut-prop-2-spring", "objects/forge-hut-props.png#56,0,24,32", (0, 31)),
    # Note 126 SQ1: the square's props (well-seed.py, stall-seed.py, fence-square-seed.py),
    # each anchored at its bottom centre; the fence pieces are 16 by 24 and tile left, mid, right.
    ("well-spring", "objects/well.png", (16, 39)),
    ("stall-spring", "objects/stall.png", (24, 47)),
    ("fence-sq-left-spring", "objects/fence-sq-left.png", (8, 23)),
    ("fence-sq-mid-spring", "objects/fence-sq-mid.png", (8, 23)),
    ("fence-sq-right-spring", "objects/fence-sq-right.png", (8, 23)),
    ("fence-sq-post-spring", "objects/fence-sq-post.png", (8, 23)),
    ("long-table-ruined-spring", "objects/long-table-ruined.png", (144, 211)),
    ("long-table-restored-spring", "objects/long-table-restored.png", (144, 211)),
    # Note 126 LT2: the granary wing (long-table-wing-seed.py), 80 by 108, anchored at the
    # bottom right where its picture stands 22 px under the hall's west end; and the paved
    # forecourt with steps (long-table-forecourt-seed.py), 256 by 48, anchored bottom centre.
    ("long-table-wing-ruined-spring", "objects/long-table-wing-ruined.png", (80, 107)),
    ("long-table-wing-restored-spring", "objects/long-table-wing-restored.png", (80, 107)),
    ("long-table-forecourt-ruined-spring", "objects/long-table-forecourt-ruined.png", (128, 47)),
    ("long-table-forecourt-restored-spring", "objects/long-table-forecourt-restored.png", (128, 47)),
]
# Note 126 WH2: the sawmill's water wheel along the river (mill-wheel-v2-seed.py), eight frames
# of one turn of a paddle pitch, 64 by 80 each, anchored at the bottom left corner of the
# `mill-wheel` region (32, 79); keys `mill-wheel-spring-0` to `-7`; winter siblings by source().
WHEEL = [(f"mill-wheel-spring-{k}", f"objects/mill-wheel-{k}.png", (32, 79)) for k in range(8)]
# The greenhouse (step 11.1): the day 1 ruin and the house the Larder reward repairs.
GREENHOUSE = [
    # Note 137 F4: the v2 glass house, 96 by 112 (6 by 4 tiles), anchored at its bottom centre.
    ("building-greenhouse-ruin-spring", "objects/greenhouse-v2-ruin.png", (48, 111)),
    ("building-greenhouse-spring", "objects/greenhouse-v2.png", (48, 111)),
]
# The farm buildings (note 137 F6a): one picture each, a `-winter` sibling by source(); the
# `-open` pictures are their own sources. Keys are built by src/core/farmbuildinglooks.ts.
_COOP = ["", "-big", "-deluxe"]
_BARN = ["", "-big", "-deluxe"]
FARM_BUILDINGS = (
    [(f"building-coop{t}{o}-spring", f"objects/coop{t}{o}.png", (48, 99))
     for t in _COOP for o in ("", "-open")]
    + [(f"building-barn{t}{o}-spring", f"objects/barn{t}{o}.png", (56, 127))
       for t in _BARN for o in ("", "-open")]
    + [("building-silo-spring", "objects/silo.png", (24, 123)),
       ("building-stable-spring", "objects/stable.png", (32, 69))]
    + [(f"building-cabin-{k}{t}-spring", f"objects/cabin-{k}{t}.png", (32, 99))
       for k in ("log", "stone", "plank") for t in ("", "-t1", "-t2")]
    + [("site-coop-spring", "objects/site-coop.png", (48, 75)),
       ("site-barn-spring", "objects/site-barn.png", (56, 103)),
       ("site-stable-spring", "objects/site-stable.png", (32, 59)),
       ("site-silo-spring", "objects/site-silo.png", (24, 95))]
)
# Note 147 W2: the village's windows lit from inside, each over its building's own picture and with
# its anchor (scenery-village-seed.py). The ruined hall has none.
BUILDINGS_LIT = [
    (key.replace("-spring", "-lit-spring"), rel.replace(".png", "-lit.png"), at)
    for key, rel, at in BUILDINGS
    if os.path.exists(os.path.join(SRC, rel.replace(".png", "-lit.png")))
    and not key.startswith("building-cottage")
]
# Field clutter (note 119 step 10.6): small stones, boulders (look only, a stone rock all
# the same) and weeds, each anchored at its bottom centre; the painter picks one per tile.
CLUTTER = [
    ("rock-stone-spring-a", "objects/stone-a.png"),
    ("rock-stone-spring-b", "objects/stone-b.png"),
    ("rock-stone-spring-c", "objects/stone-c.png"),
    ("rock-stone-spring-d", "objects/stone-d.png"),
    # Step 12.13: pebble clusters (more looks of a small stone), debris-seed.py.
    ("rock-stone-spring-pebbles-a", "objects/pebbles-a.png"),
    ("rock-stone-spring-pebbles-b", "objects/pebbles-b.png"),
    ("rock-stone-spring-pebbles-c", "objects/pebbles-c.png"),
    # The boulders redrawn bigger at step 11.8a (fixes-seed.py); rock.png and boulder.png
    # were the step 10.6 pair.
    ("rock-boulder-spring-a", "objects/boulder-big-a.png"),
    ("rock-boulder-spring-b", "objects/boulder-big-b.png"),
    ("weed-spring-a", "objects/weed-a.png"),
    ("weed-spring-b", "objects/weed-b.png"),
    ("weed-spring-c", "objects/weed-c.png"),
    ("weed-spring-d", "objects/weed-d.png"),
    # Wood clutter (step 10.7): the stump a felled tree leaves (1 tile), and the large
    # stump and the hollow log, each one picture over its 2 by 2 block.
    ("stump-felled-spring", "objects/stump-felled.png"),
    ("stump-large-spring", "objects/stump-large.png"),
    ("log-hollow-spring", "objects/log-hollow.png"),
    # Step 11.8a: four twigs in place of the painted placeholder, and the farm mailbox,
    # flag down and flag up (fixes-seed.py).
    ("twig-spring-a", "objects/twig-a.png"),
    ("twig-spring-b", "objects/twig-b.png"),
    ("twig-spring-c", "objects/twig-c.png"),
    ("twig-spring-d", "objects/twig-d.png"),
    # Step 12.13: fallen branches (more looks of a twig), debris-seed.py.
    ("twig-spring-branch-a", "objects/branch-a.png"),
    ("twig-spring-branch-b", "objects/branch-b.png"),
    ("twig-spring-branch-c", "objects/branch-c.png"),
    ("mailbox-spring", "objects/mailbox.png"),
    ("mailbox-spring-flag", "objects/mailbox-flag.png"),
    # Step 12.15: the water butt and the woodpile by the cottage (cottage-details-seed.py).
    ("water-butt-spring", "objects/water-butt.png"),
    ("woodpile-spring", "objects/woodpile.png"),
    # Step 12.9: the stump a felled birch, pine or yew leaves (young-trees-seed.py).
    ("stump-felled-birch-spring", "objects/stump-felled-birch.png"),
    ("stump-felled-pine-spring", "objects/stump-felled-pine.png"),
    ("stump-felled-yew-spring", "objects/stump-felled-yew.png"),
]
# Tall grass (note 120 W2, tallgrass-seed.py): each drawing in eight stances (note 150), so a patch
# does not read as a grid: (pixels across, pixels up, mirrored). Keys `grass-<season>-<a..c><1..8>`.
GRASS_STANCES = [(-2, 1, 0), (2, 1, 1), (-1, 0, 1), (1, 2, 0),
                 (-1, 2, 0), (1, 0, 1), (-2, 0, 1), (2, 2, 0)]


def tallgrass(pal):
    """The tall grass sheet of one season: the stances are baked into the 20 by 20 cells."""
    names, pics = [], []
    for n in "abc":
        idx = px.read_indexed(source(f"objects/tallgrass-{n}.png"))
        h, w = idx.shape
        for k, (dx, up, flip) in enumerate(GRASS_STANCES, 1):
            cell = np.zeros((20, 20), np.uint8)
            x, y = (20 - w) // 2 + dx, 20 - h - up
            cell[y:y + h, x:x + w] = idx[:, ::-1] if flip else idx
            names.append(f"grass-spring-{n}{k}")
            pics.append(cell)
    packed, _ = pack(pics, (20, 20))
    write("objects", "tallgrass-spring", px.to_rgba(packed, pal), (20, 20), names,
          {n: [10, 19] for n in names})


# The north edge (step 11.2): the rock face pieces along the band, the ends by the
# Forest gap, the foot above the side woods and the cave's mouth.
CLIFF = [
    (f"cliff-spring-{n}", f"objects/cliff-{n}.png")
    for n in ("a", "b", "c", "d", "foot", "end-l", "end-r", "cave")
]
# The wild maps' cliffs (note 147, package A1): art-source/cliffs/<sheet>[-winter].png, cut by the
# boxes in wildcliff.json. (Key family, output sheet, source sheet, box group.)
WILDCLIFF = [
    ("wildcliff-spring", "wildcliff-spring", "faces", "faces"),
    ("wildcliff-spring", "wildcliff-tiles-spring", "tiles", "tiles"),
    ("wildcliff-grey-spring", "wildcliff-grey-spring", "faces-grey", "faces-grey"),
    ("wildcliff-grey-spring", "wildcliff-grey-tiles-spring", "tiles-grey", "tiles"),
]


def wildcliffs(pal):
    """The wild cliff sheets of one season (WILDCLIFF)."""
    with open(os.path.join(SRC, "cliffs", "wildcliff.json")) as f:
        boxes = json.load(f)
    for family, sheet, src, group in WILDCLIFF:
        idx = px.read_indexed(source(f"cliffs/{src}.png"))
        names = [f"{family}-{n}" for n in boxes[group]]
        pics = [idx[y:y + h, x:x + w] for x, y, w, h in boxes[group].values()]
        cell = (max(p.shape[1] for p in pics), max(p.shape[0] for p in pics))
        packed, offsets = pack(pics, cell)
        anchors = {n: [p.shape[1] // 2 + ox, p.shape[0] - 1 + oy]
                   for n, p, (ox, oy) in zip(names, pics, offsets)}
        write("objects", sheet, px.to_rgba(packed, pal), cell, names, anchors)


# The wild maps' fixed scenery (note 147, package A3a): art-source/scenery/<name>[-<season>].png,
# listed with its sizes and seasons in src/core/scenery.ts. Three sheets by size, so that the
# giant oak does not set every piece's cell. A name in SCENERY_ONLY is left out elsewhere.
SCENERY = {
    "scenery-small-spring": [
        # package W2: Hearthwell's gardens
        "garden-fence-left", "garden-fence-mid", "garden-fence-right", "garden-fence-post",
        "garden-wall-a", "garden-wall-b", "garden-wall-left", "garden-wall-right",
        "bush-small-a", "bush-small-b", "bush-small-a-berries", "bush-small-b-berries", "bramble", "fern-small", "fern-medium", "grass-tuft",
        "bluebells", "dock-leaves", "mushroom-log", "old-stump", "boulder-small", "camp-fire-out",
        "camp-fire-0", "camp-fire-1", "camp-fire-2", "camp-fire-3", "camp-bench", "camp-pack",
        "stepping-stone-a", "stepping-stone-b", "stepping-stone-c", "jetty-shore", "jetty-middle",
        "jetty-end", "reeds-c", "shore-stone-a", "shore-stone-b",
        # package A4: the Mountain, the Quarry and the Lake cove
        "heather-a", "heather-b", "alpine-flowers", "dry-shrub", "cut-blocks-small", "mine-cart",
        "rail-across", "rail-down", "rail-bend-down", "rail-bend-up", "rail-buffer",
        "glint-stones-0", "glint-stones-1", "glint-stones-2", "water-lilies-b", "mooring-post",
        # package A3b: the Secret Woods
        "root-run-c", "mushrooms-brown", "carved-stone-star", "leaf-litter-b",
        # package A5: the Beach and the delta
        "driftwood-small-a", "driftwood-small-b", "rope-coil", "marram-b", "sea-holly", "thrift",
        "seaweed-line-b", "shell-grit", "sea-rock-medium", "sea-rock-small", "kingcups",
        # package A6a: the Forest's festivals
        "seedling-crate", "seed-baskets", "flower-tub", "rope-rail", "rope-rail-end", "sledge",
        "snow-lantern", "snow-lantern-lit", "ice-hole-a", "ice-hole-b", "ice-stool",
        *[f"seed-packet-{f}" for f in range(8)],
        # package A6b: the green, the hedge maze and the Beach's lanterns
        "hay-seat", "eve-gourd", "eve-gourd-lit", "hedge-lantern", "hedge-lantern-lit", "hedge-sign",
        "lantern-basket", "lantern-basket-lit", "driftwood-bench",
        *[f"float-lantern-{k}-{f}" for k in "abc" for f in range(4)],
        # package A6c: Hearthwell's festivals
        "hall-wreath"],
    "scenery-spring": [
        # package W2: Hearthwell's gardens
        "wedding-arch", "wedding-candles",
        "garden-hedge-a", "garden-hedge-b", "garden-hedge-left", "garden-hedge-right",
        "veg-bed-a", "veg-bed-b", "flower-bed-a", "flower-bed-b", "herb-bed",
        "bush-a", "bush-b", "bush-a-berries", "bush-b-berries", "bush-c", "thicket", "fern-large", "foxglove", "log-side", "log-away",
        "dead-trunk", "roots", "boulder-large", "boulder-medium", "toadstools-back",
        "toadstools-front", "camp-tent", "camp-kettle", "signpost", "footbridge", "reeds-a",
        "reeds-b", "bulrushes", "sunk-log",
        "rapids-0", "rapids-1", "rapids-2", "rapids-3", "stonebridge-front-left",
        "stonebridge-front-middle-a", "stonebridge-front-middle-b", "stonebridge-front-right",
        "grey-boulder-large", "grey-boulder-medium", "grey-boulder-cluster", "waymark-stone",
        "cairn-shrine", "yard-bench", "cut-blocks-large", "stone-sledge", "carved-lintel",
        "tool-rack", "stone-stack", "timber-props", "spoil-heap", "pit-lantern",
        "pit-lantern-lit", "ladder", "cove-lantern", "cove-lantern-lit", "stone-bench", "ivy-a",
        "ivy-b", "water-lilies-a", "root-run-a", "root-run-b", "fern-bank", "fern-tall",
        "mushrooms-pale", "glowcaps", "glowcaps-lit", "spirit-stone", "spirit-stone-awake",
        "carved-stone-leaf", "carved-stone-slab", "pool-root", "pool-stones", "moss-patch-a",
        "moss-patch-b", "leaf-litter-a",
        "pier-shore", "pier-plank", "pier-middle", "pier-end", "driftwood-log", "driftwood-root",
        "rowboat-beached", "rowboat-moored", "net-rack", "crab-pots", "fish-casks", "net-floats", "dock-lantern",
        "dock-lantern-lit", "marram-a", "marram-c", "seaweed-line-a", "sea-rock-large",
        "sea-stack-small", "reedbed-a", "reedbed-c", "bulrush-bed", "mud-bank-a", "mud-bank-b",
        "eel-traps",
        "swap-table", "swap-table-b", "seed-sacks", "seedling-crates", "seedling-cart", "fair-board", "bunting",
        "bunting-post", "prize-table", "brazier", "brazier-lit-0", "brazier-lit-1",
        "brazier-lit-2", "brazier-lit-3", "wood-sledge", "fish-scale", "snowman-a", "snowman-b",
        "ice-carving",
        "show-table", "show-judge", "show-neighbour", "show-child", "show-baker", "apple-barrels",
        "corn-stook", "gourd-heap", "eve-scarecrow", "eve-gourds", "eve-gourds-lit", "eve-raven", "eve-guest",
        "eve-ghost-0", "eve-ghost-1", "eve-ghost-2", "eve-ghost-3", "hedge-wicket", "hedge-ball",
        "lantern-string", "lantern-string-lit", "lantern-pole", "lantern-pole-lit",
        # package M4: the sand's rock pools (A2), from terrain/wild
        "rockpool-a", "rockpool-b", "rockpool-c",
        # package E5: steps up a cliff; the tall ones are in the large sheet
        *[f"stairs{r}-{t}-{h}" for r in ("", "-brown") for t in (2, 3) for h in ("low", "short")],
        # package A6c: Hearthwell's festivals
        "hat-stand-a", "hat-stand-b", "hat-mirror", "parade-standard", "costume-stall", "cake-board",
        "feast-cauldron-0", "feast-cauldron-1", "feast-cauldron-2", "feast-cauldron-3", "gift-pile",
        "market-lanterns", "market-lanterns-lit", "market-curios", "market-curios-lit", "market-trader",
        "market-trader-lit", "market-hats", "market-hats-lit", "pier-booth", "pier-booth-lit",
        "hall-spread-a", "hall-spread-a-lit", "hall-spread-b", "hall-spread-b-lit", "hall-candles",
        "hall-candles-lit", "hall-pudding", "hall-pudding-lit", "hall-garland", "hall-mantel",
        # the carts' stop (note 147, "Left, can wait")
        "travel-cart"],
    "scenery-large-spring": [
        "wedding-garland",
        "giant-oak",
        "waterfall-tall-0", "waterfall-tall-1", "waterfall-tall-2", "waterfall-tall-3",
        "waterfall-short-0", "waterfall-short-1", "waterfall-short-2", "waterfall-short-3",
        "stonebridge-left", "stonebridge-middle-a", "stonebridge-middle-b", "stonebridge-right",
        "plankbridge-ruined", "plankbridge", "plankbridge-front", "ravine-top", "ravine-middle",
        "ravine-bottom", "rock-stack", "bent-pine", "rockfall", "derrick", "willow",
        "willow-small", "ferry", "ferry-ruined", "root-arch",
        "dock-shore", "dock-plank", "dock-middle", "dock-end", "tidebridge-ruined", "tidebridge",
        "tidebridge-front", "sea-stack", "skerry", "reedbed-b", "marsh-alder", "fish-weir",
        "seed-stall", "fair-arch", "frost-counter",
        "bandstand", "show-counter", "cider-stall", "eve-booth", "lantern-stall", "lantern-stall-lit",
        "bonfire", "bonfire-lit-0", "bonfire-lit-1", "bonfire-lit-2", "bonfire-lit-3",
        *[f"stairs{r}-{t}-tall" for r in ("", "-brown") for t in (2, 3)],
        # package A6c: Hearthwell's festivals
        "hat-counter", "ribbon-pole", "cake-table-left", "cake-table-middle", "cake-table-right",
        "feast-tree", "feast-tree-lit", "feast-table-west", "feast-table-west-lit", "feast-table-east",
        "feast-table-east-lit", "market-pier", "hall-tree", "hall-tree-lit"],
    # The elder trees have a sheet of their own, so that their size stays out of the others' cells.
    "scenery-huge-spring": ["wedding-runner", "elder-spreading", "elder-silver", "elder-hollow", "fallen-giant",
                            "old-hull"],
}
# The sun shafts: cream 0 to 4 in the source stand for these strengths of one warm white. One
# sheet for all seasons.
SHAFTS = ["sun-shafts-a", "sun-shafts-b"]
LIGHT = (255, 244, 200)
LIGHT_ALPHA = (22, 40, 58, 76, 150)
SCENERY_ONLY = {"bluebells": ["spring"], "foxglove": ["spring", "summer", "fall"],
                "dock-leaves": ["spring", "summer", "fall"], "alpine-flowers": ["spring", "summer"],
                "water-lilies-a": ["spring", "summer", "fall"],
                "water-lilies-b": ["spring", "summer", "fall"], "kingcups": ["spring", "summer"]}
# The festivals' own pieces are there in one season only.
FAIR = ["seed-stall", "swap-table", "swap-table-b", "seed-sacks", "seedling-crate", "seedling-crates",
        "seed-baskets", "flower-tub", "seedling-cart", "fair-board", "fair-arch",
        *[f"seed-packet-{f}" for f in range(8)]]
FROST = ["frost-counter", "prize-table", "rope-rail", "rope-rail-end", "brazier", "sledge",
         "wood-sledge", "fish-scale", "snow-lantern", "snow-lantern-lit", "snowman-a",
         "snowman-b", "ice-carving", "ice-hole-a", "ice-hole-b", "ice-stool", "brazier-lit-0",
         "brazier-lit-1", "brazier-lit-2", "brazier-lit-3"]
SCENERY_ONLY |= {n: ["spring"] for n in FAIR} | {n: ["winter"] for n in FROST}
HARVEST = ["bandstand", "show-table", "show-counter", "show-judge", "show-neighbour", "show-child", "show-baker",
           "cider-stall", "apple-barrels", "corn-stook", "gourd-heap", "hay-seat"]
EVE = ["eve-booth", "eve-scarecrow", "eve-gourds", "eve-gourds-lit", "eve-gourd", "eve-gourd-lit", "eve-raven",
       "eve-guest", "eve-ghost-0", "eve-ghost-1", "eve-ghost-2", "eve-ghost-3", "hedge-lantern",
       "hedge-lantern-lit", "hedge-sign", "hedge-wicket", "hedge-ball"]
LAMPLIGHT = ["lantern-stall", "lantern-stall-lit", "lantern-pole", "lantern-pole-lit", "lantern-basket",
             "lantern-basket-lit", "driftwood-bench"]
LAMPLIGHT += [f"float-lantern-{k}-{f}" for k in "abc" for f in range(4)]
BOTH = ["bonfire", "lantern-string", "lantern-string-lit"] + [f"bonfire-lit-{f}" for f in range(4)]
SCENERY_ONLY |= {n: ["fall"] for n in HARVEST + EVE} | {n: ["summer"] for n in LAMPLIGHT}
# Package A6c, one season each; the fire and the lanterns are at the Night Market and the feast too.
PARADE = ["hat-counter", "hat-stand-a", "hat-stand-b", "hat-mirror", "ribbon-pole", "parade-standard"]
CAKES = ["cake-table-left", "cake-table-middle", "cake-table-right", "costume-stall", "cake-board"]
MIDWINTER = ["feast-tree", "feast-tree-lit", "feast-table-west", "feast-table-west-lit", "feast-table-east",
             "feast-table-east-lit", "feast-cauldron-0", "feast-cauldron-1", "feast-cauldron-2",
             "feast-cauldron-3", "gift-pile", "market-lanterns", "market-lanterns-lit", "market-curios",
             "market-curios-lit", "market-trader", "market-trader-lit", "market-hats", "market-hats-lit",
             "pier-booth", "pier-booth-lit", "market-pier", "hall-spread-a", "hall-spread-a-lit",
             "hall-spread-b",
             "hall-spread-b-lit", "hall-candles", "hall-candles-lit", "hall-pudding", "hall-pudding-lit",
             "hall-garland", "hall-mantel", "hall-wreath", "hall-tree", "hall-tree-lit"]
SCENERY_ONLY |= {n: ["spring"] for n in PARADE} | {n: ["summer"] for n in CAKES} | {n: ["winter"] for n in MIDWINTER}
SCENERY_ONLY |= {n: ["summer", "fall", "winter"] for n in BOTH} | {"flower-tub": ["spring", "summer", "fall", "winter"]}
SCENERY_ONLY |= {"hay-seat": ["spring", "summer", "fall"], "wedding-candles": ["winter"]}
SCENERY_ONLY |= {n: ["summer", "winter"] for n in LAMPLIGHT if n.startswith(("lantern-basket", "float-"))}

SCENERY_ONLY |= {f"bush-{k}-berries": ["spring", "fall"] for k in ("a", "b", "small-a", "small-b")}


def scenery(pal):
    """The scenery sheets of one season, each picture anchored at its bottom centre."""
    for sheet, names in SCENERY.items():
        items = []
        for n in names:
            if SEASON not in SCENERY_ONLY.get(n, [SEASON]):
                continue
            path = f"terrain/wild/{n}.png" if n.startswith("rockpool") else f"scenery/{n}.png"
            h, w = px.read_indexed(source(path)).shape
            items.append((f"scenery-spring-{n}", path, (w // 2, h - 1)))
        objects("scenery", sheet, items, pal)
    if SEASON == "spring":
        sun_shafts()
    if SEASON == "fall":
        hedge_maze(pal)


HEDGE_MASKS = 47  # the shapes of a hedge cell by its open neighbours, in rising order


def hedge_maze(pal):
    """The clipped hedge of the Hollow Eve maze (note 147 A6b), fall only: `hedge-maze-fall`, one tile
    of 16 by 32 a wall cell, 8 to a row. `hedgeMazeKey` in src/core/scenery.ts picks the tile."""
    sheet = px.read_indexed(os.path.join(SRC, "scenery", "hedge-maze-fall.png"))
    if sheet.shape != (HEDGE_MASKS * 32, 8 * 16):
        raise SystemExit(f"hedge-maze-fall.png is {sheet.shape}")
    names = [f"hedge-maze-spring-{m}-{p}" for m in range(HEDGE_MASKS) for p in range(8)]
    write("scenery", "hedge-maze-spring", px.to_rgba(sheet, pal), (16, 32), names)


def sun_shafts():
    """The shafts of light as see through pictures (SHAFTS), anchored at their bottom centre."""
    pics = [px.read_indexed(os.path.join(SRC, "scenery", n + ".png")) for n in SHAFTS]
    cell = (max(p.shape[1] for p in pics), max(p.shape[0] for p in pics))
    packed, offsets = pack(pics, cell)
    rgba = np.zeros(packed.shape + (4,), np.uint8)
    for step, alpha in enumerate(LIGHT_ALPHA):
        rgba[packed == px.INDEX_OF[("cream", step)]] = LIGHT + (alpha,)
    names = [f"scenery-light-{n}" for n in SHAFTS]
    anchors = {n: [p.shape[1] // 2 + ox, p.shape[0] - 1 + oy]
               for n, p, (ox, oy) in zip(names, pics, offsets)}
    write("scenery", "scenery-light", rgba, cell, names, anchors)


# The yard wall, the north fence and the hedgerows (step 11.3).
BOUNDARY = [
    ("boundary-spring-wall-a", "objects/drystone-wall.png"),
    ("boundary-spring-wall-b", "objects/drystone-wall-v2.png"),
    ("boundary-spring-wall-end-l", "objects/drystone-wall-end-l.png"),
    ("boundary-spring-wall-end-r", "objects/drystone-wall-end-r.png"),
    ("boundary-spring-wall-side-a", "objects/drystone-wall-side.png"),
    ("boundary-spring-wall-side-b", "objects/drystone-wall-side-v2.png"),
    ("boundary-spring-post-a", "objects/fence-post.png"),
    ("boundary-spring-post-b", "objects/fence-post-v2.png"),
    ("boundary-spring-rail", "objects/fence-rail.png"),
    ("boundary-spring-hedge-a", "objects/hedgerow.png"),
    ("boundary-spring-hedge-b", "objects/hedgerow-v2.png"),
    ("boundary-spring-hedge-end-l", "objects/hedgerow-end-l.png"),
    ("boundary-spring-hedge-end-r", "objects/hedgerow-end-r.png"),
]
# The shipping bin (step 11.4); the crop art is exported by crop_art below.
CROPS = [("bin-spring", "objects/bin.png")]
# The crop art (note 123): crop ids by group, one stages sheet each (art/crops/
# stages-<group>.png); the summer, fall and flower groups add an entry when drawn. The
# shared sown pictures go into the spring sheet.
CROP_GROUPS = {
    "spring": ["parsnip", "potato", "cauliflower", "green-bean", "kale", "garlic"],
    "summer": ["melon", "tomato", "radish", "hot-pepper", "corn", "red-cabbage", "wheat", "hops"],
    "fall": ["pumpkin", "eggplant", "sweet-potato", "beet", "cranberry", "artichoke", "ember-berry"],
    "flowers": ["tulip", "cornflower", "poppy", "zinnia", "sunflower", "dahlia"],
}
CROP_SHARED = {"spring": [("crop-sown", "objects/crop-0.png"),
                          ("crop-sown-wet", "objects/crop-0-wet.png")]}
CROP_CELL = (16, 32)
# The UI pieces (note 124, package U2): key and nine slice border [left, right, top, bottom]
# (None for a fixed picture), from art-source/ui/<key>.png, in sheet order.
UI = [
    ("ui-panel", [10, 10, 10, 10]), ("ui-inset", [3, 3, 3, 3]),
    ("ui-slot", None), ("ui-slot-selected", None), ("ui-slot-hover", None),
    ("ui-button", [3, 3, 3, 4]), ("ui-button-pressed", [3, 3, 3, 4]),
    ("ui-button-disabled", [3, 3, 3, 4]), ("ui-button-danger", [3, 3, 3, 4]),
    ("ui-button-danger-pressed", [3, 3, 3, 4]),
    ("ui-tab-on", [4, 4, 5, 5]), ("ui-tab-off", [4, 4, 4, 2]),
    ("ui-close", None), ("ui-close-pressed", None),
    ("ui-tooltip", [3, 3, 3, 3]), ("ui-nameplate", [4, 4, 4, 4]),
    ("ui-dialogue", [10, 10, 10, 10]), ("ui-portrait-well", [4, 4, 4, 4]),
    ("ui-initial", None), ("ui-clock", [8, 8, 8, 8]), ("ui-dial", None),
    ("ui-energy-frame", [6, 6, 6, 17]), ("ui-energy-fill", None), ("ui-energy-low", None),
    ("ui-heart-full", None), ("ui-heart-empty", None), ("ui-heart-grey", None),
    ("ui-box-ticked", None), ("ui-box-open", None),
    ("ui-dial-big", None), ("ui-coin", None),
    ("ui-season-spring", None), ("ui-season-summer", None),
    ("ui-season-fall", None), ("ui-season-winter", None),
    # Note 146 G3 (art-source/ui/ui-frame.py): the top edge's braid and the menu's tab icons.
    ("ui-crest", None),
] + [
    (f"ui-tabicon-{t}", None)
    for t in ("pack", "skills", "social", "map", "crafting", "animals", "special",
              "collections", "guide", "options", "exit")
] + [
    # Note 146 G8 (art-source/ui/ui-clock.py): the clock panel's weather and event icons.
    (f"ui-{i}", None)
    for i in ("weather-sun", "weather-rain", "weather-storm", "weather-snow",
              "weather-wind", "event-festival", "event-birthday")
]
# The small marks and key caps (note 167, package V2), from art-source/ui/mark-<name>.png,
# in sheet order. The name is the key as it is; key-wide is 32 by 16, the rest 16 by 16.
MARKS = ("clock day-full day-empty fed hungry petted unpetted mood-good mood-fine mood-low "
         "shield damage tick pin fish mine visit skill-farming skill-foraging skill-mining "
         "skill-fishing skill-combat withered sound screen controls game players "
         "key key-wide key-arrows key-enter key-esc key-space key-updown key-leftright "
         "letter letter-open resist move take-down").split()
# The lily pads (step 11.5), placed in clusters on open water by src/core/lilypads.ts.
LILIES = [(f"lily-spring-{n}", f"objects/lily-{n}.png") for n in "abcde"]
# The songbird and the butterflies (step 12.18), drawn on the shared palette.
AMBIENT = [
    (f"bird-spring-{f}", f"objects/bird-{f}.png") for f in ("sit", "peck", "up", "down")
] + [
    (f"butterfly-spring-{c}-{w}", f"objects/butterfly-{c}-{w}.png")
    for c in ("blue", "red", "cream")
    for w in ("open", "closed")
] + [
    # The chimney smoke puffs and one window's lit panes (step 12.15, cottage-details-seed.py).
    (f"smoke-spring-{n}", f"objects/smoke-{n}.png") for n in "abc"
] + [("cottage-lit-spring", "objects/cottage-lit.png")]
# Ground sheets: (ground, source sheet, recolour ground in the rules or None).
GROUNDS = [
    ("grass", "terrain/grass-spring.png", "grass"),
    ("path", "terrain/path-spring.png", None),
    ("earth", "terrain/earth-spring.png", None),
    ("tilled", "terrain/tilled-spring.png", None),
    ("wet", "terrain/tilled-spring.png", "wet"),
    ("water", "terrain/water-spring.png", None),
]
SHADE = ("grass-shade", "terrain/grass-shade-spring.png")
# The grounds the grass lip falls on, exported once more one step down (rules lip):
# (ground, source sheet, recolour ground in the rules or None).
LIPS = [
    ("earth", "terrain/earth-spring.png", None),
    ("path", "terrain/path-spring.png", None),
    ("tilled", "terrain/tilled-spring.png", None),
    ("wet", "terrain/tilled-spring.png", "wet"),
    ("water", "terrain/water-spring.png", None),
]


def pack(cells, cell):
    """Index cells (each at most cell size) into one sheet, 16 to a row, each picture
    bottom centre in its cell. Returns the sheet and each picture's offset in its cell."""
    cw, ch = cell
    cols = min(COLUMNS, len(cells))
    rows = -(-len(cells) // cols)
    sheet = np.zeros((rows * ch, cols * cw), np.uint8)
    offsets = []
    for k, c in enumerate(cells):
        h, w = c.shape
        if w > cw or h > ch:
            raise SystemExit(f"a {w} by {h} picture does not fit a {cw} by {ch} cell")
        ox, oy = (cw - w) // 2, ch - h
        x, y = (k % cols) * cw + ox, (k // cols) * ch + oy
        sheet[y:y + h, x:x + w] = c
        offsets.append((ox, oy))
    return sheet, offsets


def write(family, name, rgba, cell, names, anchors=None, sizes=None, extra=None):
    name = seasoned(name)
    names = [seasoned(n) for n in names]
    anchors = anchors and {seasoned(k): v for k, v in anchors.items()}
    sizes = sizes and {seasoned(k): v for k, v in sizes.items()}
    d = os.path.join(OUT, family)
    os.makedirs(d, exist_ok=True)
    png = os.path.join(d, name + ".png")
    Image.fromarray(rgba, "RGBA").save(png, optimize=False)
    meta = {"cell": list(cell), "names": names}
    if anchors:
        meta["anchors"] = anchors
    if sizes:
        meta["sizes"] = sizes
    if extra:
        meta.update(extra)
    with open(os.path.join(d, name + ".json"), "w") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
    print(f"wrote art/{family}/{name}.png ({len(names)} keys)")


def read_pic(p, shared=False):
    """A source picture; `path#x,y,w,h` crops a cell out of a sheet (no season sibling)."""
    path, _, crop = p.partition("#")
    arr = px.read_indexed(os.path.join(SRC, path) if shared or crop else source(path))
    if crop:
        x, y, w, h = (int(v) for v in crop.split(","))
        arr = arr[y:y + h, x:x + w]
    return arr


def objects(family, name, items, pal, shared=(), fixed=None):
    """One sheet of objects with a common cell (the largest picture), anchors moved
    into cell coordinates. A key in `shared` reads its source as is, never a season's
    sibling. A key in `fixed` (a set) is drawn on the summer palette in every season (one
    look all year: the young fruit trees keep their summer leaf greens)."""
    pics = [read_pic(p, k in shared) for k, p, _ in items]
    cell = (max(p.shape[1] for p in pics), max(p.shape[0] for p in pics))
    sheet, offsets = pack(pics, cell)
    anchors = {key: [ax + ox, ay + oy]
               for (key, _, (ax, ay)), (ox, oy) in zip(items, offsets)}
    rgba = px.to_rgba(sheet, pal)
    if fixed:
        summer = px.to_rgba(sheet, px.variant_palette("home-summer"))
        cols = min(COLUMNS, len(pics))
        for n, ((key, _, _), pic, (ox, oy)) in enumerate(zip(items, pics, offsets)):
            if key in fixed:
                h, w = pic.shape
                x, y = (n % cols) * cell[0] + ox, (n // cols) * cell[1] + oy
                rgba[y:y + h, x:x + w] = summer[y:y + h, x:x + w]
    write(family, name, rgba, cell, [k for k, _, _ in items], anchors)


def tree_parts(pal):
    """Each grown tree as a trunk and a crown picture (note 119 step 12.19), so a shake or
    a gust bends the crown over a still trunk. The crown is the full picture where the
    tree's mass map (`<tree>-mass.png`) is painted; the trunk is the full picture
    elsewhere, and under the crown the wood layer (`<tree>-wood.png`), so a bent crown
    shows its limbs, not a hole. Refuses to write if the two over each other are not the
    full picture."""
    items, pics = [], []
    for key, src, anchor in TREES:
        path = source(src)  # a season's own picture brings its own layers
        full = px.read_indexed(path)
        stem = os.path.splitext(path)[0]
        wood = px.read_indexed(stem + "-wood.png")
        mass = px.read_indexed(stem + "-mass.png")
        if not (full.shape == wood.shape == mass.shape):
            raise SystemExit(f"tree parts: {src} and its layers differ in size")
        crown_mask = (mass > 0) & (full > 0)
        crown = np.where(crown_mask, full, 0).astype(np.uint8)
        trunk = np.where(mass > 0, np.where(full > 0, wood, 0), full).astype(np.uint8)
        back = np.where(crown > 0, crown, trunk)
        if not np.array_equal(back, full):
            raise SystemExit(f"tree parts: {src} trunk and crown do not make the picture")
        for part, pic in (("trunk", trunk), ("crown", crown)):
            items.append((f"{key}-{part}", anchor))
            pics.append(pic)
    cell = (max(p.shape[1] for p in pics), max(p.shape[0] for p in pics))
    sheet, offsets = pack(pics, cell)
    anchors = {key: [ax + ox, ay + oy]
               for (key, (ax, ay)), (ox, oy) in zip(items, offsets)}
    write("trees", "trees-parts-spring", px.to_rgba(sheet, pal), cell,
          [k for k, _ in items], anchors)


def crops(pal):
    """The shipping bin (step 11.4), a sheet of its own."""
    pics = [px.read_indexed(source(p)) for _, p in CROPS]
    cell = (max(c.shape[1] for c in pics), max(c.shape[0] for c in pics))
    sheet, offsets = pack(pics, cell)
    anchors = {}
    for (key, _), c, (ox, oy) in zip(CROPS, pics, offsets):
        h, w = c.shape
        anchors[key] = [w // 2 + ox, h - 1 + oy]
    write("objects", "crops-spring", px.to_rgba(sheet, pal), cell,
          [k for k, _ in CROPS], anchors)


def ground(g, src, recolour, rules, pal):
    idx, cell, names = px.read_sheet(source(src))
    if recolour:
        idx = px.recolour_lut(rules["recolour"][recolour])[idx]
    cells = px.sheet_cells(idx, cell, names)
    sheet, _ = pack([cells[n] for n in names], cell)
    write("ground", f"ground-{g}-spring", px.to_rgba(sheet, pal), cell,
          [f"ground-{g}-spring-{n}" for n in names])


def lip(g, src, recolour, rules, pal):
    idx, cell, names = px.read_sheet(source(src))
    if recolour:
        idx = px.recolour_lut(rules["recolour"][recolour])[idx]
    idx = px.step_lut(rules["lip"]["step_down"])[idx]
    cells = px.sheet_cells(idx, cell, names)
    sheet, _ = pack([cells[n] for n in names], cell)
    write("ground", f"ground-{g}-lip-spring", px.to_rgba(sheet, pal), cell,
          [f"ground-{g}-lip-spring-{n}" for n in names])


def shade(g, src):
    idx, cell, names = px.read_sheet(source(src))
    cells = px.sheet_cells(idx, cell, names)
    sheet, _ = pack([cells[n] for n in names], cell)
    rgba = np.zeros((*sheet.shape, 4), np.uint8)
    rgba[sheet > 0] = (0, 0, 0, 255)
    write("ground", f"ground-{g}-spring", rgba, cell,
          [f"ground-{g}-spring-{n}" for n in names])


def zones(rules, pal):
    """The zone ramp's steps, base and one step down and up, as three one pixel rows."""
    z = rules["zones"]["types"]
    ramp = z["shade"]["ramp"]
    if z["sunlit"]["ramp"] != ramp:
        raise SystemExit("zones: shade and sunlit must shift the same ramp")
    steps = sorted(i for (r, _), i in px.INDEX_OF.items() if r == ramp)
    steps.sort(key=lambda i: px.STEP_OF[i])
    base = np.array([steps], np.uint8)
    rows = [base]
    for ty in ("shade", "sunlit"):
        rows.append(px.step_lut({ramp: {"shift": z[ty]["shift"]}})[base])
    rgb = [tuple(pal[i]) for i in steps]
    # `meadow` may share lawn's colours (note 120 package 1: lawn starts as a copy).
    skip = set(steps) | {i for (r, _), i in px.INDEX_OF.items() if r == "meadow"}
    others = {tuple(pal[i]) for i in range(1, len(pal)) if i not in skip}
    if len(set(rgb)) != len(rgb) or others & set(rgb):
        raise SystemExit(f"zones: the {ramp} ramp's colours must be unique in the palette")
    # The meadow's own tone (note 119 step 12.1): the same ramp moved by its own shift.
    msteps = sorted((i for (r, _), i in px.INDEX_OF.items() if r == "meadow"),
                    key=lambda i: px.STEP_OF[i])
    mbase = np.array([msteps], np.uint8)
    rows.append(px.step_lut({"meadow": {"shift": MEADOW["tone"]["shift"]}})[mbase])
    sheet = np.concatenate(rows, axis=0)
    names = [f"ground-zones-spring-{n}" for n in ("base", "shade", "sunlit", "meadow")]
    write("ground", "ground-zones-spring", px.to_rgba(sheet, pal), (len(steps), 1), names)


def decor(rules, pal):
    """The grass decor stamps, each at the top left of a cell as big as the largest."""
    files = list(rules["decor"]["grass"]["stamps"])
    pics = [px.read_indexed(source(os.path.join("stamps", f))) for f in files]
    cw, ch = max(p.shape[1] for p in pics), max(p.shape[0] for p in pics)
    sheet = np.zeros((ch, cw * len(pics)), np.uint8)
    names, sizes = [], {}
    for k, (f, p) in enumerate(zip(files, pics)):
        key = "ground-decor-spring-" + os.path.splitext(f)[0]
        sheet[:p.shape[0], k * cw:k * cw + p.shape[1]] = p
        names.append(key)
        sizes[key] = [p.shape[1], p.shape[0]]
    if len(pics) > COLUMNS:
        raise SystemExit("decor: more stamps than one sheet row")
    write("ground", "ground-decor-spring", px.to_rgba(sheet, pal), (cw, ch), names,
          sizes=sizes)


def meadow(rules, pal):
    """The meadows' own stamps (note 119 step 12.1): the tufts and the flowers the rules'
    decor does not have, each at the top left of a cell as big as the largest."""
    have = set(rules["decor"]["grass"]["stamps"])
    files = list(MEADOW["tufts"]) + [f for f in MEADOW["flowers"] if f not in have]
    pics = [px.read_indexed(source(os.path.join("stamps", f))) for f in files]
    cw, ch = max(p.shape[1] for p in pics), max(p.shape[0] for p in pics)
    sheet = np.zeros((ch, cw * len(pics)), np.uint8)
    names, sizes = [], {}
    for k, (f, p) in enumerate(zip(files, pics)):
        key = "ground-meadow-spring-" + os.path.splitext(f)[0]
        sheet[:p.shape[0], k * cw:k * cw + p.shape[1]] = p
        names.append(key)
        sizes[key] = [p.shape[1], p.shape[0]]
    if len(pics) > COLUMNS:
        raise SystemExit("meadow: more stamps than one sheet row")
    write("ground", "ground-meadow-spring", px.to_rgba(sheet, pal), (cw, ch), names,
          sizes=sizes)


# Fall leaf litter (note 120 package 12, stamps/litter-seed.py): fall only, so no other
# season's sheets gain keys.
LITTER = ["litter-a", "litter-b", "litter-c", "litter-d", "litter-e", "litter-f"]


def litter(pal):
    """The fall leaf litter stamps, each at the top left of a cell as big as the largest,
    as art/ground/ground-litter-fall (keys ground-litter-fall-<stamp>)."""
    pics = [px.read_indexed(source(os.path.join("stamps", f + ".png"))) for f in LITTER]
    cw, ch = max(p.shape[1] for p in pics), max(p.shape[0] for p in pics)
    sheet = np.zeros((ch, cw * len(pics)), np.uint8)
    names, sizes = [], {}
    for k, (f, p) in enumerate(zip(LITTER, pics)):
        key = "ground-litter-fall-" + f
        sheet[:p.shape[0], k * cw:k * cw + p.shape[1]] = p
        names.append(key)
        sizes[key] = [p.shape[1], p.shape[0]]
    write("ground", "ground-litter-fall", px.to_rgba(sheet, pal), (cw, ch), names,
          sizes=sizes)


# People on the ten bodies (issue #1056 packages 3 and 4, note 121): one sheet per body and
# layer, 4 walk frames by the rows down, right and up (left is the right row mirrored at
# load), 16 by 36 cells, from art-source/people/walk/<people>-<f|m>/<layer>.png.
PEOPLE_BODIES = [f"{p}-{s}" for p in ("human", "elf", "wizard", "halfling", "dwarf")
                 for s in ("m", "f")]
# The villager-only child bodies (ruling 19, package V2, art-source/people/child-seed.py).
PEOPLE_BODIES += ["halfling-child-m", "halfling-child-f"]
# eyes: the iris (package A1, art-source/people/eyes-split.py), on the hair ramp, recoloured
# by the game to the eye colour.
PEOPLE_LAYERS = ["hair-short-back", "body", "eyes", "boots", "trousers", "shirt",
                 "hair-short-front"]
PEOPLE_RAMP = {"body": "skin", "eyes": "hair", "boots": "wool", "trousers": "wool", "shirt": "cloth",
               "hair-short-front": "hair", "hair-short-back": "hair"}
# The hairstyles of note 121 beyond hair-short (package H1, art-source/people/hair-seed.py):
# exported as people-<body>-hair-<id>-back|front. The game loads only hair-short at boot
# (src/scenes/art-sheets.ts leaves the others out of its globs).
HAIR_STYLES = ["crop", "messy", "side-part", "quiff", "bowl", "curls-short", "curls-mop", "bob",
               "bob-fringe", "shoulder", "long", "long-wavy", "ponytail", "low-tail",
               "pigtails", "bun", "buns", "braid", "braids-two", "crown-braid", "undercut",
               "mohawk", "shaggy", "wild", "swept", "tufts", "bald", "bald-ring", "hooded"]
HAIR_LAYERS = [f"hair-{h}-{side}" for h in HAIR_STYLES for side in ("back", "front")]
PEOPLE_RAMP.update({k: "hair" for k in HAIR_LAYERS})
PEOPLE_RAMP.update({f"acc-{k}": "hair" for k in ["stubble", "moustache", "beard-short",
                                                  "beard-long", "beard-braided", "sideburns",
                                                  "sideburns-thin"]})
# The face items of note 121 (package A1, art-source/people/acc-seed.py and acc-derive.py):
# people-<body>-acc-<id>, fixed colours (no ramp), not loaded at boot. The game draws
# freckles, blush and scar under the hair front layer and the rest over it (FACE_ITEMS in
# src/scenes/art-body.ts).
FACE_ITEMS = ["freckles", "blush", "glasses-round", "glasses-square", "monocle", "earring",
              "flower", "scar", "eyepatch", "earring-stud", "freckles-few"]
# The facial hair of note 121 (package A2, art-source/people/beard-seed.py and beard-derive.py):
# the same acc-<id> sheets, but on the hair ramp (recoloured to the hair colour like a
# hairstyle: the name file carries "ramp" and "tones"). A slot apart from the face items.
FACIAL_HAIR = ["stubble", "moustache", "beard-short", "beard-long", "beard-braided", "sideburns",
               "sideburns-thin"]
ACC_LAYERS = [f"acc-{a}" for a in FACE_ITEMS + FACIAL_HAIR]
# The villagers' garments (note 121, art-source/people/outfit-seed.py): people-<body>-outfit-<name>
# for the bodies that wear them, on the cloth ramp, not loaded at boot.
OUTFITS = {"halfling-f": ["apron", "overalls", "overalls-cut"], "halfling-m": ["apron"], "dwarf-f": ["apron"],
           "dwarf-m": ["vest"], "elf-f": ["dress"]}
PEOPLE_DIRS = ["down", "right", "up"]
# Head offset against the human, in rows (note 121; negative is up). The one hat drawing
# (16 by 32 cells, fitted to the human head) is padded 4 rows on top, then moved by it.
HEAD_OFFSET = {"human": 0, "elf": -3, "wizard": 0, "halfling": 3, "dwarf": 3,
               "halfling-child": 8}


def people_hat(body):
    """The hat sheet for a body: each 16 by 32 cell padded to 16 by 36 and shifted."""
    idx = px.read_indexed(os.path.join(SRC, "people", "hat.png"))
    if idx.shape != (96, 64):
        raise SystemExit(f"people/hat.png is {idx.shape[1]} by {idx.shape[0]}, not 64 by 96")
    dy = 4 + HEAD_OFFSET[body.rsplit("-", 1)[0]]
    out = np.zeros((108, 64), np.uint8)
    for r in range(3):
        for f in range(4):
            cell = idx[r * 32:(r + 1) * 32, f * 16:(f + 1) * 16]
            h = min(32, 36 - dy)
            if cell[h:].any():
                raise SystemExit(f"hat cell {r},{f} is clipped for {body}")
            out[r * 36 + dy:r * 36 + dy + h, f * 16:(f + 1) * 16] = cell[:h]
    return out


def people():
    """art/people/<body>/people-<body>-<layer>.png on the base palette (people use the core
    ramps, which no variant overrides), once, not per season. A recolourable layer's name
    file carries its ramp's letter and the six tones of steps 0 to 5, so the loader finds
    the ramp's pixels by colour and maps each step to the look colour's tone."""
    global SEASON
    SEASON = "spring"  # no season in these names
    for body in PEOPLE_BODIES:
        outfits = [f"outfit-{o}" for o in OUTFITS.get(body, [])]
        for layer in PEOPLE_LAYERS + ["hat"] + HAIR_LAYERS + ACC_LAYERS + outfits:
            if layer == "hat":
                idx = people_hat(body)
            else:
                path = os.path.join(SRC, "people", "walk", body, f"{layer}.png")
                idx = px.read_indexed(path)
                if idx.shape != (108, 64):
                    raise SystemExit(f"{path} is {idx.shape[1]} by {idx.shape[0]}, not 64 by 108")
            names = [f"people-{body}-{layer}-{d}-{f}" for d in PEOPLE_DIRS for f in range(4)]
            extra = None
            ramp = "cloth" if layer in outfits else PEOPLE_RAMP.get(layer)
            if ramp:
                tones = ["#%02x%02x%02x" % px.PAL[px.INDEX_OF[(ramp, k)]] for k in range(6)]
                extra = {"ramp": px.LETTER[ramp], "tones": tones}
            write(f"people/{body}", f"people-{body}-{layer}", px.to_rgba(idx), (16, 36),
                  names, extra=extra)


def wear():
    """The hats and clothes of note 170 with a picture of their own, on the base palette, listed
    from the files that exist, so a new piece is only a new PNG:

    - art/people/people-hats: hat-<id>-<down|right|up>, and -left for a PNG with a fourth view.
      `fit` is hats.json: where the cell goes on a body, and how hair is trimmed.
    - art/people/<body>/people-<body>-wear-<id>: as the base shirt and trousers, loaded on demand.
    - art/items/items-clothes: the icons, icon-hat-<id> and icon-wear-<id>, all on the cloth ramp."""
    global SEASON
    SEASON = "spring"  # no season in these names

    def pngs(d):
        return sorted(f[:-4] for f in os.listdir(d) if f.endswith(".png")) if os.path.isdir(d) else []

    def ramp(name):
        return {"ramp": px.LETTER[name],
                "tones": ["#%02x%02x%02x" % px.PAL[px.INDEX_OF[(name, k)]] for k in range(6)]}

    hats = os.path.join(SRC, "people", "hats")
    with open(os.path.join(hats, "hats.json")) as f:
        fit = json.load(f)
    cw, ch = fit.pop("cell")
    views = fit.pop("views") + ["left"]
    cells, names = [], []
    for hat in pngs(hats):
        idx = px.read_indexed(os.path.join(hats, hat + ".png"))
        n = idx.shape[1] // cw
        if idx.shape != (ch, n * cw) or n not in (3, 4):
            raise SystemExit(f"hats/{hat}.png is {idx.shape[1]} by {idx.shape[0]}, not 3 or 4 cells of {cw} by {ch}")
        for v in range(n):
            cells.append(idx[:, v * cw:(v + 1) * cw])
            names.append(f"hat-{hat}-{views[v]}")
    write("people", "people-hats", px.to_rgba(pack(cells, (cw, ch))[0]), (cw, ch), names,
          extra={**ramp("cloth"), "fit": fit})

    with open(os.path.join(ROOT, "src", "content", "tailoring.json")) as f:
        shirts = {s["id"] for s in json.load(f)["shirts"]} | {"base-shirt"}
    for body in PEOPLE_BODIES:
        d = os.path.join(SRC, "people", "clothes", body)
        for piece in pngs(d):
            idx = px.read_indexed(os.path.join(d, piece + ".png"))
            if idx.shape != (108, 64):
                raise SystemExit(f"clothes/{body}/{piece}.png is {idx.shape[1]} by {idx.shape[0]}, not 64 by 108")
            layer = f"wear-{piece}"
            write(f"people/{body}", f"people-{body}-{layer}", px.to_rgba(idx), (16, 36),
                  [f"people-{body}-{layer}-{v}-{f}" for v in PEOPLE_DIRS for f in range(4)],
                  extra=ramp("cloth" if piece in shirts else "wool"))

    d = os.path.join(SRC, "icons-wear")
    keys = [k for k in pngs(d) if k.startswith(("icon-hat-", "icon-wear-"))]
    sheet, _ = pack([px.read_indexed(os.path.join(d, k + ".png")) for k in keys], (16, 16))
    write("items", "items-clothes", px.to_rgba(sheet), (16, 16), keys, extra=ramp("cloth"))


PET_KINDS = ["cat", "dog", "fox", "beaver"]
PET_ROWS = [("down", 4), ("right", 4), ("up", 4)]


def pets():
    """art/pets/<kind>/pet-<kind>.png (16 by 16 cells, base palette, once): keys
    pet-<kind>-<down|right|up>-<0..3> (left is right mirrored), pet-<kind>-sit-down,
    -sit-right, -sleep-0, -sleep-1. The main fur is the wool ramp, recoloured to the coat
    (steps 0 to 5 in the sheet's json); eyes, noses and the white parts are fixed."""
    global SEASON
    SEASON = "spring"
    for kind in PET_KINDS:
        idx = px.read_indexed(os.path.join(SRC, "pets", f"{kind}.png"))
        if idx.shape != (80, 64):
            raise SystemExit(f"pets/{kind}.png is {idx.shape[1]} by {idx.shape[0]}, not 64 by 80")
        names = [f"pet-{kind}-{d}-{f}" for d, _ in PET_ROWS for f in range(4)]
        names += [f"pet-{kind}-sit-down", f"pet-{kind}-sit-right", f"pet-{kind}-sleep-0",
                  f"pet-{kind}-empty"] + [f"pet-{kind}-sleep-1"] + [f"pet-{kind}-spare-{i}" for i in range(3)]
        tones = ["#%02x%02x%02x" % px.PAL[px.INDEX_OF[("wool", k)]] for k in range(6)]
        write(f"pets/{kind}", f"pet-{kind}", px.to_rgba(idx), (16, 16), names,
              extra={"ramp": px.LETTER["wool"], "tones": tones})


ANIMAL_SHEETS = {16: ["chicken", "chicken-young", "duck", "duck-young", "rabbit", "rabbit-young"],
                 32: ["cow", "cow-young", "goat", "goat-young", "sheep", "sheep-young", "sheep-shorn",
                      "pig", "pig-young"]}
ANIMAL_POSES = ([f"down-{i}" for i in range(4)] + [f"right-{i}" for i in range(4)]
                + [f"up-{i}" for i in range(4)]
                + ["graze-down-0", "graze-down-1", "graze-right-0", "graze-right-1",
                   "sleep-0", "sleep-1", "spare-0", "spare-1"])


def animals():
    """art/animals/<sheet>/animal-<sheet>.png (note 140 package A4a), once, base palette: 4 by 5
    cells, 16 by 16 for the coop animals and 32 by 32 for the barn animals. Keys
    animal-<sheet>-<pose>, poses in ANIMAL_POSES (left is right mirrored). The coat is the wool
    ramp, recoloured per coat in the game (src/content/animal-coats.json); the rest is fixed."""
    global SEASON
    SEASON = "spring"
    tones = ["#%02x%02x%02x" % px.PAL[px.INDEX_OF[("wool", k)]] for k in range(6)]
    for cell, sheets in ANIMAL_SHEETS.items():
        for sheet in sheets:
            idx = px.read_indexed(os.path.join(SRC, "animals", f"{sheet}.png"))
            if idx.shape != (cell * 5, cell * 4):
                raise SystemExit(f"animals/{sheet}.png is {idx.shape[1]} by {idx.shape[0]}, "
                                 f"not {cell * 4} by {cell * 5}")
            names = [f"animal-{sheet}-{p}" for p in ANIMAL_POSES]
            write(f"animals/{sheet}", f"animal-{sheet}", px.to_rgba(idx), (cell, cell), names,
                  extra={"ramp": px.LETTER["wool"], "tones": tones})


CREATURE_POSES = [f"{d}-{i}" for d in ("down", "up", "right") for i in range(4)]
CREATURE_LOOP = [f"loop-{i}" for i in range(4)]
CREATURE_WALKERS = ["pebbleback", "rock-crab", "mossbeetle", "frostnibbler", "icicle-hopper",
                    "nabbler", "cinder-pup", "old-digger", "burrmouse", "glimmer-nibbler"]
CREATURE_LOOPERS = ["dustmoth", "gloop", "cave-bat", "gloop-blue", "lanternmoth", "gloop-red",
                    "golden-gloop", "ember-lantern"]
# The sources whose names are not the game ids.
CREATURE_SOURCE = {"gloop-blue": "blue-gloop", "gloop-red": "ember-gloop"}


def creatures():
    """art/creatures/<kind>/creature-<kind>.png (note 141 C5), once, base palette: 4 columns,
    16 by 16 cells (old-digger 16 by 32). Keys creature-<kind>-<pose>: walkers down-0..3,
    up-0..3, right-0..3 (left is right mirrored), the rock crab also sleep-0; loopers loop-0..3,
    facing right. The generic blob stays in art/creatures/creatures.png."""
    global SEASON
    SEASON = "spring"
    for kind in CREATURE_WALKERS + CREATURE_LOOPERS:
        src = CREATURE_SOURCE.get(kind, kind)
        idx = px.read_indexed(os.path.join(SRC, "creatures", f"{src}.png"))
        cell = (16, 32) if kind == "old-digger" else (16, 16)
        poses = CREATURE_POSES if kind in CREATURE_WALKERS else CREATURE_LOOP
        if kind == "rock-crab":
            poses = poses + ["sleep-0"]
        rows = (len(poses) + 3) // 4
        if idx.shape != (cell[1] * rows, 64):
            raise SystemExit(f"creatures/{src}.png is {idx.shape[1]} by {idx.shape[0]}, "
                             f"not 64 by {cell[1] * rows}")
        write(f"creatures/{kind}", f"creature-{kind}", px.to_rgba(idx), cell,
              [f"creature-{kind}-{p}" for p in poses])


def crop_stages(crop):
    """art-source/crops/<crop>-g<k>.png for k = 1, 2, ... while they exist."""
    paths = []
    while os.path.exists(os.path.join(SRC, "crops", f"{crop}-g{len(paths) + 1}.png")):
        paths.append(f"crops/{crop}-g{len(paths) + 1}.png")
    if not paths:
        raise SystemExit(f"crop art: no art-source/crops/{crop}-g1.png")
    return paths


def crop_art():
    """The crop art sheets (note 123): stages-<group> per group and items-crops, once, on
    the `home` palette."""
    global SEASON
    SEASON = "spring"  # write() leaves the names alone
    pal = px.variant_palette("home")
    icons = []
    for group, crops in CROP_GROUPS.items():
        items = list(CROP_SHARED.get(group, []))
        for c in crops:
            items += [(f"crop-{c}-g{k}", p) for k, p in enumerate(crop_stages(c), 1)]
            items.append((f"crop-{c}-ripe", f"crops/{c}-ripe.png"))
            icons.append((f"icon-{c}", f"crops/icon-{c}.png"))
        pics = [px.read_indexed(os.path.join(SRC, p)) for _, p in items]
        sheet, offsets = pack(pics, CROP_CELL)
        anchors = {k: [p.shape[1] // 2 + ox, p.shape[0] - 1 + oy]
                   for (k, _), p, (ox, oy) in zip(items, pics, offsets)}
        write("crops", f"stages-{group}", px.to_rgba(sheet, pal), CROP_CELL,
              [k for k, _ in items], anchors)
    pics = [px.read_indexed(os.path.join(SRC, p)) for _, p in icons]
    sheet, _ = pack(pics, (16, 16))
    write("items", "items-crops", px.to_rgba(sheet, pal), (16, 16), [k for k, _ in icons])


def tool_icons():
    """art/items/items-tools (note 115, package I1), once, on the `home` palette: every
    art-source/icons-tools/icon-*.png, 16 by 16 cells, in key order."""
    global SEASON
    SEASON = "spring"
    pal = px.variant_palette("home")
    d = os.path.join(SRC, "icons-tools")
    keys = sorted(f[:-4] for f in os.listdir(d) if f.startswith("icon-") and f.endswith(".png"))
    pics = [px.read_indexed(os.path.join(d, k + ".png")) for k in keys]
    sheet, _ = pack(pics, (16, 16))
    write("items", "items-tools", px.to_rgba(sheet, pal), (16, 16), keys)


def materials_icons():
    """art/items/items-materials (note 115, package I5), once, on the `home` palette: every
    art-source/icons-materials/icon-*.png, 16 by 16 cells, in key order."""
    global SEASON
    SEASON = "spring"
    pal = px.variant_palette("home")
    d = os.path.join(SRC, "icons-materials")
    keys = sorted(f[:-4] for f in os.listdir(d) if f.startswith("icon-") and f.endswith(".png"))
    pics = [px.read_indexed(os.path.join(d, k + ".png")) for k in keys]
    sheet, _ = pack(pics, (16, 16))
    write("items", "items-materials", px.to_rgba(sheet, pal), (16, 16), keys)


def dishes_icons():
    """art/items/items-dishes (note 115, package I7), once, on the `home` palette: every
    art-source/icons-dishes/icon-*.png, 16 by 16 cells, in key order."""
    global SEASON
    SEASON = "spring"
    pal = px.variant_palette("home")
    d = os.path.join(SRC, "icons-dishes")
    keys = sorted(f[:-4] for f in os.listdir(d) if f.startswith("icon-") and f.endswith(".png"))
    pics = [px.read_indexed(os.path.join(d, k + ".png")) for k in keys]
    sheet, _ = pack(pics, (16, 16))
    write("items", "items-dishes", px.to_rgba(sheet, pal), (16, 16), keys)


def minerals_icons():
    """art/items/items-minerals (note 115, package I8), once, on the `home` palette: every
    art-source/icons-minerals/icon-*.png, 16 by 16 cells, in key order."""
    global SEASON
    SEASON = "spring"
    pal = px.variant_palette("home")
    d = os.path.join(SRC, "icons-minerals")
    keys = sorted(f[:-4] for f in os.listdir(d) if f.startswith("icon-") and f.endswith(".png"))
    pics = [px.read_indexed(os.path.join(d, k + ".png")) for k in keys]
    sheet, _ = pack(pics, (16, 16))
    write("items", "items-minerals", px.to_rgba(sheet, pal), (16, 16), keys)


def forage_goods_icons():
    """art/items/items-forage (note 115, package I9), once, on the `home` palette: every
    art-source/icons-forage-goods/icon-*.png, 16 by 16 cells, in key order."""
    global SEASON
    SEASON = "spring"
    pal = px.variant_palette("home")
    d = os.path.join(SRC, "icons-forage-goods")
    keys = sorted(f[:-4] for f in os.listdir(d) if f.startswith("icon-") and f.endswith(".png"))
    pics = [px.read_indexed(os.path.join(d, k + ".png")) for k in keys]
    sheet, _ = pack(pics, (16, 16))
    write("items", "items-forage", px.to_rgba(sheet, pal), (16, 16), keys)


def artisan_icons():
    """art/items/items-artisan (note 115, package I6), once, on the `home` palette: every
    art-source/icons-artisan/icon-*.png, 16 by 16 cells, in key order."""
    global SEASON
    SEASON = "spring"
    pal = px.variant_palette("home")
    d = os.path.join(SRC, "icons-artisan")
    keys = sorted(f[:-4] for f in os.listdir(d) if f.startswith("icon-") and f.endswith(".png"))
    pics = [px.read_indexed(os.path.join(d, k + ".png")) for k in keys]
    sheet, _ = pack(pics, (16, 16))
    write("items", "items-artisan", px.to_rgba(sheet, pal), (16, 16), keys)


def forage_icons():
    """art/nature/nature-forage (note 115, package I2), once, on the `home` palette: every
    art-source/icons-forage/forage-*.png, 16 by 16 cells, in key order. The picture lies on
    the ground and is the pack icon, so it is the same key and sheet as before."""
    global SEASON
    SEASON = "spring"
    pal = px.variant_palette("home")
    d = os.path.join(SRC, "icons-forage")
    keys = sorted(f[:-4] for f in os.listdir(d) if f.startswith("forage-") and f.endswith(".png"))
    pics = [px.read_indexed(os.path.join(d, k + ".png")) for k in keys]
    sheet, _ = pack(pics, (16, 16))
    write("nature", "nature-forage", px.to_rgba(sheet, pal), (16, 16), keys)


def fish_icons():
    """Fish pictures into art/items/items-fish.png (note 115, package I3), in place on the `home`
    palette: every art-source/icons-fish/icon-fish-*.png replaces its own 16 by 16 cell, found by
    key in items-fish.json; every other cell (roe, goods, shells, the fish of batch 2) stays."""
    pal = px.variant_palette("home")
    d = os.path.join(SRC, "icons-fish")
    png = os.path.join(OUT, "items", "items-fish.png")
    with open(os.path.join(OUT, "items", "items-fish.json")) as f:
        names = json.load(f)["names"]
    keys = sorted(f[:-4] for f in os.listdir(d) if f.startswith("icon-fish-") and f.endswith(".png"))
    missing = [k for k in keys if k not in names]
    if missing:
        raise SystemExit(f"fish icons: keys not in items-fish.json: {', '.join(missing)}")
    sheet = np.array(Image.open(png).convert("RGBA"))
    cols = sheet.shape[1] // 16
    for k in keys:
        pic = px.read_indexed(os.path.join(d, k + ".png"))
        i = names.index(k)
        x, y = (i % cols) * 16, (i // cols) * 16
        sheet[y:y + 16, x:x + 16] = px.to_rgba(pic, pal)
    Image.fromarray(sheet, "RGBA").save(png, optimize=False)
    print(f"wrote {len(keys)} fish icons into art/items/items-fish.png")


def fish_goods_icons():
    """Fish sheet goods and shellfish into art/items/items-fish.png (note 115, package I10), in
    place on the `home` palette: every art-source/icons-fish-goods/icon-*.png replaces its own
    16 by 16 cell, found by key in items-fish.json; every other cell stays."""
    pal = px.variant_palette("home")
    d = os.path.join(SRC, "icons-fish-goods")
    png = os.path.join(OUT, "items", "items-fish.png")
    with open(os.path.join(OUT, "items", "items-fish.json")) as f:
        names = json.load(f)["names"]
    keys = sorted(f[:-4] for f in os.listdir(d) if f.startswith("icon-") and f.endswith(".png"))
    missing = [k for k in keys if k not in names]
    if missing:
        raise SystemExit(f"fish goods icons: keys not in items-fish.json: {', '.join(missing)}")
    sheet = np.array(Image.open(png).convert("RGBA"))
    cols = sheet.shape[1] // 16
    for k in keys:
        pic = px.read_indexed(os.path.join(d, k + ".png"))
        i = names.index(k)
        x, y = (i % cols) * 16, (i // cols) * 16
        sheet[y:y + 16, x:x + 16] = px.to_rgba(pic, pal)
    Image.fromarray(sheet, "RGBA").save(png, optimize=False)
    print(f"wrote {len(keys)} fish goods icons into art/items/items-fish.png")


def roe_icons():
    """Roe and aged roe into art/items/items-fish.png (note 115, package I11), in place on the
    `home` palette: every art-source/icons-roe/icon-*.png replaces its own 16 by 16 cell, found
    by key in items-fish.json; every other cell stays."""
    pal = px.variant_palette("home")
    d = os.path.join(SRC, "icons-roe")
    png = os.path.join(OUT, "items", "items-fish.png")
    with open(os.path.join(OUT, "items", "items-fish.json")) as f:
        names = json.load(f)["names"]
    keys = sorted(f[:-4] for f in os.listdir(d) if f.startswith("icon-") and f.endswith(".png"))
    missing = [k for k in keys if k not in names]
    if missing:
        raise SystemExit(f"roe icons: keys not in items-fish.json: {', '.join(missing)}")
    sheet = np.array(Image.open(png).convert("RGBA"))
    cols = sheet.shape[1] // 16
    for k in keys:
        pic = px.read_indexed(os.path.join(d, k + ".png"))
        i = names.index(k)
        x, y = (i % cols) * 16, (i // cols) * 16
        sheet[y:y + 16, x:x + 16] = px.to_rgba(pic, pal)
    Image.fromarray(sheet, "RGBA").save(png, optimize=False)
    print(f"wrote {len(keys)} roe icons into art/items/items-fish.png")


def ui_art():
    """art/ui/ui.png (note 124, package U2), once, on the `home-ui` palette (the ungraded
    home ramps): every UI piece at the top left of a cell as big as the largest, its own
    size in `sizes` and its nine slice border in `slices` ([left, right, top, bottom]). The panel and dialogue edges
    carry a knotwork band with a period of 6 pixels: tile the edges, do not stretch them."""
    global SEASON
    SEASON = "spring"
    pal = px.variant_palette("home-ui")  # ungraded home (make_palette.py, HOME-UI)
    pics = [px.read_indexed(os.path.join(SRC, "ui", k + ".png")) for k, _ in UI]
    cw, ch = max(p.shape[1] for p in pics), max(p.shape[0] for p in pics)
    cols = min(COLUMNS, len(pics))
    sheet = np.zeros((-(-len(pics) // cols) * ch, cols * cw), np.uint8)
    sizes = {}
    for i, ((k, _), p) in enumerate(zip(UI, pics)):
        x, y = (i % cols) * cw, (i // cols) * ch
        sheet[y:y + p.shape[0], x:x + p.shape[1]] = p
        sizes[k] = [p.shape[1], p.shape[0]]
    write("ui", "ui", px.to_rgba(sheet, pal), (cw, ch), [k for k, _ in UI], sizes=sizes,
          extra={"slices": {k: v for k, v in UI if v}})


def marks_art():
    """art/ui/marks.png (note 167, package V2), once, on the `home-ui` palette: every mark at
    the top left of a 32 by 16 cell, its own size in `sizes`."""
    global SEASON
    SEASON = "spring"
    pics = [px.read_indexed(os.path.join(SRC, "ui", f"mark-{k}.png")) for k in MARKS]
    cw, ch, cols = 32, 16, 8
    sheet = np.zeros((-(-len(pics) // cols) * ch, cols * cw), np.uint8)
    for i, p in enumerate(pics):
        x, y = (i % cols) * cw, (i // cols) * ch
        sheet[y:y + p.shape[0], x:x + p.shape[1]] = p
    write("ui", "marks", px.to_rgba(sheet, px.variant_palette("home-ui")), (cw, ch), MARKS,
          sizes={k: [p.shape[1], p.shape[0]] for k, p in zip(MARKS, pics)})


# The seed packets (note 123 ruling 3, package C6): the shared packet, a band in the crop's
# colour and the crop's 7 by 7 produce mini, composited into the crop seeds' cells of
# art/items/items-seeds.png in place (that sheet is its own source, note 115). The band ramp is
# the mini's dominant ramp (outline step 0 not counted), unless named here.
PACKET_BAND = {"cauliflower": "sage", "parsnip": "amber", "potato": "amber", "garlic": "cloth"}
# IR10 packet (note 115): seen a little from above, the front face x 1 to 11, the shaded side
# face x 12 and 13. The band rows take steps 3 and 2 on the front, one step darker on the side.
# IR10b: the 7 by 7 mini is drawn 9 by 9 (nearest, inner rows and columns 2 and 4 doubled, so the
# outline stays one pixel) at x 2, y 5, under a one step higher band.
PACKET_PNG = "packet-ir10.png"
PACKET_BAND_ROWS = (3, 4)
PACKET_BAND_FRONT = (1, 12)
PACKET_BAND_SIDE = (12, 14)
PACKET_MINI_AT = (2, 5)
PACKET_MINI_DOUBLE = (2, 4)


def seed_packets():
    """Write icon-<id>-seed for every crop in crops.json into art/items/items-seeds.png,
    leaving every other cell's pixels as they are; a crop with no key is an error."""
    with open(os.path.join(ROOT, "src", "content", "crops.json")) as f:
        ids = [c["id"] for c in json.load(f)]
    png = os.path.join(OUT, "items", "items-seeds.png")
    with open(os.path.join(OUT, "items", "items-seeds.json")) as f:
        names = json.load(f)["names"]
    missing = [f"icon-{c}-seed" for c in ids if f"icon-{c}-seed" not in names]
    if missing:
        raise SystemExit(f"seed packets: keys not in items-seeds.json: {', '.join(missing)}")
    packet = px.read_indexed(os.path.join(SRC, "crops", PACKET_PNG))
    pal = px.variant_palette("home")
    sheet = np.array(Image.open(png).convert("RGBA"))
    cols = sheet.shape[1] // 16
    for c in ids:
        mini = px.read_indexed(os.path.join(SRC, "crops", f"mini-{c}.png"))
        ramp = PACKET_BAND.get(c)
        if ramp is None:
            count = {}
            for i in mini[mini > 0]:
                r = px.RAMP_OF[i]
                count[r] = count.get(r, 0) + 1
            ramp = max(count, key=count.get)
        cell = packet.copy()
        for row, step in zip(PACKET_BAND_ROWS, (3, 2)):
            cell[row, slice(*PACKET_BAND_FRONT)] = px.INDEX_OF[(ramp, step)]
            cell[row, slice(*PACKET_BAND_SIDE)] = px.INDEX_OF[(ramp, step - 1)]
        grow = sorted(list(range(mini.shape[0])) + list(PACKET_MINI_DOUBLE))
        mini = mini[np.ix_(grow, grow)]
        mx, my = PACKET_MINI_AT
        h, w = mini.shape
        window = cell[my:my + h, mx:mx + w]
        window[mini > 0] = mini[mini > 0]
        k = names.index(f"icon-{c}-seed")
        x, y = (k % cols) * 16, (k // cols) * 16
        sheet[y:y + 16, x:x + 16] = px.to_rgba(cell, pal)
    Image.fromarray(sheet, "RGBA").save(png, optimize=False)
    print(f"wrote {len(ids)} seed packets into art/items/items-seeds.png")


# The wild ground sheets (note 147 A2, art-source/terrain/wild/), exported on the season's
# `home-shore` palette, where sand, sea, grit, mud and dune grass have their colours:
#   ground-<name>-<season>-<piece>          sand, stonefloor, sea, seadeep, mud, dune (the last
#                                           over the grass pieces' edges, same piece names)
#   ground-surf-<0..3>-<season>-<piece>     the shoreline's four frames, over sand and sea
#   ground-<name>-lip-<season>-<piece>      sand, stonefloor and mud under the grass shade
#   ground-<family>-detail-<season>-<stamp> loose stamps, own size in the name file's `sizes`
#   ground-stonefloor-snow-winter-<a..c>    loose patches of lying snow, winter only
#   ground-shore-<season>-shallows, -surf-<0..3>
#                                           the shoreline as strips, 64 px along (periodic) by 40
#                                           across: rows 0 to 7 land, row 8 the first sea pixel,
#                                           for a painter with a smooth outline and distances
#   ground-rockpool-<season>-<a..c>         the rock pools, anchored bottom centre
#   ground-ice-winter-fill, ground-iceshore-winter-edge, ground-ice-detail-winter-<stamp>
#                                           the frozen lake, see lake_ice
WILD = ["sand", "stonefloor", "sea", "seadeep", "mud", "dune"] + [f"surf-{f}" for f in range(4)]
WILD_LIPS = {"sand": {"thatch": {"to": "t2"}}, "stonefloor": {"siding": {"to": "H2"}},
             "mud": {"soil": {"shift": -1}}}
WILD_DETAIL = {
    "sand": ["ripple-a", "ripple-b", "ripple-c", "pebbles-a", "pebbles-b", "pebbles-c",
             "shell-a", "shell-b", "crumbs-a", "crumbs-b", "weed-a", "weed-b", "weed-c",
             "dune-a", "dune-b", "dune-c"],
    "stonefloor": ["slab-a", "slab-b", "slab-c", "rubble-a", "rubble-b", "picks-a", "picks-b",
                   "ruts-across", "ruts-along"],
    "mud": ["puddle-a", "puddle-b", "prints"],
    "sea": ["swell-a", "swell-b", "swell-c"],
}


def wild_stamps(name, stamps, pics, pal):
    """Loose stamps, each at the top left of a cell as big as the largest."""
    cw, ch = max(p.shape[1] for p in pics), max(p.shape[0] for p in pics)
    sheet = np.zeros((ch, cw * len(pics)), np.uint8)
    names = [f"{name}-{n}" for n in stamps]
    for k, p in enumerate(pics):
        sheet[:p.shape[0], k * cw:k * cw + p.shape[1]] = p
    write("ground", name, px.to_rgba(sheet, pal), (cw, ch), names,
          sizes={n: [p.shape[1], p.shape[0]] for n, p in zip(names, pics)})


ICE_DETAIL = ["crack-a", "crack-b", "crack-c", "scratch-a", "scratch-b", "scratch-c", "drift-a",
              "drift-b", "drift-c", "drift-d", "sheen-a", "sheen-b"]


def lake_ice(pal):
    """The frozen lake (note 147 A6a), winter only: `ground-ice-winter-fill`, one 256 by 192 field that
    repeats both ways; `ground-iceshore-winter-edge`, a strip laid out as `ground-shore`'s; and the
    loose stamps `ground-ice-detail-winter-<stamp>`."""
    ground("ice", "terrain/wild/ice.png", None, None, pal)
    ground("iceshore", "terrain/wild/iceshore.png", None, None, pal)
    wild_stamps("ground-ice-detail-spring", ICE_DETAIL, [
        px.read_indexed(source(f"terrain/wild/ice-detail-{n}.png")) for n in ICE_DETAIL], pal)


def wild_grounds():
    """The wild ground sheets, stamps and rock pools (note 147 A2) for the season."""
    tail = "" if SEASON == "spring" else "-" + SEASON
    pal = px.variant_palette("home-shore" + tail)
    for g in WILD:
        ground(g, f"terrain/wild/{g}.png", None, None, pal)
    for g, down in WILD_LIPS.items():
        lip(g, f"terrain/wild/{g}.png", None, {"lip": {"step_down": down}}, pal)
    for family, stamps in WILD_DETAIL.items():
        pics = [px.read_indexed(source(f"terrain/wild/{family}-detail-{n}.png")) for n in stamps]
        wild_stamps(f"ground-{family}-detail-spring", stamps, pics, pal)
    if SEASON == "winter":  # the lying snow's loose patches: winter only
        stamps = ["a", "b", "c"]
        wild_stamps("ground-stonefloor-snow-spring", stamps, [
            px.read_indexed(source(f"terrain/wild/stonefloor-snow-{n}.png")) for n in stamps], pal)
    ground("shore", "terrain/wild/shore.png", None, None, pal)
    if SEASON == "winter":  # the lake ice of Frostday, on the land's palette
        lake_ice(px.variant_palette("home-winter"))
    rockpools = []
    for n in "abc":
        h, w = px.read_indexed(source(f"terrain/wild/rockpool-{n}.png")).shape
        rockpools.append((f"ground-rockpool-spring-{n}", f"terrain/wild/rockpool-{n}.png",
                          (w // 2, h - 1)))
    objects("ground", "ground-rockpool-spring", rockpools, pal)


def main():
    global SEASON
    for SEASON, variant in SEASONS:
        export(px.variant_palette(variant))
    people()
    wear()
    pets()
    animals()
    creatures()
    crop_art()
    tool_icons()
    materials_icons()
    dishes_icons()
    minerals_icons()
    artisan_icons()
    forage_icons()
    forage_goods_icons()
    fish_icons()
    fish_goods_icons()
    roe_icons()
    seed_packets()
    ui_art()
    marks_art()


def export(pal):
    rules = px.load_rules()
    objects("trees", "trees-spring", TREES, pal)
    tree_parts(pal)
    young = []
    for key, src in YOUNG:
        h, w = px.read_indexed(source(src)).shape
        young.append((key, src, (w // 2, h - 1)))
    objects("trees", "young-spring", young, pal)
    objects("trees", "fruit-trees-spring", FRUIT_TREES, pal, shared=FRUIT_SHARED,
            fixed={k for k, _, _ in FRUIT_YOUNG})
    # The fruits anchor at their picture's top left (the game places them by the tree's
    # fruit spots); the tea bush at its foot.
    objects("objects", "fruit-on-spring",
            [(f"fruit-on-{sp}-spring", f"plants/fruit-on-{sp}.png", (0, 0))
             for sp in FRUIT_SPECIES], pal)
    tea = []
    for n in TEA_STAGES:
        h, w = px.read_indexed(source(f"plants/tea-bush-{n}.png")).shape
        tea.append((f"tea-bush-{n}-spring", f"plants/tea-bush-{n}.png", (w // 2, h - 1)))
    objects("objects", "tea-bush-spring", tea, pal)
    objects("buildings", "buildings-spring", BUILDINGS, pal)
    objects("buildings", "buildings-lit-spring", BUILDINGS_LIT, pal)
    objects("buildings", "greenhouse-spring", GREENHOUSE, pal)
    objects("buildings", "farm-buildings-spring", FARM_BUILDINGS, pal)
    objects("buildings", "mill-wheel-spring", WHEEL, pal)
    clutter = []
    for key, src in CLUTTER:
        h, w = px.read_indexed(source(src)).shape
        clutter.append((key, src, (w // 2, h - 1)))
    objects("objects", "objects-spring", clutter, pal)
    tallgrass(pal)
    cliff = []
    for key, src in CLIFF:
        h, w = px.read_indexed(source(src)).shape
        cliff.append((key, src, (w // 2, h - 1)))
    objects("objects", "cliff-spring", cliff, pal)
    wildcliffs(pal)
    scenery(pal)
    boundary = []
    for key, src in BOUNDARY:
        h, w = px.read_indexed(source(src)).shape
        boundary.append((key, src, (w // 2, h - 1)))
    objects("objects", "boundary-spring", boundary, pal)
    crops(pal)
    lilies = []
    for key, src in LILIES:
        h, w = px.read_indexed(source(src)).shape
        # The leaf's middle: the picture less its one row of water shade.
        lilies.append((key, src, (w // 2, (h - 1) // 2)))
    objects("objects", "lilies-spring", lilies, pal)
    ambient = []
    for key, src in AMBIENT:
        h, w = px.read_indexed(source(src)).shape
        # The lit panes anchor at their top left pixel, the rest at the bottom centre.
        ambient.append((key, src, (0, 0) if key == "cottage-lit-spring" else (w // 2, h - 1)))
    objects("objects", "ambient-spring", ambient, pal)
    for g, src, rec in GROUNDS:
        ground(g, src, rec, rules, pal)
    shade(*SHADE)
    for g, src, rec in LIPS:
        lip(g, src, rec, rules, pal)
    zones(rules, pal)
    decor(rules, pal)
    meadow(rules, pal)
    if SEASON == "fall":
        litter(pal)
    wild_grounds()


if __name__ == "__main__":
    # `export_glimpse.py wear` writes only the hats and clothes.
    wear() if sys.argv[1:] == ["wear"] else main()
