# 147 Wild areas art

Status: **settled** (owner, 2026-12-25), built 2026-12-26; the owner has not looked yet. The goal: no placeholder art left on any outdoor map. Done when Claude is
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
  Since 2026-12-31 (owner) the Forest, Mountain, delta and cove have none: too many had crept in with the finished art, and
  they looked the same as the real ones (note 72). The Quarry's eleven remain.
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
| A3 | Forest and Secret Woods scenery | A3a (Forest) and A3b (Secret Woods) drawn 2026-12-25; A3b on its map by M6 |
| A4 | Mountain, Quarry and cove scenery, waterfall | drawn 2026-12-25; the cove's on the map by M5 |
| A5 | Shore and marsh scenery, docks, bridges, ferry | drawn 2026-12-25, on the map by M4 |
| A6a | The Forest's festivals: Seedswap Fair, Frostday, the frozen lake | drawn 2026-12-25, on the map by W1 |
| A6b | Beach lamps, hedge and green | drawn 2026-12-25; the Beach's on the map by M4, the green's and the hedge's by M7 |
| A6c | Hearthwell's own festivals and the hall's Midwinter Feast | drawn and on the maps 2026-12-25 |
| W1 | The Forest's festivals and the frozen lake in the game | built 2026-12-25 |
| M1 to M7 | Reshaped maps: Forest, Mountain, Quarry, delta with the Beach, cove, Secret Woods, festival maps | M1 (Forest), M2 (Mountain), M3 (Quarry), M4 (delta with the Beach), M5 (cove), M6 (Secret Woods) and M7 (the green and both mazes) built 2026-12-25 |
| F1 | Woodland farm: the real cottage, the cave's rock face, roads, trees in groups | built 2026-12-25 |
| W3 | Borders between maps: one road, the narrow way to the Secret Woods, quick first visits | built 2026-12-26 |
| R | Old saves on new maps, all seasons and night, performance, whole game consistency review | done 2026-12-26, see R7 |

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
  Since note 165 only the outer 4 tiles of the Forest's, the mountain's and the delta's woods are solid; the trees inside are
  trees to chop.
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

### M2: the Mountain reshaped (2026-12-25)

- **Map:** `mountain.json`, layout revision 2, by `scripts/maps/reshape-mountain.mjs`. What moved is in note 74, "Reshaped".
- **Engine:** the Mountain's `earth` cells are stone; grey rock also from x 66 east; no back rim where a stream crosses a cliff's
  top; the lit pit lantern and the cairn glow at night (`SCENERY_LIGHTS`).
- **For the next maps:** water under wall cells of brown rock shows as a stream on the top, so a fall needs no gap in the mass (grey
  tops hide it). A water zone must hold a place to cast from. Two walls with two or three closed rows between them read as a
  terraced mountainside.
