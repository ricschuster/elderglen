# 133 Interior art: the shells inside every building

Status: owner rulings 2026-12-13 (three questions); the rest is Claude's proposal, not yet
asked. I0a, I0 and I1 are built (see Built).

Every interior is built as a shell with placeholder tiles (notes 58, 86). Its layout is
checked, but it has no art: flat floor and wall colours, grey fixture blocks. The furniture
(note 130, five sets approved 2026-12-13) now stands in rooms that have no walls of their
own. The owner set the order on 2026-12-13 (PRIORITIES item 5b): the farm house inside first,
then the village interiors on shared shells, then the furniture stands (note 132 S3) drawn as
part of each shop's interior.

This note settles what an interior is made of, so every building is drawn from one system.
Per ADR 0002 it follows the idea of Stardew's interiors, not their art.

## What we have

- **Layouts:** every interior plan is checked by the owner (note 86, 2026-11-11); the farm house
  and its tiers, spouse room and renovations are in note 85 (one map, two floors, note 41
  ruling 2). The maps are the source (ADR 0014).
- **Tiles:** the placeholder tileset marks floor (3) and wall (7) in the `ground` layer, plus a
  few fixture ids; fixtures (counters, shelves, beds, hearths) sit in `fixtures` layers.
  `decor.ts` reads floor and wall tiles per room for wallpaper and flooring, now a flat tint.
- **Wall height:** the village maps draw the top wall mostly 2 rows tall (measured
  2026-12-13: about 70% of the wall runs above a floor in the general store, healer, burrow and
  library are 2 rows), with 1 row walls on the sides and bottom.
- **Night indoors** (note 131) is built: lamps and hearths light the room; window pictures wait
  for this art.
- **References:** the owner's 13 Stardew interior images (note 86 table) in
  `docs/reference/stardew/`, and the farm house upgrade screenshot of 2026-12-12.

## What Stardew shows (from the saved images, note 86 pattern 6)

- The top wall is 2 to 3 rows, the side and bottom walls 1 tile; windows and pictures sit in
  the top wall; the back row of floor holds shelves, a stove, a bed head or a hearth.
- Outside the walls is black.
- The wallpaper covers the top wall of a room, and the flooring its floor (from memory, the
  farm house; to check against the owner's screenshots in the key frame round).

## Proposed (Claude, not yet asked)

1. **One shell set a people, shared across buildings** (note 41 ruling 3, note 126: the inside
   follows the outside and its residents). A set is the top wall face (plain, with a beam or
   trim, a window, a doorway), the wall caps for the sides and bottom, the corners, the floor
   with its variants, and the door notch. The sets and their buildings:

   | Set | Material, from its outside | Buildings |
   | --- | --- | --- |
   | Human cottage | Whitewashed cob, oak beams, flagstone | Farm house, guest cabin (note 110), fisher's hut and loft, farmstead keeper |
   | Brimmer | Timber front rooms, earth and plaster burrow rooms, plank floors | General store, smithy, hatter, inn, sawmill, the three burrows |
   | Elf | Pale grown timber, living wood ribs, leaf matting | Healer, elf's house |
   | Dwarf | Dressed stone, carved lintels, stone flags | Library, forge hut |
   | Wizard | Tower stone, curved walls, star tiles | Hermit's tower |
   | Kingdom stone | Old dressed stone, heavy timber | Outpost and its rooms, the hall |

   Note 142 (2026-12-21) replaces this table for the fisher's hut and farmstead (Brimmer) and
   settles the other buildings outside the village.

   The barn, coop, greenhouse, cellar, mine room and quarry tent get their own small sets later,
   in the order of payoff. Which set a building takes is checked against note 126 per building
   in its batch.
2. **Built-in fixtures are the building's, not furniture:** counters, shop shelves, the hearth,
   the stove, stairs and the kitchen strip are drawn per set and placed on the map as now. The
   furniture stands (note 132) are built-in fixtures of their shop.
3. **Windows match the outside:** each top wall window sits where the outside picture has one,
   in the set's style, with a night picture for note 131.
4. **Art flow as for the furniture:** the owner's Stardew references first, then a key frame of
   the farm house ground floor at tier 1 for the owner's look, then a shape pass, the reviewer
   and a hand draw round. Every later set starts from that approved key frame.
5. **Order:** (a) the farm house ground floor key frame; (b) the rest of the farm house: the
   tier 2 upper floor, spouse room, renovations, the cellar; (c) the Brimmer set, which covers
   eight buildings; (d) elf, dwarf, wizard and kingdom stone, each with its buildings, the
   furniture stands drawn into the four shop corners; (e) the small sets.
6. **Review images** show a human and a Brimmer in the room (rooms taller than a person), with
   the approved furniture placed.

## Owner rulings (2026-12-13)

1. **The top wall is 3 rows (48 px) in every interior (Stardew, from memory, SC-250).** Rooms
   read taller than a person, with windows, shelves and pictures above head height. Every
   interior map gains a row on its top walls; the layouts stay as checked. Considered: keep the
   built 2 rows, 3 rows in public rooms and 2 in small homes.
2. **Wallpaper covers the whole wall face (Stardew, from memory, SC-250),** beams and trim
   included; flooring covers the whole floor. The cob and beam wall is the farm house's own
   wall until the player papers it, so the house starts as the outside (note 41 ruling 3) and
   wallpaper is a real change of look. Considered: wallpaper between the beams, below a dado
   rail only.
3. **Outside the walls is a warm near-black** from our palette (a slight brown lean), so it sits
   with the night colours and the oak and vellum UI. Considered: pure black (Stardew), the
   building's outside drawn round the rooms as a cutaway.

4. **The farm house furniture follows the player's people.** The start set (bed, hearth,
   table, chair, rug, window, plant) comes in the style of the people the player picked (note
   121), as things they brought along; Oriel's keepsake stays. The walls and floor stay
   Oriel's cob, beams and flagstone (one farm house set) until the player papers them (ruling
   2). This amends note 130 ruling 9. Considered: walls and floor following the people too
   (five farm house sets), Oriel's human set for everyone, a set per farm type (Stardew).

