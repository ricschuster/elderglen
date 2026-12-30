# 127 Hearthwell town plan

Status: **settled, revision 2** (owner, 2026-12-06, the same day as revision 1). Where each
building of note 126 stands in Hearthwell, which roads lead to it and where the town's exits
are. Revision 1 (the lots and streets under "Built" below) is superseded by this one; it
replaces the lots, streets, square and exits of note 77, and the inner river of note 77 now
runs unbroken under stone bridges. Built in the village build (map JSON, doors, entries,
villager routes, the painter's earth roads), not before.

Drawn by the owner in the town planner page
(<https://claude.ai/artifact/SCEYiXv5jZHbTYrABCrd6v>, a sketch tool, not the source). The
mock of revision 2 is `KF_CAM=all KF_LAYOUT=<layout json> KF_ROADS=earth node
scripts/playtest/keyframe-village.mjs <out>`; the approved picture was
`village-map-roads-earth-2x.png` (layout `village-layout-v4.json`, both in
`art-source/build/review/`, not committed).

## Ideas behind it

- **A tight town** (owner): the same 120 by 110 map, the shops and homes drawn in round
  the square and the middle bridge. The Outpost, the Long Table and (a little) the healer
  stay apart.
- **Every house a home** (owner, the Stardew option): homes stand on the square, the
  gardener's burrow and the inn on its north side, the retired couple's burrow east of the
  island avenue. The three burrows still stand apart (note 19, decision 14).
- **The Outpost by the broken bridge:** its watch tower looks out on the ring 2 road; its
  door opens on the cart road where travellers arrive.
- **The Long Table a little off the town**, north on the island at the head of the island
  avenue, with its own road north to the Mountain.
- **Old towns grew** (owner): no road wider than 3 rows, and none ruler straight. Roads are
  packed earth tracks (the square's ground and its wandering outline), swelling and thinning
  between 2 and 3 rows, drifting up to about 1.5 tiles off their line; where lots front a
  road its near edge stays on their feet. Each door has a short track down to its road;
  junctions widen a little.
- **One bridge:** every inner river crossing (north street, cart road, south street) is
  the same stone humpback (note 125 BR4), its deck cut to a 3 row road. The inner river runs
  unbroken from the map's top edge to its bend.

## Lots

Tiles, x and y of the top left corner, width by depth; the door is on the bottom row and
opens south onto the road below.

| Lot | x, y | Size | Door | Faces |
| --- | --- | --- | --- | --- |
| library | 20, 36 | 10 by 8 | (25, 43) | North street, its quiet west end |
| burrow-young | 32, 38 | 8 by 6 | (36, 43) | North street |
| smithy | 41, 36 | 10 by 8 | (46, 43) | North street, by the mountain road |
| hatter | 34, 52 | 10 by 8 | (39, 59) | Cart road |
| general-store | 45, 52 | 10 by 8 | (50, 59) | Cart road, last before the middle bridge |
| burrow-gardener | 63, 54 | 8 by 6 | (67, 59) | Cart road and the square |
| inn | 71, 50 | 14 by 10 | (78, 59) | Cart road and the square |
| burrow-retired | 89, 54 | 8 by 6 | (93, 59) | Cart road, east of the island avenue |
| outpost | 97, 52 | 12 by 8 | (103, 59) | Cart road, beside the broken bridge |
| stall-yard | 96, 64 | 11 by 8 | (101, 71) | Below the Outpost, south of the cart road |
| healer | 45, 67 | 10 by 8 | (50, 74) | Healer lane (moved 1 north with its lane, owner 2026-12-07) |
| sawmill | 42, 78 | 14 by 10 | (49, 87) | South street by the sawmill path; the wheel at x 56 to 58, rows 84 to 88, clear of the south bridge |
| hall (Long Table and west wing) | 77, 6 | 20 by 10 | (87, 15) | Its forecourt |
| forecourt | 79, 16 | 16 by 3 | (87, 18) | The hall road and the island avenue |

- Swapped by the owner: the healer and the sawmill (the healer north, on its own lane; the
  sawmill south, its wheel on the river above the south bridge).
- The burrows grow from 6 by 5 to 8 by 6 (note 126, sizes ruling).
- The hall picture is about 13 tiles tall on a 10 tile lot; the lot top at y 6 leaves room.

## Roads

Each a box the track wanders in (x, y, width by depth, tiles); at most 3 rows wide.

| Road | Box | Notes |
| --- | --- | --- |
| Cart road | 0, 60, 109 by 3 | Farm exit to the broken bridge; middle bridge at x 56 to 62 |
| North street | 18, 44, 71 by 3 | Library to the island avenue; north bridge |
| South street | 30, 90, 41 by 3 | West avenue to the river's bend; south bridge |
| West avenue and south road | 30, 44, 3 by 64 | North street to the Delta exit |
| Mountain road | 51, 0, 3 by 47 | Mountain exit down to the north street, west bank |
| Island avenue | 86, 19, 3 by 58 | Forecourt south past the inn and the square |
| Hall road | 73, 0, 3 by 19, and 73, 16, 6 by 3 | Second Mountain exit down to the forecourt |
| Healer lane | 30, 76, 26 by 2 | West avenue to the healer's door |
| Sawmill path | 48, 88, 3 by 2 | Sawmill door to the south street |
| Bottom path | 30, 107, 5 by 2 | The avenue's foot at the Delta exit |

**The square:** 64, 63, 22 by 13, a rounded earth patch in that box meeting the cart road,
the oak on a grass island at its middle, lamps at its corners, benches and flowers round
the oak. The inn and the gardener's burrow face it across the cart road.

## Exits

| Exit | Edge tiles | Reached by | Notes |
| --- | --- | --- | --- |
| Farm | x 0, y 60 to 62 | Cart road | |
| Mountain | x 50 to 54, y 0 | Mountain road | Note 74's `to_hearthwell` |
| Mountain by the hall | x 72 to 76, y 0 | Hall road | New. Note 74 takes a second entry east of its river |
| Delta | x 30 to 36, y 109 | West avenue | South edge; entry (31, 108) |
| Ring 2 (staged) | x 119, y 60 to 62 | Cart road over the broken bridge | Staged |

## To keep in mind (Claude's notes)

- **Earth roads need no painter change:** the earth painter (`earth-edge.ts`) already
  draws the wandering outline. The bridges' road decks are sand in the picture today; the
  art step redraws them in earth and 3 rows deep.
- **The key frame painter** draws grass where the inner river runs north of a causeway (row
  30); with the river unbroken the map build must check the painter draws the water.
- **The square needs pictures:** a well, a market stall, fences.
- **Building it** moves lots, doors, `from_<id>` entries, interior exits, villager routes
  and schedules, the mill wheel region and the tests that pin revision 1's coordinates.

## Pictures in game (revision 2, 2026-12-07)

The owner's ask: place the village building pictures in Hearthwell. Rulings (Claude, after
the cottage pattern, note 125 step 6 A4):

- **C1 Anchor on the door.** Each `lot-<id>` region draws its sheet picture
  (`export_glimpse.py` BUILDINGS) with the picture's anchor, the door's foot, at the
  bottom centre of the lot's door tile. Anchors are picture pixels; the sheet cell is
  padded to 288 by 224, so place with `footOrigin`, never with the cell's own rows.
- **C2 No shell.** The placeholder shell tiles under a drawn picture are not stamped, as the
  cottage's footprint is not. Where a picture is missing, the shell stays.
- **C3 Solid lot, walk behind the top.** The lot footprint keeps its collision; the door
  tile stays the door. The part of a picture above the lot is walked behind, and the picture
  fades when the player is behind it, as the cottage does.
- **C4 Depth by base row.** Each picture sorts by its foot row (`sortDepth`).
- **C5 Seasons.** The season's sibling comes from the same key lookup the cottage uses
  (the winter picture in winter, spring otherwise until other seasons exist).
- **C6 The hall.** The hall lot draws `long-table-ruined` with its ruined wing and ruined
  forecourt until `hallRestored(state.hall)`, then the restored three. The wing stands west of
  the hall picture, overlapping it 22 px, on the same foot row; the forecourt lies flat on
  the ground on the forecourt region, under the figures.
- **C7 Keys.** Lot to picture: library, burrow-young, smithy, hatter, general-store (`store`),
  burrow-gardener, inn, burrow-retired, outpost, healer, sawmill, hall (`long-table`).
- **C8 Bridges.** Each `bridge-<name>` region draws `bridge-arch` (anchor bottom centre),
  centred on the region, placed as the key frame places it (`keyframe-village.mjs`). It is flat
  on the ground under the figures, so a walker on the deck shows over it. The deck stays the
  map's walkable earth; the river stays blocked.
  Note 146 G14: feet follow the drawn deck (`core/decklift.ts`, picture only), the near parapet
  is drawn over walkers, and the region's third row (the front wall) is solid.
- **C9 Square props.** The well, the stall and a fence run go into the map as markers (the
  key frame's spots: the well 4.5 tiles in from the square's west edge, the stall 4 tiles in
  from its east edge, both with their foot on row 5 of the square; the fence along the south
  edge). The well's and the stall's foot tiles and the fence tiles are solid. None may stand on
  or cut off a stage mark, a stage path, a service tile, an entry or a festival hold; where the
  key frame's spot does, move the prop to the nearest clear spot and say so under Built.

## Village ground in game (2026-12-07)

The owner, 2026-12-07: Hearthwell's ground still reads as the first placeholder. Rulings
(Claude), the farm's ground carried over, no new art unless a piece is missing:

- **G1 One ground pipeline.** Hearthwell draws its ground with the farm's passes (note 119
  step 6 dual grid grass, earth and water edges; note 125 steps 2 to 5 ground shapes, shadows,
  woods floor, detail clumps), switched on for Hearthwell where they are farm only today
  (`isFarmMap` gates in `art-terrain.ts`, `art-structures.ts`, `farm-draw.ts`). A gate that
  is about farm play (soil, the pet, the greenhouse, the cabin) stays farm only.
- **G2 Roads are earth tracks.** The map's road tiles draw as the farm's path (earth track)
  pieces, with their rounded edges against the grass, not the sand placeholder. The square
  is the same earth.
- **G3 Detail.** Grass clumps, flowers and stones scatter as on the farm, but never on a road,
  a lot, a door's way, a stage mark, a festival spot or a prop.
- **G4 Seasons as the farm.** Winter is snow as on the farm (note 120 ruling 4), roads
  included. If the owner wants tracks to show through snow, that is a later ask.
- **G5 Other maps later.** Only Hearthwell now; the Mountain, Delta and the rest follow
  after the owner's look.

Owner's look at G-P1, 2026-12-07: the roads do not read as earth; make them look like the
approved mock (`village-map-roads-earth-2x.png`, `KF_ROADS=earth` in `keyframe-village.mjs`).
Roads must show in winter as in Stardew. Winter water is good as is. The river north of the
north bridge must draw as river. Rulings:

- **G6 Roads and square as the mock** (replaces G2). Roads and the square draw as the mock's
  earth: its warm brown colour (not the pale sand), its width, and its soft wandering outline
  against the grass (the earth painter the key frame uses), not tile steps or one tile spurs.
  The square takes the same outline, so it is fixed with the roads. The map's road tiles stay
  as they are; this is the look.
- **G7 Roads show in winter** (replaces G4 for roads). Snow lies on the grass; the roads and the
  square stay visible as trodden earth (a winter tint or a light frost is fine), as Stardew's
  paths do. Winter water unchanged.
- **G8 The river is water its whole length.** The inner river (x 56 to 62, row 0 to the bend,
  already water and blocked in the map, B3) draws as river north of the north bridge too, in
  every season, as it does south of it.

- **G9 Winter roads are a packed snow track** (owner, 2026-12-07; replaces G7's look, and on
  the farm replaces note 120 ruling 4 for paths). On the farm and in the village, earth roads,
  paths and the square become a smooth pale blue trodden snow track with a soft edge, as
  Stardew's dirt paths in winter: clearly visible, but snow coloured. Not the grey speckled
  slush with a brown rim, and not hidden under the lawn's snow. Tilled soil is unchanged.
  Since 2026-12-26 on the wild maps' earth roads too, with dry grass (note 147 W3).
  The owner had the painted footprints removed on 2026-12-30: they were there before anyone walked, and the player leaves none.

## Village rivers (2026-12-07)

The owner, 2026-12-07 (note 128 comments 4 and 5): the rivers are too straight, make them
meander; the right arm leads to Ring 2, so it must be wider than the left one. Today the inner
(left) arm is 7 tiles (x 56 to 62) and the east (right) arm 5 tiles (x 109 to 113), both
straight, joining at the bend (rows about 96 to 104) and leaving by the south edge. Rulings
(Claude):

- **RV1 Meander.** Both arms bend gently: banks drift sideways 1 to 3 tiles over runs of
  10 to 20 rows, with smooth curves (no single tile steps), and no straight run longer than
  about 15 rows except at the crossings (RV3). The joined river below the bend curves too.
- **RV2 Widths.** The right arm is 10 to 11 tiles, about half again as wide as the left; it
  widens mostly east (x 109 to about 118), keeping the Ring 2 exit tile column (x 119) and the
  Outpost yard dry. The left arm stays about 7 (6 to 8 where it bends). Below the bend the
  river is at least as wide as the right arm.
- **RV3 Crossings stay straight.** At each of the three stone bridges (rows 44, 60, 90, deck
  3 rows) the left arm is exactly x 56 to 62 for the deck rows and 2 rows each side, so the
  bridge pictures fit unchanged. The broken Ring 2 bridge (`broken-bridge`, row 60) grows to
  span the wider right arm, straight for its rows and 2 rows each side.
- **RV4 Nothing else moves.** Lots, doors, roads, exits, festival spots, props, villager routes
  and stage marks stay; meanders take grass only. Water is ground 4 and blocked; banks that
  turn to grass are walkable. If a bend needs anything else moved, leave the bank straight
  there and list it.
- **RV5 Data only.** Map tile edits keep `hearthwell.json`'s Prettier format (text edits, not a
  re-serialise); tests and playtests follow. The drawing is the existing pond and river edge
  painter, no new art. The key frame mock is not redone.

