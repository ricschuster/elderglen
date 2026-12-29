# 119. First glimpse: the new art in the running game

Status: owner decisions 2026-12-01. Built; the focus moved on 2026-12-04 (`PRIORITIES_ARCHIVE.md`).

## Goal

See the version 10 art in the game itself, at real zoom on desktop and tablets, before more
art is drawn. One place and one season: **the farm in spring**. Everything else (items,
crops, people, animals, interiors, other maps, other seasons) keeps the code-painted
placeholders. The final art may get another pass later, perhaps by a hired artist; the
pipeline built here is what lets that happen, since art then lives in PNG sheets and not code.

This is note 115's order of work, cut down to what the farm in spring needs, plus the
build parts of notes 116 (ground) and 118 (trees by kind).

## Decisions (owner, 2026-12-01)

1. **Priority.** The first glimpse comes ahead of more drawing (growth stages, arch, corner
   pieces wait).
2. **Edge woods as thinned tall sprites.** The farm's 379 flat edge-wood tiles (tile id 6 in
   the `objects` layer) become big tree sprites, one per few tiles, staggered and mixed by
   kind, sorted by depth so the player can walk behind them. A dark woodland floor fills under
   them. Collision stays as the map has it. (Stardew's map-edge woods are, as far as known and
   unchecked, tileset art with canopy tiles on a front layer.)
