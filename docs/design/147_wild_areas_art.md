# 147 Wild areas art

Status: **settled** (owner, 2026-12-25), being built. The goal: no placeholder art left on any outdoor map. Done when Claude is
at least 90 percent sure that the art works, is consistent across the game, and that a player who comes from a game like Stardew
Valley will enjoy it.

## Owner's rulings (2026-12-25, do not re-ask)

1. **Scope: all of it.** Forest, Mountain, delta, Beach, Lake cove, Secret Woods, Quarry; then the green and the hedge maze with
   their festival props, the festival layers on the Forest and the Beach, and the Woodland farm's buildings.
2. **Reshape within the plan.** Curve paths and shores, group trees, add cliffs, ledges, undergrowth and landmarks. Every feature
   stays roughly where its design note puts it. Map sizes, exits, entries, doors and fishing waters stay.
3. **Fixed places, as Stardew.** Most of an area is fixed scenery, with special landscape features. Trees always stand in the same
   places. Some of them can be chopped, and those grow back in their own place. No random or spreading trees, unlike the farm.
4. **No stops for approval.** An independent reviewer agent judges each place against the approved farm and village art. The owner
   looks at the end. Never write that the owner approved a picture.
5. **One pull request per finished area,** with auto-merge, after the gates and the area's playtest pass. At most 3 sub-agents.
6. **Rock:** the farm's cliff, grown up: the same rock family, taller, in ledges, greyer and barer toward the mine and the Quarry.
7. **Secret Woods: an old elven wood.** Dim green light with a few sun shafts, huge mossy trunks and roots, ferns, mushrooms, a few
   worn carved stones near the spirit's stone.
8. **Beach and delta: a northern shore.** Warm pale sand, dune grass, driftwood, grey boulders, rock pools, moving surf; reeds and
   mud banks in the marsh.
9. **Lake cove: a lantern-lit hollow.** Cliffs all round, a small waterfall, willows, water lilies, lanterns and fireflies; at its
   best at night.

## What was found (2026-12-25)

- The farm's ground painter (`paintGround` in `art-terrain.ts`) was tried on every wild map by widening `hasGroundArt`. Grass,
  meadows, curved ponds and paths work at once.
- Still placeholder with it on: wall cells (brick), single tree cells (bush stamps), roofs and bridges, sand and quarry floor (drawn
  as field earth), the sea (drawn as a pond with lily pads), straight 90 degree paths.
- Ruling 3 mostly holds in the rules already: `regrowGroves` brings a felled tree back only on its own spot, and seeds do not
  spread on area maps. `TreeSpot.cosmetic` marks a tree that cannot be chopped.

## How a wild map is drawn

- **Ground kind per map:** the `earth` cells read as field earth, sand (delta, cove) or stone floor (Quarry, the Mountain's
  bare ground).
- **Cliffs from wall cells** on any map: the face stands on the foot of the wall mass, with sides, back edge and corners.
- **Fixed scenery** is a marker of kind `scenery` with an `art` name: a depth sorted picture with a ground shadow. What blocks the player
  stays in the `collision` layer. Trees that cannot be chopped are cosmetic tree markers.
- **All four seasons** for every picture that changes with the season (note 120).

## Packages

| Step | What | State |
| --- | --- | --- |
| E1 | Ground painter on all outdoor maps, ground kinds, edge woods and margins | built |
| A1 | Cliff picture set: face, sides, back edge, corners, brown and grey | built 2026-12-25 |
| A2 | Sand, stone floor and surf sheets | built 2026-12-25, wired in by E4 |
| E2 | Cliff pass and scenery markers | built 2026-12-25 |
| E4 | Speed, the shore, stamps on sand and stone, roads, lanterns | built 2026-12-25 |
| E5 | Cliffs that bend: slanted shoulders, round ends, broken ledges | built 2026-12-25 |
| A3 | Forest and Secret Woods scenery | A3a (Forest) and A3b (Secret Woods) drawn 2026-12-25; A3b not yet on its map |
| A4 | Mountain, Quarry and cove scenery, waterfall | drawn 2026-12-25; the cove's on the map by M5 |
| A5 | Shore and marsh scenery, docks, bridges, ferry | drawn 2026-12-25, on the map by M4 |
| A6a | The Forest's festivals: Seedswap Fair, Frostday, the frozen lake | drawn 2026-12-25, on the map by W1 |
| A6b | Beach lamps, hedge and green | drawn 2026-12-25; the Beach's on the map by M4, the green's and the hedge's by M7 |
| W1 | The Forest's festivals and the frozen lake in the game | built 2026-12-25 |
| M1 to M7 | Reshaped maps: Forest, Mountain, Quarry, delta with the Beach, cove, Secret Woods, festival maps | M1 (Forest), M4 (delta with the Beach), M5 (cove) and M7 (the green and both mazes) built 2026-12-25 |
| F1 | Woodland farm's buildings | |
| R | Old saves on new maps, all seasons and night, performance, whole game consistency review | |

