# 119b. First glimpse: built log

Some files named below have since been removed or merged (`croplook.ts`, `art-cropstages.ts`, `pathedge.ts`, `southexit.ts`). This note is a build record and is not updated for that.

What each step of note 119 (`119_first_glimpse.md`) built: code, numbers, tests, review
images and weak spots. Split from note 119 on 2026-12-02 so build agents read the rulings
without the whole log. Add a new entry at the end for each step that lands. Each entry has the
same shape: what was built, numbers, tests, the review image and its command, weak spots.

## Built

- **Step 3, trees.** `drawWorld` draws a mature standing tree in spring with
  `tree-<art>-grown-spring` when a sheet gave the key (`grownTreeKey` and `treeArtOf` in
  `src/core/treeart.ts`: oak, maple to birch, pine, mahogany to yew, no kind is oak); every
  other case keeps the placeholder. The fade (`src/scenes/canopy.ts`): each big tree's area
  above its trunk base (or the depth line, 4 px up, if higher) is listed under the tiles it
  touches; each frame looks up only the feet's tile and sets alpha 0.4 on the trees the
  feet are inside, 1 on the rest (instant, local player only). The tapper and ready mark
  rise 6 px up the trunk of a big tree. Collision and depth unchanged.
- **Step 4, edge woods.** On a farm map in spring, when the sheets gave the tree and grass
  keys, `terrainPass` no longer stamps tile id 6. It paints a woodland floor (a grass
  `full` piece per cell, multiplied by a dark green) and adds tree sprites from
  `pickWoodTrees` (`src/core/edgewoods.ts`): wood cells beside open ground first, each kept
  unless a kept tree is under 2 cells away, then inner cells kept outside a 2 by 3
  ellipse, both in an order shuffled by the cell's hash, so it is the same on every run and
  in every season. Kinds weigh oak 4, birch 3, pine 2, yew 1; half are mirrored; trunks
  move up to 4 px across and up inside their cell. The farm gets 83 trees on its 379 cells.
  Each sorts by the line 4 px above its foot, and fades like a grown tree (a second
  `CanopyFade` in `FarmScene`, filled when the map is drawn, not on each redraw).
  Collision unchanged. Other maps, other seasons and "Glimpse art off" keep the old tiles.
- **Step 5, zoned farm.** `scripts/drafts/zone-farm-markers.mjs` (one-off, seed 11905, run
  once) rewrote the Standard farm's `tree`, `stump`, `rock`, `twig` and `weed` markers in
  `farm.json`; every other marker is kept. Zones are noise-bent ellipses: a conifer stand down
  the west side and a smaller one by the south edge, broadleaf groves north of the greenhouse,
  north-west of the house and mid-farm, a stone field in the south-east, meadow patches, open
  ground elsewhere; the farmyard south of the house stays a third as dense, as before. Clutter
  goes only on soil tiles clear of doors, exits, services, forage, the house yard, the
  greenhouse, the building sites, the pond stage's spot and water banks. Counts: 160 grown
  trees (82 pine, 42 birch, 36 oak), 70 young, 60 stumps, 350 rocks, 300 weeds, 450 twigs.
  Grown trees never touch (8 directions); stand and groves sit on a staggered grid 2 apart,
  some points dropped or nudged a tile. No yew (decision 6): `mahogany` is player planted
  only (note 36) and the map contract rejects it. Foot shadows (`src/scenes/footshadow.ts`):
  one texture per size, made on first use, an oval with two stepped alphas, at decal depth,
  centred 2 px under the trunk base (the sheet anchor); drawn under grown glimpse trees,
  under the edge-wood sprites, and, in spring with the glimpse art on, under stumps.
  Follow-up the same day: the script was run again (same seed). The stone field keeps its
  count (4 in 5 of its tiles) but draws tiles by weight (key r^(1/w)): the weight falls
  off from the field's middle and a finer noise (2 tile cells) lifts or drops it, so the
  middle is thick, the edge ragged and open patches show. The pine stand's rows each take
  a random shift and its points are nudged across (1 in 2) and up or down (2 in 5), so no
  row lines up; four small clearings (radius 1.5 to 2.5) take no grown tree, and any
  shortfall from the grid fills from free stand tiles, so the stand keeps its 70. Counts
  unchanged (now 91 grown pine, 35 oak, 34 birch). Stump shadows are 28 by 10 px and darker
  (alphas 0.22 and 0.4; trees keep 40 by 16, 0.16 and 0.3). Decision 7 is built: `newGame`
  adds the farm map's weed and twig markers, the weeds marked `native: true`
  (`src/core/weeds.ts`); a native weed is skipped by the nightly spread, and weeds that
  appear later (spread, day 1 scatter) carry no mark and spread as before. Area maps are
  unchanged (their marker weeds still spread). Saves: the mark is an optional field on a
  saved weed, so no version change; a save loads its own weed and twig lists, and one with
  no `weeds` or `twigs` field now loads with none instead of the new game's (so no
  existing save gains weeds).
- **Step 6, ground, part A (grass, path, field earth).** On a farm map in spring, when the
  sheets gave every piece family, `terrainPass` paints the ground layer from the dual grid
  sheets instead of stamping tile ids 1, 2, 3 and 5. The picker is `placeGround` in
  `src/core/dualgrid.ts`, a port of `px dualgrid`'s choice (corner mask, the 45 degree run
  and corner guard, joins' across pairs, the strip rule, variants by the rules' hash with
  the checker), reading `art-source/terrain/dualgrid-rules.json` itself; a test checks it
  places the same pieces as px on `preview-map.txt` (fixture from
  `scripts/art/dualgrid_fixture.py`). Order: a field earth `full` piece on every spot,
  the path, the lip, the water placeholder, then the grass (flowers cells are grass
  ground). The lip: RGBA cannot step a ramp, so `npm run art:export` adds pre-coloured
  sheets, `ground-earth-lip-spring` and `ground-path-lip-spring` (the pieces through the
  rules' `lip.step_down`); the painter draws them in the same places on a scratch canvas,
  keeps only the pixels under the grass shade pieces, and lays that under the grass. No
  runtime colour tint. Other maps, other seasons and "Glimpse art off" keep the stamps.
  Not yet: the grass tone zones and the wildflower decor (both per pixel in px), so open
  grass is the `full` variants only and the flowers tiles show plain grass; the water
  keeps its square placeholder, with the grass fringe over its edge and no lip on it.
  Tilled soil is part B.
- **Step 6, part B (tilled soil, dry and wet).** On the same farm in spring, when the
  ground of part A was painted and the soil sheets are there, tilled soil is a live dual
  grid layer (`SoilLayer`, `src/scenes/soil-layer.ts`): one map sized canvas over the
  painted ground, under the plots' fertilizer and crops; `drawSoil` syncs it instead of
  placing the per tile `soil-dry` and `soil-wet` pictures. `SoilBeds`
  (`src/core/soilbeds.ts`) keeps the soil it last drew, cell by cell (none, dry, wet); on
  each redraw it compares the plots and lists only the spots around the cells that
  changed (`spotsNear` in `dualgrid.ts`: every spot within `SPOT_REACH`, 2, of the
  cell's four spots, how far the 45 degree run, the corner guard and the strip rule
  look), and `placeGroundAt` picks the pieces for those spots alone. Each spot owns one
  16 px square of the canvas, so it is cleared and drawn again on its own: the dry bed
  (every tilled cell), the wet bed over it (watered cells, so a watered patch gets its
  own soft edge), and where grass meets the bed, the soil one step down under the grass
  shade mask and the grass pieces again, so the fringe hangs over the bed as over field
  earth. `npm run art:export` adds `ground-tilled-lip-spring` and `ground-wet-lip-spring`
  for that lip. Hoeing, watering, harvesting and the night's drying or reverting all go
  through the same compare. A test edits random beds and checks no piece changes outside
  the listed spots; in the browser, the layer drawn change by change matched one drawn
  whole, byte for byte. The greenhouse, other maps, other seasons and "Glimpse art off"
  keep the per tile pictures.
- **Step 7, cottage.** On the Standard farm (`COTTAGE_MAPS`, `src/core/cottage.ts`) at the
  first house tier, when a sheet gave `building-cottage-<season>` (spring only so far),
  `structuresPass` (`src/scenes/art-structures.ts`) draws the cottage as one image and no
  longer stamps the house's wall, roof and door tiles (`houseFootprint`: those tiles joined
  to the `house` exit). `placeCottage` stands the door's centre column (picture x 71) over
  the door tile's centre and the doorstep's bottom row (the sheet anchor, row 69) on the
  tile's bottom row; it sorts by the walls' bottom edge (picture row 65, world y 188), so
  the player on the door tile draws in front and one behind the roof draws behind. It
  fades like an edge-wood tree (alpha 0.4) while the feet are behind it. Collision matches
  what is drawn: `farm.json` keeps the placeholder house's block (rows 7 to 11, columns 58
  to 66, the door 62,11 open), and `cottageDraws` (the same decision the map art asks)
  makes `FarmScene` open `cottageOpenTiles` with `FarmMap.withOpen`: the footprint tiles
  the cottage's solid part (picture rows 22 to 69, the lower roof, walls and step) does
  not touch, so rows 7 and 8 behind the roof and column 66 beside it. The door,
  `from_house` and the yard path are unchanged. Other farm types, house tiers above the
  first, other seasons and "Glimpse art off" keep the placeholder tiles and the whole block.
  Rules code that reads the map file directly (the sim, the playtest bot) sees the whole block.
- **Step 8, look (2026-12-01).** Review set in `art-source/build/review/` (git-ignored). Open
  `look-desktop-sheet.png` first: 13 tiles, a new game on Spring 1 at 10:00 in a 1280 by 800
  window (the desktop app's size) at zoom 2, with the name tags, the hint panel and the tile
  cursor hidden for the shots (the owner sees the tags in play). Full size:
  `look-desktop-1-yard` (cottage, yard, the small pond), `-2-soil` (a dev-hook patch of 44
  tilled tiles south of the yard, the west part watered, parsnip, potato, cauliflower, bean
  and kale at mixed stages), `-3-grove-fade` (player behind a birch in the mid-farm grove),
  `-4-edge-woods-south`, `-5-edge-woods-east`, `-6-stone-field`, `-7-meadow`, `-8-pond`,
  `-9-pine-stand`, and 2x close-ups `-10-cottage-2x`, `-11-soil-2x`, `-12-grove-fade-2x`,
  `-13-stone-clutter-2x`. No tablet answered adb, so there is no tablet set. Playtests, all
  pass: smoke (no findings, 0 console errors), farmstead, pond, save (passes alone; run
  beside four others it once timed out waiting for the Import file chooser), expert to day 5
  (no findings, 0 console errors) and casual to day 3 (0 console errors; one bot finding:
  it could not face 17,11 because a step 5 twig at 17,12 holds the tile it wants to stand
  on, so that tile stays undug, a bot pathing gap and not a game fault). Weak spots, open
  ones from earlier steps first:
  - The field earth is darker than the preview, and it covers about two thirds of the farm
    (3,448 of 5,200 tiles), so the open farm reads as a brown dirt lot with grass only in the
    yard, on the pond banks and in a few strips.
  - Grass is flat: no tone zones, no wildflowers (the flowers tiles show plain grass).
  - Ponds are square placeholders inside a one tile ring of grass, so each reads as a framed
    rectangle on the earth (`-1`, `-8`).
  - Rocks are one picture on whole tiles; the stone field's middle reads as a grid of grey
    eggs in straight rows (`-6`, `-13`).
  - Meadow weeds are one tuft picture per tile, a regular dotted pattern across the earth
    (`-7`).
  - The pine stand is dense, a near solid block of crowns (`-9`).
  - Side edge woods are 2 tiles deep; the camera stops at the map edge, so the woods only
    ever show as a thin strip, and the south row sits under the toolbar (`-4`, `-5`).
  - The cottage fades to 0.4 like a tree when the player is behind it.
  - The 16 by 16 player makes the trees look tall.
  - New: dry tilled soil is close in tone to the field earth around it; only the wet bed
    stands out (`-11`).
  - New: stumps are still the placeholder brown boxes and read as crates, most in the stone
    field (`-13`); young trees are still small placeholders beside the v10 trees.
  - New: a faded canopy reads grey and muddy where it overlaps the next tree, and its foot
    shadow stays at full strength (`-12`).
  - New: the greenhouse is still its green block placeholder, and the north edge is the
    flat placeholder stone band (top of `-1`), both next to v10 art.
- **Step 9, more grass (2026-12-02).** What tills was already its own map flag: the
  `soil` layer of `farm.json` (`FarmMap.isTillable`), which matched the field earth
  tiles (id 5) one for one but was never read from the ground. So no rules code changed:
  the farmland is the same 3,448 tiles, and saves need nothing. Only the look moved.
  `scripts/drafts/farm-ground-look.mjs` (one-off, seed 11909, run once) rewrote the
  `ground` layer's earth and grass: anchors at the door and yard (four), every fourth
  path tile at random (about half kept), the stone field (three), the seven densest
  debris clusters outside it and six scattered blobs; each a noise-bent ellipse whose
  strength falls off from its middle, a smooth noise added, cut at the threshold that
  lands on 17%. Then the shapes are cleaned: every earth tile sits in a 2 by 2 block of
  earth, every grass tile in a 2 by 2 block of not earth, and earth patches or grass holes
  under 8 tiles go. Earth never goes on water or its banks, paths, walls, the edge woods
  or collision tiles; flowers tiles stay flowers where they stay grass. Result: earth on
  885 of 5,200 tiles (17%, was 3,448, 66%), in 18 patches of 8 to 241 tiles; of the
  3,448 tillable tiles, 779 draw as earth and 2,669 as grass. Some earth lies on
  untillable yard and path-side tiles (it is look only). The live soil layer
  (`soil-layer.ts`) now lays the grass fringe with `grassBesideBeds`
  (`src/core/soilbeds.ts`): the map's grass less the tilled cells, so a bed hoed on grass
  shows with the fringe round it as on earth; a cleared or decayed bed clears its spots and
  the painted map ground, grass or earth, shows again. "Glimpse art off" stamps the
  placeholder grass and the pale placeholder earth by the same map, with the per tile
  soil pictures over them. Tests: `tests/farmground.test.ts` (farmland 3,448, tilling by
  the soil flag, the earth share and no specks, hoeing a grass tile, `grassBesideBeds`).
  Look: `node scripts/playtest/look-grass.mjs` (`GLIMPSE_OFF=1` for the placeholder
  shot); review sheet `art-source/build/review/look-grass-sheet.png` (git-ignored):
  yard, beds on grass (watered west half, parsnips), beds over an earth edge, mid-farm,
  west, the stone field, north, the south pond, a 2x crop of the grass beds, and the yard
  with the glimpse art off. Name tags and the hint panel show in these shots. Playtests,
  all pass: smoke (no findings, 0 console errors), farmstead (no findings), expert to
  day 3 (no findings, 0 console errors); the look run had 0 console errors. Weak spots:
  - The earth patches follow the tile grid closely; their edges are stepped runs of
    whole tiles, softened only by the dual grid lip, so larger patches read a little
    blocky at zoom 1.
  - Path anchors are picked at random, so the north exit's path has worn edges and the
    south exit's has none.
  - Clutter (weeds, rocks, twigs) sits the same on grass and earth; the green weed tufts
    have less contrast on grass than on earth.
  - Open grass is now most of the screen, so its flatness (no tone zones, no wildflowers,
    an older weak spot) shows more.
- **Step 10.1, canopy fade (2026-12-02).** What was wrong: each faded tree was its own
  sprite at alpha 0.4, so where two faded canopies overlapped the back tree's dark leaves
  and trunk showed through the front one, two see-through layers stacked over the ground;
  the canopies' dark outlines and shade at 0.4 also greyed the ground under them (most of
  all the pines over earth), and the foot shadow stayed at full strength under the
  see-through crown, a dark smear. What changed (`src/scenes/canopy.ts`): `FarmScene` has
  one `FadeLayer` that both tree lists (`canopies`, `woodCanopies`) feed. The faded trees
  are hidden and stamped opaque, back to front by depth, into one render texture at the
  front tree's depth, and only that picture is at alpha 0.4, so every faded tree fades by
  the same amount and an overlap shows just the front tree's leaves. Each tree is stamped
  as a faded copy (made once per picture) whose colours move 40% toward a light leaf
  green (`fadedTone` in `src/core/treeart.ts`, tested), so the faded trees read light
  green, not grey. A faded tree's foot shadow fades to 0.4 with it. Which trees fade: every
  tree whose area covers the player's body (`behindCanopy` with a 5 px half width either
  side of the feet; before, only the feet point counted), feet still above the trunk base.
  The cottage is marked to fade on its own (`FADE_ALONE_DATA`), by its own alpha and the
  feet point, as before. Review: `art-source/build/review/look-fade-sheet.png`, before and
  after (the "before" copies the old fade with a dev hook), behind two overlapping grove
  trees and behind one tree, from `scripts/playtest/look-fade.mjs`. Faded trees over earth
  or path still read beige rather than green, as anything see-through over brown does.