3. **The farmhouse is the thatched cottage**, one building sprite over the house footprint
   (as Stardew's farmhouse is one sprite). The collision layer is adjusted to the cottage's
   base and door. House tiers above the first keep the placeholder for now.
4. **Trees fade when the player is behind them** (Stardew does, from memory, not checked): the
   canopy drops to about 40% opacity while the player's feet are inside the canopy's area
   and above the trunk base.

5. **A zoned day 1 farm** (owner, 2026-12-01, from six Stardew day 1 screenshots kept as study
   only in `docs/reference/stardew/screenshots/farm-day1/`, git-ignored). See "Zoned day 1
   farm" below.

6. **No wild yews** (owner, 2026-12-01; as Stardew): the farm starts with oak, birch and pine
   only. A yew grows on the farm only when the player plants a yew seed (note 36 stands). The
   edge woods, which cannot be chopped, still show yews for looks.
7. **A new farm starts with its weeds and twigs** (owner, 2026-12-01; as Stardew): the marker
   weeds and twigs appear on day 1. Weeds that came with the farm do not spread; weeds that
   grow later follow the nightly spread rule as now.

## Zoned day 1 farm

What the reference shows (Stardew standard farm, year 1 day 1): the farm is laid out in zones,
and density depends on the zone. A stone field (small stones on most tiles, 2 by 2 boulders,
almost no trees); a pine stand (almost all conifers, trunks about 2 tiles apart and staggered,
big stumps and fallen logs between); broadleaf groves near the buildings (staggered about 2
tiles apart, canopies overlapping, trunks still showing); meadow patches (big blocks of tall
flowering grass); weeds, twigs and small stones on about every other tile everywhere; a few
saplings. No two grown trees stand on neighbouring tiles. Every tree and stump has a soft foot
shadow. Tree height matches ours (about 3 by 5 tiles); their player is 16 by 32, ours still
16 by 16 (note 15 fixes that, the trees do not shrink).

Ours today (standard farm, 3,448 farmable tiles): 250 trees (200 grown, 50 young), 45 stumps,
200 rocks, 400 twigs, 150 weeds, about 30% of tiles; no tree has a `kind`, so all draw as oak.

For the first glimpse (placeholder numbers, `07_tuning_numbers.md` gets them when built):

- **Zones** on `farm.json`: a conifer stand (Scots pine and yew, pine about 3 to 1), broadleaf
  groves near the house (oak and birch, now and then a pine), a stone field (dense rocks, a
  few trees), meadow patches (weed clusters on the flowery grass ground), and open ground with
  scattered debris. Zones are irregular blobs, not rectangles, and leave the house yard, the
  paths, the pond banks and every door, exit and service tile clear.
- **Kind from the zone**, written as a `kind` property on each `tree` marker (`oak`, `maple`
  for birch, `pine`, `mahogany` for yew, note 118 ids).
- **Spacing:** no two grown trees on neighbouring tiles (8 directions); groves staggered about
  2 tiles apart; young trees may stand closer.
- **Counts** about: 160 grown trees, 70 young (stages 3 and 4), 60 stumps, 350 rocks, 300
  weeds, 450 twigs: about 40% of tiles. The wood stays about the same (fewer grown trees,
  more young ones and stumps); clearing takes longer, as day 1 should.
- **Foot shadows:** a soft dark oval under each big tree and stump, at decal depth, drawn
  only with the glimpse art.
- **How:** a one-off seeded script rewrites the markers in `farm.json` (committed maps are the
  source, ADR 0014; the script goes in `scripts/drafts/` like `gen-farm-map.mjs`). Tests, the
  sim and the playtests are checked for reliance on the old counts or positions. The Woodland
  farm and Forest farmstead keep their markers for now.

## Defaults (not asked)

- **Files** as note 115: sheets under `art/` at the repo root with a JSON name file each,
  served by Vite, read by a loader before the code painters. Glimpse sheets are exported from
  `art-source/` (indexed PNGs) as RGBA on the `home` palette variant by a script
  (`scripts/art/`), rerun whenever a source PNG changes. Note 115's export of the painted
  placeholders into sheets (its step 2) is not needed for the glimpse and waits.
- **Spring and summer.** New art shows in spring and in summer (step 12.11: the spring
  pictures recoloured on the `home-summer` palette variant); fall and winter fall back to
  the placeholders until their variants are made.
- **Trees by kind** (note 118): `oak` draws the oak, `pine` the Scots pine, `maple` the birch
  and `mahogany` the yew. Kind ids and saves do not change (note 118's id question stays open).
  Only the grown stage is new; seed, sprout, sapling and bush stay placeholders until drawn.
  Stumps stay placeholders. Collision stays one tile at the trunk.
- **Tapper and ready marks** on a tree move up to sit on the trunk, not at the foot.
- **Ground** (note 116): grass, path and field earth on the farm pick pieces from the dual
  grid sheets (`art-source/terrain/`, `dualgrid-rules.json`) instead of the placeholder stamp.
  Tilled soil, dry and wet, is drawn live as its own dual grid layer, as note 116 plans.
  Water keeps its placeholder unless it fits in the same pass.
- **Walls, hedgerows, fences and the arch** wait: the farm map has no tile ids for them
  (everything is wall or roof), so they need map work first. A later step.
- **Placement detail is a debug-visible choice**, so the owner can compare: a Debug toggle
  switches the glimpse art off to show the placeholders.

## What the code has today (survey 2026-12-01)

- All ~1,000 pictures are canvas textures from `makeArt` (`src/scenes/art.ts`), run from
  `FarmScene.create()`. No scene preloads files; there is no boot scene. Painters call
  `textures.createCanvas`, which returns null on an existing key, so painters need a guard
  before sheets can register the same keys first.
- Trees: `tree` markers in the Tiled `markers` layer, state in `src/core/trees.ts`, drawn by
  `drawWorld` (`src/scenes/farm-draw.ts`) with origin (0.5, 1) and depth by foot y, so tall
  sprites and walking behind already work. One texture for every kind (`treeKey`).
- Ground: `drawMapArt` (`src/scenes/mapart.ts`) paints each tile layer into one canvas;
  `terrainPass` only stamps placeholder tiles. Tilled soil is per tile `soil-dry` and
  `soil-wet` images (`drawSoil`).
- Buildings: wall and roof placeholder tiles stamped into the `objects` canvas
  (`art-structures.ts`); collision from the Tiled `collision` layer. Anything stamped into a
  map canvas cannot be walked behind.
- 16 px tiles, default zoom 2, `pixelArt: true`.

## Order of work

One task at a time, each by one sub-agent, checked before the next starts.

1. **Loader.** A boot scene that preloads sheets from `art/` and registers named cells under
   texture keys; a guard so the code painters skip keys a sheet gave; the name file checks
   (note 115 decision 10); a Debug, Art list of keys and their source. Nothing changes on
   screen.
2. **Export.** `scripts/art/` script: `art-source/` PNGs to `art/` sheets and name files
   (trees, cottage, spring ground pieces), on the `home` variant. First sheets committed.
3. **Trees.** Keys by kind and season for the grown stage, the drawing change in
   `drawWorld`, the canopy fade, the tapper and ready marks on the trunk.
4. **Edge woods.** Tile id 6 on the farm becomes depth-sorted tree sprites on a thinned,
   staggered grid with a woodland floor under them.
5. **Zoned farm.** The marker rewrite, kinds by zone, the spacing rule and foot shadows
   (decision 5).
6. **Ground.** The dual grid picker for grass, path and earth on the farm in spring, then
   tilled soil, dry and wet, as a live dual grid layer.
7. **Cottage.** The farmhouse as one sprite; the collision layer fitted to it.
8. **Look.** Desktop and tablet screenshots in `art-source/build/review/` for the owner;
   playtests still pass; weak spots written up.

## Open rulings

- None. More grass was ruled 2026-12-01 and designed 2026-12-02 (step 9 below).

## Step 9: more grass (owner, 2026-12-01 and 2026-12-02)

The step 8 look showed a brown dirt lot. The owner ruled for a farm that is mostly grass,
with less bare earth than Stardew and some dirt kept in irregular shapes. Decided 2026-12-02:

- **Grass tills.** Whether a tile is farmable no longer depends on what it shows. Every
  tile that is tillable today stays tillable (about 3,448 on the standard farm), whether it
  draws as grass or earth; hoeing grass makes soil there. Grass that is not farmable today
  (edges, the house yard) stays not farmable. Tillable is a map flag apart from the ground
  look, so the sim, playtests and tuning keep the same farmland.
- **Earth stays in worn places**, about 15 to 20% of the farm: irregular patches around the
  house yard and door, along the paths, through the stone field, under debris clusters, and
  a few scattered blobs. Everything else farmable draws as grass.
- **Shapes from a seeded script.** A one-off seeded script in `scripts/drafts/` (like
  `zone-farm-markers.mjs`) grows noise blobs from those anchors and writes the ground look
  into `farm.json` (committed maps are the source, ADR 0014). No rectangles; no single tile
  specks; a patch is at least a few tiles across so the dual grid lips read. Rerun it to
  tweak; a hand fix in Tiled is allowed after.
- **Decayed soil goes back to the map ground**: grass where the map has grass, earth where
  it has earth. No regrowth system.
- Not in this step: grass tone zones and wildflowers, the earth colour (palette variant),
  ponds, rocks, stumps, canopies, the cottage fade. Those are the weak spots after it.

## Step 10: weak spots (owner, 2026-12-02)

Ruled after the step 9 look, from the owner's Stardew screenshots where noted. Patch
shapes are good for now (stepped edges and uneven path wear stay on the weak spot list).
One sub-agent per item, in this order:

1. **Canopy fade, as Stardew.** Every tree whose canopy covers the player fades as a whole,
   all by the same amount, so two overlapping trees both fade (owner screenshot). Fix the
   grey, muddy look where faded canopies overlap. **The cottage stays as it is**: it fades
   like a tree when the player is behind it, as Stardew fades the farmhouse.
2. **Grass tone zones and wildflowers** in the in-game painter, as px and note 116 already
   draw them.
3. **Dry soil and earth colour.** Field earth lifts to the lighter, warmer tone of the v10
   preview (home variant). Dry tilled soil is a clear step darker and browner than field
   earth, smooth with no furrows and a soft rounded edge; wet soil darker again (owner
   screenshot of Stardew soil).
4. **Ponds** get rounded, irregular outlines in the dual grid with a bank lip; the script
   reshapes the water tiles in `farm.json` and keeps the fishing spots.
5. **Pine stand, as Stardew:** almost all conifers, trunks about 2 tiles apart and staggered,
   with large stumps and fallen logs between.
6. **Rocks and weeds:** 4 to 6 stone pictures and 3 or 4 weed pictures, with a small random
   offset inside the tile; weeds dark enough to read on grass. The stone field gets fewer,
   clumpier stones and some boulders. Rocks and debris still block the player on their tile
   (owner); the offset is look only.
7. **Stumps and the log, as Stardew** (owner screenshots): three kinds. A 1-tile stump left by
   a felled tree; a large solid 2 by 2 stump (copper axe, `LARGE_STUMP_TIER`); a hollow log,
   2 by 2 (the next axe up, steel, `LOG_TIER`). Rules exist; this is art and placement.
8. **Look sheet** of the result, desktop, and the tablet if one answers adb.

## Step 11: more of the farm in the new art (owner, 2026-12-02)

Added by the owner after step 10, from the remaining weak spots and the drawn art the
game does not use yet. Built after step 10, one sub-agent per item. Rulings for each item
are written in below as the owner gives them; an item does not start before its rulings.

1. **Greenhouse.** The green block placeholder gets real art (new drawing). Ruled 2026-12-02:
   a **timber framed glasshouse on a low drystone wall**, matching the cottage and walls. Two
   pictures: the day 1 ruin (wall footings, a broken frame, ivy, empty panes) and the house
   repaired in place by the Larder reward (note 31, note 55), whole frame and glass.
2. **North edge.** The flat placeholder stone band at the top of the farm gets real art. Ruled
   2026-12-02 (as Stardew, from memory, not checked): a **rock cliff face with a grass lip and
   the edge woods above it**, as note 55's raised cliff line; the farm cave is an opening in
   the rock face.
3. **Walls, hedgerows and fences** from the drawn sources in `art-source/objects/`
   (drystone wall, hedgerow, fence post and rail) along the farm's edges and the yard. Ruled
   2026-12-02: a **drystone wall around the house yard** with a gap where the path leaves, a
   **fence on the house's north side** (note 55), and **hedgerows on the open stretches of the
   farm edge** between the woods. Look only: they draw on tiles that already block; no new
   blocked tiles.
4. **Shipping bin and crop stages** from the drawn sources (bin, crop and root stages). Ruled
   2026-12-02: **generic stages for every crop**, the leaf set or the root set, with the ripe
   stage tinted by the crop's colour. Own art per crop (as Stardew) comes later in the note
   115 order.
5. **Ponds, second pass:** outlines that do not read as a cross or an octagon, and lily
   pads that do not read as dots.
6. **Meadows and lawns:** wildflowers in denser meadow patches instead of on all grass;
   sunlit lawns less pale at zoom 1. Ruled 2026-12-02: **seeded meadow patches**, irregular
   and denser towards their middle, mostly at the edges, by the ponds and under the trees,
   a few in open grass; plain grass elsewhere with a rare stray flower.
7. **Movement:** grass and bushes rustle when walked through, leaves shake when the player
   brushes a tree, water shimmers. Ruled 2026-12-02, all look only, likely two work
   packages:
   - **Touch** (as Stardew, from memory, not checked): weeds, tall grass and bushes rustle
     when walked through; a tree shakes when the player walks under or chops it.
   - **Water shimmer:** slow glints on the ponds; lily pads bob.
   - **Wind sway** (ours): a gentle idle sway on canopies and grass tufts, in gusts.
   - **Butterflies and birds:** a few butterflies over the meadows; birds land and fly
     off when the player comes near.
8. **Small fixes** (owner, 2026-12-02, from the step 10.8 look), after items 1 to 7:
   - **Weeds, boulders, twigs:** lighten `weed-c`; boulders clearly bigger than stones; 3 or
     4 twig pictures in place of the placeholder.
   - **Wet and dry soil contrast:** wet beds a clearer step darker than dry, so watering
     reads under crops at zoom 2.
   - **Mailbox art** next to the cottage.
   - **Deeper edge woods:** the side woods show as more than a thin strip, and the south
     row is no longer under the toolbar (camera limits or map width).
   - **No yard wall** (owner, 2026-12-02): remove the drystone wall around the house yard
     (step 11.3) completely, with its gate gap. The farm is not blocked by things; walls
     and arches belong in other parts of the game. The fence behind the house and the
     hedgerows by the south exit stay.

The busy open farm (step 10.8 weak spot 3) stays as it is (owner, 2026-12-02; as Stardew,
from memory, not checked: debris from edge to edge on day 1, and clearing it is part of the
start).

## Step 12: second passes and more of the farm (owner, 2026-12-02)

Proposed by Claude after step 11 and approved by the owner on 2026-12-02. Items 18 to 23
are follow-ups from steps 11.7 and 11.8, added by the owner the same day. Look only unless an
item says otherwise. Numbers are the order the items were listed in, not the build order.

**Build order and packages** (owner, 2026-12-02): one sub-agent per package. Small related
items share a package so each agent pays its reading cost once; large items stay alone.

1. 12.5 name tags (built)
2. 12.1 meadows, with 12.23 (flower sway) if it fits
3. 12.2 crop stages
4. 12.3 pond edges
5. 12.9 tree growth stages and stumps
6. 12.4 cliff face with 12.21 (cliff seam and margin path ends)
7. 12.19 trees as two pictures
8. 12.18 bird and butterfly art
9. 12.15 cottage details with 12.20 (mailbox shadow and flag)
10. 12.13 debris variety, 12.14 path edging and 12.17 object shadows
11. 12.16 tilled soil wear
12. 12.8 hedgerow stretches with 12.10 grown trees back (both edge map work)
13. 12.12 south exit ground with 12.22 (toolbar on other maps)
14. 12.11 summer variant
15. 12.7 arch shape pass

The step 12.5 ruling (owner, 2026-12-02): drop the name tags of objects drawn in the new
art, keep the exit tags (shown near the exit). Objects still drawn as placeholders keep their
tags until their art lands (`GLIMPSE_ART` in `src/core/nametags.ts`).

1. **Meadows, second pass:** taller grass tufts and a tone of their own inside a patch, so
   a meadow reads as a flowery patch at zoom 1, not speckle; a few new flower stamps.
2. **Crop stages, second pass:** a stalk set for corn and wheat beside the leaf and root
   sets; a dark outline on pale ripe fruit so it shows on the plant.
3. **Pond edges at zoom 1:** outlines without visible steps; no lone lily pad on the small
   pond.
4. **Cliff face:** bigger rock faces and strata lines, so the north cliff does not read as a
   rubble wall.
5. **Name tags at zoom 2:** the bin's and the cave's tags no longer cover the art (moved,
   or shown only when the player is near).
6. **Solid yard wall:** dropped. The owner ruled no yard wall at all (step 11.8).
7. **Arch:** the shape pass only. There is no place for the arch on the farm; it goes to
   other parts of the game.
8. **Hedgerow stretches:** short open gaps in the edge woods on the map, so hedgerows stand
   on open edge. A map change; hedgerows stay look only on tiles that already block.
9. **Tree growth stages:** seed, sprout, sapling and bush art for oak, birch, Scots pine and
   yew; stump art, so a felled tree stays in the new art.
10. **Grown trees back:** a few grown trees on the farm edges to restore some of the wood
    lost at step 10.5 (3,100 to 2,793). The amount is open; not in the way on the farm.
11. **Summer variant:** the spring farm sheets recoloured as the summer palette variant
    (ADR 0019, seasons as variants), before any new summer drawings.
12. **South exit ground:** the first tiles past the farm's south exit in the new ground.
13. **Debris variety:** pebble clusters and fallen branches among the stones and twigs.
14. **Path edging:** worn edges and stray pebbles where the path meets the grass.
15. **Cottage details:** chimney smoke, a lit window at dusk, a water butt and a woodpile.
16. **Tilled soil wear:** footprints and clod scatter when the player hoes.
17. **Object shadows:** soft shadows under boulders, stumps and the bin.
18. **Bird and butterfly art:** drawn sprites in place of the placeholders (they read as
    specks at zoom 2); birds also perch on trees, fences and the cottage (11.7b).
19. **Trees as two pictures:** trunk and crown apart, so a shake or a gust bends the canopy
    instead of sliding the whole top; a faded tree shows its motion (11.7a, 11.7b). No sprite
    turning (it draws with holes in the farm world, 11.7a).
20. **Mailbox shadow and flag:** a shadow and a brighter flag, so it reads by the cottage
    rather than the bin (11.8a).
21. **Cliff seam and margin paths:** the cliff's canopies continue into the woods drawn above
    it, and paths leaving the map end in dual grid edges, not square (11.8b).
22. **Toolbar on other maps:** the south row of other outdoor maps clears the toolbar, as the
    farm does since 11.8b.
23. **Meadow flower sway:** the wildflowers on their own layer so they can sway in a gust
    (11.7b).

Rulings for 12.8 and 12.10 (owner, 2026-12-03):

- **12.8:** 3 or 4 open gaps in the edge woods, each 4 to 6 tiles long, on the west and east
  edges, away from the exits and the cave. Collision stays: each gap still blocks, with a
  hedgerow standing in it.
- **12.10:** about 10 grown trees back on the farm edges (about half the wood lost at step
  10.5, day 1 wood near 2,920), out of the way of the open farm.

Ruling for 12.11 (owner, 2026-12-03): summer is **deep green, dry and warm**: fuller, darker
greens on trees and hedges; the grass a warmer, slightly yellowed green; straw tones in the
meadows and on dry paths (high summer on an English pasture). Not Stardew's brighter, more
saturated summer. Ruling for 12.12 (owner, 2026-12-03): the delta patch stays as built (paler
than the placeholder around it) until the whole delta is drawn.

## Built

The built log is in `119_first_glimpse_built.md` (split 2026-12-02). Build agents read only
the entries their brief names, by line range.