Owner's look at the RV rivers, 2026-12-07: "much better". The long straight right arm
stretch and the south bank dip are fine. Two follow-ups:

- **RV6 Village side wiggle.** The banks that face the village get at least a small wiggle
  (a tile in and out, smooth, every 6 to 12 rows or columns) where they are straight today:
  the left arm's east bank beside the square and festival green (rows about 64 to 90), and
  the joined river's north bank from the south bridge east to the right arm. RV3 crossings
  and RV4 still hold: where a lot, lane or route sits on the bank, leave it and list it; a
  wiggle may take one grass tile from the village side but never a road, prop, mark or
  festival spot.

## Built (revision 1, superseded)

2026-12-06, package TP1 (branch `build/town-plan`).

- **Moved:** all twelve lots, their shells, doors (`exit` markers), `from_<id>` entries and
  `lot-<id>` regions to the Lots table; the north street (x 15 to 85), south street (x 30 to
  70) and island avenue (x 83 to 85, y 19 to 76); the old outposts, hall and sawmill yards.
  Region `stall-yard` (86, 52, 11 by 8) replaces `outpost-yard`; `sawmill-yard` is dropped
  (the sawmill lot takes it in); `forecourt` (77, 16, 16 by 3) is new.
- **Followed:** the Help Wanted board is on the general store wall, the Orders and road news
  boards on the Outpost wall, the rain seller and trader stalls in the stall yard; the Outpost
  yard stage marks and the `hw:outpost-yard` area and place moved to the stall yard; the avenue
  trees moved to flank the new avenue; `villagers.json` place tiles; the tests and playtests
  that pinned note 77 coordinates. New test group "the Hearthwell town plan" in
  `tests/hearthwell.test.ts`.
