# 116 Ground tiles: grass, field earth, path, tilled soil

Status: **settled** (2026-11-29, owner answers in session). Steps 1 to 3 and the masks,
pieces and preview of step 4 are built (see "Built so far"); the shape pass is next. This note
designs the first autotile sheets, the third art kind after objects and buildings (ADR
0018). It builds on note 115 (dual grid, 16 plus 10 diagonal pieces per ground type per
season, edge variants, a fixed draw order, the detail layer) and on note 99's style
rules, the construction rules 4, 5, 6, 10 and 13 most of all. It changes no rule, number or
map layout; the twelve map tile ids stay (ADR 0014).

## Owner answers (2026-11-29)

1. **Scope: four ground types, spring only.** Grass, field earth, path, and tilled soil
   (dry and wet). Summer, fall and winter follow once the spring look is approved. Water
   and its bank (lumps, stone shelf, foam line, v5 rule 5) get their own round. Not
   Stardew, which (from memory, not checked) has one outdoor tilesheet per season from the
   start; we draw one season first so the look settles before four times the drawing.
2. **Open grass: variants plus tone zones.** Three or four `full` variants picked by a
   stable random per spot (note 115), and over them large shade and sunlit zones laid by a
   stable noise map, drawn with the same piece shapes as a one step recolour with dithered
   edges (v7 rule 3). Not Stardew, whose mapmaker (from memory, not checked) places grass
   variants by hand with no generated zones.
3. **Field earth and path: one gold dirt ramp.** Both are the saturated gold dirt of rules
   4 and 10. Field earth is nearly flat with a fine grain of two or three near tones
   (neighbouring pixels differ by about 0.02 in value) and a few separate pebbles. The path
   is one step lighter and worn, with pebble groups. This replaces note 67's pale yellow
   field; note 67's rule (the hoe works on the soil layer only) is unchanged. The farm
   ground reads as gold, as in the owner's screenshots.