- **Step 10.2, grass tones and wildflowers (2026-12-02).** On the farm in spring with the
  glimpse art on, the ground painter now draws the grass tone zones and the wildflower
  decor as `px dualgrid` does, baked once into the ground canvas when the map is painted
  (`paintGrassTones` in `src/scenes/art-terrain.ts`), never per frame. The picking is
  `src/core/grasstones.ts`, a port of px's `zone_noise`, `zone_masks`, `mix_mask`,
  `_depth` and `decor_paint`, reading the rules' `zones` and `decor` blocks; seeded by the
  map id, so a map paints the same on every run. `tests/grasstones.test.ts` checks the
  noise, the shade and sunlit pixel counts and the clump list against px's numbers on a
  small map. Zones: per pixel value noise, shade under the 14th percentile of the grass
  pixels (half kept by the clumped mix pattern), sunlit over the 75th, a 4 by 4 dither at
  each cut; a zone pixel moves one step down or up the meadow ramp. RGBA cannot step a
  ramp, so `npm run art:export` writes `ground-zones-spring` (the meadow ramp as three
  one pixel rows: base, one step down, one step up) and the painter swaps a base colour
  for the same pixel of the other row; other colours (the lip, path, water) stay. The live
  soil layer tones the grass fringe it lays over a bed by the same zones, so a bed in a
  sunlit patch has no dark ring. Wildflowers: the export writes `ground-decor-spring` (the
  six `flowers-*` stamps; a new optional `sizes` field in the name file cuts each to its
  own size), placed per 28 px square by px's hash, chance, weights, flip and offset, at
  least 5 px inside the grass. As in px, they go on all grass ground, not only the map's
  flowers tiles (px reads flowers cells as plain grass), about one clump per 5 tiles of
  open grass. Review: `art-source/build/review/look-tones-sheet.png` (git-ignored): open
  grass before (step 9) and after, the west with flowers, beds over a grass to earth
  edge, the north, and a 2x crop (shade, sunlit, flowers, a bed's fringe), from
  `LOOK_TAG=look-tones node scripts/playtest/look-grass.mjs` (a meadow spot added).
  Gates and the smoke playtest pass (0 console errors). Weak spots:
  - The flowers tiles get nothing of their own: the scatter covers all grass alike, so
    the map's flowers cells no longer mark anything. A meadow rule (denser clumps on and
    around flowers cells) would be a px and rules change first.
  - The sunlit zones are a quarter of the grass at a full step; at zoom 1 the larger
    ones read as pale lawns between darker grass. Owner look.
  - Flowers sit under clutter and trees alike, and a bed hoed over a clump hides it (the
    soil layer covers it); clearing the bed shows it again.
  - The edge woods floor and the faded tree picture take no zones.
- **Step 10.3, dry soil and earth colour (2026-12-02).** The v10 preview
  (`art-source/style-target/target-v10-1x.png`) already used the same `home` colours as
  the game (field earth dirt 2 at (143, 109, 74), dry bed soil 2 at (102, 71, 49)), pixel
  for pixel; it read lighter because its earth is a small plaza beside dark beds. So the
  earth is lifted past it, about 6 in value and a touch warmer, still muted (P1), and the
  bed made smooth and set apart from it. Home palette (`make_palette.py` `VARIANTS`, RGB,
  old to new):
  - Field earth: dirt 2 (143, 109, 74) to (158, 123, 82) (HSV 30, 48, 56 to 32, 48, 62);
    its grain earth 0 (135, 102, 72) to (150, 116, 80), earth 1 (150, 117, 81) to (166,
    131, 90). Dirt 0, 1, 3 and 4 unchanged.
  - Path, lifted to stay half a step over the earth: track 0 to 2 (158, 126, 89), (166,
    134, 94), (173, 143, 101) to (173, 141, 101), (181, 149, 107), (189, 159, 113); its
    pebbles' grain 0 to 2 (176, 150, 109), (184, 159, 118), (189, 162, 121) to (191, 165,
    122), (199, 174, 131), (204, 176, 135). The path's lip (earth 0) moves with them,
    still about 12 in value under the path.
  - Dry soil, a touch browner: soil 2 (the bulk) (102, 71, 49) to (102, 68, 46), soil 3
    (the rim) (110, 79, 55) to (112, 79, 54), soil 1 (87, 56, 39) to (87, 56, 38), soil 0
    (61, 38, 28) to (61, 37, 27). Soil 4 is now only the field earth's lip under the
    grass (rules `lip`: earth to S4) and lifts with the earth, (125, 94, 67) to (140,
    106, 76). Wet soil unchanged (bulk wet 2 (74, 51, 34)).
  Bed shape (`art-source/terrain/`): the tilled mask's rim is one pixel of `U5`
  (soil 3) instead of `U6` then `U5` (soil 4 then 3, a light band that brought the bed's edge
  close to the earth), and the straight pieces' outer corners are cut round by a 2 px
  step; diagonal pieces keep their shape, their rim one step softer. The swatch's soil 0
  specks became soil 2, and the crumb stamps along the rim went (the stamp list is
  empty), so the bed is smooth with no specks or crumbs. The wet bed is the same pieces
  recoloured, so it has the same rounded edge. Contrast in value (HSV): earth 62, dry bed
  40, wet bed 29. `npm run art:export` re-exported the earth, path, tilled and wet sheets
  and their lips, the water sheet (its bank uses dirt 2) and the cottage (its worn foot
  uses dirt 2, now matching the earth). The meadow ramp, the zones and the decor sheets
  are unchanged. No test fixture changed. Review: `art-source/build/review/look-soil-sheet.png`
  (git-ignored), before and after: a dry and a wet bed side by side on field earth (the
  stone field, clutter cleared round it) and on grass, and 2x crops, from
  `LOOK_SOIL=1 LOOK_TAG=look-soil-after node scripts/playtest/look-grass.mjs` (the
  before shots with the previous `art/` checked out). Gates and the smoke playtest pass
  (0 console errors). Weak spots:
  - The earth patches now read lighter against the grass; the cottage's foot and the
    pond bank lift with them. Owner look on the whole farm.
  - The rim (soil 3) is close to the bed's bulk, so the soft edge is mostly the rounded
    corners and the grass fringe; a stronger rim would bring back the light band.
- **Step 10.4, ponds (2026-12-02).** `scripts/drafts/farm-ponds.mjs` (one-off, seed
  11910, run once) reshaped the two water rectangles of `farm.json` into octagon blobs of
  the same area: each facet pushed in or out at random, and on the large pond four small
  octagon lobes on the rim. Only axis and 45 degree facets, because the dual grid draws
  its diagonal water pieces only on a one to one stair of 3 or more spots; an ellipse
  gave stepped 2 to 3 tile stairs that read as a staircase. Cleaned so every water tile
  sits in a 2 by 2 block, no holes, one group. Water goes only on grass (or old water)
  with nothing on it, not beside earth or path (so the bank sits in grass), and a tile
  clear of every entry, exit, service and zone. Areas: the south pond, 14 by 10 at 30,49
  (140 tiles), is now 140 tiles in 29..44 by 48..60, all on its untillable bank ring; the
  small pond by the festival entry, 6 by 5 at 70,19 (30 tiles), is now a 7 by 6 octagon
  of 30 tiles in 69..75 by 19..24, moved half a tile west and south to clear the
  festival entry. It takes 5 tillable tiles and its 5 freed corners become tillable, so
  farmland stays 3,448. Water tiles are ground 4 and collision 1 with every other tile
  layer 0, as before; freed tiles are grass with no collision. Nothing relied on the
  rectangles: `FarmMap.isWater` and `waterKindAt` are per tile and the farm has no
  `water` zones (its kind is the map default, `farm-pond`), fishing faces any water tile,
  the can fills at any water tile, critters avoid water by tile, the sim bot finds shore
  tiles by search, and the pond playtest uses a built fish pond at 50,18. Drawing: on the
  farm in spring with the glimpse art on, `paintGround` draws the water from the
  existing dual grid water sheet (note 116's pieces: earth bank lumps, ink line, shelf
  and foam, reed and bank lump edge variants, lily pad and ripple variants) through
  `placeGround`, after the path and before the lip, instead of the square placeholder.
  `npm run art:export` now also writes `ground-water-lip-spring` (the water pieces with
  the bank one step down; the water ramps have no step), drawn into the lip under the
  grass shade, so the grass fringe and its lip hang over the bank as over field earth;
  the grass tones and flowers lie on the grass to the bank. Still water, no animation
  (the placeholder had none). "Glimpse art off", other maps and seasons keep the
  placeholder. No source art changed. Review: `art-source/build/review/look-ponds-sheet.png`
  (git-ignored): each pond before and after, and 2x crops of a bank, from
  `LOOK_PONDS=1 LOOK_TAG=look-ponds-after node scripts/playtest/look-grass.mjs` (the
  before shots with the previous map and painter checked out). Weak spots:
  - The small pond is too small for a 3 step stair, so each cut corner gets one diagonal
    piece between square ones; at zoom 1 it reads as a rounded cross.
  - The large pond's outline is long straight and 45 degree runs, an irregular octagon
    rather than a free curve; px's field rule (note 116, blur and noise per pixel) would
    free it, a painter change for later.
  - Lily pads are one of the six open water variants, so about one tile in six has one;
    the pond reads dotted.
  - The pond water is darker and greener than the bright placeholder, and the bank is a
    thin line of lumps; owner look.
- **Step 10.5, pine stand (2026-12-02).** `scripts/drafts/pine-stand.mjs` (one-off, seed
  11911, run once) re-spaced the west pine stand of `farm.json`. The stand is the two
  ellipses the step 5 zones were bent from (no noise, a little larger), west of x 27, 549
  usable tiles; in it every pine (grown and young) and every `stump` marker was removed,
  and every other marker kept (rocks, twigs and weeds a new log or stump covered moved to
  a free stand tile, 27 of them, so their counts are kept). Grown pines go back by dart
  throwing with a spacing judged for our 3 tile crowns: no other grown tree in the same
  or the next row (dy 0 or 1) within 2 tiles across, none two rows away within 1 across,
  so trunks stagger about 2 to 3 tiles apart, every trunk shows below the crown in front
  of it and ground shows between crowns; the 8 direction rule holds. Then 6 massive logs
  and 14 large stumps, each on a free 2 by 2 block of usable stand tiles (off paths,
  exits, services, the yard and the pond banks, as step 5) with a free ring of 1 tile
  from the other blocks, and 26 young pines (stages 3 and 4). A log is four `log` markers
  sharing one world flag (`farm-log-1` to `farm-log-6`), as the Forest's log is two: it
  blocks its whole block, and one chop with a steel axe clears it and gives 8 Hardwood
  once. A large stump is one `stump` marker on its block's top left tile (a `stump`
  marker on a farm map is a large stump, copper axe, 2 Hardwood; the same was true of
  the 60 from step 5), its other three tiles kept clear for the 2 by 2 art of item 7; the
  rules still block only its own tile. `drawWorld` draws a placeholder piece of bark on
  each standing log tile of a farm map (`LOG_KEY` in `src/scenes/art.ts`; the Forest's
  log is a tile layer and draws itself); item 7 draws both.
  Counts, whole farm, before to after: grown trees 160 to 141 (pine 91 to 72, oak 35,
  birch 34), young 70 to 77 (stage 4: 35 to 46), large stumps 60 to 42, logs 0 to 6 (24
  tiles); rocks 350, weeds 300 and twigs 450 unchanged. In the stand: grown 70 to 51,
  young 19 to 26, large stumps 32 to 14, logs 0 to 6. Wood at foraging level 0 (a grown
  tree 12 and its stump 6.5 on average, a stage 4 young tree 4): 3,100 to 2,793 (10
  percent less); Hardwood (large stump 2, log 8): 120 to 132; the two together 3,220 to
  2,925 (9 percent less). `tests/farmtypes.test.ts` counts 42 large stumps and checks the
  logs are 2 by 2 with one flag each. The sim and playtest bots needed no change: the sim
  bot's walker reads logs as blocked (`tileBlocked`), skips a large stump it cannot chop
  and never chops a log; the playtest bots' plot rows are far from the stand. A short
  sim (expert, 5 runs to day 28) ran clean; its money is noisy run to run in either
  direction (median 10,173 before, 1,714 after, single runs 1,239 to 18,398). Review:
  `art-source/build/review/look-pines-sheet.png` (git-ignored): three views of the stand
  before and after, from `LOOK_PINES=1 LOOK_TAG=look-pines-after node
  scripts/playtest/look-grass.mjs`. Weak spots:
  - The log and large stump placeholders are 1 tile pictures (a log is four bark
    pieces, a stump one tile with three bare tiles beside it) until item 7.
  - A few old pines just outside the stand's ellipses keep the step 5 spacing.
  - Wood is 10 percent down; the stand gives more Hardwood, but only with better axes.
- **Step 10.6, rocks and weeds (2026-12-02).** Ten new pictures, structure pass, seeded
  once by `art-source/objects/legacy/clutter-seed.py` (the props seed's lit ball and a
  pointed leaf shape; the PNGs are the source from then on): four small stones
  (`stone-a` to `stone-d`, 11 to 14 by 8 to 10, stone with a little leaf moss: plain,
  flat with a back lump, tall with a mossy crown, a stone with a pebble), a second
  boulder (`boulder`, 22 by 17, three lumps, a crack and moss) beside the old `rock`
  (18 by 14, now the first boulder), and four weeds on the dark leaf steps 0 to 4 (the
  grass sits on meadow 3 to 5, so they read darker): `weed-a` a dock rosette, `weed-b`
  a thistle with a cloth bud, `weed-c` a clump of coarse blades with a bark seed head,
  `weed-d` a creeping bindweed with linen flowers. `npm run art:export` writes them to
  `art/objects/objects-spring` (`rock-stone-spring-a` to `-d`, `rock-boulder-spring-a`
  and `-b`, `weed-spring-a` to `-d`; 22 by 17 cells, each anchored at its bottom
  centre). Drawing (`src/scenes/farm-draw.ts`): on a farm map in spring, when the sheet
  gave the keys, a stone rock draws one of the four stones and a weed one of the four
  weeds, picked by `variantHash` of its tile (`stoneLookKey` and `weedLookKey`,
  `src/core/clutterlook.ts`), moved by a stable offset of the same hash: up to 2 px
  across either way and up to 2 px up (never down, so it stands on its own tile). A
  rock whose map marker has `boulder: true` (a new optional `RockSpot` field, read from
  the Tiled property) draws one of the two boulders, by hash, centred with no offset.
  Look only: the rules still see one plain stone or weed on one blocked tile, the save
  is unchanged (the flag is read from the map, not the rock), and a boulder breaks and
  gives stone like any stone. Other rock kinds, other maps and seasons, and "Glimpse
  art off" keep the placeholders. `scripts/drafts/stone-field.mjs` (one-off, seed
  11912, run once) took the 162 rocks off the stone field (step 5's ellipse, a little
  larger) and laid 100 back in 6 clumps (dart thrown, radius 2 to 3.2, tiles drawn by
  their squared clump weight with a low floor, so a few loose stones lie between and
  open patches show), 11 of them boulders (the stone nearest each clump's middle, then
  the most crowded, never two side by side); the other 62 went to free open tiles east
  of x 27 (the pine stand), in twos and threes. New stones avoid the spare tiles of large
  stumps' 2 by 2 blocks. Counts: rocks 350 to 350, the field 162 to 100, boulders 0 to
  11. Tests: `tests/clutterlook.test.ts` (the same picture and offset every time, every
  picture used, the offset's bounds, the field counts, the boulders, a boulder is a
  plain stone in a new game). Review: `art-source/build/review/look-rocks-sheet.png`
  (git-ignored): the stone field, a weed meadow and the yard before and after, and 2x
  crops of the field and the meadow, from `LOOK_ROCKS=1 LOOK_TAG=look-rocks-after node
  scripts/playtest/look-grass.mjs` (the before shots with the previous map, painter and
  no `art/objects/`). The farmstead playtest passes (no findings). Weak spots:
  - The boulders are only half again as big as a stone; at zoom 1 they read as large
    stones rather than as Stardew's 2 by 2 boulders.
  - The moved stones sit on open ground all over the east farm, a few by the path
    south of the yard.
  - `weed-c` (dark blades) is near black green; the thistle reads lumpy at 1x.
  - Twigs are still the one placeholder picture on whole tiles.