- **Files:** `src/content/maps/hearthwell.json`, `src/content/villagers.json`,
  `scripts/drafts/gen-hearthwell-map.mjs` (record only), `scripts/playtest/{hearthwell,play,touch,bundles}.mjs`,
  `tests/{hearthwell,villagers,walkers}.test.ts`.
- **Not as written:** the committed map was patched in place, not regenerated (ADR 0014: the
  script is a draft and would drop hand edits). The hall footprint top is y 6, leaving 6 tiles
  above for the 13 tile picture, so no clipping; the art is not placed yet. The inn door and
  the hall door opened onto grass, so a 3 wide path (x 71 to 73, y 54 to 59) joins the inn to the
  cart road and the forecourt is paved; festival tiles on x 72, y 53 to 59 were cleared so the
  inn door stays reachable. The `keyframe-village.mjs` art positions still use note 77 tiles
  (follow-up with the art step).
- **SW2 (2026-12-06):** the owner moved the sawmill lot one tile east (lot 42, 66, 14 by 10, door and
  exit (49, 75), entry `from_sawmill` 49.5, 76.5) so its east wall stands on the bank at x 55 and
  the mill wheel (x 56 to 58) turns right against it. Ground, objects, collision and paths shifted
  one column; x 41 is grass again. The sawmill lane (y 76 to 77) still reaches the door.