- **Review images:** `art-source/build/review/wild/m2-*.png`.
- **Second pass (E5's cliffs and stairs):** `scripts/maps/reshape-mountain-2.mjs`, same revision, as nobody has played the layout. Stone
  stairs where a road climbs a ledge: brown and tall at (20, 32) up to the lake, grey and tall at (63, 31) up to the mine, brown and
  short at (23, 57) on the lower shelf, each in a gap of 3 tiles. The benches beside them reach the stairs and step by one or two rows;
  the two lower shelves in the west are one ledge now. Above the mine stair the road is bare stone. Ten pit lanterns stand along the
  roads, at the forge, the footbridge and the stairs. Heather, shrubs and grass tufts on the bare tops.
- **Tags:** a name tag of a place out of view no longer slides in at the screen's edge (every map), and the broken bridge has one tag,
  shown near it only.
- **Grey rock** on the Mountain starts at x 58 for the lower benches, so the mine stair stands between grey ends.
- **Review images of the second pass:** `art-source/build/review/wild/m2b-*.png`.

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

### M3: the Quarry reshaped (2026-12-25)

- **Map:** `quarry.json`, layout revision 2, by `scripts/maps/reshape-quarry.mjs`. What moved is in note 78, "Reshaped".
- **Engine:** a map whose whole south edge is grey rock runs on under the toolbar (`rock-margin.ts`, one call in `paintWoods`); the
  Quarry's pool is rain water, with no fish and no crab pots (`isRainPool`).
- **For the next maps:** the dev server does not watch files under `.claude/`, so restart it after each change in a worktree. A `maple`
  tree marker is drawn as a birch. A round patch of grass under about 5 tiles wide reads as an egg in winter: lay it along a wall.
- **Review images:** `art-source/build/review/wild/m3-*.png`.
- **Second pass (E5's cliffs and stairs):** `scripts/maps/reshape-quarry-2.mjs`, same revision, as nobody has played the layout. Grey
  stairs, each in a gap of 3 tiles: tall at (16, 17) up to the camp, tall at (51, 16) up to the lookout, short at (45, 36) down to the
  cut. The rails keep a ramp of their own, a cutting 3 tiles wide. The lump of rock in the east wall is gone, and the benches step by
  one to three rows. Grass lies along the foot of the rock in place of round patches. Two more lanterns, at the feet of the
  lookout stair and the stair to the cut; ten in all, so the far corners stay dark.
- **Review images of the second pass:** `art-source/build/review/wild/m3b-*.png`.
- **Left:** where a bench ends against the map's side wall, its face stops in a hard upright line (E5's inner corner). A pine hides it
  in two places. The fire painted into the tent's picture gives no light at night.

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
  with a hard edge. Scenery pools are `soft` now (reworked in A6c, below).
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
  seasons, from `scenery-stairs-seed.py`. The Mountain has three (M2). To place one:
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
- **Name tags:** the ferry's and the broken footbridge's fade in near the player (R2's rule for every place out of doors). They used to
  slide along the edge of the view and lie over the lake. On every map a tag is now held on screen only while its place is in view.
- **Aurelle's song** starts by itself on this map from 21:00 on Lamplight Evening (since R4 also after the player's launch). A song or tale played live now shows the map's festival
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

### R6: the review of the Secret Woods, the green and both mazes (2026-12-25)

An independent reviewer said ship after small fixes: Secret Woods 90, green 90, mazes 92 percent. Done:

- **Secret Woods:** a lighter night of its own (`WOOD_NIGHT`).
- **Way Home** hangs below its signpost, for the party arrives just above it.
- **Tags:** a place that is its own sign no longer takes room when tags are stacked. In the odd maze the chest's hidden tag had pushed
  Cart Home off its wicket.
- **Even maze:** a gourd and the signpost shut off the plaza's south end; the gourd stands at (1, 15) now and a test walks every plaza tile.
- **Left:** the odd maze's chest shows on the first screen (the maze's size is older than this work); names crowd at the cider stall.

### M6: the Secret Woods reshaped (2026-12-25)

- **Map:** `secret-woods.json`, layout revision 2; `scripts/maps/reshape-secret-woods.mjs` is the record. What moved is in note 73,
  "Reshaped".
- **Landmarks:** the hollow elder by the way in, the spirit's stone under the silver beech in a ring of carved stones, the fallen giant, the
  root arch, and behind it the great oak and the pool.
- **Dim green light and sun shafts:** `src/core/woodlight.ts` holds the values and the places, `src/scenes/woodlight.ts` draws them. The
  dim starts from the mock's `DIM`, a little deeper; it is about half as strong in the rain and gives way to the night's own colour.
  The five shafts come through on sunny days only, from 7:00 to 8:00, and go in the hour before the sky darkens; 0.45 in winter.
- **Coloured light:** a scenery light may have its own colour (`SCENERY_COLOURS` in `scenerymark.ts`, `colour` on a `Glow`). `glowcaps`
  light at lamp time (E4), pale green, 2 tiles; the awake stone gives a gold light of 3.