- **Step 10.7, stumps and the log (2026-12-02).** Three new pictures, structure pass,
  seeded once by `art-source/objects/legacy/stumps-seed.py` (the props seed's canvas, all
  on `bark` with a little `leaf` moss; the PNGs are the source from then on):
  `stump-felled` (16 by 14, a short cut trunk with a ringed top, a splinter left standing
  at the back and two root flares), `stump-large` (32 by 28, a wide trunk with a broad
  ringed top, a crack, bark grooves, four roots over the ground and moss) and `log-hollow`
  (32 by 24, a fallen trunk lying across, its open end showing the dark hollow inside a
  ring of cut wood, a branch stub and moss along its back). `npm run art:export` adds them
  to `art/objects/objects-spring` as `stump-felled-spring`, `stump-large-spring` and
  `log-hollow-spring` (the sheet's cell grows from 22 by 17 to 32 by 28; every picture
  stays bottom centre). Drawing (`src/scenes/farm-draw.ts`, keys from `stumpLookKey` and
  `logLookKey` in `src/core/clutterlook.ts`): on a farm map in spring, when the sheet gave
  all three, a felled tree's stump draws `stump-felled` on its tile, a standing large
  stump draws `stump-large` as one picture over its 2 by 2 block and each log (its four
  tiles share a flag) one `log-hollow` over its block, both centred on the block's
  bottom edge and sorted by its bottom row, so the player stands behind them from above
  and in front of them from below; each has a foot shadow (the tree's oval under the big
  ones). A regrowing large stump, other maps and seasons, and "Glimpse art off" keep the
  placeholders. Rules: a large stump now stands on a 2 by 2 block from its marker's tile
  (the top left), as Stardew's, on every map. `Trees.at` gives the stump for any of its
  four tiles, so it blocks all four (`blocks`), any of the four takes the axe (one stump,
  copper axe, 2 Hardwood as before), `remove` from any tile clears it and frees all four,
  and nothing can be planted on them. `FarmMap`'s tree tiles (reachability, forage under
  a tree) and the creature spawn check (`mapcreatures.ts`) read the block too (`treeTiles`
  in `src/core/trees.ts`). The save is unchanged (a stump is still saved at its own tile),
  so old saves load with no migration: their stumps keep their old places and now block
  their blocks (where an old save has clutter on a spare tile, both stand there). The bots:
  the sim walker (`tileBlocked`, through `trees.blocks`) and the playtest bots' live
  blocked tiles (`farmBlocked`) see the whole block; the playtest bots' fallback from the
  map markers (`scripts/playtest/lib.mjs`) now marks a stump's four tiles too.
  `scripts/drafts/large-stumps.mjs` (one-off, seed 11913, run once) moved each large stump
  whose block was not free to the nearest free block (four usable tiles as step 5 and the
  pine stand: off paths, exits, services, entries, forage, the yard, building sites and
  pond banks, no other marker on them, and a ring of 1 tile clear of other stumps and
  logs): 20 of 42 on the Standard farm (18 had a rock, twig, weed, tree or another stump
  on a spare tile, 2 had a tile the step 5 rules do not allow; none moved more than
  about 6 tiles) and 5 of 6 on the Woodland farm (one beside the Forest entry, two against
  a wall or the map's edge). The Secret Woods' six were free already. Counts on the
  Standard farm, before and after: large stumps 42, logs 6 (24 tiles), trees 218, rocks
  350, weeds 300, twigs 450, all unchanged; Woodland 6 large stumps and 46 trees. Tests:
  `tests/largestumps.test.ts` (the block blocks four tiles and no more, a seed is refused
  on it, a chop from each of the four tiles clears it and frees all four, the copper axe
  from any tile, a save round trip and an old save's stump, the farm's counts, and every
  large stump on the two farms and the Secret Woods on a free block); one room intents
  test probed an empty tile that is now inside a block and moved one tile. Review:
  `art-source/build/review/look-stumps-sheet.png` (git-ignored): the pine stand and the
  east farm before and after, a 2x crop of the east stumps, the player behind and in
  front of a large stump, and the stand's logs and stumps, from `LOOK_STUMPS=1
  LOOK_TAG=look-stumps-after node scripts/playtest/look-grass.mjs` (the before shots from
  a worktree of the commit before). The farmstead playtest passes (no findings). Weak
  spots:
  - Structure pass only: the bark is grooves on a band, the rings faint at 1x; the felled
    stump reads as a small large stump, told apart mainly by size and its splinter.
  - The log is drawn level; Stardew's lies a little skewed and sits lower in its block.
  - The Woodland farm's stumps draw the new art too, its map being a farm map; its
    layout is still the old 40 by 30 one.
  - The new game screen's farm preview (`FarmChoiceScene`) still dots a large stump as
    one tile.
  - An old save keeps its stumps where they were, so a few of its blocks may hold a rock
    or twig on a spare tile until it is cleared.
- **Step 10.8, look (2026-12-02).** Look only; no code, rule, map or art changed. The look
  script got a `LOOK_GLIMPSE=1` set: the step 8 views, crops in the south bed (parsnip,
  potato, cauliflower, green bean and kale, one per row, older to the east; the west half
  watered) and a last zoomed out overview of the whole farm (the camera unbounded and fit
  to the window, about zoom 0.77). Desktop: a new game on Spring 1 at 10:00, 1280 by 800
  at zoom 2, name tags and the hint panel showing, from `LOOK_GLIMPSE=1
  LOOK_TAG=look-glimpse node scripts/playtest/look-grass.mjs` (0 console errors, so no
  separate smoke run). Sheet: `art-source/build/review/look-glimpse-sheet.png`
  (git-ignored, 1920 by 1704, 12 labelled views at half size): yard and cottage, mid
  farm, stone field, pine stand, small pond, large pond, edge woods south and east, north
  edge with the greenhouse, north edge with the cave, the beds, the overview. Full size
  frames: `playtest-out/shots/look-glimpse-*.png`. Tablet: an SM-T500 (2000 by 1200)
  answered adb; its debug build (2026-11-21) was older than this branch, so a fresh debug
  APK went on; new game in slot 16, the player walked by `farmWalk`. Sheet:
  `art-source/build/review/look-glimpse-tablet.png` (git-ignored): yard, stone field,
  mid farm, pine stand, small pond and a 1:1 crop of the yard. The tablet draws the
  same as the desktop; no tablet only fault seen. Weak spots, ranked (those step 11 plans
  are marked):
  - The greenhouse is the green block placeholder (step 11.1).
  - The north edge is the flat placeholder stone band, the cave a door in it (step 11.2).
  - The open farm is busy: large stumps, trees and weed tufts stand evenly over the whole
    of it, so the overview has no open stretch that reads as ready to farm, and the stone
    field reads as more stumps than stones. Not planned.
  - The ponds read as a cross (small) and an octagon (large), with dotted lily pads
    (step 11.5).
  - The farm edges and the yard have no walls, hedgerows or fences (step 11.3).
  - Wildflowers lie on all grass alike and the sunlit zones read as pale lawns (step 11.6).
  - The crops and the shipping bin are placeholders (step 11.4); the mailbox is a
    placeholder too. Not planned.
  - Earth patch edges are stepped runs of whole tiles; on the tablet's 1:1 crop they read
    blocky. Kept by the owner for now (step 10); not planned.
  - The edge woods show only as a thin strip at the map edge, the south row under the
    toolbar; the overview shows how little woods frame the farm. Not planned.
  - Weeds are near black on grass in clumps (`weed-c`); boulders read as large stones.
    Not planned.
  - Twigs are the one placeholder picture on whole tiles. Not planned.
  - Wet and dry beds differ by a small step (bed bulk about (74, 51, 34) wet to
    (87, 56, 38) dry); under crops at zoom 2 the two halves are hard to tell apart. Not
    planned.
  - The stills show no motion: no rustle, sway or water shimmer (step 11.7).
  - Name tags and the hint panel cover parts of the view at zoom 2 (UI, not art). Not
    planned.
- **Step 11.1, greenhouse (2026-12-02).** Two new pictures, structure pass, seeded once by
  `art-source/objects/legacy/greenhouse-seed.py` (the PNGs are the source from then on),
  each 96 by 76: the 6 by 4 tile footprint (96 by 64) and 12 rows of roof above it,
  anchored at the bottom centre, the door in the third tile of the bottom row as before.
  `greenhouse-ruin` is the day 1 ruin: drystone footings all round (the front wall broken,
  a breach with rubble spilled in front, the back wall's face and the side walls' tops), a
  broken honey oak frame (posts snapped at different heights, the ridge beam broken and
  hanging, a slipped rafter, a broken eave plate), ivy up the west corner, along the eave
  and over the east wall and the back wall, a few shards in the empty panes and weeds on
  the floor; the floor is left clear, so the farm's own ground shows inside.
  `greenhouse` is the house repaired in place: the same drystone wall whole under an oak
  sill, a glazed front with a transom rail and crops seen through the lower panes, the
  glazed door with a wooden lower panel, a pitched glass roof with glazing bars, a ridge
  board with two finials and the back slope behind it. The wall is the drystone wall's
  stone with its lichen, the frame the cottage's honey oak (`siding`), the panes `glass`.
  `npm run art:export` writes them to a sheet of their own,
  `art/buildings/greenhouse-spring` (`building-greenhouse-ruin-spring`,
  `building-greenhouse-spring`, 96 by 76 cells), so the cottage's cell and anchor do not
  change. Drawing (`src/scenes/farm-draw.ts`, key from `greenhouseLookKey` in
  `src/core/greenhouse.ts`): on a farm map in spring, when the sheet gave the key,
  `drawGround` draws the ruin before the Larder is done and the repaired house after
  (`greenhouseRepaired`) as one picture over the footprint wherever the greenhouse stands
  (it can be moved), sorted by its bottom row like a large stump, so the player on the door
  tile draws in front. It fades on its own like the cottage (alpha 0.4) while the feet are
  behind it: the fade area ends at the top of the door's tile row (`GREENHOUSE_FADE_ROW`,
  picture row 60), so only feet north of the house fade it. `drawGreenhouse` then skips
  the placeholder. Other seasons, "Glimpse art off", the moving preview at the carpenter
  and the greenhouse's inside keep what they had. Collision is unchanged: the picture's
  base is the footprint, so its 23 blocked tiles and the open door tile stay as they are;
  no rule changed and no test was added. Review:
  `art-source/build/review/look-greenhouse-sheet.png` (git-ignored): the ruin and the
  repaired house with the player south of the door and just north of the roof (faded),
  and 2x crops of the ruin, the repaired house and the faded ruin, from
  `LOOK_GREENHOUSE=1 LOOK_TAG=look-greenhouse node scripts/playtest/look-grass.mjs` (the
  repair as `greenhouse-smoke.mjs` does it; 0 console errors). Weak spots:
  - The repaired roof's front slope is drawn as a tall flat face of glass, so at zoom 1
    the house reads a little like a glazed wall twice its height rather than a low
    pitched roof; no gable end shows.
  - The ruin's frame is thin dark lines over field earth; at zoom 1 it reads as a pen of
    posts more than as a glasshouse, and the ivy is sparse.
  - The fade starts as soon as the feet touch the 12 rows above the footprint, so a player
    standing just north of the house fades it though only the feet are covered (as the
    cottage).
  - The house stands on the rectangular earth patch the map has under the old site; its
    stepped edge shows round the walls.
  - The name tag covers the door at zoom 2 (UI, not art).
- **Step 11.2, north edge (2026-12-02).** Eight new pictures, structure pass, seeded once
  by `art-source/objects/legacy/cliff-seed.py` (the PNGs are the source from then on), each
  52 rows tall and anchored at the bottom centre: rows 0 to 9 a grass lip on `meadow` (tufts
  on top, a ragged overhang), rows 8 to 51 the rock face on `stone`, irregular tall masses
  (an anisotropic power diagram whose seeds on the piece edges are shared, so any piece
  tiles beside any other), each lit on its top and left, a dark crack under and right of
  it, darker towards the foot. `cliff-a` (plain), `cliff-b` (a crack), `cliff-c` (a mossy
  ledge with a fern), `cliff-d` (roots on `bark` hanging from the lip), `cliff-foot` (ferns
  and leaf litter, over the side woods), `cliff-end-l` and `cliff-end-r` (the face begins
  and ends: a rounded corner, lit on the left and shaded on the right, the lip curling
  down, rubble at the foot), all 16 wide, and `cliff-cave` (32 wide: a rough arch of rocks
  framing a dark opening with a worn `dirt` floor, moss and a fern over it). `npm run
  art:export` writes them to a sheet of their own, `art/objects/cliff-spring`
  (`cliff-spring-<piece>`, 32 by 52 cells); the other sheets are unchanged. Drawing
  (`src/scenes/art-cliff.ts`, picks from `northCliff` in `src/core/northcliff.ts`): on a
  farm map in spring, when the sheet, the woodland floor and the woods' trees loaded, the
  structures pass finds the band (each column's run of wall and door tiles down from the
  top row: rows 0 to 3, open at the Forest gap, x 44 to 48) and paints it instead of the
  placeholder: the step 4 woodland floor over the whole band, then edge wood trees about
  one every two columns (kinds by the step 4 weights, mirrored at random, kept two columns
  clear of the gap), drawn into the layer's canvas with their trunks 22 to 29 px over the
  band's foot, so the face hides the trunks and only the canopies peek over the lip, then
  one face piece per column standing on the band's foot: `end-r` and `end-l` beside the
  gap, `foot` where side woods start under the band (x 0, 1, 78, 79), the cave's mouth
  centred over its two door tiles (38 and 39, row 3), and otherwise a variant by the
  column's hash (plain 9, crack 4, ledge 3, roots 4). The band has nothing above it on the
  map, so the woods are look only and drawn on the canvas, not as sorted sprites (no
  fade; the player never walks up there). Other maps and seasons and "Glimpse art off"
  keep the placeholder. Collision, the map and the cave are unchanged: the band blocks
  where it blocked, the door tiles stay open and `to_cave` and its entry are where they
  were. Tests: `tests/northcliff.test.ts` (the farm's band, one piece per band column and
  none in the gap, the cave over its two door tiles, the ends and the foot, the woods'
  spacing and height, an empty map). Review: `art-source/build/review/look-north-sheet.png`
  (git-ignored): before and after of the cliff west, middle and at the cave, the player in
  front of the cave, the Forest gap, the two corners with the side woods, and a 2x crop of
  the cave and the gap's end, from `LOOK_NORTH=1 LOOK_TAG=look-north-after node
  scripts/playtest/look-grass.mjs` (the before shots with the cliff sheet moved aside;
  0 console errors). Weak spots:
  - Structure pass only: the masses are evenly sized and lit, so at zoom 1 the face still
    reads a little like a rubble wall more than a weathered cliff; no strata or larger
    outcrops break the run, and the face is the same 44 rows tall all along.
  - The camera stops at the map's top, so only the lower canopies of the woods show, as a
    thin strip; the cliff is the top 64 px of the view at zoom 2.
  - The face pieces have no outline on transparency where the lip's tufts meet the floor
    (`px lint` warns); on the dark floor it does not show.
  - The cave mouth sits half a tile east of the entry tile (38, 4), as the door tiles are
    38 and 39; the player in front stands under its left half. The name tag covers the
    arch at zoom 2 (UI, not art).
  - At the side corners the face runs off the map's edge and the side woods' first trees
    stand in front of its foot; there is no turn of the cliff down the side.
- **Step 11.3, walls, hedgerows and fences (2026-12-02).** The drawn sources in
  `art-source/objects/` (drystone wall and its ends, fence post and rail, hedgerow and its
  ends) and two new pictures, `drystone-wall-side` and `-side-v2` (16 by 16, the wall
  running north and south seen from above: coping slabs at x 4 to 11 in a dark outline,
  periodic on 16 px), seeded once by `boundary-seed.py --side` (the PNGs are the source
  from then on). `npm run art:export` writes all thirteen to a sheet of their own,
  `art/objects/boundary-spring` (`boundary-spring-<wall-a, wall-b, wall-end-l, wall-end-r,
  wall-side-a, wall-side-b, post-a, post-b, rail, hedge-a, hedge-b, hedge-end-l,
  hedge-end-r>`, 16 by 32 cells, bottom centre); the other sheets are unchanged. Placing
  (`farmBoundaries` in `src/core/boundaries.ts`, pure) and drawing
  (`src/scenes/art-boundaries.ts`, called at the end of the structures pass) on the
  standard farm in spring when the sheet loaded:
  - **Yard wall:** from the house's footprint, two columns west of it (x 56) and three
    east (x 69), from the cliff's foot (row 4) to the row under the door (row 12). The
    south row has end pieces at both corners and either side of a three tile gate over
    the door's path (x 61 to 63); the side runs come down behind the corner ends. Depth
    sorted by row, so a player north of the south wall is behind it. **None of these
    tiles block today, so the wall has no collision:** it stands on walkable grass, and
    the player can walk through it anywhere (the brief's fallback; making it solid is a
    map change for the owner).
  - **North fence:** posts on the band's foot row (row 3, cliff tiles that already block)
    from x 57 to 68, the rails running on to the two side walls' tops, drawn on the canvas
    after the cliff and only when the cliff drew. The spouse corner (x 70, 71) stays
    outside the yard, unfenced (note 85).
  - **Hedgerows:** the farm's edge has no open stretch between the woods: every edge
    cell is woods, the cliff, or an exit (Forest, the river delta, Hearthwell). So the
    hedges stand on the woods' inner row each side of the south exit's gap (row 63, x 40
    to 43 and 49 to 52, wood tiles that already block), up to four cells, an end piece at
    each end, depth sorted with the edge trees.
  Map, collision and rules are unchanged. Tests: `tests/boundaries.test.ts` (the yard's
  rectangle and gate, the south row's ends, the side runs, the fence on blocked band
  tiles with its rails, the hedges on blocked wood tiles beside the gap, no yard without
  a house or a band). Review: `art-source/build/review/look-walls-sheet.png`
  (git-ignored): before and after of the gate, the fence, both corners, the player behind
  the south wall and the hedges by the south exit (camera lifted clear of the toolbar),
  with 2x crops of the fence meeting the west wall, the gate and the hedges, from
  `LOOK_WALLS=1 LOOK_TAG=look-walls-after node scripts/playtest/look-grass.mjs` (the before
  shots with the boundary sheet moved aside; 0 console errors). Weak spots:
  - The yard wall does not block: the player walks through it where a wall is drawn. A
    solid wall needs its tiles blocked in the map (rows 4 to 12 at x 56 and 69, and row
    12 outside the gate), which this step was not allowed to do.
  - The south wall stands right against the house's front (row 12, the house's foot is
    row 11), so the yard in front of the door is one row deep and the bin and the mailbox
    are outside it on the road; the gate reads as a gap more than a gateway (no posts).
  - The side runs are a structure pass: a narrow strip of slabs that reads as a kerb at
    zoom 1 more than a wall of the south row's height; no corner piece, the side run just
    goes behind the end piece.
  - The fence stands at the cliff's foot, so it reads as a fence against the rock rather
    than one closing a strip of grass behind the house.
  - Hedges only by the south exit, which sits under the toolbar at the camera's normal
    limits, so in play they barely show; the east exit's flanks would need upright hedge
    pieces. Real open stretches need the owner to open the woods in the map.
  - Other farm maps, other seasons and "Glimpse art off" draw none of it.
  - The yard wall was removed at step 11.8a (owner: no yard wall); the fence and hedges stay.
- **Step 11.4, shipping bin and crop stages (2026-12-02).** Generic stages for every crop,
  as ruled: the drawn sources in `art-source/objects/` (`crop-0`, `crop-0-wet`, `crop-1`,
  `crop-2` for the leaf set, `root-0` to `root-3` and `root-0-wet` for the root set, and
  `bin`), plus one new picture, `crop-3-ripe` (seeded once by
  `art-source/objects/legacy/crop-ripe-seed.py`): `crop-3` with five round fruits among
  the blades, drawn on the `root` ramp, as the leaf set's ripe stage; `crop-3` alone has
  nothing to tint. `npm run art:export` writes them to a sheet of their own,
  `art/objects/crops-spring` (`crop-spring-<leaf, root>-<0, 0-wet, 1, 2, 3>`,
  `bin-spring`, 16 by 24 cells, bottom centre), and with them each ripe picture's tint
  mask, `crop-spring-<leaf, root>-3-tint`: opaque where the ripe picture is on the `root`
  ramp (for the root set only its root, rows 17 down, not the violet stems), the red
  channel the ramp step times 51. The other sheets are byte identical.
  - **Which set** (`src/core/croplook.ts`, pure): the crop data has no root flag, so a
    short list, `ROOT_CROPS` (parsnip, potato, radish, garlic, sweet potato, beet), draws
    the root set and every other crop, flowers and wheat included, the leaf set.
  - **Stages:** the game's four (`stageOf`: sown, sprout, growing, ripe) map one to one
    on the four drawn ones. The sown stage draws its `-wet` picture on watered soil, as
    its mounds are the bed's own soil and a dry mound on a wet bed would show.
  - **Ripe tint:** each crop's colour is `RIPE_COLOURS` in `croplook.ts`, the fruit colour
    of its placeholder picture (`CROP_COLOURS` in `art.ts`, and the painters in
    `art-crops.ts` for the nine it lacks). `ripeRamp` builds six steps round it, mixed
    towards a near black for the rim and towards a warm white for the glint. The first
    time a ripe crop draws, `src/scenes/art-cropstages.ts` copies the set's ripe picture
    into a texture of its own (`crop-spring-ripe-<id>`) and swaps every masked pixel for
    the same step of the crop's ramp. Chosen over a Phaser tint (it multiplies the whole
    picture, so leaves and outline would take the colour) and over baking 27 tinted
    pictures at export (the colours would live in Python as well as the game): only the
    fruit or root changes, the outlines stay dark, and a new crop needs one colour.
  - **Bin:** the structures pass draws `bin-spring` as a depth sorted picture on each bin
    tile of a farm map in spring and leaves the placeholder tile unstamped there.
  Drawing (`drawSoil` and `drawGardenPots` in `src/scenes/farm-draw.ts`): on a farm map's
  outdoor beds in spring when the sheet gave every stage and both masks (`cropLooks`).
  Garden pots use the generic pictures from the sprout on and keep the painted seed mound
  when sown, as the drawn mounds are a bed's. The greenhouse's inside, other maps and
  seasons and "Glimpse art off" keep the painted crops and the placeholder bin. Look
  only: no rule, map or collision changed. Tests: `tests/croplook.test.ts` (every crop has
  a set and a colour, the stage keys and the wet sown stage, the ramp's order and middle,
  the mask's steps). Review: `art-source/build/review/look-crops-sheet.png`
  (git-ignored): before and after of a bed of nine crops (tomato, cauliflower, corn,
  pumpkin, tulip above parsnip, potato, beet, radish), the four stages dry and then
  watered, and of the bin by the yard, with 2x crops of the bed and the bin, from
  `LOOK_CROPS=1 LOOK_TAG=look-crops-after node scripts/playtest/look-grass.mjs` (the
  before shots with the crops sheet moved aside; 0 console errors). Weak spots:
  - Every leaf crop reads as the same teal plant with coloured bobbles, so ripe tomato,
    pumpkin and tulip differ only in colour and corn or wheat do not read as tall stalks;
    the painted placeholders had more character per crop (own art per crop later).
  - The ripe fruits are 2 by 2: at zoom 1 they read as dots, and pale colours
    (cauliflower, garlic, parsnip) show little against the teal.
  - The root set's stems stay violet for every root crop, a beet's colouring on a
    parsnip or a potato; only the root takes the crop's colour.
  - The pictures are 24 rows tall, so in a dense bed a ripe root is half hidden by the
    leaves of the row in front.
  - The sprout to growing steps are small at the leaf set's stage 1 (two leaves), and the
    sown stage's mounds are faint on wet soil.
  - The bin's "Shipping Bin" name tag sits over the yard wall at zoom 2 (UI, not art);
    the bin has no shadow or lid state when goods are in it.
- **Step 11.5, ponds, second pass (2026-12-02).** Outlines that do not read as a cross or
  an octagon, and lily pads that do not read as dots, as ruled.
  - **Outlines:** `scripts/drafts/farm-ponds-2.mjs` (one-off, run once on the step 10.4
    map) reshapes both ponds, with step 10.4's rules kept (water only on grass or old
    water with nothing on it, not beside earth or path, clear of every marker and the ring
    round an entry, exit, service or zone; every water tile in a 2 by 2 block, no holes;
    farmland stays 3,448, the tillable tiles a pond takes given back from its freed ones).
    The large pond is seeded (seed 11): a polar outline over an ellipse of the old
    proportions, bent by harmonics k = 1 (a fat end and a narrow end), 2 and 3 (lobes and
    a bay) and a little k = 4, grown to the old area. Now 140 tiles in 29..44 by 49..61
    (was 140 in 29..44 by 48..60): a north west lobe, a bay in the north shore, an east
    shoulder and a narrowing south end; it now reaches row 61, one row of grass above the
    south woods. The small pond is drawn by hand (`HAND` in the script): about 180 seeded
    outlines were tried and scored by the dual grid's own piece choice; at 30 tiles none
    read as more than a cross, a flag or a pentagon. It is a bean wider to the east with
    a two tile bay in its south shore and a narrow tongue under the east lobe, 30 tiles in
    69..76 by 19..24 (was 69..75 by 19..24), taking 5 tillable tiles and giving 5 back.
    No marker moved: the fish pond stages (`farm-pond-product`, `farm-pond-quest`) use a
    built fish pond at 50,18, away from both, and fishing faces any water tile.
  - **Lily pads:** five new pictures, seeded once by
    `art-source/objects/legacy/lily-seed.py` on the leaf ramp: a notched round leaf seen
    from a little above (rim, shaded half, lit upper left, glint, a vein, a water shade
    row under it), large, medium and small, a large one with a flower (linen petals, a
    bloom middle) and a medium one with a bud. `npm run art:export` writes them to a sheet
    of their own, `art/objects/lilies-spring` (`lily-spring-<a..e>`, anchored at the
    leaf's middle); the other sheets are byte identical. `src/core/lilypads.ts` (pure)
    places them: a cluster on a deep tile (water on all eight sides) where the variant
    hash picks one in 7, at least 4 tiles from the next; a pond with deep water and no
    cluster gets one on its deep tile nearest its middle; two to four pads per cluster at
    small offsets, each on deep water, the first never the smallest, neighbours never the
    same picture, at most one flowering pad. The ground painter (`paintGround` in
    `src/scenes/art-terrain.ts`) draws them over the water and, when the lily sheet is
    there, leaves out the water sheet's `full-v3` (the old lily stamp). Today: 11 pads in
    4 clusters on the large pond, 1 on the small one.
  Tests: `tests/lilypads.test.ts` (same pads every time, only on deep water, a few
  clusters, a small pond gets one, none without deep water, draw order, both farm ponds).
  Pond playtest (`scripts/playtest/pond.mjs`): no findings. Review:
  `art-source/build/review/look-ponds2-sheet.png` (git-ignored): both ponds whole at zoom 1
  and a 2x crop of pads on the large pond, before and after, from
  `LOOK_PONDS2=1 LOOK_TAG=look-ponds2-after node scripts/playtest/look-grass.mjs` (the
  before shots with the step 10.4 map; 0 console errors). Weak spots:
  - The outlines are still made of square steps and short dual grid diagonals, so at zoom 1
    both ponds read as blocky rather than curved; a free curve needs the painter change
    noted at step 10.4 (px's field rule).
  - The small pond's cluster lost its second pad (its offset fell off the three deep
    tiles), so it shows one lone pad; trying the mirrored offset would keep two.
  - The large pond's north bay is a square notch, and its south end now runs to one row
    above the woods, so the bank there sits right under the tree line.
  - Pads are still look only (no bob, step 11.7) and some clusters sit near the middle of
    the pond only; none hug a shore, as real lilies tend to.
- **Step 11.6, meadows and lawns (2026-12-02).** Seeded meadow patches and softer sunlit
  lawns, as ruled. A game layer over the px port: `grasstones.ts` still draws what px
  draws and its pins hold unchanged (only `mixMask` is now exported); the new pure module
  `src/core/meadows.ts` works on its output.
  - **Patches** (`meadowPatches`): seeded by the map id. One patch per 210 grass tiles,
    split 40% edge (grass within 2 tiles of the edge woods, a wall, the cliff or the map
    edge), 20% pond (within 2 of water), 27% tree (within 1 of a tree marker) and 13%
    open grass (the rest, off the farmland where there is any); each a grass cell of its
    kind picked by the seeded generator, radius 3 to 5.5 tiles, kept apart from the
    others. On the standard farm: 16 patches (7 edge, 3 pond, 4 tree, 2 open) over 526
    of the 3,335 open grass tiles (16%).
  - **Density** (`meadowDensity`): per tile, 1 at a patch's middle falling straight to 0
    at its rim, the rim bent in and out by 30% by a smooth noise so a patch is irregular;
    0 off the grass (paths, earth, water, the woods, walls); times 0.6 on farmland, so
    the fuller meadows sit off the field.
  - **Flowers** (`meadowDecor`): px's clumps (`grassDecor`) kept inside a patch and
    outside one with a 6% chance, the rare stray; then the meadow's own clumps on an 8 px
    grid, kept with 1.5 times the density (capped at 1), picked, flipped and placed as px
    does (salt map id + ':meadow'), at least px's 5 px inside the grass, overlapping
    another clump by at most 2 px. Drawn top to bottom. On the farm: 744 clumps, 711 in
    the meadows and 33 strays (px alone placed 584 over all grass).
  - **Lawns** (`softenSunlit`): of px's sunlit pixels only a clumped 45% stay (the mix
    pattern, seeded by map id + ':lawn'), a part step up as the shade is a part step
    down; the shade is untouched. The live soil layer's fringe uses the same zones.
  The painter (`paintGrassTones` in `src/scenes/art-terrain.ts`) reads the meadow map
  from the farm (`meadowMapOf`: the objects layer's woods and walls, the water, the tree
  markers, the soil flag). Tilled beds cover the ground as before, so a bed hoed in a
  meadow hides its flowers. Look only: no rule, map or collision changed. Tests:
  `tests/meadows.test.ts` (same patches every time, the kinds' split, density 0 off the
  grass and highest in the middle, a meadow share of 10 to 35%, strays rare, the clumps
  on grass and denser in the middle than at the rim, the sunlit share kept and the shade
  as px). Review: `art-source/build/review/look-meadows-sheet.png` (git-ignored), before
  and after: a meadow by the west edge, on the large pond's north shore, in the pine
  stand, in open grass, plain grass with a stray, and a sunlit lawn mid-farm at zoom 1,
  from `LOOK_MEADOWS=1 LOOK_TAG=look-meadows-after node scripts/playtest/look-grass.mjs`
  (the before shots with the previous painter checked out; 0 console errors). Weak spots:
  - The meadows are white and yellow dots of the same six stamps as before, only
    gathered; a meadow has no taller grass or tone of its own, so at zoom 1 it reads as
    speckle rather than a flowery patch.
  - Picks are by kind only: "open" landed one patch in the north west corner by the
    cliff and one by the large pond's west shore, and the tree patches are mostly in the
    pine stand, so the scattered field trees have none.
  - A patch's rim is soft (density falls to 0), so the outline reads as a thinning, not
    an edge; with few patches some views show no meadow at all.
  - Flowers still sit under clutter and stumps alike, and the debris trees on farmland
    count as trees, so a patch can sit on land the player clears and tills.
  - The woods floor and the faded tree picture still take no zones (as at step 10.2).
- **Step 11.7a, touch (2026-12-02).** Part A of item 7, as ruled: weeds, tall grass and
  bushes rustle when the player walks through or into them, and a tree shakes when the
  player walks under it or chops it. Look only: no rule, map, collision or save changed.
  - **Curve** (`wobbleOffset` in the new pure module `src/core/touchmotion.ts`): a
    sideways offset of the sprite's top part, a sine under an envelope
    `(1 - t / length) ^ 1.5`, so it starts at rest, decays and meets the rest pose at its
    end, drawn in whole pixels (`wobblePixels`). It swings first the way the player walks
    (left or right). Numbers (placeholders): 2 px swings; weeds, tall grass and bushes
    350 ms, 5 swings a second; trees 500 ms, 4 a second. Rounded, a swing shows as 1 or 2
    px for about the first half of it.
  - **Split** (`splitRow`): while it wobbles a sprite draws in two parts, its bottom rows
    staying put and its top rows moving: a tree's top 60% (the canopy) over its trunk, so the
    trunk base never moves; a weed's or bush's top 60% of its painted rows (counted from
    its first painted row, as a weed's frame is mostly air) over its foot. In the scene
    the image is cropped to the bottom part and a cropped copy draws the top part; both
    go back to one whole picture when the wobble ends.
  - **Trigger** (`TouchTracker`): fed each frame with the keys the player touches, it
    fires only on entry, so standing still does not retrigger and stepping off and back
    on does. Touched keys: the weed or tall grass on the feet tile; a bush (a young tree
    at stage 2 to 4, or a tea bush) on the faced tile while walking towards it (bushes
    block, so the player brushes them); every tree whose canopy is faded over the
    player (the fade lookup of `src/scenes/canopy.ts`, the farm's trees and the edge
    woods). A chop hit with the axe starts the tree's (or tea bush's) shake directly.
  - **Scene** (`src/scenes/touch.ts`, `TouchMotion`): sprites register by a stable key
    (`w:x,y`, `g:x,y`, `t:x,y`, `b:x,y`, `wood:x,y`) in `drawWorld`, `drawSoil` and the
    map load, so a wobble carries on over a redraw; each frame only the sprites with a
    live wobble are moved (`Wobbles.step`), and a finished one is set back to rest. The
    hook is one offset per sprite, so the later wind sway can add its own. Only on a farm map with the
    glimpse art on (spring); other seasons, maps and "Glimpse art off" are unchanged.
    Local player only. The game has no reduced motion option, so none is read.
  Tests: `tests/touchmotion.test.ts` (12: the curve starts at 0, moves, ends at its length
  and stays under its envelope, near 0 at the end; swings with the walk; whole pixels, 2
  at most; the trunk base row stays in the part that does not move; the split counts
  from the first painted row and leaves a row in each part; entry only, and again after
  stepping off; wobbles end once and then cost nothing; a retouch restarts). Review:
  `art-source/build/review/look-touch-sheet.png` (git-ignored), frames at 0, 80, 160,
  240 and 320 ms on a frozen clock (`touch.frozenAt`) of a weed rustle, a young tree
  rustle, a chop shake and the shake of a tree faded over the player, zoom 2 crops shown
  at twice their size, from `LOOK_TOUCH=1 LOOK_TAG=look-touch node
  scripts/playtest/look-grass.mjs`; it also checks the real triggers (feet on a weed,
  feet under a big tree, both fire) and that the weed, bush and chopped tree stay opaque in
  every frame: of the sprite's inside at rest (where it covers the ground, 4 screen px in
  from its sides), each frame must cover at least 97% (weed and bush 100%, the tree 98%);
  a miss counts as a console error (0 console errors).
  - **Fix after review (2026-12-02).** The first build turned the whole sprite about its
    base. In the depth sorted world a turned tree drew with holes (the canopy partly gone,
    the stones and trees behind showing through, at 80 and 160 ms in the chop row), while
    the same turned picture drew whole on its own at the top depth. A plain `setAngle` on a
    world tree, with no touch or fade code, showed it too, so the cause is likely in the
    renderer (Phaser 4.2.1), not in the fade layer. The split in whole pixels replaced the
    turn, and the fade layer's redraw for a shaking tree went with it. Weak spots:
  - The split is a straight cut: at a 2 px swing the canopy slides over the trunk at the
    cut row and a stray pixel or a step can show there; the motion reads as a slide, not
    a bend.
  - A faded tree (the player under it) does not visibly shake: the fade picture is
    stamped from the whole texture and is not redrawn for the shake.
  - The bush is the young tree placeholder and the tea bush is a tinted fruit tree; no
    bush art is drawn yet. Hedgerows (step 11.3) do not rustle.
  - The farm's tall grass (the scythe's grass tiles) is still the placeholder mark; it
    rustles, but it is not in the review sheet.
  - The turn's holes were not pinned down inside Phaser; any later sway that turns a
    sprite should be checked in the world, not alone.
- **Step 11.7b, ambient movement (2026-12-02).** Part B of item 7, as ruled: water
  shimmer, wind sway in gusts, butterflies and birds. Look only: no rule, map, collision or
  save changed; birds and butterflies have no items, do not block and cannot be clicked.
  Only on a farm map in spring with the glimpse art on (the ground painter leaves the
  sources only there); other seasons, maps and "Glimpse art off" are unchanged. Pure rules
  in the new module `src/core/ambient.ts`, seeded by the map id, every one a function of a
  clock in ms; nothing turns, every offset is whole pixels.
  - **Water:** the lily pads are now sprites just over the ground layer instead of pixels
    in its canvas (`drawLilies` in `src/scenes/art-terrain.ts`), so they can move. Each
    bobs a pixel up for half of a slow 3 to 4.5 s period, its own phase (`padBob`).
    Glints (`glintSpots`, `glintFrame`): on open water tiles (water on all four sides), a
    seeded one in 4, at a seeded pixel, kept 8 px clear of a pad's middle; each shows for
    450 to 850 ms of a 2.6 to 5.2 s period, a single pixel rising, a 3 px streak (`water 6`,
    `water 7`) for the middle half, a pixel falling. Today: 27 glints and 12 pads.
  - **Wind** (`WindField`): a gust is a band 80 px either side of its front, slanted 0.35 px
    of x per px of y, crossing the whole farm at 170 px a second, west to east or east to
    west (seeded per gust); the calm between two gusts is 7 to 21 s (on the farm a gust
    takes about 10 s to cross the map, about 5 s to cross a zoom 2 screen). In the band a
    canopy leans the gust's way up to 2 px and a weed, tall grass or bush 1 px, a smooth
    bump with a small flutter, rounded. It shares 11.7a's hook: `TouchMotion.update` adds
    the lean to any wobble on the same split sprite (`combinedOffset`, capped at 3 px
    either way), so a touch during a gust adds rather than fights. Cost: in the calm with
    no wobble `update` returns at once; in a gust it loops the registered sprites (641 on
    the farm on day 1) but only those in the camera view (plus a margin) are leaned, a
    sprite is split only while its offset is not 0, and its top part moves only when the
    whole pixel value changes. At most 39 to 42 sprites were split at once in the look.
    "Grass tufts" here are the registered weeds and tall grass; the wildflower clumps and
    grass tones are baked into the ground canvas and do not sway.
  - **Butterflies** (`butterflies`, `butterflyAt`): 5 a farm, one each over a seeded
    meadow patch (`src/core/meadows.ts`), pond and open patches first, then tree patches,
    edge patches last (the woods and canopies hide a butterfly). Each wanders on two slow
    sines each way (5 to 11 s) under 60% of its patch's radius, with a 1 px flutter and a
    two frame flap (110 to 150 ms). Out from 07:00 to 18:00. Placeholder art drawn in code
    (`src/scenes/ambient.ts`): 5 by 3 px, yellow (`wall 5`) or pale (`stone 4`).
  - **Birds** (`Birds`, `perchSpots`): 4 birds on 10 seeded perches (open grass off the
    farmland, at least 4 tiles apart). A perched bird pecks now and then; when the player
    comes within 3 tiles it flies away from the player and up the screen at 160 px a
    second for 3 s (off a zoom 2 screen), stays away 8 to 16 s (seeded), then lands over
    1.8 s on a free perch at least 6 tiles from the player (tries again in 2 s if none);
    a landing bird the player walks up to flees again. Out from 06:00 to 20:00. Flying
    birds draw over the canopies. Placeholder art drawn in code: a 5 by 4 px sitting and
    pecking bird and a 7 by 3 px two frame flight (`bark` ramp, a `wall 4` beak).
  - **Scene:** `Ambient` (`src/scenes/ambient.ts`) is loaded on each map load with the
    painter's sources and stepped each frame from `touchUpdate`; it sets a sprite only
    when its frame or offset changes. The butterflies and birds are made on its first
    update (at map load the interface camera they must stay off does not exist yet). Look
    scripts freeze its clock with `ambient.frozenAt`, the wind with `touch.frozenAt`.
  Tests: `tests/ambient.test.ts` (16: the wind the same every time, whole pixels, at most
  2 and 1, calm spells of at least 7 s and nothing moving in them, a gust reaching the
  west before the east, the combined offset capped; glints only on open water, none
  without water or on a pad, slow and mostly off; pads bob 1 px on their own phases;
  butterflies a few, inside their meadow, flapping, by day only; perches seeded and
  allowed; birds sit while the player is far, flee away and up, leave, come back to a
  perch at least 6 tiles off, never two on one perch; the same clock and path give the
  same birds). Review: `art-source/build/review/look-ambient-sheet.png` (git-ignored),
  zoom 2 crops shown at twice their size on a frozen clock: a pond at 0 to 3000 ms, a lone
  oak and a weed in the calm and at each change of their lean through a gust, a butterfly
  over its meadow at 0 to 2000 ms, and a bird perched, 100, 400 and 900 ms after the player
  walks up, gone, landing and landed, from `LOOK_AMBIENT=1 LOOK_TAG=look-ambient node
  scripts/playtest/look-grass.mjs`. It checks the swaying oak and weed stay opaque as the
  touch check does (oak 97.5 to 100% in every frame, weed 100%) and that the bird flees
  and lands again (0 console errors). The opacity check hides the sprite on every frame
  for its background shot, since a world redraw on a clock tick makes a new sprite.
  Weak spots:
  - The butterflies and the bird are a few pixels: at zoom 2 a bird reads as a speck and a
    yellow butterfly is lost in a yellow meadow. Drawn art (note 115 order) would fix both.
  - Butterflies are sorted by a ground point under them, so one over a tree patch still
    slips under a canopy at times; birds perch only on open grass, never on a tree, a
    fence or the cottage.
  - The sway is 11.7a's straight cut: at 2 px the canopy slides over the trunk at the
    cut row (cover dips to 97.5%), a slide, not a bend. A faded tree does not sway.
  - The wildflowers and the woods floor do not sway (baked into the ground canvas); only
    the registered weeds, tall grass, bushes and trees do.
  - Glints and pads draw just over the ground layer, so a pad near a bank could cover a
    lip pixel; today all pads sit on deep water.
  - The day hours are fixed (butterflies 07:00 to 18:00, birds 06:00 to 20:00) and do not
    follow weather (no rain check) or season, as only spring has the art.
- **Step 11.8a, small fixes (2026-12-02).** Part A of item 8, as ruled: no yard wall,
  weeds, boulders, twigs, wet and dry soil, and the mailbox. Look only: no rule, map,
  collision or save changed (the wall had no collision). Only on a farm map in spring with
  the glimpse art on; other seasons, maps and "Glimpse art off" keep the placeholders.
  - **No yard wall:** `farmBoundaries` (`src/core/boundaries.ts`) no longer places the
    wall, its side runs or the gate; the wall keys left `BoundaryArt`, and `Boundaries.yard`
    became `fence` (`FenceSpan`, the end posts' columns and the row). The fence behind the
    house keeps its 12 posts on the cliff's foot row (x 57 to 68, row 3, from one column
    west of the house's footprint to two east), now ending in a post at each end: 11 rails
    between posts instead of 13 running on to the side walls. The hedgerows by the south
    exit are unchanged. The wall pictures stay in `art/objects/boundary-spring`.
  - **Weeds:** `weed-c`'s blade fill moves two `leaf` steps up (L1, L2 to L3, L4) and its
    lone strands from the outline tone to L2 (outline share 59 to 43%), so it sits with the
    dock, thistle and bindweed.
  - **Boulders:** two new pictures, `boulder-big-a` (26 by 21) and `boulder-big-b` (27 by
    21), replace `rock` and `boulder` (18 by 14, 22 by 17) under the same keys
    (`rock-boulder-spring-a`, `-b`): about twice a stone's width (11 to 14). Not the full
    2 by 2 (32 px) the brief asked for: a boulder is still one stone tile in the rules
    (step 10.6; only large stumps went 2 by 2 at 10.7), and on the farm its 11 boulders
    have 17 stones beside them and 9 above, which a 32 px picture would hide. At 26 by 21
    it spills about 5 px onto each neighbour.
  - **Twigs:** four new pictures, `twig-a` (a stick with a fork), `-b` (two crossed),
    `-c` (a bent stick with a dry leaf) and `-d` (a bundle of three), 11 to 13 by 7 to 10,
    on `bark` lit steps 4 to 6 with a step 1 underside and no outline (a two pixel stick
    outlined was all outline). `twigLookKey` (`src/core/clutterlook.ts`) picks one by
    `variantHash` of the tile, its own salt, and the painter nudges it as stones and weeds.
  - **Wet and dry soil:** the `home` variant's `wet` ramp drops to values 12, 18, 22, 25,
    29 (was 17, 25, 29, 32, 36), saturation 54 to 60: the bulk wet step 2 at 22 against
    dry soil 2 at 40 (was 29). Re-exported: the wet ground, its lip and the wet sown stages
    (`crop-0-wet`, `root-0-wet`). The palette lock is unchanged (variants are drafts).
    Lifted again on 2026-12-25 to values 17, 24, 28, 32, 38, less red (note 146 G18).
  - **Mailbox:** two new pictures, `mailbox` and `mailbox-flag` (15 by 22): a timber post
    box on a post on `siding` as the bin and the cottage's boards, a `stone` iron band, a
    dark slot, and a `paint` flag down by the box or up on its arm while mail waits.
    `drawMailbox` draws it as a depth sorted sprite on the mailbox tile (68, 13), bottom
    centre (`mailboxLookKey`); the service, its tile and the guests' cabin mailboxes are
    as before.
  - All new sources were seeded once by `art-source/objects/legacy/fixes-seed.py` (the
    PNGs are the source from then on); `npm run art:export` adds `twig-spring-<a..d>`,
    `mailbox-spring` and `mailbox-spring-flag` to `art/objects/objects-spring` (19 keys,
    the 32 by 28 cell unchanged).
  Tests: `tests/boundaries.test.ts` (4: no wall pieces and nothing on the yard's rows, the
  fence's span, posts and rails on blocked cliff tiles, the hedges, no fence without a
  house or cliff) and `tests/clutterlook.test.ts` (8, two new: a twig picture stable and
  every one used, not following the weed's; every twig, boulder and mailbox key in the
  exported sheet's names). Review: `art-source/build/review/look-fixes-sheet.png`
  (git-ignored), zoom 2 crops shown at 1x, before and after: the yard, weeds round a
  `weed-c`, a boulder among stones, twigs in the open, a bed of nine crops dry (west) and
  watered (east), and the mailbox by the bin, from `LOOK_FIXES=1 LOOK_TAG=look-fixes-after
  LOOK_BEFORE=look-fixes-before node scripts/playtest/look-grass.mjs` (the before run
  with `BASE_URL` on a second dev server of the commit before; 0 console errors). Weak
  spots:
  - The boulders spill onto the stones round them, so a stone beside one is partly
    covered; a real 2 by 2 boulder needs a rule and map change (four blocked tiles).
  - Structure pass only: the twigs are small at zoom 1, `twig-d` reads as stripes more
    than a bundle, and the boulder lumps share one ball shading.
  - The mailbox's flag is on the muted `paint` ramp and reads as a dull red even when up;
    no name plate and no shadow. Its tile is two rows below the house's foot, so it reads
    by the bin on the road more than at the cottage.
  - The wet beds are now near the dark leaf steps, so dark leaf crops (kale, the leaf
    set's sprout) lose a little edge on watered soil; the dry and wet sides still split
    clearly.
- **Step 11.8b, deeper edge woods (2026-12-02).** Part B of item 8, as ruled: the side
  woods show as more than a thin strip, and the south row is no longer under the toolbar.
  Look and camera only: no rule, map, collision or save changed; the farmland count is
  untouched (no map edit). Only on a farm map in spring with the glimpse art on; other
  maps, seasons and "Glimpse art off" keep the camera and art they had.
  - **Why (found):** the farm map is 80 by 65 tiles (1280 by 1040 px). Its edge woods
    (tile id 6) are 2 columns deep at each side (x 0, 1 and 78, 79, rows 4 to 64) and 2
    rows deep at the south (rows 63, 64, open at the exit, x 44 to 48); the cliff band is
    rows 0 to 3. `layoutView` (`src/scenes/FarmScene.ts`) set the camera bounds with
    `cameraBounds` (`src/core/view.ts`) to the map's built rect, so at its extreme
    scroll the camera stopped at the map edge: 2 tiles of woods at the sides, the cliff
    band's top cut at row 0 (the band's own canopies cut with it). The desktop toolbar
    covers `slot + 8` HUD units at the window's foot: big slots at UI 100% are 72 px, so
    at zoom 2 (1280 by 800, as the look scripts) 36 world px, 2.25 tiles, covered the
    two south wood rows and part of the last walkable row (62); at zoom 1 (640 by 400
    at 75%, small slots) 52 world px, 3.25 tiles, so row 62 sat fully under the bar
    (before: camera bounds 0, 0, 1280, 1040 at both). On touch (the SM-T500) the toolbar
    is the column down the left and the camera is already set beside it (`insetLeft`),
    so nothing sits under it at the foot; the tablet was not emulated (by the code).
  - **Fix:** woods drawn past the map edge and a camera let into them.
    `WOOD_MARGIN` (`src/core/edgewoods.ts`) is 6 cells at each side, 3 over the cliff and
    12 under the south woods. `marginCells` gives each margin cell the border cell it
    continues (`marginSource`, the nearest map cell): wood where that cell is wood or
    wall, otherwise open; on the farm the open ones are the Forest gap over the top, the
    south exit below (x 44 to 48) and the road east to the Village Green (rows 12 to 16).
    `marginWoodTrees` runs `pickWoodTrees` on the map grown by the margin, the map's
    solid cells counting as wood, so the margin beside the woods and the cliff is inner
    wood (no second edge line at the seam), and keeps only the trees in the margin.
    `paintMargin` (`src/scenes/art-terrain.ts`, from `paintWoods`) paints one canvas
    under the map layers: the step 4 woodland floor, shaded, on the wood cells and the
    full path piece on the open ones; side and south trees are depth sorted sprites as
    the edge woods (they fade and shake the same); the trees over the cliff are drawn
    under the map layers, moved down by the margin's depth, so the band hides their
    trunks and only their canopies rise over its top. It records the margin on the
    scene (`woodMarginOf`). `layoutView` then grows the bounds by `marginPad`
    (`view.ts`): the drawn sides and top, and at the bottom `SOUTH_VIEW_ROWS` (4) rows
    plus the toolbar's height in world px (`barInsetH(slot)` times the UI scale over the
    zoom, 0 on touch), never past the 12 drawn rows, by `padRect`. After: bounds -96,
    -48, 1472, 1188 at zoom 2 and 1472, 1204 at zoom 1: 8 tiles of woods at a side at
    the extreme scroll, 3 rows of canopies over the cliff, and the south woods (6 rows
    with the margin) above the bar. Shared code: `cameraBounds` is unchanged and
    `marginPad` applies only where a margin was drawn, so other maps and the heart event
    stage keep their camera. The player cannot walk past the map edge: collision and
    exits are as before, and nothing new stands inside the farm.
  Tests: `tests/edgewoods.test.ts` (5 new: every margin cell once and none on the map,
  wood beside woods and cliff and open at the three paths, the source cell, trees only on
  margin wood cells and stable, two cells apart) and `tests/view.test.ts` (4 new:
  `padRect`, `barInsetH`, the farm's bounds at zoom 2, the pad stopping at the drawn
  rows under a tall bar). Review: `art-source/build/review/look-edges-sheet.png`
  (git-ignored), before and after whole window shots with the toolbar at zoom 2 (shown
  at half size) and zoom 1, the player at the west edge, the east edge, the east road,
  the south row, the south exit and under the cliff, from `LOOK_EDGES=1
  LOOK_TAG=look-edges-after LOOK_BEFORE=look-edges-before node
  scripts/playtest/look-grass.mjs` (the before run with `src/` stashed on the same dev
  server; 0 console errors). Weak spots:
  - Over the cliff the band's own canopies are still cut at row 0 (its canvas starts
    there), so a straight line shows where they meet the margin's canopies; letting the
    cliff painter draw its woods into the margin canvas would remove it.
  - The paths into the margin are the full path piece with straight sides, no dual grid
    edge pieces, so they end square against the woodland floor.
  - At a zoom out wider than the map plus its margin (the overview, about zoom 0.77)
    black still shows past the drawn woods.
  - Other outdoor maps keep the toolbar over their south row; the bar room is only given
    where woods are drawn past the edge.
- **Step 12.5, name tags (2026-12-02).** Item 5, as ruled (owner, 2026-12-02: drop
  object tags, keep exits; then only where the new art is drawn): where the new art
  draws, it names its objects, so their tags no longer cover it. Look only: no rule, map, collision or save changed. Only on a farm
  map in spring with the glimpse art on (`glimpseArtOn`, `src/scenes/farm-draw.ts`, the
  rule the clutter pictures use); other maps, seasons and "Glimpse art off" keep every
  tag where and as it was.
  - **Drawn object tags hidden:** a door or counter drawn in the new art keeps no tag
    (coordinator fix the same day: drop tags only where the new art is drawn). The list
    is `GLIMPSE_ART` in `src/core/nametags.ts` (`hasGlimpseArt`), one line per object so
    a later art step moves an object over in one line: the House (cottage, step 7), the
    Greenhouse (step 11.1), the Farm Cave (step 11.2), the Shipping Bin (step 11.4) and
    the Mailbox (step 11.8a). Their tags are made at alpha 0 and stay in the scene,
    because probes read the scene's texts (`play.mjs`, `save.mjs`, `touch.mjs`,
    `scripts/wiki/shots.mjs`); none reads these tags by name.
  - **Placeholder object tags stay:** objects still drawn as placeholders keep their tag,
    look and place as before: the Ancestors' Shrine (grey block and posts, note 83), the
    Furnace (iron block), the Coop and Barn (blocks, note 23), the Cart and guests'
    cabins (checked in `farm-draw.ts`: none has glimpse art).
  - **Exit tags near only:** an exit whose area touches the map's border (`isEdgeExit`:
    Forest, Hearthwell, River delta on the farm) and the festival's ways (`festival`,
    `festival-leave`: Village Green) fade in over 200 ms while the feet are 3 tiles or
    fewer from the exit's area (`tileGap`, the larger of across and down) and out again.
    An edge exit's tag moves from the exit's top edge to the middle of its area
    (`edgeTagAnchor`), so it sits on the path at the map's edge; the Village Green tag
    stays on its tile. The rule is `tagMode`, `tagWanted` and `fadeAlpha` in
    `src/core/nametags.ts`; `FarmScene.fadeLabels` runs it each frame. Touch and mouse
    alike: no hover rule.
  - `mergeTags` (`src/core/labels.ts`) now uses `mergeGroups`, the same groups as
    indexes, so a merged tag knows the tiles of every object it names.
  Tests: `tests/nametags.test.ts` (9: the mode per map and tag, the glimpse art list,
  the near distance, the gap, edge exits, the festival's ways, the edge anchor, the fade, `mergeGroups`), and
  `tests/labels.test.ts` unchanged and passing. Review:
  `art-source/build/review/look-tags-sheet.png` (git-ignored), zoom 2 crops shown at 1x
  and one zoom 1 crop at 2x: before, after with the player far, after with the player
  near, for the bin and mailbox, the cottage door, the cave, the shrine, the greenhouse,
  the east road exit, the south exit and the Forest exit, from `LOOK_TAGS=1
  LOOK_TAG=look-tags-after LOOK_BEFORE=look-tags-before node
  scripts/playtest/look-grass.mjs` (the before run with `src/` stashed on the same dev
  server; 0 console errors). Weak spots:
  - The shrine's two tags (its five tiles merge into two) still stack over its stands,
    as before; they go when the shrine gets its art and joins `GLIMPSE_ART`.
  - The Hearthwell exit's area is 5 rows (12 to 16) and the road only 2 (13, 14), so its
    tag in the middle of the area sits on the road's south half, by the woods.
  - The River delta tag sits on row 64, the last row; it shows over the drawn margin's
    path below the toolbar room 11.8b made, but on touch it was not checked.
- **Step 12.1, meadows, second pass, and 12.23, meadow flower sway (2026-12-02).** As
  ruled: a patch has taller grass tufts, a ground tone of its own and more kinds of
  flower, so a meadow reads as a flowery patch at zoom 1; and the flowers sway in a gust.
  Look only: no rule, map, collision or save changed. 11.6's patch placement
  (`meadowPatches`, `meadowDensity`) and the px port in `grasstones.ts` are unchanged
  (its pins hold; px's clumps still pick among the rules' six stamps only).
  - **New stamps** (indexed sources in `art-source/stamps/`, listed with their weights in
    the new `art-source/terrain/meadow-stamps.json`, a game layer beside the rules'
    `decor`): four tufts on the meadow ramp (`tuft-a` to `tuft-d`, 4 by 5 to 7 by 8, a
    dark `I1` foot and `I4` to `I7` blade tips, `tuft-b` with a pale seed head) and seven
    flowers (`flowers-poppy`, `cloth` with a dark eye; `-clover`, `root`; `-daisy`,
    `linen` with a `bloom` eye; `-umbel`, a 7 by 9 white cow parsley head; `-buttercup`,
    `bloom` on tall stems; `-speedwell`, pale `glass`; `-hawkweed`, `wall` orange),
    3 by 4 to 7 by 9. `npm run art:export` writes them as `ground-meadow-spring` (11
    keys, each its own size in `sizes`); the six old flowers stay in the decor sheet.
  - **Tone** (`meadowZones`, zone `ZONE_MEADOW`): a grass pixel of a patch takes the
    meadow tone when its density, blended between tile middles, times 2.4 beats a ragged
    noise (value noise at half and a fifth of a tile plus a per pixel jitter, seeded by
    map id + ':meadow-tone'), over any px shade or sunlit there. So the middle is solid,
    the rim ragged, and a patch has an outline rather than 11.6's thinning. The tone is a
    fourth row of `ground-zones-spring` (`-meadow`, the meadow ramp moved by
    `meadow-stamps.json` `tone.shift`, today -1: taller grass shades its own floor); its
    own row so it can be tuned apart from the shade. The live soil fringe tones alike.
  - **Tufts** (`meadowTufts`): one per 5 px square kept with 1.1 times the density
    (capped at 1), at least 3 px inside the grass, none outside a patch, mirrored by the
    hash (salt map id + ':meadow-tuft').
  - **Flowers:** the meadow's own clumps (`meadowDecor`) now pick from all 13 stamps
    (`MEADOW_FLOWERS`, the rules' six first); with the meadow sheet missing they fall
    back to the six. Tufts and flowers are drawn together, sorted by their foot.
  - **Sway (12.23):** the tufts and flowers are no longer baked into the ground canvas.
    They go into 64 px chunks (`swayChunks` in `src/core/ambient.ts`, each picture in the
    chunk under its foot, a 12 px pad for overhangs), two canvases per chunk: the feet
    (the bottom 2 rows of each picture, 1 for a picture 4 rows or less, `swayFeet`) and
    the heads. Both sit just over the ground layer and under the soil layer, so a hoed
    bed still covers them. `Ambient.update` shifts a chunk's head image by the wind's
    grass lean at its middle (`chunkSway`, `WindField.sway`: 0 or 1 px, the gust's way),
    only while a gust blows or a head still leans; nothing turns. On the farm: 104 head
    chunks, at most 7 leaning at once in the look.
  Tests: `tests/meadows.test.ts` (4 new: more than six flowers with the six first and
  sizes varied, the meadow clumps using all 13 and px's only the six, the tone only on
  grass near a patch, over 90% in a patch's middle and 10 to 75% at its rim, every other
  pixel as px, and the tufts inside the patches, on grass, denser in the middle) and
  `tests/ambient.test.ts` (2 new: every picture in one chunk within the pad, fewer chunks
  than pictures; feet still, heads 0 in the calm and at most 1 px the gust's way).
  Review: `art-source/build/review/look-meadows2-sheet.png` (git-ignored), before and
  after at zoom 1 (560 by 340) and zoom 2 (320 by 200 world px) for 11.6's five views
  (west edge, pond north shore, pine stand, open grass, plain grass with a stray), shown
  at 1x, and a gust strip of the pond meadow at zoom 2 shown at 2x (calm, then 400 and
  200 ms before, at, and 200 and 400 ms after the gust's middle), from `LOOK_MEADOWS=1
  LOOK_TAG=look-meadows2-after LOOK_BEFORE=look-meadows2-before node
  scripts/playtest/look-grass.mjs` (the before run on the code before the change, the
  look script's new block already in; 0 console errors). Weak spots:
  - The tone is one step down of the same ramp, so in shade under the pine stand and by
    the edge woods a meadow reads as dark grass more than as a patch; the west edge and
    pine stand views show little meadow at all, as at 11.6 (placement by kind).
  - A whole chunk's heads move together, so a gust's 160 px band shows as 64 px blocks
    shifting; the heads slide 1 px over still feet rather than bend.
  - Flowers and tufts still sit under clutter and stumps alike (as 11.6).
  - `flowers-speedwell` in pale `glass` reads grey at zoom 1; the palette has no
    saturated blue.
- **Step 12.2, crop stages, second pass (2026-12-02).** Item 2 of step 12: two stalk sets
  beside the leaf and root sets, and a dark outline on pale ripe fruit. Look only: no rule,
  map or collision changed. Same scope as step 11.4 (a farm map's outdoor beds in spring,
  glimpse art on).
  - **Two stalk sets, not one:** corn and wheat share no shape (broad arching blades and
    husked cobs against thin stems and seed heads), so the sheet gains a `corn` and a
    `grain` set, `crop-spring-<corn, grain>-<0, 0-wet, 1, 2, 3>` plus their tint masks, in
    `art/objects/crops-spring` (the other pictures and the 16 by 24 cell are unchanged).
    Sources in `art-source/objects/`: `corn-0` to `corn-3`, `grain-0` to `grain-3` and the
    two `-wet` sown pictures, seeded once by `art-source/objects/legacy/stalk-seed.py`
    (the PNGs are the source from then on). Corn: a two pixel stalk with a straw tassel
    and, ripe, two husked cobs whose kernels are on the `root` ramp (the tinted part), so
    corn takes the crop's yellow; stage 1 a two blade tuft, stage 2 a stalk with four
    blades. Grain: three thin stems, stage 1 three blade tips, stage 2 three stems with
    narrow blades, ripe three seed heads on straw (`grain` ramp) stems, the heads on the
    `root` ramp. The sown stage is the root set's ridge for corn (a leaf tip at x 4 and
    12) and three small tips for grain, and its `-wet` picture is the dry one with `soil`
    recoloured to `wet`, as at step 11.8a.
  - **Which set** (`src/core/croplook.ts`): `CropSet` is now `leaf | root | corn | grain`;
    `CORN_CROPS` (corn) and `GRAIN_CROPS` (wheat) sit beside `ROOT_CROPS`, and
    `cropSetOf` picks by crop id as before. The crop data has no other tall grain
    (sunflower and hops stay leaf). `CROP_SETS` lists the four, and `cropLooks`
    (`src/scenes/art-cropstages.ts`) needs every set's stages and masks before the new
    pictures draw. `scripts/art/export_glimpse.py` writes the two sets and `TINTS` gains
    them (both tinted from row 0).
  - **Pale outline:** `ripeRamp` now measures how pale a colour is (`paleness`, from
    lightness 0.55 to 0.85) and deepens the rim step only, by up to 0.1 more of the way to
    the near black (a mid dark, not near black; a first try that also darkened the shade
    to near black made cauliflower read as black and white dice and was softened). Any
    pale colour (cauliflower, garlic, parsnip, melon, hops) gets it, with no list; the
    body steps stay pale and a darker colour is left exactly as it was (tomato's ramp
    unchanged). The leaf set's ripe fruits had a rim on the lower and right sides only,
    so `stalk-seed.py` also patches `crop-3-ripe.png` with the step 0 rim on the top and
    left of each fruit. Corn's cobs are 3 wide.
  Tests: `tests/croplook.test.ts` (7, two new: corn and wheat pick the stalk sets with
  their keys and no crop on two lists; every pale crop's rim is mid dark with pale body
  steps, the rim is under every colour, tomato's and eggplant's ramps are as before). Review:
  `art-source/build/review/look-crops2-sheet.png` (git-ignored): before and after of a
  bed of nine crops (tomato, cauliflower, corn, wheat, pumpkin above parsnip, garlic,
  beet, potato), four stages dry and watered, at zoom 2 and zoom 1 and the two ripe
  columns close, each shown at 2x, from `LOOK_CROPS=1 LOOK_TAG=look-crops2-after
  LOOK_BEFORE=look-crops2-before node scripts/playtest/look-grass.mjs` (the before run
  with `src/` and the crops sheet stashed; 0 console errors). Weak spots:
  - The ripe columns still overlap: each picture is 24 rows on a 16 row tile, so the
    corn's tassel and the wheat's heads sit over the row above and a stalk's blades are
    hidden by the next plant in a dense bed.
  - Ripe wheat is pale (straw stems, cream heads) and reads washed out on dry soil; the
    heads are 2 wide, so at zoom 1 they are a cream smudge, not an ear.
  - Corn's cobs are 3 by 3 pixels of tint and still small against the stalk; its stage 2
    and the leaf set's stage 2 are alike at zoom 1.
  - The wheat's first two stages are thin one pixel lines with no outline, so they are
    low contrast on wet soil.
  - Item 3 of the brief (a neutral green stem for root crops other than beet) is not
    done: the root set's stems are still violet for every root crop.
- **Step 12.3, pond edges (2026-12-02).** Item 3 of step 12: outlines without visible steps
  at zoom 1, and no lone lily pad on the small pond. Look only; no map, rule, collision or
  save changed, so the water tiles, fishing and the can are as before, and the pond area
  is as at step 11.5.
  - **Outline:** the dual grid can only step a pond edge in whole tiles with 45 degree runs
    of 3 or more, so the step 11.5 outlines (2 to 3 tile steps) read as a staircase. No
    map change was needed: `src/core/pondshape.ts` (pure) smooths each pond's tile mask at
    pixel level. A pond's tiles are blown up to pixels, blurred by two passes of a box
    filter 29 px wide (radius 14) and cut at 0.46, so a straight edge stays on the tile
    edge and every stair corner rounds into a curve; the cut sits a little under a half so
    the small lobes shrink less. It also gives each pixel its depth inside the outline
    (chamfer distance, capped at 9) and its distance outside (capped at 4). Area stays
    as it was (the pixels inside the outline over the tile area: 101% for the large pond,
    99.6% for the small one), though a lobe tip loses up to 6 px and a bay gains it.
    `src/scenes/pond-edge.ts` lays the outline over the finished ground in
    `paintGround`: inside it the bank, ink line, foam and shelf are the rows of the water
    sheet's `edge-bottom` piece (row 8 at the outline down to row 15), one row for each
    pixel of depth, the column picked along a diagonal so the dither does not run in lines;
    deeper pixels take the open water pieces (placed a tile wider than the pond so they
    cover its box); outside the outline and over any pond tile, unbroken grass pieces. The
    bank's outer rows are softened: a hash gives the grass 3 pixels in 12 of the first row
    and 1 in 12 of the second, a ragged outer bank. The tile stepped water and lip pieces
    are no longer drawn for a pond (the sheets still supply the colours; no source art or
    export changed). "Glimpse art off", other maps and seasons are unchanged.
  - **Lily pads:** in `src/core/lilypads.ts` a cluster now tries its four offsets and then
    their mirrors, taking the first that land on deep water, up to its two to four; one
    with fewer than two is left out. The small pond's cluster, which lost its second pad at
    step 11.5, now holds 4 (two overlap in the zoom 1 look); the large pond's 11 pads in 4 clusters and their bob (step
    11.7b, the pads are sprites placed by the same function) are unchanged.
  Tests: `tests/pondshape.test.ts` (one shape for each pond, a straight edge on the tile
  edge, a square corner rounded, a 2 by 1 stair with no jump over 2 px, depth and distance
  values, both farm ponds keeping 85 to 115% of their area), and in `tests/lilypads.test.ts`
  no lone pad on the farm and a cluster of 2 to 4 on the small pond. Review:
  `art-source/build/review/look-ponds3-sheet.png` (git-ignored): both ponds whole at zoom 1
  (shown at 2x) and a bank of each at zoom 2, before and after, from
  `LOOK_PONDS3=1 LOOK_BEFORE=<tag> LOOK_TAG=look-ponds3-a node scripts/playtest/look-grass.mjs`
  on a frozen clock (the before shots with `src/` stashed; 0 console errors). Weak spots:
  - The outline is now a soft blob; both ponds lost their sharp bay and tongue (the small
    pond's tongue is a rounded lobe, the large pond's north bay a shallow dip), and the
    outline no longer follows the tile edge exactly (up to about 6 px at a lobe tip), so a
    shore pad or the bobber could sit a few px off the drawn water. Pads stay on deep
    tiles, clear of the bank.
  - The bank is an even 3 px band with only the ragged outer row for lumps; the sheet's
    bank lump and reed variants (`edge-*-v2`, `-v3`) are no longer used on the farm ponds,
    and the water lip's step down under the grass shade is gone, so the bank has no grass
    overhang shadow.
  - The outline is computed for every pond on each map load (two ponds, a few ms); it
    still ends in a hard line at the map edge for a pond that touched it, none does.
  - The south end of the large pond still runs under the tree line (as at step 11.5).
  - Rounding is a look only: an owner who wants the shapes themselves bolder (a real
    bay, a narrow channel) still needs a map change.
- **Step 12.9, tree growth stages and stumps (2026-12-02).** The young stages of the four
  growable trees and the stump a felled birch, pine or yew leaves, in the glimpse art.
  Look only: no rule, map, collision or save changed.
  - **Stages.** The rules keep five stages (`src/core/trees.ts`: 1 a seed in the ground, 2
    and 3 seedlings, 4 a young tree, 5 grown); the four looks map one to one onto 1 to 4:
    seed, sprout, sapling, bush (`YOUNG_LOOKS`, `youngLookOf` and `youngTreeKey` in
    `src/core/treeart.ts`, keys `tree-<art>-<look>-spring`, the art by kind as step 3).
  - **Art.** Structure pass, seeded once by `art-source/objects/legacy/young-trees-seed.py`
    (the PNGs are the source from then on): `objects/young-<art>-<look>.png`, 16 pictures.
    Seeds (12 by 8 to 10) and sprouts (12 to 13 by 12 to 13) sit within their tile, a soil
    mound under each; saplings (16 to 18 by 22 to 26) and bushes (22 to 28 by 32 to 40)
    rise toward the grown tree (48 by 64 to 80). The crowns are built as the grown trees'
    are, small: a mass map of light over a union of lobes, then the grown tree's own leaf
    stamps (`stamps/oak-*`, `birch-*`, `pine-*`, `yew-*`) on a jittered lattice moved by
    their zone, then the outline. Each species carries its grown tree: the oak an acorn,
    two lobed leaves, then a stout `bark` stem under broad lobed clumps; the birch a pale
    catkin, then a slim white `limewash` stem with dark marks (outlined on its shaded side
    only, so it stays white) under a light airy crown whose edge hangs in strands; the pine
    a cone, a seedling starburst of needles, then an orange `roof` stem with near level
    limbs out to flat `needle` pads, lit on top and dark beneath, sky between them; the yew
    a red aril, flat dark sprays, then a short red brown stem under a dense dark mass with
    a few red arils. Stumps: `stump-felled.png` (step 10.7) stays the oak's, and
    `stump-felled-birch` (white bark with dark marks, pale top), `-pine` (fox red bark over
    grey plates at the foot) and `-yew` (red brown bark, a darker heart) are drawn on its
    shape, 16 by 14 (`felledStumpKey`). `stump-large` and the log already covered the large
    stump; the regrowing (chopped) large stump keeps its placeholder.
  - **Sheets.** `npm run art:export` writes `art/trees/young-spring` (28 by 40 cells, each
    picture bottom centre; a sheet of its own so the grown trees' cell stays) and adds the
    three stumps to `art/objects/objects-spring` as `stump-felled-<art>-spring`.
    `art/README.md` lists the new sheet.
  - **Drawing** (`src/scenes/farm-draw.ts`). In spring, when a sheet gave the key, a
    standing young tree draws its look on its tile (`youngLookKey`, the same terms as the
    grown tree, which also draws on any map); from the sprout on it registers with the
    touch motion as a bush, so it rustles when walked into as the placeholder did
    (step 11.7a; the split counts from the first painted row, so the taller pictures need
    nothing new); the sapling and the bush get the stump's foot shadow; the bush, taller
    than the figures, is listed with the canopy fade like a grown tree, so it fades over
    the player behind it (and rustles when it does). A felled tree's stump draws its own
    kind's picture, the oak's if the key is missing. Other seasons and "Glimpse art off"
    keep the placeholders.
  Tests: `tests/treeart.test.ts` (4 new: stages 1 to 4 to the four looks and none for 5 or
  0; young keys by drawn tree; the oak's stump is the first drawn one and the others their
  own; every spring key is in the sheets). Review:
  `art-source/build/review/look-saplings-sheet.png` (git-ignored): a block south west of
  the yard, a row per kind (oak, birch from maple, pine, yew from mahogany), stages 1 to 4
  west to east and a felled stump last, before and after at zoom 2 (shown at 2x) and zoom
  1, then each bush's rustle at 0, 80, 160 and 240 ms on a frozen clock, from
  `LOOK_SAPLINGS=1 LOOK_BEFORE=<tag> LOOK_TAG=look-saplings-after node
  scripts/playtest/look-grass.mjs` (the before shots with `src/` stashed; 0 console
  errors). The run logs the key drawn on each tile (all 20 as planned) and the rustle
  opacity check: pine and yew cover 100% in every frame; the oak (96%) and birch (85% at
  160 ms) are logged, not judged, as their lit leaves are within the helper's colour step
  of the grass (no holes in the strips). Weak spots:
  - Structure pass only: the seeds are a few pixels on a mound (the birch's catkin reads
    as a small twig), and the birch stump, its left edge left white, reads a little soft
    on the path.
  - The bush rustle is the straight cut split of step 11.7a: on the oak and birch the cut
    falls inside the crown, so its upper part slides over the lower.
  - The bush's fade uses the whole picture above its foot (no anchor), so the player
    fades it from up to two tiles behind; the sapling does not fade and can hide a few
    rows of the player's legs.
  - The young trees draw on any map in spring, as the grown tree does; the stumps only on
    farm maps (step 10.7's rule).
  - The regrowing large stump (`stump-cut`) and every other season stay placeholders.
- **Step 12.4, cliff face, and 12.21, cliff seam and path ends (2026-12-02).** Look only:
  no rule, map, collision or save changed; the cliff keeps its height (52 rows), footprint,
  the cave mouth and the Forest gap.
  - **12.4, the face (second pass, after review):** the first redraw read as a tiled
    masonry wall (a 16 column zigzag of joints, same-size light blocks), so `rock` in
    `art-source/objects/legacy/cliff-seed.py` was redrawn again and the eight pieces
    re-seeded with `--force` (lip, ends, cave frame, roots, ledge and crack code as
    before). The face is four beds of different thickness (joints at rows 16, 29 and 37);
    every piece has the same layer tones and flat joint rows at both edges, so any piece
    joins any other, and between the edges a joint drifts by up to 2 px in one broad hump
    (sign, size and place differ per piece, no 16 column beat) and thins out or vanishes
    along stretches. Layers are flat tones (steps 1 and 2, warm brown-grey, close to the old
    face's value) with sparse grain; only the two overhanging beds have a lit top edge and
    a darker underside; vertical fractures are rare (about one piece in three has one, over
    one bed or two). `npm run art:export` rewrote only `art/objects/cliff-spring.png`;
    `px check-all` passes (232 PNGs, 0 failing).
  - **12.21a, the seam:** the cliff painter's canopies were drawn on the band's canvas, cut
    at row 0, so a straight line showed against the margin's woods above. Each tree that
    reaches above row 0 now also gets a sprite of the same picture (same position, same
    mirror) under the map layers (`src/scenes/art-cliff.ts`); the band's opaque floor hides
    the rest, so only the part above row 0 shows and joins the margin woods with no band.
  - **12.21b, path ends:** `paintMargin` (`src/scenes/art-terrain.ts`) no longer lays the
    full path piece on the open margin cells. It places the farm's own path dual grid
    pieces over the map grown by the margin (`placeGround`), so the path's sides and end are
    rounded and ragged against the woodland floor. `pastPathEnd` and `PATH_END_ROWS`
    (`src/core/edgewoods.ts`) make the last two rows of each margin side wood, so each path
    stops two cells short of the drawn edge and the woods (with trees, as `marginWoodTrees`
    gets the same rule) close in. Tests: `tests/edgewoods.test.ts` (2 new: the paths lose
    their last two rows and nothing else changes; trees stable with path ends).
  - **Review:** `art-source/build/review/look-cliff-sheet.png` (git-ignored), before and
    after: the cliff at zoom 1 (west and east), the cave and the Forest gap at zoom 2, the
    cliff top seam at the top scroll limit (zoom 2 and 1), the east road end and the south
    exit, from `LOOK_CLIFF=1 LOOK_TAG=look-cliff-after LOOK_BEFORE=look-cliff-before node
    scripts/playtest/look-grass.mjs` (the before run with the cliff sheet and sources
    stashed; 0 console errors).
  Weak spots:
  - The face is now flat in tone: planes read big, but the sparse grain and few fractures
    make a plain stretch a little empty at zoom 1; a few outcrops or stains would help.
  - The drift is at most 2 px within a 16 column piece, so beds look nearly straight over
    long runs, and the shared bed tones mean a rhythm of the lit bed repeats every few
    pieces (four variants).
  - The Forest gap's top is covered by canopies of the margin trees beside it, so its end
    is hidden rather than shown as an edge; the south exit's end lies below what the
    camera shows (12 rows deep, 4 shown), so only the east road's end is seen as a cap.
- **Step 12.19, trees as two pictures (2026-12-02).** Item 19: a shake or a gust bends a
  tree's canopy over a still trunk instead of sliding the top 60% as one block, and a tree
  faded over the player shows its motion. Look only: no rule, map, collision or save
  changed; nothing turns (step 11.7a), every offset is whole pixels.
  - **Art.** `npm run art:export` adds `art/trees/trees-parts-spring` (`tree_parts` in
    `scripts/art/export_glimpse.py`): `tree-<kind>-grown-spring-trunk` and `-crown` for the
    oak, birch, pine and yew, in the grown trees' 48 by 80 cell and anchor. The crown is the
    full picture where the tree's mass map (`<kind>-mass.png`) is painted; the trunk is the
    full picture elsewhere and the wood layer (`<kind>-wood.png`) under the crown, so a
    bent crown shows its limbs, not a hole. The export refuses to write unless the two over
    each other are the full picture, pixel for pixel. No source PNG changed.
    `art/README.md` lists the sheet; `treePartKeys` in `src/core/treeart.ts` names the keys.
  - **Bend** (`bendBands` in `src/core/touchmotion.ts`): the moving rows split into runs of
    equal offset, the top row the full offset, the bottom row (where the crown meets the
    trunk, or a weed's tips its foot) 0, each row between its height share to the power
    `BEND_POWER` (0.7, so most of a canopy moves and only its lowest rows stay), rounded.
    Neighbouring runs differ by one pixel, so a 2 px swing is three bands (2, 1, 0) and the
    3 px cap four. The curves, timings, the 3 px cap and `combinedOffset` are unchanged.
  - **Scene** (`src/scenes/touch.ts`). A sprite still draws as one picture at rest; only
    while its offset is not 0 (or it wobbles) is it split. A grown tree with both parts in
    the sheets switches its image to the trunk picture and draws its crown as one cropped
    copy per band (rows above and below the crown go with the end bands); any other sprite
    (weeds, tall grass, the 12.9 bush and the placeholders) crops its own picture to the
    rows under the bend and draws the moving bands as copies, the old straight cut's
    replacement. The band copies are pooled and re-cropped only when the whole pixel offset
    changes; at rest the image gets its own picture back and the copies go.
  - **Fade** (`src/scenes/canopy.ts`). `TouchMotion.partsOf` gives a split tree's pieces
    (texture, rows, offset); the fade layer stamps a faded tree's pieces where they draw
    (a rows frame added once on each faded copy) instead of the whole picture, and
    `update` returns the trees whose pieces changed, so `FarmScene` redraws the fade layer
    only when one of those is faded. The layer's bounds widen by the 3 px cap.
  - **Cost.** In the review's gust at zoom 2 over the farm's densest stand: 44 sprites split
    (of 886 registered), drawn as 107 pieces (the old cut: 43 split, 86 pieces); one
    `update` 0.067 ms with the lean holding and 0.214 ms when every call changes it (the
    old cut: 0.044 and 0.141 ms). Nothing is split in the calm, and only sprites in the
    camera view lean, as before.
  Tests: `tests/touchmotion.test.ts` (6 new: the bands cover every row once; top row the
  full offset and bottom row still, both ways; steps of one pixel; one still band at rest;
  most of the rows move at 1 px; nothing for no rows), `tests/treeart.test.ts` (2 new: the
  part keys; every grown tree has both parts in its cell and on its anchor). Review:
  `art-source/build/review/look-trees2-sheet.png` (git-ignored), before and after on a
  frozen clock, zoom 2 crops shown at twice their size: a chop shake (0 to 310 ms) and a
  gust (the calm, then each change of the lean) on an oak, a birch, a pine and a yew (the
  farm has no yew, so an edge wood one in a clump), the oak's shake faded over the player,
  the player in front of the shaking oak's trunk (after only), and the densest stand at
  zoom 1 still and at a 2 px lean, from `LOOK_TREES2=1 LOOK_TAG=look-trees2-after
  LOOK_BEFORE=look-trees2-before node scripts/playtest/look-grass.mjs` (the before run with
  `src/` stashed; 0 console errors). The cover check passes for the oak (97.9% at least),
  pine (99.5%) and yew (99.8%); the birch (96.9%) is logged, not judged, as in step 12.9
  (its lit leaves sit within the helper's colour step of the grass; no holes in the
  strips). The step 11.7a touch look still passes (weed 100%, bush 97.9%, chop 98.2%).
  Weak spots:
  - The pine's pads move off its still limbs: at 2 px the top pad's join to the leader
    shows a step. The oak, birch and yew read as a bend.
  - A faded tree's motion is there but faint: the fade picture is at alpha 0.4 and light
    green, so a 1 or 2 px bend is hard to see under the player.
  - The 12.9 bush, weeds and tall grass bend from their own picture (no crown layer), so a
    bush's stem bends with its leaves above the still band.
  - The landmark oak has wood and mass layers but no sheet key, so it has no parts; the
    placeholder trees, other seasons and "Glimpse art off" keep the old pictures (the
    placeholders bend by the generic bands).
  - The band copies sort by the tree's depth and draw after it; anything else at exactly
    that depth (another tree on the same row) may draw between the trunk and its crown
    while it bends.
- **Step 12.18, bird and butterfly art (2026-12-03).** Item 18 of step 12, as ruled: drawn
  sprites in place of the code drawn placeholders, and birds that also perch on trees,
  fences and the cottage. Look only: no rule, collision, save or map change; nothing
  turns, every offset is whole pixels; the flee, stay away and land rules are as 11.7b.
  - **Art:** `objects/bird-<sit|peck|up|down>.png` (11 by 8 to 10: a robin shaped songbird,
    muted `bark` body, `linen` belly, one saturated `cloth` 4 breast, a `wall` 4 beak, dark
    outline) and `objects/butterfly-<blue|red|cream>-<open|closed>.png` (7 by 6 open, 5 by
    6 closed, dark outline and body so they read over flowers: blue on `water`, red on
    `cloth` with a `wall` 5 spot, cream on `linen`). Exported as `art/objects/ambient-spring`
    (11 by 10 cells, odd widths so a flip stays on its pixels, anchored at the bottom
    centre; `export_glimpse.py`, `art/README.md`). Facing is `flipX`. Butterflies by index:
    blue, red, blue, red, cream (the cream one last). Without the sheet nothing spawns.
  - **Perches** (`PerchPicture`, `pictureTopPerches`, `perchExtras`, `perchSpots` in
    `src/core/ambient.ts`): each drawn picture offers the columns whose top is within 2 rows
    (roof 4) of its highest point, read from its texture (`pictureTops`), feet one row into
    the edge. Passes offer them: edge wood crowns (`addWoodTree`), fence posts and hedges
    (`art-boundaries.ts`), the cottage (`art-structures.ts`). Seeded, capped (tree 4, fence
    2, hedge 2, roof 2) and spaced; the list mixes kinds so the first four birds sit on
    grass, tree, roof and fence. Farm: 10 grass, 4 tree, 2 fence, 2 hedge, 2 roof.
  - **Depth, pecking:** a bird on an object draws just over that object's sort line (feet
    line of the tree, fence foot row, hedge, cottage walls) so the crown or roof never hides
    it; flying birds stay over the canopies. Only grass birds peck; on a crown, post or
    roof a bird just sits.
  Tests: `tests/ambient.test.ts` (22, six new: tree, fence, hedge and roof kinds present, a
  mix up front, whole pixels, capped and spaced, seeded, flip mirrors, never two on one
  perch over two minutes with a wandering player, no peck off grass). Review:
  `art-source/build/review/look-ambient-sheet.png` (butterfly colours, the four perched
  birds, flight frames, flee and landing) and `birds-butterflies-4x.png` (git-ignored); 0
  console errors.
  Weak spots:
  - The flight is a one wing silhouette, two frames; it reads as a flapping bird at zoom 2
    but is not a true wing pair. A third (glide) frame would help.
  - Butterflies are small (7 px): a blue one in a thick flower patch is still easy to lose.
  - Crown perches use the edge woods only; the felled or grown farm trees are live and
    not offered. A bird stays solid when a wood tree fades over the player.
- **Step 12.15, cottage details, and 12.20, mailbox shadow and flag (2026-12-03).** As
  ruled. Look only: no rule, collision, save or map change; nothing turns, offsets are
  whole pixels; spring farm with the glimpse art on only.
  - **Smoke** (`src/core/cottagelook.ts`): five puffs in a 4.2 s cycle, each rising 30 px
    through three pictures (`smoke-spring-a..c`, a `linen` core in a `silver` rim) and
    fading (alpha 0.75 at most). In a gust (`WindField.strength` at the chimney) a puff
    drifts the gust's way up to 7 px, more the higher it is. Hours 06:00 to midnight, 30
    minutes of thinning each end: the fire is laid at dawn, when the day starts, and burns
    down by bedtime. `Ambient` steps it.
  - **Lit windows:** `cottage-lit-spring` (8 by 4, `bloom` panes) over both windows' glass
    at depth 1002 (over the dusk wash), with a faint code drawn warm spill under each.
    `windowGlow(darkness)` is 0 up to darkness 0.1 (19:09), full at 0.6 (19:54), in
    sixteenths, from the same `darkness` the wash uses.
  - **Butt and woodpile:** `water-butt` (15 by 19, `siding` barrel, `stone` hoops, a
    downpipe) at the left corner, `woodpile` (18 by 12) at the right end, feet on picture
    row 67, sorted in front of the walls, on tiles already blocked (58,10 to 59,11 and 64,10
    to 65,11): no tile changed. `COTTAGE_DETAILS` holds the spots; a test checks them.
  - **Mailbox:** redrawn 19 by 22 (box and post 2 px right) with a bright `cloth` red flag
    (3 by 5 up on its arm, 2 by 4 down), not the muted `paint`.
  - **Shadows:** `shadowShape` (`src/core/shadow.ts`) and `footShadow(scene, cx, footY,
    footWidth)` (`src/scenes/shadows.ts`): a flat ellipse 4 px wider than the foot, two
    bands of one dark tone (alpha 0.14 and 0.12), centred on the foot line, depth 5.5 (over
    soil, under standing things). Under the mailbox, butt and woodpile; 12.17 reuses it.
  - Sources: `art-source/objects/legacy/cottage-details-seed.py`; `npm run art:export` adds
    keys to `objects-spring` and `ambient-spring`.
  Tests: `tests/cottagelook.test.ts` (12: smoke seeded, whole pixels, rises, grows, fades,
  drifts with a gust, off out of hours; glow 0 by day, rising, full at night; shadow shape)
  and one in `tests/cottage.test.ts`. Review: `art-source/build/review/look-cottage-sheet.png`
  and `cottage-details-4x.png` (git-ignored), from `LOOK_COTTAGE=1 node
  scripts/playtest/look-grass.mjs`; 0 console errors. Weak spots:
  - The smoke is faint over bright grass and reads best on the dark thatch; it ignores rain.
  - The flag is 3 px wide at most (the picture's room): a red speck at zoom 1.
  - The spill is a drawn ellipse, not a stamp, and lies over the doorstep too.
  - The downpipe ends at the butt's rim; it does not run up to the eaves.
- **Step 12.13, debris variety, and 12.17, object shadows (2026-12-03).** As ruled. Look
  only: no rule, collision, save or map change, no new marker or item kind; nothing turns,
  offsets are whole pixels; spring farm with the glimpse art on only.
  - **Pebble clusters:** `pebbles-a..c` (14 by 8, 12 by 7, 16 by 8), three to six pebbles of
    3 to 6 px on `stone` lit from the upper left, a little `leaf` moss; outlined from 5 by 4
    px up, smaller ones only a dark underside. Keys `rock-stone-spring-pebbles-a..c`.
    `stoneLookKey` (`src/core/clutterlook.ts`) takes a `crowded` flag: a small stone rolls a
    cluster on its own salt, 12 in 60 in the open and 21 in 60 where five or more of the
    map's stones stand within 2 tiles (the stone field). A tile that keeps a stone keeps the
    picture it had. On the farm 85 of 339 stones draw a cluster.
  - **Fallen branches:** `branch-a..c` (18 by 9, 16 by 8, 20 by 10), a forked limb of 14 to
    20 px on `bark` (lit top, body, dark underside) with thin side twigs and a leaf or two.
    Keys `twig-spring-branch-a..c`. `twigLookKey` takes a `wooded` flag (a map tree within
    2 tiles): 18 in 60 in the open, 27 in 60 near trees. 192 of 450 twigs draw a branch.
    Both flags read the map's own `rocks` and `trees` lists, so clearing a neighbour never
    changes a picture.
  - **Shadows (12.17):** `objectShadowWidth(key)` (`src/core/shadow.ts`) gives the foot width
    by sheet key: boulder a 20, b 18, felled stumps 14, large stump 26, hollow log 26, bin
    14; small stones, pebbles, twigs, branches and weeds none. `objectShadow` in
    `farm-draw.ts` and `paintBin` in `art-structures.ts` draw `footShadow` for them, so
    they leave with the thing. The stump and log shadows now use `footShadow` too: the
    old `footshadow.ts` ovals (28 by 10 and 40 by 16) stay only under the placeholder
    stumps and the young trees.
  - Sources: `art-source/objects/legacy/debris-seed.py`; `npm run art:export` adds six keys
    to `objects-spring`.
  Tests: `tests/clutterlook.test.ts` (new looks used, shares, stable, old keys kept) and
  `tests/objectshadow.test.ts` (3: which keys get a shadow and the foot widths). Review:
  `art-source/build/review/look-debris-sheet.png` and `debris-4x.png` (git-ignored), from
  `LOOK_DEBRIS=1 node scripts/playtest/look-grass.mjs`; 0 console errors. Weak spots:
  - The shadows are faint on grass (alpha 0.14); they read best on soil.
  - The small pebbles are blocky at 3 px; the branches' bark is bright beside the twigs.
  - The sheet's felled stump crops sit under canopies; the farm has few bare stumps.

### Step 12.14, path edging (2026-12-03)

Owner ruling: "Path edging: worn edges and stray pebbles where the path meets the grass."
Look only: no rule, map, collision or save change. Farm, spring, glimpse art on.

- **Removed 2026-12-26** (note 147 W3): farm paths are drawn as field earth, with its outline.
- **Rules:** `src/core/pathedge.ts` (`pathEdge`, pure, seeded by map id and tile) takes the
  path pixels still showing and the grass pixels, so the dual grid diagonals count. Grass
  within 3 px of the path wears: chance 0.6, 0.25 and 0.08 at 1, 2 and 3 px, times a per
  tile amount (0.5 to 1.5); 1 tile in 8 stays bare. Kinds: path bulk, a fleck, and a soft
  step (the path lip tone) at 2 to 3 px. Pebbles: 45 in 100 edge tiles, one (30 in 100 two),
  1 to 3 px wide, 1 to 2 high, on grass within 2 px of the path or path within 2 px of grass.
- **Painter:** `paintPathEdges` in `art-terrain.ts` runs after the grass tones, so they do
  not recolour it. Masks come from the placed path and grass pieces on scratch canvases; wear
  tones are the path piece's two most common colours and the path lip's; pebbles use the
  `stone` ramp (lit corner, body, shaded foot). Tiles within 1 of water are skipped; field
  earth is never next to the path pixels, so it is untouched.
- Tests: `tests/pathedge.test.ts` (6: deterministic, per map, reach, sparse, pebble size and
  place, water and bare map). Review: `art-source/build/review/look-pathedge-sheet.png`
  (git-ignored) from `LOOK_PATHEDGE=1 node scripts/playtest/look-grass.mjs`; 0 console errors.
- Weak spots: the farm has path tiles only on the east road and the two exit strips (the
  yard has none), so those are the crops; no before shot; pebbles are small and few at
  zoom 1; the margin paths (`paintMargin`) are not edged.

## Step 12.16, tilled soil wear (2026-12-03)

Owner ruling: "Tilled soil wear: footprints and clod scatter when the player hoes." Look
only: no rule, map, collision or save change; the marks are passing effects, never saved.
Farm, spring, glimpse art on (while `soilLayerOf` has the live soil layer).

- **Rules:** `src/core/soilwear.ts`, pure and seeded by tile and time. A hoe throws 4 to 7
  clods (1 to 3 px) from the tile centre in a 260 ms arc (lift 3 to 8 px); they land within
  3 px of the tile and fade over the last 700 ms of a 1.5 to 3 s life. Prints: one every 6 px
  walked on a tilled tile, feet alternating 2 px to either side of the line, 2 by 2 px
  walking up or down and 3 by 2 sideways, firm for a third of a 6 to 10 s life, then fading.
  Cap 40 live prints, oldest dropped.
- **Scene:** `src/scenes/soilwear.ts` (`SoilWear`, one Graphics, depth `DEPTH.decal - 0.25`:
  over the soil layer, under crops and the player). Colours are read from the tilled sheet's
  own most common colours: clods take its dark and lit (a step off, with the other tone on a
  corner pixel of 2 and 3 px ones); prints take the dry or wet sheet's dark, one tone down.
  Hooks in `FarmScene`: `stepSound` (walk, every frame moved), the `"tool"` action intent
  when the cue is `tool.hoe` and it worked (the host's till), and `touchUpdate` (draw).
- Not done: a guest's till (the `"till"` intent in `guestUse`) throws no clods, and the
  guest's own steps leave no prints; only the local player's feet leave prints.
- Tests: `tests/soilwear.test.ts` (5). Review: `LOOK_SOILWEAR=1 node
  scripts/playtest/look-grass.mjs` writes `look-soilwear-sheet.png` (git-ignored).
- Weak spots: the sheet's hoe row did not show the clods (camera crops kept missing the
  tile; a separate screenshot showed them over grass); prints are faint on the wet bed.
- 2026-12-03 follow-up: the clods were invisible over the bed because they were drawn in
  the sheet's exact dark and lit colours, the same as the bed under them (they showed only
  over grass). They now take a step off (dark x0.55, lit x1.5). The look sheet's hoe row
  crops round the hoed tile from its world position and the camera's view (no diff crop),
  and shows the clods at 0, 200 and 600 ms on a tilled spring bed; gone by 2000 ms. No rule,
  map or save change.
- **Steps 12.8 and 12.10, hedgerow gaps and grown trees back (2026-12-03).** Rulings: note
  119, "Rulings for 12.8 and 12.10".
  - **12.8:** `HEDGE_GAPS` in `src/core/boundaries.ts` (data, not map markers, because it only
    picks which picture stands on wood that already blocks; the map and its collision are
    unchanged): west rows 20 to 25 and 46 to 50, east rows 25 to 29 and 40 to 44 (6, 5, 5
    and 5 rows), clear of the Forest and delta exits (x 44 to 48), Hearthwell (rows 12 to
    16), the cave and the cliff; the east ones face the yard's side. `inHedgeGap` is true on
    the gap's two wood columns and the two margin columns behind them; `paintWoods` and the
    margin pass in `src/scenes/art-terrain.ts` skip every tree sprite there (standard farm
    only), so the dark woodland floor shows behind. `farmBoundaries` puts a hedgerow down
    the inner column (west x 1, east x 78), one picture a row, `hedge-end-l` on the top row
    and `hedge-end-r` on the bottom, `hedge-a` or `hedge-b` between, depth sorted. The
    gap tiles are still wood and still block.
  - **12.10:** `scripts/drafts/edge-trees.mjs` (one-off, seed 12010, run once) added 10 grown
    tree markers on usable tiles of the edge strips (west x 3 to 8, east x 71 to 76, five a
    side): oak 7,18, 4,28, 74,48, 8,57; maple 71,27, 6,23, 72,39 (moved from 73,41, which sat in the large stump block at 72,40); pine 4,52, 75,36, 71,57.
    Off paths, exits, services, the yard, the pond banks and the gaps' front four columns;
    the step 10.5 spacing rule holds against every grown tree and the new ones stand at least
    5 tiles apart. Marker kinds are oak, maple and pine (the birches are woods art only).
  - **Counts, before to after:** grown trees 141 to 151 (pine 72 to 75, oak 35 to 39, maple
    34 to 37), day 1 wood at foraging level 0 2,793 to 2,978 (the ruling's 2,920 is about 7
    trees; 10 follows its tree count), Hardwood 132 unchanged. Tests:
    `tests/boundaries.test.ts` (gap count and size, blocked wood, hedge run with ends, tree
    free cells) and `tests/farmtypes.test.ts` (151 grown). Review:
    `LOOK_HEDGES=1 node scripts/playtest/look-grass.mjs` writes
    `art-source/build/review/look-hedgerows-sheet.png` (git-ignored): each gap at zoom 2 with
    the player near it, and the 10 new trees.
  - **Weak spots:** the hedge pictures run east to west, so down a side they stack as a
    column of rounded lengths (reads as a leafy wall on the east, subtle against the dark
    floor and birches on the west); a vertical hedge art set would read better. The west
    hedges sit beside trees of the pine stand and the birches past each gap's ends. The gap
    is only 2 tiles of wood deep, so it reads as a hedge in front of dark margin floor more
    than an open stretch.
- **Steps 12.12 and 12.22, south exit ground and the toolbar on other maps (2026-12-03).**
  Look and camera only: no rule, collision, marker or save changed. Spring.
  - **12.12 (rule: the first tiles past the south exit in the new ground).** The farm's
    south exit (`delta`, x 44, row 64) leads to the `delta` map's `from_farm` entry (tile
    13, 3). Only the farm had the dual grid ground (`paintGround` is gated to farm maps),
    so on the delta a patch is drawn: `paintSouthExit` (`src/scenes/art-terrain.ts`) runs
    the farm's ground painter on a scratch canvas with the delta's tiles read as grass
    and path (water and the rest read as grass; no soil layer, ambient sources or decor
    sprites are made), then copies it over the placeholder ground where `exitKeeps`
    (`src/core/southexit.ts`) says: solid inside 0.7 of an ellipse (9 tiles across, 8
    down) about the arrival, then a dither in 2 by 2 pixel blocks out to nothing, so the
    patch ends in a soft edge, not a square. The existing path column keeps its edges.
    A mask over a region was chosen over a per map gate on the whole map because the rest
    of the delta (marsh, sea, lagoon, dock) has no art yet and must keep its placeholders.
  - **12.22 (rule: the south row of other outdoor maps clears the toolbar).** In
    `layoutView` (`FarmScene.ts`), on desktop and an outdoor world map with no drawn
    margin, `barRoom` (`src/core/view.ts`) pads the camera bounds at the foot by the
    toolbar's height in world px (the farm's formula, `barInsetH(slot)` times the UI
    scale over the zoom). Touch is 0 as before, interiors are not outdoor worlds, the
    farm keeps `marginPad`. Bounds after: delta 1600 by 1156 (was 1120) at zoom 2.
  - Tests: `tests/southexit.test.ts` (mask solid, empty, fading, stable, box) and
    `tests/view.test.ts` (3 new for `barRoom`). Review:
    `art-source/build/review/look-southexit-sheet.png` (git-ignored), before and after,
    from `LOOK_SOUTHEXIT=1 LOOK_TAG=look-sx-after LOOK_BEFORE=look-sx-before node
    scripts/playtest/look-grass.mjs`.
  - Weak spots: the patch reads lighter than the placeholder around it (its meadow
    tones), so the fade shows as a pale cloud in the spring grass until more of the
    delta is drawn; trees on the top rows are still the placeholder ones; the black
    under the lifted row also shows beside the bar, where the bar is narrower than the
    window (the farm fills it with woods); the patch's scratch canvas reads pixels back
    (a browser warning about `willReadFrequently` in the console).
- **Step 12.11, the summer variant (2026-12-03).** Rulings: item 11 (the spring farm
  sheets recoloured as the summer palette variant, no new drawings) and the owner's
  2026-12-03 ruling (deep green, dry and warm, high summer on an English pasture: fuller,
  darker trees and hedges, grass warmer and slightly yellowed, straw in the meadows and on
  dry paths; not brighter). Thatch, stone, cob, water, wood, earth, soil and crops stay as
  `home`.
  - Palette: `home-summer` in `art-source/palette/make_palette.py` (`home` with six land
    ramps overridden), written as `elderglen-home-summer.gpl`. Before (`home`) to after:
    - meadow (the grass ground and its zones): 19382e 265435 377335 608f40 82a851 a7c269
      cad982 e8eba0 to 19382c 255432 3f7332 6f8f3f 9ca84d c2b969 d9c682 ebd5a0 (same
      values; hue 96 to 84 at the base, the sunlit and light steps to straw, hue 68 to 43).
    - leaf (trees, hedges, lilies): 0e2420 15382b 215231 306e2e 588c3e 86ad53 b7cc72 to
      0c1f1b 113025 1a472b 266128 447d33 6e9c46 9bb861 (values 2 to 8 lower, a touch
      fuller); emerald 8ebd66 c1db8c to 75a858 a4c77b.
    - needle (pine, yew): 0f1b1f 1a2e30 294745 3c6157 527d69 6b997a 84b287 to 0d181c
      17292b 24403e 365950 49735f 5f8c6e 77a67a.
    - track (the path): ad8d65 b5956b bd9f71 to b2986b baa172 c2ab7a; grain (its pebbles)
      bfa57a c7ae83 ccb087 to c4af82 ccb88b d1bb90, still over the path.
  - Export: `scripts/art/export_glimpse.py` writes every sheet once per season (`SEASONS`:
    spring on `home`, summer on `home-summer`), the summer sheets the same layout with
    `summer` in place of `spring` in each sheet name and key (`write` renames). Earth,
    tilled, wet, shade mask and ambient sheets come out pixel identical to spring.
  - Game: `src/core/artseason.ts` (`hasGlimpseArt`, `glimpseKey`, `glimpseKeys`,
    `glimpseSheets`) replaces every `season !== "spring"` gate (`art-terrain.ts`,
    `art-cliff.ts`, `art-boundaries.ts`, `art-structures.ts`, `art-cropstages.ts`,
    `farm-draw.ts`) and maps the spring key constants (ground, water, lilies, zones,
    decor, meadow, woodland floor, water butt, woodpile) to the season's. Keys already
    built from the season (trees, crops, clutter, cottage, cliff, boundaries) need
    nothing. The soil layer takes the season's sheet prefixes and the soil wear reads
    its colours from them. The sheets load by the existing glob, so no loader change.
  - Tests: `tests/artseason.test.ts` (5). Review: `art-source/build/review/
    look-summer-sheet.png` (git-ignored), spring and summer side by side, from
    `LOOK_SUMMER=1 LOOK_TAG=look-summer node scripts/playtest/look-grass.mjs` (it moves
    the clock 28 days on by debug state and restarts the farm scene).
  - Weak spots: the sunlit grass patches (meadow 4) now read as straw blotches over the
    whole lawn, not only in the meadows, since the zones and the meadow tone share the
    ramp; the woodland floor's multiply (`FLOOR_SHADE`) and the cliff are unchanged, so
    the wood floor reads a little greener than the summer lawn; the ambient keys stay on
    spring (the sheets are identical); the placeholder maps around the farm stay spring
    coloured; fall and winter still fall back to the placeholders.

- **Step 12.7, arch shape pass (2026-12-03):** the arch source art got its shape pass
  (wider opening, clearer joints, broken join, trailing ivy, readable spiral, dressed fallen
  block); not placed on the farm and not exported, per the owner. See the "Arch shape pass"
  entry in note 117.

## Fruit tree sway (2026-12-21)

The fruit trees now sway in the wind's gusts as the wild trees do. Look only: no rule,
save, map, collision or art file changed, and at rest each tree draws as before.

- **Same wind.** The same gusts and numbers as step 11.7b: a grown tree leans up to 2 px,
  a young tree (all four stages, as the wild young trees from the sprout on) 1 px. Only
  where the wild trees sway (a farm map with the glimpse art on; not the greenhouse).
- **No shake.** They register under their own key (`f:x,y`), so walking into one or
  chopping it does not shake it. That would be new behaviour.
- **Cut rows** (`FRUIT_SWAY_ROW` in `src/core/fruittreeart.ts`): a grown tree bends from
  its top down to the lowest row of leaves in its summer picture, which stays put with
  the trunk under it: apple 46, apricot 44, cherry 51, orange 46, peach 53, pomegranate
  65. All six have a clean row. Winter and spring use the same rows, so bare trees and
  blossom sway as wild trees do in those seasons. Young trees take the bush share of
  their painted rows.
- **Fruit.** While a tree with fruit bends, its picture and its fruit are drawn into one
  texture (made once per tree picture and fruit count) and the bands are cut from that,
  so the fruit moves with the leaves under it, row for row. At rest the tree and its
  fruit are separate pictures again.
- **Fading.** Fruit trees do not fade over the player, before or now.

Tests: `tests/fruittreeart.test.ts` (3 new: a cut row for every species below all its
fruit spots; the stages' kinds; no row, no grown sway).

**Owner's look (2026-12-21): not approved.** The fruit tree sway does not look very natural
yet, and neither does the sway of the other trees (step 11.7). No fix for now; tracked
in #1183.

**Crown lean (2026-12-25, note 146 G9).** Trees no longer slide 2 px. A crown leans 1 px
and back over 3 to 5 s, top first, the rows by the trunk and the trunk still, each tree in
its own time, in calm weather too, more in gusts, rain and storm (`CROWN` and
`WindField.crown` in `src/core/ambient.ts`). Bare winter crowns stand still. Weeds, grass
and tea bushes sway as before; a touch or chop shakes as before.