## Built (revision 2)

### Built: B1 lots, doors and entries (2026-12-06)

Branch `build/village-rev2-map`.

- **Moved:** all twelve lots (shells, `lot-<id>` regions, collision footprints, door `exit`
  markers and `from_<id>` entries) to the Lots table and `village-layout-v4.json`; the
  `stall-yard` and `forecourt` regions; the burrows now 8 by 6. Path and grass tiles under the
  new footprints were cleared to grass. Doors sit at lot x plus half the width (burrows door
  x 72 of 128 px, Outpost 104 of 192, inn 120 of 240 are the same tile as the table).
- **Followed:** the Help Wanted board (+1 x), the rain seller and trader stalls and the
  `outpost_yard` stage marks and area (+10, +12), the mill wheel region (+12 rows, to 56, 84),
  `villagers.json` building place tiles (door tiles) and `hw:outpost-yard`.
- **Holding moves for B2:** the square's festival content (night market stalls and tiles, hat
  parade counter, midwinter lanterns and starts, `square_*` stage marks, `festival-spots.json`
  tiles in x 64 to 81, y 54 to 70) moved down 9 rows because the old square is now the inn and
  the gardener's burrow; the cart stop moved to (74, 61) on the cart road; cosmetic tree 103
  moved out of the library lot.
- **Left for B2 to B4:** roads (every door opens onto grass now), river, bridges, exits, the
  `town-square` region, avenue trees, stand-in places, villager routes. Tests: PLAN table and
  the new positions in `tests/{hearthwell,nightmarket,festivalroutes,villagers,walkers}.test.ts`;
  the road assertions wait on `ROADS_REV2_BUILT` in `tests/hearthwell.test.ts` (B2 sets it true).
  `scripts/playtest/hearthwell.mjs` door tiles updated.

### Built: B2 roads and square (2026-12-06)

Branch `build/village-rev2-map`. The tracked copy of the layout is
`art-source/layouts/village-layout-v4.json` (`keyframe-village.mjs` and the map notes point there).

- **Roads:** the revision 1 path tiles are gone from `ground` and `paths`. Every road of the
  layout is drawn as earth (ground tile 5, the `KF_ROADS=earth` tile) with the `paths` layer
  set to 3 so `isPath` still reads it. The tracks are the key frame's curves (same seeded
  wander, 2 to 3 rows, widened at junctions), kept off the lots and clipped at the collision
  footprints; the hall forecourt is a straight 3 row road joining the hall road and the island
  avenue. Each door has a short path down to the first road tile, so every `from_<id>` entry is
  on a road. Road tiles inside a lot box were put back to grass.
- **Square:** the earth ellipse in the 22 by 13 box with the oak's grass island, meeting the
  cart road; the `town-square` region is now (64, 63, 22, 13) and `hw:square` is at (72, 66).
- **Kept for B3:** the old river and its three old bridge decks (x 56 to 62, rows 29 to 31, 60
  to 64, 90 to 92) stay path tiles, so the middle and south bridges still carry the cart road
  and the south street. The old north bridge is now orphaned (the new north street is at rows
  44 to 46, over open water until B3 builds the bridge there).
- **Trees:** seven cosmetic trees that stood on the new roads were nudged to the nearest clear
  tile; the avenue trees are still to place.
- **Tests:** `ROADS_REV2_BUILT` is true; the street and avenue assertions test entries on
  roads, the road network joining the doors, the exits that exist and the paved square, and
  roads at most 3 rows wide.

### Built: B3 river and bridges (2026-12-06)

Branch `build/village-rev2-map`.

- **River:** the inner river (x 56 to 62, row 0 to the bend) is unbroken water and blocked, with
  no causeway or ford. The old north bridge (rows 29 to 31) and the old 5 row middle deck (rows
  60 to 64) are water again.
- **Bridges:** exactly three, 7 by 3 tiles, at the layout's roads: `bridge-north` (56, 44),
  `bridge-middle` (56, 60, the cart road) and `bridge-south` (56, 90). Each deck is earth
  (ground 5) on the `paths` layer and walkable. The pictures (`bridge-arch`, 128 by 92, anchor
  (64, 91)) are placed by the art step; the map only carries the deck.
- **Mill race:** the wheel region (56, 84, 2 by 5) stands in blocked water that runs on east of
  it; the lot's bank is west of the wheel. Nothing to walk on there.