A reshaped map must also mind: villager walks (note 80), heart event stages, festival layers, forage regions, the wild pond and
river water zones, and **old saves** (saved trees, rocks and drops may now lie in water or rock).

## Working together in one folder

Up to three agents share this folder and branch, so:

- one browser at a time on the machine: run every playtest or look script as
  `flock playtest-out/browser.lock timeout 300 <command>`;
- one art export at a time: `flock playtest-out/export.lock npm run art:export`;
- commit only your own files by name (`git commit <paths>`), never `git add -A`, never stash, reset or switch branch;
- another agent's half done change may be in the tree: report a failure outside your files, do not fix it.

## Coordinator's state (2026-12-25, evening)

- **Running:** E5 (natural cliff shapes, in the main folder, uncommitted `wildcliff` files and cliff pictures); M3 (Quarry) in
  `.claude/worktrees/wild-quarry`, branch `feat/wild-quarry`, port 5174; W1 second pass in `.claude/worktrees/wild-festivals`, branch
  `feat/wild-festivals`, port 5175 (villagers in groups, name tags off faces, packet picture, soft evening lights, forage on the fair,
  both festival playtests). If a session ends, look at `git status` in each folder and give the package to a new agent.
- **Branches:** `feat/wild-areas-art` (Forest) is the base; `feat/wild-mountain` holds M2 and was merged with it after E4;
  `feat/wild-quarry` starts from `feat/wild-mountain`. Nothing is pushed. Merge `main` into each after the one before it merges.
- **Before the Forest pull request:** E5 in; `feat/wild-festivals` merged in; retake `m1-fall`, `m1-winter`, `m1-night`; Hearthwell's
  festival days compared with `main` (their collision layers are no longer drawn); an independent reviewer; the full suite, the
  build and the playtests (forest, smoke, farmstead, seedswap-fair, frostday), one browser at a time.