5. **The farm house frame shifts once more for the walls (2026-12-13).** Its top walls are
   1 row and its floors are stacked with no room to grow, so 2 rows go in above each floor
   band: every room gets a 3 row wall, the map grows taller, and saves are converted once
   (`HOUSE_LAYOUT` 6), as for #550 and note 85. This replaces note 85's "the last shift".
   Considered: walls growing into the rooms (the checked layouts lose 2 floor rows), keeping 1
   row until the key frame.

## Open

- Proposed items 1 to 6 (shell sets and their buildings, built-in fixtures, windows, art flow,
  order, review images): the owner's look at the key frame settles them.
- How a wallpaper is drawn: one 16 by 48 strip repeated (Stardew, from memory, SC-250), or
  wider repeats. Settled in I1.

## Build plan

- **I0a, the start set by people (ruling 4):** `giveStartFurniture` picks the start pieces
  from the player's people's core set (every style has a bed, hearth, table, chair, rug, window
  and plant); tests per people.
- **I0, the maps:** add one row to every interior's top walls (ruling 1), all maps in one
  package with the converter (`scripts/interiors/tmj-to-map.mjs`) or a script over the map
  JSON; markers, fixtures, exits and saves (placed furniture, `decor` rooms) shift with it;
  `tests/interior-reach.test.ts` and the contract checks pass. The farm house first, as its own
  commit.
- **I1, the farm house key frame:** the human cottage set (top wall, caps, corners, floor,
  door notch, window, hearth, stove, stairs) for the tier 1 ground floor, with the approved
  furniture placed; references first, shape pass, reviewer, hand draw round, owner's look.
- **I1e, the set in game:** the human cottage set packed into a sheet, a pure shell picker
  (caps from the neighbours, floor blocks by position) and the interiors pass painting
  `house.json` with it; the other interiors keep the placeholder.
- **I2, the rest of the farm house:** tier 2 upper floor, spouse room, renovations, cellar;
  wallpaper and flooring redrawn as wall faces and floors (ruling 2).
- **I3 onwards, one set a package:** Brimmer, then elf, dwarf, wizard and kingdom stone with
  the furniture stands (note 132 S3), then the small sets.

## Built