- **Roads:** the road network is one connected piece (every `from_<id>` entry reachable from
  the farm entry), so the river change left no gaps at the south street or the bottom path.
- **Key frame:** `keyframe-village.mjs` puts the deck rows back to water before it places the
  bridge pictures; the map has no row 30 causeway left to paint as grass.
- **Tests:** `tests/hearthwell.test.ts` pins the unbroken arm except at the three decks (rows
  44, 60, 90, each 7 by 3, all walkable and on paths), the old rows water, and the wheel in
  blocked water.

### Built: B4 exits (2026-12-06)

Branch `build/village-rev2-map`.

- **Hearthwell edge exits:** `exit-mountain` and `to_mountain` now x 50 to 54, y 0 (the layout's
  5 wide box over the Mountain road); the new `exit-mountain-hall` and `to_mountain_hall` at
  x 72 to 76, y 0 (the hall road, x 73 to 75) with entry `from_mountain_hall` at (73, 3).
  `from_mountain` moved to (52, 3), on the road. `exit-delta` and `to_delta` x 30 to 36, y 109 with
  `from_delta` at (31, 108); a 5 tile earth stub (x 30 to 34, row 109) carries the bottom path
  to the edge. `exit-farm` and the ring 2 gate are now 3 rows (y 60 to 62), as the layout.
  The ring 2 gate has no stub: the cart road stops at the broken bridge (x 108) on purpose.
- **Mountain side:** `to_hearthwell_hall` (x 59 to 63, y 69) and `from_hearthwell_hall` (60, 66),
  as note 74's second entry. A 3 wide path (x 59 to 61, rows 52 to 69) runs from the east road
  south along the east bank; the edge trees at x 59 to 63, rows 68 and 69 are cleared. Note 74
  said x 58 to 62, but x 58 is river, so the exit is x 59 to 63. Three cosmetic marks near it
  nudged off the track.
- **Delta:** the Delta map is unchanged. Its tree wall is open only at x 66 to 72, so its
  `to_hearthwell` and `from_hearthwell` (69, 3) stay; the walk crosses sideways (x 31 here, x 69
  there), as the Mountain exits do.
- **Tests and playtest:** `tests/hearthwell.test.ts` (exit boxes, entries on road, the pair
  both ways), `tests/mountain.test.ts` (exit list); `scripts/playtest/hearthwell.mjs` walks
  both Mountain exits and the delta exit.

### Built: B5 places, routes and trees (2026-12-06)

Branch `build/village-rev2-map`.

- **Wheel:** the `mill-wheel` region (56, 84, 2 by 5) already sits against the sawmill's east
  facade (the lot ends x 55, foot row 88, one row under the lot). The wheel is a picture only
  (no interaction tile); its bank tile (55, 88) is reachable from the sawmill path and the
  south street.
- **Places:** `hw:green` (80, 91) on the green beside the south street's east end (stage marks
  and area moved with it, entry on the street end at (71, 91)); `hw:river-path` (54, 41) on the
  river's west bank above the north street, beside the Mountain road (marks and area shifted, entry on the street; the east bank was too far for the library walk);
  `hw:burrow-garden` (66, 50) behind the gardener's burrow, between the north street and the
  lot (marks 2 tiles apart, the room is 8 by 7). `hw:sawmill` was (48, 87), a wall tile; it is
  now the door (49, 87). Every `hw:*` place, stage mark and `from_<id>` entry is reachable from
  `from_farm`.
- **Routes:** villager and walker routes resolve through those places, so none needed a change;
  the walker test is as before (one known short gap). Walkers still leave for the Mountain by
  `from_mountain` only, not the nearer of the two exits (follow-up).
- **Trees:** the revision 1 avenue trees are replaced by oak pairs flanking the west avenue (rows 48
  to 102) and the island avenue (rows 24 to 72), two tiles off the road edge, off lots, the
  square, doors and each other.
- `scripts/drafts/gen-hearthwell-map.mjs` carries a header saying it is the revision 1 record.

### Built: C-P1 buildings in game (2026-12-07)

Branch `fix/rev2-playtests`. Rulings C1 to C7 followed as written.

- **What draws where:** `src/scenes/art-village.ts` `paintVillage(env)`, called from `structuresPass`
  beside the cottage and bin. On Hearthwell, once (the `objects` layer), each `lot-<id>` region
  draws its picture (`glimpseKey` gives the winter sibling) with `footOrigin` at the bottom centre
  of the lot's door tile (the door tile is read from the map on the lot's bottom row), sorted by
  `sortDepth` of that foot row, with the cottage's canopy fade (`WOOD_CANOPY_DATA`, `FADE_ALONE_DATA`)
  and a foot shadow. The lot's wall, roof and door shell tiles are returned so they are not stamped;
  a lot whose picture is missing keeps its shell. Collision is untouched (it is the collision layer).
- **Hall:** `MapArtOptions.hallRestored` (from `hallRestored(state.hall)`, passed by `FarmScene` and
  `HeartEventScene`) picks ruined or restored. The wing's anchor stands 22 px inside the hall
  picture's left edge, same foot row, `sortDepth - 0.001`; the forecourt lies at `DEPTH.decal`, its
  anchor at the bottom centre of the `forecourt` region, on the hall door column.
- **Deviation:** `drawRooms` (`farm-draw.ts`) grey washed every non-forage region, so each `lot-*`
  region and `forecourt` showed as a grey rectangle behind its picture; those regions are now skipped.