- **A picture that waits for a flag** is a marker layer with `when`, beside one with `unless`: `spirit-asleep` and `spirit-awake`. After an
  Action that raises a flag the scene draws the layers that waited and fades them in (`wakeScenery` in `art-scenery.ts`); it works for
  any map.
- **Tree mix:** `ELDER_WOODS` in `groundkind.ts`: oaks and yews, few birches. No meadows grow here (`hasMeadows`): under this
  light their tall grass read as a wheat field.
- **Fireflies** fly over the whole floor here (`FIREFLIES.everywhere`), not by the water alone.
- **Its own night (review R6):** `WOOD_NIGHT` in `src/core/woodlight.ts`, lighter and greener than the valley's, with one for rain. With the
  common night colour the player and a gloop vanished between the pools.
- **Learned:** an elder's crown is 7 rows deep, so its foot belongs at the south end of a band of wood; low growth with closed cells, not
  trees, goes south of a way in.
- **Review images:** `art-source/build/review/wild/m6-*.png`.

### A6c: Hearthwell's festivals and the hall's feast (2026-12-25)

- **Pictures:** `scenery-hearthwell-seed.py` and the shape pass `scenery-a6c-shape-pass.py` (both frozen); sheet by
  `scripts/art/mock_hearthwell_festivals.py`. A6a's and A6b's bunting, tubs, benches, fires and lanterns are used again.
- **Placement:** W1's way, recorded in `scripts/maps/festivals-hearthwell.mjs`; `layoutRev` is unchanged. The `objects-` layers of
  the five festivals are gone, and so is `ground-night-market-pier`: the planks are a flat piece and stay walkable.
- **The old feast props are gone** (`props` in `festival-spots.json`, `festivalprops.ts`, `drawFeastProps`): they drew a table over the
  inn and closed row 56. The collision layers do the blocking now.
- **Light:** a tall piece's light can hang above its foot (`LIGHT_RISE` in `scenerymark.ts`).
- **The hall** keeps its painted Long Table; the food and candles are pieces on it.
- **People** stand in groups with `looks`, as W1 did (tables in note 82); no one stands in front of the food.
- **Soft pools** are laid over the night's colour, not added to it (`SOFT_POOL`, `softPoolAlpha` in `src/core/clock.ts`), so they stay
  warm on snow and where they overlap. This replaces W1's `softPoolTint`, for the Forest's festivals too.
- **The feast evening in the hall** is lit by the tables, trees and the great hearth, under its swag `hall-mantel`. The violet around
  it is the indoor night of note 131, the same every evening.
- **Review images:** `art-source/build/review/wild/a6c-*.png`.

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

### R2: Hearthwell festivals' independent review (2026-12-25)