4. **Tilled soil joins into beds.** Neighbouring tilled tiles merge into one dark bed, with
   rule 13's soft two step edge only on the outside, using the same 16 plus 10 pieces as
   every ground type. Wet soil is the same pieces recoloured darker through the palette
   (note 115 decision 6), not drawn twice. Stardew joins tilled soil too (seen in the
   owner's screenshots, v5 rule 6).

## Defaults (not asked)

- **Ground for each map id.** Grass (1), flowers (2) and tree (6) cells are grass ground;
  the flowers and the tree stay the painter's own props on top. Path (3) is path; earth (5)
  is field earth. Every outdoor cell gets a field earth `full` piece first, so no gap ever
  shows under the dual grid's edge pieces. Water (4) is the pond (see "Water", below).
- **Draw order, bottom to top:** field earth, path, tilled soil dry, tilled soil wet, grass,
  grass tone zones. Grass is on top so its blade fringe hangs 1 to 3 px over whatever dirt
  is beside it (rule 5). Tilled soil sits on field earth only (the soil layer, note 67).
- **The lip under the fringe** (rule 5: the dirt along grass is one tone darker for 1 to
  2 px) is not drawn into the grass pieces, because the dirt under them varies (earth,
  path, tilled). Each grass piece has a shade mask cell of the same name
  (`terrain-grass-shade-spring`); the painter draws the dirt below one step down its own
  ramp through that mask, then the grass. The same "one step down" recolour per ground
  type gives rule 6's cast shadows (two steps in the middle, one at a dithered rim) when
  tree and building shadows are drawn later.
- **Tone zones.** A smooth value noise per map, its features about 6 to 10 tiles across,
  seeded by map id. Corners below a low threshold are shade (about a quarter of the grass),
  above a high one are sunlit (about a tenth, rule 4's light tenth). A zone is drawn only
  on grass, picked per pixel with a dithered edge (shape pass, below), as a recolour of
  the grass beneath one step down or up its ramp. If the grass ramp lacks a step at either
  end, a step is appended to the palette (append-only, ADR 0018).
- **Tilled soil is drawn live.** The soil layer changes as the player hoes and waters, so
  it is not part of the map canvas painted once. A soil layer keeps one dual grid render;
  hoeing, watering, the night's drying and a crop's removal redraw only the four pieces
  around the changed tile. Dry and wet are two joined layers: every tilled tile is in the
  dry bed, watered tiles also in the wet bed, so a watered patch inside a dry bed gets its
  own soft edge. This replaces the `soil-dry` and `soil-wet` sprites in `art.ts`.
- **Diagonals for tilled soil.** The painter rule of note 115 applies (a run of 3 or more
  along the 45 degree line). Players hoe in rows and squares, so diagonals will be rare.
- **Diagonals between layered types** (found building `px dualgrid`, 2026-11-29). With
  types drawn over each other, the type on top sees a spot from the other side: where one
  type has an outer corner, the type over it has an inner corner or a join. The rule is
  applied so both agree at a spot: a join crossed by another type's diagonal run draws two
  diagonal outer corners, and the corner guard (no diagonal on a straight edge of 2 or
  more) covers inner corners too. Without this a 1 wide 45 degree path came out chopped.
  The rule lives in one table, `art-source/terrain/dualgrid-rules.json`, which the game's
  painter will read as well.
- **Palette** (appended 2026-11-29, indices 94 to 108): `turf` (U, eight steps, the grass;
  the swatch uses U2 to U5 so zones and shadows have a step either side), `earth` (Y, two
  near tones for the field earth grain), `wet` (V, the soil hue darker, step for step, the
  wet recolour), and `track` (J, three tones between dirt 2 and 3, the path, swatch round 2,
  indices 109 to 111). The older `grass` ramp stays for the objects that use it. The grass
  pieces are drawn recoloured to `meadow` (I, indices 159 to 166, grass ramp 2026-11-30).

## How the pieces are made (ADR 0018 passes)

1. **Swatch first.** For each ground type a seamless 64 by 64 swatch: wraps at every 16 px
   so any 16 by 16 window tiles with any other. The `full` variants are cut from it. Form
   first: the swatch is judged at 4x as a field before any edge is drawn.
2. **Edge masks.** One mask per piece name (15 plus 10 diagonals, plus edge variants): the
   ground's shape in the piece, full width (look A). Grass masks carry the fringe of blade
   tips; tilled soil masks carry the two step edge; path masks a slightly ragged worn edge;
   field earth needs only `full` (it is the base).
3. **Compose.** Piece = swatch clipped by mask, plus edge stamps (blade tips, pebbles at a
   path edge, crumbs at a bed edge), with edge variants from stamp choice.
4. **Preview.** A script assembles a test field from the pieces with the same dual grid
   logic the game will use (straight runs, a plaza, a 45 degree path, a lone cell, a hole, a
   tilled bed with a watered patch, open grass with zones), written as
   `art-source/terrain/preview-4x.png`. A compare against a reference panel goes only to the
   git ignored screenshots folder (ADR 0002).
5. **Shape pass** by a separate sub-agent on the fringes and bed edges; the owner's hand pass
   on grass blades is optional.

Terrain has no outline (note 99), so `px lint` skips the outline check for these sheets. The
sources live in `art-source/terrain/` (`grass-spring.png`, `grass-spring-mask.png` and so on,
cells laid out and named as note 115: 16 to a row, descriptive names); the game sheets
`art/terrain/terrain-<ground>-spring.png` are exported once the loader exists (note 115
build order step 3).

## px work this needs

- `wrap`: checks a swatch tiles seamlessly on 16 (and shows it 3 by 3).
- `compose`: swatch, mask and stamp list to a piece sheet.
- `dualgrid`: a small text map of ground letters to a preview image, sharing its corner
  rule and the diagonal rule with the game's painter code (one table, tested both sides).

## Built so far (step 4, 2026-11-29)

Owner, 2026-11-29, after the hand pass: good for now, not fully happy; revisit after style
target v8, when the pieces sit in the full scene.

Masks, pieces and preview, by a sub-agent; sources and commands in `art-source/README.md`
(Terrain). Defaults chosen in the build, not asked:

- **Diagonal geometry.** Diagonal cells cut at 45 degrees through pixel centres (an outer
  corner is a right triangle with 8 px legs), each inner corner the exact complement of
  the outer corner of the same name and each join the complement of its across pair, so a
  45 degree path is a clean staircase about 0.7 tiles wide (the same area as the stepped
  cells).
- **Fringe.** Blade tips grow from edge pixels whose hash is a local maximum (about one
  edge pixel in three), 1 to 3 px, upright where they can, one longer on a 45 degree edge
  so they clear the step. Some tip ends take a lit stamp.
- **Lip.** The shade mask is the dirt within 2 px of the grass and beside each tip. One
  step down is a per ramp table (`lip.step_down` in the rules): dirt, soil, wet and turf
  move one step; field earth (no darker step of its own) drops to dirt 1 and path to dirt 2.
  No palette step appended.
- **Tilled edge.** The outer ring of the bed two steps up the soil ramp, the next ring one
  (mask pixels `U6` and `U5`, a compose step shift), so the bed lightens into the dirt.
- **Tone zones.** Value noise of two octaves (8 tiles weight 1, 4 tiles weight 0.35) at
  cell centres, seeded by the map file name; the shade and sunlit cells are the grass
  cells under the 25th and over the 90th percentile of the map's own grass, so the shares
  are exact. Edges dithered over 4 px (a quarter, a half, three quarters). Turf one step
  down or up; the swatch's U2 to U5 leaves room both ways, so no palette step appended.
- **Variants.** Two extra versions of each straight edge (another fringe or wear seed and
  other stamps); grass `full` to `full-v4`, path and earth to `full-v3`.

Shape pass (step 4, 2026-11-29, a separate sub-agent; supersedes the matching points
above):

- **Tone zones per pixel.** The cell zones read as blocks on the tile grid. Zones are now
  picked per pixel from the same noise plus two small octaves (1 and 0.5 tiles) that
  notch the edges, against the shares' quantiles over the grass pixels, with a 4 by 4
  ordered dither over 6 percent of the range around each cut. The zone mask sheet is
  gone. The sunlit step (U plus one) was judged fine at this share.
- **Open grass.** The swatch keeps blade groups off its 16 px window edges, so aligned
  `full` windows showed a lattice of quiet rows. Grass `full` goes to `full-v8` (path and
  earth to `full-v4`), every `full` variant's window moved off the grid by a hashed 0 to
  15 px (read wrapping), and with 4 or more variants spots side by side pick from
  alternate halves (rules `variants.checker_from`), so neighbours never match.
- **Wider diagonals.** Diagonal cells now come from `px diagonal_shape` with an offset per
  ground (rules `diagonal.offset`): grass gives up 3 pixel diagonals, path and tilled soil
  take them, so a 45 degree path is about 15.6 px across (22 along a row) instead of
  11.3. Inner corners and joins stay the exact complement of the other side, now with
  the opposite offset. The corner cuts are 8 and 7 px legs (corner-tr `d <= -9`,
  corner-br `s >= 24`): the first cut left a 0 or 2 px step at every piece seam, now
  every 45 degree edge steps 1 px a row (selftest renders both diagonals and both blob
  sides at offsets 0, 3 and -3).
- **Lip.** Field earth's bulk is dirt 2, which stepped to dirt 1 (18 value down, redder):
  a hard line. `step_down` takes a per token `map`; field earth (D2 and its Y grain) now
  goes to S4 and path (track) to Y0, both about one soft tone down. No palette step.
- **Diagonal fringe.** Staircase pixels grow tips more often (over 0.25 and beating their
  two staircase neighbours), 3 or 4 px so they clear the step, the part past the notch
  one step lighter (mask `U5`). Every diagonal cell has a `-v2`.
- **Bed crumbs.** Tilled straight edges to `-v5`, crumbs on about one ring pixel in 12.

No mask had been edited by hand yet, so the shape pass changed `legacy/mask-seed.py` and
reseeded the masks and stamp lists; from here on they are edited by hand again.

Hand pass (step 4, 2026-11-29, a sub-agent; masks and swatches edited as sources, the
seed script not rerun):

- **Diagonal fringe.** The side of the top left to bottom right diagonal that faces up
  and right had few tips that showed, and every 45 degree edge read as a saw blade. Every
  grass diagonal cell and its `-v2` was redrawn: tips in loose groups of one to three, two
  or three staircase steps apart, gaps of two or three steps, 2 to 5 px long (now and
  then a stub), some leaning; the part past the notch one step lighter, about half the
  ends with a lit tip stamp. Both sides of both diagonals have the same density.
- **Path and field earth.** Same ramps as before, but field earth is flatter (no stones
  but three small ones, its grain leans to the darker earth tone) and the path lighter
  and worn: soft dithered patches one step up its track ramp, short J0 scuffs and 16
  clear pebbles kept off the 16 px window lines. No palette step appended.
- **Diagonal strip of grass.** A one tile diagonal strip of grass between two 45 degree
  paths was 7 px across. New rule `diagonal.strip`: a diagonal outer corner or own-run
  join whose grass cells are all strip cells (no grass cell beside them, one diagonally)
  draws a `-strip` cell cut at offset -1 (14 px along a row, about 10 across); the path
  beside it gives up 2 px on that side, a single diagonal path keeps its width. Six
  strip cells in the grass mask, a case each way in the preview, a px selftest case.
- **Seams of open grass.** Blade groups cut by the off-grid `full` windows, with two
  thirds or less inside the piece, are faded into the ground in the `full` masks (18
  stubs); groups mostly inside stay.

## Water (style target v8, 2026-11-29)

The water round of the version 8 plan (note 99), by a sub-agent: spring pond pieces built
like the grounds, still water only (animation is decided later). Sources and commands in
`art-source/README.md` (Terrain). Defaults chosen in the build, not asked:

- **Swatch.** `water-spring-swatch.png`: X3 surface, X4 sheen lenses (two to four stacked
  short dashes) and short shallow diagonal ripples (an X5 tail, an X6 head), all kept off
  the 16 px window lines. Smooth X3 and X4 zones were tried first and failed the any
  window seam test (a flat surface has almost no interior contrast, so any mismatched
  edge is a seam); larger depth zones are a follow-up.
- **One layer.** The bank, the X0 ink line, the dotted X7 foam and the stone shelf are
  painted into the water mask, not a separate layer: the bank sits inside the water
  cells' own half, so the grass drawn on top hangs its fringe and lip over it (rule 5),
  and one corner rule serves the whole edge. A separate bank layer would need its own
  corner logic and would sit over the grass fringe. Mask pixels on the water, stone, dirt
  and earth ramps are drawn as themselves (`px compose --literal`); `U4` is open water
  from the swatch as in every mask.
- **Bands.** From the land in: a bank of rounded earth lumps about 2 to 4 px (dirt 1 to 3
  and earth 1, lit top left, a darker face over the ink), the X0 ink, then about 3 px of
  shelf (X5 over Voronoi stones, X4 crevices on their lower sides, an X6 glint top left),
  its first row dotted with X7 foam in 2 by 2 blocks. All of it fits in the 8 px half of
  the water cell, since a `full` piece has no edge. Every band is a level of one distance
  field (distance to land, capped by 8 minus the distance to the water at least 8 px from
  land, which rounds the outer corners), and the lumps and stones are cells of point sets
  periodic on 16 px, so every seam joins. A one tile inlet is bank and shelf with a sliver
  of open water.
- **Draw order:** field earth, path, tilled soil, wet, water, grass. Water covers the
  ragged edges of the dirt grounds and lies under the grass fringe; diagonal offset +3
  like path and tilled soil. Map letter `~` is water.
- **Pieces.** The 15 shapes plus `full`, the 10 diagonals, two extra versions of each
  straight edge (a bank lump stamp, a reed base), a `-v2` of each diagonal, `full` to
  `full-v6` (one with a lily pad and bud, two with an extra ripple). The masks were seeded
  by `terrain/legacy/water-seed.py`; a hand pass on the shelf rim followed, so the PNGs are
  the source from here.
- **How it reads.** At 4x the pond reads as water in a grass field: a thin lumpy earth
  bank under the grass tips, a dark ink edge, a pale shelf and foam ring, a calm blue
  surface. Its outline still follows the cell steps where the 45 degree rule does not
  apply; corners round by 1 to 3 px. No palette step appended.

### Pond fix: water as a field ground (2026-11-29)

Owner on version 8: the pond outline (a bit ragged) and the reflection look of version 7
were better. So water is now a **field ground** (rules `field.water`, px `field_mask` and
`field_paint`): drawn per pixel from the cell map instead of by pieces, after every piece
ground. The water pieces stay in the sheet as the fallback for a painter without the field
rule.

- **Outline.** The water cells first take the grounds of the `under` letter (grass), then
  the outline is the water cells as one pixel per map pixel, a box blur of radius 9 (a
  straight edge stays on the cell line, corners round to a tile or so), plus smooth world
  noise (octaves 1.5, 0.6 and 0.25 tiles, amplitude 0.42, seeded by the map id and the
  ground), cut at 0.5. The edge wanders about 4 to 6 px off the cell line, with small
  notches from the finest octave, and never repeats.
- **Bands,** by steps in and out from the outline: a bank of rounded earth lumps 3 to 5 px
  wide outside it (Voronoi cells, dirt 1 to 4 lit top left, dirt 1 face over the water, a
  grass two steps down contact line beyond, on `meadow` since the grass ramp), none on path cells so a path meets the water;
  inside, the ink rim (X0 on top and left edges, X1 elsewhere, X1 one more row under a top
  edge), then the shallows (below; they replaced a shelf of lit blue pebbles with a dotted
  X7 foam line). Band widths breathe by noise.
- **Shallows** (shallows fix, 2026-11-30): the owner liked version 7's water near the
  shore ("I can see the bottom"); version 8's shelf read as blue cobbles. Now a band 5 to 9
  px wide in from the ink shows the bottom through clear water, as version 7 did: muted
  grey cyan stones on a new `shoal` ramp (O3 near the rim, O2 further out, O1 dark and O3
  pale stones, an O4 lit pixel top left), each stone a Voronoi cell (3 px spacing) shown
  whole or not by its hash against a cover that falls with depth (to 0.9 at the rim), so
  the bottom thins out in clumps into the open water, with water pixels between stones and
  no outlines. A broken X6 line marks the drop off at the band's outer edge, and the light
  glint lines run over the shallows (the surface on top of the bottom).
- **Surface:** X3 with dotted diagonal lines, version 7's look: pixels on x + 2y mod 9,
  X4 where a glint noise is high, X2 on an offset line where it is low, a few X5. A deep
  zone (X2 past a depth) is supported but left out: on this pond it read as a dark block.
- **Decor:** lily pads (three stamps, mirrored too) scattered at most one per 30 px square
  by hash, only in water at least 9 px deep, each with an X2 shadow down and right.
- **Reeds** are a standing prop (`objects/reeds.png`, 14 by 22, grass stems and blades,
  bark cattails), placed by the scene on the first water row under the clump.
- **The game painter** (not built yet) must learn the field rule, shallows included: once per map, draw the field into a
  texture with the same blur, noise, hashes and salts (all spelled out in the rules
  `field.about`), and redraw only when a water cell changes. The pond fix appended no
  palette step; the shallows fix appended `shoal` (letter O, entries 154 to 158).
- **Weak spots:** the outline is wavy and round where version 7's had straight runs and
  sharp dents; the shallows' grey stones stand out harder against version 8's deeper
  blue than version 7's did on its lighter water; the lily pads are small; the reeds' stems are 1 px dark lines that get lost on dark grass;
  the pond under the field is still all one depth.

### Grass shade fix (2026-11-30)

The version 8 shade zones (a quarter of the grass, one full step) read as dark blotches.
Shade is now rarer and a half step: `below` 0.25 to 0.14, and a new optional zone field
`mix` (0.5) keeps only that share of the zone's pixels by the zone's own 4 by 4 Bayer
dither, a checkerboard of the two turf steps. About 7 percent of grass pixels change
instead of 25. Sunlit is unchanged. The game painter, when it learns tone zones, takes
`mix` the same way. Still weak: the checkerboard reads mechanical at 4x; the sunlit zones
barely show.

### Grass leftovers (2026-11-30)

Open grass was darker and cooler than version 7's (mean H 126, S 81, V 51 against H
101, S 79, V 67). The grass pieces are now drawn one turf step up through the rules'
`recolour` table (`grass: {turf: {shift: 1}}`, a new shift form beside ramp to ramp), so
the swatch's U2 to U5 lands on U3 to U6 with base U4; the sources keep their steps.
Sunlit `above` 0.9 to 0.75 (a quarter of the grass one step up, U5). A new
`zones.mix_pattern` (value noise at 0.25 and 0.125 tiles plus a per pixel hash jitter of
0.35, cut at the share's quantile) picks the pixels a `mix` keeps, so the half step shade
is ragged clumps, not a checkerboard. After: H 110, S 83, V 63. The game painter, when it
learns ground and zones, applies the recolour shift and the mix pattern the same way.

### Grass ramp (2026-11-30)

The lift left open grass 9 degrees cooler than version 7's (U4 is a bluer green, and turf
has no step between U4 and U5). A new ramp `meadow` (letter I, entries 159 to 166) was
appended: eight steps, each about a turf step one up and warmer, base I3 at hue 99, value
66. The grass pieces stay on turf and are recoloured `{"turf": "meadow"}` step for step
(U2 to U6 drawn as I2 to I6); the zones (shade I2, sunlit I4), the bank contact (two steps
down) and the lip and cast shadow table (one step down) now act on `meadow`. After: H 101,
S 81, V 66 (version 7 H 101, S 78, V 67). The game painter, when it learns ground and
zones, recolours grass to meadow and shifts on meadow the same way. Details and hex values
in note 99, "Grass ramp (2026-11-30)".

## Order of work

1. Palette: check the grass, dirt and soil ramps against rules 1, 2, 4 and 13; append the
   steps the zones and wet soil need.
2. px `wrap`, `compose`, `dualgrid`.
3. Swatches (grass, field earth, path, tilled), owner looks at the field at 4x.
4. Masks and pieces, preview, shape pass, owner looks.
5. With v8 of the style target (note 99), which uses these pieces for its ground.
6. In the game, after the note 115 loader: the terrain painter picks pieces, the live soil
   layer.
