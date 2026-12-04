# art

The game's picture sheets (note 115, `docs/design/115_sprite_sheet_pipeline.md`;
first used by note 119, `docs/design/119_first_glimpse.md`).

- One folder per family: `art/<family>/<family>-<kind>[-<season>].png`.
- Beside each PNG sits a name file with the same name, `.json`:
  `{ "cell": [16, 16], "names": ["icon-carp", ...] }`. The names are the full
  texture keys the game asks for, in cell order, 16 cells to a row, filled left
  to right. Pictures smaller than the cell sit bottom centre.
- Optional `"anchors": { "<key>": [x, y] }` in a name file: a picture's foot
  point (trunk base, wall foot centre) in its cell's pixels; checked to name a
  key and lie inside the cell; read in the game with `artAnchor(key)`
  (`src/scenes/art-sheets.ts`).
- The boot scene loads every sheet and registers each named cell under its key
  before the code painters run; a painter skips a key a sheet gave.
- `tests/artsheets.test.ts` checks every name file: no duplicate names, and the
  PNG size must match the cell count.
- Debug menu, Art: the count of keys by source and the keys from sheets.
  Debug, "Glimpse art off" skips the sheets so the placeholders show (reload
  to apply).

## Export (note 119 step 2)

`npm run art:export` (`scripts/art/export_glimpse.py`) writes the sheets below
from the indexed sources in `art-source/`, rendered on the `home` palette
variant, as RGBA. Do not edit these PNGs by hand: edit the source and rerun.
Seasonal keys carry the season, so a key is never in two sheets. All keys here
are new; no painter makes them.

| Sheet | Cell | Keys | Source |
| --- | --- | --- | --- |
| `trees/trees-spring` | 48 by 80 | `tree-oak-grown-spring`, `tree-birch-grown-spring`, `tree-pine-grown-spring`, `tree-yew-grown-spring` | `objects/oak.png`, `birch.png`, `pine.png`, `yew.png` |
| `trees/trees-parts-spring` | 48 by 80 | `tree-<kind>-grown-spring-trunk` and `-crown` for `kind` in `oak`, `birch`, `pine`, `yew` (8): each grown tree as two pictures in the trees' cell and anchor (note 119 step 12.19), the crown the full picture where the mass map is painted, the trunk the rest with the wood layer under the crown; over each other they are the full picture | `objects/<kind>.png` with `<kind>-wood.png` and `<kind>-mass.png` |
| `trees/young-spring` | 28 by 40 | `tree-<kind>-<look>-spring` for `kind` in `oak`, `birch`, `pine`, `yew` and `look` in `seed`, `sprout`, `sapling`, `bush` (16): the young stages 1 to 4 (note 119 step 12.9), each bottom centre, anchored there | `objects/young-<kind>-<look>.png` |
| `buildings/buildings-spring` | 118 by 70 | `building-cottage-spring` | `objects/cottage.png` |
| `ground/ground-<g>-spring` | 16 by 16 | `ground-<g>-spring-<piece>` for `g` in `grass` (56), `path` (46), `earth` (4), `tilled` (51), `wet` (51), `water` (48) | `terrain/<g>-spring.png` (wet: the tilled pieces) |
| `ground/ground-grass-shade-spring` | 16 by 16 | `ground-grass-shade-spring-<piece>` (56) | `terrain/grass-shade-spring.png` |
| `ground/ground-<g>-lip-spring` | 16 by 16 | `ground-<g>-lip-spring-<piece>` for `g` in `earth` (4), `path` (46) | `terrain/<g>-spring.png`, one step down (rules `lip.step_down`) |
| `ground/ground-meadow-spring` | 7 by 9 | `ground-meadow-spring-<stamp>` (11): the meadows' tufts and own flowers (note 119 step 12.1), each its own size in `sizes` | `stamps/tuft-*.png`, `flowers-*.png` (`terrain/meadow-stamps.json`) |
| `objects/ambient-spring` | 11 by 10 | `bird-spring-<sit, peck, up, down>` (4) and `butterfly-spring-<blue, red, cream>-<open, closed>` (6): the songbird and the butterflies (note 119 step 12.18), odd widths so a mirrored picture stays on its pixels, each bottom centre, anchored there; `smoke-spring-<a, b, c>` (3) and `cottage-lit-spring` (the lit panes of a cottage window, anchored at its top left pixel; step 12.15) | `objects/bird-<frame>.png`, `objects/butterfly-<colour>-<wings>.png`, `objects/smoke-<a..c>.png`, `objects/cottage-lit.png` |