- **Verdict:** ship after fixes, 85 percent. Pictures: `art-source/build/review/wild/rh-*.png`, after the fixes `a6d-*.png`.
- **Fixed, the Hat Parade:** both lanes run over the bridge's deck (rows 60 and 61); people walk round the new pieces to and from
  the line (a test checks every way, the player's too); everyone wears a hat; the clock runs on for a late player's extra lap, which
  stopped half way with the input off; the green counts as the square, so whoever starts the march at Cuthbert's falls in at once.
- **Fixed, all days:** whoever crossed an arch bridge was hidden behind the whole picture, not its near parapet alone, since the
  sheet's cells grew (`ARCH_SIZE` in `art-village.ts`).
- **Fixed, name tags:** on every map out of doors but the farm, the tag of a door, counter or board fades in only near it (4 tiles for
  a service, `SERVICE_NEAR`).
- **Fixed, the rest:** counters and the cake table close at 18:00; the costume stall says a line; Cake Day's text speaks of baking;
  the Night Market's fire and river lanterns burn while the lamps do, none on the bank; Hattie stands before the inn, and at the
  feast Fitch, Wren, Marl and Maren stand where they are seen.
- **Left:** the market's keepers stand in their booths by day too, as they are part of the booths' pictures: an unstaffed booth needs
  its own picture. Its lamps, fire and lanterns light at dusk, at about 16:00, an hour before it opens.

### R3: the Mountain's and the Quarry's independent review (2026-12-25)

- **Verdict:** Mountain ship after two small fixes, 90 percent; Quarry ship, 85 percent. 1,060 old saves made with `main`'s code lost
  nothing. Pictures: `art-source/build/review/wild/rmq-*.png`.
- **Fixed:** the cart waits at its stop and the rails lead to it; an old save made in the mine yard keeps its place (`relayout.ts` asks
  `holdsOf`, so the cleared rockfall and the bridge count); a bit of road at the plank bridge's east end; a lantern at the village end.
  Record: `scripts/maps/reshape-mountain-3.mjs`.
- **Left:** brown rock meets grey in an upright seam at x 58, rows 26 to 31; square grass corners by the shore in winter, near (37 to 39,
  24) and (20, 17); hard upright rock ends in the Quarry at (57, 33 to 36) and (6, 35); its moss stays green on snow; its middle floor is
  a little empty.

### R4: the delta's, Beach's and cove's independent review (2026-12-25)

- **Verdict:** delta and Beach ship after fixes, 88 percent; cove ship, 92 percent. Pictures: `art-source/build/review/wild/rbc-*.png`, after
  the fixes `m4c-*.png`.
- **Fixed, Lamplight Evening:** the launch line holds every shore tile that faces the sea (row 52 too), and the lantern is set down on the
  water; the map is drawn as late dusk from the moment the player is in, and Aurelle's song follows the player's own launch (Claude's
  decision, rules in note 82); the festival's people stay on the song's stage.
- **Fixed, every wild map:** a road that leaves the map runs on through the margin with its verges, no trees across it (`roadExits` in
  `src/core/edgewoods.ts`); heart events and songs show the standing trees as the player left them, thinned while they hide one of the
  cast (`src/scenes/stage-trees.ts`), where only their shadows lay.
- **Fixed, the rest:** the lamp at the elf's cottage stands along the path at (73, 28); a river's ice thins out over 64 px toward the sea,
  and its water gives way to the sea in tongues, not along a line. Record: `scripts/maps/reshape-delta-3.mjs`.
- **Left:** the ivy gully in the cove (x 45 to 46, y 9 to 14); in winter the trees past a map's
  north edge end in a straight line where the map's own snow begins; scenes on the farm's own maps still show no standing trees.

### F1: the Woodland farm (2026-12-25)

- **Found:** the barn, coop, greenhouse, silo, stable, cabins, bin and mailbox drew already. Still placeholder were the farmhouse, a
  building left in the south east from before the hall and sawmill moved to Hearthwell (no door led anywhere), and the cave and the
  Forest road, two black tiles at the top edge.
- **The real cottage (Claude's decision):** the home looks the same on both farms and grows with its upgrades. It needs 11 by 4
  closed tiles where the old house had 6 by 4, so 20 tiles closed, four of them soil, which came back at the field's edge. One
  row behind the roof stays open; the Standard farm has two, but here the map ends.
- **Stumps:** six large ones as before; (1, 1) is now at (2, 16) and (11, 3) at (25, 6).
- **Old saves** (`src/core/relayoutfarm.ts`, called by `relayout.ts`; places in `src/content/relayout-farm.json`): `layoutRev` works on
  farm maps now, saved as `farmLayoutRev`. A farm is not rebuilt. Only what stands on closed ground moves, to the nearest free
  tile that can be walked to: chests, machines, placed pieces, sprinklers, trees, bushes, crops, grass, goods, coop, barn, stable,
  greenhouse, cabins, ponds, the horse and the player. A crop with no soil left comes back as its seed, or as the crop if ripe.
  The two stumps keep their state. Wild rocks, weeds and twigs there are gone. The Standard farm has no revision, so nothing runs.
- **Cave:** the Standard farm's cliff pieces on the border row; the part above the map's edge is a picture of its own (`art-cliff.ts`).
- **Map:** `scripts/maps/reshape-woodland-farm.mjs`. Roads to the Forest, the cave, Hearthwell and the Beach; the same 46 trees in
  groups of oak, birch and pine (a new game only); bushes and ferns on tiles that blocked before. New road tiles are not on the
  `paths` layer, so a tree may still be planted there.
- **Review images:** `art-source/build/review/wild/f1-*.png`.
- **Second round, 2026-12-25 (Claude's decisions, `scripts/maps/reshape-woodland-farm-2.mjs`, still map revision 2):**
  - *Roads* are field earth, two tiles wide, as the tracks of the Standard farm and the Forest, so they take the same soft outline;
    only the gates' own cells are the pale path. In winter snow covers them, as on the Standard farm. The lane between the fields
    bends: 30 soil tiles became road and 30 came back in the holes of the south field (still 374), with grass verges that can be
    tilled. A crop on such a tile moves to the nearest free soil in an old save.
  - *The Beach road* leaves the lane and runs through the gap in the south field; the old way round by the south border is grass.
  - *The Forest gate* is three wide, so it is walked through without Action.
  - *The ancestors' shrine* stands in the south west glade, stone at (6, 24). Note 83 left Woodland out only because its map was a
    stub. Without it the year 3 scene played but nothing showed the candles, no Diamond could be set and the daily ore was lost.
  - *The festival sign* was a brick tile on the Standard farm, (74, 16), and nothing here, (36, 14); both draw the Forest's signpost.
- **Review R7, 2026-12-26:** an independent reviewer said ship after two fixes, 80 percent (the doubt is room to farm). Done: the cave's
  mouth moved from (36, 0) to (33, 0), out from under the clock (`reshape-woodland-farm-3.mjs`; an old save clears the step before
  it), and a large stump goes on soil rather than back into the house when a packed farm has no other room. For the owner: the farm
  has 374 soil tiles against the Standard farm's 3,513, as before this work. The pale gate cells stay, as on the Standard farm.
- **Left:** no spouse's corner. The routes name the map `farm`, so on this farm a spouse is not seen from 6:30 to 7:30 (the yard) and,
  on a fair evening, from 18:00 to about 21:30 (the corner), and the corner's props are missing. Rain, snow and winter evenings are
  spent indoors and work.

### W2: Hearthwell dressed (2026-12-26)

Every choice here is Claude's; the owner has not seen it yet. Lots, streets, square, river, doors, routes, stages and festivals are as they were.

- **Trees:** the 40 cosmetic oaks of note 77 were never drawn. Hearthwell does not become a `wild` map, since that would give it chopping,
  foraging and a saved world of its own. Its trees are scenery pieces (`tree-oak`, `-birch`, `-pine`, `-yew`, `-apple`, `-cherry`) in the
  finished tree art, one closed tile each; the wood round the edges is drawn by the Forest's painter (`hasWildWoods`). No axe works on them.
- **The great oak** stands on the green's west bank at the south of the square, not on the square's island: every festival and most
  scenes there use the island's tiles, and its crown would hide the ribbon pole, the feast tree and the people.
- **Gardens by resident** (note 126): stone benches and a carved stone for the dwarf's library, an orchard by the farm road, herbs behind
  a wall for the healer, flowers for the hatter, vegetables for the store, the inn and the burrows, stone for the smith, timber for the
  sawmill, benches at the hall. The beds are planted anew each season from the crop pictures (`scenery-village-seed.py`).
- **Light:** each house has a `<building>-lit` picture of its window glass, shown with the village lamps, and small soft pools
  (`src/core/villagelights.ts`). The ruined hall stays dark and lights once it is restored. About 38 lanterns stand on streets, bridges
  and round the square, none in its middle.
- **Inn:** `inn-fall.png` turns the turf roof as its neighbours' do. No note said the green was meant.
- **Closed tiles and old saves:** `layoutRev` 2. A player or a parked horse left on a tile that is closed now moves to the nearest open one.
- **Record:** `scripts/maps/reshape-hearthwell.mjs`. **Review images:** `art-source/build/review/wild/w2-*.png`.
- **Second round, 2026-12-26 (W2b, after an independent review; Claude's decisions):**
  - *Homes on the wild maps:* the Forest's farmstead and tower, the fisher's hut and the elf's cottage have lit windows, the Mountain's
    forge its fire and wall lamp (`villagelights.ts`). Four lanterns in the Forest, two by the farmstead and two at the main crossing
    (`scripts/maps/lanterns-forest.mjs`); the rest of the Forest stays dark.
  - *Winter pictures:* the inn's turf and the grass on the hall's terrace had kept their summer greens; they take their neighbours' tones, and
    the terrace's ends are ragged. No other building's winter picture had bright green left.
  - *The wedding* (`src/core/weddingdress.ts`): a flower arch over Cuthbert, a runner with petals, garlands, hay seats and tubs, in the season's
    flowers; in winter evergreen, berries, benches and candles. Pictures of the scene only: no tile, place or line changed.
  - *North west lawn:* 25 trees in six clumps with open glades, for 27 single ones (`reshape-hearthwell-2.mjs`). `layoutRev` stays 2, since
    the player and the horse are looked over on every load.
  - *Pools on snow* fall off from their middle and reach a third further, on every map in winter, so no disc shows. The square has a lantern on the
    well and the stall, and a faint light in its middle that is left out while a festival stands there.
  - *Woodland farm:* the oak at (11, 10) stood before Dilly and the pet on their first morning; it is at (31, 15) in a new game.
- **Left:** the bridge into the square has no lantern on its east side, and the floor of the green stays open for weddings.

### W3: borders between maps (2026-12-26)

What a player saw jump on the way from map to map, after the final review (`final-borders-*.png`). All decisions are Claude's.

- **One road colour:** every earth road is the plain field earth Hearthwell's were approved with. The wild maps' paler dust (E4) and the
  farms' cream path tiles are gone. No map file changed: `path` cells are only drawn as field earth, with the soft outline, on both farms
  too (`wildEarth` in `art-terrain.ts`), and a farm's road runs on through the margin. The path's pebbles and worn rim
  (note 119 step 12.14, `pathedge.ts`) went with the cream tiles.
- **One winter track:** ruling G9's packed snow, fill and rim, on the wild maps' roads and earth trails. Stone floors and sand stay. On the
  Woodland farm, whose roads are field earth, the earth that leads on from a gate is track as well; the Standard farm's other field
  earth stays under the snow (note 120 ruling 4).
- **Not a stream (W3b, after the review):** the track is only a little bluer and darker than the snow. No blue line at its rim: the edge is
  broken snow with bare earth here and there. On it lie thin patches of snow and, at the rim, dry grass, on every map alike
  (`wintertrack.ts`). Cart ruts were tried and read as cracks in ice.
  The owner had the painted boot prints removed on 2026-12-30: they were there before anyone walked, and the player leaves none.
- **Exits:** a map edge that leads outdoors is walked through however narrow (`doorstep.ts`), so the Forest's 2 tile way to the Secret
  Woods needs no Action. The log still shuts it. A test walks every edge exit of every map both ways. Not at an edge, so
  still by Action: the ferry, the carts of the festival maps, and doors, the Woodland farm's cave among them.
- **First visits (W3b):** the ground of the maps next door is painted ahead (`bake-ahead.ts`), as follows:
  - The slow sums (grass tones, woods floor, outlines, ponds, drifts) go to up to three workers (`core/awayjobs.ts`, `away.ts`). Without
    workers the game does them itself. The painting left on the game's thread fell from about 1.8 s to 0.6 s for the summer Forest.
  - The way out the player walks towards comes first (`core/ways.ts`); what was begun for another map is kept.
  - It takes 4 ms of a frame while walking and 8 at rest, and up to 9 and 13 when the frame has time left.
  - It starts on the title and new game screens, and from indoors it paints the maps round the one outside.
  - A map that is not done when the screen is dark is finished there bit by bit, for 3 s at most, not in one long stop.
  - Up to 22 million pixels of finished ground are kept (88 MB, was 52), so Hearthwell and its neighbours all stay.
- **Times (W3b)**, fresh game without the title screen, production build, headless, middle of three runs, from leaving to the first
  frame there (200 ms of it the fade out). "Longest stop" is the longest frame on the way:

  | First visit | Without W3 | Now | Longest stop, without and now |
  | --- | --- | --- | --- |
  | Farm to Forest, 8 to 9 s of walking | 2.7 s | 1.1 s | 2.3 s, 0.6 s |
  | Farm to Hearthwell, 6 s | 2.2 s | 0.9 s | 1.9 s, 0.4 s |
  | Hearthwell to Mountain, 30 s | 1.4 s | 0.5 s | 1.1 s, 0.3 s |
  | Farm to Forest, left at once | 3.1 s | 2.5 s | 2.5 s, 0.5 s |
  | Farm to Hearthwell, left at once | 2.5 s | 1.9 s | 1.9 s, 0.4 s |
  | Winter, farm to Forest, 8 s at the gate | 4.3 s | 0.9 s | 4.0 s, 0.5 s |
  | Winter, farm to Hearthwell, 10 s | 4.0 s | 0.7 s | 3.7 s, 0.3 s |
  | Winter, Hearthwell to Mountain, 30 s | 2.3 s | 0.6 s | 2.0 s, 0.2 s |

  On the dev server farm to Forest is 2.8 s without W3, 1.6 s with the first W3 and 1.0 s now; the review's 5 s was not seen again.
  After 6 s on the title screen, leaving for the Forest at once takes 0.9 s.
- **Left on speed:** walking frames in the headless browser, which draws in software, went from about 37 to 45 ms in the middle. Not
  yet tried on a tablet, nor the workers in the desktop app. Making the sprites on arrival (0.3 to 0.5 s) is the stop that is left.
- **Review images:** `art-source/build/review/wild/w3-*.png`, and `w3b-*.png` for the winter track before and after.

### R7: the final review (2026-12-26)

An independent reviewer's scores: the art works 94, consistent across the game 93, a Stardew player enjoys it 90. Nothing had to be
fixed before the merge. All exits of two loops round the valley worked in summer and winter. First visits took 0.7 to 1.2 s on the dev
server under load, with a longest stop of 0.6 s.

Left, can wait:

- ~~**Winter nights:** the track almost vanishes between lamps.~~ Done 2026-12-29: the track and its broken edge are a step darker and
  greyer, above all in blue, the one colour the night leaves (`wintertrack.ts`). The night light is untouched.
- ~~**Winter drifts:** the blue outline is loud, some sides are stepped and upright.~~ Done 2026-12-29: no outline, only a pale broken
  shade at the foot (below and right); the noise lies askew and bends away from roads and walls, so sides are round (`drifts.ts`).
- ~~**"Cart" label** with no cart drawn: before Hearthwell's inn and on both farms.~~ Done 2027-01-01: `travel-cart` stands at all three;
  the inn's stop moved one tile north, off the road. The village hall's stop is still bare: the ending walks over it, so it needs another spot.
- **Woodland farm:** road and field are the same earth in spring and summer.
- **Not checked by this reviewer:** autumn, rain, a tablet, the desktop app; the cove, the Beach, the mazes and the festivals only by playtest.