- **Check:** `scripts/playtest/village-ingame.mjs <out> [season] [hall]`; shots in
  `art-source/build/review/village-ingame/` (spring, winter, hall restored).
- **Follow-ups:** the ground under the lots and streets is still the placeholder ground art, and
  winter ground stays green; no fade checked by hand behind the tall hall and Outpost; package 2
  (bridges, well, stall, fences, wheel) is not built.

### Built: C-P2 bridges and square props in game (2026-12-07)

Branch `fix/rev2-playtests`. Rulings C8 and C9 followed; `paintVillage` in `src/scenes/art-village.ts`
now also calls `paintBridges` and `paintSquareProps`.

- **Bridges:** `bridge-arch` (winter sibling by the season lookup, spring when a season has none)
  is centred on each `bridge-north|middle|south` region, foot 74 px below the region's top edge
  (the key frame's offset), at `DEPTH.decal + 1`: flat, under the figures. The deck stays the
  walkable earth and the river stays blocked. The road meets the deck at both ends.
- **Props as markers:** `hearthwell.json` markers layer, class `prop` rectangles `well`, `stall`,
  `fence-sq`, whose tiles are also solid in the base `collision` layer. Each draws with its foot at
  the marker's bottom edge, sorted by `sortDepth`, with a foot shadow for the well and stall.
- **Moved spots (C9):** the key frame's spots sat on festival tiles, so they moved to the nearest
  clear ones. Well: foot tile (67, 68) (was (68, 67): Hattie's hat parade spot; the tile below,
  (68, 68), is Midwinter start 1). Stall: tiles (81, 67) and (82, 67), centred on x 82 (the key
  frame's x, row 67 is its foot row: clear). Fence: 5 tiles, x 65 to 69 on row 75 (left, 3 mid,
  right) instead of 7: the key frame's row at x 67 to 73 cut `square_front` (72, 75) and held the
  hat parade and night market spots at (70, 75), (72, 75), (72, 76); x 70 and up are standing tiles.
- **Test:** `tests/hearthwell.test.ts` "the square props": the prop tiles are solid, none stands on
  a stage mark, path waypoint, service, entry, festival-layer marker or festival start, spot,
  lantern or bonfire, and all of those that are open stay reachable from `from_farm`.
- **Grey band (hall forecourt):** two causes, both fixed. The faint band along the forecourt's top
  was the hall's foot shadow (`DEPTH.decal + 0.5`) drawn over the flat forecourt picture
  (`DEPTH.decal`); the forecourt now draws at `DEPTH.decal + 0.6`. The grey square at the
  picture's top left was `drawRooms` washing every non-room region grey; it now washes only the
  hall's own rooms and the plaque, so the town square, the bridge and festival-green regions are no
  longer washed.
- **Check:** `scripts/playtest/village-ingame.mjs <out> [season]` also writes `bridge-north|middle|south`,
  `square` and a whole-village `village` frame (interface hidden, camera zoom 0.55) per season.
- **Follow-ups:** the pictures stand on the placeholder ground (sand square, no paving); the fence
  has no gate gap and the winter ground is still green; the mill wheel is not drawn yet.

### Owner's look at C-P1 and C-P2 (2026-12-07)

- Buildings in game: approved. Village frame and the three bridges: approved.
- Square (well, stall, 5 tile fence): good for now; revisit once more ground detail and
  background props are placed.

### Built: G-P1 village ground (2026-12-07)

Branch `fix/rev2-playtests`. Hearthwell's ground is drawn with the farm's ground pass (G1 to G4).

- **Opened:** `paintGround` in `art-terrain.ts` now runs for `hasGroundArt(mapId)` (new in
  `src/core/farmtypes.ts`: farm maps plus `hearthwell`). That brings the dual grid grass, earth
  path pieces with rounded edges, river water with its lip and outline, grass tones, wildflower
  and tuft clumps, path edging, fall litter and winter drifts to the village. Roads are ground
  tile 5 under the `paths` layer at 3, so a small `roadsAsPath` wrapper makes the ground layer
  read them as the path tile (G2); the square is the same earth. Winter is snow as the farm (G4).
- **G3 detail:** `detailBlocked` keeps clumps, flowers, tufts, litter and drifts off the `lot-*`
  regions, each `exit` door and the tile below it, a 1 tile ring round `prop`, `service` and
  stage `mark` points, and the tiles of the `objects-<festival>` layers. Roads are never grass.
- **Stayed farm only:** soil layer (now built only on farm maps; the village still gets the
  ambient sources), the woods (Hearthwell has no tile 6 woods; its trees are marker trees),
  bin, cliff, and every `farm-draw.ts` gate (field stones, stumps, touch rustle, ponds, logs,
  cabins, greenhouse, rods): all farm play.
- **Missing art / follow-ups:** none found. Winter water draws dark with no ice shelf visible at
  zoom 0.55; the square fence still has no gate gap. Other maps wait for the owner's look (G5).
- **Checks:** `tsc`, eslint, prettier and `tests/hearthwell.test.ts` pass; `hearthwell.mjs` ends
  "no findings". `smoke.mjs` reports one finding at step 7 `back-to-farm`: `Cannot read properties
  of undefined (reading 'look')` from the pet paint in `farm-pet.ts` (`g.look.pet`), not the ground
  code; not yet confirmed whether it predates this change.

### Built: G-P2 roads as the mock (2026-12-07)

Branch `fix/rev2-playtests`. Rulings G6 to G8. Review shots: `art-source/build/review/village-ground-2/`
(`village-spring`, `village-winter`, `square-*`, `bridge-*`, and `compare-square.png`, the game's
square beside the mock's).

- **G6 roads and square:** the roads are already ground tile 5 (field earth) in the map, which is
  what the mock paints with `KF_ROADS=earth`. The `roadsAsPath` wrapper (G-P1) turned them into the
  pale path pieces; it is removed, so Hearthwell's roads and square go through the same earth
  painter (`paintEarthEdges`, the farm's warm brown earth sheet, wandering outline, grass blade
  tips and lip). No new art; `hearthwell.json` is untouched.
- **G7 winter:** `snowCovers(env)` in `art-terrain.ts` is the farm's "snow covers all" except on
  Hearthwell, where snow covers the grass only. Roads and the square keep the earth pieces, the
  earth outline and the lip, and drifts and the woods floor skip them. Water unchanged.
- **G8 river:** cause was in `paintPondEdges`: the east river's pond box (x 872 to 1848 px, row 0
  to the bottom) spans the inner river's tiles, and its pass painted "grass" over every water tile
  that was not its own, wiping the north segment (cut off from the south by the bridge deck, so a
  separate pond). `PondShape.owns(tx, ty)` is new and a pass now leaves another pond's water alone.
  The inner river draws as river from row 0 in every season. Test added in `tests/pondshape.test.ts`.
- **Still differs from the mock:** the mock also edits the map in memory (a rounder square with a
  grass island, a narrower west road, a grass verge), the game keeps the map's own road tiles, so
  the square is smaller and the lot-side roads are as the map has them. The mock's props (tree,
  stumps, lamps) are not placed. In winter the earth sheet is the pale grey-blue "trodden" one with
  a brown rim, so roads read as slush with a clear outline, lower in contrast than Stardew's
  brown paths; a browner winter tint is a later ask if the owner wants it.