**Trees and cottage.** Trees share one 48 by 80 cell, each picture bottom
centre, so every trunk base anchor (oak (24, 71), birch (18, 79), pine and yew
from the sources) lands on the cell's bottom centre pixel (24, 79): drawing
with origin (0.5, 1) puts the trunk base on the foot point. The cottage's
anchor is (59, 69), its bottom centre. Both are in the name files' `anchors`.

**Ground pieces.** `<piece>` is the piece name in the source sheet, kept in its
order. The first 15 are the dual grid pieces by corner mask (`pieces` in
`art-source/terrain/dualgrid-rules.json`; bits tl 8, tr 4, bl 2, br 1, a bit
set where that corner cell has the ground): 1 `corner-br`, 2 `corner-bl`,
3 `edge-bottom`, 4 `corner-tr`, 5 `edge-right`, 6 `join-trbl`, 7 `inner-tl`,
8 `corner-tl`, 9 `join-tlbr`, 10 `edge-left`, 11 `inner-tr`, 12 `edge-top`,
13 `inner-bl`, 14 `inner-br`, 15 `full` (mask m is cell m minus 1). Then the
diagonal cells `diag-<piece>` (rules `diagonal.pieces`), variants
`<piece>-v2` and on (rules `variants`), and for grass the `diag-*-strip` cells.
Earth (the base under every cell) has only `full` and three variants. A piece
sits on a cell corner, half a tile up and left of the cell (px `dualgrid`).

The draw time recolours are baked in: grass is turf recoloured to meadow, and
wet is tilled recoloured soil to wet (rules `recolour`); draw order is earth,
path, tilled, wet, water, grass. The grass shade sheet is a mask (opaque black
pixels): before grass is drawn, the ground under its pixels goes one step down
(rules `lip`). RGBA has no palette steps, so the export gives the grounds the
lip falls on pre-coloured a step down (`ground-earth-lip-spring`,
`ground-path-lip-spring`); the game draws them through the shade mask
(`src/scenes/art-terrain.ts`, note 119 step 6). The grass tone zones, wildflower decor and the pond's
free outline are per world pixel (px `dualgrid`), not pieces, so not in sheets.

## People (issue #1056 package 3)