- **I0a, the start set by people (2026-12-13):** `giveStartFurniture` in `src/core/furniture.ts`
  now reads `START_SLOTS` (bed, hearth, table, chair, rug, window, plant, each with its tiles to
  try) and picks each piece from `coreSet(styleOfPeople(people))`: the first of that kind in
  data order, except the human pieces Oriel always left (`START_PREFERRED`: rush chair, farmhouse
  table, wool rug), and wall pieces only for the window slot (the elf's hanging planter is not
  its plant). The elf plant is the potted fern, the dwarf hearth the stone hearth screen, the
  Brimmer pieces are the first listed (round table, armchair, braided rug). A piece that does
  not stand goes to the stash as before; the keepsake is the same for all. Test:
  `tests/start-furniture.test.ts`.
- **I0, the farm house top walls (2026-12-13), built, `HOUSE_LAYOUT` 6:** every room's top wall is
  3 rows at every tier and in every renovation layer (`tests/house-top-walls.test.ts`).
  `scripts/interiors/grow-top-walls.mjs <mapId> [--rows 3] [--write]` grows a top wall run
  upward into empty cells (own layer and the always-on layers at or below its tier; a higher
  tier or reno layer draws over the new wall as a doorway does). `scripts/interiors/insert-house-rows.mjs`
  inserted 2 empty rows before layout 5 rows 0 (attic, corner-big), 11 (upper floor, corner reno),
  21 (tier 1 rooms, spouse rooms, dining) and 32 (south room and cubby, under the base room's
  bottom wall) in every tile and object layer, so the map is 74 by 52. A new row copies the
  cell below it where wall meets wall, floor meets floor (stairs, doorways, with their `OPEN_TILE`
  collision) or a floor sits over a wall (the wall thickens downward, which is the upper floor's
  bottom wall and the base room's bottom wall); the rest was void and grown. Consequences: stairs A, B and C
  are now 5 rows long, the attic stair 4, the southern stair 4 and the corner stair 3; the
  base room's top wall grew up into the rows under the tier 2 walls, drawn over by the tier 2
  doorways. `legacyHouseTile` moves a layout 5 tile down by `houseRowsAbove`; the start
  furniture, `defaultBed`, the divorce chest tile, `interiorSpots` in `villagers.json` and the
  rects in `house-rooms.json` moved with it.
- **I1, the human cottage set and the farm house key frame (2026-12-13), structure pass:**
  `art-source/interiors/human/seed.py` writes the set as separate PNGs and `set-sheet.png`;
  `art-source/interiors/keyframe_farmhouse.py` writes
  `art-source/build/review/keyframe-farmhouse.png` (the tier 1 ground floor from `house.json`,
  `ground` with `ground-t1` over it, human start set above, Brimmer start set below, 3x, the raw
  set at 4x on the right). The palette gained `void` 0 (index 246, a warm near black, ruling 3).
  - **Tiles:** `face-plain-0`, `face-plain-1`, `face-post`, `face-window`, `face-patch` are the
    16 by 48 top wall strips (limewash cob on `limewash` 3 to 6, an oak wall plate on `siding`
    under the cap, an ochre worn foot on `dirt`); `cap-top` is the cap line, an overlay on a
    face's top 7 px, so wallpaper never covers it; `cap-left`, `cap-right`, `cap-bottom`,
    `corner-out-tl`, `-tr`, `-bl`, `-br`, `notch-left`, `notch-right` (the door notch
    shoulders), `stub-top` (a partition's end) and `face-end-left`, `-right` (a face's end seen
    beside a floor, an overlay) are the wall tops seen from above; `flag-0` to `flag-4` the
    floor; `doorway` the exit cell (flags, oak threshold, then the dark); `stair-tread`,
    `stair-left`, `stair-right`; `counter`, `sink`, `larder` the kitchen fixtures; `void`.
  - **Judgement calls:** wallpaper is one 16 by 48 strip repeated (the Open item, settled
    here), with two plain mottlings so the repeat does not show. The rim is 7 px of the 1 tile
    wall next to the room, the rest of the tile is void, as Stardew's; one rule (`rim` in the
    seed, a distance from the room) draws every cap from a cell's 3 by 3 neighbourhood, so
    rounded outer corners, the door notch and thick walls (the 3 wide partition, the 3 row
    bottom wall) come out alike; a wall more than a rim from a room is void, so the partition
    shows two rims with the dark between, as Stardew's tier 1 house does. Floor next to a wall
    is one step darker (2 px contact shade). The window strip carries a lintel above the place
    the `cottage-window` hangs; which column takes which strip is the key frame's choice
    (posts, the window over the start window, patches). The TV and the built-in hearth
    fixtures have no art and show as dotted boxes; the start hearth stands two tiles from the
    built-in one, so whether the built-in hearth stays is a question for the owner's look.
  - **For the shape pass:** the flags are rectangles on a 16 px grid (make them irregular,
    joints that cross tile edges); the home `stone` ramp makes the floor cool grey against the
    warm walls (check the temperature, perhaps more sandstone); the cap rim is flat cream
    (bevel, a lit outer edge that reads); the cob lumps, the crack and the flake are seed
    marks; the posts and plate are straight bars (adze marks, a joint peg); the counter, sink
    and larder are blocks; the doorway's fade and the 3 row door channel.
  - **I1b shape pass (2026-12-13):** the PNGs are now the source; `seed.py` is frozen
    (`--force` reseeds, `--sheet` rebuilds `set-sheet.png` from the PNGs), and the key frame
    reads the PNGs. Flags: hand drawn irregular stones of mixed sizes on warm grey `wool`,
    joints wander and cross the tile edges at fixed points (rows 5 and 12, columns 4 and 11)
    so any two flags join; the warm colour is two single sandstone flags (`flag-3`, `flag-4`).
    Rim: a bevel in `cream` browns (lit outer edge, shaded inner lip, no violet), under the
    furniture in value, a worn chip on the straight caps. Faces: soft lumps, one crack, a flake
    showing cob and straw, a wavy worn foot; adze facets on plate and post, a peg at the joint.
    Counter, sink, larder: worktop with nosing, framed panel doors, a stone basin with a rim,
    a slatted larder, plinth shadow. Doorway: an oak sill, then a dithered step into the dark.
  - **I1c reviewer round (2026-12-13):** after the coordinator's review of I1b. Floor: four
    48 by 48 blocks (`flag-a` to `flag-d`, replacing `flag-0` to `flag-4`), big warm
    sandstone (`bark` 5) flags from hand placed joint graphs, mixed sizes, some long slabs,
    no even courses; the renderer picks a block per 3 by 3 tile group and cuts the cell's
    third. Join rule: joints cross the top and bottom block edges at x 8 and 29 and the left
    and right edges at y 14 and 35, square to the edge for 2 px, then wander, so flags
    straddle the block edges and any block joins any other; only flags inside a block take a
    variant, so a straddling flag never changes colour at a seam. Fill is quiet: a faint lit
    top edge, a few inner flags in `cream` 2, single chips and pits. The one grey flag
    (`timber` 3, own joint outline, lit top, shaded foot) is in `flag-d`, which the key frame
    picks once in seven groups. Plate: one long grain line and one adze facet a strip, a dark
    knot in `face-plain-1`. Knobs on counter, sink and larder are brass (`gold`). Doorway: a
    new `passage` tile floors the door channel in shade (the left jamb's shadow over it), the
    `doorway` keeps the passage flags, then an oak sill with a nosing and the step down into
    the dark. Stairs: two treads a tile (back, tread, nosing, the shadow under it, riser),
    cob dwarf walls with an oak stringer and pegs; the key frame shows a 3 by 3 stair sample
    beside the raw set (the map has no stairs). A new `wear` overlay (a polished hollow) is
    laid by the key frame inside the door and before the start hearth, on plain flag pixels
    only. Review: `art-source/build/review/i1c-keyframe-before-after.png`.
    - **Judgement calls:** two crossings an edge, not more: more would mean more joints,
      and moving joints quickly off the crossings hides the 48 px repeat well enough. The
      flags are polygonal rather than near square, closer to a laid cottage floor than to
      courses. The olive (`thatch` 5) and honey (`dirt` 2) variant flags were tried and
      dropped as too loud; the inner variants are the near-value `cream` 2. The passage uses
      `cream` 1 joints, as `bark` 3 read as red brick. The worn hollows are a key frame
      overlay, as a per-position block cannot know where the door and hearth are; the game
      will need the same placement when the interior renderer is built.
- **I1e set in game (2026-12-13):** the owner's instruction: put the set into the game
  before the owner's look; the I1c floor stays as it is.
  - **Sheet:** `art-source/interiors/export.py` packs the PNGs on the `home` palette into
    `art/interiors/interior-human-16x16` (76 cells: the face strips cut to rows
    `int-human-face-<kind>-<row>`, the flag blocks to ninths `int-human-flag-<block>-<i>`, the
    wall tops, passage, doorway, wear, stairs, void, and `int-human-rim`, a swatch of the rim
    rule's six colours) and `interior-human-16x32` (counter, sink, larder).
  - **Picker:** `src/core/interior-shell.ts`, free of Phaser, tested in
    `tests/interior-shell.test.ts`. It ports the seed's rim rule (a distance from the room in
    the 3 by 3 neighbourhood, room rectangles per cell) and names the cell when its rule
    pixels equal a named piece, as the key frame's `hand_caps` does; a cell no piece covers
    (thick walls at tier 2) is drawn by the rule in the swatch colours. Checked against the
    seed's own render of tier 1 and tier 2: every wall top the same. Floor blocks use the key
    frame's hash and weighting; face strips the key frame's columns (`HOUSE_STRIPS`).
  - **Drawn:** every ground layer combination the game composes (tiers 0 to 2, spouse and
    renovation layers), each cell painted on the topmost ground layer holding it; doorways on
    exit cells, the passage between walls, the contact shade, the counter, sink and larder on
    their markers, worn hollows inside the door entry and in front of the built-in hearth.
    Night (note 131) draws over it unchanged. Review: `art-source/build/review/i1e-house-t0.png`,
    `i1e-house-t1.png`, `i1e-house-t1-night.png`.
  - **Still placeholder:** the TV, the built-in hearth, the crib and child beds, the divorce
    chest and
    every other indoor map (the stairs were drawn in I2a, below).
  - **Judgement calls:** the contact shade is a 30 percent warm dark over the floor, not the
    key frame's palette step; the wear overlay is laid whole, not on plain flag pixels only.
    Wallpaper covers the face below the cap line and between the wall ends, never the cap;
    flooring stays the flat tint over the whole floor, on top of the flags, until I2 redraws
    both (ruling 2). Collision layers on the house are no longer stamped (`collision-t2` is
    visible in the map, so its ids 1 and 2 were stamped as grass and flowers at tier 2). The shell is
    composed when the map is drawn, so a conditional layer that changes while the player
    stands in the house shows on the next draw.
- **I2a stairs (2026-12-13):** the six farm house stairs drawn in the human cottage set
  (`int-human-stair-left`, `-tread`, `-right`: the left and right columns, the treads between).
  - **What marks them:** a `stairs` object rect (3 wide) per stair in `markers-t2` of
    `house.json` (A at 32, 25 for 5 rows, B at 38, 25 for 5, C at 50, 25 for 3, the attic stair
    at 27, 12 for 4, the southern stair at 47, 38 for 4, the corner stair at 60, 25 for 3).
    `composeShell` turns a rect cell into a stair only while the topmost ground layer holding it
    has tile 9 (the door tile) there, so each stair exists exactly while its tier or renovation
    layer is drawn, with no `when` on the markers. Chosen over a new tile id because ids 9, 11
    and 12 are read as other things elsewhere (id 9 is also the door channel and the cellar
    door), and no tile, collision or decor code changes: the cells stay tile 9 and `OPEN_TILE`.
    `Shell.stairs` holds them; `pickCell` draws a stair before a doorway or a floor, with no
    contact shade. `drawDecor` skips stair cells, so flooring never tints a stair (note 85).
  - **Judgement calls:** stair C is only 3 rows of door tile (the wall band, 25 to 27); the
    two rows under it are the side hall's own floor, so it is drawn 3 rows, unlike A and B
    which are 5. The ends use the art as it is: a stair meets the floor with no end cap, and
    the cob walls read as bright bars beside the treads; if the owner's look wants a landing
    step or darker walls that is new art and a shape pass. Review:
    `art-source/build/review/i2a-house-t2-stairs.png` (`art-source/interiors/review_house_t2.py`
    with `dump-shell.ts`, which runs the game's picker through rolldown).