- **Before the Mountain pull request:** merge the Forest branch in again (E5's cliffs), look at it in the game, new pictures.
- **New package A6c:** Hearthwell's own festivals (hat parade, cake day, midwinter feast, night market with its pier) and the hall's
  midwinter feast still have placeholder tiles in their `objects-*` layers: draw and place them, W1's way.
- **Next, in order:** A6c; the maps M4 (delta with the Beach), M5 (cove), M6 (Secret Woods), M7 (green and both mazes, with the hedge
  pass), one worktree, branch and pull request each; F1; R. `marsh-alder` (A5) is weak: redraw it or leave it out of the delta map.
- **For M6 (Secret Woods map):** the spirit's stone stays at the map's marker (24, 13); the (9, 15) of note 73 is the older plan.
  The engine still needs the sun shafts, and `glowcaps` now swap at lamp time (E4): check that it suits (A3b entry).
- **Known weak spots:** the Forest's first visit is 2.2 s on the desktop, no tablet timed; dark specks at the delta's river mouth.

## Built

Each package adds one short entry here: what was built, its review images, and what is left.

### A2: sand, stone floor, sea and surf sheets (2026-12-25)

- **Sheets** in `art/ground/`, one per season, keys `ground-<name>-<season>-<piece>`: `sand`, `stonefloor`, `sea` (the shallows),
  `seadeep`, `mud`, `dune` (dune grass over the grass pieces' own edges) and `surf-0` to `surf-3`; lips for sand, stone floor
  and mud; loose stamps `sand-detail`, `stonefloor-detail`, `mud-detail`, `sea-detail`, and `stonefloor-snow` (winter only);
  `rockpool` a to c.
- **Smooth shore:** `ground-shore-<season>-shallows` and `-surf-0` to `-3` are strips 64 px along the shore (periodic) by 40
  across it. Row 8 is the first sea pixel, rows 0 to 7 are land. Pick the row by distance to the smoothed outline and the column
  by place along it.
- **Order:** sand, stamps, path, grass with its lip, dune, `seadeep` inside the outline, swells, shallows, then one surf frame
  (about 320 ms each). Surf belongs only where the sea meets sand.
- **Palette:** new `home-shore` variants, no new entries (four are left of 256).
- **Review images:** `art-source/build/review/wild/a2-*.png` and `a2-surf.gif`, from `scripts/art/mock_wild_ground.py`.
- **Left:** wiring into the game (engine work); the marsh mud has only been seen as a flat field, not beside its lake.

**A1, the cliff picture set (2026-12-25).** Two families in the farm cliff's rock, brown with a grass lip and grey with a broken
stone lip, in all four seasons with their own snow: faces in three heights (2, 3 and 5 rows; the tall one has a ledge), outer and
inner corners, two wide pieces, a piece where brown turns to grey, rims for the sides and the back, bare rock tops and loose marks.
Names, sizes and placing rules: `src/core/wildcliff.ts`. Sources: `art-source/cliffs/` (the PNGs are the source; the seed is frozen,
the hand pass is `wildcliff-hand.py`). Review: `python3 scripts/art/mock_wild_cliffs.py` writes
`art-source/build/review/wild/a1-<season>.png` and `-3x.png`. Left for E2: the placement in the game.

### A3a: Forest scenery, usable on every wild map (2026-12-25)

- **Pieces:** 48 in `src/core/scenery.ts` (size, footprint, shadow, see through, flat, frames, seasons, stand in): bushes,
  bramble, thicket, ferns, flowers, dead wood, mossy boulders, the giant oak, the toadstool ring in two halves, the Wanderer's
  camp, signpost, log footbridge, stepping stones, jetty in three parts, reeds, bulrushes, sunk log, shore stones.
- **Sheets:** `art/scenery/scenery-small-`, `scenery-` and `scenery-large-<season>`, keys `scenery-<season>-<name>`, anchor
  bottom centre, no shadow drawn in.
- **Seasons:** all four, except bluebells (spring; a small fern stands in), foxglove (not in winter; nothing stands in) and dock
  (not in winter; a grass tuft stands in). The third bush is a holly: green all year, berries in fall and winter.
- **Review images:** `art-source/build/review/wild/a3a-*.png`, from `scripts/art/mock_wild_scenery.py`.
- **Left:** wiring into the game (E2); the Secret Woods pieces (A3b).

**E2, cliffs and scenery markers in the game (2026-12-25).**

- **Cliffs:** on every outdoor map but the farms and the village, a mass of wall cells draws as a cliff (`wildCliffMass` and
  `wildCliffs` in `src/core/wildcliff.ts`, drawn by `src/scenes/art-wildcliff.ts`). Which rock is grey is a list of boxes a map,
  `WILD_CLIFF_GREY`. Past the map's edge the rock is taken to run on. A single column, a single row under 5 cells, and walls that
  touch a placeholder roof or door keep the old tile.
- **For the reshaped maps:** give a mass at least 2 rows (4 for the farm's height, 6 for the tall face), and one more row where a
  top should show; a border at the map's top the same.
- **Scenery:** a marker of class `scenery` with a string `art` (a name in `src/core/scenery.ts`) and an optional bool `flip`, on any
  marker layer. Its tile is the middle of the piece's front row; for an even width it is the tile left of the middle. The map check
  fails for an unknown name and for a footprint tile that is open. Rules: `src/core/scenerymark.ts`; drawing:
  `src/scenes/art-scenery.ts`. Lit pieces: `SCENERY_LIGHTS`, so far the camp fire.
- **Review image:** `art-source/build/review/wild/e2.png`.
- **Left:** the props still drawn as wall cells (benches, posts, the ruined bridges and ferry, the lake's rim), and the rockfall at
  the mines, which reads as plain cliff until it has its own picture.

### E1: the painted ground on every outdoor map (2026-12-25)

- **Ground kinds** (`src/core/groundkind.ts`): the `earth` cells are sand on the delta and the cove, stone in the Quarry, field earth
  elsewhere, with the earth sheets as fallback. Water is sea, still or river by the map's `water` zones.
- **Water:** wild rivers and the sea run on past the map's edge. The sea has no bank, ice or lily pads; `paintSurfEdge`
  (`src/scenes/surf-edge.ts`) draws a stand-in foam line and is the place for A2's surf. Pads float only on still water.
- **Trees:** groups of more than 3 tree cells, or any at the map's edge, are woods as on the farm; smaller ones are bushes
  and saplings. The mountain's are mostly pine and yew. The hedge maps' walls are still stamped (A6).
- **Margins** past the edge on maps with woods on their border; the Quarry, the cove and the hedge maps have none.
- **Winter:** snow covers grass and earth, not sand or stone.
- **Fixed on the way:** the Forest's lake was hidden under a visible collision layer (`collision-lake-frostday`).
- **Review image:** `art-source/build/review/wild/e1.png`.
- **Left:** the surf and the loose sand and stone stamps are not wired in; the Frost Day ice on the lake is still stamped.

### A4: Mountain, Quarry and Lake cove scenery (2026-12-25)

- **Pieces:** 61 more in `src/core/scenery.ts`, whose head comment says how the sets go together: two waterfalls and rapids (4
  frames), the stone footbridge (6 tiles and up) and the plank bridge (ruined, mended) with a near rail of their own, the ravine;
  grey boulders, rock stack, bent pine, heather, waymark, cairn; the rockfall; the stonekeeper's yard; the quarry's derrick, cart,
  rails and gear; willows, cove lantern, bench, glint, ivy, water lilies, mooring post and the ferry (ruined, repaired).
- **Decks are three rows deep.** The plank bridge fills the 6 by 5 lot with its rails, so its first and last row must be closed.
- **Seasons:** all four, except alpine flowers (spring and summer; a grass tuft stands in) and water lilies (not in winter).
- **Treasure chest:** no new picture; the game's own chest (`chest-chest`, `chest-open-chest`) serves.
- **Sources:** `art-source/scenery/`; the PNGs are the source, seeds and `scenery-a4-shape-pass.py` are frozen.
- **Review images:** `art-source/build/review/wild/a4-*`, from `scripts/art/mock_wild_places.py`.
- **Left:** the markers on the maps, and `pit-lantern-lit` and `cove-lantern-lit` in `SCENERY_LIGHTS` with the swap at dusk.

### E3: old saves on reshaped maps (2026-12-25)

- **Each map package** adds this to its map's `properties` when its new layout lands, and raises the number at a later
  reshape: `{ "name": "layoutRev", "type": "int", "value": 2 }`.
- **On load** (`src/core/relayout.ts`), an area saved with a lower revision gets the new map's trees, rocks, weeds, twigs,
  forage and artifact spots as in a new game, and fresh creatures. The Quarry's grown nodes stay where their tile is open.
- **Owned things** (chests, placed pieces, goods on the ground, planted trees, tappers, crab pots) stay, or move to the
  nearest tile reachable from an entry that shuts nothing off. The resume spot and a parked horse move the same way.
- **Planted trees** carry `planted` from now on. In older saves they are told apart by the revision 1 tree spots
  (`src/content/relayout-rev1.json`).

### A3b: Secret Woods scenery (2026-12-25)

- **Pieces:** 25 more in `src/core/scenery.ts`: three elder trees (the spreading oak, the silver beech that turns gold in fall, the
  hollow broken one), the fallen giant, the root arch to walk under, root runs, two fern banks, brown and pale mushrooms, the
  glowcaps (dark and lit), the spirit's stone (asleep and awake), three carved stones, a root and stones for the pool's edge, moss
  and leaf litter. Small ferns, bluebells, reeds, lilies, logs and boulders come from A3a and A4.
- **Sheets:** the four biggest in `scenery-huge-<season>`; the rest in the three older sheets.
- **Sun shafts:** `SUN_SHAFTS`, sheet `art/scenery/scenery-light`, one for all seasons, keys `scenery-light-sun-shafts-a` and `-b`.
  They are drawn over figures and crowns with additive blending, by day in dry weather, at full strength (about 0.45 in winter,
  as snow is bright already), fading in and out over an hour or so.
- **Dim green light:** the mocks multiply the picture by (0.80, 0.91, 0.83) in summer before the shafts are added; the other seasons'
  values are `DIM` in the mock script. It is a proposal for the engine, not built.
- **Night:** `glowcaps` becomes `glowcaps-lit`, and `spirit-stone` becomes `spirit-stone-awake` for good after the gift.
- **Sources:** `art-source/scenery/`; the PNGs are the source, `scenery-secret-woods-shape-pass.py` is frozen.
- **Review images:** `art-source/build/review/wild/a3b-*.png`, from `scripts/art/mock_secret_woods.py`.
- **Left:** the markers on the map (M6), `SCENERY_LIGHTS` for `glowcaps-lit` and `spirit-stone-awake` with their swaps, the shafts and
  the dim light in the engine. The winter bracken is the weakest piece.

### M1: the Forest reshaped (2026-12-25)

- **Map:** `forest.json`, layout revision 2. What moved is in note 72, "Reshaped".
- **Helpers for M2 on:** `scripts/maps/reshape-lib.mjs`: `loadMap`, `Mask`, `curve` and `brush` (roads), `blob` and `outline`
  (glades, shores), `tidy`, `scatterClumps`, `map.scenery` (marker and footprint), `map.move`, `flood`, `ascii`, `map.save` (keeps the
  file's format and raises `layoutRev`). `scripts/maps/reshape-forest.mjs` shows the order: keep-open mask, clear, water, roads,
  cliffs, woods, places, trees, litter, undergrowth. It refuses to run on a map that has scenery.
- **Second pass:** `reshape-forest-2.mjs` cleared the fair's ground, moved its grove north, broke up tree rows, calmed the cliffs and
  curved the jetty road. `map.save({ sameRev: true })` keeps `layoutRev` for a pass over an unshipped layout.
- **Learned:** give a ledge runs of 4 to 8 columns with one row steps and one bend of two (runs of 2 or 3 read as battlements), and
  keep its back edge level; keep festival ground free of trees and litter; leave three rows south of a road or a
  place free of trees, or the crowns hide it; side trails are `earth`, which the snow covers in winter.
- **Review images:** `art-source/build/review/wild/m1-map.png`, `m1-spring.png`, `m1-fall.png`, `m1-winter.png`, `m1-night.png`,
  `m1-festivals.png`.
- **Left:** the Frostday ice, its barriers and the fair's stalls are still placeholder tiles (A6).

### A5: Beach and delta scenery (2026-12-25)

- **Pieces:** 48 more in `src/core/scenery.ts`, whose head comment says how the sets go together: the pier (3 wide) and the dock
  (5 wide) in four parts each, the dock lantern (dark, lit), the tide pool footbridge (ruined, mended, near rope); driftwood, the old
  hull as the Beach's landmark, the beached rowing boat, net rack, crab pots, coil, casks, floats; dune grass, sea holly, thrift,
  seaweed lines, shell grit; sea rocks, a skerry and two sea stacks; tall reed beds, bulrushes, mud banks, the alder, the wattle
  weir, eel traps, kingcups.
- **Reused:** the ferry, the plank bridge (river footbridge), willows, mooring post, stepping stones, lilies, grey boulders, small reeds.
- **Places on today's `delta` map** (marker tiles):
  - Pier, deck x 80 to 82, y 48 to 58: `pier-shore` (81, 48), `pier-middle` (81, 50), (81, 52), (81, 54), (81, 56), `pier-plank`
    (81, 57), `pier-end` (81, 59). The deck is open, the columns beside it and row 59 are closed.
  - Dock, deck x 24 to 28, y 54 to 57: `dock-shore` (26, 54), `dock-middle` (26, 56), `dock-end` (26, 58), `ferry` (26, 59). The
    exit tiles (25 to 27, 58) stay open; (24, 58), (28, 58) and row 59 are closed. **There is no water at the dock today**: M4 must
    bring it to at least x 23 to 29, y 56 to 60.
  - Tide bridge: `tidebridge` and `tidebridge-front` (87, 48). The deck is exactly x 86 to 89, y 44 to 47, all open once mended.
    Rows 43 and 48 are closed from x 85 to 90, and the wall cells south of it (x 86 to 89, y 48 to 51) should be sea.
  - River footbridge: `plankbridge` and `plankbridge-front` (63, 38). Rows 35 to 37 are open, rows 34 and 38 closed from x 61 to 66.
- **Seasons:** all four, except kingcups (spring and summer; small reeds stand in).
- **Winter redrawn:** the A3a and A3b ferns as bent bracken half under snow, the two small bushes and the bramble as dark twigs under
  loads of snow, the toadstool ring dull and snow capped. Same names and sizes.
- **Sources:** `art-source/scenery/`; the PNGs are the source, the seeds and `scenery-a5-shape-pass.py` are frozen.
- **Review images:** `art-source/build/review/wild/a5-*.png`, from `scripts/art/mock_shore.py`.
- **Left:** the markers on the map (M4), and `dock-lantern-lit` in `SCENERY_LIGHTS` with the swap at dusk.

### A6a: the Forest's festivals (2026-12-25)

- **Pieces:** 30 more in `src/core/scenery.ts`, whose head comment says how the sets go together. Spring: seed stall, two swap
  tables, sacks, crates, baskets, flower tub, handcart, signboard, the withy arch. Winter: festival counter, prize table, rope rail,
  brazier (dark, lit), two sledges, fish scale, snow lantern (dark, lit), two snowmen, ice carving, two fishing holes, angler's seat.
  Bunting and its post are in all seasons, with winter colours of their own.
- **Reused:** `camp-bench` for the benches, `cove-lantern` for tall lamps.
- **The four blocks on the lake's east shore are snowmen** (note 82), not a barrier. The rope rail is new dressing.
- **Frozen lake,** winter only: `ground-ice-winter-fill` (256 by 192, repeats both ways), `ground-iceshore-winter-edge` (a strip laid
  out like `ground-shore-*`: row 8 is the first pixel of ice, rows 0 to 7 are land) and 12 stamps `ground-ice-detail-winter-*`.
- **Order:** the field inside the smoothed outline, from map pixel (0, 0); stamps, whole and clear of the edge; the strip by distance
  and place along the shore; then the holes as flat scenery. No pond bank, `pondIce` shelf or lily pads on that day. `lay_ice` in
  the mock is the reference.
- **Review images:** `art-source/build/review/wild/a6a-*.png`, from `scripts/art/mock_festivals.py`.
- **Left:** the markers on the map, the ice in the ground painter, and the lights of `brazier` and `snow-lantern`. The rope rail has no
  piece that runs up the picture.

### E4: speed, the shore, roads and lanterns (2026-12-25)

- **Speed:** cheaper noise, blur and depth rules, and finished ground pictures kept for return visits (`Bake` in `art-terrain.ts`,
  at most 13 million pixels). `createMs` on the desktop: Forest first visit 3438 to about 2.2 s with the roads and M1's map
  (1964 before both), again 1607 to about 370; Hearthwell first 2245 to about 1600, again 1060 to about 250.
- **Shore:** `src/core/shore.ts` gives each pixel its distance to the smooth outline and its place along it; `surf-edge.ts` lays
  the strips by them. Four frames of 320 ms, prepared in blocks of 128 px and swapped. A sand rim where the sea meets a lawn.
  There is no reduced motion setting to stop it by.
- **Stamps:** `src/core/grounddetail.ts` picks them by a stable hash. A path over sand is trodden sand (`troddenCells`); a path
  with sea on both sides is a deck (`isDeck`) and stays a flat strip until the docks stand there.
- **Roads:** on wild maps `path` is drawn as field earth, a little paler than the `earth` trails, with their outline
  (`src/core/wildroad.ts`, `wildEarth` in `art-terrain.ts`). In winter it is neutral trodden snow, trails fainter. The map data,
  the farm and Hearthwell are unchanged.
- **Lanterns:** any piece `x` with an `x-lit` in the table shows it while the village lamps burn (note 129); the glow comes from
  `SCENERY_LIGHTS`. A lit picture's own frames do not play yet (`brazier-lit` has four).
- **Review images:** `art-source/build/review/wild/e4*.png` and `e4-surf.gif`.

### A6b: the green, the hedge maze and the Beach's lanterns (2026-12-25)

- **Hedge walls:** `art/scenery/hedge-maze-fall`, 376 tiles of 16 by 32: 47 shapes by the neighbours, 8 pictures of each whose leaves
  run on from cell to cell. `hedgeMazeKey` in `src/core/scenery.ts` picks the tile. Draw one for every hedge cell and for the row past
  the south edge, lower half on the cell, sorted by the cell's bottom edge, over a 3 px strip of shade. Cells past the edge count as
  hedge, so do not leave the edge open. `lay_hedge` in the mock is the reference. The hedge covers 9 px of the cell to its north.
- **Pieces:** 40 more in `src/core/scenery.ts`, whose head comment says how the sets go together. Fall, the green: bandstand, display
  table, prize counter, cider stall, judge, three guests, apple barrels, corn stook, gourd heap, bale. Fall, the maze: booth,
  scarecrow, gourd stack, gourd, ghost, raven, masked guest; lantern, sign, wicket door and clipped ball on the hedge. Summer, the
  Beach: lantern stall, pole, basket, driftwood bench, three floating lanterns. Both: bonfire and the string of lanterns.
- **Reused:** `bunting` and its post, `camp-bench`, `signpost`, `dock-lantern` on the pier, the village burrows, the game's chest.
- **Places on today's maps** (marker tiles):
  - Green: `bandstand` (18, 6), `show-table` (16, 8), `show-judge` (19, 8), `show-counter` (23, 8), `cider-stall` (10, 12), `camp-bench`
    (6, 14), `show-neighbour` (9, 9), `show-child` (26, 10), `show-baker` (12, 16), `signpost` (17, 20). The table and both stalls are
    3 wide on a closed cell of 1: close the cell on each side. The cider stall hides (9, 9), so move that sight to (7, 9).
  - The green's three roofs are plain houses in no note. The bandstand hides the middle one: drop it, and put a burrow on each side.
  - Maze: `eve-booth` (3, 4), `bonfire-lit` (2, 8), `hay-seat` (1, 7), `signpost` (2, 14). By sight: a `eve-scarecrow`, b `eve-gourds`,
    c `eve-ghost`, d `eve-raven`, v `eve-guest`, `sign-g` `hedge-sign`. The cart home stands on a hedge cell, so it is `hedge-wicket`.
    The chest is the game's own, 7 px higher. Lantern tiles for both years are in the mock.
  - Beach: `lantern-stall` (73, 44), `bonfire-lit` (67, 46), `driftwood-bench` (76, 46). `dock-lantern` beside the pier's deck.
- **Review images:** `art-source/build/review/wild/a6b-*.png`, from `scripts/art/mock_green_hedge.py`.
- **Left:** nothing here: M4 and M7 put them in the game.

### W1: the Forest's festivals and the frozen lake in the game (2026-12-25)

- **Scenery:** `scenery` markers on `markers-seedswap-fair` and `markers-frostday`, their cells in the festivals' collision layers. They
  show with the layer. `scripts/maps/festivals-forest.mjs` is the record; it checks spots, starts, packets, the sides of the holes and
  the ways to them. The `objects-` layers with the wall tiles are gone. `layoutRev` stays 2.
- **The fair's undergrowth** (ferns, foxgloves, dock) moved to `quiet-seedswap-fair`, so it does not hide packets.
- **Ice:** the property `surface: ice` on a `ground-` layer. `src/core/lakeice.ts` has the rule, `src/scenes/lake-ice.ts` paints it over the
  lake's outline in `wildWater`. The kept ground pictures go by the layers shown, so the lake is water again the next day. No
  glints on the ice.
- **Moving pieces:** a lit picture's own frames play now, for any piece with frames, and pieces of a kind are out of step.
- **For the green, the hedge and the Beach:** put markers on the festival's layer and close their cells. `drawFestivalProps` paints no
  squares on a map that has scenery, so give every sight and stall its piece in one go. A service under a piece has no name tag.
- **Review images:** `art-source/build/review/wild/w1-*.png`.

Second pass, the same day:

- **People** stand in small groups that look at something: `looks` beside `spots` in `festival-spots.json` (tables in note 82).
- **Name tags** in a crowd show within 2 tiles of the player only, at every festival (`CROWD_NEAR` in `src/core/labels.ts`).
- **The hunt's packets** are the piece `seed-packet`, eight frames that rise and glint, drawn by `src/scenes/hunt-packets.ts` alone and
  with other players.
- **Light on snow:** a pool is added to the night's colour. At 17:00 that is still bright, so the sum passed full light: a white disc
  with a hard edge. Scenery pools are `soft` now: `softPoolTint` in `src/core/clock.ts` adds only what is missing to a warm cream.
- **Forage** spots follow the festival's layers in the morning too (`respawnAreaForage`), so none lies on the fair's ground.
- **Ice cost:** entering the Forest on Frostday against winter 7, dev server: 3606 and 3081 ms against 3685 and 3077 for a first visit,
  346 and 367 against 383 and 336 for a second. No difference.
- **Play-through:** `scripts/playtest/forest-festivals.mjs` wins the hunt and lands a fish that counts at a hole.
- **Left:** the lamps the player places make the same white disc on snow at dusk, the village included. They are approved (note 129), so
  they are unchanged; the pair is `w1b-village-lamp-before-after.png`. An ice hole takes only a short tap of the cast, since it is the next
  tile (the open cast distance question in note 82).

### E5: cliffs that bend (2026-12-25)

- **Shape:** `src/core/cliffshape.ts` works out the foot, the rim and the back edge of a cliff for every pixel column and lays strips
  of A1's pieces along them. A step of one to three rows is a slanted shoulder, often with a rib of rock; a larger step keeps its
  corner pieces. Outer ends are round, sides, rims and feet wander a little, and a tall wall's rim comes down to a low bench beside it.
  Cells, collision and map files are unchanged. Rock stands at most 6 px over an open cell at a foot; stones lie in the pockets.
- **Ledges** are pieces of their own (`ledge-a` to `-d`, `-l`, `-r`) that start, stop and slant; the tall faces lost theirs. Also new:
  `scree-a` to `-c` and rounder `back-l`, `back-r`. Made once by `art-source/cliffs/wildcliff-soft.py`.
- **Straight on purpose:** a column under a stream or behind a building picture. On a map with side margins a cliff ends at the
  map's side edge; on the others the rock runs on.
- **Drawing:** strips are copied as pixels (`src/core/pixelblocks.ts`); a canvas call for each was twice as slow.
- **Speed of the cliff pass** (desktop, dev server, old to new): Forest first visit 14 to 25 ms, again about the same (8 to 15);
  Mountain first 18 to 45 ms, again 12 to 17 becomes 16 to 26. Most of the first visit is reading the pieces and cold code.
- **For map makers:** steps of one to three rows, at least three columns apart, look best. Steps of four or more keep a hard corner.
- **Review images:** `art-source/build/review/wild/e5-*.png` (old above or left, new below or right).
- **Stairs:** `stairs-2-` and `stairs-3-`, each `low`, `short` and `tall`, in grey, and `stairs-brown-*` the same for brown cliffs; all
  seasons, from `scenery-stairs-seed.py`. They are on no map yet. To place one:
  - The gap between the benches is 2 or 3 open tiles wide and as deep as the face beside it: 2 rows for `low` (a bench 2 or 3 rows
    deep), 3 for `short` (4 or 5 deep), 5 for `tall` (6 or more). In a wider gap the stair stands free and looks lost.
  - Mark the gap's lowest row, on the middle tile, for 2 tiles on the left one. Keep every tile of the way open in `collision`; the
    kerb laps 4 px over the rock on each side.
  - It is flat, under every figure, with no footprint and no shadow. Where the two benches' feet differ, use the higher foot row.

### M4: the delta and the Beach reshaped, with Lamplight Evening (2026-12-25)

- **Map:** `delta.json`, layout revision 2; `scripts/maps/reshape-delta.mjs` is the record. What moved is in note 75, "Reshaped". Lamplight
  Evening's people, props and lights are in note 82.
- **Decks over any water:** on a map with scenery, `path` cells between water are decks: the lake, the river or the sea is painted under
  them, and the pier, dock and bridge pictures are the planks (`deckWater` in `art-terrain.ts`). Give a deck `path` ground, open
  `collision` and close the rows beside it.
- **River mouth:** the dark specks were open sea showing where the surf thins out. The river, the shallows and the open sea now meet
  in long streaks over 72 px, and open sea keeps 26 px off the bank (`surf-edge.ts`, `MOUTH_PX`).
- **Rock pools** are the scenery pieces `rockpool-a` to `-c` (A2's pictures, exported into the scenery sheet).
- **Conditional pictures:** `bridge-ruined`, `bridge-mended`, `ferry-ruined` and `ferry-repaired` are marker layers now. The fisher's boat, nets
  and pots lie on `quiet-lamplight-evening`, with their cells in `collision-quiet-lamplight-evening`, so the shore is clear that evening.
- **The launched lantern** is the painted one and drifts out to sea; it used to float up over the sand.
- **Second pass** (`scripts/maps/reshape-delta-2.mjs`): the cliffs taper in steps of one to three rows instead of ending square, the
  headland's foot stands in the lagoon, dune grass lies in patches without corners, and three more lantern poles light the way in from the
  footbridge on Lamplight Evening. A lamp burns at night by the footbridge, the fisher's hut and the beach cottage.
- **Name tags:** the ferry's and the broken footbridge's fade in near the player (`isPicturedWay` in `src/core/nametags.ts`). They used to
  slide along the edge of the view and lie over the lake. On every map a tag is now held on screen only while its place is in view.
- **Aurelle's song** starts by itself on this map from 21:00 on Lamplight Evening. A song or tale played live now shows the map's festival
  and the night with its lights (`darkenStage` in `src/scenes/HeartEventScene.ts`); it was drawn in daylight with the fisher's boat among
  the singers. Heart events and story scenes still play in daylight. A picture taken by script at 21:00 must close the song first.
- **Left out:** `marsh-alder`; willows, oaks and birches stand in its place. The Beach's grey cliffs would need `WILD_CLIFF_GREY`; they are
  brown like the Forest's.
- **Review images:** `art-source/build/review/wild/m4b-*.png`.

### M5: the Lake cove reshaped (2026-12-25)

- **Map:** `cove.json`, layout revision 2; `scripts/maps/reshape-cove.mjs` is the record. What moved is in note 76, "Reshaped".
- **Landmarks:** the waterfall with stepping stones before it, the willow isle with its lantern, the ferry's inlet, the bench.
- **Stepping stones** are a deck like any other: `path` ground, open `collision`, the water painted under them.
- **A quay beside water:** `pier-shore` and `pier-plank` pieces along a bank, with land on the other side, need no piles.
- **Trees on a cliff top** must be wood cells: a tree marker on a wall cell fails the map check. Wood along the map's edge also fills the
  side margins.
- **Fireflies:** `src/core/fireflies.ts` (where, when, how bright; the count per map is in `FIREFLIES.counts`) and
  `src/scenes/fireflies.ts`. They need a deep night and no rain, and do not fly in winter.
- **Lamps:** `cove-lantern` was in `SCENERY_LIGHTS` already, so the map needed no new light.
- **Review images:** `art-source/build/review/wild/m5-*.png`.

### M7: the green and both mazes (2026-12-25)

- **Record:** `scripts/maps/festivals-green-hedge.mjs`. These maps open on their festival only, so everything lies on the plain layers.
  It checks that no piece takes a person's tile or hides them, that hung pieces have a hedge, and every way. The people are in note 82.
- **Hedge pass:** `src/core/hedgemaze.ts` (rows, rim, wood, night) and `src/scenes/art-hedge.ts`. One picture a map row, sorted by its
  bottom edge, not one a cell. The hedge runs on past the map, one row north and south and two columns at the sides, then a
  dark wood stands round it, so no black shows. No crown reaches over an open cell.
- **Night in the maze** is lighter than elsewhere (`HEDGE_NIGHT`), so the paths can be read between the lanterns at 22:00.
- **Lights:** the hedge lanterns, gourds, booth, masked guest, ghost, sign and wicket; on the green the bandstand, the table and both
  stalls too, since its last hours are after dark (`SCENERY_LIGHTS`).
- **Chest:** the game's own chest, 7 px higher; its lid swings open and it stays open for the year (`drawHedgeChest`).
- **Name tags:** pieces that hang on a hedge hide theirs. "Way Home" and "Cart Home" stay and fade in near the player.
- **Green:** curved roads and wood edges, and two burrows as backdrops: the gardener's west and the retired pair's east, as they lie
  from the green in Hearthwell. They are `OUTLYING` pictures; their doors do not open.
- **Changed from A6b's places:** no gourd at (3, 10) on the plaza, no clipped ball at (18, 13) in the even year (no hedge north of it),
  no `hay-seat` at (14, 15), (21, 11) or (29, 10) on the green, and strings of lanterns in place of bunting by the way in.
- **Playtest:** `scripts/playtest/green-hedge.mjs [green|odd|even]` takes the pictures and walks each maze to its chest with the keys.
- **Review images:** `art-source/build/review/wild/m7-*.png`.

### R1: the Forest's independent review (2026-12-25)

- **Verdict:** ship after fixes, 88 percent sure that a player coming from Stardew enjoys it. An old save made with `main`'s code loads
  without trouble. Pictures: `art-source/build/review/wild/rf-*.png`.
- **Fixed:** stones, weeds, twigs, stumps and logs draw their season's pictures on every wild map (`clutterDrawn` in
  `src/scenes/farm-draw.ts`), no longer on the farms alone; the tag of an exit at a map's edge shows only near it on every outdoor map;
  meadow rims wander on wild maps, so none ends in a square corner; the scenery log at (100, 45) that looked like the Secret Woods log
  is gone; the grass strip by the jetty is two cells wide, so its edge curves.
- **Left:** bare cliff tops and the straight right end of the east ledge (102 to 119, 34 to 42); no light at night at the farmstead and
  the tower; the onion bank looks like a tidy crop field; 19 closed cells south of the log corridor look open (x 0 to 9, y 17 to 19);
  a birch half hides the milestone (72, 45); name tags cover heads.