`art/people/people-<layer>.png`, one sheet per layer of the note 15 body, written by
the same export once on the base palette (people use the core ramps, which no
variant changes), not per season. Cells 16 by 32, 4 walk frames (columns 0 to 3)
by the rows down, right and up; left is the right row mirrored at load. Keys
`people-<layer>-<down|right|up>-<frame>` (12 a sheet), for the layers
`hair-short-back` (empty for short hair), `body`, `boots`, `trousers`, `shirt`,
`hair-short-front` and `hat`, stacked in that order. Each recolourable layer is
drawn on one ramp, and its name file adds `"ramp"` (the letter) and `"tones"`
(the ramp's colours for steps 0 to 5), so the game can map each step to a look
colour's tone: body `s` (eye pixels fixed), hair `h`, shirt `c`, trousers and
boots `o` (wool). The hat keeps its own colours. No game code uses them yet
(package 4); the source is `art-source/people/<layer>.png`.

## Seeded sheets (note 115 step 2)

A one-time export script (since deleted, see git history) ran the game headless with
these folders' sheets blocked, read every 16 by 16 picture the code painters
made and wrote the sheets below with their name files (963 keys, checked pixel
for pixel against the painters before they were deleted). The sheets are now the
source: edit the PNGs. A key whose size differs from its sheet's cell has its
own sheet; nothing is padded. The painters for these keys are gone, so a new
item or placed thing needs a cell and a name in these sheets. The Debug
"Glimpse art off" toggle skips only the version 10 folders above, so these
still load.

| Sheet | Cell | Keys | Source |
| --- | --- | --- | --- |
| `trees/trees-spring` | 48 by 80 | `tree-oak-grown-spring`, `tree-birch-grown-spring`, `tree-pine-grown-spring`, `tree-yew-grown-spring` | `objects/oak.png`, `birch.png`, `pine.png`, `yew.png` |
| `trees/trees-parts-spring` | 48 by 80 | `tree-<kind>-grown-spring-trunk` and `-crown` for `kind` in `oak`, `birch`, `pine`, `yew` (8): each grown tree as two pictures in the trees' cell and anchor (note 119 step 12.19), the crown the full picture where the mass map is painted, the trunk the rest with the wood layer under the crown; over each other they are the full picture | `objects/<kind>.png` with `<kind>-wood.png` and `<kind>-mass.png` |
| `trees/young-spring` | 28 by 40 | `tree-<kind>-<look>-spring` for `kind` in `oak`, `birch`, `pine`, `yew` and `look` in `seed`, `sprout`, `sapling`, `bush` (16): the young stages 1 to 4 (note 119 step 12.9), each bottom centre, anchored there | `objects/young-<kind>-<look>.png` |
| `buildings/buildings-spring` | 118 by 70 | `building-cottage-spring` | `objects/cottage.png` |
| `ground/ground-<g>-spring` | 16 by 16 | `ground-<g>-spring-<piece>` for `g` in `grass` (56), `path` (46), `earth` (4), `tilled` (51), `wet` (51), `water` (48) | `terrain/<g>-spring.png` (wet: the tilled pieces) |
| `ground/ground-grass-shade-spring` | 16 by 16 | `ground-grass-shade-spring-<piece>` (56) | `terrain/grass-shade-spring.png` |
| `ground/ground-<g>-lip-spring` | 16 by 16 | `ground-<g>-lip-spring-<piece>` for `g` in `earth` (4), `path` (46) | `terrain/<g>-spring.png`, one step down (rules `lip.step_down`) |
| `ground/ground-meadow-spring` | 7 by 9 | `ground-meadow-spring-<stamp>` (11): the meadows' tufts and own flowers (note 119 step 12.1), each its own size in `sizes` | `stamps/tuft-*.png`, `flowers-*.png` (`terrain/meadow-stamps.json`) |
| `objects/ambient-spring` | 11 by 10 | `bird-spring-<sit, peck, up, down>` (4) and `butterfly-spring-<blue, red, cream>-<open, closed>` (6): the songbird and the butterflies (note 119 step 12.18), odd widths so a mirrored picture stays on its pixels, each bottom centre, anchored there; `smoke-spring-<a, b, c>` (3) and `cottage-lit-spring` (the lit panes of a cottage window, anchored at its top left pixel; step 12.15) | `objects/bird-<frame>.png`, `objects/butterfly-<colour>-<wings>.png`, `objects/smoke-<a..c>.png`, `objects/cottage-lit.png` |

**Trees and cottage.** Trees share one 48 by 80 cell, each picture bottom
centre, so every trunk base anchor (oak (24, 71), birch (18, 79), pine and yew
from the sources) lands on the cell's bottom centre pixel (24, 79): drawing
with origin (0.5, 1) puts the trunk base on the foot point. The cottage's
anchor is (59, 69), its bottom centre. Both are in the name files' `anchors`.

**Ground pieces.** `<piece>` is the piece name in the source sheet, kept in its
order. The first 15 are the dual grid pieces by corner mask (`pieces` in
`art-source/terrain/dualgrid-rules.json`; bits tl 8, tr 4, bl 2, br 1, a bit
set where that corner cell has the ground): 1 `corner-br`, 2 `corner-bl`,
3 `edge-bottom`, 4 `corner-tr`, 5 `edge-right`, 6 `join-trbl`, 7 `inner-tl`,
8 `corner-tl`, 9 `join-tlbr`, 10 `edge-left`, 11 `inner-tr`, 12 `edge-top`,
13 `inner-bl`, 14 `inner-br`, 15 `full` (mask m is cell m minus 1). Then the
diagonal cells `diag-<piece>` (rules `diagonal.pieces`), variants
`<piece>-v2` and on (rules `variants`), and for grass the `diag-*-strip` cells.
Earth (the base under every cell) has only `full` and three variants. A piece
sits on a cell corner, half a tile up and left of the cell (px `dualgrid`).

The draw time recolours are baked in: grass is turf recoloured to meadow, and
wet is tilled recoloured soil to wet (rules `recolour`); draw order is earth,
path, tilled, wet, water, grass. The grass shade sheet is a mask (opaque black
pixels): before grass is drawn, the ground under its pixels goes one step down
(rules `lip`). RGBA has no palette steps, so the export gives the grounds the
lip falls on pre-coloured a step down (`ground-earth-lip-spring`,
`ground-path-lip-spring`); the game draws them through the shade mask
(`src/scenes/art-terrain.ts`, note 119 step 6). The grass tone zones, wildflower decor and the pond's
free outline are per world pixel (px `dualgrid`), not pieces, so not in sheets.

## Seeded sheets (note 115 step 2)

`npm run art:seed` (`scripts/art/export-sheets.mjs`) ran the game headless with
these folders' sheets blocked, read every 16 by 16 picture the code painters
made and wrote the sheets below with their name files (963 keys). It is one
time: it refuses to overwrite a sheet that exists unless given `--force`, and
the sheets are now the source (edit the PNGs). `npm run art:seed -- --verify`
loads the game with and without the sheets and compares every seeded key's
pixels and size (`963 keys, 0 differ`). A key whose size differs from its
sheet's cell has its own sheet; nothing is padded. The painters are still in
the code as the fallback until a later package deletes them. The Debug "Glimpse
art off" toggle skips only the version 10 folders above, so these still load.

| Sheet | Cell | Keys | Key families |
| --- | --- | --- | --- |
| `items/items-seeds` | 16 by 16 | 39 | seed packets, saplings, pine cone |
| `items/items-tools` | 16 by 16 | 51 | tool tiers, tappers, rods, baits, lures, slings |
| `items/items-fish` | 16 by 16 | 194 | fish, roe, shells, jellies |
| `items/items-forage` | 16 by 16 | 7 | `icon-good-*` forage goods |
| `items/items-minerals` | 16 by 16 | 69 | ores, bars, gems, geodes |
| `items/items-artifacts` | 16 by 16 | 42 | `icon-<artifact>` |
| `items/items-dishes` | 16 by 16 | 30 | cooked dishes, elixirs |
| `items/items-artisan` | 16 by 16 | 43 | `icon-artisan-*` goods |
| `items/items-wear` | 16 by 16 | 112 | rings, forged combos, boots |
| `items/items-materials` | 16 by 16 | 24 | wood, fibre, fertilizers, hay, wax |
| `items/items-misc` | 16 by 16 | 23 | the rest |
| `crops/crops-stages` | 16 by 16 | 108 | `crop-<id>-<stage>` |
| `placed/placed-machines` | 16 by 16 | 25 | `machine-*`, `tapper-*`, `sprinkler-*`, `shellfish-*`, `garden-pot-*` |
| `placed/placed-furniture` | 16 by 16 | 68 | `furniture-*` |
| `placed/placed-decor` | 16 by 16 | 37 | `farmdecor-*`, `decor-*`, `light-*`, `chest-*`, `fert-*`, `artifact-spot`, `mine-ladder` |
| `placed/placed-ponds` | 80 by 80 | 2 | `fish-pond`, `fish-pond-pit` |
| `nature/nature-forage` | 16 by 16 | 39 | `forage-*` |
| `nature/nature-rocks` | 16 by 16 | 11 | rock and stone looks |
| `nature/nature-plants` | 16 by 16 | 23 | `fruit-tree-*`, `weed`, `grass`, `twig`, `stump-*`, `log-*` that no version 10 sheet gives |
| `creatures/creatures` | 16 by 16 | 16 | `creature-*` |

Left on the painters: people, animals, the UI frame, soil, the placeholder tile
strip, text labels, ground shadow strips, small ambient bits and the map
canvases.