### Built: G-P3 winter track (2026-12-07)

Branch `fix/rev2-playtests`. Ruling G9. Review shots: `art-source/build/review/winter-track/`
(`village-winter`, `square-winter`, `bridge-*-winter`, `yard-house-winter`, `yard-east-winter`,
`*-track-winter` farm edges, and `compare.png`, Stardew's winter path beside the square).

- **Palette in `src/core/wintertrack.ts`** (pure, `tests/wintertrack.test.ts`): a pale blue fill
  (three tones, about 1 pixel in 12 a speck) and two rim tones, all blue, no brown, darker than
  the snow. Their colours are used by nothing else, so the track is found again by colour.
- **Recolour at paint time, no new art.** In winter `pieceSource` (`art-terrain.ts`) redraws the
  earth and path sheets' pieces in the track fill and their lips in the rim tone, so the existing
  painters keep every shape: the farm's path pieces and Hearthwell's earth outline (G6). After
  the ground is painted `rimTrack` darkens the track pixels within 1 pixel of the snow to the rim
  tone and every other pixel within 2 pixels (a checker) to the softer tone. The map's outer
  margin, where paths leave the map, gets the same rim.
- **Farm:** `isGround` in winter now covers the field earth only, not the path (replaces note 120
  ruling 4 for paths); the path pieces show, path edging (pebbles, wear) is skipped in winter,
  drifts and the woods floor stay off the path. Untilled field earth stays under the snow;
  tilled soil is unchanged.
- **Hearthwell:** the grey slush with a brown rim is gone; the roads and the square are the track.
- **Spring, summer, fall:** unchanged by construction (every change is gated on winter). The
  before and after spring frames of the farm and village differ only by ambient movement (the
  same count as two runs of one build).
- **Compared with Stardew's:** the fill is a little less cyan and the rim thinner. Shapes follow
  the spring outlines, so the village roads are wider and straighter than Stardew's wandering
  path. Specks are few. No footprints or tracks of snow yet.
- New `scripts/playtest/farm-yard-path.mjs <out> [season]` shoots the farm yard path.

### Built: RV rivers (2026-12-07)

Branch `fix/rev2-playtests`. Rulings RV1 to RV5. Data only: tile edits to the `ground` and
`collision` layers of `hearthwell.json` (775 tiles; text substitution, Prettier clean), the
`broken-bridge` region and tests. The pond and river edge painter derives its outlines from the
water tiles, so no region marker needed a change other than `broken-bridge`.

- **Left arm:** 6 to 8 wide (x 54 to 65 across its bends); bends in rows 0 to 40 (left to x 54
  around rows 18 to 30, east to x 65 near the top), eases through rows 48 to 57 (6 wide). Exactly
  x 56 to 62 for each deck and 2 rows each side (rows 42 to 48, 58 to 64, 83 to 94, the last also
  keeps the mill wheel region in water).
- **Right arm:** 10 to 11 wide (was 5), x 104 to 118 across its bends. Right bank never passes
  x 118, so the Ring 2 exit column (x 119) stays dry. It bends west in rows 0 to 48 and 79 to 99.
  `broken-bridge` is now (109, 60, 10, 5).
- **Joined river:** rows 100 to 106 run west to east with a south bank that bulges to row 107,
  then curves into the outflow; the east bank eases from x 118 to 115. The south edge (row 109)
  is x 104 to 115 (12 wide, was 10), at least as wide as the right arm.
- **Kept straight because of RV4:** the left arm rows 64 to 82 (lots on both banks at x 55 and
  x 63, the sawmill wall and the lane rows), only a 1 tile drift; the right arm rows 50 to 78
  (stall yard, Orders and hall lots stand on x 108, so it stays x 109 to 118; this run is longer
  than 15 rows). Nothing else moved: no lot, road, exit, festival spot, prop, service, stage mark or
  route tile became water (checked by script against every layer and marker).
- **Tests:** `tests/hearthwell.test.ts` river tests rewritten: the arm is one run 6 to 8 wide,
  straight at the decks, the east arm one run 10 to 12 wide with x 119 dry and x 109 to 118 for rows
  50 to 78, the south edge x 104 to 115, `broken-bridge` 10 by 5.
- **Review shots:** `art-source/build/review/village-rivers/`.

### Built: RV6 village side banks (2026-12-07)

Branch `feat/banks-grass-speed`. Ruling RV6, data only: 29 tile edits (in 58 layer cells) to the `ground` and
`collision` layers of `hearthwell.json` (text substitution, Prettier clean). The edge painter
smooths the one tile steps, so no art changed.

- **Left arm east bank beside the square:** bows out (x 62 turns to grass, arm 6 wide) in rows 72
  to 75 and in (x 63 turns to water, arm 7 to 8 wide) in rows 78 to 82. Rows 83 to 94 and all of
  42 to 64 stay exactly as RV3 says.
- **Joined river north bank, x 70 to 99:** water takes row 99 for x 70 to 75 and 93 to 99 (in),
  and gives row 100 back for x 81 to 87 (out), so the bank turns every 6 to 12 columns. The row
  99 and 100 tiles were plain grass; the festival green (rows 77 to 98) is untouched.
- **Left straight because of RV4:** the left arm east bank rows 65 to 71, where the night market
  pier stands on x 63 (rows 64 to 70: planks, `pier-keeper`, `pier-float`); rows 65 to 82 west
  bank (lots on x 55 and the sawmill wall); rows 76 and 77 kept at x 62 (the square entry mark and
  the Aurelle and Walter night market spots at x 64, rows 75 to 77, stay one tile from the water).
  The north bank east of x 99 stays straight up to the right arm (x 100 to 105, a short run).
- **Checked by script** (scratch, not in the repo): no tile changed to water has a tile on any
  other layer (objects, paths, pier, festival and collision layers) or a lot, prop, mark, exit,
  service, spot or entry marker on it.
- **Tests:** the two river tests in `tests/hearthwell.test.ts` now assert the wiggles (row 99
  water for x 70 to 75 and 93 to 99, row 100 land for x 81 to 87, the arm columns scanned from
  x 100).
- **Review shots:** `art-source/build/review/village-banks/` (spring: the left arm by the square,
  the joined river west and east).

### Built: W1 walkers take the nearer Mountain exit (2026-12-07)

Branch `feat/banks-grass-speed`. A villager leaving Hearthwell for the Mountain (or the quarry or the
mines, which run through the Mountain road), or arriving from it, now takes whichever of
`from_mountain` (52, 3) and `from_mountain_hall` (73, 3) gives the shorter walk. On the Mountain map
the same holds for `from_hearthwell` and `from_hearthwell_hall`.

- **Data:** an `edges` value in `src/content/walkers.json` is a name or a list of names.
- **Code:** `routeBetween` in `src/core/walkers.ts` routes through each candidate edge and keeps the
  route with the fewest tiles (paths are cached by `walk`).
- **Pairing:** the road stop is off every map, so the leg that leaves one map and the leg that
  arrives on the other are built separately. Each map picks its own nearer edge, so a person who
  leaves by the hall road may appear at the Mountain's west entry. Pairing would need a larger
  change (a remembered exit per road stop).
- **Tests:** `tests/walkers.test.ts`, "the two Mountain exits" (east and west leaving, arriving,
  and the Mountain side).

### Built: F1 fade behind the tall buildings (2026-12-07)

Branch `wp/mc3`. Check: `scripts/playtest/village-fade.mjs <out> [hall]` puts the player on the
walkable tiles behind the hall, the Outpost and the inn (control), prints each picture's alpha (and
the hall wing's), and crops to `art-source/build/review/village-fade/` (spring, ruined and restored).

- **Box:** every lot picture is 288 by 224 px, so the hall and Outpost are no taller than the inn;
  the fade box is the whole picture (top to the foot row), so the top does not miss. Spots at the
  nearest walkable tile north of the lot and at the topmost walkable tile inside the box all gave
  alpha 0.55 for the hall (ruined and restored), the Outpost (tiles 103,51 and 103,47) and the inn
  (78,49 and 78,47); alpha 1 away from them.
- **Found:** the hall wing is a separate image with no fade, so it stayed at alpha 1 while the hall
  faded, and a walker behind the part of the wing that stands out left of the hall picture faded
  nothing.
- **Fix:** `paintHall` (`art-village.ts`) gives the wing its own fade box (`WOOD_CANOPY_DATA`,
  `FADE_ALONE_DATA`). Rerun: behind the hall both fade (0.55 and 0.55); behind the wing's outer part
  only the wing fades (hall 1, wing 0.55), ruined and restored. Cottage and wood trees untouched.

### Ground behind a building (note 146 G11, G12)

- A building blocks the lower 60 percent of its lot. The rows above are walkable, marked by a
  `behind-<building>` region with `pad`, so nothing spawns there. Villagers keep off them.
- A building fades once its opaque pixels hide 35 percent of the farmer's body, and shows again
  under 25 percent. Its rectangle no longer counts.
