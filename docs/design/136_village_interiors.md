# 136 Village interiors: the shells by people (5b part 2)

Status: settled 2026-12-14. Claude's proposal; Q1, Q2 and Q4 settled by the owner the same
day (Q3, the hall, was already settled by note 40).
Follows note 133 (interior art: rulings 1 to 5, the human cottage set built for the farm house),
note 126 (the look follows the residents, with the owner's rulings of 2026-12-06), note 86 (the
checked layouts) and note 132 (the furniture corners, S3 stands). PRIORITIES item 5b part 2.
Per ADR 0002 it follows the idea of Stardew's interiors, not their art.

## Scope

The twelve Hearthwell interiors whose outsides are drawn and approved (note 126), plus the hall:

| Set | Maps | Outside (note 126) |
| --- | --- | --- |
| Brimmer | `general-store`, `smithy`, `hatter`, `inn`, `sawmill`, `burrow-gardener`, `burrow-retired`, `burrow-young` | Shopfront before a burrow; three home burrows |
| Elf | `healer` | Grown pale timber |
| Dwarf | `library` | Dressed stone, carved lintel |
| Kingdom stone | `outpost`, `outpost-rooms`, `hall` | Road station; the old waystation |

Not in this round: the tower, forge, elf's house, fisher's hut and loft, farmstead, mine room and
quarry tent. Their outsides are not drawn yet, and the inside follows the outside (note 41 ruling
3), so each comes with its own outside. The barn, coop and greenhouse are the small sets (note 133
order (e)).

## What is there now

- Every map above is a checked layout with placeholder tiles (floor 3, wall 7, grey fixtures).
- Top walls are mostly 2 rows (measured 2026-12-14: 26 to 74 runs of 2 rows a map, a few of 1
  in the store, sawmill, healer and retired burrow). Note 133 ruling 1 (3 rows everywhere) is
  built only in the farm house (I0). `scripts/interiors/grow-top-walls.mjs` does the rest.
- The shell picker (`src/core/interior-shell.ts`) and the human set work for `house.json` only.

## What Stardew shows (the owner's saved images, checked 2026-12-14)

- **Pierre's:** the shop, the passages and the family's living room share one shell (honey
  plank floor, a pale panelled wall over a wainscot). Each private room has its own wallpaper
  and floor for its resident: a dark starry room, a violet bedroom, a chequered kitchen.
- Rooms are square cornered with straight walls; the outline is stepped (note 86 pattern 9).
- The trade shows in fixed pieces: Clint's furnace and anvil, Robin's workbench and lumber, the
  Saloon's bar and barrels. Furniture in villager rooms is the same kind of art the player buys.

## Proposed (Claude)

1. **One shell set a people, drawn on the human set's system:** 16 by 48 face strips (plain
   variants, a post or trim, a window, a patch), the rim rule for caps and corners, 48 by 48
   floor blocks cut in ninths, doorway, passage, stairs where a map has them. The picker
   becomes per map: a map names its set, and a room may name another (Q1, Q2).
2. **The Brimmer set has two looks (Q1):** the **shopfront rooms** (shop floor, workshop, tap
   room) in timber: plank floor, boarded wall with posts, the shop windows where the outside
   has them; the **burrow rooms** behind (living room, kitchen, bedrooms, the three home
   burrows) in limewashed earth plaster on a timber frame, a curved top to the wall face, round
   windows only where the mound shows them, a brick or quarry tile floor. Q4 sets how round.
3. **Private rooms show their resident (Q2):** the bedroom shells take one of the 20 drawn
   coverings (note 135 ruling 3) or a covering of their own, picked for the person, as
   Pierre's family rooms are; the shared rooms keep the set.
4. **Built-in pieces belong to the building and are drawn per set:** counters, shop shelves,
   the kitchen strip, hearths, the bar, and each trade's working pieces (forge, anvil and
   quench tub; saw bench and mill gearing; hat blocks and the sewing table; the ward beds and
   screens; the library's shelf blocks). The four furniture stands (note 132 S3) are drawn in
   their shops in the same package as the shell.
5. **Villager furniture is the approved furniture art** (beds, tables, chairs, rugs, lamps):
   each home is furnished from its people's core set (note 130), placed as fixed scenery on the
   map's `fixtures` markers. A piece the core set lacks (a double bed for three in a room, a
   cradle) is a built-in.
6. **Windows and lights:** each window strip sits where the outside picture has a window, with a
   night picture for note 131; lamps and hearths light the rooms as built.
7. **The hall** uses the kingdom stone set, each room ruined and restored as note 40 decisions
   3 and 6 already settle (two tile layers a room, one footprint).
8. **Maps first:** every map in scope gets its top walls grown to 3 rows in one package before
   any art (note 133 I0 for the village); markers, fixtures, exits, villager spots and the
   reach tests move with it.

## Order and packages

- **V0, the maps:** 3 row top walls in the 13 maps (proposal 8).
- **V1, the Brimmer key frame:** the general store (shop and home in one map, the human corner
  and its stand, the most visited room): references, seed, shape pass, reviewer, hand draw
  round, the owner's look. Review images show a human and a Brimmer (rooms taller than a
  person) and the ground shadow.
- **V2, Brimmer in game:** the set packed into a sheet, the picker per map, the store drawn.
- **V3, the other seven Brimmer maps:** smithy, hatter, inn, sawmill, three burrows, with
  their trade pieces.
- **V4, elf (healer with its stand), V5 dwarf (library with its stand), V6 kingdom stone
  (Outpost and its rooms, then the hall).** Each starts with a key frame of its own map.

## Questions for the owner (2026-12-14)

- **Q1** Brimmer shop and home: two looks (timber front rooms, plastered burrow rooms behind),
  or one shell for the whole building (Stardew, Pierre's).
- **Q2** Private rooms: a covering per resident (Stardew), or the set's shell everywhere.
- **Q4** Burrow rooms: rounded wall tops and rounded corners, or square rooms (Stardew).

## Owner rulings (2026-12-14)

1. **Brimmer shop and home: two looks.** The shop rooms (shop floor, workshop, tap room) are
   timber, the family's rooms behind are the burrow: limewashed earth plaster, a brick or tile
   floor, round windows only where the mound shows them (proposal 2). Considered: one shell for
   the whole building (Stardew, Pierre's, checked in the saved image).
2. **Private rooms show their resident (Stardew, Pierre's, checked).** Each private room takes
   one of the 20 drawn coverings picked for its resident, and a covering of its own only where
   none fits (proposal 3). Considered: the set's shell everywhere.
3. **Burrow rooms are rounded (Q4, after the MK1 mock-ups).** The top wall face is a barrel
   vault: its top edge curves down toward each end of a room, with timber ribs following the
   curve, and the rim rounds at a room's inner and outer corners (about one tile). This covers
   the three home burrows and the family rooms behind the shops; the timber shop rooms stay
   square. Considered: half round (vault face, square corners), square rooms (Stardew, every
   saved interior).

## Mock-ups

- **MK1 burrow shape (2026-12-14):** `art-source/interiors/brimmer/mockup_mk1.py` writes
  `art-source/build/review/mk1-burrow-shape.png`: the young adults' burrow's south band (two
  bedrooms and the living room, top walls grown to 3 rows in the render only), drawn rounded,
  half round and square with the same plaster, oak plate and wainscot, quarry tile floor and
  Brimmer core pieces, a human and a Brimmer on the ground shadow, and the outside at 2x. A
  decision aid only: no shape pass, rough tiles and doorways. Reference: Leah's Cottage (a wide
  bevelled rim, a two band face, furniture on the walls with open floor). For V1, also study
  the saved 1 and 2 Willow Lane, 1 River Road and Mayor's Manor interiors, and note that the
  plaster band must read taller than in MK1 (the wainscot and plate took half the face).

## Open

- None for the design. V0 is next.

## Built

- **V0, the maps (2026-12-14):** every top wall in the 13 maps is 3 rows or more
  (`tests/village-top-walls.test.ts`). One empty row was inserted at the top of each map (two in
  the hall), then `grow-top-walls.mjs` grew the walls into it. Walls boxed in by a room above
  got rows inserted mid-map (old row, rows, in the order done, numbering at that point):
  store 8+2; smithy 14+1, 7+2; hatter 14+1, 7+1, 7+1; inn 21+1, 13+1; sawmill 14+1, 14+1, 8+2;
  healer 13+2, 10+1, 7+2; library 13+1, 6+2; gardener's and young adults' burrows 8+1; retired
  burrow 10+2; steward's rooms 8+1; hall 14+1, 14+1, 10+1; the Outpost only the top row.
- New sizes (width by height): store 31 by 34, smithy 21 by 30, hatter 27 by 31, inn 44 by 35,
  sawmill 31 by 32, gardener 30 by 22, retired 32 by 24, young 28 by 22, healer 22 by 29,
  library 35 by 34, Outpost 18 by 24, steward's rooms 19 by 21, hall 48 by 25.
- A mid-map insert moves the rooms below the line down. A wall over a floor grows downward (the
  lower room's top wall thickens); floor over floor is stretched (a room that crosses the line
  gets taller by the inserted rows, and a tall fixture there is continued, so the store's
  parents' bed and the healer's ward beds are 2 rows longer). Rooms lost nothing; check the
  stretched rooms in the V1 key frame.
- References moved: `orders.json` places (7), the hall's `festival-spots.json` layout (starts,
  spots, props), `tests/helpers/interior.ts` aisle exceptions (by `V0_INSERTS`), literal numbers
  in `townfolk`, `furnitureCorners`, `festivalroutes` and `hearthwell-interiors` tests, and two
  doors in `scripts/playtest/hearthwell.mjs`. Villagers, gates, heart events and corners use
  marker names, so they moved with the maps.
- Saves: no conversion. Nothing is placed in these maps (`placeableById` gives them no tag, so no
  chests, furniture or machines), and only the resume position `at` can point inside one; it falls
  back to the door if the tile is now blocked (`resumeAt`).
- Scripts: `scripts/interiors/insert-rows.mjs <mapId> --at <rows> [--rows N] [--write]` (the house
  script now calls its `insertRowsAt`); review plot `art-source/interiors/v0_top_walls_plot.py`.
- **V1, the Brimmer set and the store key frame (2026-12-14), seed:** `art-source/interiors/brimmer/seed.py`
  writes the PNGs and `set-sheet.png` (no overwrite without `--force`); `keyframe_store.py` writes
  `art-source/build/review/v1-keyframe-store.png` (the whole store at 3x, the raw set at 4x).
  - **Tiles:** timber `tface-*` (upright oak boards, low dado rail), `plank-a` to `-d` (fixed
    board rows, butts inside a block), square oak rim `tcap-*`; burrow `bface-*` (two oak ribs,
    plaster about three quarters of the face, low skirting), `quarry-a` to `-d`, cream rim with
    `bcorner-*`; shared `doorway`, `passage`, `bpassage`, `step`; built-ins counter, shelves,
    bins, island, display, crates, kitchen strip, `child-bed`, `stand-human`.
  - **Rooms** (`ROOMS` rectangles): shop and bay timber, living room, kitchen and both bedrooms
    burrow; other floor cells are `PASSAGES` (shop side timber with a `step` into the living room).
  - **Coverings:** parents (tidy, bakes) `wallpaper-sprig` and `floor-rush`; Fitch (magpie
    minded, plays outdoors) `wallpaper-daisy` and `floor-checker`.
  - **Judgement calls:** vault and rounded rim are rules in code (cap and ribs drop up to 14 px
    over the last 40 px of a room, rooms 6 wide or more; 16 px disk opening). Round windows only
    on the mound's two sides (kitchen strip, a `round-window` piece on the parents' paper). The
    stretched bed block takes `quilt-bed` at its top; sofa block two armchairs.
  - **For the shape pass:** shop boards and planks close in value; quarry grout reads as brick
    in passages; bins, counter, island, shelves, range, larder and stand are blocks with seed
    goods; the `step` hardly reads; plaster lumps and patch are seed marks.
- **V1b shape pass (2026-12-14):** the PNGs in `art-source/interiors/brimmer/` are now the source.
  - **Shop timber:** planks redrawn in darker, warmer bark and thatch tones (about 100 against the
    wall's 140), adze lit edges, grain runs, two knots a block, butts staggered, the board that
    crosses a block edge fixed per row so any block still joins. Wall boards got lit adze slivers,
    knots and a lit dado rail.
  - **Quarry:** 1 px light stone grout, 11 px tiles with lit and shaded edges, per tile value, one wear
    patch, chipped corners; passages and `step` rebuilt from the new crops.
  - **Plaster faces:** soft limewash lumps, a hairline crack, a flaked earth patch; ribs oak with a lit
    edge and two rim pegs.
  - **Built-ins:** counter (lit top, nosing, one raised panel and brass pull a tile), shelves and
    island (jars, sacks, tins, bottles, loaves of varied height), bins (slatted box, tag, heaped
    produce), range (lit brick courses, flue, hob), larder (panelled doors), crates (rope, posts),
    lectern (turned post, book). `kcounter` and `ksink` are untouched.
  - **Step:** lit nosing, dark riser and a cast shadow on the planks. **Key frame:** shop rug gone
    (human rag rug stays), child's room takes `burrow-rug@1`, living room `braided-rug`. Face
    segments cut by a passage vault separately (`render` in `seed.py`).
  - **For the reviewer:** shelf rows repeat in pairs, island baskets read as fruit on a rail, the
    plaster lumps are faint, the 1 px grout chips read grey at 3x, the `step` is in shade and small.
- **V1c review round (2026-12-14):** read at 3x against the Pierre's and River Road references for value
  and readability, and fixed. Before and after: `art-source/build/review/v1c-before-after.png`.
  - **Found and fixed:** shop planks read as brick (short, red, dark, busy); now long boards (at most
    one butt a row, three rows of six, butts 12 px or more apart), warm `post` browns, one seam tone
    and sparse grain, the row tone fixed so any block joins any other. Quarry grout was grey and noisy;
    now 8 px tiles (two to a cell), warm grout from the tile's own ramp, four chips and one scuff a
    block, no per tile jitter. Passages are the room floor carried on (the edge shade alone darkens
    them), not a dark boxed tile; `doorway`, `passage`, `bpassage` follow the new floors. `step` redrawn
    larger (lit nosing, riser, shadow). Shelves are four variants (`shelf-0` to `-3`) of twelve
    different rows, the island has two mids (`island-mid-b`) and wicker baskets under heaped goods and
    varied lower shelves; `kcounter` and `ksink` redrawn as panelled oak with a lit top to sit beside
    the range and larder; plaster lumps stronger. Floor logic for passages is in `render` and the key
    frame's `floor_at`.
  - **Left:** the plank floor is only about 28 levels darker than the wall (no step between `post 3`
    and `post 2` that is calmer); quarry grout is faint at 3x and could take a lit tile edge; plaster
    lumps are still soft; the island's lower shelf goods are small; `seed.py` is stale for these
    pictures (the PNGs are the source).
- **V1d hand-draw round (2026-12-14):** marks placed one by one with `px`-style pixel edits (no
  scatter, no regeneration); block edge rows and columns checked unchanged so every block still
  joins. Before and after: `art-source/build/review/v1d-before-after.png` (shop on top, rooms below;
  `v1d-before.png` is the old key frame).
  - **Planks:** per block three nail pairs at butts, two knots, four lit board edge runs and three
    darker worn runs. **Quarry:** nine lit top-left tile edges, three chips and two or three
    stippled darker tiles a block; grout unchanged and warm. **Plaster faces:** two or three clear
    lumps a face (lit top, shadow below), cracks kept. **Island lower shelves** (`island-mid`,
    `island-mid-b`): bigger jars, sacks, bolts of cloth (red, green), a jam jar.
  - **Also:** new `counter-mid-b` (pull on the other door, worn top, nicks) used for the second mid
    counter tile; two knots and nail pairs on `tface-plain-0` and `-1`.
  - **Left:** shop shelves and bins still repeat; knots read as dots at 3x and could vary in shape;
    timber wall boards are only lightly varied; `seed.py` is stale (PNGs are the source).
- **V1e final fixes (2026-12-14):** owner looked at the store key frame on 2026-12-14: looks great;
  approved the set look with these three fixes. Before and after (shop only, 3x):
  `art-source/build/review/v1e-before-after.png`.
  - **Shelves and bins:** `shelf-4` to `-8` mix the twelve shelf rows of `shelf-0` to `-3` (flipped,
    fruit and amber swapped, leaf and thatch swapped), so nine shelves are all different; new bins
    `bin-3` (potatoes) and `bin-4` (beets), hand placed heaps on a mound; `keyframe_store.py` places
    them so no two neighbours match.
  - **Planks:** the old cross knots are gone; each block has one oval knot (darker ring, grain lines
    bending round it) at a different spot per block. Block edge pixels unchanged.
  - **Timber wall boards:** `tface-plain-0` and `-1` move one seam (wider boards), one board a darker
    tone, a few lit edge runs; `post`, `patch` and `window` take a darker board and lit runs. Strip
    edge columns unchanged so the faces still join.
- **V2 Brimmer in game (2026-12-14):** the approved set packed and the general store drawn.
  - **Sheet:** `art-source/interiors/export.py` packs the frozen PNGs into
    `art/interiors/interior-brimmer-16x16` (135 cells: face strips cut to rows
    `int-brimmer-tface-<kind>-<row>`, plank and quarry blocks to ninths, doorway, passage,
    `bpassage`, step, `void`, the named rim pieces and `int-brimmer-rim`, a swatch of the
    timber rim, void and cream rim), `-16x48` (whole face strips for the vault, shelves,
    island, range, larder, child bed), `-16x32` (counters incl. `counter-mid-b`, bins, kitchen
    strip, stand) and `-32x48` (display, crates); tall pieces sit on the cell's foot. Named
    rim pieces (`tcap-*`, `tcorner-out-*`, `bcorner-<corner>-<0..3>`, `bvault-left`,
    `-right`, `bcap-*`) are the seed's `render` on its sample rooms, transparent off the rim.
  - **Picker:** `src/core/interior-rooms.ts`, free of Phaser. A map with a plan in
    `src/content/interior-rooms.json` names its set; each room takes a look and may take a
    covering. It ports `render` whole: the rim rule, the vault per face segment and the
    rounded corners (a disk opening, so a 2 cell reach: one pixel pass over the map, exact
    distance transform). A cell whose rim equals a named piece is named, else drawn by rule.
    The house picker (`interior-shell.ts`) is unchanged. Tested in
    `tests/interior-brimmer.test.ts`: the store's wall tops and rims equal the key frame's
    render in every cell (`tests/fixtures/brimmer-store-rims.json`, made by
    `brimmer/rims_fixture.py`).
  - **Floor mixing:** planks take one of the four blocks per 3 by 3 group by hash and flip
    across on a hash bit (the edge columns of every block are equal, so joins hold); no flip
    down, as the lit board edges would face the wrong way. Quarry grout repeats every tile and
    sits on the left and top, so a flip would double it: each quarry cell takes its own block
    and ninth by hash instead, which breaks the grid more than a flip.
  - **Drawn:** the store, both looks, the two coverings, doorway and step; built-ins on the
    plan's `builtins` (the map has no fixture markers, so the key frame's table moved to the
    data): shelves, counter, bins, island, displays, crates, kitchen strip, child bed, the
    human stand; shelf and bin neighbours never match. Night (note 131) draws over unchanged.
    Review: `art-source/build/review/v2-store-game.png` (in game beside the key frame, 3x).
  - **Still placeholder:** the household furniture blocks (parents' bed, favour shelves,
    hearth, armchairs, tables and chairs, the human corner's shelf and plant), wall pieces
    (round window, lamps, painting) and the other seven Brimmer maps (V3). The two stretched V0
    bed blocks (store parents, healer ward) stay as they are.
  - **Judgement calls:** the room table is content data, not map objects, so the maps stay
    untouched (no marker moves) and V3 adds its maps to the same file. Built-ins are drawn
    into the ground picture, as the house's counter is, so a person stands over them, not
    behind; the contact shade is the house's 30 percent dark.
- **V3a the other seven Brimmer maps (2026-12-14):** plans in `src/content/interior-rooms.json`
  for smithy, hatter, inn, sawmill and the three burrows; the picker and the painter are
  unchanged (a map with a plan is composed by `paintRooms`). Data, tests
  (`tests/interior-brimmer.test.ts`: every floor cell in a room or passage, every map
  composes, no matching neighbour shelves or bins) and the review tool
  (`brimmer/review_v3a.py`, `dump-rooms.ts` takes `MAP`). Review:
  `art-source/build/review/v3a-maps.png` (all seven at 2x).
  - **Smithy:** shop and forge timber; kitchen, living room and Bramwell's bedroom plaster.
    Bramwell (smith, forge by 16:00) takes `wallpaper-ironband` and `floor-ironplate`. Built-ins:
    counter, kitchen strip, crates. Placeholders: forge, anvil and quench cluster, grinder
    bench, tool racks and ore bin, hearth, table, sofa, bed, wardrobes, pantry shelves.
  - **Hatter:** hat shop timber; kitchen, living room and two bedrooms plaster. Cordelia (tidy,
    sews) `wallpaper-linen` and `floor-planks`; Barnaby (sketches on the green) `wallpaper-fern`
    and `floor-leaf`. Built-ins: two runs of shelves, counter, a display, kitchen strip.
    Placeholders: sewing table, dye pots, hat block tables, second display pair, beds, hearth,
    living room table, kitchen table and stove.
  - **Inn:** tap room timber; guest rooms, pantry, kitchen, family room and bedrooms plaster.
    Hattie and Podge share `wallpaper-burrow` and `floor-earth`; Pim (travellers' tales)
    `wallpaper-stars` and `floor-starlit`; the courier Aldreth (roads and waystations)
    `wallpaper-ashlar` and `floor-slate`; the guest rooms and family room keep the set.
    Built-ins: bar counter (9 cells), kitchen strip. Placeholders: bar front row, bottle racks,
    six tables, hearth, eight guest beds and cabinets, kitchen island, the pantry shelves,
    both beds and wardrobes.
  - **Sawmill:** shop and workshop timber; kitchen, living room, pantry, Wren's room and the
    parents' bedroom plaster. Tilda and Rufus (timber) `wallpaper-moss` and `floor-birch`;
    Wren (plays on the green and river) `wallpaper-daisy` and `floor-rush`. Built-ins: counter,
    three crate stacks (the lumber), kitchen strip. Placeholders: lumber rack, saw bench, mill
    gearing, log racks, big bed, child bed, wardrobes, hearth, tables.
  - **Burrow gardener, retired, young:** all plaster. Alder `wallpaper-moss` and `floor-earth`
    (garden soil); Hester and Walter (early to bed, tidy) `wallpaper-linen` and `floor-rush`;
    Toby `wallpaper-sprig` and `floor-checker`; Linnet (runs the river path) `wallpaper-fern`
    and `floor-birch`; Thistle (kitchen, errands) `wallpaper-sprig` and `floor-leaf`. Built-ins:
    kitchen strip. Placeholders: pantry shelves, hearths, tables, beds, wardrobes, potting
    benches, the retired sunroom pieces.
  - **Judgement calls:** no window strips anywhere, as the outsides' windows are not checked
    (to add with the next art step); no round windows. Strips are posts on the shop faces and
    patches on the plaster, at columns picked by eye. East to west passages (inn tap room to
    kitchen, sawmill shop to workshop, retired sunroom) have no step, as the step piece is
    drawn across a north to south passage. The inn's back room is called pantry and the
    guest rooms are one big room, no resident rooms; the bar counter stands on the bar's
    back row with the front row left grey. Crates stand over the fixture cells and overlap
    the unmarked cell above, as the shelves do.
- **V3b (2026-12-14), seed:** the trade pieces of the smithy, hatter, inn and sawmill, drawn in the
  Brimmer timber shop look (oak ramp, lit top edges, iron in the silver ramp) and placed on their
  fixture cells. `art-source/interiors/brimmer/seed_trades.py` writes 34 PNGs beside the set (no
  overwrite without `--force`; existing PNGs untouched); `export.py` packs them behind the old
  cells (`TRADES`): the 16x16, 16x32, 16x48 and 32x48 sheets grow at the end, and new sheets
  `interior-brimmer-32x32`, `-48x48` and `-64x48` hold the rest (the human and stone sheets are
  byte for byte the same). Review: `art-source/build/review/v3b-trades.png` (each piece at 4x with
  a human and a Brimmer on the ground shadow, the four shop rooms in game at 2x;
  `brimmer/review_v3b.py`).
  - **Smithy:** forge 48x48 (hood, flue, coal bed), tool-rack-3 48x40 and tool-rack-2 32x40 (wall
    boards with hung tools over a low bench), ore-bin-0/1 16x32 (ore, coal), anvil 32x32 on a
    stump, quench-tub 32x32, grinder 32x48 (stone wheel in a frame on a trestle), bar-rack 16x48.
  - **Hatter:** hat-display-0/1 32x32 (trestle with hats on wooden heads), sewing-table 32x32,
    sewing-machine 16x32 (treadle), dye-pots 16x32, hat-table 32x48, hat-bench 48x32.
  - **Inn:** bar-front-left, -mid, -mid-b, -right 16x16 (panel skirt, kick board, brass foot rail on
    the front row), bottle-rack-0/1 48x40 (wall), inn-table-0/1 64x40 (a 4 by 2 block: back bench,
    table with tankards, front bench; the core set only has a 2 by 2 round table, so no fit),
    cask-stack 32x48 (three casks and a keg, brass taps) in the pantry's 2 by 2 block.
  - **Sawmill:** lumber-rack-0/1 48x48 (wall, plank layers on posts), lumber-rack-side 16x48,
    lumber-stack 32x32, saw-bench 64x48 (frame saw over a log carriage), mill-gear-top 32x48 and
    mill-gear-base 32x32 (two pieces stacked on the 2 by 4 block: shaft and wooden cogs),
    log-rack-low 48x32 and log-rack-tall 32x48.
  - **Judgement calls:** the map markers carry no piece names, so each block was matched by its
    cell shape and the nearest spot or marker (forge in the alcove's 3 wide row, saw bench beside
    `spot-workshop-saw`, sewing machine and dye pots on their marker cells). A block is drawn by
    one picture covering it: a 1 by 2 block is a 16x32, a 4 by 2 table a 64x40, tall pieces
    reach one cell up. The 1 by 3 smithy block on the west wall is a bar rack and the 1 by 4
    column on the east wall two ore bins (not in the brief). The hatter's old `display` (fruit
    baskets) became `hat-display-0` so the shop does not sell hats from fruit stands. The inn's
    4 by 2 gid 11 block in the kitchen and the three wide hearth row stay grey (household).
    The test `has every built-in the trade maps name in a sheet` is in
    `tests/interior-brimmer.test.ts`.
  - **For the shape pass:** hats on the hat blocks are saturated cones with little head showing;
    the inn tables read as two benches and a slab, the table needs legs and a lit edge; log ends
    and cogs are low contrast on the oak floor; the forge hood is a plain trapezoid and the coal
    glow is a stripe; the saw blade and carriage are thin; the casks are boxes with hoops (need
    bulge and stave shading); sewing machine and dye pots are small; tool silhouettes are
    seed marks; the mill gear pair needs a shaft that lines up across the join.
- **V3c (2026-12-14) shape pass, smithy and inn:** the 18 smithy and inn trade PNGs redrawn with
  marks placed by hand coordinates (no scatter, no regeneration), sizes and footprints kept, and
  judged at 8x; they are now the source (`seed_trades.py` keeps `SHAPED` even with `--force`).
  Sheets re-exported; only these 18 cells changed. Review:
  `art-source/build/review/v3c-before-after.png` (each piece before and after at 4x with a human
  and a Brimmer on the ground shadow, the smithy and inn in game at 2x; `brimmer/review_v3c.py`).
  - **Smithy:** forge with a stone flue, a flared hood (lit left slope, soot over the fire, an
    iron lip band lit amber from below), a stone slab with a coal bed in ember steps round a hot
    core, and a brick front of lit courses with quoins and an arched ash mouth; tool racks with
    tongs (ring, arms to a pivot, jaws), hammers, a saw and a file, lit metal, a bench with a lit
    nosing; ore bins in the store bins' slatted box with heaped lumps (stone and copper; coal with
    a steel sheen); anvil with a lit face and horn, hardy hole and a hammer on a bark stump; quench
    tub of bulging staves, two lit hoops, water with a lit back rim and tongs; grinder wheel with a
    lit rim on an axle and crank, dipping in a trough; `bar-rack` is iron, steel and copper rods of
    varied height in a trough under a pegged rail.
  - **Inn:** bar front continues the counter's front down (bead moulding, one raised panel a
    cell, kick board, brass foot rail on brackets, end caps); bottle racks with lit shelf lips and
    wine bottles, tall bottles, jugs, flasks, vials, pewter mugs and lying bottles in green, amber,
    brown, wine and clear (one blue each); inn tables with an oak top, lit nosing and legs between
    a back and a front bench, tankards, plates, a candle or a jug; cask stack of three casks with
    stave heads, lit hoops and brass taps, the keg on top with bulging staves.
  - **Left:** in the inn the bar front block is 7 cells (x 3 to 9) under a 9 cell counter (x 3 to
    11), so the lower tier stops short; widening it is a content change in `interior-rooms.json`.
    The hatter and sawmill pieces are the next shape pass.
- **V3d (2026-12-14) shape pass, hatter and sawmill:** the 16 hatter and sawmill trade PNGs
  redrawn with marks placed by hand coordinates (no scatter, no regeneration), sizes and
  footprints kept, judged at 8x in two rounds; they are now the source (added to `SHAPED`).
  Sheets re-exported; only these 16 cells changed. Review:
  `art-source/build/review/v3d-before-after.png` (each piece before and after at 4x with a human
  and a Brimmer on the ground shadow, the hatter and sawmill in game at 2x;
  `brimmer/review_v3d.py`).
  - **Hatter:** pale wooden hat blocks (lit crown, chin, peg and foot) carrying felt hats in
    brown, moss, wine, slate and one straw: bowler, wide brim, cloche, top hat and boater, each
    brim with a lit edge and a shadow row on the block; one bare block on `hat-display-1`;
    ribbons over the table edges. Sewing table with folded felts, spools, a pin cushion, shears
    and a tape over the edge. The `sewing-machine` cell is now a tall spool and thread stand
    (three shelves of spools, a skein on a side peg): this world has no machines of that age,
    so the cell keeps its name but not the machine. Dye pots: two earthen pots, indigo at the
    back with a stirring stick, weld yellow in front with madder cloth hung over the rim, liquid
    lit along the back rim. Hat table: a moss hood tied on a block, a ribbon reel, a pin cushion
    and a hat stand with a boater and a bowler.
  - **Sawmill:** lumber racks of 3 row boards in five woods with lit end grain where a board
    stops short, arms under each layer, a top rail with no post above it; the side rack and the
    floor stack show board ends (end grain) in layers on stickers and bearers. Saw bench: a frame
    saw (uprights, top beam, sash) with a steel blade and teeth, a log with bark and a ringed end
    on the carriage, a cut slab past the blade, sawdust at the foot. Mill gearing: a face-on spur
    wheel (16 wooden teeth, 8 spokes, iron hub, axle in bearing blocks) driving a lantern pinion
    on a vertical shaft that runs across the join into a millstone tun in the base (stone in the
    lid, staves, iron hoops); checked in the composed room. Log racks: pale ringed log ends with
    bark rims, a clear value step on the oak floor.
  - **Left:** the hats are small at 32 px wide (three a table); the lumber stack's top face is
    plain; a leaf-level pass (owner, optional) could add felt texture and grain.
- **H1 household furniture (2026-12-14):** the approved Brimmer core furniture
  (`art-source/furniture/brimmer/`, unchanged) is packed into the Brimmer sheets by `export.py`
  (`HOUSEHOLD`, read from the furniture PNGs, which stay the single source; new sheets
  `interior-brimmer-48x32` and `-32x64`) and placed as built-ins on the fixture blocks of all eight
  Brimmer maps (`src/content/interior-rooms.json`). A built-in may now carry a fourth number, px to
  lift it (wall pieces). Review: `art-source/build/review/h1-household.png` (`brimmer/review_h1.py`;
  home rooms at 2x, a human and a Brimmer in the store's living room).
  - **Placed:** beds (`quilt-bed-1` on 2 wide blocks, `quilt-bed-0` on 3 wide ones, the inn's eight
    guest beds as pairs), hearths with a plant beside, 2 wide shelf and desk blocks in bedrooms as
    `favour-shelf` (as the V1 key frame did), tables with a chair, sofa blocks as two armchairs between
    a plant and a hat-peg lamp, rugs in home rooms (`burrow-rug-0`, `braided-rug-0`), wall lamps and a
    painting in living rooms, lamps in bedrooms, round windows only in the store and at the burrows'
    west and east rooms.
  - **Judgement calls:** the two stretched bed blocks (store parents, 2 by 4) take `quilt-bed-1`,
    which fits the block exactly, so no grey or invisible blocker is left (the key frame's `quilt-bed-0`
    at the top would leave two blocked rows). The healer's ward beds are not in this package (V4).
    Single row table blocks stand with the picture one row lower. Round windows of the other shop homes
    wait for their outsides to be checked. Hearths and lamps use the unlit pictures; lit ones (`-lit`)
    are a follow-up (they need the note 131 light map to pick per piece, more than a few lines).
  - **Still grey (the core set lacks them):** pantry and kitchen shelf runs, crate blocks in
    kitchens and bedrooms (toy crates, cabinets, guest cabinets), the inn pantry shelves, living room
    bookcases, potting benches and sheds, the retired sunroom's display and shelf blocks, and the
    smithy and sawmill pantry shelves.
- **H2 household pieces seed (2026-12-14):** the pieces the core set lacks, drawn per set in the Brimmer
  look (same oak ramp, outline, lit top and left edges as the approved furniture, which is untouched) by
  `art-source/interiors/brimmer/seed_household.py` (14 PNGs, no overwrite without `--force`), packed by
  `export.py` (`HOUSEHOLD_SEED`, appended after the older cells so sheet ids stay stable) and placed on every
  formerly grey block of the eight Brimmer maps. No grey fixture block is left.
  - **Pieces:** pantry-shelf-0/1/2 16x32 (jars, sacks, crocks), sun-shelf 16x32 (seed trays, pressed flower
    frame), bookcase-0/1 16x48, dresser 32x48 (plates and cups over cupboard doors), drawers 32x32,
    toy-crate 32x32, guest-cabinet 32x48, potting-bench-0/1 32x32, garden-shed 32x48, sun-display 32x32.
  - **Placed:** pantry shelf runs one per cell (never two alike side by side) in the kitchens, the inn and
    sawmill pantries; dressers on the 2 by 2 kitchen blocks; bookcases on the living room runs of the retired
    and young burrows; toy crates in Wren's and Toby's rooms; drawers in the other bedrooms; guest cabinets
    between the inn's bed pairs; potting benches and garden sheds in the gardener's shed; sun-shelf and
    sun-display in the retired sunroom. Review: `art-source/build/review/h2-seed.png`
    (`brimmer/review_h2.py`: the eight maps at 2x, every new piece at 4x with the ground shadow, a human
    and a Brimmer).
  - **Judgement calls:** runs use one 16 px piece per cell, so a block of any width is covered without extra
    cells; a 2 by 2 block takes one 32 px piece standing on its lower row; the pantry shelf is 16x32 (the
    kitchen strip's height) not the 16x48 of a shop shelf; the garden shed front is a free-standing piece, not
    a wall build. Markers, exits and fixture cells are unmoved.
  - **Next:** the H3 shape pass on these seeds (nothing is polished: shelf contents are even, the shed and
    toy crate are plain).
- **H3 shape pass, household pieces (2026-12-14):** the 14 H2 seeds redrawn with marks placed by hand
  coordinates (no scatter, no random numbers), sizes kept, judged at 8x and in game at 2x in two rounds;
  they are now the source (`seed_household.py` keeps `SHAPED`, all 14, even with `--force`). Sheets
  re-exported; only the household cells changed. Review: `art-source/build/review/h3-before-after.png`
  (each piece before and after at 4x with a human and a Brimmer on the ground shadow, the retired
  burrow kitchen and living room in game at 2x; `brimmer/review_h3.py`).
  - **Shelves:** every shelf piece now has the shop shelf frame (rounded cornice, dark back with a shade
    under the cornice, lit left side, lit lips, plinth with a contact shade). Pantry shelves carry honey,
    jam and pickle jars of different heights, slumped grain sacks with a red tie, glazed crocks, eggs in a
    bowl, a cheese, a loaf, onions, a bottle and herb bundles hung from the cornice; gaps on every shelf
    and no two variants alike. The sun shelf has a pressed flower frame, a potted sprig, seed trays and
    seed packets. Bookcases: books of uneven height, a book leaning on its neighbour, flat stacks with
    page edges, a potted plant on one, a brass ornament on the other.
  - **Cabinets:** dresser with an arched crest and a brass boss, plates and a stack of bowls standing on
    the top shelf, cups on hooks, a jug and a teapot, a worktop and round topped raised panels with brass
    knobs. Guest cabinet the same carving, four round topped panels, hinges, a hat box and a folded
    blanket on top. Drawers on bun feet with two knobs a drawer, a jug in a wash bowl, a folded cloth and
    a candle on top. Toy crate of planks with corner posts, nails and a rope handle, a ball, a rag doll, a
    hobby horse and a wooden block poking out. Sun display: glazed doors with glazing bars and light
    streaks over pressed flowers, a pot, a seed tray and packets.
  - **Garden:** potting benches with pots of seedlings, a tipped pot with spilled soil and a trowel, or a
    seed tray, a flower and a watering can; a sack and pots on the lower shelf. Garden shed of uneven
    planks with nails, a Z braced door, a rake and a spade hung on the wall, a hoop of twine.
  - **Judgement calls:** the shed keeps its pitched tile roof (lower slopes, a lit barge board) rather than
    only a roof edge, since it stands free in the shed room and reads as a shed by its roof; shelf goods
    have no outline on the dark back (as the shop shelves), cabinets and toys keep the set outline; the
    pantry shelf is still read as three repeating variants in a long run (the run order in the maps is
    unchanged).
- **H4 independent review (2026-12-14):** the 14 shaped pieces and every household placement in the eight
  Brimmer maps judged fresh at 2x in game (`review_h2.py` rerun) against the approved furniture and the V2
  store key frame. Review: `art-source/build/review/h4-review.png` (`brimmer/review_h4.py`: each changed room
  before, at the H3 commit, and after, 2x in game, a human and a Brimmer on the ground shadow).
  - **Findings, ranked:** (1) the gardener's potting shed stood three garden sheds in the room, two side by
    side on the worktable block where the potting spot faces, so it read as a row of huts indoors; (2) the
    retired sunroom had five identical sun shelves, in a pair and a triple, and a lone one at the south wall,
    so it read as a second pantry; (3) the young burrow showed the same favour shelf four times, twice in
    Thistle's room; (4) the store child's room held the shop's storage crates, so it read as a box room;
    (5) every pantry run repeated its variants in a fixed 0, 1, 2 order, a visible period in long runs; (6) the
    committed Brimmer sheets lagged the H3 source PNGs by a few top rows (potting benches, sun display, two
    32x48 cells).
  - **Fixed:** (1) the worktable block takes the two potting benches, one garden shed stays in the corner,
    the wall run reads sun shelf, bench, sun shelf, planter, bench, sun shelf, and the south block takes
    two produce bins (greens, roots); (2) planters between single sun shelves, a planter at the south
    wall; (3) a glazed display case (sun display) in the living room and drawers on Thistle's floor block;
    (4) a toy crate for the crates; (5) each run reordered without a period (never two alike side by side,
    columns included); (6) re-exported. Markers, exits and fixture cells unmoved; no grey block.
  - **Left, and why:** the pantry shelf variants share frame and fill, so long runs still read as a grid of
    alike shelves; that is a mark level matter for the H5 hand round (vary the goods' masses), not placement.
    The bookcase pair alternates in the retired living room for the same reason. The sun display's pale blue
    glass is cool against warm plaster, but it matches the approved round window's glass value, so kept. The
    smithy bedroom is large and sparse; it has only a bed, a shelf and a rug block, and filling it needs new
    fixture cells (a map change, outside this package). Drawers against a south wall show their front, as
    every top down south wall piece in the set does.
  - **Second round:** not needed for placement. The pieces themselves had no shape or value fault worth a
    redraw; the H5 hand round covers the remaining sameness.
- **H5 hand draw round (2026-12-14):** the 14 household pieces get FBh's method (note 130): every texture mark
  placed one by one from a hand written list in `art-source/interiors/brimmer/hand_household.py` (FBh's ops
  plus `fill`, `row` and `book`), on the H4 pictures as committed (`d3f71e6d`), judged at 8x crop by crop.
  Sizes, outlines, top left light and the foot shades kept. Review: `art-source/build/review/h5-hand.png`
  (`brimmer/review_h5.py`: each piece H4 and H5 at 4x with a human and a Brimmer, the retired burrow
  kitchen, the inn pantry and the retired living room in game at 2x).
  - **Pantry shelves:** the frame stays shared; each variant has its own goods and fill lines. Shelf 0: onions
    on a string, a honey jar under a cloth, a lidded crock; a burlap sack slumped over the lip, a cheese wheel;
    a loaf, a green bottle, a herb bunch hung head down. Shelf 1: a blue banded stoneware jug, a bottle, a
    honey pot, garlic on a string; a jam jar and a pickle jar, a cheese wedge; a potato basket and a stamped
    flour sack. Shelf 2: dried sage hung head down, eggs in a footed bowl, a banded crock; a cob loaf, a
    brown bottle, a bean jar; a cut cheese in red wax, a small crock, apples in a basket. Gaps sit at
    different heights, so the top edges no longer line up along a run.
  - **Bookcases:** each spine hand placed, 1 or 2 px, its own height, colour and band; bookcase 0 has a
    leaner on its top shelf and two flat stacks, bookcase 1 a potted plant on a flat stack, a leaner against
    the post, a keepsake box in a gap and a second leaner below.
  - **Sun shelf, sun display, potting benches:** seed packets of mixed heights and colours, a packet crate,
    uneven sprout clumps in the trays (the even tufts gone), pots no two alike (a cream banded pot, an open
    soil sack in place of the copied sack on bench 1, a small stack of upturned pots), three different
    pressed flowers in the display frames.
  - **Grain:** short hand lines on every wood face (dresser cornice, top and doors, guest cabinet doors and
    rails, drawer fronts, toy crate planks with one knot, shed walls and door, bench tops and shelves), one
    dark line and one lit streak per door panel, kept off the bevels. The first try ran jogged lines into the
    bevels and read as letters; redrawn straight and shorter. The shed roof shingles get uneven widths in
    place of the fixed three pixel pattern. Dresser: the second blue plate has a green sprig, the third
    hanging bowl is a red cup.
  - **Left:** the pantry basket weave is still a two tone check (it is weave, 6 px wide). No px cleanup ops
    were needed beyond the lists after the 8x read back; px lint is clean on all 14.

## Addendum: a plan of its own per house (owner, 2026-12-14)

After the look at `h2-seed.png` the owner found the household look good but the burrows too
alike. Cause: note 86 batch 3 drew all three from one template (kitchen and pantry north
through a 2 wide passage, living room in the middle, a bedroom each side, door south), and the
shops' family rooms follow it too; H1 then gave every living room the same hearth, settee,
plant, lamp and rug. Ruling (owner, option "unique plan per house", as Stardew's villager
homes are each their own map; not checked against the saved pages): **all eight Brimmer maps
get a plan of their own**, shaped by who lives there, and their own furnishing.

### Rules for the new plans

1. **A different spine per house.** No two houses share the way rooms hang together (chain,
   corridor, hub, open plan, winding passage, one room). The entry also varies: straight into a
   kitchen, into a hall, into a parlour.
2. **One signature room or feature per house** that no other house has.
3. **No standard living room.** Hearth place, seating and rug differ per house; some homes
   live in the kitchen and have no living room.
4. **Shop rooms stay** (approved V3): store floor and human corner, smithy shop and forge, hat
   shop, inn tap room and guest rooms, sawmill shop and workshop. Only the family rooms behind
   are re-planned (judgement call; the owner can widen it).
5. **Kept from note 86 and 61:** the outdoor warp and entry tile, gated bedrooms, 2 wide public
   aisles, every floor tile and mark reachable, 3 row top walls (note 133), wallpaper and
   floor per resident (V3a). The map size may change; the inside need not match the outside.

### The eight plans (briefs)

| Map | People | Spine | Signature |
| --- | --- | --- | --- |
| Store | Odette, Dorrie, Fitch | Chain: shop, stockroom, kitchen | The family lives in a big kitchen-diner (one long table, no living room); Fitch's room off the stockroom |
| Smithy | Bramwell alone | One room | Kitchen and sitting corner in one room against the warm forge wall, the bed in a box-bed alcove |
| Hatter | Cordelia, Barnaby (siblings) | Corridor | A workroom between shop and home (hat blocks, dye pots); a hall with the rooms off it; Barnaby's sketching corner under a north window |
| Inn | Hattie, Podge, Pim, Aldreth lodging | Kitchen hub | The family sits round the big kitchen hearth (no separate family room); Pim's room a small nook off it |
| Sawmill | Tilda, Rufus, Wren | Open plan, split level | Carpenters built their own home: one big timbered room with a carved hearth, a step up to the bedrooms |
| Gardener's burrow | Alder alone | Long, east to west | The potting room grows into a garden room with a window run; kitchen and sitting in one small room |
| Retired burrow | Hester, Walter, Toby | Hub and spokes | A round parlour in the middle, every room off it (kitchen, pantry, couple's room, Toby's room, sunroom) |
| Young adults' burrow | Linnet, Thistle (both at the inn) | Winding warren | Entry straight into the kitchen (Thistle cooks), a crooked passage, two small bedrooms at opposite ends, a shared nook instead of a living room |

### Steps

- **P1 plans:** new plan functions in `docs/design/drafts/interiors-draft/plans.py`, run
  `gen.py` checks, previews for the owner's look (all eight on one sheet).
- **P2 maps:** `tmj-to-map.mjs`, grow the top walls, then the rooms
  (`interior-rooms.json`), built-ins, gates, villager marks and `interior-plans.ts`; tests and
  the playtest targets.
- **P3 furnishing:** per household (rule 3), with the shape pass, the independent review,
  fixes and the hand draw round before the owner's look.

### Built: P1 (2026-12-14)

Plans drafted in `docs/design/drafts/interiors-draft/plans.py` (the plan ASCII is in each
`.txt`), checked with `gen.py`, shown on one sheet by `sheet_p1.py`. Review image:
`art-source/build/review/p1-plans.png` (shop rooms greyed, family rooms named).

- **Store** (`general-store-v2`, 36 by 37): chain shop, stockroom, kitchen-diner; signature
  the long table with benches both sides and a small hearth, no living room; Fitch's room
  off the stockroom, Odette and Dorrie's room north of the diner.
- **Smithy** (22 by 24): one room on the forge's north wall; signature the kitchen run and
  hearth sharing the forge chimney wall, with a box-bed alcove behind the gate.
- **Hatter** (22 by 36): corridor; signature the workroom (hat blocks, dye pots, a stove)
  between shop and hall, Cordelia west, kitchen east, Barnaby's sketching room at the north
  end.
- **Inn** (42 by 32): kitchen hub; signature the big hearth the family sits round, pantry
  north, parents south, Pim's small nook east; tap room, guest wing and courier stay.
- **Sawmill** (30 by 30): open plan, split level; signature the carved hearth in one
  timbered hall, stairs up to a gallery with a bedroom at each end.
- **Gardener's burrow** (33 by 15): long, east to west; entry into the garden room (window
  run), then kitchen-sitting in one small room, then the bedroom.
- **Retired burrow** (32 by 24): hub and spokes; signature the round parlour with a central
  stove, entry straight into it, kitchen, pantry, couple's room, Toby's room, sunroom off it.
- **Young burrow** (24 by 22): winding warren; entry straight into the kitchen, a crooked
  passage, Linnet NW and Thistle E at opposite ends, a shared nook (no living room).

Gates and marks: gate ids unchanged per map (`parents`/`child` at the store, sawmill and
inn, plus `courier` at the inn; `smith`; `cordelia`, `barnaby`; `gardener`; `couple`,
`grandchild`; `young-a`, `young-b`). Every old mark name is kept; the store gets the
pilot's marks including `door-kitchen-1/2`, now on the stockroom to diner opening. Marks
that moved with their rooms: `spot-home-*`, `bed-*`, `spot-potting`, `spot-sunroom`. Shop
marks are at their old plan coordinates. All checks pass (every tile and mark reachable
with gates open, only bedrooms behind gates).

Judgement calls:

- Shop rooms keep their plan coordinates, but the generator re-bases on the plan's
  top-left, so tile coordinates shift in P2 where a plan grows north (hatter, sawmill).
- Stairs (sawmill "step up") are an ordinary 2 wide floor opening; the step is for art in P3.
- The smithy hearth and kitchen run sit on the room's south row against the forge's back
  wall; the hatter's family sits by the workroom stove, the inn's by the kitchen hearth.
- Bedrooms are gated along the wall; Barnaby's and the parents' (store, inn) gates are
  2 wide horizontal doors in the north or south wall.
- The store is output as `general-store-v2`; `general-store.tmj` is untouched.

### Built: P2a (2026-12-14)

The three burrow plans are game maps. Review image: `art-source/build/review/p2a-burrows.png`
(`brimmer/review_p2a.py`, as composed in game at 2x, rooms empty; grey blocks are the drafts'
placeholder fixtures).

- **Maps:** `tmj-to-map.mjs` from the drafts, one row inserted at the top, then
  `grow-top-walls.mjs`. The retired burrow also needed rows inserted mid-map (old row 16 plus 2,
  then old row 9 plus 1) where a wall was boxed in. New sizes: gardener 33 by 16, retired 32 by
  28, young 24 by 23. The door exit is one tile (the converter wrote 2 wide; set to 16 by 16 as
  before); the exit still leads to `hearthwell:from_<id>`, the hearthwell map is untouched.
- **`interior-plans.ts`:** only the three burrow entries changed (the generator output for the
  shops and the other maps was discarded; P2b).
- **Rooms** (`interior-rooms.json`): gardener has Alder's bedroom (`wallpaper-moss`,
  `floor-earth`), the kitchen and sitting room and the garden room (near the potting shed kind).
  Retired has kitchen, pantry, round parlour, Hester and Walter's bedroom (`wallpaper-linen`,
  `floor-rush`), Toby's room (`wallpaper-sprig`, `floor-checker`) and the sunroom. Young has
  Linnet's bedroom (`wallpaper-fern`, `floor-birch`), the shared nook, the kitchen and Thistle's
  bedroom (`wallpaper-sprig`, `floor-leaf`). Passages follow each gate, corridor and the entry;
  no steps; a few wall patch strips.
- **Builtins:** all dropped (empty lists); no test needs them for the burrows. P3 refurnishes.
- **Marks:** P1 gave the retired burrow one `bed-couple` mark, but `villagers.json` names
  `bed-hester` and `bed-walter`; replaced it by those two marks at (1,15) and (3,15), south of
  the double bed. No other coordinate moved; `villagers.json`, `gates.json` and the schedules
  hold no interior coordinates (only mark names), and all resolve.
- **Tests:** `tests/hearthwell-interiors.test.ts` size pins updated to the new sizes. In
  `tests/helpers/interior.ts` the burrows left the V0 row table and their by-design one wide
  tile lists were rewritten for the new plans (bedroom gates, kitchen edges, bench and window
  run edges, parlour rim). `tests/layoutpair.test.ts` fails on the inn draft width (44 vs 42,
  from the P1 inn draft); it is outside P2a and waits for P2b.

### Built: P2b (2026-12-14)

The smithy, hatter and sawmill plans are game maps. Review image:
`art-source/build/review/p2b-shops.png` (`brimmer/review_p2b.py`: the three at 2x, and per map the
shop part before and after side by side, the old one rendered from the commit before P2b).

- **Maps:** `tmj-to-map.mjs`, one row at the top, `grow-top-walls.mjs`, then rows inserted where a
  wall was boxed in (current numbering at that step): smithy 12+2; hatter 19+2, 11+1, 28+1;
  sawmill 11+1, 19+2. New sizes: smithy 22 by 27, hatter 22 by 41, sawmill 30 by 34. The door exit
  is one tile again. The `stage` layer (heart event marks and paths, note 62) is carried: shop
  marks shifted, `centre`, `left`, `right`, `back` re-placed in the family rooms, and the four
  paths re-routed as shortest walks between their marks (the old detours do not fit the new rooms).
- **Shop part:** every shop room, floor, fixture and collision cell is identical to the old map
  after the offset (smithy +1, -3; hatter -1, +10; sawmill -1, +2; checked cell by cell). Services
  and marks in the shop moved by the same offset and keep ids and kinds. Carried `builtins` (the
  V3 trade pieces, those inside the old shop rects): smithy 16 of 41, hatter 21 of 54, sawmill 21
  of 54. Household built-ins dropped (P3). Rendered, the shop parts match except the floor plank
  hash, the face strip alternation (both depend on the column, so a one column shift changes them)
  and the passage and wall rows beside the family rooms.
- **Rooms** (`interior-rooms.json`): smithy kitchen and sitting room (one room) and Bramwell's
  alcove (`wallpaper-ironband`, `floor-ironplate`); hatter Barnaby's sketching room (`wallpaper-fern`,
  `floor-leaf`), Cordelia (`wallpaper-linen`, `floor-planks`), kitchen, workroom and the hall as a
  passage; sawmill Tilda and Rufus (`wallpaper-moss`, `floor-birch`), Wren (`wallpaper-daisy`,
  `floor-rush`), the gallery and the hall. Gates keep their ids; the tile `strips` keys of the
  timber look moved by the shop offset.
- **Marks:** all names kept. Sawmill: `bed-parents` replaced by `bed-tilda` (3,4) and `bed-rufus`
  (3,3), the names `villagers.json` uses. The special orders' hand-in tiles (`orders.json`) moved
  into the new family rooms: smithy (6,11) to (7,8) and (8,11) to (9,8), sawmill (6,11) to (6,16).
- **Tests:** pinned sizes updated (`hearthwell-interiors`, `interior-batch2`); the three maps
  left the V0 row table in `tests/helpers/interior.ts` and their one wide tile lists were rewritten
  in new coordinates. `layoutpair.test.ts` still fails on the inn draft width (P2c).
- **Judgement calls:** the sawmill step up to the gallery is a `steps` entry at the north end of
  the 2 wide timber stair passage (it meets the plaster gallery, as the old step met the living
  room); the sawmill hall is timber (the P1 brief says one timbered room), the gallery and bedrooms
  plaster; the hatter workroom is plaster with the timber passage to the shop stepping into it.
  The smithy's passage to the shop is 5 rows (was 3), because the plan puts the corridor beside
  the forge; the shop itself is unchanged.

### Built: P2c (2026-12-14)

The inn plan is a game map. Review image: `art-source/build/review/p2c-inn.png`
(`brimmer/review_p2c.py`: the inn at 2x, and the approved parts, guest wing with the courier's room and
the tap room, before (the commit before P2c) and after side by side).

- **Map:** `tmj-to-map.mjs` from the P1 draft, one row at the top, then rows 13 and 21 (as V0 did,
  so the tap room and guest wing sit at their old coordinates, offset 0 by 0), then two rows at 25
  where the parents' room was boxed in. Size 42 by 37. That last insert also stretched the tap room,
  so the tap room side (columns 0 to 24) was moved back up two rows; the two bottom rows under it are
  void. The door exit is one tile again. The `stage` layer (heart events) is copied unchanged: every
  mark and path is in the tap room or guest wing.
- **Approved parts:** every ground, fixture and collision cell of the tap room, guest wing and
  courier's room equals the old map (checked cell by cell; two east wall cells of the tap room and one
  door cell were set back to the old wall). Rooms, passages, steps, strips, services, marks and 43
  carried `builtins` are unchanged. Rendered, the parts differ only on the wall edge beside the new
  family rooms (about 1400 pixels, 323 and 1104 in the review).
- **Family part:** pantry (north), kitchen as the hearth hub (household set), Pim's room (`wallpaper-stars`,
  `floor-starlit`) and Hattie and Podge's bedroom (`wallpaper-burrow`, `floor-earth`); no family room.
  Household built-ins dropped (P3). Gates keep their ids (`parents`, `child`, `courier`).
- **Marks:** `bed-parents` split into `bed-hattie` (36,30) and `bed-podge` (38,30), the names
  `villagers.json` uses. The special orders' hand-in tiles (`orders.json`) moved from the guest wing
  into the new rooms: the inn kitchen (7,6) to (33,17), the pantry (5,6) to (34,10).
- **Tests:** pinned size (`hearthwell-interiors`); `layoutpair.test.ts` only read the draft width
  (the P1 draft is 42 by 32), now pinned to that; the inn left the V0 row table in
  `tests/helpers/interior.ts` and its one wide tile list is in new coordinates (the draft's kitchen
  edge strips beside the table and hearth, pantry corners, Pim's nook and the parents' bed ends).

### Built: P2d (2026-12-14)

The general store plan is a game map. Review image: `art-source/build/review/p2d-store.png`
(`brimmer/review_p2d.py`: the store at 2x, and the approved shop part before (commit 849584ec) and
after side by side).

- **Map:** `tmj-to-map.mjs general-store-v2=general-store`, one row at the top, rows inserted where a
  wall was boxed in (numbering at that step): 22+1 (the shop's top wall under the stockroom) and 10+2
  (the diner's top wall under the parents' room), then `grow-top-walls.mjs`. Size 36 by 41 (was 31 by
  34). `general-store.tmj` (the template) is untouched. The door exit is one tile again (the draft's
  second door cell is wall). The shop part moved by (-2, +7).
- **Approved parts (rule 4):** every ground, fixture and collision cell of the shop, bay and door
  passage equals the old map after the offset (checked cell by cell), except two wall cells at the
  corner beside the new rooms. The human corner (the stand and its shelf and crates) is in the old map
  but not in the draft, so its five fixture and collision cells were carried by hand, with the
  `furn-stand` service (kind `furn-stand-human`). Services `shop`, `shop-2` and their kinds, 33 trade
  `builtins` (those inside the old shop rects, plus the human corner's shelf and plant), the timber
  strips (moved 2 columns) and the passage with its step are carried. Rendered, the shop part differs
  only in the plank block hash (it depends on the column and row of a 3 by 3 group, so any shift
  changes which block lands where), as at P2b.
- **Family part:** stockroom (household set, plaster, a step from the timber passage), Fitch's room
  (`wallpaper-daisy`, `floor-checker`, as before), the kitchen-diner (household set) and Odette and
  Dorrie's bedroom (`wallpaper-sprig`, `floor-rush`, as before). No living room. Household built-ins
  dropped (P3). Gates keep their ids (`parents`, `child`); `interior-plans.ts` has the new plan.
- **Marks:** all names kept. `bed-parents` split into `bed-odette` (31,5) and `bed-dorrie` (33,5),
  south of the bed, the names `villagers.json` uses. `door-kitchen-1/2` sit on the stockroom to diner
  opening. The `stage` layer (heart events) is carried: shop marks and the four paths shifted by the
  offset, `back` re-placed in Fitch's room (4,19). `orders.json` has no store place; no coordinate in
  `src/content` named a store tile.
- **Tests:** pinned sizes (`hearthwell-interiors`, `general-store`); `interior-brimmer` compares the
  key frame rims for the shop part only (old cells to new by the offset, five edge cells skipped) and
  has the coverings and plank checks in new coordinates; the store left the V0 table in
  `tests/helpers/interior.ts` and its one wide tile list is in new coordinates (the shop's staff
  aisle as before, plus the stockroom gap by the table, its west edge and the diner's edge strips);
  `townfolk` and `furnitureCorners` use the shifted counter tiles.

### P3 furnishing (owner ruling 2026-12-14: signature pieces only)

Approved by the owner (option "signature pieces only"; considered: a shared set (Stardew, not
checked) and everything per house). Each house is furnished on its own plan's fixture blocks: the everyday pieces are
reused, and each house gets its own new signature pieces.

1. **Reuse the approved everyday pieces** (core set, H2 to H5 household pieces, kitchen pieces):
   beds, bedroom chairs, drawers, shelves, pantry runs, dresser, rugs, lamps, toy crates. No two
   rooms get the same set in the same order (H4 rule: never two alike side by side).
2. **Each house's hearth, seating and table are its own** (rule 3), drawn new:

   | House | New pieces |
   | --- | --- |
   | Store | Long diner table (4 by 2) and two benches; the small hearth is the core burrow hearth (its only use) |
   | Smithy | Box bed (panelled, curtain); a brick hearth with a pot crane on the forge wall (4 wide) |
   | Hatter | Iron work stove (3 wide) in the workroom (hat table, hat bench, dye pots reused); Barnaby's sketching desk with an easel |
   | Inn | Inglenook hearth (3 wide) with a high backed settle; a scrubbed kitchen table (5 by 2) |
   | Sawmill | Carved hearth (5 wide, carved mantel); a trestle table (4 by 2) with turned chairs; the stair step and a gallery rail |
   | Gardener | Low staging bench of potted plants under the north window run (two variants); a small cooking hearth (2 wide) |
   | Retired | Round pot bellied stove on a round hearth stone (2 by 2) in the parlour middle, armchairs round it |
   | Young | Window seat with cushions and floor cushions in the shared nook; a cook's range with hanging pans (Thistle) |

3. **Windows stay for the windows step** (outsides first): the gardener's window run is drawn
   there, the staging bench stands under it now.
4. **Hearths and lamps unlit** as before; the lit pictures follow with the windows.

Packages, one agent at a time: **P3a** seed the new pieces (about 16; the shape pass follows,
so no polish); **P3b** shape pass; **P3c** place the shops' households (store, smithy, hatter,
sawmill); **P3d** place the inn and the three burrows; **P3e** independent review and fixes, as
often as the reviewer calls for; **P3f** hand draw round on the new pieces; then the owner's look.

### Built: P3a (2026-12-14)

The 21 household signature pieces are seeded (structure pass, no polish) by
`art-source/interiors/brimmer/seed_signature.py`, in the style of the H2 seeds (oak ramp, set outline, lit
top and left edges; iron is the silver ramp, brick the terracotta ramp). Pieces: `diner-table-l/r`
(64x32 halves cut from one drawn 128x32 table, so the boards and apron join seamlessly) and
`diner-bench-0/1` (64x16, one cushioned, one worn); `box-bed` 32x48, `forge-hearth` 64x48; `work-stove`
48x48, `sketch-desk` 32x32; `inglenook` 48x48, `settle` 16x32, `kitchen-table` 80x32; `carved-hearth`
80x48 (oak leaves and a beaver tail, no Stardew motifs), `trestle-table` 64x32, `turned-chair` 16x32;
`staging-bench-0/1` 32x32, `cook-hearth` 32x48; `round-stove` 32x48; `window-seat` 32x32 (no
window), `floor-cushion` 16x16, `cook-range` 32x48. `SHAPED` is empty; P3b adds names as the shape pass lands.

- **Packing:** `export.py` `SIGNATURE`, appended after `HOUSEHOLD_SEED`. Checked cell by cell
  against `HEAD`: no existing cell changed, names only appended. Four new Brimmer sheet sizes: 64x16
  (benches), 64x32 (diner halves, trestle table), 80x32 (kitchen table) and 80x48 (carved hearth),
  the way 48x32 and 32x64 were added; no piece was split except the diner table. The sheet JSON
  files are now Prettier formatted (one name per line), which is why the older small sheets show
  a formatting diff.
- **Judgement calls:** the diner table is two 64x32 cells, not a new 128x32 sheet; ramp lengths differ, so the
  script clamps a shade to the lightest step a ramp has; the cook range's hanging pans are
  drawn on the rail above the range and leave a clear gap where the wall shows.
- Review image: `art-source/build/review/p3a-seed.png` (`review_p3a.py`).

### Built: P3b1 (2026-12-14)

Shape pass on 8 of the 21 P3a seeds, redrawn from hand coordinates by
`art-source/interiors/brimmer/hand_signature.py` (boxes, rows and small sprite maps, no scatter, no random
numbers), judged at 8x and in a 2x view, two rounds. Sizes kept. The 8 PNGs are the source now: `SHAPED` in
`seed_signature.py` holds them, even with `--force`. Sheets re-exported; only those 8 cells changed (checked
cell by cell against `HEAD`). Review: `art-source/build/review/p3b1-before-after.png` (`review_p3b1.py`).

- **Iron** is now blackened: `silver` 0 body, `void` shade, `silver` 1 and 2 only on lit edges.
- **work-stove:** a cast iron box stove on legs with a stove pipe and collar, a fire door with an unlit
  glow slot, a damper dial, two flat irons on the top plate, on a stone pad.
- **cook-range:** a black iron range set in a brick surround, hob lids, an oven door with a brass knob, an
  ash drawer; the pan and ladle rail is bracketed to the brick.
- **round-stove:** a pot bellied stove on three feet with a door, a neck and a pipe; the round hearth stone is
  kept from P3a.
- **forge-hearth:** the tiled roof is gone: a sooty brick chimney breast rises straight up to a mantel
  shelf (crock, candlestick); dark iron pot crane and kettle.
- **inglenook:** a deeper opening (soot back, shaded side reveals, an oak seat at each side), an iron bread
  oven door in the right jamb, a dark iron pot on a chain.
- **carved-hearth:** the frieze is a sunk panel with a carved leaf trail either side and a scaled beaver tail
  in the middle, done as lit and shaded shapes.
- **cook-hearth, box-bed:** joins, outline and depth; the cook hearth has a stone stack, a mantel ledge and a
  roast on a spit inside the opening; the box bed has finials, a raised back panel, a quilt with a turned
  sheet, a gathered curtain with rings and two raised drawer panels.
- **Judgement call:** the hearth logs keep the P3a log shape (cold, a few dull embers) in all five hearths.

### Built: P3b2 (2026-12-14)

Shape pass on the other 13 P3a seeds, added to `hand_signature.py` (hand placed boxes, rows and small
sprite maps, no scatter, no random numbers), judged at 8x and in a 2x view, one fix round. Sizes kept. All 21
signature PNGs are now the source: `SHAPED` in `seed_signature.py` holds all of them. Sheets re-exported; only
those 13 cells changed (checked cell by cell against `HEAD`). Review:
`art-source/build/review/p3b2-before-after.png` (`review_p3b2.py`), with the two diner halves and their
benches composed as one set.

- **Tables** (diner halves, kitchen, trestle) now show the top surface as the main mass: lengthwise planks
  with seams, butt joins and grain, a lit near edge, a dark apron and short legs. The diner is drawn as one
  128x32 picture and split, so the halves join with no seam. Tops carry bowls, a jug and loaves; the kitchen
  table a cutting board and knife; the trestle table a plane, shavings and a mug on splayed trestle ends.
- **Benches** show the seat from above with a lit near edge; bench 0 a plump piped cushion, bench 1 worn
  hollows, a knot and a split. **Settle:** a panelled high back, arms and a seat. **Turned chair:** ball
  finials, spindle back, seat seen from above, turned front legs.
- **Window seat:** a built-in cushioned seat (buttoned cushion, a pillow, a throw with a cream fringe line)
  over three panelled drawers. **Sketch desk:** a slanted top with a sheet and a pencil on the ledge, a drawer,
  the easel with a small painted canvas. **Staging benches:** four different pots and plants each, a seed
  tray and a sack below. **Floor cushion:** a round drum with a dimple, button and tassel.
- **Judgement call:** the throw and the cushion colours stay within the set ramps (azure, cloth, cream).

### Built: P3c (2026-12-14)

The family rooms of the four shop houses are furnished (`maps.<id>.builtins` in
`src/content/interior-rooms.json`, 148 built-ins added; trade built-ins, markers, exits, gates and fixture cells
unmoved). Every fixture cell in the family rooms is covered (checked by script: no grey block is left in the
four maps). Review image: `art-source/build/review/p3c-shops.png` (`brimmer/review_p3c.py`: the family part of
each map as composed in game at 2x, a human and a Brimmer on the ground shadow in the store diner).

- **Store:** Odette and Dorrie's bedroom: `quilt-bed-0`, `drawers` and `bookcase-0` on the shelf block, a
  `guest-cabinet` on the 2 by 2 block, rug and lamp. Fitch's room: `quilt-bed-1`, `favour-shelf-0`, `dresser`,
  rug and lamp. Stockroom: two pantry shelf runs (never two alike side by side), a packing table of the
  counter pieces, `crates` and `drawers`, two lamps. Diner: `diner-table-l/r` on the 8 by 2 block,
  `diner-bench-0/1` mixed on the rows above and below (0,1 over 1,0), core `burrow-hearth-0` with a plant (its only
  use), a hearth rug, an armchair and a bookcase on the east strips, a kitchen run with pantry shelf, sink,
  range and larder.
- **Smithy:** `box-bed` in the alcove with `drawers` on the row block; `forge-hearth` on the 4 wide block,
  armchairs on the two seat cells at its ends (listed after the hearth, so they stand in front of its jambs), a rug
  in front; the table block is a plank table of counter pieces with a chair at each end; kitchen run, a pantry
  run of four different shelves and a `dresser`.
- **Hatter:** workroom: `work-stove` on the hearth block, `hat-bench` on the seat cells, `hat-table`, `dye-pots`
  and a pantry shelf on the workbench block, `hat-display-0/1` on the display block, a shelf run on the north wall.
  Hall: no fixtures. Cordelia: `quilt-bed-1`, `favour-shelf-0`, `drawers`, braided rug. Kitchen: run of larder,
  counters, sink, range and two pantry shelves; the 3 by 2 table block is the kitchen `island` pieces. Barnaby:
  `sketch-desk` with a chair as its stool, two bookcases, `quilt-bed-1`, `dresser` on the 2 by 2 block.
- **Sawmill:** hall: `carved-hearth` on the 5 wide block, four armchairs (three variants, none alike side by
  side) on the seat cells in front, one braided rug under them, `trestle-table` with a `turned-chair` at each end,
  a six cell pantry shelf run, kitchen run, `dresser` on the 2 by 2 block. Tilda and Rufus: `quilt-bed-1`,
  `favour-shelf-0`, `dresser`. Wren: `quilt-bed-1`, two bookcases, `toy-crate`. Gallery: `sun-display` and
  `favour-shelf-0` on the two display blocks; the step is drawn by the step entry, so no extra piece.
- **Rule 3:** hearth, seating and rug differ per house: store core burrow hearth, plain bench seating and
  `burrow-rug-0`; smithy brick forge hearth, two armchairs and a chair pair, `burrow-rug-0`; hatter iron stove
  and one bench, `burrow-rug-0` in the workroom; sawmill carved hearth, four armchairs, `braided-rug-0`.
- **Judgement calls:** no 3 by 2 table piece exists, so the stockroom and smithy tables are counter pieces and the
  hatter kitchen table is the island; a table or hearth block with a tall picture on a bottom wall row (smithy,
  hatter workroom) rises over the floor rows above it, as the other houses do. The smithy armchairs overlap the
  forge hearth jambs by one row. Lamps are wall lamps lifted 10 px on the wall row above each room.

### Built: P3d (2026-12-14)

The family rooms of the inn and the three burrows are furnished (`maps.<id>.builtins` in
`src/content/interior-rooms.json`; markers, exits, gates and fixture cells unmoved; the inn's tap room, guest wing
and courier's room keep their built-ins). Every fixture cell in these rooms is covered (checked by script from the
plan drafts and the map cells: no grey block is left). Review image:
`art-source/build/review/p3d-inn-burrows.png` (`brimmer/review_p3d.py`: the family part of each map as composed in
game at 2x, a human and a Brimmer on the ground shadow in the retired parlour).

- **Inn:** pantry shelf run of seven (1,0,2,1,2,0,1) and `crates`; kitchen hub: run of larder, counter, sink,
  counter and range, `inglenook` on the 3 wide hearth block, `settle` on the seat cells either side of the rug, the
  5 by 2 `kitchen-table` with a counter run behind its third row and two core chairs a side. Pim's nook: `quilt-bed-1`,
  `bookcase-1`, lamp. Hattie and Podge: `quilt-bed-0`, `dresser` with a `bookcase-0`, `drawers`, lamp.
- **Gardener:** bedroom `quilt-bed-1`, `favour-shelf-0`, `drawers`. Kitchen: run of four, `cook-hearth` on the 2 wide
  block, `round-table-0` with two chairs. Garden room: `staging-bench-0/1` alternating along the north run (six),
  two potting benches, a `sun-display`, a `sun-shelf` with a planter on the east column, one `garden-shed`.
- **Retired:** kitchen run and three pantry shelves, island pieces on the table block; pantry shelf run and column,
  `dresser`; parlour `round-stove` with `armchair-0/1/2` on the ring of seat cells, `favour-shelf-0` and two
  bookcases; Hester and Walter `quilt-bed-0`, `favour-shelf-0`, `drawers`; Toby `quilt-bed-1`, `round-burrow-table-0`,
  `toy-crate`; sunroom `sun-display`, a sun shelf at each end of the south wall with a planter, two chairs.
- **Young:** kitchen run with `cook-range` (2 wide), counter pieces on the table block, pantry shelves on the west
  column; Linnet `quilt-bed-1`, `round-burrow-table-0`, `dresser`; nook `window-seat`, four `floor-cushion`, a
  `favour-shelf-0` and `bookcase-1` run, no living room set; Thistle `quilt-bed-1`, `favour-shelf-0`, `drawers`.
- **Rugs** (the rug cells of each map are the truth): inn kitchen `burrow-rug-0`, Pim `burrow-rug-1` (fits 2 by 3),
  parents `braided-rug-0`; gardener `burrow-rug-0`, `braided-rug-0`, `burrow-rug-1`; retired parlour `burrow-rug-1`,
  Hester `braided-rug-0`, Toby and sunroom `burrow-rug-0` (the one repeat: three rug pieces, four rooms); young
  `braided-rug-0`, `burrow-rug-1`, `burrow-rug-0`. No rug repeats within the inn, gardener or young burrow.
- **Rule 3:** inn inglenook and settles; gardener cook hearth and round table; retired round stove and armchair ring;
  young cook range, window seat and floor cushions.
- **Judgement calls:** the kitchen table block is 5 by 3, so counters stand behind the table as a worktop edge; the
  inn's 2 wide passage north of the kitchen got no plant or lamp; 1 by 3 columns are two overlapping 16 by 32 pieces;
  2 by 1 desk blocks take a round table or drawers; lamps stand on wall rows above free floor cells.

### Built: P3e (2026-12-14)

- **P3e independent review (2026-12-14):** all eight Brimmer houses judged fresh at 2x in game (`review_p3c.py` and
  `review_p3d.py` rerun) as a player would see them. Review: `art-source/build/review/p3e-review.png`
  (`brimmer/review_p3e.py`: each family part before, at the P3d commit with its sheets and built-ins, and after, 2x in
  game, a human and a Brimmer on the ground shadow in the retired parlour; it also prints any uncovered fixture cell,
  none in any map).
  - **Findings, ranked:** (1) one blue rug stood in up to four rooms of a house (store three, inn two, sawmill two,
    hatter two, retired two): the strongest sameness between rooms; (2) the iron of the stoves, range, forge crane and
    inglenook pot was navy, cold against warm plaster and brick; (3) the smithy armchairs stood over the forge hearth
    jambs by one row and the rug sat away from them; (4) the sawmill carved hearth tail read as a round woven pie;
    (5) the trestle shavings were four loose specks; (6) the inglenook oven door lost its right frame at the cell edge;
    (7) the smithy and stockroom tables read as chests (counter pieces), the hatter kitchen island as a market stall.
  - **Fixed:** (1) a fourth rug picture, `burrow-rug-2`, a green recolour of `burrow-rug-0` (azure border to the needle
    ramp, no new shape), packed in the 48x32 sheet; spread so no room pair of one house shows two alike where a third
    picture helps (store bedroom and Fitch green, diner blue; hatter workroom green, Barnaby blue because his floor is
    green; sawmill Wren; inn courier; retired sunroom; smithy, gardener and young keep the blue), the young burrow's
    Thistle room stays blue on her green floor; (2) iron is now a warm dark grey (stone 1 to 3 in place of silver 0 to
    2) on the work stove, cook range, round stove, forge hearth, inglenook and cook hearth; (3) smithy: the armchairs
    stand flanking a shifted rug (x 15 and 19, rug x 16) in front of the breast, no overlap; (4) the tail is a flat
    scaled paddle in a squared outline; (5) the shavings are one curled pile; (6) the oven door has its frame. The
    changed cells were re-exported (only the cells above and the new rug differ). Markers, exits, gates and fixture
    cells unmoved; no grey block.
  - **Left, and why:** three rug pictures plus one recolour still repeat in the store (three rooms) and the inn
    (guest rooms, kitchen); a fifth picture (a wine recolour, or a new rug shape) is a P3f job. The hearth firebox
    soot (stone 0) is still navy in the forge hearth, inglenook, cook hearth and carved hearth: it is masonry and
    reads as cold soot, not iron, so left for the hand round. There is still no 3 by 2 table piece: the smithy and
    stockroom tables (counter pieces) read as low chests with chairs at the ends and the hatter island as a stall;
    that needs a new piece, a follow-up for P3f or later. The smithy bedroom and the sawmill hall middle stay
    sparse (a map change). The sawmill armchairs fan over the top of the braided rug rather than sitting on its
    centre; kept, it reads as a hearth group.
  - **Second round:** the first look at the smithy found the armchairs floating either side of an uncovered rug and
    one half hidden by the other; a second placement pass fixed it; the hatter and young rug colours were changed
    after the second look (green on green).
- **P3e2 second review (2026-12-14):** a fresh look (Opus) at all eight houses at 2x in game, after the first P3e
  round; `brimmer/review_p3e.py` rerun (no uncovered fixture cell in any map). Placement only, no new pictures;
  markers, exits, gates and fixture cells unmoved. The chair pictures have three views (front, a side facing west,
  a back facing north) and no mirror, so a seat east of a group can face it and a seat west of it cannot.
  - **Findings, ranked:** (1) sawmill hall: four armchairs shoulder to shoulder facing south, backs to the carved
    hearth, a row off it over the rug's top edge; (2) inn kitchen: the rug and both settles floated mid-floor away
    from the inglenook, and a counter run behind the kitchen table read as a low wall; (3) smithy: the east
    armchair showed its back to the forge hearth (it faced north, the hearth is south); (4) retired sunroom: a side
    chair and a back chair side by side facing nowhere; (5) young nook: the rug sat apart from the window seat and
    cushions; (6) gardener garden room: a rug floating mid-room; (7) inn: the braided rug in kitchen and bedroom in
    one view.
  - **Fixed:** (1) the braided rug meets the hearth; a back-view armchair and a small chair face the fire from the
    rug, a side armchair faces in from the east, a plant at the west jamb; (2) the braided rug lies before the
    inglenook, the settle at its west side, a side armchair at the east wall facing in (the signature asks for one
    settle); the counter run became a bench on the table's north side, a toy crate (Pim) and a plant take the
    corners, the end chairs face the table; (3) a side armchair facing the rug; (4) an armchair with a chair turned
    to it; (5) the rug under the window seat beside the cushions; (6) a green work mat before the potting benches;
    (7) the bedroom takes the round rug.
  - **Left, and why:** the west seat of every hearth group faces south or north, as there is no east-facing chair;
    an east-facing armchair and chair (or a mirror flag on built-ins) is a P3f item. The settle reads as a single
    high-backed chair; a two-wide settle picture is a P3f item. The bench at the inn table is the store's plain
    diner bench (four wide, so a toy crate fills the fifth cell); a five-wide bench would be cleaner. Hatter kitchen
    island (a stall) and the counter-piece tables in the smithy, stockroom and young kitchen still want a 3 by 2
    table (first round). The hatter workroom rug lies in the aisle between the bench and the hat table; kept, it is
    the work floor.

### P3f new pieces and hand draw round (owner rulings 2026-12-15)

1. **East-facing seats are flipped pictures**, the rule note 130 set for player furniture (turn 3 is turn 1
   flipped): a built-in gets an optional `flipX`, so the side view armchair and chair can face east. No new
   seat pictures. (Coordinator's call, following the approved player furniture rule.)
2. **3 by 2 tables, one per house** (owner; considered: one shared table, and Stardew's shared catalogue,
   from memory, not checked): the smithy, the hatter kitchen and the young burrow kitchen each get their own
   48x32 table in their house's own style (rule 3). The store stockroom packing table reuses the smithy table.
3. **Fifth rug: a new shape** (owner; considered: a wine recolour, and Stardew's many distinct rugs, from
   memory, not checked): a striped rag runner in wine and cream that fits the existing rug cells. It breaks
   the store and inn repeats by shape as well as colour.
4. **A 2 wide settle** (32x32, a high backed bench for two) replaces the single settle at the inn inglenook,
   and **a 5 wide bench** (80x16) replaces the diner bench and toy crate at the inn kitchen table.
5. **Hearth firebox soot** is warm near-black (stone 0 out, the iron's warm dark grey or darker in), on the
   forge hearth, inglenook, cook hearth and carved hearth. Colour only, no shape pass.
6. **Sparse rooms** (smithy bedroom, sawmill hall middle, retired parlour) wait for a map change; not P3f.

Packages, one agent at a time: **P3f1** the `flipX` built-in flag and the soot recolour; **P3f2** seed the
six new pieces (settle, bench, three tables, runner); **P3f3** their shape pass; **P3f4** placement in all
eight houses (east seats, new pieces) with an independent look; **P3f5** the hand draw round on the 21
signature pieces and the six new ones (shape check, independent reviewer, fixes, hand placed marks); then
the owner's look.

### Built: P3f1 (2026-12-15)

- **`flipX` for built-ins:** a fifth tuple element, `1` for mirrored (`["armchair-1", 5, 7, 0, 1]`), typed
  `[string, number, number, number?, number?]` in `src/core/interior-rooms.ts`. A tuple suits the loader best: every
  existing four element entry stays valid, the picture name stays a plain sheet key (the tests look names up in the
  sheet), and nothing needs parsing. The mirror is drawn in `src/scenes/art-interiors.ts` inside the picture's own
  footprint (translate by the picture width, scale -1), so the tile x stays the left edge; collision, sort order and
  fixture cover read only the picture's size and are unchanged. No existing built-in is flipped; placement is P3f4.
- **Soot:** the firebox fill (stone 0) of the forge hearth, inglenook, cook hearth and carved hearth is now timber 0
  (warm near-black, 35 10 9 in the home palette), colour only. Judgement call: the iron's stone 1 was tried first and
  merged with the pot and crane (iron is stone 1 to 3), so the soot went darker than the iron; void 0 would have
  erased the brick mortar lines, timber 0 keeps them faintly. Specks of stone 0 in the forge chimney brick, outside the
  firebox, stay. Sheets re-exported: only those four cells differ. Review: `art-source/build/review/p3f1-soot.png`.

### Built: P3f2 (2026-12-15)

Six new Brimmer pieces seeded (structure pass only; the shape pass is P3f3), in
`art-source/interiors/brimmer/seed_signature.py` (the six are in `PIECES`, not in `SHAPED`):

- `settle-2` 32x32: high panelled oak back, arms at both ends, a wine seat cushion seen from above.
- `kitchen-bench-5` 80x16: a plain scrubbed bench, three legs, lit near edge.
- `smithy-table` 48x32: the darkest oak, thick top, riveted iron straps, a deep apron, thick legs, tongs and a mug.
- `hatter-table` 48x32: the lightest oak, a wine runner with cream fringe, a teapot, a ribbon and pins.
- `young-table` 48x32: plain pale pine (the `thatch` ramp), scuffs, a bowl, a cup, a child's drawing, crumbs.
- `rag-runner` 48x32: a rounded rectangle of wine, cream and one muted sage band in woven stripes, fringed
  short ends (the other rugs are ovals).

Packing: `export.py` `SIGNATURE` gains `settle-2` in 32x32, four pieces in 48x32 and a new 80x16 sheet
(`interior-brimmer-80x16`, added to the sheet list in `tests/interior-brimmer.test.ts`). Names are appended at
each sheet's end; a cell by cell compare against `HEAD` found no changed old cell. The exporter reformats
untouched JSON manifests, so those were reverted. Judgement calls: wine is the `cloth` ramp (the palette has no
`wine` ramp); `seed_signature.py` now seeds only missing PNGs without `--force`; the review image
(`review_p3f2.py`) uses the shaped `turned-chair` as the 16x32 chair. Nothing is placed in a map (P3f4).

### Built: P3f3 (2026-12-15)

Shape pass on the six P3f2 seeds, added to `art-source/interiors/brimmer/hand_signature.py` (hand placed boxes,
rows and small sprite maps, no scatter, no random numbers), judged at 8x and in a 2x view, one round. Sizes kept.
The six PNGs are the source now: `SHAPED` in `seed_signature.py` holds them. Sheets re-exported; only those six
cells changed (checked cell by cell against `HEAD`), reformatted JSON manifests reverted. Review:
`art-source/build/review/p3f3-before-after.png` (`review_p3f3.py`), before and after, each table beside the
turned chair and a human. Nothing is placed in a map (P3f4).

- **Tables:** the top is the main mass now (24 of 32 rows: lengthwise planks with seams, butt joins and grain, a
  lit near edge, a short dark apron, six rows of leg), as the P3b2 tables. One shared top helper takes a ramp, so
  the three differ by wood: **smithy** the darkest oak with two riveted iron straps (stone 1 to 3) running over
  the top and down the face, iron capped feet, a scorch mark, tongs and a mug; **hatter** the lightest oak with
  the wine runner (cloth ramp, cream border dashes, woven dashes, cream fringe), a teapot, a ribbon reel with
  its ribbon and a pin cushion with pins; **young** pale pine (`thatch` ramp) with scuffs, a cup ring, a bowl and
  spoon, a cup, a child's drawing (sun, house, grass) and crumbs.
- **settle-2:** a high panelled back (two panels, a centre stile, a top rail with a small capping), arms at both
  ends, two plump wine cushions on a plank seat with a lit front edge, a front panel with two sunk panels and
  feet; it shares the panel, arm and foot drawing of `settle` so they read as one family.
- **kitchen-bench-5:** a seat three planks deep with seams and butt joins, a worn spot in the middle, a lit near
  edge and three short legs.
- **rag-runner:** the rounded body and fringed ends kept; the teal band is a soft sage, each stripe has short
  vertical rag dashes (dark and light) on a fixed rhythm, and a dark wine binding runs inside the outline.
- **Judgement calls:** the iron is warm dark grey, not navy; the smithy hammer head idea was dropped (tongs and
  mug only) to keep the top readable; the teapot is cream on the wine runner, which is low contrast at 1x but
  reads as a pot in the 2x view.

### Built: P3f4 (2026-12-15)

Placement of the P3f pieces and the flipped seats in the eight Brimmer houses, `maps.<id>.builtins` in
`src/content/interior-rooms.json` only. Markers, exits, gates and fixture cells unmoved; no uncovered fixture cell in
any map. Review: `art-source/build/review/p3f4-review.png` (`brimmer/review_p3f4.py`, before at `6be88ab9`, after the
working tree, 2x in game, a human and a Brimmer in the retired parlour); `review_v2.py` now draws the flip flag.

- **Placed, per house:**
  - **Store:** the stockroom packing table is `smithy-table` with a flipped side chair at its west end and a side
    chair at its east end; Fitch's rug is the `rag-runner` (store rugs now runner, green, blue).
  - **Smithy:** `smithy-table` in the kitchen with a flipped side chair west and a side chair east; the west hearth
    armchair is the flipped side view, so both armchairs face across the rug.
  - **Hatter:** `hatter-table` in the kitchen in place of the island, a side chair at each end, the west one flipped.
  - **Inn:** `settle-2` west of the inglenook rug; `kitchen-bench-5` on the kitchen table's north side, a plant at
    each end of the bench; the west table chair flipped; the toy crate moved to Pim's room beside his rug (rug one
    cell west); the Hattie and Podge bedroom has the `rag-runner` (it repeated the guest rooms' blue).
  - **Sawmill:** the hearth group is a flipped armchair west of the braided rug, the small back chair on the rug
    facing the fire and the side armchair east (the second back armchair is gone, three seats for three people);
    the plant stands at the west jamb against the wall; the trestle end chairs are side chairs, the west one flipped.
  - **Gardener:** the west kitchen chair is the flipped side view, facing the round table.
  - **Retired:** the west armchair of the round stove ring is flipped, so west and east face the stove; the sunroom
    armchair is flipped and faces the turned chair (a pair talking over the rug).
  - **Young:** `young-table` in the kitchen, a side chair at each end, the west one flipped.
- **Findings, ranked (first look):** (1) the sawmill trestle chairs, moved to the table's north side as front views,
  left four chair fixture cells uncovered; (2) removing the inn toy crate left one fixture cell (32, 21) uncovered;
  (3) the sunroom armchair moved one cell west left its fixture cell uncovered.
- **Fixed:** (1) side chairs back at the trestle ends; (2) a second plant at the bench's east end, matching the west
  one; (3) the sunroom armchair back on its cell, flipped. Second look: every flipped seat faces its group, the new
  tables read as tables, no overlap or floating piece, and no two rooms of one house seen together share a rug.
- **Left, and why:** the sunroom pair sits knee to knee (two fixture cells side by side; there is no side table
  piece to put between them). The sawmill's own `turned-chair` is no longer placed (it has no side view). The
  retired ring's south armchair still sits beside the rug, not on it (its fixture cell). The settle faces south
  beside the inglenook rug, as there is no side view settle. The sparse rooms wait for a map change (ruling 6).

### Built: P3f5a (2026-12-15)

An independent review of the 27 Brimmer signature pieces, then fixes in `hand_signature.py`, two rounds, each piece
regenerated on its own (`hand_signature.py NAME`; `SHAPED` is untouched). Judged at 8x, 2x and 1x, against the H2 to
H5 household pieces (`dresser`, `bookcase-0`, `pantry-shelf-0`) and in game at 2x (smithy, sawmill, retired burrow).
Review: `art-source/build/review/p3f5a-pieces.png` (every piece at 4x with a human and a Brimmer on the ground
shadow) and `p3f5a-before-after.png` (`brimmer/review_p3f5a.py`, `--before`, against `f1362599`). Sheets
re-exported: only the six fixed cells changed (checked cell by cell against `HEAD`), reformatted manifests reverted.

- **Found first:** `hand_signature.py` no longer drew the source PNGs. P3e recoloured the iron by hand (silver 0 to 2
  became stone 1 to 3) and P3f1 the firebox soot (stone 0 became timber 0), so regenerating any hearth or stove
  turned the iron navy. A `recolour` step in `main` now folds both into the output (`IRONED`, `SOOTED`; one carved
  hearth log end P3f1 left in stone 0 is kept); with it the old code rebuilds every iron and soot PNG except the few
  P3e hand pixels (inglenook 13, cook hearth 3, the carved hearth tail), and those pieces were not regenerated.
- **Findings, ranked:**
  1. **carved-hearth:** the sawmill's signature frieze read as scattered cream blobs at 1x and the beaver tail as a
     brick patch. Fixed: a running vine either side (a wave of stem with a leaf above at each crest and below at
     each trough, carved: lit top left, shadow under) and the tail as a paddle boss on a stalk, a step lighter than
     the panel, with its scale marks.
  2. **box-bed:** the grey wool quilt with rows of dots read as gravel and the dark back panel as a hole. Fixed: a
     sage quilt with a lit fold under the turned sheet and three soft hand folds; the back panel a step lighter with
     a raised panel lit top and left.
  3. **round-stove:** the P3a hearth stone was the brightest value in the piece, had no outline and a ragged top edge,
     so it read as a white puddle. Fixed: a drawn slab, outlined, mid stone with a lit back rim and a shaded front
     face.
  4. **window-seat:** the pillow's blue dot read as an eye (a sheep on the seat). Fixed: the dot is gone, the pillow
     has tufted corners and a seam shade.
  5. **forge-hearth:** the chimney soot specks (stone 0 and 1 on brick) read as grey and black holes; the candlestick
     floated three rows above the mantel. Fixed: eight soot dabs in dark brick on the lit course rows, the
     candlestick on the mantel with a foot.
  6. **diner-bench-1:** the worn hollows in `siding` 2 read as dirt. Fixed: one step down from the plank (`siding` 3).
- **Left, and why:** the hatter table teapot is cream on the wine runner, low contrast at 1x (P3f3 call, reads at 2x);
  the store diner and the inn kitchen table carry the same bowls, jug and loaf (different houses, never seen
  together); the sketch desk's slanted top reads more as a framed picture than a desk top at 1x (the easel beside it
  carries the read); the work stove's two flat irons read as domed lids at 1x (small, the stove reads); the inglenook's
  plain stone band over the lintel is a large flat area (the texture round fills it). Scale against people holds for
  all 27; each house's pieces keep their own wood and material (dark oak and iron smithy, light oak hatter, pine
  young burrow, stone and carving sawmill).
- **Texture marks for P3f5b and c** (marks made by a loop, a formula or one repeated sprite, not placed one by one):
  - **forge-hearth:** brick courses from `bricks` (4 row courses, joints every 8, staggered by 4); firebox back joints
    on a fixed 8 step; the soot dabs sit on the lit course rows.
  - **inglenook:** `stones` joints in the band and both jambs (hand x lists but a 4 row course rhythm); firebox back
    joints on an 8 step.
  - **carved-hearth:** `stones` jambs on a 4 row rhythm with the joint x pattern repeated every second course; firebox
    back joints on a 10 step; the vine is one sprite repeated four times; the tail scale dots on a 4 pixel grid.
  - **cook-hearth:** `stones` stack, mantel band and jambs on 4 and 5 row courses; firebox back joints.
  - **cook-range:** `bricks` surround (the full loop); three identical pan hooks.
  - **work-stove, round-stove:** rivets placed symmetrically (mirror pairs); the work stove's two flat irons are one
    sprite twice; the round stove's belly shade and slab are formula ellipses.
  - **box-bed:** curtain folds by a repeating 3, 4, 2 column cycle; the two drawer panels identical.
  - **diner-table-l/r, kitchen-table, trestle-table, smithy, hatter and young tables:** `tabletop`/`ttop` plank seams at
    fixed spacing; grain dash tone set by `(x + y) % 2`; butt joins from hand lists. Smithy straps: rivets every 5
    rows. Hatter runner: border dashes every 2 and woven dashes every 5, fringe every 2 rows.
  - **diner-bench-0/1, kitchen-bench-5:** grain dash tone by row parity; bench 0 cushion seam and buttons centred;
    bench 5 legs evenly spaced.
  - **settle, settle-2:** paired identical raised panels (settle-2 mirrored); feet and arms mirrored.
  - **turned-chair:** five spindles on a 1 pixel alternation; mirrored finials and legs.
  - **window-seat:** buttons every 6 pixels; the throw a regular azure checker with cream fringe every 2; three
    identical drawer panels.
  - **sketch-desk:** easel leg lit and dark alternating by row parity.
  - **staging-bench-0/1:** pots and plants placed by hand (no loop marks); the bench legs mirrored.
  - **floor-cushion:** placed by hand (no loop marks).
  - **rag-runner:** stripes every 4 pixels cycling six colours, rag dashes from `(y + 3c + 2band) % 7`, fringe every
    2 rows.
- **Judgement calls:** the recolour step went into `hand_signature.py` rather than editing the regenerated PNGs by
  hand, so the code is the honest record of the source again; the stone slab under the round stove is a step lighter
  than the iron (stone 3 top, stone 2 face) so the stove and slab separate at 1x; the box bed quilt is sage (the
  curtain is the cloth red; azure is the young burrow's throw).

### Built: P3f5b (2026-12-15)

The hand draw round on 13 of the 27 signature pieces (the other 14 are P3f5c). `hand_signature.py --hand [NAME ...]`
redraws a piece from its P3f5a picture as committed (`HAND_BASE`, read with `git show`, so the P3e hand pixels of the
inglenook and the cook hearth carry over without being copied by hand and the `recolour` step is not needed). The mark
lists are inline (`HAND`), with hand_household's ops (`fill`, `row`, `p`) and new ones: `brk` (one course of bricks or
stones, each brick its own width and tone, only pixels of its own ramp touched), `ro`, `col`, `colr`, `swap`, `hl`,
`vl` and `alt`. Sizes, outlines, silhouettes, the top left light, foot shades and the P3f5a fixes are unchanged. Judged
at 8x crop by crop and at 2x, two rounds (the carved hearth vines took the second). Review:
`art-source/build/review/p3f5b-hand.png` (`brimmer/review_p3f5b.py`, each piece before and after at 4x with a human and
a Brimmer). Sheets re-exported: only the 13 cells changed (checked cell by cell against `HEAD`), reformatted manifests
reverted. The smithy, sawmill and inn in game at 2x print no uncovered fixture cells and the hearths read as before.

- **forge-hearth:** three chimney courses (4, 5 and 5 rows) of bricks 3 to 9 wide, some lighter, some duller; eleven soot
  dabs of 1 to 3 pixels at their own places; each jamb six courses of its own heights and widths; the firebox back has
  hand placed dry stone joints in a lighter soot tone, none on a fixed step.
- **work-stove:** the five mirrored rivets are seven placed by hand; the right iron is a lid of its own with a knob (the
  copied sprite is gone) and the gap in the left lid is filled.
- **inglenook:** band courses of 3, 5 and 4 rows, jamb courses of 2 to 5 rows, block widths 2 to 12; the back joints are
  hand placed lines with gaps; the 13 P3e pixels (niche, gold spark, hearth) are kept because they sit outside the courses.
- **carved-hearth:** two different vines (left one wave of stem with leaves above and below, right one a rising and
  falling stem with its own leaves and a bud), the paddle tail scales scattered by hand, both jambs 6 and 7 courses of
  uneven heights and block widths, back joints by hand.
- **cook-hearth:** stack, mantel band and the two narrow jambs each course its own height and width (its 3 P3e pixels
  kept); back joints by hand.
- **round-stove:** six rivets scattered (none mirrored), the shaded flank broken up with hand pixels, the stone slab
  with chips and cracks and a lit edge here and there in place of the clean ellipse.
- **cook-range:** brick surround in courses of 4 or 5 rows with bricks of mixed width and tone; the two jamb columns each
  their own course rhythm; the three pan hooks no longer match.
- **box-bed:** each of the nine curtain columns has its own run of lit, body and shade folds drifting down (the 3, 4, 2
  cycle is gone); the two drawer panels differ in handle place, nicks and crack.
- **window-seat:** the three tufts at their own heights, the throw woven by hand (no checker), a fringe of uneven
  tassels, three drawer fronts with the handle in a different place and their own panel tones.
- **sketch-desk:** the easel leg lit and dark along its own run (the row parity alternation is gone).
- **staging-bench-0 and 1:** hand placed grain dashes on the top and the lower shelf, a knot on each left leg and a nick
  on the right (the mirrored legs differ).
- **floor-cushion:** three hand placed creases from the tuft (it had no loop marks).
- **Judgement calls:** a lighter brick (`l`) raises the body tone on brick only; on stone the top tone is the highlight
  of the lit row, so stone blocks differ by width and by dull (`d`) blocks instead. The firebox back joints are
  deliberately faint so the fire and the kettle stay the focus. The first carved hearth vine read as a faint line at 1x,
  so the leaves were made larger and lighter.
- **Left:** the stoves' chimney pipes and the forge's mantel crock and candlestick are the P3f5a pictures untouched
  (drawn by hand already); the staging bench plants and pots were not redrawn.

### Built: P3f5c1 (2026-12-15)

The hand draw round on 7 more signature pieces, the tables (the 7 seats and the runner are P3f5c2), the same method
as P3f5b from the same base (`HAND_BASE`). One new op, `wd X Y TOKS` (a row of marks over wood pixels of the token's own
ramp only, never an outline or a prop of another ramp). Each table's formula marks (plank seams at a fixed spacing,
grain tone by `(x + y) % 2`, butt joins from a list) are cleared to the plank body tone and placed again by hand: seams
broken and darkened in places, grain dashes each their own place, length and tone, knots, butt joins, legs and aprons
with their own nicks. Sizes, outlines, silhouettes, the top left light, the props (bowls, jug, loaf, teapot) and each
house's own wood are unchanged. Judged at 8x and 2x. A rerun thinned the grain by more than half after the first look read as speckled dirt: only
longer dashes (4 px and up), some planks bare, no dark dots in mid plank, dark tones kept for seams, joins, knots and nicks. Review:
`art-source/build/review/p3f5c1-hand.png` (`brimmer/review_p3f5c1.py`, before and after at 4x with a human and a Brimmer,
the diner pair shown joined). Sheets re-exported: only the 7 cells changed (checked cell by cell against `HEAD`),
reformatted manifests reverted.

- **diner-table-l and r:** one list in whole table coordinates (`diner_hand` splits it to the halves); nothing crosses
  the shared edge (x 62 to 65), so the joined pair shows no seam; joins at their own places per plank, about 60 grain
  dashes, three knots, seams with gaps and dark spots, no two of the four legs alike.
- **kitchen-table:** the same, around its board and iron; own joins and grain, two knots, own leg and apron nicks.
- **trestle-table:** grain and joins placed round the plane and shavings, seam breaks, a knot, nicks on the four splayed
  legs (none alike) and grain on the brace.
- **smithy-table:** dark oak grain in H1 dashes on H2, the scorch mark redrawn irregular, the strap rivets placed by hand
  (left 4, right 4, at their own rows, no 5 row rhythm) with chips in the iron, own joins and leg nicks.
- **hatter-table:** light oak grain and joins above and below the runner, the border dashes and woven dashes placed
  at uneven lengths and gaps, the fringe repainted as tassels at their own rows and lengths (left 4, right 5).
- **young-table:** pine grain, knots, the scuffs, cup ring and gouge redrawn at new places, seams with gaps, own leg nicks.
- **Judgement calls:** grain is sparse (see above), so
  seams and joins carry the plank read; marks on the lit top row of a plank are avoided so the lit edge stays whole.
- **Left:** the props (bowls, jug, loaf, teapot, tongs, plane) are the P3f5a pictures untouched; the crumbs and the child's
  drawing on the young table were not redrawn.

### Built: P3f5c2 (2026-12-15)

The hand draw round on the last 7 signature pieces, the seats and the runner (with P3f5b and P3f5c1 all 27 are done),
the same method from the same base (`HAND_BASE`), marks as inline lists in `HAND`. The P3f5c1 lesson was applied from the
start: few grain lines of 4 to 10 px, mostly mid tone, dark only at joins, knots, hollows and nicks, boards partly bare,
the same restraint on cloth. Judged at 8x and 2x, one fix round (the runner's stripe wobble was too big and merged the
stripes, so a boundary now moves one pixel over three rows, on seven of the nine). Review: `art-source/build/review/p3f5c2-hand.png`
(`brimmer/review_p3f5c2.py`, before and after at 4x with a human and a Brimmer). Sheets re-exported: only the 7 cells
changed (checked cell by cell against `HEAD`), reformatted manifests reverted. East seats are still flipped at placement.

- **diner-bench-0:** the grain dashes are hand placed (5 lines), the cushion seam wanders over two columns and stops
  short, two buttons off centre at different heights, two soft creases and no scattered marks (a second round cleared the dashes); the legs each have their own nicks.
- **diner-bench-1:** grain by hand, the P3f5a worn hollows kept in `siding` 3, a lighter ring round the knot, leg nicks.
- **kitchen-bench-5:** nine grain dashes over the three planks, a knot with a lighter ring, a broken lit row, the three
  legs each their own nicks (positions unchanged, the footprint is the same).
- **settle:** the two raised panels differ (a broken lit top, a crack in the left, a knot with a ring in the right),
  nicks on the rail, a worn seat, the arms and feet no longer mirror.
- **settle-2:** the same on its own marks (a crack, a knot, a broken lit edge, grain on the centre stile); the shape is
  still the mirrored partner.
- **turned-chair:** the three spindles each a lit and shade run of their own (the 1 px alternation is gone), finials,
  posts and the two front legs differ (the right ring sits a row higher).
- **rag-runner:** stripes of uneven width with a one pixel wobble at each boundary, 12 small rag ends in neighbouring stripe tones, none dark, (the `% 7` dashes are gone), the fringe repainted as uneven tassels (left 7, right 6, of 2 to 4 px).
- **Left:** the cushion seam is subtle at 1x (it reads at 2x); the runner flecks are deliberately few.

### W: Brimmer windows (owner rulings 2026-12-15c)

The windows step promised in V2, V3 and P3 item 3, outsides first. The inside plans are bigger than the
outside lots (note 136 addendum), and inside only the 3 row top wall can carry a window, while the outside
pictures show the street face. So a window cannot sit opposite its outside window. Rulings:

1. **Match kind, not spot.** Each house takes the window kinds its outside picture shows (`mb3-brimmer-variety-3x.png`):
   round on the burrow (plaster) rooms, square timber on the timber shop rooms, the hatter's painted frames. Living
   rooms and bedrooms get windows on the top wall; pantries, passages, store and work rooms get none. The count
   stays close to the outside's: where a plan has more home rooms than the outside shows windows, the main rooms
   take them and the rest stay without (rooms deep in the mound). Considered: free placement by look (Stardew,
   from memory); changing the outsides first to match spot by spot.
2. **Three kinds.** `round-window` (approved, kept); `round-window-painted`, the hatter's painted frame (the red
   ring of its outside); `timber-window`, a square mullioned timber window for the timber rooms of the inn, the
   sawmill, the store and the hatter. The gardener's north window run is a row of `timber-window`. Considered:
   one picture per house (Stardew, from memory); round only.
3. **Day pools, dark night** (note 131 ruling 4, confirmed): a soft patch on the floor below each window by day,
   faded on the indoor night curve; at night the glass shows a dark night blue picture and the lamps and hearths
   carry the light. Stardew does the same (SC-251, checked from the owner's indoor shots).

4. **Bedrooms take their window back, lit by a table lamp** (owner, 2026-12-15, after W2b). W2b dropped the windows of the
   five small bedrooms for a wall lamp and put them in kitchens and the sawmill hall and gallery. Ruling 1 stands
   (bedrooms take windows, kitchens do not), and the lamp changes: a bedroom's light is a small table lamp standing
   on its desk, shelf or table, not a wall lamp, so the window and the lamp no longer fight for the 2 clear columns.
   The windows W2b moved to kitchens go back out, and the sawmill's two as well, since its bedrooms get theirs
   back. Gallery lamps stay if the checker passes them. Considered: keeping both kitchens and bedrooms windowed
   (the count would pass the outside's).

Outside counts read from the picture (mound round windows / timber or shop windows): inn 4 / 6 (4 upper, 2 ground
bays), sawmill 2 / 0 (open workshop front), store 2 / the bay, hatter 3 painted / the bay, smithy 2 / 0 (stone),
gardener 2 / 0, retired 2 (one behind the tree) / 0, young 2 / 0. The sawmill has no outside timber window; it
takes `timber-window` in its workshop only if a home room is timber, else none (judgement in W2).

Packages, one agent at a time:

- **W1 pictures:** seed `round-window-painted` and `timber-window` from the `round-window` frame and the inn's
  outside windows, with `-night` pictures for all three (glass only changes). Shape pass, independent reviewer,
  hand draw round (as P3f5). Review at 4x on a top wall strip with a human and a Brimmer, day and night.
- **W2 placement:** a window list per house by ruling 1, placed on the eight maps; the `bface-window` and
  `tface-window` strips carry the lintel behind each piece, as the farm house's start window. Review all eight.
- **W3 in game:** village window pieces get the day patch and the night swap the farm house pieces have
  (`farm-draw.ts`, `windowLight`), so built-in windows painted into map art are not left out. Then the owner's look.

### Built: W1 (2026-12-15)

W1 seeded the pictures for the three Brimmer windows; no game code. Files are in `art-source/furniture/brimmer/`,
made by `seed_windows.py` (frozen after the first write like `hand_fb.py`: the PNGs are the source).

- **`round-window-painted-0`** (16x32): the approved `round-window-0` with the ring on the fruit ramp, the hatter's
  red (top left lit, right side dark), the glazing bars dark wood as on the hatter's outside, the glass and the oak
  sill unchanged.
- **`timber-window-0`** (16x32, one tile wide): four panes (4x4 px each, a light band under the head), a 2 px
  mullion and rail, a lit head and left post, an outline all round, and the round window's own sill on rows 17 to 20,
  so both sit on the same top wall row. A run of them reads as posts (two dark columns at each join) with one
  continuous sill.
- **`round-window-0-night`, `round-window-painted-0-night`, `timber-window-0-night`**: only the glass changes,
  azure 3 to azure 0 and azure 4 to azure 1 (the glints). Frames unchanged. Not a warm black: the azure ramp has
  no warmer dark blue, so the night glass is a deep indigo.
- **Data and sheets:** `round-window-painted` and `timber-window` in `src/content/furniture.json` (`catalogue:
  false`, `style: brimmer`, `kind: window`, `wall: true`, price 190 as `round-window`) and `keep` rows in
  `item-table.json`; the five pictures are the new `WINDOWS` list in `art-source/interiors/export.py`, appended to
  the end of `art/interiors/interior-brimmer-16x32` (names `int-brimmer-<name>`, the nights as `...-0-night`).
- **Review:** `art-source/interiors/brimmer/review_w1.py` writes `art-source/build/review/w1-windows.png` (4x,
  plaster strip with the two round windows day and night, timber strip with singles and runs of four, a human and a
  Brimmer on the ground shadow, the hatter's outside window at the right).

Judgement calls: the painted ring has no dark plum outline (the approved outline stays); the timber window has
no flower box (the inn's outside has one, but a run of them repeated it); the sill is shared with the round window.

For the shape pass: the painted ring's step balance against the hatter's flatter red; the night indigo (warm or
not enough?); the timber window's two dark columns at joins in a run and the lit left post; whether the mullion
and rail need a seam highlight; the 3 px light band in the panes versus the round window's diagonal glint.

### Built: W1b (2026-12-15)

W1b was the shape pass on the new windows, by hand with `px`, one round. The approved `round-window-0` and its night
picture are untouched. Review: `art-source/build/review/w1b-shape.png` (8x, before on top, after below, day and
night) and the regenerated `w1-windows.png`.

- **`timber-window-0`:** the outer frame columns are now mid wood (left h3, right h2, inner right edge h4) instead
  of the dark outline, so a run of four reads as one run with the thin mullions between; a single window keeps its
  dark head and sill lines. Lit head (timber 4 run on the left, a small knot at the right), a lit lower rail, a nick
  in each outer edge at row 9, grain in the left post. Glass: a shade row under the head and under the rail (azure
  2), then azure 3, with a diagonal sky glint (azure 4) in the upper left pane and a short one in the lower right
  pane only. Still 16x32, the sill on the same rows.
- **`round-window-painted-0`:** compared at 8x with the hatter's outside ring; the outline stays dark. The right
  side of the ring was a heavy dark red, so every other row there is now the ring red, which matches the hatter's
  flatter ring. Nothing else changed.
- **Night pictures:** the frames are identical to day (checked). Glass is azure 0 on the upper rows and azure 1 on
  the bottom row of each pane (a faint depth), and the timber window has one dim glint (azure 1) in the upper left
  pane. The round windows get the same depth: azure 1 on the two lowest glass rows.
- **Judgement calls:** the night indigo stays the azure ramp (no warmer dark blue exists); next to the warm plaster
  in `w1-windows.png` it reads as deep glass, not cold. The four windows of a run repeat the same glint; breaking
  that is a placement matter for W2.
- **What remains:** the independent review and the hand draw round (W1 as P3f5), then W2.

### Built: W1c and W1d (2026-12-15)

W1c was the independent review of the W1 and W1b pictures, W1d the fixes and the hand draw round. Reviewer's
verdicts: the painted day window is approved; the rest needed fixes 1 to 5 below. Review images:
`art-source/build/review/w1d-hand.png` (8x before above after, day and night, and runs of four at 4x on the timber
wall strip, before left and after right) and the regenerated `w1-windows.png`, whose timber run now alternates 0
and 1. `round-window-0` (day) is untouched.

- **Fix 1, sill:** `timber-window-0` now has a full width sill (x0 to x15 on rows 18 to 20), so a run has no notch at
  the joins.
- **Fix 2, nicks:** (0,9) and (15,9) are `hair 3`; (14,13) and (15,13) are `hair 3` too, leaving (0,13) as the only
  dark nick, so no joint makes a dark spot.
- **Fix 3, timber night:** `azure 1` on rows 8 to 9 and 14 to 15 of each pane, `azure 0` above, dim glints at (4,7)
  and (5,7) and (10,13).
- **Fix 4, night glass:** the palette has no warm dark blue. I rendered the `wool` ramp (plum grey) as the glass: it
  read as dead brown, not glass, so the nights stay on azure, lifted as in fix 3 (rows 8 to 9 and 13 to 14 on the
  round ones, glints `azure 2`). The painted night no longer reads near black. Frames match day pixel for pixel
  (checked on all four pairs).
- **Fix 5, second variant:** `timber-window-1` and `timber-window-1-night`, glint in the upper right pane only (the
  night one has dim glints at (10,7), (11,7) and (5,13)). Same furniture id `timber-window`: like `armchair-1`
  the `-1` picture is only a name in the sheet (`WINDOWS` in `export.py`) and in the room lists, so no new id.
- **Hand marks (few, longer, no lit edge touched):** `timber-window-0`: a two pixel knot in the left post (2,13) and
  (2,14). `timber-window-1`: a three pixel grain streak down the right post (14,12 to 14) and one nick in the rail
  shade (6,11). `round-window-painted-0`: a two pixel lighter brush streak on the left of the ring (2,9) and (2,10).
  One look and fix round was enough; the marks are meant to be quiet.

Judgement calls: the wool ramp was rejected for the night glass (above); the hand marks stay few so a run of four
does not read as noise; the `-1` night glass has its own glints so the run alternates at night too.

What remains: W2 (placement, alternating `timber-window-0` and `-1` along a run), W3 (in game day patch and night swap),
then the owner's look.

### Built: W2 (2026-12-15)

W2 placed the windows by hand on the eight maps (`src/content/interior-rooms.json`): `[name, x, y0 - 1, 6]` built-ins,
drawn first so lamps and furniture stand over them (the 32 px picture hangs 6 px above the wall foot, its glass on
the 3 row wall as in `review_w1.py`). Review: `art-source/interiors/brimmer/review_w2.py` writes
`art-source/build/review/w2-houses.png` (before and after at 2x) and `w2-houses-crops.png` (top walls at 4x).

Rim rule (coordinator review): the vault cap drops up to 14 px over the last 40 px of a room, so no window sits
within 2 columns of a room's left or right side wall (`x0 + 2 <= x <= x1 - 2`, asserted in `review_w2.py`); judged by
eye in the 4x crops that none touches the curved rim. A first round at 3 columns left too many rooms bare. Only wall
lamps moved, never standing furniture or markers, and never into the same or an adjacent column to a window.

- **Store (2 round):** kitchen-diner x28 (lamp x29 to x30), parents' bedroom x31.
- **Smithy (2 round):** kitchen and sitting room x13 and x17, the lamps at x11 and x15 between them.
- **Hatter (2 painted, one short of 3):** Barnaby's sketching room x9 (over the desk, x8 to 9); Cordelia's bedroom x7
  (lamp x6 to x9). Barnaby's room has no second clean column (the bookcases and bed reach the glass) and there is
  no living room, so it stays at 2.
- **Inn (4 round):** guest rooms x9 and x15 over the two cabinets between the bed pairs; Hattie and Podge's bedroom x36
  (lamp x35 to x38); courier's room x27.
- **Sawmill (2 round):** Tilda and Rufus's bedroom x4 (lamp x3 to x6), Wren's room x21 (lamp x21 to x23). The hall has
  none (shelves, hearth, kitchen run, doorway to the gallery).
- **Gardener (1 round, run of 6):** Alder's bedroom x5; garden room x21 to 26, `timber-window-0` and `-1` alternating,
  over the six staging benches (x18 to 29).
- **Retired (2 round):** Hester and Walter's bedroom x5; Toby's room x28 (lamp x27 to x26). The parlour has no top
  wall (passages and floor).
- **Young (2 round):** shared nook x14, over the window seat (x14 to 15); Linnet's bedroom x4 (lamp x3 to x2).

Judgement calls:

- No house went over its count. The hatter is one short; the rooms left bare are Fitch's room, Bramwell's bedroom
  (3 wide), Thistle's bedroom, Pim's room, the kitchens and the sunroom (not living rooms or bedrooms, or full walls).
- Windows over a 4 row bed (`quilt-bed-1`) were avoided; Linnet's and Wren's lamps now hang over a bed head, as
  other lamps already do.
- The `window` face strip is set only where the room takes the plain strip (kitchen-diner x28, smithy x13 and x17,
  inn guest rooms x9 and x15, garden room x21 to 26, young shared nook x14). Wallpapered rooms draw their own covering
  and ignore the strip, and strips are by look and column, so setting it there only made the painted grey window of
  `bface-window` show in other rooms of the same column.

What remains: W3 in game (the day patch and the night swap for built-in windows, `farm-draw.ts` `windowLight`), then
the owner's look.

### Built: W3 (2026-12-15)

Village window built-ins get the farm house window's day patch and a night glass. No ruling changed.

- **Pure helpers** in `src/core/interior-rooms.ts`: `windowBuiltins(plan)` (names holding `window`, not `seat`) and
  `windowPatchRect(window, picWidth, ts)` (the window's width, two tiles deep, from the lower edge of the foot row).
  Tests: `tests/interior-windows.test.ts`.
- **Scene:** `drawRoomWindows` in `src/scenes/farm-draw.ts`, called from `drawGround` after the decor. Per window it
  adds the additive `window-patch` image to `farm.windowPatches` (the existing per-frame alpha drives it) and the
  `int-brimmer-<name>-night` picture exactly over the painted window into the new `farm.windowNights`. The existing loop
  in `FarmScene.ts` sets its alpha to `1 - windowLight(...)`, so the glass darkens as the patch fades.
- **Judgement calls:** the list comes from the plan, not from the painted layer, so a window whose foot cell no layer
  owns would still get a patch (none does today). Both images sit at `DEPTH.decal + 0.5` and `+ 0.4`, under standing
  things. The night picture is a plain overlay, so it is also covered by the dark map at night, as the painted glass was.
  The patch keeps the farm house's rain dimming.
- **Look:** `scripts/playtest/w3-look.mjs` writes `art-source/build/review/w3-day-night.png` (smithy, 10:00 and 22:00
  winter; the patches show under the two round windows by day).
- **Remains:** the owner's look at the patch strength and the night glass against the dark map, on all eight houses.

### Built: W2b (2026-12-15)

The owner's look at `w2-houses-crops.png` found hung pieces in the wrong places (the store's kitchen-diner: a lamp in
the rounded corner, the window against the side wall by the tall cupboard, a lamp over the open passage). The W2 rim
rule counted columns from the room's `rect`, not from the wall face actually painted, and lamps were never checked.
W2b is a placement pass on every hung piece of the eight maps; only hung pieces moved, never standing furniture or
markers.

**Checker:** `art-source/interiors/brimmer/check_hung.py` (the rooms picker's real cells through `dump-rooms.ts`, as
`review_v3a.py`). A hung piece is a built-in with a lift or with its foot on the bottom row of a top wall face. It
finds the continuous run of bottom row face cells the piece hangs on, inside one room's top wall (a passage gap,
doorway, void, cap or the front face of a partition end breaks the run), and flags: (a) not on a room's top wall
face; (b) fewer than 2 face columns between the piece and either end of its run, or the vault cap dropping below the
picture's top; (c) its opaque picture box overlapping a standing piece's; (d) another hung piece in the same or an
adjacent column (touching `timber-window` pieces are a run, ruling 2, and pass); (e) a `bface-window` strip cell on a
bottom face row with no window on it (strips go by column, so a stray shows a painted window in other plain rooms and
passages). Flags: 23 on the W2 maps, 0 now.

`review_w2.py` now crops every room with a hung piece (a column either side, three floor rows) into
`w2-houses-crops.png` and one sheet a house, `w2-crops-<map>.png`; its rect based assert is gone (the checker
replaces it). Two look and fix rounds.

- **Store:** kitchen-diner window x28 to x25 (between the sink and the range; the window strip moves with it), lamps
  x21 (corner) to x23 and x30 (passage) dropped; the bedroom, Fitch's room and the stockroom were clean.
- **Smithy:** clean, unchanged.
- **Hatter:** Cordelia's window dropped, her lamp x9 to x6 (between the bed and the shelf); a new painted window over
  the kitchen sink x16 (no strip: column 16 is plain in the workroom too); workroom lamps x10 and x13 (run ends) become
  one lamp at x8 over the shelves.
- **Sawmill:** Tilda and Rufus's and Wren's windows dropped, their lamps to x3 and x22 (bare wall beside the beds);
  gallery lamps x11 and x14 to x10 and x14 with a new round window x12 between them (window strip set); hall lamps x9,
  x13 and x19 become one at x6 over the shelves, and a `timber-window-0` hangs at x21, centred over the sink, counter
  and range.
- **Inn:** tap room lamps x6 and x15 (passage) to x4 and x10, over the outer bottle racks; a new round window over the
  kitchen sink x27 (strip `patch` to `window`), its lamp stays at x30; Pim's lamp and Hattie and Podge's window and lamp
  dropped. Guest rooms and the courier's room were clean.
- **Gardener, retired:** clean, unchanged.
- **Young:** Linnet's window dropped, her lamp x2 to x3; a new round window over the kitchen sink x4 (no strip: a
  passage wall shares the column); the shared nook's window strip at x14 removed (it showed a painted window in the
  passage below), the window stays.

Window counts now: store 2, smithy 2, hatter 2 painted, sawmill 1 round and 1 timber, inn 4, gardener 1 and the run of
6, retired 2, young 2. Rooms left without a window that had one: Cordelia's bedroom, Tilda and Rufus's bedroom, Wren's
room, Linnet's bedroom, Hattie and Podge's bedroom. Rooms left without a lamp that had one: Pim's room, Hattie and
Podge's bedroom.

Judgement calls:

- A 6 wide bedroom has only 2 clear columns, room for one piece. The lamp rule wins, so those bedrooms keep their lamp
  and lose the window, and the house's count moves to its kitchen (window over the sink) or a living room (the sawmill
  gallery). Kitchens taking windows is a stretch of ruling 1 (living rooms and bedrooms); here the kitchen is the main
  living room of a small house.
- Pim's room (4 wide) and Hattie and Podge's two short wall runs (3 and 4 columns, split by the passage) have no legal
  spot at all; their pieces are gone rather than kept on the curve.
- The store's kitchen-diner window sits beside the range's pipe, not over the sink: over the sink left the only lamp
  spot on top of the pipe. The inn kitchen's lamp stays at x30 between the range and the inglenook (3 px clear).
- The sawmill hall's timber window hangs over a panel post column; the post shows above and below it. No `tface-window`
  strip: that strip is a painted shop window of its own and would show in the workshop's column 21 too.

### Built: W4 (2026-12-15)

W4 is ruling 4: a new `brimmer-table-lamp`, the five bedrooms back to a window and a table lamp, and the kitchen,
gallery and hall windows out. Review: `art-source/build/review/w4-table-lamp.png` (the lamp unlit and lit at 8x and
Cordelia's bedroom at 4x) and `w4-bedrooms.png` (all five at 4x). `check_hung.py` reports 0 flags; one look round.

- **The lamp:** `brimmer-table-lamp-0` and `-0-lit` (16x16 cell, 10 px wide, 15 px tall, foot on the bottom row),
  seeded by `art-source/furniture/brimmer/seed_table_lamp.py` (frozen after the first write). A small brass shade, a
  cream glass chimney, a brass collar, oil font, stem and foot, on the wall lamp's brass ramp; lit is the wall
  lamp's treatment (chimney glass on the `wall` ramp, a `bloom` flame, a spark above the shade). Piece
  `brimmer-table-lamp` in `furniture.json` (`style: brimmer`, `kind: lamp`, not `wall`, `catalogue: false`, `light:
  6`, the floor lamp radius the furniture test asks of a lamp that is not `wall`; unused for a built-in), a `keep`
  row in `item-table.json`, and `(16, 16)` in `HOUSEHOLD` in `export.py` (the 16x16 interior sheet
  only; the other sheets' manifests were reformatted by the export and reverted). The `-lit` picture is not in the
  sheet, as the wall lamp's is not.
- **No light pool:** built-in lamps of the village (the wall lamps too) have no light pool or lit swap in the scene:
  they are painted into the map art, and the `light` pools run only on player placed furniture
  (`farm-draw.ts`). A pool for built-ins is more than a few lines (a lamp list from the plan, a pool and halo per
  entry), so it stays a follow-up for wall and table lamps together.
- **Placement** (built-ins `["brimmer-table-lamp-0", x, foot, lift]`, listed right after the furniture so it draws
  over it; the lift puts the foot on the top surface, 17 px above the foot row for a `favour-shelf-0`):
  hatter Cordelia on the shelf x8, window painted x6 between the bed and the shelf; sawmill Tilda and Rufus on the
  shelf x5, window x3; sawmill Wren on a shelf x21 (the `bookcase-0` at x20 became a `favour-shelf-0`, the room had no
  desk or shelf, bookcases have no top), window x22; young Linnet on the round table x6 (lift 24), window x3; inn
  Hattie and Podge on the drawers x38 (lift 19, over the cloth), window x36 over the bed head.
- **Windows now:** store 2, smithy 2, hatter 2 painted (Barnaby, Cordelia; at the outside's 3 it is one short),
  sawmill 2 round (the two bedrooms), inn 4 (two guest rooms, courier's room, Hattie and Podge's), gardener 1 and the
  run of 6, retired 2, young 2 (shared nook, Linnet). Gone: hatter kitchen x16, inn kitchen x27 (its strip back to
  `patch`), young kitchen x4, sawmill gallery x12 (its `window` strip removed) and hall `timber-window-0` x21. Gallery
  lamps x10 and x14 kept, the checker passes them. The sawmill has no timber window again.
- **Checker:** `check_hung.py` treats `brimmer-table-lamp` as a third class (rule f): its foot must be inside
  exactly one standing piece's picture box, and its box may overlap no other standing or hung piece. Rule (b) takes 1
  face column, not 2, where a run ends at a passage opening (no rounded corner there); Hattie and Podge's two wall
  runs (3 and 4 columns, split by the stairs passage) have no spot else, so the window sits at x36 with one column to
  the passage. `review_w2.py` now also writes `w4-bedrooms.png` and `w4-table-lamp.png`.

Judgement calls: the lamp has a brass shade, not cream, so it reads against the cream chimney; the lamp stands over the
back board of a `favour-shelf-0` (its pictures), at the right end; on the inn drawers it covers the cloth and stands
beside the candle; on the young table it is 8 px left of the table's middle (tile steps); Wren's bookcase swap is the one
furniture change.

For the shape pass: the shade against the chimney (a cream shade, or a smaller one); whether the lamp reads on the shelf
over the picture board; the lit flame and the spark; the 10 px width against the wall lamp's; the inn drawers (jug,
cloth, candle and lamp are crowded); and a light pool for built-ins as a follow-up.

### Built: W4b (2026-12-15)

W4b was the shape pass on the table lamp, by hand with `px`, one round. Review: `art-source/build/review/w4b-shape.png`
(8x, before on top, after below, unlit and lit, and the five bedroom lamp spots at 4x) and the regenerated
`w4-table-lamp.png` and `w4-bedrooms.png`. `check_hung.py` still reports 0 flags; the 16x16 interior sheet is
re-exported.

- **Shade against chimney:** the brass shade stays (it reads against the cream chimney on the shelf board, the
  desk, the drawers and the table). The chimney's top row under the shade rim is now shaded (cream 2, 1; wall 4, 3
  lit), so the shade casts a soft shadow on the glass and the two parts separate.
- **Lit flame and spark:** the spark sat on the shade's top outline and broke the dome; the outline is restored and
  the spark is one pixel above the shade (row 0). The flame gets a one pixel tip above its 2x2 body. Unlit and lit
  differ only in the chimney glass, the flame and the spark (checked).
- **Width:** 10 px wide like the wall lamp's shade; kept.
- **Placements:** the lamp reads on the favour shelf over its picture board; on the inn drawers the jug, cloth and
  lamp stay readable, so x38 is unchanged.
- **What remains:** the independent review and the hand draw round (W4c), and the built-in light pool follow-up.

### Review: W4c (2026-12-15)

Independent review of `brimmer-table-lamp-0` and `-lit` at 8x beside the wall lamp and hat peg lamp, and in the
five bedroom spots at 4x. Verdict: **approve with three small fixes; one must, two nice.** It is the right family
and reads at 1x as a lamp.

- **Silhouette and read:** a 10x15 lamp with dome shade, cream chimney, collar, font and foot reads at 1x and 4x on
  the favour shelf, the desk and the round table. On the inn drawers it stands clear of the jug (a gap of about
  3 px) and reads; not crowded, x38 stays. Scale against the bed and window is right (a lamp, not a lantern).
- **Family:** same dark brown outline `4c1f14`, same brass ramp `fcf39d`, `e8cc5d`, `c79c38`, `946221`, same chimney
  and flame treatment as the wall lamp. It belongs. Light is top left (cream glass highlight on the left, step 4
  shading on the right of shade, font and foot).
- **Fix 1 (must, rows 5 and 15):** the shade rim (row 5, x3 to x12) and the foot base (row 15, x4 to x11) are ten
  and eight pixels of flat outline brown with no brass in them. The wall lamp keeps a brass lip inside its outline.
  Lift the rim to a visible brass edge: on row 5 make x4 and x5 `e8cc5d` (top left lip catching light), and x10, x11
  `946221`; keep the others outline. This stops the shade reading as a hat brim and gives the shade its edge.
- **Fix 2 (nice, rows 3 and 4, hand placed marks):** the shade and the foot are too even. The ramp steps run as a clean
  diagonal staircase on both, and the foot (row 14) mirrors the shade's shading. Break it: on row 3 swap x6 from
  `e8cc5d` to `fcf39d` (a stray highlight), on row 4 x9 from `c79c38` to `e8cc5d`, and on row 14 x6 to `c79c38`
  so the foot is not a copy of the shade. The approved pieces carry two or three such stray pixels; this has none.
- **Fix 3 (nice, row 12 and 13):** the font (row 12, 6 px) drops to a 3 px stem with a hard step; the stem's
  `e8cc5d` at x7 sits on the dark side. Set row 13 x7 to `c79c38` so the stem is shaded left to right.
- **Chimney and flame (no change):** glass is bright on the left, shadow strip right, the soft top row from W4b
  separates it from the shade. Lit flame (2x2 with a tip) and the one pixel spark above the dome are clear and match
  the wall lamp; unlit and lit differ only where they should.
- **Contexts:** on the shelf over the picture board the cream chimney sits against the dark board and reads best; on
  Wren's cream wall (daisy paper) it is the weakest, still readable thanks to the outline. No clutter flag anywhere.

### Built: W4d (2026-12-15)

W4d applied the W4c fixes by hand with `px` to both frames and re-exported the 16x16 interior sheet. Review:
`art-source/build/review/w4d-hand.png` (8x, W4b on top, after below, unlit and lit, with 4x crops of the bedroom
lamps). `check_hung.py` reports 0 flags.

- **Fix 1 (must):** the shade rim (row 5) has a brass lip: x4, x5 `e8cc5d`, x10, x11 `946221`, the rest outline.
- **Fix 2 (nice):** row 4 x9 to `e8cc5d`, row 14 x6 to `c79c38` as described. One pixel relocated: the review named
  row 3 x6 as `e8cc5d`, but it is already `fcf39d` there, so the stray highlight went to the nearest `e8cc5d`
  pixel, row 3 x7, now `fcf39d`.
- **Fix 3 (nice):** row 13 x7 to `c79c38`, so the stem shades left to right.
- **Hand draw round:** looked again at 8x, no further marks added; the rest reads as drawn, not placed.
- **Unlit against lit:** identical outside the glass, flame and spark (same edits in both frames, no new colours).
- **Review sheet:** the bedroom crops show four of the five lamp spots (matched by pixels); the fifth did not match.
- **What remains:** the owner's look at the houses (`w2-houses-crops.png`, `w4-bedrooms.png`) and the built-in light
  pool follow-up.

## V4: the elf healer (owner rulings 2026-12-15d)

The healer (`healer`, 22 by 29, Aurelle alone: waiting room with a 4 wide counter, a ward of four
beds in pairs with a screen between each pair, the flat with living area, kitchen and herb
pantry, the gated bedroom; note 86) is the first map of the elf set. Stardew's clinic was checked
in the saved pictures (`Clinic_Interior.png`, `Clinic_Upstairs.png`): pale tile floor, white and
green walls, green cloth screens on wheeled stands, and the flat upstairs in warm wood, a second
look.

1. **One grown look for the whole building.** Pale silver timber walls with curved ribs, woven
   panels and living plants; the clinic rooms are a lighter, airier take on the same shell, not a
   second look. Considered: a bright clean clinic and a grown flat (Stardew, two looks).
2. **Floor: pale boards with reed mats.** Pale curved grain boards everywhere, woven reed mats in
   the ward and the waiting room. Considered: flat stones in moss; pale tile (Stardew).
3. **Ward screens: woven willow** on a grown curved frame (the weaving lore, the outside's woven
   screens). Considered: cloth on wheeled stands (Stardew); planted hedges in troughs.
4. **Walls: curved ribs.** Square rooms; a grown timber rib arches up the wall face every few
   columns, with a curved top edge between the ribs. Considered: rounded tops and corners as the
   Brimmer burrows; straight walls with cut corners (Stardew).

Still by the general rulings: 3 row top walls (note 133), windows where the outside shows them
with night pictures (section W), the elf furniture stand (note 132, the grown arch) drawn in the
same package as the shell, the elf core set for Aurelle's own rooms (note 130), the ward beds and
screens as built-ins. Packages: **V4a** references and the seed of the shell and built-ins with the
key frame; **V4b** shape pass; **V4c** independent review; **V4d** fixes and the hand draw round;
then the owner's look (a human and a Brimmer in the review, ground shadows).

### Built: V4a (2026-12-15)

- **Files:** `art-source/interiors/elf/seed.py` (FROZEN = False; V4b follows) writes 43 PNGs and
  `set-sheet.png` into `art-source/interiors/elf/` (no overwrite without `--force`);
  `keyframe_healer.py` draws the whole `healer.json` map (22 by 29) and writes
  `art-source/build/review/v4a-healer-3x.png` and `v4a-set-8x.png` (not committed).
- **Shell:** `face-plain-0`, `-1`, `-vine` (a living vine with leaf pairs), `-patch` (a knot
  whorl): pale silver grown boards two to a cell under an arch trim, a woven reed dado panel, a
  silver skirting. The ribs and arches are a rule in `render` (ruling 4): each face run is cut
  into bays of 2 to 4 cells (aiming at 3), a 6 px rib with a root flare stands on every bay edge
  and the room corners, and the top edge with its trim drops 12 px to the ribs in a round arch
  (`arcade-sample`). Square rooms with a silver bevel rim (`cap-*`, `corner-out-*`).
- **Floors:** `board-a` to `-d`, pale boards 8 px tall with shallow curved grain, butts inside a
  block; `reed-mat` (3 by 2, the ward) and `reed-runner` (4 by 1, the waiting room) on the
  map's rug cells; the living area and the bedroom take the elf `leaf-rug`. `doorway`,
  `passage`.
- **Window:** `window` and `window-night` (16x32 wall pieces), the outside's pointed lens window
  with a pale frame and a mullion cross; six hung where the faces are free (kitchen, living
  area, bedroom, waiting room).
- **Built-ins:** the 4 wide counter (`counter-left`, `-mid` with a mortar, `-mid-b` with an open
  herbal, `-right`: pale top, curved woven front panels), `ward-bed` (2 by 2, curved headboard,
  sage blanket), `willow-screen` (woven willow on a grown curved frame, ruling 3),
  `herb-shelf-0` to `-2` and `herb-rack` (the pantry's side run), `remedy-shelf-0`, `-1`,
  `linen-shelf`, `kcounter`, `ksink`, `kstove`, `klarder`, `plant-stand` (the plan's `L`, a
  living plant from a woven trough) and `stand-elf` (the grown arch for `furn-stand-elf`).
- **Palette:** the outside's ramps only: `silver` for the walls, ribs and rim, `cream`,
  `timber` and `thatch` for frames, wicker and the floor (as the elf core set), `needle`,
  `turf` and `sage` for plants and linen, `glass` for the day window, `stone` for the stove.
  No new hues; the night glass borrows `azure` 0 and 1 from the Brimmer night windows (section
  W) so all night windows match.
- **Judgement calls:** one look, so the key frame has no room table. The ward's 2 by 4 bed
  blocks take the bed at their top, as the Brimmer stretched bed block. Aurelle's bedroom keeps
  the grown shell rather than a covering (the shell is already hers). The ward has no window:
  its shelf row fills the whole north face. Aurelle's rooms use the elf core set: grown bed,
  curved shelf, leaf rugs, grown hearth, window benches (also the waiting room seats), curved
  tables, chair, lamps, ferns, vine, bark painting, woven screen window. A human calls at the
  counter and a Brimmer stands in the ward aisle, both on the ground shadow.
- **For the shape pass:** shelves read as bookcases (dark backs, upright bottles); herbs, jars
  and linen need their own shapes and fewer upright blocks. Ribs are flat columns; they could
  taper, twist and show grain, and the arch trim could thin away from the ribs. The floor's two
  board tones make a patchwork at 3x; calm them and keep the grain. The woven dado is busy next
  to the boards. The counter front panels and the screen weave are checker patterns, not
  weaving. The stove and larder are blocks. The ward bed linen is plain. The rim reads heavy in
  silver at 3x. `seed.py` will be stale after V4b (the PNGs become the source).

### Built: V4b1 (2026-12-15)

- **Process:** `seed.py` ran once more for the rules (ribs, rim), then `FROZEN = True` (`--force` is
  refused). The shell PNGs (faces, floors, mats, doorway, passage, windows) were then edited by
  hand scripts. The rim, rib and arch rules stay code in `render` (the key frame needs them); the
  `cap-*` and `corner-out-*` pieces are cut from that rule, so they were changed there, not by
  pixel. The built-ins are still seeded; V4b2 edits their PNGs directly.
- **Ribs:** 8 px round timber post, lit left edge, body in `silver` 3, shaded right in 2 and 1, two
  small knots a rib at hashed heights, a root flare in two steps at the foot.
- **Rim:** one step lighter all through (lip 2, then 3, body 4, edge 5).
- **Arch trim:** thinned from 5 rows to 3 plus one shadow row.
- **Floor:** one quiet pale tone (`cream` 3, lit row 4, seams 2), the two-tone patchwork gone;
  one or two shallow curved grain marks on some boards from four hand shapes. Butts and seam rows
  keep their places, so blocks still join. `doorway` and `passage` rebuilt from it.
- **Weave:** the dado and both mats are now over-under: strands float over four (mat) or six
  (dado) px and dive under two, rows offset, a lit top row on each strand.
- **Window:** a pointed lens like the outside (`healer.png`): narrower, tapering to points, pale
  frame, mullion cross, day glass in three bands, night glass as before.
- **Judgement calls:** the floor is now paler than the cream furniture, so the furniture reads
  less; a V4c reviewer should judge a half step warmer (`timber` lit). The ribs sit behind the
  counters and shelves for most of their height, so the face of a rib shows mainly in the
  kitchen and waiting room. The dado weave still reads a little like brickwork at 3x. One round
  and one window fix; no other fix round.
- **Remains:** V4b2 shape pass of the built-ins (counter, beds, screen, shelves, kitchen, stand,
  plant stand: checker panels, blocky stove and larder, plain linen); then V4c review, V4d fixes.
- **Review images (not committed):** `art-source/build/review/v4b1-shell.png` (8x before and
  after), `v4b1-healer-3x.png`.

### Built: V4b2 (2026-12-15)

- **Process:** the built-in PNGs were redrawn pixel by pixel from a scratch hand script (not
  committed; `seed.py` stays frozen), shapes first, then one look at 8x and the key frame. One
  round, no fix round.
- **Stand off the floor:** every built-in now has a full dark outline, a lit top edge, a body one
  step darker than the floor (`cream` 2) and a dark foot row. The floor was not lowered.
- **Shelves:** `herb-shelf-0` to `-2`, `herb-rack`, `remedy-shelf-0`, `-1`, `linen-shelf`: grown
  pale frames with a curved top and a leaf at the crown, a warm timber back, three tiers. Herb
  shelves hang dried bundles from a rail over jars, pots and baskets; remedy shelves hold corked
  bottles, jars, a mortar and baskets; the linen shelf holds folded stacks, rolled linen with a
  sage band and baskets. No book spines.
- **Counter and kitchen strip:** `counter-*`, `kcounter`, `ksink`: a pale lipped top over arched
  doors of vertical reed with binding bands (no checker). `kstove`: stone with a hood and
  chimney, mortar lines, a pot on the top, an arched firebox with a lit fire. `klarder`: a tall
  grown frame with two round headed woven doors and a vent row.
- **Ward bed:** curved grown headboard with a carved leaf, two shaded pillows, a sage quilt with
  large diamond stitching and a turned back sheet with a slanted fold, footboard and dark feet.
- **Willow screen:** over-under willow weave (rods float over three, dive under one, rows
  offset) in the lighter `thatch` steps, inside a curved grown frame. `plant-stand`: woven trough
  and fuller leaves with pale flowers. `stand-elf`: darker inner back, firmer outline and foot.
- **Floor grain:** the boards, `doorway` and `passage` keep tone, butts and seams; the repeated
  tilde marks were cut by hash to a mix of kept, short (2 to 3 px), single pixel and removed.
- **Judgement calls:** the floor stays as it was (outlines and darker bodies were enough); the
  counter's panel top is a plain arch, not a carving; shelf rows run edge to edge in the pantry,
  so their outlines read as one dark line between cases.
- **Remains:** V4c independent review; V4d fixes and the hand draw round (shelf item variety,
  stove hood size, the quilt and pillow shading, willow frame knots); then the owner's look.
- **Review images (not committed):** `art-source/build/review/v4b2-builtins.png` (8x before
  above, after below), `v4b2-healer-3x.png`.

### Review: V4c (2026-12-15)

Read at 3x (rooms cropped) and 8x against `healer.png`, the Brimmer store key frame and the V1c
entry. Review only, nothing edited. Measured: median grey of lit pixels is 176 for the healer
and 111 for the Brimmer store; the healer's 75th percentile is 203, so three quarters of the
frame sits in the top fifth of the range.

**Verdict: good shapes, wrong value.** The set reads as one grown elf house (ribs, willow, leaf
motifs, lens windows) and the pieces are well drawn, but the frame is washed out. Agreed on the
coordinator's two points: the floor is the whole problem (one pale tone over about 60 percent of
the picture, with cream furniture on it), and the blue-grey stone hearth is the coldest, darkest
thing in the room and reads as a different building. The outside is deep green leaf, warm timber
door, mid silver; the inside has almost none of that green weight, so it does not read as the
inside of that house. Scale is fine (human and Brimmer sit well against beds, counter and
shelves). Light from the top left holds on shelves and beds. Floor grain is now calm and uneven
enough. Willow screens, bed quilt, counter doors and the kitchen strip are clear shapes.

1. **Must: floor two steps darker and a half step warmer.** Move the board body from `cream` 3
   to `cream` 2 (lit row 3, seams 1), keep grain; target median grey near 140. This restores
   the room for the built-ins, which then stand off it without needing a heavy outline.
2. **Must: built-in bodies off the floor by tone, not outline.** After fix 1, keep counter, bed,
   shelf frames at `cream` 3 to 4 so they read lighter than the floor, as the Brimmer pieces read
   darker than theirs; the frames now merge with the boards at 3x (shelf bottoms, counter doors).
3. **Must: warm the hearth.** Stone is cold blue-grey; shift its ramp to `stone` warm steps (or
   `silver` 2 to 4 with a timber lintel), lit left edge, keep the fire as the warm accent; add a
   timber mantel row on top so it joins the cream pieces.
4. **Must: carry the outside's green and timber inside.** The leaf-rug, plants and sage quilt are
   the only green. Add a 1 px dark `needle` vine run on the rib faces (not only `face-vine`
   cells), darken the dado band to `timber`, and give the wall faces `silver` 2 to 3 so walls
   are darker than the floor again (they are within about 20 levels of it now).
5. **Must: ribs and wall faces.** Ribs are 8 px and fine in the kitchen and waiting room but
   vanish behind the ward and pantry shelves; in those rooms the wall above the shelves is a
   sliver, so the arch reads as a bare cap. Drop the arch trim row on runs with shelves, and
   give those bays a rib every 3 cells at full height above the shelf tops.
6. **Nice: pantry and ward shelf variety.** Fourteen shelf cases in a row repeat the same three
   tiers and the same crown leaf; vary crown (leaf, none, bundle, hanging basket), swap two
   shelf contents per case, and break the continuous dark line between cases with a 1 px gap of
   wall.
7. **Nice: ward beds.** Four identical beds; give the pillow shading and quilt stitching two
   variants (one turned back corner, one sage fold) and a small woven mat under each pair; the
   ward's reed mat is the largest warm dark patch and works, but is too regular (checker repeat
   at 3x), break it with two hand placed missing strands and a frayed end.
8. **Nice: counter and stand.** The counter reads, but its doors are four near copies; vary two
   bands and move the mortar and herbal to differ in height. The stand and the 4 wide counter are
   the same cream as the floor; add a lit top lip one step lighter and a 1 px dark shadow row
   under it.
9. **Nice: lighting cue.** Add a soft one step darker floor shade under each wall face (2 rows)
   and one pale lit pool beneath each window, so rooms have depth; the floor is flat now.
10. **Nice: round tops.** The kitchen and waiting room arches repeat the same radius per bay;
    vary bay width (2 to 4 cells, already a rule) so adjacent arches differ by 1 cell more often.

Order: fix 1 first, then judge again before 2 to 5, since a darker floor changes what 2 and 5
need.

### Built: V4d1 (2026-12-15)

The value pass: the V4c must fixes 1 to 5, in order, the key frame judged after fix 1. Existing
ramps only; `seed.py` stays frozen for tiles (rule code in `render` and `rib` changed).

- **1, floor:** boards, `doorway` and `passage` one ramp step down (body `cream` 2, seams and
  grain `cream` 1); the lit row is `thatch` 6 for the half step warmer. Judged after this: the
  built-ins already stood off the floor by tone, so fix 2 stayed small.
- **2, built-ins:** the `cream` 2 base strip above the dark foot of the counters, shelves, rack
  and kitchen pieces is lifted to `cream` 3; frames were already `cream` 3 to 4.
- **3, hearth:** the approved `furniture/elf/grown-hearth-0.png` is not edited. An elf set
  variant `interiors/elf/hearth-healer.png` (and `-lit`) recolours it to `stone` 1 to 4 (body 2,
  a lit left edge on each stone) with a cream mantel row across the shoulders (outline, `cream`
  4 lip, `cream` 3 body, grain marks, dark underside). The key frame uses it through `SETVAR`.
  The unlit picture's fire is only embers, as approved.
- **4, walls:** face strips one `silver` step down (body 3, board lines 2, lit 4, cap zone and
  skirting 2); the woven dado in `timber` 1 to 3. Ribs (rule) one step lighter than before (lit
  5, body 4, shade 3) so they stand on the darker wall; a 1 px `needle` 1 vine with `needle` 2
  to 4 leaf pairs winds up every rib, two in three to full height, the rest to a hashed height.
- **5, shelf runs:** `render` takes `plain(fy, x0, n)`; the key frame marks runs with shelves
  standing in front. There the arch trim rows are filled with wall boards (`no_trim`), drops
  are flat and a full height rib stands every 3 cells. `cap-top`, `arcade-sample`,
  `sample-room` and `set-sheet` re-cut from the rule with the new PNGs.
- **Measured** (median and 75th percentile grey of the 3x key frame's non void pixels, grey over
  30, the method that gives the Brimmer store 111): V4b2 187 and 203; V4d1 153 and 176. (V4c
  quoted 176 for the healer with a slightly different mask; the 75th percentile, 203, agrees.)
- **Judgement calls:** the median stops at 153, not 140: it sits on the board body, `cream` 2
  (grey 152), and the next ramp step, `cream` 1, is 102. Reaching 140 needs a darker board mix,
  which would bring back the two tone patchwork V4b1 removed. Walls (`silver` 3, 141) now sit
  just under the floor; ribs read lighter than the wall. The `stone` ramp is olive grey rather
  than warm brown, so the hearth is neutral warm, not hot; the mantel is cream, not `timber`,
  because this palette's `timber` 3 and 4 are pale grey and the review asked it to join the cream
  pieces. One look and fix round after fix 1 (the dado top was still light; one step down).
- **Remains (V4d2):** the nice fixes 6 to 10 (shelf variety, ward beds and mat, counter and stand,
  lighting cue, arch radii) and the hand draw round; then the owner's look.
- **Review images (not committed):** `art-source/build/review/v4d1-healer-3x.png`,
  `v4d1-values.png` (V4b2 and V4d1 at 1.5x; 8x crops of floor, wall face with rib and hearth,
  before over after).

### Built: V4d2 (2026-12-15)

The nice fixes 6 to 10 and the hand draw round. Existing ramps only; the PNGs in
`art-source/interiors/elf/` are the source, rule code changed only in `bays` (seed.py) and the
key frame.

- **6, shelves:** tier contents cycled between the six case pictures (a different shift per tier),
  so no two neighbours match; crowns vary (leaf, none, tied reed bundle, small planter, single
  curled leaf); a 1 px column of the tier faces is knocked out so the wall shows as a slit between
  cases instead of a double dark line (in the PNGs, as the cleaner place). Two ward cases changed
  to other pictures so the nine cases use all six.
- **7, ward beds:** new `ward-bed-b.png` (one long pillow, striped sage quilt, fold turned on the
  other side), used for two of the four beds, added to the set sheet. `reed-mat.png` has six runs
  of missing strands and a frayed right end.
- **8, counters:** door bands moved to different rows on each of the four counter pictures, the
  herbal dish on a small stand so it sits higher than the mortar, a lighter lip row and a shadow
  row under it.
- **9, lighting:** the 2 px floor shade under wall faces already exists in `render` (step down
  within 2 px of a non floor cell, V4a), so it is unchanged; added a pale lit pool under each day
  window in the key frame (cream or thatch floor pixels one step lighter, dithered edge).
- **10, arches:** `bays(n, salt)` picks bay widths 2 to 4 cells from a hash of the run, adjacent
  bays differ where the run allows; shelf runs and short runs unchanged.
- **Hand round:** the floor boards already carried hand marks; a few nail heads added to
  `board-a` and `board-d`. No even repeat left worth more marks at 8x.
- **Measured** (same method as V4d1, 3x frame): median grey 152.6 against 152.6 before, so the
  value is kept.
- **Judgement calls:** the kitchen `kcounter` doors (four in a row) were not varied (the fix names
  the waiting room counter); the mat fray removes its right outline column on some rows; azure
  quilts were tried and dropped as too bright.
- **Remains:** the owner's look at `art-source/build/review/v4d2-healer-3x.png` (and
  `v4d2-hand.png`), then the in-game wiring (V4e: sheet, picker, the ward collision rows 15 to 17
  that block the bed aisles, the `hearth-healer` variant).

## V5: the dwarf library and built-in lamp light (owner rulings 2026-12-15d)

The library (`library`, 35 by 34; note 86) is the dwarf set's first map. The outside is fine
dressed stone with a carved lintel and a lamp by the door that stays lit (note 126). Stardew's
museum was checked in the saved picture (`Stardew_Museum_Interior.png`): warm wood panelling with
a row of high windows, wood boards in the shelf hall, stone flags at a brick hearth, tile under the
displays.

1. **Walls: dressed stone, carved.** Pale dressed stone blocks, a carved band along the top, square
   pilasters every few columns. Considered: a stone base with dark oak above; wood panelling
   (Stardew).
2. **Floor: stone flags, a rug in the hall.** Square dressed flags throughout, a woven dwarf rug down
   the main hall and in the librarian's rooms. Considered: mixed zones (Stardew); dark oak boards.
3. **Light: brass lamps on the pilasters,** a big hearth in the reading corner, few windows: the
   lamp makers' showpiece. Considered: high windows (Stardew); hanging lamps over the aisles.
4. **Built-in lamps light up (all sets).** Every built-in lamp (Brimmer wall and table lamps, the
   library's pilaster lamps, later sets) swaps to its lit picture at dusk and casts a light pool and
   halo as a placed lamp does (notes 129, 131). Considered: the lit picture only; a Stardew night
   check first (not checked).

Packages: **L1** built-in lamp light (a lamp list from each map's built-ins, the lit swap and the
pool), then **V5a** the library seed and key frame, with the V4 flow after it.

### Built: V5a (2026-12-15)

- **Files:** `art-source/interiors/dwarf/seed.py` (FROZEN = False; V5b follows) writes 53 PNGs and
  `set-sheet.png` into `art-source/interiors/dwarf/` (no overwrite without `--force`);
  `keyframe_library.py` draws the whole `library.json` (35 by 34) and writes
  `art-source/build/review/v5a-library-3x.png`, a dusk variant `v5a-library-dusk-3x.png` and
  `v5a-set-8x.png` (not committed).
- **Shell:** `face-plain-0`, `-1`, `-carved` (a carved roundel with a lamp rune): pale dressed
  stone in four staggered courses with lit top arrises, a carved band along the top (a running
  key, ruling 1), a dark plinth. The square pilasters are a rule in `render`: each face run is
  cut into bays of about 3 cells, and an 8 px pilaster with a capital under the band, a sunk
  panel shaft and a stepped base stands on every bay edge and room corner (`pilaster-sample`).
  `render` returns the pilaster positions. Square rooms with a warm stone bevel rim (`cap-*`,
  `corner-out-*`).
- **Floors:** `flag-a` to `-d`, square dressed flags one a cell, mostly warm grey `wool` 3 with a
  few `stone` and pale flags, lit top left arrises, specks and a rare hairline crack. The woven
  dwarf rug on the map's rug cells (ruling 2): `rug-hall` (4 by 4, the hall), `rug-long` (5 by 2,
  Dunmar's living area), `rug-room` (3 by 2, the bedroom and the nook): deep red field, gold key
  border, lozenges, two tone weft rows. `doorway` (a worn threshold), `passage`.
- **Windows:** `window` and `window-night` (16x32), a tall round headed window in a pale dressed
  surround with lead lights and a sill; four only, in Dunmar's kitchen, living area and bedroom
  (ruling 3). The hall has none: its north face is all book cases.
- **Lamps:** `lamp`, `lamp-lit` (16x20): a brass back plate, a curled arm, a glass chimney (lit: a
  gold chimney, a pale flame and a dithered glow on the stone). The key frame hangs one on every
  inner pilaster (13), high on the face above the wall cases. `hearth`, `hearth-lit` (32x48, the
  reading nook) and `hearth-wide`, `-wide-lit` (48x48, the living area's 3 wide block): a
  mantel, a carved lintel, a brass rail and fender, a deep firebox with logs (lit: a fire).
- **Built-ins:** wall cases (16x36) `shelf-books-0`, `-1`, `shelf-scrolls`, `shelf-ledgers` and
  free standing two deep cases (16x48, an oak top then the front) `stack-books-0`, `-1` (a brass
  globe on top), `stack-scrolls`, `stack-ledgers`: dark oak, a brass cornice line, books of
  mixed heights and colours, scroll ends stacked, ledgers lying in piles. `shelf-side` (the
  nook's west run end on), `low-shelf` (the nook's book chest), the 5 wide counter (`counter-left`,
  `-mid` with a brass bell, `-mid-b` with the open lending ledger, `-right`: a pale stone slab
  over oak with brass strapped panels), `reading-table` (64x40, open books, a small lamp),
  `display-case` (a brass framed glass case of finds on a stone plinth), `kcounter`, `ksink`,
  `kstove` (an iron range), `klarder`, `pantry-shelf-0`, `-1` (jars, sacks, cheeses), and
  `stand-dwarf` (a stone plinth, a brass lectern, the catalogue).
- **Palette:** the outside's ramps only: `stone` and `limewash` for the dressed walls, pilasters
  and rim, `wool` for the flags, `siding` for oak, `gold` and `amber` for brass and fire, `cloth`
  for the rugs, the book spines from `cloth`, `azure`, `sage`, `needle`, `gold`, `amber`, `bark`,
  `wool`, `linen`, `fruit`. Night glass from `azure` 0 and 1 (section W). Median grey of the day
  key frame (lit pixels, the void left out): **130**, quartiles 68 to 149 (V4a was 187; the
  Brimmer store 111).
- **Judgement calls:** the nook's hearth stands on the free cells beside the armchair block
  (cols 3 and 4, not a fixtures block), so it is 2 wide; the living area's `HHH` block takes a 3
  wide hearth. The nook's `QQ` block takes two dwarf stone chairs, its west column run takes cases
  end on, the low block a book chest, and the stand stands on the `furn-stand` cell. The
  reading table block (`QTTTTQ`) is a 4 wide table with a stone chair at each end. The pantry's
  2 wide block is a pair of free standing pantry cases. Wall cases are 36 px tall (not the elf
  40) so the pilaster capitals and lamps show above them. Dunmar's rooms use the dwarf core set:
  stone bed, slab table, stone chairs, forge lamps, iron shelf, cave moss, rune paintings, a
  wall lamp. A human calls at the counter and a Brimmer reads in the aisle, both on the ground
  shadow. The dusk variant is a stand in for L1: every pixel one ramp step down, lamps and hearths
  lit, night glass; no light pools.
- **For the shape pass:** the free standing cases' oak tops read as slatted bars; give them a
  plank top with an end grain and a moulded edge. Book fills still repeat at 3x across 18 wall
  cases; hand place a few gaps, leaning books, a skull or globe. The lamps are small at 3x and sit
  right of the pilaster centre; make them read as brass at a glance (a bigger plate, a hanging
  chimney). The carved roundel shows as a lone arch above the cases where the shelf covers it;
  move it to faces with no cases. The `stone` 3 flags go olive next to `wool` and read as
  patches at dusk; swap them for `wool` with a different speck. The rug lozenges are regular;
  the border key could be a real woven key. The hearths' lintel key is busy; the stove and
  larder are blocks. The display finds are coloured squares. The pilaster shafts are as pale as
  the wall at the top; a shade line on the wall to the right of each would lift them.
  `seed.py` will be stale after V5b (the PNGs become the source).

### Built: V5b1 (2026-12-15)

- **Process:** `seed.py` ran once more (`--force`, nothing hand edited yet) for the changes below,
  then `FROZEN = True`: the shell PNGs are the source now. The pilaster and rim rules stay code in
  `render`. The built-ins are still seeded (V5b2).
- **Flags:** one dressed warm grey (`wool` 4, joints 2, lit top left arrises); the `stone` olive
  flags and the pale flags are gone. Variation is only specks, a worn patch of lit and dark
  flecks on half the flags, and a rare hairline crack. `doorway` and `passage` rebuilt from it.
- **Pilasters:** a two step capital (an abacus one px wider, a block with a shadow row), a pale
  outlined shaft (`limewash` 5, lit left, shaded right), neck and foot rings, and a shade line
  on the wall to the right (two columns, one dithered), so the pilaster reads on the 20 px of
  wall the cases leave.
- **Carved band:** the roundel is gone. Every face carries a second carved band under the key, a
  row of lozenges every 8 px, so the band runs continuous along the wall; `face-carved` adds two
  gold lamp runes. The lozenge cut reads a little like a ring at 8x.
- **Lamps:** `lamp`, `lamp-lit` are 16x24 and symmetric about the pilaster centre (the key frame
  places them at the pilaster column, no offset): a brass plate with a rivet, a brass cup, a
  tall outlined glass chimney under a cap and finial; lit, a warm chimney, a bright flame core and
  a dithered glow. The key frame now draws them after the cases, hanging over the case tops (the
  brass shows against dark oak).
- **Rugs:** a woven key border (6 px meander, gold on dark), lozenges that alternate large and
  small, a half row drop in the hall rug, and about 5 percent dropped or doubled weft threads.
- **Windows:** checked against the elf and human sets, unchanged (night glass is `azure` 0 and 1).
- **Key frame:** the Brimmer (`halfling-m`, curls) stands in the hall aisle at (15, 22) and the
  human at the counter, both on the review shadow. Median grey of the day frame: **130** (quartiles
  81 to 169). Images (not committed): `art-source/build/review/v5b1-library-3x.png`,
  `v5b1-library-dusk-3x.png`, `v5b1-set-8x.png`.
- **Judgement calls:** the shell changes were made in the seed once more, not by hand scripts,
  because they were whole-rule changes; no hand pass beyond that. The human and the Brimmer share
  the same red outfit layers, so they read alike at 3x (the Brimmer by curls only).
- **For V5b2 (built-ins):** the stack tops still read as slatted bars; book fills repeat across the
  18 wall cases; the hearth lintel key is busy; the stove and larder are blocks; the display
  finds are coloured squares; the case cornice could echo the new pilaster capitals.

### Built: V5b2 (2026-12-15)

- **Process:** a one-off hand script, `art-source/interiors/dwarf/hand_v5b2.py` (run once, kept
  for the record; `seed.py` stays frozen and its built-in functions are no longer the source),
  redrew the built-ins with hand placed pieces. Two looks at 8x and the key frame, one fix
  (the stove's navy iron to warm near black, a candle spilling over a case outline).
- **Wall cases and stacks:** the cornice echoes the pilaster capital (a lit abacus, a brass
  line, a stepped in block, a shadow row). Every shelf has its own plan: gaps, leaning books,
  a clasped box, upright and flat scroll tubes, a brass armillary, a candle, a globe. The four
  kinds stay apart (books, books with instruments, scroll pyramids and tubes, flat ledger piles).
  Stack tops are a solid oak top with grain flecks, a lit front edge and a brass line, with
  something lying on each (two flat books, a globe, a scroll tube, a ledger and a bell).
  Pantry shelves got the new cornice only.
- **Shelf side, low shelf:** solid slab top, varied spine ends, a book and candle on the chest.
- **Counter:** raised brass cornered panels; left a stack of flat books, mid a brass dome bell and
  quill pot, mid-b the open lending ledger with text lines and a ribbon, right a candle and a
  slip box.
- **Hearths:** a clean lintel (a framed sunk panel, one brass rune boss, studs). The firebox is
  soot, `timber` 0 and 1 (no navy), with iron dogs. Lit: flame tongues (3, or 5 in the wide
  one) in `bloom`, `gold`, `amber` steps, embers under the logs, a dithered glow on the sides.
- **Kitchen:** `kstove` has a flue pipe with a brass collar, two hot plates, an oven door with
  hinges, handle and glass, a towel rail and an ash drawer. `klarder` has two raised panel doors
  with hinges and pulls and a vent slot rail. `kcounter`, `ksink`: drawer, hinged door, pulls,
  a loaf, a brass tap with spout.
- **Display case:** finds on a red cloth with folds: a faceted gem, a painted pottery shard, a
  coin and an ammonite fossil.
- **`stand-dwarf`:** brass band and lamp rune on the stone plinth, brass collar, text lines on
  the catalogue.
- **Median grey** of the day key frame: **130** (quartiles 68 to 169), unchanged from V5b1.
  Images (not committed): `v5b2-library-3x.png`, `v5b2-library-dusk-3x.png`, `v5b2-set-8x.png`
  in `art-source/build/review/`; `set-sheet.png` regenerated.
- **Left for the review:** only four wall case pictures exist, so the 18 cases still repeat at
  the picture level (more variants need map and key frame changes); the pantry shelves repeat
  their two pictures; `reading-table` was not touched (its top still has board lines); the stove
  is dark at 3x and its oven glass is small.

### Review: V5c (2026-12-15)

Read at 3x (rooms cropped) and 8x (`v5b2-set-8x.png`, the case row) against the V5 rulings, the elf
healer key frame (`v4d2-healer-3x.png`) and the V4c review. Review only, nothing edited. Measured
on the day key frame (non void pixels, grey over 30): median grey **132**, quartiles 93 to 166;
38 percent of pixels above 150, 25 percent below 90 (the cases). The V5 tiles themselves: `flag-a`
median 166, `face-plain-0` 146, case interiors about 40. The healer was 153 after V4d1.

**Verdict: right ideas, wrong value balance.** The set does read as the rulings (dressed stone
with a carved band, pilasters with brass lamps, flags with a woven rug, a big hearth, four
windows) and it is clearly its own set: a dwarf lamp makers' hall, stone and brass and deep red,
nothing like the elf grown cream house or the Brimmer timber. Piece shapes are good (hearth,
display case, stand, counter, case cornices, the rug key). The trouble is the value split, which
is the V4c lesson again: the median looks fine (132) only because two extremes average out. The
floor is the pale 166 over about half the picture, the walls sit at 146 right beside it, and the
cases are a near black maroon mass (about 40) with 18 wall cases in one row. Nothing sits in the
middle, so the room reads as pale grey plane plus dark blocks.

1. **Must: floor two ramp steps darker, a touch warmer.** `flag-a` to `-d` body from `wool` 4 to
   `wool` 3 (joints and specks one step down with it), target flag median near 135 and frame
   median near 120. Today the flags are the palest large area and are flat (one tone, scattered
   specks, no flag to flag difference at 3x); the dusk frame shows the same plane with a mauve
   cast. Keep the lit top left arrises, which are what makes the flags read as dressed stone.
2. **Must: walls off the floor.** Wall faces (146) are within 20 of the floor, so the north runs
   and the lit pilasters only separate by outline. Drop `face-plain-0`, `-1`, `-carved` one step
   (body about 120, keep the lit arrises and the carved band at its present value so it still
   catches light) and keep the pilaster shafts at `limewash` 5 so they stand off the wall. After
   fix 1 the order floor, wall, pilaster should be dark, mid, light.
3. **Must: case interiors lighter and warmer.** The backing is near black maroon in all 18 wall
   cases, 12 free stacks and both pantry cases; they read as one dark band across the whole hall.
   Lift the back panel two steps (about 60 to 75 grey, `bark` or `amber` dark, not maroon) and
   keep the books bright against it. The oak frame and cornice already read well; only the void
   behind the books is too heavy. This also stops the hall from looking like a shelf wall cut
   from the floor plan.
4. **Must: the lamps read as glass, not brass.** At 3x the pilaster lamps are a pale blue white
   tube on a thin gold foot; the brass plate and arm (ruling 3, brass lamps) are small and the
   tube dominates. Make the chimney a warmer clear (`linen` or pale `amber` tint) with a clear
   brass plate (4 px wider, a lit left edge), so the day picture says brass lamp. Lit version is
   good (flame core, gold chimney) and needs no change beyond the plate.
5. **Must: dusk is only a ramp shift, so L1 needs a real light pool.** The V5a dusk stand in
   darkens everything one step, which leaves the stone `table` (the palest object in the room),
   the rugs and the kitchen oak as bright as by day. In the game the lit swap and the pool do
   this; check at L1 that the pool takes the floor and wall toward warm gold near each lamp and
   leaves the cases dark. For the picture: the lit lamp glow on the wall is a 2 px dither either
   side of the chimney, small beside a 16 px lamp; widen it to about 3 px on each side with a
   gold wash on the pilaster shaft and the band above it.
6. **Nice: free stack tops.** The 12 stack tops cycle four prop pictures (two flat books, globe,
   scroll tube, ledger with bell), so in the left block of six the same three props alternate
   twice and the right block repeats the first four. Add two more top variants (a candle on a
   lit ledger, a skull or a plain empty slab) and place them off the pattern so no two touching
   tops match and the six block does not repeat after three.
7. **Nice: 18 wall cases from 4 pictures.** The V5b2 hand work made each picture good, but the
   long north run still shows the same pair of frames about every fifth case (the plain white
   ledger boxes and the armillary one are the memorable ones). Add two or three more case
   pictures (one half empty with a ladder rail, one all scrolls, one with a closed door) and a
   cornice gap or a 1 px wall slit between cases as V4d2 did for the elf.
8. **Nice: the Brimmer and the human look alike.** Both stand in the same red coat; at 3x the
   Brimmer (curls, in the hall aisle) is the same height as the human at the counter, so the
   scale test the ruling asks for does not show. Put the Brimmer on a tint other than red (sage or
   azure, as in the Brimmer reviews) and check in the review that it stands a head shorter. Scale
   against the pieces is fine: cases and counter are a head above a person, the counter is chest
   high, chairs and beds suit both.
9. **Nice: the living area hearth is a black slot.** The 48 wide hearth is the biggest dark shape
   in the picture, and unlit its firebox is almost the same as the case backing. Lift the firebox
   back wall to a dark brick (about 50 to 60 grey, `stone` 1 with a mortar course) and keep the
   fire as the warm accent; the lit picture is good. The nook hearth (32 wide) is fine.
10. **Nice: slab table and stone chairs.** The kitchen slab table is the lightest large piece
    and has the faintest outline; give it a one step darker slab (about `stone` 3) and a lit top
    lip, so it stands off the flags. The two chairs per table read as one stone block; add a
    brass or leather seat cushion on one chair of each pair.
11. **Nice: rugs.** Good and clearly dwarf (key border, alternating lozenges). The hall rug
    (4 by 4) and the other rugs are the only red in the room, so they carry the colour; keep.
    One more small rug or a runner along the north case run would tie the colour into the wall
    side; optional.
12. **Pixel quality.** No banding, no script look: the case spines, rug, hearth flames, ledger
    text and cornice are hand placed and varied. Spots to fix: the stove and the larder at the
    west end of the kitchen still read as dark rectangles at 3x (dark iron and dark red against
    dark red counters; lift the larder doors one step and give the stove a lit left edge); the
    carved lozenge row on the wall faces looks like a chain of rings at 3x (an even rhythm), so
    break it with two plain lozenges per face run; flag specks are all the same 1 px, so add a
    few 2 px chips and one lit flake per cell group.

**For L1, where the built-in lights sit** (approximate tiles, column and row of the 35 by 34 map):
13 pilaster lamps (`lamp`, `lamp-lit`, 16 by 24): the high north run of the hall at the top of the
wall cases (about 6 across), the two kitchen and storeroom runs (2 and 2 in the upper west
rooms), the north wall of the living area (3, one each side of the wide hearth and one over it),
the bedroom (1) and the north cell at the top of the narrow tower (1). Two hearths: the wide one
(`hearth-wide`, `-wide-lit`, 48 by 48) on the living area's north wall about cols 20 to 22, rows
9 to 11, and the nook hearth (`hearth`, `-lit`, 32 by 48) on the west nook's north wall about
cols 3 to 4, rows 19 to 20. Also lamp like but outside the L1 list: the two iron floor lanterns
in the living area (about col 19 row 12 and col 28 row 9), the wall lamp in the bedroom (about
col 31 row 6), the small lamp on the reading table (art `reading-table`) and the table lamp on
the counter end stand (`stand-dwarf`). Windows (4, `window`, `-night`) are light sources too:
kitchen (1), living area north wall (2), bedroom (1). L1 should key the swap and the pool off the
map's built-in names (`lamp`, `hearth*`, `window`) and set the pool radius to about 3 cells for
a pilaster lamp, 5 for a hearth.

Order: 1, then 2 and 3 together judged on the next key frame (fix 1 changes what they need), then
4 and 5, then the nice fixes and the hand round.

### Built: V5d1 (2026-12-15)

The value pass: V5c fixes 1, 2, 3, 4 (plate and glow only), 9, 10 and 12, with hand marks. Pure
value shifts were small palette remaps on the PNGs; every changed piece then got hand placed
marks. `seed.py` stays frozen (no `render` change was needed: the pilaster rule already draws
`limewash` 4 and 5 over any face). `hand_v5b2.py` was not rerun. Greys below are in the key
frame's `home` palette.

- **1, flags:** `flag-a` to `-d` one `wool` step down (body 3, shade 2), lit top left arrises
  kept at `wool` 4, joints to warm `stone` 1 (no mauve grid). Each block got its own hand marks:
  two foot polished hollows (loose lit flecks with a dark far lip), two dark stains, one
  knocked arris chip, one hairline crack (lit only at two points), 2 px chips with a lit lower
  lip, a lit flake per block, some specks warm `cream` 1, a 2 px warm catch on two arrises.
  `doorway` (threshold `stone` 3) and `passage` (one step under the flags) moved with them.
- **2, walls:** courses one step down and shaped: each course is a lit top arris (`stone` 4), three
  lit rows (`stone` 3) and two shaded rows (`stone` 2) with a hand broken edge (teeth and pits),
  joints `stone` 1, plinth `stone` 1. The carved band and the pilasters are unchanged, so the
  band and the pilasters are the lightest parts of the wall. The lozenge row: `face-plain-0`
  has a sunk plain diamond in place of its first ring, `face-plain-1` a small drilled boss in
  place of its second, so a run reads ring, boss, diamond, ring and repeats every 32 px, not 8.
  Chips, mica glints and a tooling score per face.
- **3, case backs:** the void behind the books in the 4 wall cases, 4 stacks, `shelf-side`,
  `low-shelf` and both pantry cases is `bark` 3 (76), with `bark` 2 under each shelf board; the
  shadow rows under cornices stay dark. Hand marks: `amber` 1 grain flecks, a board seam and a
  chipped lit side post per case, all in different places.
- **4, lamps:** `lamp` chimney is warm clear (`linen` 3 lit edge, `cream` 3 body, `cream` 2 shade,
  a `linen` 4 glint); the brass plate is 10 px (was 6), lit left edge, two rivets and a boss.
  `lamp-lit` takes the same plate and a glow dither to 3 px each side, densest at the chimney.
- **9, hearths:** both fireboxes (wide and nook) are dark brick: 6 px bricks in `cream` 0,
  `stone` 1 and a few `bark` 3, darker mortar, soot at the top fading into the brick, short soot
  licks. Firebox median 53. Lit pictures untouched.
- **10, slab table:** the approved `furniture/dwarf/slab-table-0.png` is not edited; an interior set
  variant `interiors/dwarf/slab-table-library.png` (top `stone` 3, was 4; slab joints `stone` 4; the
  front lip kept `silver` 5; a chip and a cup ring) is used by the key frame through a new
  `SETVAR` (as V4d1 did for the healer hearth). Slab top median 149 (was 193). Whether the game
  uses the variant or the core piece changes is the owner's call.
- **12, kitchen:** `kstove` body and panels one step up (`stone` 2 body, `stone` 3 panels), a lit
  left edge, a glint on the oven glass and the rail; `klarder` doors one step up, a lit corner and
  a scuff on each. Stove median 99, larder 84.
- **Measured** (3x day key frame): non void median **103** (quartiles 53 to 134); with the V5c mask
  (grey over 30) **130** (quartiles 84 to 134; V5c 132, 93 to 166). Flags 134, wall courses mean
  118, case interiors 76 (were about 18 in `home`), firebox 53.
- **Judgement calls:** the 120 frame target and the 135 flag target cannot both hold: the flags
  are about half the picture, so the median sits on the flag body, and the next `wool` step (99)
  would make the floor darker than the wall. The value spread is the gain: the upper quartile
  fell from 166 to 134 and the 90 to 150 band is now the largest. The face rows were remapped
  inside the PNGs (no seed change). `pilaster-sample`, `sample-room` and `set-sheet` were re-cut
  from the rule; the cap and corner pieces did not change.
- **Left for V5d2:** fixes 6 (stack top variants), 7 (more wall case pictures, a gap between
  cases), 8 (the Brimmer's tint and scale), 11 (an optional runner), the chair cushions from 10, the
  pilaster shaft and band gold wash from 5; light pools are L1.
- **Review images (not committed):** `art-source/build/review/v5d1-library-3x.png`,
  `v5d1-library-dusk-3x.png`, `v5d1-set-8x.png`.

### Built: V5d2 (2026-12-15)

Variety and the hand round. Marks are placed by hand in `interiors/dwarf/hand_v5d2.py` (explicit
coordinates, steps `floor`, `cases`, `runner`); `seed.py` stays frozen (only a sheet row was added
so `--sheet` and the key frame load the new pictures); `hand_v5b2.py` was not rerun.

- **A, floor calm:** each flag block keeps one hairline crack (one flag in nine) and one softly
  polished flag (lit flecks only, a third of them taken out, no dark lip); the other seven flags
  are wiped to the `wool` 3 body and carry 0 to 2 hand placed specks. Stains and interior chips are
  gone; the arrises, joints, arris chips and warm catches are kept. `doorway` (one lit and one dark
  speck under the threshold) and `passage` (one of each, a step under) match.
- **B, stack tops:** `stack-candle` (a ledger and a brass candlestick) and `stack-slab` (an empty
  slab with an inkpot and a quill); their fronts are mirrored compartments. The 16 stacks are placed
  by hand (`STACK22`, `STACK26`): no two touching tops match and neither block of six repeats.
- **C, wall cases:** `shelf-mixed`, `shelf-half` (a near empty middle shelf, a lying pair and one
  leaning book) and `shelf-door` (a closed oak cupboard below, two leaves, brass knobs), composed
  from the drawn compartments plus new marks. The 18 north cases are placed by hand (`HALLW`) from
  seven pictures, no two neighbours alike, the box and armillary cases kept apart. The wall slit
  was not added: the cases already part by a 2 px dark joint and their cornice breaks.
- **D, the Brimmer:** coat recoloured red to `sage` step for step (`sage_coat`), moved to stand
  beside the human at the counter. Measured: the Brimmer is 30 px to the human's 31 (body top 9 px
  against 6), so not a head shorter; that is the approved people art (`art/people/halfling-m`),
  not the key frame, and is left for the owner (note 130 asks about 30 px).
- **E, cushions:** `interiors/dwarf/stone-chair-cushion.png`, a leather cushion with a brass
  button on the approved chair (not edited), used on one chair of each pair through `SETVAR`
  (`stone-chair+cushion`).
- **F, runner:** `rug-runner` (192 by 14, cut from `rug-long`'s border and lozenge row) in the
  aisle under the north case run; kept, it carries the red to the wall side.
- **G, dusk gold wash:** a gold dither on the pilaster shaft and carved band by each lit lamp, dense
  at the chimney and thinning out, `limewash` and `stone` pixels only, not into the cap. The pool
  is still L1.
- **Measured** (3x day key frame): non void median **106** (quartiles 53 to 134); V5c mask
  (grey over 30) **130** (quartiles 84 to 134), as V5d1.
- **For the owner's look:** the calmer floor, the case and stack variety, the runner (keep or
  drop), the cushion colour, and the Brimmer height (people art).
- **Review images (not committed):** `art-source/build/review/v5d2-library-3x.png`,
  `v5d2-library-dusk-3x.png`, `v5d2-set-8x.png`.

### Built: L1 (2026-12-15)

Built-in lamps light up (V5 ruling 4). Lamps are found by data: a set in
`src/content/interior-rooms.json` has an optional `lamps` map of built-in picture name to the
furniture id whose `light` radius it casts (the Brimmer set lists `brimmer-wall-lamp-0` and
`brimmer-table-lamp-0`), so the dwarf library joins by adding its set entry only. `lampBuiltins`
(`src/core/interior-rooms.ts`) returns them from a plan; the radius is the matching furniture
piece's (2 for the wall lamp, 6 for the table lamp), 3 if it has none. `lightLayer` adds one
`onlyAtNight` glow per lamp on a rooms map, centred at the foot row minus the lift in tiles.
The scene (`drawRoomLamps` in `farm-draw.ts`) lays the `<picture>-lit` image over the plain one
whenever lamps are on (always indoors), redrawn on the existing lamp change. Maps covered: every
map in `interior-rooms.json` (the Brimmer village interiors). Hearths stay by hand. Missing lit
art: `brimmer-table-lamp-0-lit` is drawn in `seed_table_lamp.py` but not in the placed or
interior sheets, so table lamps glow without a lit picture until it is exported. Look:
`art-source/build/review/l1-lamps.png` (general store, 12:00 and 21:00 winter; script
`scripts/playtest/l1-look.mjs`).

### Owner's look: V4d2 and V5d2 approved (2026-12-15f)

The owner approved the healer (`v4d2-healer-3x.png`) and the library (`v5d2-library-3x.png`, dusk)
as drawn: the runner and the cushions stay, the Brimmer height stays as the people art sets it.
Next: V4e and V5e, each set in game with its `lamps` entry, then V6.

### Built: V4e (2026-12-15)

The healer in game, in the elf set (rulings 1 to 4 unchanged).

- **Sheet:** `export.py` `elf()` packs the frozen `elf/*.png` as `int-elf-*` into
  `art/interiors/interior-elf-16x16` (60 cells: face rows, board ninths, doorway, passage, the
  eight named rim pieces, `rim`, `void`), `-16x32`, `-16x48`, `-32x48`, `-32x32`, `-48x32` and
  `-64x16`, tall pieces on the cell's foot. The rim swatch holds the silver rim classes, void, then
  the rib vine greens (needle 1 to 4). `hearth-healer` and `-lit`, the window and its night
  picture and the elf core set pieces the key frame places (`furniture/elf/<id>-0.png`, lit lamps
  too) are packed as they are; no picture was cut or changed.
- **Picker:** an `elf` set (one look `e`, `floorMix: "weighted"`, the key frame's block hash) and a
  `healer` plan (one room, the key frame's face strips, its built-ins, mats, rugs, wall pieces and
  furniture in the key frame's draw order). `interior-rooms.ts` ports the arcade of `render` whole:
  `bays`, `arch_drop`, the arch shift (`vaultRuns` takes the shift and `noTrim`), shelf runs with
  no trim and a rib every 3 cells (`arcade.shelves` prefixes), and `rib` (knots, vines, leaves) as
  a per pixel `rib` layer drawn like the rim rule. Python's half to even rounding is ported
  (`pyRound`). The Brimmer path is unchanged (its test passes).
- **Measured:** the healer's rim, arch tops and ribs equal the key frame in all 292 rule cells
  (`tests/fixtures/elf-healer-rims.json`, made by `elf/rims_fixture.py`).
- **Lamps:** `lamps` maps `elf-wall-lamp-0`, `moonpetal-lamp-0` and `hearth-healer` (to
  `grown-hearth`, radius 4), so the hearth glows and shows its lit picture whenever lamps are on.
- **Collision:** the ward's upper beds and screen are drawn at rows 16 and 17, so rows 15 to 17
  stay solid (the bed aisles blocked) and the old stretched blocks at rows 18 and 19 are open. The
  lower beds and screen moved to where they are drawn (13 and 14, 17, 19 and 20), the 1 wide gap
  at 18 blocked; fixture tiles follow. Every door, the counter and both private rooms stay
  reachable, no new narrow aisle.
- **Judgement calls:** window benches are no longer taken for windows (no day patch); the hearth is
  always lit indoors as a built-in lamp, not by hand; the key frame's day pools under windows are
  the game's own window patches.
- **Remains:** the owner's look at `art-source/build/review/v4e-healer-game.png`; V5e (library).

### Built: V5e (2026-12-15)

The library in game, in the dwarf set (rulings 1 to 4 and the V5d2 art unchanged).

- **Sheet:** `export.py` `dwarf()` packs the frozen `dwarf/*.png` as `int-dwarf-*`: `interior-dwarf-16x16`
  (face rows, `<face>-dn-<row>`, flag ninths, doorway, passage, eight named rim pieces, `rim`, `void`)
  and 13 sheets by size (lamps, cases, stacks, hearths, rugs, runner, counter, display, table, kitchen,
  stand, the core set pieces the key frame places). No picture changed.
- **Picker:** a `dwarf` set (look `d`, weighted flags) and a `library` plan, built-ins in the key
  frame's draw order (rugs, wall pieces, standing pieces by foot, 13 pilaster lamps last), `HALLW`,
  `STACK22`, `STACK26` as placed. `interior-rooms.ts` ports the pilasters (`pilastersOf`) as rim
  swatch columns; the shade they throw is drawn from `-dn-` cells (the face one ramp step down).
  `tests/interior-dwarf.test.ts`: all 730 rule cells equal the key frame
  (`dwarf/rims_fixture.py`), the lamps sit on its pilasters.
- **Marks:** floor specks and cracks are baked in the flag cells and come through. The dusk gold wash
  is not drawn (per pixel ramp swaps at night would be a new system); the L1 pool and halo stand in.
- **Lamps:** `lamp`, `dwarf-wall-lamp-0` radius 2, `forge-lamp-0` 6, both hearths `stone-hearth-screen` 4.
- **Collision:** the nook hearth, bedroom shelf, forge lamp and two moss plants were walk through; now
  blocked, with the 1 wide pockets in front of the shelf and east plant. Doors, markers and the counter
  stay reachable, no narrow aisle.
- **Look:** `art-source/build/review/v5e-library-game.png`. Judgement calls: lamps lit by day indoors
  (built-in lamp rule); chairs at half tiles beside tables stay walk through.

## V6: kingdom stone, the Outpost and the hall (owner rulings 2026-12-16)

The kingdom stone set covers the Outpost post room (`outpost`, 18 by 24), the steward's rooms
(`outpost-rooms`, 19 by 21) and the hall (`hall`, 48 by 25; note 40). The outsides (note 126) are
rough, weathered, irregular big blocks with tall round arches, a hipped slate roof and road-folk
doors (58 px at the hall, 46 at the Outpost, 25 for a Brimmer door). Stardew was checked in the saved
pictures (`Adventurer's_Guild_Interior.png`, `Restored_community_centre.png`): wood wainscot with
wallpaper or boards above, plank floors, stone only in an attic or the boiler room, and every
restored Community Center side room in its own wallpaper and floor.

1. **Walls: rough stone with arches.** The outside's big irregular weathered blocks carried
   inside, a tall round-arched recess every few columns, an oak plate along the top. Large in scale
   against a Brimmer. Considered: a stone base with limewashed plaster above; wood panels
   (Stardew).
2. **Floor: big worn flags.** Large worn flagstones everywhere, bigger and less exact than the
   library's dwarf flags, with woven runners and rush mats where people sit or wait. Considered:
   flags with oak boards in the lived-in rooms; planks with a floor per side room (Stardew).
3. **Hall rooms: stone, own floor and hangings.** The kingdom stone shell runs through the hall;
   each restored room gets its own floor and wall hangings (banner colour, tapestry) for its use,
   plus its built-ins, so each restoration reads as a new room in one building. Considered: an own
   covering per room (Stardew); one look with built-ins only.
4. **The steward's rooms: a Brimmer home in stone.** Kingdom stone outer walls, Brimmer timber and
   plaster partitions inside, Cuthbert's Brimmer core set (note 130). A small home fitted into a
   building too big for him. Considered: the station shell with a covering in his bedroom only
   (Stardew, Pierre's); the full burrow look (ruling 3).

Still by the general rulings: 3 row top walls (note 133), windows where the outside shows them with
night pictures (section W), built-in lamps light up (V5 ruling 4), the hall's ruined and restored
layers on one footprint (note 40 decisions 3 and 6). Claude's call, open to the owner's look: a
ruined room is dim with vines, holes, cobwebs and bare walls (note 40), and where the outside's roof
has fallen a shaft of daylight comes through.

Packages, split as the V4e and V5e lesson says (about 100k each): **V6a** references and the seed
of the shell and the Outpost built-ins (counter, pigeonholes, notice walls, the news board) with the
Outpost key frame; **V6b** shape pass; **V6c** independent review; **V6d** fixes and the hand draw
round; the owner's look (a human and a Brimmer, ground shadows). Then the steward's rooms, then the
hall (restored key frame first, then ruined), each in game as sheet and plan, then picker.

### Built: V6a (2026-12-16)

- **Files:** `art-source/interiors/kingdom/seed.py` (FROZEN = False; V6b follows) writes 38 PNGs and
  `set-sheet.png` into `art-source/interiors/kingdom/` (no overwrite without `--force`);
  `keyframe_outpost.py` draws the whole `outpost.json` (18 by 24) and writes
  `art-source/build/review/v6a-outpost-3x.png` and `v6a-set-8x.png` (not committed).
- **Shell:** `face-plain-0` to `-2`: three courses of big rough blocks with irregular, wobbly joints
  that do not line up, mixed tones, chips and cracks, under an oak plate (lip, lit board, nails).
  `face-arch-l`, `-r` are one 32 px tall round-arched recess cut in two (voussoir ring, pale
  lit reveal, sill), used in pairs on the north faces; `face-window` has pale quoins; `door-rooms`
  (32x48) is the internal top wall door in an arch with oak leaves and iron straps. No pilasters
  (the arches are the rhythm). Rims and corners come from the dwarf `render` with the pilaster rule off.
- **Floors:** `flag-a` to `-d`: four irregular layouts of big slabs (one is 2 by 2 cells, others
  1 by 3 and 2 by 1.5), wobbly joints, chipped corners, dithered worn polish, cracks. `rug-runner`
  (96x32, the 6 by 2 runner cells: red field, cream and gold stripes, fringe) and `mat-rush` (64x24,
  herringbone `thatch`) under each bench. `doorway`, `passage`.
- **Windows:** `window`, `window-night` are the dwarf's round headed window reused (the outside has
  two small plain ones); one on each side face (tiles 2 and 15) above the notice walls.
- **Lamps:** `lamp`, `lamp-lit` reuse the dwarf brass lamp; four hang on the stone beside the door
  and by the windows; the lit picture is for V5 ruling 4.
- **Built-ins:** `counter-outpost` (96x32: scale, bell, ledger, parcel), `pigeonholes` (64x32, two),
  `crates-a`, `-b` (32x32), `notice-wall` (48x32), `board-news` and `board-orders` (24x32, side by
  side, note 57), `notice-side` (16x32, three on the west wall), `bench` (64x28, two),
  `display-trader` (32x40). No hearth: no fixtures block fits one.
- **Palette:** the outside's ramps only: `stone` and `limewash` for walls and arches, `wool` for flags,
  `siding` for oak (as the dwarf set), `gold`, `cloth`, `cream`, `thatch`, `bark`. Median grey of the
  day key frame (lit pixels, the void left out): **134**, quartiles 84 to 169 (V5a was 130).
- **Judgement calls:** the arches stand on the north faces beside the door; the pigeonholes (32 tall)
  leave the arch heads showing. Windows sit on the side faces because the north faces are mostly
  covered. A human stands at the counter, a Brimmer in the lobby (the default red coat), both on the
  ground shadow.
- **For the shape pass:** the plain faces read as pale regular bricks with dash like cracks; make the
  blocks bigger, rougher and darker with hand placed chips. The recess is small and its inner shade
  is flat; give it depth and a taller head. `face-window` is dark and odd beside the others. The
  flags repeat on a 48 px grid and the polish dither is mechanical. The reused window and lamp are
  dwarf looks; the lamps stand on the stone as small glass tubes. The bench reads thin and the
  runner is busy; the notice boards are plain squares.

### Built: V6b1 (2026-12-16)

- **Process:** `seed.py` ran once more (`--force`) for the whole-rule changes below, then
  `FROZEN = True`: the shell PNGs are the source now. The built-ins are still seeded (V6b2).
- **Faces:** `face-plain-0` to `-2`, `face-window` are darker warm grey rough blocks (`stone` 2 and
  3) in three courses with joints that never line up between courses, a ragged lit arris, nibbled
  corners, pitted hollows, a few stains and cracks (no brick regularity). `face-window` is now plain.
- **Arches:** one 48 px arch cut in three (`face-arch-l`, `-m`, `-r`; the old `-r` is the right
  third): springing mid face, crown just under the oak plate, a dressed voussoir ring in alternate
  tones with radial joints, a deep shaded inside (lit left reveal, dark head and back, a sill).
  The key frame sets one at tiles 4 to 6 and 11 to 13. The pigeonholes (V6b2) still hide the lower
  face, so only the head and the spring show above them.
- **Windows and lamps:** `window`, `window-night` are kingdom ones: a round headed rough stone
  surround, a deep reveal, an iron upright and two cross bars; night glass `azure` 0 and 1.
  `lamp`, `lamp-lit` are a wrought iron wall lamp (riveted plate, scrolled arm, brace, a caged
  lantern with horn panes; lit: a warm flame and a dithered glow). The key frame flips the lamps
  right of the door so the arm points away from it.
- **Flags:** four layouts, each with a 32 by 32 slab in a different place; wobbly joints, nibbled
  corners, ragged arrises, a hand placed worn hollow on big slabs, no regular dither. The key frame
  shifts each band of 3 cell rows by one cell (a running bond) so no 48 px grid shows; the game
  floor lookup must do the same.
- **Runner:** a plain road runner: a tan weft field, a sage woven border, a cream line, cream
  fringe, a few worn threads. `mat-rush` unchanged.
- **Key frame:** the Brimmer is in a sage coat (as V5c) with `hair-short`, not the curls; the
  sprite is 3 px shorter than the human (the art's own body height), not a full head. Median grey of
  the day frame: **134** (quartiles 84 to 153). Images (not committed):
  `art-source/build/review/v6b1-outpost-3x.png`, `v6b1-set-8x.png`.
- **Judgement calls:** the chip and stain rules are seeded, not hand placed; the lantern horn is
  tan, not glass.
- **For V6b2 (built-ins):** the counter, pigeonholes, crates, boards, bench and trader display are
  still the V6a seeds; pigeonholes hide most of the arch; the bench reads thin; the boards are plain
  squares; the lit lamp is not yet drawn in the key frame.

### Built: V6b2 (2026-12-16)

- **Process:** a one-off hand script, `art-source/interiors/kingdom/hand_v6b2.py` (run once, kept for
  the record), redrew the built-ins by hand placed pieces; the PNGs are the source now (the seed
  refuses to overwrite them). One look at the key frame and the set, no fix round.
- **Arches:** `pigeonholes` (64x48, the right one is `pigeonholes-r`, its mirror) is a case set inside
  the arch opening: its top steps along the arch head with the dark recess showing around it, so
  the voussoir ring frames it from crown to jamb. A boss on the head, 3 by 4 cubbies (the top row
  only in the middle). The stone beside the arch carries a low parcel shelf.
- **Counter:** heavy oak slab (overhang, grain, lit edge) on rough stone piers and a stone plinth,
  iron strapped oak planks between; a scale, brass bell, open ledger, quill pot, two parcels.
- **Benches:** heavy oak settles: solid ends with finials, a high back of three raised panels, a deep
  seat and apron.
- **Boards:** news has a shingled hood, a weathered oak frame, a broadsheet and sheets of other
  sizes; orders has a darker frame, a carved gold header and four sealed slips. The notice walls pin
  sheets of mixed size and tone on a random, not a grid, placement.
- **Crates:** `crates-a` (a sack, a crate with a rope and a label, a sealed parcel), `-b` (a
  stencilled crate, a roped crate, a sack, a letter box). **Trader display:** a chalk slate of seven
  days with the market day underlined in gold, goods on a cloth table.
- **Flags:** the worn hollows keep their seed draws but lose the outline: a few darker flecks and a
  lit lower rim only (nothing else in the flags moved).
- **Dusk:** `keyframe_outpost.py` also writes a dusk variant (one ramp step down, `lamp-lit`, `window-night`).
- **Median grey** of the day key frame: **134** (quartiles 89 to 149). Images (not committed):
  `v6b2-outpost-3x.png`, `v6b2-outpost-dusk-3x.png`, `v6b2-set-8x.png` in `art-source/build/review/`.
- **For V6c (independent review):** the sacks and parcels share one brown and repeat; the counter
  base is busy with straps at 3x and the ledger is small; the chalk slate is hard to read as days;
  the dusk glow of the lamps does not light the stone near it; the second case is a mirror;
  the notice walls are random, not hand composed.

### Review: V6c (2026-12-16)

Read the three V6b2 pictures (day and dusk at 3x, rooms cropped; the counter and the east wall
pieces at 12x) against the four V6 rulings, the dwarf library (`v5d2-library-3x.png`), the elf healer
(`v4d2-healer-3x.png`) and the outside (`outpost.png` at 4x). Review only, nothing edited. Measured
on the non void pixels (grey over 30): day median **132**, quartiles 96 to 146, 24 percent above 150
and 24 percent below 90; dusk median **100**, quartiles 51 to 122, 3 percent above 150, 42 percent
below 90. For comparison the library is 112 (74 to 132) and the healer 147 (98 to 166).

**Verdict: the best balanced of the three sets, readable and its own; weak where it should be
heavy, and the mirrored and repeated props show.** The value split is sound (flags mid, pieces
dark oak and maroon, arches and lamps bright), the arched pigeonholes, counter, settles, boards,
lamps and windows all read at 3x, and it is clearly not the dwarf (no brass, no carved band, no
pilasters) nor the elf (grown cream) nor Brimmer timber. Two rulings are only half met: the big
rough stone is visible only in two thin 3 row strips, and the Outpost has no hearth or warm
fitting, so the room is cool grey. Scale of the arches is right (a head above a person).

1. **Must: the flags carry a grey mauve cast and one tone.** About 60 percent of the picture is
   flag at about 130 to 150, pale slabs mixed with darker ones, and at dusk it stays the same
   dull mauve plane. Warm it (move `wool` flags toward `siding` or `thatch` tan, a step less
   violet) and add a rare dark slab or two so the floor does not read as one wash. Keep the lit
   arrises. The runner (tan with a sage border) and the rush mats are close to the flag value;
   darken the runner field one step or give it the cloth red of the outside's banner so it reads
   as a woven runner and not a brown panel.
2. **Must: crate and parcel clusters are one picture three times.** Left of the counter, right of
   the counter and by the east boards are the same stack (sack, strapped crate, sealed parcel,
   same brown, same label chip), mirrored or shifted. Draw two more groups with other colours
   (grey sacking, a pale deal crate, a barrel, a coil of rope) and place them off the pattern;
   the counter-top parcel can stay.
3. **Must: the dusk lamps do not light anything.** The lit lamp is a bright cage but the stone,
   floor and boards beside it are the day values one step down. That is the V5c finding (point 5)
   again. Check at L1 that a pool exists; for the picture, add a 3 px warm gold wash on the wall
   face and the board next to each lamp so the frame shows the intent.
4. **Should: the big rough stone barely shows.** The outside is pale, neat coursed blocks, and the
   inside strips are darker and rougher but only three rows tall and half covered by the arches,
   pigeonholes and boards. Keep the arches, but let the side wall faces (tiles 2 and 15) show more
   block (move one notice wall off them) and lift the face value slightly toward the outside so
   the two read as one building (face body about 125 against the flags about 140).
5. **Should: the trader's slate reads as a rack of ticks, not days.** Seven white tabs over seven
   short bars; at 3x it looks like a coat rack. Draw seven day letters or seven different short
   chalk marks (tally, dot, cross), a taller gold underline for market day, and a heavier frame.
6. **Should: the orders board is four identical slips.** The four sealed slips (white, maroon
   corner) are one picture. Vary size, tone and seal (one folded, one red wax, one wrapped in
   string) and give the carved gold header a visible word shape.
7. **Should: the Brimmer and the human look alike.** Same hair, face and build; the Brimmer is only
   3 px shorter, and both are the same red family. At 3x the scale test does not show. Make the
   Brimmer visibly smaller in the review (a head shorter, as the Brimmer reviews showed) and keep
   its coat sage or azure; give the human a different hair colour.
8. **Should: the counter front is busy.** Four straps over small planks read as a grille at 3x
   and the two plank locks look like holes. Reduce to two straps, wider planks, one lock.
9. **Nice: the second pigeonhole case is a mirror and the shelves beside it are copies.** Change
   the stock (different cubby fill, a skipped cubby) and swap one parcel shelf for a drawer unit.
10. **Nice: the east pair, the 24 px news board and the orders board, touch with no gap and share
    a maroon outline.** Leave 2 px between them or give the news board an oak frame colour closer
    to the settles.
11. **Nice: flags still show a visible 5 slab pattern** (the same pale slab by the door and by the
    counter). Shift the layout choice by band so no two neighbours match.

### Built: V6d1 (2026-12-16)

One hand script, `art-source/interiors/kingdom/hand_v6d1.py` (run once; the PNGs are the source),
and the key frame (`keyframe_outpost.py`) now writes `v6d1-*` images (not committed). Median grey:
day **142** (quartiles 84 to 149), dusk **99** (53 to 99).

- **Must 1 fixed:** flags moved from mauve `wool` to warm grey `stone` and tan `cream`; a dark slab
  in flag-b and flag-d; the runner field is `cloth` red (sage border kept).
- **Must 2 fixed:** `crates-a` (barrel, two pale deal crates, rope coil), `crates-b` (two grey
  sacks, sage painted crate), new `crates-c` (iron bound trunk, jug, leaning planks; the east spot).
- **Must 3 fixed:** the dusk render adds a warm dithered wash around each lit lamp, snapped to the
  palette; the day tiles are untouched. The game's L1 pool is not in scope.
- **Should 4 fixed, as ruled:** no fixture moved; the notice walls are sheets with a drop shadow
  pinned straight on bare rough stone (no board); the plain faces lift to paler blocks with the joint
  rows kept dark. The stone is still only 3 rows tall in two strips.
- **Should 5, 6, 8 fixed:** the slate has seven day letters and a two row gold underline on
  Thursday; the orders board has a carved word (TASK) and four different slips (wax seal, folded,
  string wrapped, red bordered and stamped); the counter front has two straps, wide planks, one lock.
- **Should 7 as ruled:** sprites unchanged in height; the human has a side parting, the Brimmer short hair.
- **Nice 9, 10, 11 done:** the second case has other stock, skipped cubbies and a drawer unit in place
  of the shelf; the news board sits 2 px off the orders board; the key frame never repeats a flag
  layout beside or above (the game floor lookup must do the same, with the running bond).
- **Judgement calls:** the lift is by whole block regions, so it is random per block; the set sheet
  lists `crates-c`.
- **For V6d2 (hand placed marks):** the chips, specks and cracks in faces and flags are still
  seeded; the sheets on the notice walls are random placement; the grey sacks read teal; the
  runner has seeded flecks; the pale crates repeat one plank pattern; the stone behind the notice
  walls is a plain strip of the face seed.

### Built: V6d2 (2026-12-16)

The hand draw round, in `art-source/interiors/kingdom/hand_v6d2.py` (run once; the PNGs are the source).
The key frame (`keyframe_outpost.py`) now writes `v6d2-*` images (not committed) and applies the wear and
soot overlays and the new dusk pool. Median grey: day **149** (quartiles 89 to 149), dusk **99** (53 to 99).

- **Flags (1):** redrawn from the four layouts in one warm grey family (`stone` 3 body, 4 arris, 2 joint);
  no whole slab alternates tan and grey. Only flag-b and flag-d have one slightly darker slab (short runs
  of the next step). Cracks are 1 px, short, `stone` 2 on mid; tan is a faint `cream` 2 tint on a few
  pixels. The runner's seeded flecks are gone. All marks (cracks, chipped corners, specks) are explicit.
- **No letters (2, 3):** the orders header carries a crossed key and quill in gold; the slate has seven
  chalk marks of different shapes (dot, tally, cross, ring, slash, wave, plus), the market day ringed
  and underlined in gold. The stray "F" marks came from seeded stain streaks: every dark run under 7 rows
  on the faces is removed (joints stay), then chips and cracks are placed by hand on the plain, window and
  arch faces and the door piece.
- **Sacks (4):** undyed sacking in the `wool` ramp, cord necks kept. Judgement call: the `linen` ramp is
  pink here, so `wool` is the warm grey brown.
- **Dusk (5):** an 8 by 8 ordered dither whose density falls off round the lamp (radius 26 px, strongest
  just under it), no square edge.
- **Hand placed (6):** a worn path from the door to the counter, scuffs before the counter and the boards
  and a soot streak above each lantern are hand placed in the key frame (bitmaps at explicit pixels, in
  `keyframe_outpost.py`); the game needs its own placement. Notice walls are composed: large and small
  sheets overlapping (three on the side piece); the second pale crate has other plank joints and a knot.
- **Left:** the set sheet's sample room still uses the frozen seed faces (the old marks show there only);
  the three stacked side notice pieces are one picture.
- **For the owner's look:** (1) is the floor calm enough, or now too plain; (2) the wear blots on the
  path read as tan stains, keep or fewer; (3) the slate marks and the key and quill emblem read as signs,
  not letters.

### Owner's look: V6d2 (2026-12-16)

The Outpost key frame (`v6d2-outpost-3x.png`, `-dusk-3x.png`) passed; the owner asked for the
coordinator's two fixes (the plain side faces by the windows, the three identical stacked notice
pieces) and then the steward's rooms.

### Built: V6d3 (2026-12-16)

Two fixes, in `art-source/interiors/kingdom/hand_v6d3.py` (run once; the PNGs are the source).

- **Plain side faces:** the four plain and window faces get their block structure back: one full course
  vertical joint per course (`stone` 1 with a lit arris, wobbling once, never a short run), one darker block,
  one stain and two or three hand placed chips each. The arch faces and door piece were checked at 8x and kept.
- **Notice pieces:** three different side pieces, `notice-side`, `notice-side-b` (four sheets, a folded
  corner) and `notice-side-c` (a small parcel tag on a nail); the key frame stacks them in order, and
  the seed's sheet name list has them.
- The key frame writes `v6d3-outpost-3x.png` and `-dusk-3x.png` (not committed). Median grey unchanged.

### Built: V6f (2026-12-16)

The steward's rooms (`outpost-rooms`, 19 by 21) as a Brimmer home in stone (ruling 4), key frame only; the
map is unchanged. Seed `art-source/interiors/kingdom/seed_steward.py` (FROZEN, refuses without `--force`):
`face-pier` (plaster face, the kingdom oak plate and an oak post, where a plaster partition meets the north
stone wall), `ledger-desk` (chalk ticks, no letters), `crock-shelf-a`, `-b`, `sack-stack` (undyed). Key frame
`keyframe_steward.py` writes `v6f-steward-3x.png`, `v6f-steward-dusk-3x.png`, `v6f-set-8x.png`: stone outer
walls and worn flags in kitchen, pantry and passages; Brimmer timber face and plank floor in the sitting room;
plaster face and a rush mat floor in Cuthbert's bedroom; one cell partitions drawn as oak topped timber;
Brimmer kitchen, hearth (inglenook), shelves, core furniture; built-in lamps lit at dusk with the round glow.
Left for the shape pass: the sack stack still reads close to crates; the partition tops and the stone to
plaster seam at the north wall pier are code fills, not hand drawn; the bedroom window sits on an inner
wall (no outside there); the bedroom door cell (11, 13) shows flags, no door leaf; no wear marks on the flags.

### Built: V6g (2026-12-16)

The hand shape pass on the steward's rooms key frame (`hand_v6g.py`, run once; the PNGs are the source).

- **Partition:** the column 11 partition is real pieces: `part-cap-a/b/c` (oak plate, lit edge, post joints at the
  door jambs and ends), `part-sill` (a doorway threshold), `part-leaf` (a low half gate leaf, open, the bedroom is
  gated). Wall rows 8 to 10 show the plaster pier face; the north pier (`face-pier`) has stone course toothing.
- **Hanging:** the bedroom window on the inner wall is a framed embroidered panel (`hang-stitch`, no letters).
- **Sacks:** `sack-stack` redrawn as soft undyed sacks (wool ramp, tied necks, slumped tops, fold shadows).
- **Wear:** hand placed scuffs and a worn path on the flags, soot specks by the range. Plank floor seams stagger.
- Key frame writes `v6g-steward-3x.png`, `-dusk-3x.png`, `v6g-set-8x.png` (not committed). Weakest: the gate leaf is tiny.

### Review: V6h (2026-12-16)

Verdict: reads as a Brimmer home in kingdom stone (ruling 4) in kitchen, sitting room and bedroom. Not ready for the owner's
look: the column 11 partition reads as a stack of cabinets, the gate is a speck, and dusk barely changes the room.
Measured grey (5/25/50/75/95): day 44/84/103/149/198, dusk 42/53/81/99/157, Outpost 43/76/149/149/193.

1. **Must:** the partition (rows 11 to 15) is a column of near black oak boxes with brass clasps, so it reads as stacked
   chests, not a wall from above. Redraw `part-cap-a/b/c` as one continuous plaster and timber wall: a plaster body in the
   bedroom's cream, oak studs every second row, one oak plate on top, clasps removed. Keep the dark only in the stud shade.
2. **Must:** the gate leaf (`part-leaf`) is tiny and sits beside the partition, so the bedroom does not read as gated.
   Draw a full cell wide, knee high slatted leaf in oak hanging off a visible jamb post, with a latch, in the door cell.
3. **Must:** dusk is too weak. The wall lamps give a faint dithered square, the p75 drop is 149 to 99, and the kitchen,
   pantry and bedroom stay almost day coloured. Widen the `lamps` pools in `keyframe_steward.py` to the V5 round glow with a
   warm floor tint, and lower the unlit floor and plaster by about 15 percent so the lit pools carry.
4. **Should:** the day frame is heavier than the Outpost (median 103 against 149) because the sitting room plank floor and
   dark furniture are all low value. Lift the plank floor two steps and add a light runner under the desk chair.
5. **Should:** the bedroom rush mat is the brightest, busiest area and pulls the eye from the bed. Cut the weave contrast
   in `rush-mat` by a third and tint it toward the plank brown.
6. **Should:** the two oval rugs are the same drawing (blue ring, acorn). Redraw the bedroom one as a plain bound edge
   with a single colour band, so the pair no longer repeat.
7. **Should:** the sack stack and the red box beside it float on the flags with a hard dark rim and no contact shadow.
   Add a soft shadow ellipse under the lowest sacks and drop the outline on the red box.
8. **Should:** the kitchen reads well but the counter row repeats seven identical cupboards and plates. Vary two
   cupboard doors (one open, one with a latch bar) and two of the bowls.
9. **Could:** the stone to plaster seam at the pier (rows 8 to 10) shows a straight vertical cut. Break it with
   two alternating toothed blocks.
10. **Could:** floor wear is hand placed but even. Concentrate worn pale patches at the kitchen door, the range front
    and the passage south, and leave the corners clean.
11. **Could:** the south passage flags are cleaner and lighter than the room flags. Match their wear and darken them a step.
12. **Could:** the figures stand on a ground shadow in the kitchen but the dusk figure shadow is not darkened with the
    floor. Scale the shadow alpha with the dusk tint. No Latin letters or outlined blobs found.

### Built: V6i (2026-12-16)

Fixes from review V6h (`hand_v6i.py`, run once; `keyframe_steward.py` writes `v6i-steward-3x.png`, `-dusk-3x.png`, `v6i-set-8x.png`).
Done: 1 the partition is one plaster and oak wall (plaster flanks, one oak plate, studs in `part-cap-a`, no clasps);
2 `part-leaf` is a cell wide waist high slatted gate on a jamb post with a latch bar; 3 dusk uses a radius 46 glow, the
unlit room is darkened by 15 percent; 5 `mat-rush-steward` (calmer, browner); 6 bedroom rug is the Brimmer braided rug;
7 sack stack and red box lose the rim, stippled contact shadow; 8 `kcounter-open`, `kcounter-latch`; 9 `face-pier-s` has
toothed blocks; 10 and 11 wear moved to the kitchen door, range front and south passage, passage flags a step darker;
12 dusk figure and prop shadows get a second pass. 4: floor lift skipped (warm and darker on purpose); the Brimmer
`rag-runner` is laid under the desk chair. Grey p5/25/50/75/95: day 17/84/103/149/199, dusk 17/45/68/93/159.

### Built: V6j (2026-12-16)

Fixes after V6i (`hand_v6j.py`, run once; `keyframe_steward.py` writes `v6j-steward-3x.png`, `-dusk-3x.png`, `v6j-set-8x.png`).
Dusk glow is now the Outpost kind: a smooth round pool (solid warm tint steps, ordered dither only in the thin outer
band), radius 26 for a wall lamp and 32 for the standing lamp, applied to the bare floor and wall base only so it never
meshes over furniture; the 15 percent darkening stays. The striped runner is dropped. `part-sill` is a threshold with two
post heads; `part-leaf` is a gate leaf hinged on the north jamb, half open into the bedroom. South passage flags step down
the whole ramp, so the joints stay irregular. The wall top over the pier is filled. Hand marks: chips and spalls in the
north stone, soot above range and hearth, a water ring by the basin, plaster chips, an oak scuff path, a worn `ledger-desk`
front edge. Grey p5/25/50/75/95: day 17/84/103/149/198, dusk 16/44/59/93/134. Weakest: the leaf reads as a single plank.

### Owner's look: V6j (2026-12-16)

The owner passed the steward's rooms key frame (`v6j-steward-3x.png` and the dusk picture) as drawn.
The half open bedroom gate still reads as one plank; fix it with the in game package. The owner saw
holes in the wall top corners in many interiors; that is checked first in the next session.

### Built: V6k1 (2026-12-16)

The kingdom stone set packed and in the rooms picker (no map plan yet; V6k2 is the Outpost, V6l the steward's rooms).

- **Sheets:** `export.py` `kingdom()` packs the frozen `kingdom/*.png` as `int-kingdom-*`:
  `interior-kingdom-16x16` (78 cells: face rows for plain 0 to 2, window, arch l/m/r, pier, pier-s;
  flag ninths a to d; doorway, passage, eight named rim pieces, `part-cap-a` to `-c`, `rim`, `void`) and
  14 sheets by size (lamps, windows and notice sides, boards, hang-stitch, crates and desk, display, door,
  notice wall, mats, bench, pigeonholes, counter and runner), tall pieces on the cell foot. No `-dn-` rows
  (no pilasters). No picture changed; the rims are the dwarf `render` on the sample, pilasters off.
- **Picker:** a `kingdom` set, look `k` (face, `flag`), `lamp` to `dwarf-wall-lamp` (radius 2).
- **Running bond:** new floor mix `distinct` with `floorBond: 1`. `composeRooms` shifts x by
  `bond * (y div 3 mod 3)`, then takes the group `(x' div 3, y div 3)` and picks the block as
  `keyframe_outpost.pick` does (hash, never the block left or the two above). Other sets are untouched.
- **Test:** `tests/interior-kingdom.test.ts` checks the pieces and the 36 by 30 floor against
  `tests/fixtures/kingdom-floor.json` (`kingdom/floor_fixture.py`).

### Built: V6k2 (2026-12-16)

The Outpost post room in game, as the key frame `v6d3-outpost-3x.png` (no art changed, the steward's rooms untouched).

- **Plan:** `maps.outpost` in `interior-rooms.json`, set `kingdom`: one room over the map rect, the running bond
  floor, strips with the north arches (`arch-l/m/r` at columns 4 to 6 and 11 to 13, all three rows), `window`
  at columns 2 and 15, plain faces by `(x * 5 + y div 4) mod 3`. Built-ins in the key frame's order: `door-rooms`,
  rugs, windows, standing pieces by foot row, the four `lamp` built-ins last (foot 3 and 12, lift 10, so each hangs
  14 px under the oak plate; the two east of the door flipped). They light (V5 ruling 4), radius 2. No picker change.
- **Match:** `art-source/interiors/kingdom/review_v6k2.py` composes the picks from the packed sheets:
  98.1 percent of pixels equal the key frame by day, the rest is baked wear, soot and the shade (30 percent
  ramp stand in). `outpost_rims_fixture.py` writes `tests/fixtures/kingdom-outpost-rims.json`; every rule cell
  (rims, void) equals the key frame, the arch and window strips and the lamp spots are tested too.
- **Collision:** the west notice stack (1,14) and the east crate top (15,14) and (16,14) were walk through under
  drawn pieces; now blocked. Doors, the counter service spots and the stairs door stay reachable, no new narrow aisle.
- **Look:** `art-source/build/review/v6k2-outpost-game.png` and `-dusk.png` (a human and a Brimmer on the shadow).
- **Judgement calls:** the counter keeps its back row (7) walkable, the staff side; the trader's top 8 px and the
  window light patch rows stay as they were. Plain face variants on the side walls use the column's value for
  rows 10 and 11 (the key frame's row 12 changes variant at `y div 4`, one cell).
- **Not shown in game:** the key frame's baked wear paths on the flags and the soot streaks above the lamps
  (hand placed pixels on the composed picture), and the dusk dither pools (the game's radial light stands in).

### Built: V6l (2026-12-16)

The steward's rooms (`outpost-rooms`) in game, as the key frame `v6j-steward-3x.png` (no art changed).

- **Picker:** a look's `face` or `floor` may name another set's pieces by full key (`int-...`, `pieceKey`), so
  the `kingdom` set gains look `t` (Brimmer timber face, plank floor) and `p` (Brimmer plaster face, the
  `mat-rush-steward` floor). New floor mixes: `stagger` (the key frame's sitting room seams, `floorStagger: 2`)
  and `cover` (one 48 px picture, a ninth per cell). Built-ins and `lamps` may name full keys too; a lamp's lit
  picture falls back to the furniture sheet's bare name. Every other plan picks as before.
- **Plan:** `maps.outpost-rooms`: kitchen and pantry `k`, sitting room `t`, bedroom `p`, the gate doorway `t`.
  Built-ins in the key frame's order: partition caps, sill and gate leaf, the north `face-pier`, rugs, windows
  (columns 3, 8, 14, night glass), painting, `hang-stitch`, Brimmer wall lamps, then the Brimmer kitchen,
  shelves, hearth, `ledger-desk` and Cuthbert's core furniture by foot row. The four wall lamps and the hat
  peg lamp light (V5 ruling 4).
- **Map:** (11,0) is wall (the hole over the pier); (11,3) and (11,11) are floor under the pier and cap pieces
  (still blocked) so the pier faces carry the neighbours' top rim. Collision now blocks the two kitchen chairs
  and the plants at (10,4) and (12,16). The desk chair (2,15) and the plant at (10,16) stay walkable: blocking
  them makes one tile nooks. The gate stays open to walk through; the bed, doors and markers stay reachable.
- **Test:** `steward_rims_fixture.py` writes `tests/fixtures/kingdom-steward-rims.json` (rule cells, faces,
  floors, lamps from the key frame); the plan matches it cell by cell, every piece is in the sheets.
- **Look:** `review_v6l.py` writes `v6l-steward-game.png`: 96.0 percent of pixels equal by day. The rest is the
  south passage one step darker, wear, soot and prop shadows (baked), and the split plank and rush doorway.

### Built: V6m (2026-12-16)

`hand_v6m.py` redraws `part-leaf` (24x24, same canvas, plan cell and lift unchanged) as a gate: two stiles, a
top and a bottom rail, three oak slats with gaps showing the floor, a dark iron hinge strap and brass pin
running into the north post, a latch bar and keeper at the free end, and a stippled shadow under it. It is
drawn face on and sags one pixel in seven toward the free end so it reads as swung out of the doorway. Review
pictures: `v6m-gate-8x.png` and `v6m-gate-game-3x.png` (a human beside it), plus the refreshed
`v6l-steward-game.png` and key frames. No fixture change (the leaf is a built-in, not a rim cell).

### Built: V6n1 (2026-12-16)

The restored hall (`hall`, 48 by 25) in kingdom stone, seed and key frame only; the map is unchanged. Seed
`art-source/interiors/kingdom/seed_hall.py` (FROZEN, refuses without `--force`) writes 24 PNGs: five hangings
(`hang-forager`, `hang-larder`, `hang-hearth`, `banner-seat`, `banner-hall`), `rug-seat`, six `scroll-*` (one
ribbon colour and mark per room), `plaque` (six lit marks), `tank`, `guests-board`, `ledger-stand`, `herb-stall`,
`high-seat` and six `reward-*`. Key frame `keyframe_hall.py` writes `v6n1-hall-3x.png`, `v6n1-hall-dusk-3x.png`
and `v6n1-set-8x.png`. Median grey: day **130** (quartiles 84 to 149), dusk **85** (45 to 93).

- **Shell:** the frozen `face-*` everywhere; arches on the main room's west back wall and the corridor faces;
  windows only on the back walls of the two north rooms (the outside's windows are on the front, which the
  top down view does not show; the south rooms back onto the corridor). Main room and corridors: the Outpost
  flags with the running bond and worn blots along the runner.
- **Per room (ruling 3):** Foragers' Shelf: the `floor-rush` covering, a green hanging with a leaf, elf herb
  shelf, Brimmer trestle and potting bench, a plant stand. Larder: `floor-slate`, an azure banner with a sheaf,
  Brimmer cupboard and casks, the steward's crock shelves and sacks. Hearth: `floor-planks`, a red and amber
  hanging with a flame, the dwarf `hearth-wide-lit` in the north niche, two settles, a log rack, a rush mat.
  Last Seat: the dwarf's dressed flags (a finer cut than the hall's), two maroon and gold banners with a crown
  seat, the `high-seat` between them, the rich `rug-seat`.
- **Hub:** the dwarf `hearth-lit` under the plaque (the plaque overlaps the hood, as if set on the chimney
  breast), `banner-hall` to its left, the tank right of it, the scroll, then the ledger stand and the model
  ferry in the tank alcove; the Outpost runner turned upright from the door to the hearth; two benches on rush
  mats; the lost and found as `crates-c`; Old Greencoat's stall at the herb stall marker.
- **Rewards (placeholders):** a seed basket in the foragers' niche, a glass cloche (the greenhouse), a model
  ferry, a cart wheel leaning in the Hearth, a ribbon garland beside the Guests' Board, a keystone (the bridge).
- **Judgement calls:** three floors are the player coverings reused, not new pictures; the hearths are lit by
  day too; every built-in stands on cells the map leaves walkable, so the map pass needs a fixtures layer.

Left for the shape pass: the keystone reads as a bucket and the ferry as a small table; the elf herb shelf
is pale and off set beside the stone; the coverings read as player floors and tile on a 48 px grid; the
upright runner keeps its sideways light; the plaque cuts the hearth hood with a hard edge; the hangings are
flat code fills with plain borders; the larder casks and loose shelf stand mid room; no wear on the room
floors; the dusk pools mostly land on the walls, the floors stay dark.

### Built: V6n2 (2026-12-16)

The hand shape pass on the restored hall key frame (`hand_v6n2.py`, run once; the PNGs are the source, `seed_hall.py`
stays FROZEN). Key frame writes `v6n2-hall-3x.png`, `-dusk-3x.png`, `v6n2-set-8x.png` (not committed). Median grey: day
**114** (quartiles 84 to 149), dusk **93** (45 to 93).

- **Pieces:** the keystone is a stone arch segment on an oak plinth with a brass keystone; the ferry a small steamer
  (funnel, cabin, brass-striped hull) on a blue stand; the herb shelf is `herb-shelf-hall`, the elf shelf in oak.
- **Floors:** `floor-hall-rush` (contrast cut a third, three tones to two, tan), `-planks`, `-slate` carry long
  scuff and stain marks and are flipped per 3 by 3 block, so the 48 px grid is gone. Hand placed scuffs at every
  room door and in front of the hearths; the main room gets scuffs under the new tables.
- **Hangings:** the five hangings are dressed (twill, two folds, a diamond band top and bottom, gold tassels) and
  cast a soft shadow on the stone. `runner-v` is mirrored, so no sideways light.
- **Hearth wall:** `chimney-breast` (96x48 dressed stone, cornice) sits behind the hearth; the plaque is cut to 14
  rows and sits on the hood with its own shadow, brass pins and two corbels.
- **Hub:** two hand-in trestle tables on the south wall, a planter in each south corner; the door to hearth aisle
  stays clear. The human is brown haired in red, the Brimmer (sage coat, ginger) stands beside, a head shorter.
- **Larder:** casks to the south-east corner, the loose crock shelf on the north wall, the cloche by the sacks.
- **Stubs:** the west stub is an arch recess (its lamp dropped); the east stub swaps its lamp for `hang-stitch`.
- **Dusk:** each lamp and fire also gets a pool on the floor below, so the floors light, not only the walls.
- Weakest: the ferry and keystone are still tiny at game size; the plank stain streaks are dark red; the hub
  tables are the same drawing as the Foragers' trestle; the breast is lighter than the wall stone.

### Review: V6n3 (2026-12-16)

Verdict: the four restored rooms read as four rooms in one stone building (ruling 3), and the plaque, tank, Guests' Board and
scrolls are all present. Not ready for the owner's look: the figures are nearly one height, the hub is sparse and repeats its
furniture, the Last Seat floor is too close to the hall flags, the larder floor is streaked, and the dusk pools are flat discs.
Measured grey (5/25/50/75/95, void excluded): day 18/74/103/146/189, dusk 18/45/76/90/132 (the Outpost day frame is 43/76/149/149/193,
so the hall is darker by a median 46; the Outpost approved at 149). Room medians day/dusk: Foragers 103/68, Hearth 96/64, Larder 96/49,
Last Seat 96/76, hub 146/90. The rooms are all about 96 against a hub at 146, so the rooms read as the dim ones; the dusk drop
is healthy. The coordinator's five points: 1 confirmed in part, 2 rejected, 3 confirmed, 4 confirmed, 5 confirmed.

1. **Must:** the Brimmer and the human are almost the same height. Measured at 3x: the Brimmer is only about 3 game pixels
   shorter (head top 95 against 62 on a 4x crop, feet level), under 10 percent, and the broad teal shoulders make it read as a
   stocky human. Redraw the Brimmer 6 to 7 pixels shorter (about 80 percent of the human), with a larger head to body ratio and
   the human's shoulders no wider than his. Keep the ginger hair and sage coat. Both stand in the Outpost frame too, so match it.
2. **Must:** the hub is the weakest room and still sparse. A 20 by 9 floor carries one runner, one stall, two benches, two tables and
   two planters, all in a symmetric grid, and the centre east and west flags are bare for about 8 columns each. Break the symmetry:
   add one notice stand or lectern with a scroll on a post near the stall, a bundle of banners or a pennant pole by the door, a
   rug or rush mat under the stall, a leaning ladder or a stacked crate group by the west wall, and a wall bracket lamp on the
   plaque wall. Do not add more of the same piece.
3. **Must:** the south hand-in tables are the Foragers' trestle drawn again (same planks, same blue book, cup and cloth, same
   trestle legs, twice in the hub and once in a room, three copies). Redraw the hub pair as a stone-based counter: a dressed
   stone plinth with an oak top and a brass strip, a ledger open on one and baskets on the other, no trestle legs. Keep the
   trestle for the Foragers' room only.
4. **Must:** the Last Seat floor (dressed grey flags) is only a step finer than the main room flags (room median 96 against
   hub 146 but same hue and cut), so the room has no floor of its own. Give it a dark slate or black and white chequer with a
   gold edge inlay, or the dwarf's pale dressed flags in a cool blue grey, so the throne room reads as set apart from the hub
   by floor alone.
5. **Should:** the larder slate floor has dark streaks, confirmed: three horizontal dark dashes at about x 250 to 330 on the
   room crop (the flipped scuff marks stack into a row of dark bars). Cut the streak darkness by half, tint them to the slate
   blue, and break the row by placing them at different heights; keep the cracks, which read well.
6. **Should:** the chimney breast left of the hearth reads as a plain brick block, confirmed in part. It has a cornice and a
   plaque, but the courses are the same grey as the wall stone and a regular grid, with no taper to a flue. Rejected that it is
   flat: the cornice and the hood read. Fix: darken the breast two steps against the wall, add a chamfered pilaster on each side
   and a smoke stain above the opening, and let the first course project like a hearthstone.
7. **Should:** the dusk pools are flat discs with a visible rim, laid on the floor wherever a lamp sits (the hub floor pools at
   the stall and the west wall look like stuck on circles), and the two Hearth room pools stack into one yellow patch on the
   rug. Use the Outpost's smooth pool (solid warm steps, dither only in the thin outer band), and give the main hearth a
   taller, flame shaped pool across the runner, since that is the hall's one big fire. The hearth by day is lit too, so a
   fire that is brighter at dusk should gain a rim of light on the settle fronts and the runner.
8. **Should:** the Foragers' rush floor is bright tan with a busy herringbone, and it is the loudest floor next to a warm green
   hanging. Cut the weave contrast a further third and drop it a step so the table and the hanging carry, and so the room matches
   the dim Larder and Hearth.
9. **Should:** the scrolls are tiny paper cards (about 8 by 12 pixels) pinned beside a door or hanging, and at game size they read
   as notices, not the scrolls the player opens. Draw each as a standing lectern or a wall scroll rail with a rolled and open
   parchment, in the room's ribbon colour, at about 12 by 20 pixels. Note 40 treats the scroll as the object the player uses.
10. **Should:** the corridor arch recesses are flat black holes, and the stub arches read as void. Put a back wall in a stone
    two steps darker with a lintel shadow, or a niche with a bench, a shelf or a hanging, so each arch holds a thing.
11. **Could:** the reward objects are small: the Hearth room's cart wheel and the Last Seat's cloche stand mid-floor without
    contact shadow, and the Larder's cloche and the Foragers' seed basket repeat the glass or basket idea. Enlarge each a quarter
    and add a soft shadow ellipse; the Last Seat reward (a bell jar on a brass plinth) should sit on a step.
12. **Could:** both hub benches are the same drawing on the same mat, as are the two planters. Mirror or recolour one bench
    (cushioned, a red seat pad) and swap one planter for the other plant stand type.
13. **Could:** the Guests' Board and its garland are dark and small against the grey stone; add a pale wood frame and a ribbon
    in the board colour so it reads at game size. No Latin letters were found in any picture, and the plaque marks are six
    distinct colours.

### Built: V6n4 (2026-12-16)

The fixes from review V6n3 and the hand placed marks round on the restored hall key frame. Hand script
`art-source/interiors/kingdom/hand_v6n4.py` (run once; the PNGs are the source); `keyframe_hall.py` adjusted for
composition and dusk. Writes `v6n4-hall-3x.png`, `v6n4-hall-dusk-3x.png`, `v6n4-set-8x.png` (not committed). Median grey:
day **149** (quartiles 93 to 149), dusk **93** (45 to 97); the V6n2 day frame was 114, so the room floors now carry the median.

- **Done, Must:** hub varied with a lectern, a pennant pole (three pennants), a ladder by the west mouth, a crate stack by the
  east mouth and a rush mat under the stall; the door to hearth aisle is clear. The south tables are two different stone plinth
  counters with oak tops and brass strips (a ledger and ink on one, baskets and a cloth on the other). The Last Seat has its own
  floor: a chequer of two dressed stones with a gold inlay round it. Must 1 ruled: the figures are the game's body sprites, not
  redrawn; the review shows the sage coat Brimmer and the red human side by side on ground shadows.
- **Done, Should:** one smooth dusk field (strongest pool wins, no stacked discs), a flame shaped pool down the runner from the
  main hearth, one wide pool in the Hearth room that also lights the settles and log rack; chimney breast darker with pilasters,
  a plinth and a stepped taper (the soot dabs sit under the plaque and the hearth, so they barely show); Foragers' rush calmed
  (no dark dips, one tone); six scrolls redrawn as wall scrolls on an oak rail with rolled ends and a mark each, 16x20; five
  arch recesses filled (statue niche, pot, stacked bundle, jars on shelves, a bench with a blanket); the larder floor has no
  dark streaks and is two steps lighter.
- **Done, Could:** the second hub bench has a red pad, one settle has azure cushions, a stone step under the Last Seat reward.
- **Skipped:** bigger rewards (a pixel scale of a quarter blurs the hand shapes; props keep their ground shadow); the second
  planter is only mirrored (no second plant stand picture exists yet).
- **Marks round:** `marks-v6n4.json` holds 1375 explicit pixels (chips, cracks, scuffs, a worn path door to plaque along
  the runner, hub to each room along the corridors, soot above every lamp and the wide hearth); applied to the floors and the
  runner in the key frame. The game needs its own placement.
- **Weakest left:** the rush still reads as a parquet plait; the stall mat is a hard green rectangle; the pale scrolls are the
  brightest things in each room; the dusk pool on the runner is tall; the breast's soot is mostly hidden.

For the owner's look: (1) do the hub's lectern, pole, ladder and crates break the symmetry without clutter; (2) is the
Last Seat chequer set apart enough, or too bright next to the rug; (3) are the arch recesses and the larger scrolls worth
keeping, or should the scrolls go back to small notices.

### Built: V6q1 (2026-12-16)

The restored hall key frame redrawn on the T plan map (`hall.json`, 56 by 37, note 40 decision 9, V6o1). `keyframe_hall.py`
is re-laid (coordinates and lists only; the look and every piece carry over) and writes `v6q1-hall-3x.png`,
`v6q1-hall-dusk-3x.png`, `v6q1-set-8x.png` (not committed). Median grey: day **149** (quartiles 99 to 149), dusk **93**
(45 to 93), the same as V6n4. `marks-v6n4.json` belongs to the old map and is not applied; the procedural wear is re-placed.

- **Moved:** the hearth bay has the chimney breast, the lit hearth and the plaque centred on the door line (x 432), the
  hall banner and two lamps beside it on the great hall's back wall. The great hall's back wall carries four windows, two
  arch recesses (bench, shelf), the herb stall, lost and found and the ledger stand. The hub counters and planters stand
  on its south wall, the lectern and the pennant pole by the runner mouth, the human and the Brimmer on ground shadows.
- **Entry hall:** the runner (`runner-v`, 96 px copies, the top one cropped) from the door to the great hall; two benches
  at the south end, a ladder and a crate stack by the bays; the tank with its scroll and the model ferry in the west bay, the
  Guests' Board with its scroll and the garland in the east bay (the bay scroll markers sit on floor, so the key frame
  draws them as floor, not wall).
- **End rooms:** Hearth (7 by 10) wide hearth, hanging, two settles, mat, log rack, wheel; Last Seat banner pair, high
  seat, rug, step, keystone, two planters; Foragers' Shelf (9 by 8) herb shelf, window, hanging, basket, bench table,
  planter; Larder klarder, shelves, hanging, two tables, casks and sacks. The passages stay clear.
- **The Long Table:** `seed_long_table.py` (refuses to overwrite without `--force`) writes `long-table-l/-m/-ml/-mc/-r`
  (32x32, oak and brass, a red runner cloth with a gold thread, a candlestick every sixth tile, trestles at the ends and
  every sixth tile), `long-bench-l/-m/-ml/-r` (16x16, a row each side) and `long-stool` (16x16, red pad, one at each end).
  The key frame lays 26 tiles of table with benches on rows 10 and 13 and stools at tiles 13 and 40.
- **Weakest, for the shape pass:** the table reads as one flat brown bar and the two benches look like the table (no
  depth, no legs under the cloth); the right end cap has a stray corner; the
  hearth room and Larder floors are half empty; the tank sits on the bay's north end overlapping the entry floor; the
  plaque pokes onto the top rim; the rush still reads as parquet.

### Built: V6q2 (2026-12-16)

The hand shape pass on the T plan hall key frame. `hand_v6q2.py` (run once, the PNGs are the source now; `seed_long_table.py`
stays frozen) redraws the Long Table pieces and `mat-stall`; `keyframe_hall.py` gets coordinate changes and writes
`v6q2-hall-3x.png`, `v6q2-hall-dusk-3x.png`, `v6q2-set-8x.png` (not committed). Median grey: day **149** (quartiles 99 to
149), dusk **93** (45 to 93), unchanged.

- **Long Table:** an oak back border with a lit edge, the red runner cloth on top with two gold threads, a lit crest where it
  turns over the front edge, a hanging drape in 8 px folds with a gold hem, a dark underside with a dithered ground shadow,
  trestle legs under the ends and every sixth tile. Candlesticks have a brass base and cup, a cream candle and a lit flame. The
  right cap is the left cap flipped, so the stray corner is gone.
- **Benches and stools:** a plank seat with a lit nosing, a shadowed face, thick short legs and a shadow, 9 rows against the
  table's 26. The north row (`long-bench-n-*`) sits one row lower in the table's shade; the south row is brighter. The stool is a
  round red pad with a button on three legs.
- **Composition:** the plaque moved down 4 px onto the chimney breast; the tank's scroll moved down a tile and the ferry to row
  24; the Hearth room gained a chest, a small bench table and a rush mat; the Larder a rush mat and a chest; the herb stall's mat
  has ragged rush edges, round corners and its green bands broken into the tan.
- **Weakest left:** the drape folds read a little stripy at 3x; the table legs are short stubs under the drape; the new chests
  are `crates-c` stand-ins (a log basket and a sack would suit better); the Larder mat peeks out under the table as parquet; the
  marks round is still to come.

### Review: V6q3 (2026-12-16)

Verdict: ready for the owner's look after the two Must fixes (both small). The six rooms read as rooms in one stone building,
the Long Table reads as a feast table at game scale, the T plan does not read as Stardew's Community Center, and the look of the
V6n4 frame carries over. Judged on `v6q2-hall-3x.png`, `v6q2-hall-dusk-3x.png`, with 3x crops of the table, the hearth bay, the
entry hall, the Hearth room at dusk and the Last Seat. Answers: 1 yes, each room has its own floor, hanging and use (wood and
settles, chequer and throne, rush and herbs, slate and casks); 2 yes, the table carries, the great hall is not too busy but its
north strip is bare; 3 the plaque, tank and board are clear, the scrolls are still small cards; 4 paths clear; 5 mostly sensible;
6 no copy; 7 two seam faults.

1. **Must:** the runner has two pale cross bars (3x crop at x 262 to 360, y 190 and y 480 in `entry.png`, about game tile rows 26
   and 31 at x 25 to 28) that read as tiling seams, not stitching. Remove them, or recolour each to the runner's dark red with a
   fringe so it reads as one rug in three lengths.
2. **Must:** the dusk frame has no light in the whole entry hall (rows 18 to 32): the runner, benches, tank and board bays are
   as dark as the rooms, and the door end is the one place visitors arrive. Add two lamp pools at the bays (tank at 21,21 and the
   board at 32,21, both have a lamp on the wall in the day frame or should) or a pool at the door, in the Outpost's smooth style.
3. **Should:** the hearth room's right settle is washed pale yellow at dusk (about 3x x 250 to 340, y 140 to 235 in `hr_dusk.png`):
   the passage lamp pool and the fire pool overlap and burn it out. Shift the lamp pool 1 tile east or cap the overlap.
4. **Should:** the hearth bay fire throws no light on the floor in front of it by day or dusk; only a small dark smudge. Add the
   flame shaped pool down the door line (note 136 V6n3 item 7 asked for it; the dusk pool above the bay is there, but it ends at
   the wall rather than reaching the table).
5. **Should:** the six bay and room scrolls are still paper cards about 8 by 14 px (tank 21,21; board 32,21; rooms at 14,20,
   39,20, 4,6, 49,6). They read as notices. Make each a lectern or wall rail in the room's ribbon colour, 12 by 20 px (V6n3
   item 9 stays open).
6. **Should:** the two bays are one-deep black rectangles north of the tank and the board (about x 470 to 500 and 805 to 840 at
   half size, tiles 21,19 and 32,19). They read as void holes, not niches. Give each a stone back wall two steps darker and a
   lintel shadow, or put the tank and the board fully inside it.
7. **Should:** the great hall's north strip (rows 7 to 9, tiles 10 to 44) has only the stall, lectern pennant and two arches
   in a row of equal gaps; the floor between wall and table is 3 rows of bare flag east and west of the bay. Add a rug or two
   benches by the arch recesses, or one standing brazier off the table's axis. Do not add more of the same piece.
8. **Should:** the table cloth is the loudest red in the hall and the benches are plain bars that read as shelves from the
   north; add a seat cushion or two and a mug or loaf on the cloth so seats read as places. The north bench legs (about 9 px) look
   like fence posts: shorten them.
9. **Should:** the plaque (six gems on an oak bar, tile row 2) reads as a jewelled lintel, clear and unlike any Stardew picture, but
   its right edge touches the top rim by 1 px at about x 445 on the `hearth.png` crop. Pull it in 1 px.
10. **Could:** the two hub counters are one plinth recoloured, and the two planters are the same plant (V6n3 items 3 and 12
    carried over); recolour one counter and swap one plant.
11. **Could:** the Larder mat peeks out under the table as parquet at 3x (about 1000, 620 half size), and the rush floor in the
    Foragers' Shelf is still a busy herringbone next to the green hanging.
12. **Could:** the Hearth room wheel and the Last Seat bell jar (at the step, 2200 crop) have no contact shadow of their own; add
    a soft ellipse each. The Last Seat gold edge inlay stops 1 px short at the north end near the lamp.
13. **Could:** the human and the Brimmer stand on proper ground shadows and now differ in height; add a third figure near the
    stall in a later frame to show the scale across the 3 row high north wall.

### Built: V6q4 (2026-12-16)

The fixes from review V6q3 and the hand placed marks round on the T plan hall key frame. New `hand_v6q4.py` writes
`marks-v6q4.json`; `keyframe_hall.py` applies it and writes `v6q4-hall-3x.png`, `v6q4-hall-dusk-3x.png`, `v6q4-set-8x.png`
(not committed). Median grey: day **149** (quartiles 99 to 149), dusk **93** (45 to 96), unchanged.

- **Done, Must:** the runner is one seamless strip (92 px body repeated, the fringe only at its two true ends), so the
  pale cross bars are gone. The entry hall is lit at dusk: a built-in lamp on each bay pier (day and dusk, V5 ruling 4) with its
  own pool on the entry floor, and a pool by the door.
- **Done, Should:** the black bay pockets are solid wall with a lintel shadow (item 6); the settle burn-out is capped and the
  passage lamp's pool shifted a tile east (3); the bay fire throws a flame shaped pool down to the table at dusk and a soft
  warm one by day (4); the plaque moved down 1 px (9); a bench under the east arch (7); red seat cushions on both table
  benches, loaves and mugs on the cloth (8, the bench legs are 2 px stubs already, so left).
- **Skipped:** scrolls stay as V6n4 (ruled); a brazier or rug for the north strip (one bench only; no new piece); the Could
  items (counter recolour, plant swap, contact shadows, Larder mat, third figure) and the figure heights (ruled out).
- **Marks round:** `marks-v6q4.json` holds 3001 explicit pixels: 62 chips, 24 cracks, scuffs at every passage and in front of
  both hearths, a worn path along the runner and to each end room, wear under the benches and at the table ends, soot above ten
  lamps and both hearths. Applied to the shell, the floors and the chimney breast (soot).
- **Weakest left:** the path dabs read as pale blobs beside the runner; the day fire pool is a faint pill; the new east bench
  looks like a chest of drawers against the wall; loaves and mugs are 5 px smudges; the pier fill is a plain face.

For the owner's look: (1) is the lit entry hall at dusk right, or too yellow at the bays; (2) do the pale wear dabs read as
a worn path or as snow; (3) is the bench under the east arch wanted, or should the north strip stay bare.

### Review: V6q5 (2026-12-16)

Verdict: ready for the owner's look after one Must (thin the pale wear dabs); the entry hall now reads as lit and finished at
dusk, the runner is one rug, and the fixes from V6q3 hold. Judged on `v6q4-hall-3x.png`, `v6q4-hall-dusk-3x.png` with 3x and 8x
crops (the entry pair, the east bench, the runner end, the table, the hearth bay at dusk, the Hearth room, the Larder).

1. **Must:** the pale worn path dabs read as bird droppings or snow, not wear. They are cream, lighter than the flag by a full
   step, 8 to 12 px wide and shaped like blobs (8x crop of the runner's west side, about x 50 to 170, y 370 to 430; also every
   passage floor and the Larder and Hearth room floors, where they read as cream stains on wood). Keep the dark scuffs, cracks,
   chips and soot; drop about two thirds of the pale dabs, and redraw the rest as 1 px high, 3 to 5 px long polish streaks one
   half step lighter, lying along flag joints and the runner edge only, never as free blobs. Remove them from the wood floors.
2. **Should:** the east arch bench (x 1560 to 1720, y 290 to 355 in the 3x frame; the two south bench pieces beside the runner are
   the same piece) reads as a chest of drawers: three framed panels with handle bars over a separate seat slab. Remove the
   panels and handles; make the back one plain plank or open slats and keep the seat, so it reads as a settle. Colour the south
   west one red like its pair, or keep it plain, but not a dresser.
3. **Should:** the red seat cushions on the table benches sit on the far rail and read as red tape or ladybirds from the north
   (3x frame, x 800 to 1560, y 458 and y 582). Make them 6 px wide, on the seat top, or drop them.
4. **Should:** the dusk lamp pool in the Larder (about x 480 to 540, y 900 to 960) is a hot yellow smudge on the parquet; cap its
   alpha to the Outpost style like the entry pools. The bay pools are fine but the notice board at 32,19 is almost black at
   dusk with its lamp on the far pier; move the board's pool or brighten the board face a step.
5. **Should:** the hearth bay's dusk pool is a clean cone, but it ends as a thin stripe at the table (x 1130, y 400 to 520) and
   is hot at its tip. Fade the last 3 rows out and widen the tip.
6. **Could:** the loaves and mugs on the cloth are 5 px smudges; colour the loaves a step browner so they separate from the
   white plates and candle grease.
7. **Could:** the brown and tan dashes on the runner (8x crop y 120 to 170 and y 600 to 650) read as holes; remove them or
   make them 1 px threads in the border teal.
8. **Could:** the rush mats in the Hearth room and Larder use the herringbone of the floor itself and are barely a mat at
   game scale; add a dark 1 px edge or a fringe so they read as separate rugs. The Hearth room mat between the settles is clear.
9. **Could:** the brown vertical streak in the hearth bay floor (x 1135, y 240 to 390) reads as a rust drip; make it a soot
   smear in the floor grey, or drop it.

Answers to the owner questions: (1) the lit entry hall at dusk is right, not too yellow; (2) as snow unless thinned, see Must;
(3) the north strip works with the bench once item 2 is done, no more pieces needed.

### Built: V6q6 (2026-12-16)

The fixes from review V6q5 on the T plan hall key frame. New `hand_v6q6.py` reads `marks-v6q4.json`, keeps every dark scuff,
crack, chip and soot mark, and redraws a third of the pale places as 1 px high, 3 to 5 px streaks on the row under a flag joint
and short vertical ones along the runner edges; it writes `marks-v6q6.json`, which `keyframe_hall.py` loads. Review images
`v6q6-hall-3x.png`, `v6q6-hall-dusk-3x.png`, `v6q6-set-8x.png` (not committed). Median grey: day **149**, dusk **93**.

- **Done, Must:** the pale dabs are gone (marks now **594** pixels: 476 dark, 118 pale in streaks, from 3001); the room scuffs that
  lightened the wood floors are removed.
- **Done, Should:** the east arch bench is now `brimmer/settle-2` (red cushions, the shared `bench` PNG is untouched); the table
  cushions are dropped (6 px wide on the seat they still read as tape); the Larder and Foragers' lamp pools are capped at 0.6; the
  Guests' Board has its own weak pool; the bay pool's tip is wider and fainter.
- **Done, Could:** loaves a step browner; the runner dashes now take their neighbour's thread (no holes); the rush mats have a dark
  1 px edge. The brown streak in the bay floor was not found as a mark (only tile specks remain), so it went with the dabs.
- **Weakest left:** the flag streaks are faint at 3x; the table is bare without the cushions; loaves and mugs are still small.

### Built: V6q7 (2026-12-16)

The hand draw round on the pieces new to the T plan hall key frame. New `hand_v6q7.py` (run once; the PNGs are the source
afterwards) replaces every procedural texture with marks from explicit lists: the table's gold threads, drape folds and hem,
oak grain and ground specks (4 mark sets, A to D); bench plank grain, knots, seat wear and face joints; the stool's weave and leg
grain; the stall mat's rush weave (row strings); the runner body's lozenges, thread runs and ticks (`runner-v7.png`, which the
key frame now loads; `runner-v` is untouched). About 2170 marks in all (table 1450, bench 300, mat 250, runner 150, stool 24).
Variants: table `-m`, `-m2`, `-m3`, `-ml`, `-ml2`, `-mc`, `-mc2` and bench `-m2`, `-n-m2`, placed by explicit lists in
`keyframe_hall.py`. Review images `v6q7-hall-3x.png`, `v6q7-hall-dusk-3x.png`, `v6q7-set-8x.png` (new pieces plus the old ones at
the end; not committed). Median grey: day **149**, dusk **93**, unchanged.

- **Weakest left:** the runner body is now plain with sparse threads and may read bare; the drape folds still repeat in character
  across the sets; the bench grain is faint at 3x; the stall mat's green flecks are the loosest part.

### Built: V6q8 (2026-12-16)

The owner's ask: the two entry hall benches beside the runner were a bottle neck, so they turn 90 degrees and stand against the
walls. Two new side-view pieces, `bench-w.png` (plain oak, back rail on the west, seat facing east) and `bench-b-e.png` (the red
pad one, back rail and pad on the east, facing west), 28 by 64, same palette, oak tones and pad as `bench.png` and `bench-b.png`
(both untouched, still used elsewhere). `seed_bench_turned.py` draws them with explicit mark lists (grain, knots, seat wear, pad
buttons and weave), no loops or noise. Placed in `keyframe_hall.py` at x 352 and x 484, foot row 29 (tiles 26 to 29 of the entry
hall, flush with the stone), clear of the room passages (rows 24 to 25), the bay lamps and the runner; the walk is now about 4 tiles
wide at the narrowing. Review images `v6q8-hall-3x.png`, `v6q8-hall-dusk-3x.png`, `v6q8-set-8x.png`. Median grey unchanged.

- **Weakest left for the shape pass:** the seat plank bands read a little like stripes; the back rail is narrow beside the seat; the
  red pad is a thin strip at 3x; the south end and legs are plain.

### Built: V6q9 (2026-12-16)

The shape pass and the hand draw round on the two turned entry benches. `hand_v6q9.py` redraws `bench-w.png` and `bench-b-e.png`
(28 by 64) from explicit rectangles, stroke lists and pixel lists, and refuses to run twice (it checks the PNGs still hash to the
V6q8 seed). `seed_bench_turned.py` stays frozen. Shape: the back rail is 7 wide with a lit top edge and an inset panel face;
the seat edge facing the runner is a four column lip (lit edge, face, shadow under it); the south end is a seat overhang with
an underside shade, an apron between two legs with foot flares; the north end stays a thin lit cap. The pad is now a cushion
on each panel with rounded corners, a lit top left, a shaded lower right, a tufted button and weave marks. Hand round: the seat
planks have broken seams, staggered plank end joints with nail heads, broken grain, knots and seat wear where people sit; the
rail and lip carry nicks and nails. Only the existing oak, pad and gold indices. Review images `v6q9-hall-3x.png`,
`v6q9-hall-dusk-3x.png`, `v6q9-set-8x.png`; median grey day 149, dusk 93 (unchanged).

- **Weakest left:** the seat grain is busy at 3x, so the seams and the wear patch compete; the legs are plain at the hall scale.

### Review: V6q10 (2026-12-16)

Verdict: the turn fixed the bottleneck (the walk stays about 4 tiles wide, the runner and its end are clear, day and dusk), but
the two benches do not yet read as benches. Judged on `v6q9-set-8x.png` and 3x crops of the entry hall (x 1000 to 1640, y 1150
to 1760) at day and dusk, against `bench.png`, `bench-b.png`, the long benches and `brimmer/settle-2.png`.

Answers to the questions: (a) they read as tall wardrobes or cabinets standing on end: a 28 by 64 slab seen from the front,
panelled face on one side, feet only at the south end. The legs are drawn as a cabinet plinth, not as bench legs under a seat.
(b) Light: consistent, lit top left and shade lower right as on the hall pieces; no change needed. (c) Outline: dark and
unbroken all round, about the weight of the table and the side-on benches, but it closes the whole slab into one box, which
adds to the cabinet look. (d) The seat grain: confirmed. It reads as cracked or crackled bark at 3x, and as a dry riverbed at 8x.
Cause: dark seams run in both directions (long seams plus short cross cracks plus knots plus nail heads plus the wear patch)
in two dark tones over a light tan, with no flat areas, so there are no planks, only a net of cracks. (e) The red pad reads as
three red tiles or a vertical strip of lozenges, not cushions, at game scale. (f) Day and dusk: both match the other furniture
in palette and shade; at dusk the busy seat is the noisiest thing in the hall, noisier than the carved table and the runner.
(g) Runner walk is clear; nothing overlaps the runner or the room passages.

1. **Must:** the seat grain. In the 28 by 64 pieces, in the seat zone (about x 9 to 24, y 2 to 50), delete the short cross cracks
   and about two thirds of the knots and nail heads. Keep three or four long, unbroken plank seams running north to south
   (1 px dark, evenly spaced, each plank 4 to 5 px wide) and one half-step lighter tone per second plank; at most two knots and
   one wear patch, and make the wear patch one lighter step, not a dark scuff. The seat should be mostly flat tan with a few
   long lines.
2. **Must:** make the pieces read as benches, not cabinets. (a) On `bench-w`, remove the three framed door panels on the back
   rail (rail x 2 to 8, y 4 to 52) and make it one plain plank or two open slats with a lit top cap, as was done for the east arch
   bench in V6q6. (b) Make the seat visibly lower than the rail: add a 1 to 2 px dark shadow line where the seat meets the rail, and
   draw the seat lip as the nearest, lightest band so the top reads as a horizontal surface. (c) Break the closed box: leave the
   seat's outline on the runner side one step lighter than the rail's, and do not outline the seat/rail join in the darkest tone.
3. **Should:** the legs. Draw a leg at both ends (north end too, a short stub under the cap, 3 px wide) and make the south feet
   2 px proud of the apron, with a gap of at least 3 px of floor shadow between the two legs so light shows under the seat. Today
   the apron and plinth are one dark band, which is the cabinet base.
4. **Should:** the red pad on `bench-b-e`. Make it two long cushions (about 6 by 20 px each) with a 2 px gap between them,
   spanning the seat width not the rail, a lit top left row, one tuft pixel each, and the dark red lower right row. Remove the third
   panel pad on the rail so no red sits on the rail face. Match the red used on `settle-2`.
5. **Should:** at dusk the seat texture and the red pad are brighter than the stone around them. After the grain fix, check the
   dusk grey of the seat against the table top; if it is still lighter than the table, darken the seat tan one step in the dusk
   multiply only, not in the PNG.
6. **Could:** the ground shadow under both benches is a pale smear to the south only (about y 322 to 330 in the crop); extend it
   2 px along the wall side so the bench sits on the floor, as the table does.
7. **Could:** add one pixel row of stone shade (wall-side) between the bench rail and the wall so the rail does not merge with the
   dark wall edge; at present the rail's outline and the wall edge fuse into one thick line (west bench, left edge; east bench,
   right edge).
8. **Could:** keep the long-bench plank logic in mind as the reference: the side-on `bench.png` shows the right amount of grain
   (three or four seams and two knots). Match that density.

### Built: V6q11 (2026-12-16)

The fix round on the turned entry benches after review V6q10. `hand_v6q11.py` clears and redraws `bench-w.png` and
`bench-b-e.png` (28 by 64) from explicit rects, strokes and pixel lists, and refuses to run twice (hash check against the V6q9
result). `seed_bench_turned.py` and `hand_v6q9.py` stay frozen. Existing palette only. Review images `v6q11-hall-3x.png`,
`v6q11-hall-dusk-3x.png`, `v6q11-set-8x.png`; median grey day 149, dusk 93.

1. Seat grain: cross cracks, nails and the dark wear scuff gone; three planks (4, 4 and 3 px) with two long unbroken seams, the
   middle plank a half-step lighter, two knots, one lighter wear patch, a few short fine grain runs. Density now matches `bench.png`.
2. Bench not cabinet: the three framed panels are one plain plank rail with a lit top edge; a 2 px join shade (not the darkest
   tone) puts the seat lower than the rail; the lip is the lightest band; the runner side outline is one step lighter, the
   seat and rail join has no outline.
3. Legs: 3 px north stubs, south feet standing 5 px below a thin 2 row apron, 11 px of open floor between the legs.
4. Pad (`bench-b-e`): two long cushions (6 by 19 px, 2 px gap) on the seat, lit top left, one tuft each, dark red lower right,
   in the `settle-2` red; none on the rail.
5. Dusk: the seat's dusk grey is now close to the carved table top, so no palette step was dropped.
6. Ground shadow: `keyframe_hall.py` (`turned_bench_shade`) deepens the floor 2 columns along the wall side of each bench.
7. Rail and wall: the same function darkens one column of stone between each rail and the wall.
8. Grain density: matched to the side-on bench (see 1).

- **Weakest left:** the pieces are still tall and narrow at 28 by 64, so the north stubs read a little like posts; the wall side
  floor shadow is faint at 3x.

### Review: V6q12 (2026-12-16)

Verdict: better. The grain is calm, the cabinet panels are gone, the walk is clear and the palette matches the hall. But the two
benches still read as a plank slab with four posts (a pallet or a low gate lying on its side), not as benches seen lengthwise.
Judged on `v6q11-set-8x.png`, 3x crops of the entry hall (x 1000 to 1640, y 1150 to 1760) at day and dusk, against `bench.png`,
`bench-b.png` and `brimmer/settle-2.png`.

V6q10 items: 1 grain met (three planks, two seams, no cross cracks, calm at day and dusk). 2a met (plain rail, no panels).
2b only partly met: the join shade is there but the rail and seat are almost the same oak tone and width, so the seat does not read
as a lower surface. 2c met. 3 partly met: the north stubs are drawn, but see below. 4 met in shape (two cushions, no red on the
rail). 5 met (dusk seat close to the table top). 6 and 7 met but faint, see below. 8 met.

Answers: (a) Posts: confirmed. In the crop the north stubs stand above the end edge as two small dark posts (about 3 px wide, 3 to 4
px proud of the cap, crop y 132 to 148 on both benches), like bedposts or gate posts. A bench seen from the side-front would have
its north legs hidden behind the seat or showing only below it. (b) Pallet or door: also confirmed. The whole piece is one flat
tan slab of near equal brown with a thin lighter outline, a strong vertical plank pattern over the full 7 px rail and 17 px seat,
and legs only as a row of feet below. That is a door or pallet. The rail and seat read as one plane. (c) Wall-side shade: too
faint, does not spill. At 3x the stone beside the rail (west bench left edge, east bench right edge) shows no clear step, and the
floor shadow is only a thin dark line at the south feet. (d) Cushions: they read as two red pills or lozenges, not cushions: the
shape is long and rounded but flat in colour with one tuft, so they look like red inlay on the plank. (e) Grain: calm at day, calm
at dusk (no longer the noisiest piece). (f) Hall match: palette, light direction and outline weight match the table and the long
benches. The turned benches are the only pieces with this much vertical plank stripe, but it is acceptable.

1. **Must:** none.
2. **Should:** the north stubs (about x 3 to 5 and x 22 to 24, y 0 to 3 of the 28 by 64 sprite, above the cap row). Remove the
   proud part so the cap is the top edge, and let the north legs show only as a 2 row dark stub below the cap on the runner side,
   or drop them. This kills the post look, which is the main reason for the gate and pallet read.
3. **Should:** split the rail from the seat by value. Make the rail (x 2 to 8 on `bench-w`, mirrored on `bench-b-e`) one step darker
   than the seat, with the lit top cap kept, and make the seat's first two columns at the rail the 2 px join shade in a deeper
   tone. The seat should then read lighter and lower than the back, as on the side-on `bench.png`. Keep planks only on the seat;
   leave the rail as one plank with a single long seam.
4. **Should:** wall-side shade. On both benches, darken the stone column beside the rail by one more step, and make the 2 column
   floor shadow along the wall side run the full bench length, y 2 to 58, plus one extra column at the south end under the feet.
   Do this in `turned_bench_shade` in `keyframe_hall.py`. Keep it inside 2 columns so it does not spill onto the runner side.
5. **Could:** cushions (`bench-b-e`, about x 11 to 20, y 8 to 28 and y 30 to 49). Add a lit top row one step brighter than now and
   a 1 px dark red lower right row, and round the corners by one pixel, so they have height. Match the `settle-2` pad highlight.
6. **Could:** thin the vertical seat plank seams to every second one (keep the half-step lighter middle plank) so the seat reads
   less like a door at 3x.
7. **Could:** the south feet (y 58 to 63) are 3 px wide and short; make the two outer feet 1 px longer so the bench reads as
   standing on the floor with light below the seat.

No Must items. Ready for the owner's look after the Should items, or as it stands if the owner accepts the posts.

### Built: V6q13 (2026-12-16)

The fixes from review V6q12 on the turned entry benches. `hand_v6q13.py` edits `bench-w.png` and `bench-b-e.png` (28 by 64) in
place from explicit rects, strokes and pixel lists (no noise, existing palette only) and refuses to run twice (hash check against
the V6q11 result). Review images `v6q13-hall-3x.png`, `v6q13-hall-dusk-3x.png`, `v6q13-set-8x.png`; median grey day 149, dusk 93.

1. North stubs: removed; the end cap (y 4) is the top edge. No stub under the cap (the cap runs straight into the seat).
2. Rail one palette step darker than the seat (face `B`, seat `C`/`D`), lit top cap kept, one long seam; the join shade is
   deeper (`70` then `A`), so the seat reads lighter and lower than the rail.
3. `turned_bench_shade`: the wall side stone column one more step darker; the 2 column floor shadow runs y 2 to 58 (stronger
   on the near column); one extra shaded row under the south feet. Nothing spills past 2 columns.
4. Cushions (`bench-b-e`): brighter lit top row, a darker red lower right row, 1 px rounded corners (now filled with the seat
   plank, the V6q11 corners were transparent holes).
5. Seat seams thinned to every second one (the seam at x 19 is gone, two planks remain).
6. Both south legs 1 px longer (feet at y 62 to 63).

- **Weakest left:** the pieces are still tall, narrow slabs at 28 by 64, and the cushions are small at 3x so they still lean
  toward red strips; the wall side shade is subtle at dusk.

### Review: V6q14 (2026-12-16)

Verdict: close. Every V6q12 item was done and nothing spills or clashes. The benches now read as benches against the wall, though
they are still tall for their width and the cushions are still red strips. Judged on `v6q13-set-8x.png`, 3x crops of the entry
hall (x 1000 to 1640, y 1150 to 1760) at day and dusk, against the V6q11 frames.

V6q12 items: 2 (north stubs) met, the cap is the top edge and the posts are gone, which was the main gate and pallet cue. 3
(rail darker than seat) met: the rail is a clear darker band on the wall side (west bench left, east bench right) and the seat is
lighter and lower, with the deeper join shade between. 4 (wall side shade) met and now visible: a dark floor column runs the bench
length, and the stone beside the rail is a step darker; it stays within 2 columns and does not touch the carpet or the runner
side. 5 (cushions) partly met: the lit top row, dark lower right row and rounded corners are there, but at 3x they are still two
saturated red strips with little height. 6 (seat seams) met, the seat is calmer and less door-like. 7 (longer feet) met, the feet
stand clear of the floor with light under the seat.

Answers: (a) Lengthwise bench: mostly yes. The darker back rail, lighter seat and four legs with open floor between read as a
bench seen from above and in front, running along the wall. The remaining oddity is proportion, 28 by 64 reads closer to a
narrow cupboard door on legs than a seat, mainly because the seat is wide and has no front lip shadow. (b) Cushions: they read as
cushions on the east bench, red pads on wood, but long and thin like bolsters. (c) Day and dusk: no spill, no clash. Palette,
light direction and outline match the carpet, table and wall. At dusk the wall side shade is quiet but the rail and seat still
separate, and the east bench cushions stay readable. (d) Compared with V6q11: clearly better, the post and gate look is gone.

1. **Must:** none. Ready for the owner's look.
2. **Should:** none that block. If the owner finds them too door-like, shorten both benches by one tile row or widen the seat by
   2 px.
3. **Could:** give each cushion a 1 px lighter highlight in the middle of the lit top row and a short 2 px seam between the two
   pads, so they read as plump pads and not as strips.
4. **Could:** add a 1 px darker row under the seat front edge on the runner side, so the seat has a lip shadow above the apron.
5. **Could:** give the west bench one plain pad, or a folded cloth, so the two benches are not a bare one and a cushioned one, if
   the owner wants them to match.

### Built: V6r1 (2026-12-16)

The seed of the ruined hall key frame on the T plan (56 by 37). `seed_ruin.py` (frozen, refuses to overwrite without `--force`)
writes 48 pieces to `art-source/interiors/kingdom/ruin/` from explicit ASCII shapes and hand lists (no noise): floor holes
(`hole-a`, `hole-big`, `hole-plank`, `hole-long`), rubble heaps, dust, fallen beams and planks, broken trestles and stools,
stave piles, weeds, vines, cobwebs, cracks, wall gaps, and ruined variants derived from the restored PNGs (torn hangings, the six
reward objects, the tank, the board, the plaque, the cold hearths, the high seat). `keyframe_hall_ruined.py` imports the
restored composer's loading, shell and helpers, and composes the ruin by region. Review images (not committed):
`v6r1-hall-ruined-3x.png`, `v6r1-hall-ruined-dusk-3x.png`, `v6r1-hall-mixed-3x.png`, `v6r1-ruin-set-8x.png`.

- **Region split** (pixel rects from the `hall.json` regions, walls included): Foragers' Shelf, Larder, Hearth room, The Last
  Seat, Water bay, Guests' Board bay, and "shared" (great hall, hearth bay, entry hall, the room passages, the runner). A set of
  ruined regions chooses what is ruined; the rest is the restored frame pasted by region. The mixed frame (Foragers' Shelf and
  Larder restored) shows the seams at the room edges.
- **Ruined look:** a neutral dim (day 0.64, dusk 0.46, palette snapped, regions only), bare walls with wall gaps, cracks and
  vines, torn hangings, no lamps (bracket stubs), no rugs and no runner, cracked and holed floors, rubble, weeds at wall feet,
  cobwebs in corners, two daylight shafts in the great hall under a fallen roof spot, the Long Table as scattered trestles,
  planks and stools on its footprint, cold soot hearths, and each reward object broken or empty (empty basket, broken wheel,
  shattered cloche, cracked tank without water, bare board, dead wreath, broken boat, crownless stand). Scrolls stay bright.
  The aisle x 400 to 464 and the door are kept clear of holes and rubble; hall.json is untouched.
- **Median grey:** restored day 149, ruined day 100, ruined dusk 68 (restored dusk 93), mixed 100 (day).
- **Weakest for the shape pass:** the wreckage is small and thin at 3x (the table reads as scattered sticks, not a collapsed
  table); holes are plain ovals, `hole-big` is a 2x scale of `hole-a`; the dust piles are faint; the cold hearths are a flat
  dark fill; the Larder slate and the Last Seat chequer keep a strong colour under the dim; the mixed seam is a hard cut at the
  room edge (a game-side wash will cover it); the hang-stitch and tank bay pieces are dark blocks; the runner was dropped
  (no rotted remnant yet); the shafts are plain dithered bands.

### Built: V6r2 (2026-12-16)

The shape pass on the ruined hall key frame. `art-source/interiors/kingdom/hand_v6r2.py` is a one-shot (refuses a second run by
hashing the 48 V6r1 pieces) that edits and adds PNGs in `ruin/` from explicit polygons, strokes and pixel lists (no noise,
existing palette only). `keyframe_hall_ruined.py` got new placement and compose code; `hall.json`, `keyframe_hall.py` and the
restored outputs are untouched. Review images (not committed): `v6r2-hall-ruined-3x.png`, `v6r2-hall-ruined-dusk-3x.png`,
`v6r2-hall-mixed-3x.png`, `v6r2-ruin-set-8x.png`.

- **Long Table:** one hand drawn 440 by 64 picture, `table-wreck`, at (212, 164): the top fallen in three tilted slabs (west end
  on the floor, one standing trestle under it, the middle slab broken flat, the east slab cracked), two trestles thrown on their
  sides, both benches split and dropped, two stools on their sides, jagged splintered ends, a ground shadow and contact line.
- **Room floors:** each room's floor ramps are remapped in the ruin compose (wood and parquet to grey timber, the Larder slate to
  stone, the chequer one step down), then the cold dim. Missing boards with dark gaps (Hearth room, Foragers' Shelf), lifted and
  missing tiles (Last Seat), missing flags showing earth (hall and Larder), and grime drifts along every wall foot, laid by a
  run generator and clipped to the map's floor tiles.
- **Great hall:** drift runs, fallen beam and stone heaps, toppled banner poles, the herb stall, ledger stand and the lost and
  found crates drawn broken, and flag gaps. The aisle x 400 to 464 and the door stay clear.
- **Holes:** `hole-big` redrawn as its own shape with broken flag edges and a lit north lip.
- **Cold hearths:** ash heap, charred log ends, fallen grate, tipped pot with spilled ash, soot streaks on jambs and hood.
- **Shafts:** stepped hand edges in three zones, a ragged top, a lit floor patch at each foot with debris in it, dust motes, and a
  ragged roof hole (`roof-hole`) at the wall head (drawn after the dim, so it stays lit, dimmer at dusk).
- **Mixed seam:** `mixed_frame` pastes the restored regions then dresses each seam with a ruined neighbour: a stone sill
  (dark gap, lit step, worn lip) on the restored side and drifts, rubble and dust one tile into the passage mouth. Works for any
  mix of regions (spans in `SEAMS`).
- **Dark blocks:** `hang-stitch-ruin` is a torn cloth with a lit fold and frayed edge; `tank-ruin` is a cracked empty tank with
  a dry silt line, glass shards and a chip out of the pane. The runner stays absent (ruling). The tint stays neutral; the snap
  no longer lands on teal ramps.
- **Median grey:** restored day 149, ruined day 99, ruined dusk 68, mixed 100.
- **Weakest:** the dusk frame still reads mauve (the palette snap of the dim, as in V6r1); the roof holes are bright blue blobs;
  the Larder slate lost its teal and now reads as hall stone with a darker grout; the wreck is dark and heavy next to the pale
  floor; the earth gaps and herb stall canopy are the most saturated bits.

### Review: V6r3 (2026-12-16)

Verdict: not ready for the owner's look until the four Must items are fixed. At 1x the frame reads as an abandoned hall at
once (dim stone, a collapsed table, holes, weeds, two light shafts), the six rooms still tell their kinds (the Hearth room by its
wall pane and wheel, the Larder by the casks and sacks, the Last Seat by the chequer and the crownless stand, the two bays by the
tank and the board), and the aisle and door are clear. The ruin is a believable value drop (median grey 99 against 149) and the
mixed frame works. Judged on `v6r2-hall-ruined-3x.png`, `v6r2-hall-ruined-dusk-3x.png`, `v6r2-hall-mixed-3x.png` and
`v6r2-ruin-set-8x.png` against `v6q13-hall-3x.png`, with a 1x side by side and 3x crops of the table, each room, the entry hall,
the bays, the seams and dusk. Answers to the coordinator's five points: (a) confirmed, (b) confirmed, (c) confirmed, (d) confirmed
in part, (e) refuted in part (see items 1, 2, 3, 6 and 12).

1. **Must:** the Hearth room (west) and the Foragers' Shelf wood floors are olive green (crop of `hr.png` at 3x, x 40 to 380,
   y 150 to 640; the Shelf also carries teal streaks in the parquet joints). Next to the grey great hall they read as moss or slime,
   not old grey wood. Re-ramp both to a warm silvered grey brown (grey with a slight brown, hue near the hall stone, value a
   little darker than the flags), and drop the teal joint streaks on the Shelf; keep the green only in the vines and weeds.
2. **Must:** the two roof holes (great hall north wall head, about 3x x 1160 to 1230 and 1480 to 1550, y 80 to 130) are bright
   blue-grey blobs with a white core, the brightest and coolest thing in the frame, and read as moons or a mirror (`roof-hole` in
   the 8x set). Make each a jagged dark gap with a pale warm sky patch no brighter than the shaft's lit floor, broken rafters across
   it, and a lit lip only on the bottom edge; no blue. At dusk the sky patch should be the dim, not a glowing teal blob.
3. **Must:** the dusk frame reads mauve (floors in the great hall, entry, both side rooms, and the shaft pools are bright
   magenta pink at the feet, about 3x x 1100 to 1400, y 700 to 880). The ruling is a neutral tint. Remap the dusk dim to the
   neutral grey brown ramp (no purple step in the snap), and make the shaft foot pools a dim warm grey, not pink, at most one step
   lighter than the floor. Check that the value is about 68 median and the hue is within a step of the day frame's stone.
4. **Must:** the entry hall (rows 18 to 32) is ruined only by three rubble heaps, two holes and a few cracks; the north bays are
   black rectangles (the board bay at about 3x x 1400 to 1450, y 920 to 1000 is a flat black hole with white specks) and the plaque
   at the north is a dark bar with near black sockets. The rewards for the entry hall (tank, board, plaque) are the objects most
   at risk of being unreadable. Give the board bay its stone back wall and a visible torn board with two pinned scraps and the
   cork frame, as the tank bay has; give the plaque six sockets that are readable (a lit rim on each, one still holding its gem,
   which is already a blue and a rust one but is lost at 1x). Do this before the hand draw round.
5. **Should:** the table wreck (440 by 64 at 212,164) is dark and heavy but it does read as a smashed feast table, not as a
   lumber pile, only up close. At 1x it is one dark mass wider than the aisle and covers eight of the eleven rows of the north
   floor strip. Lighten its lit faces two steps (the top slabs match the Larder's floor value, so they merge), break the mass into
   two clear groups with a floor gap of about 3 tiles at the centre, and keep the cloth stub: one torn red scrap (the old table
   colour) is the only thing that says "feast". Remove the second scatter of sticks on the south (two thin planks at 3x y 640
   to 700), which adds clutter without a shape.
6. **Should:** the earth gaps are the most saturated pieces after the roof holes, but they are not an outlier; the brown earth
   ovals in the Larder (3x about x 560 to 640, y 190 to 260 in `se.png`) and the great hall (about x 1260 to 1330, y 270 to 330)
   are a red brown that matches the old cloth red. Cut their saturation about a third (toward the hall's brown grey) and break
   their outline with two flagstones so they are not ovals. The herb stall in the north strip is a bright green lump at 1x
   (the green drying rack, `ruin-set` row 2): make the herbs dry brown with two green sprigs.
7. **Should:** reward objects, one by one. Wheel, Larder cask pile, tank and boat read as broken and are good. The basket
   (Foragers' Shelf, at the west wall) is a tiny dark box and reads as nothing; the wreath is a dark ring with a tail, close to a
   noose at 3x, so make it a sagging wreath with dry brown leaves; the bell jar of the Last Seat is a lit crate. Each needs a
   contrast edge and a 1 px lit rim so it separates from the dim floor.
8. **Should:** the Hearth room and Hearth bay show a dark window with diagonal hatching where the fire was; at 1x it reads as
   a glazed window, not a cold hearth. Show the hearth mouth with the soot hood, the ash heap and a tipped pot in front, and keep
   the hatched pane only for the Hearth room's real window.
9. **Should:** the light logic of the shafts is sound in the day frame (a hole at the wall head, a lit patch near the south
   at about 45 degrees, motes), but the two shafts fall far from their holes, and the east shaft ends on the same line as the
   wreck, which hides its foot. Lay the shafts straight from each hole's mouth, shorten them to end about 3 tiles earlier, and
   have the lit patch fall on bare floor, not under the wreck.
10. **Should:** the Last Seat chequer keeps its strong dark and olive checks, the highest contrast floor in the frame, and
    the dark pits in it are squares that read as a pattern. Pull the checks one step toward the hall stone and make the missing
    tile pits irregular.
11. **Should:** the mixed seams work: the Foragers' Shelf restored beside the dim passage reads as a repaired room in a ruin,
    and the stone sill with its lit step is a good threshold. The Larder seam is the same. Two faults: the restored room is the
    only warm, bright patch and its edge at the sill is a hard cut (add a 1 tile gradient of dim on the restored floor), and the
    great hall wall on the passage side has no repair, so the restored room's wall hangings float against torn ones. Give the
    adjoining great hall wall one tile of swept floor on each side of the sill.
12. **Could:** procedural looking texture the hand draw round must replace: the diagonal rubble heaps (the same two heap
    shapes in about 20 places), the dust drifts along every wall foot (a continuous uniform brown band), the repeated pit shapes in
    the Shelf and Last Seat (dark slots of two widths), the wall vines (the same two sprites in a row), and the floor cracks
    (the same short vertical stroke). Vary each piece by hand and place them in clusters, leaving big floors bare.
13. **Could:** the cobwebs are very faint and the wall gaps in the great hall read as dark squares; add a visible web
    in two corners and give each gap rubble below it.
14. **Could:** the scrolls are the only bright white pieces in the frame, which keeps them readable (ruling), but at dusk they
    are the same white; dim them one step at dusk so they do not glow, and keep the day frame as is.
15. **Could:** compared with the restored frame there is no remaining warm accent in the great hall; the loss of the red runner
    and the red cloth leaves one brown grey. One faded red thing (a torn banner on a fallen pole, near the lectern) would give the
    eye a place, without the runner (ruling).

### Built: V6r4 (2026-12-16)

The fixes from review V6r3 on the ruined hall key frame. `art-source/interiors/kingdom/hand_v6r4.py` is a one-shot (refuses a
second run by hashing the 16 V6r2 pieces it rewrites) with explicit rects, strokes, polygons and pixel lists, existing palette
only; compose, dim and remap changes are in `keyframe_hall_ruined.py`. `hall.json`, game code and the restored frame are
untouched. Review images (not committed): `v6r4-hall-ruined-3x.png`, `v6r4-hall-ruined-dusk-3x.png`, `v6r4-hall-mixed-3x.png`,
`v6r4-ruin-set-8x.png`. Median grey: restored day 149, ruined day 100, ruined dusk 68, mixed 100 (V6r2: 99 and 68).

1. **Floors (Must):** the Hearth room and Foragers' Shelf floors map to the timber ramp and snap to a small wood set (timber 1 to
   3, wool 2, stone 1), so the boards are a silvered grey brown (brown grey with pale grey grain) and the teal joint streaks are
   gone. Green stays in vines and weeds only. The dim snap no longer lands on teal, blue or purple ramps.
2. **Roof holes (Must):** `roof-hole` redrawn as a jagged dark gap with a small warm dim sky patch (timber 2 and 3, no brighter
   than the shaft), three broken rafter ends across it, a lit lip on the bottom edge only. No blue. Dimmer at dusk.
3. **Dusk (Must):** every ruined region is first dimmed as by day (neutral candidate set for brown and grey sources), then a plain
   neutral multiply (0.70, 0.69, 0.67) makes dusk, with no palette snap, because the palette has no mid neutral between stone 1
   and wool 2 and the nearest snap was the purple wool 1. Shaft foot pools are a warm grey, one step above the floor. A game
   side wash would do the same at run time.
4. **Bays and plaque (Must):** `board-ruin` has a stone back wall in a cracked timber frame, a torn cork patch, three pinned
   scraps and one hanging by a single pin. `plaque-ruin` has six readable sockets with lit rims and empty dark centres (all six
   empty, as the package says; the blue and rust gems are gone). Water bay: the cracked empty tank reads, the bay cobwebs were
   removed so they no longer net over it and the board.
5. **Table wreck:** two groups with a 64 px ragged floor gap on the x 400 to 464 aisle line, timber one step lighter, one torn red
   cloth scrap kept, the thin south planks removed.
6. **Earth gaps and herb stall:** `flag-gap` redrawn with a jagged broken flagstone edge, grey brown earth (timber 1 and 2, no
   soil reds). The stall is brown wood with dry brown herbs and two green sprigs.
7. **Rewards:** the basket (tipped wicker with a torn weave, handle stub, dry stems), the bell jar (lit rim, shards) and the wreath
   (a half unwound twig ring, three strands, loose ends, a ribbon scrap on the floor, no loop) each have a 1 px lit rim.
8. **Cold hearths:** both redrawn as a soot black firebox under a grey soot hood with a lit lip, an ash heap, charred log ends and
   a tipped pot with spilled ash; no hatch, no grid.
9. **Shafts:** straight down from each roof hole (x 252 and 574, y 98 to 146), shorter, the lit patch on the bare floor north of
   the wreck.
10. **Last Seat:** the chequer is pale grey pink and brown (near the hall stone), `tile-gone` and `tile-lift` redrawn as
    irregular pits.
11. **Mixed seams:** a 1 tile value gradient (a plain multiply, hue kept) on the restored side of each seam; one swept floor tile
    on the shared side of the sill, the spill of drifts and rubble moved one tile out.
12. **Could 13, 14, 15 done:** bigger corner cobwebs; rubble under the five wall gaps; scrolls one step dimmer at dusk only; the
    banner on the fallen pole near the lectern is faded red (`pole-banner-red`). Could 12 (procedural texture) is left for the
    hand draw round.

- **Weakest:** the dusk frame is a multiply, not palette steps; the shaft bodies are faint columns (only the foot pools read); the
    roof hole's sky patch is dim and small; the Larder slate still has olive dark patches; the cold hearths are small and dark at
    1x; the board and the wreath read only at 3x.

### Review: V6r5 (2026-12-16)

Verdict: ready for the marks and hand draw rounds. No Must items. The V6r3 Musts are met: the Hearth room and Foragers' Shelf
floors are a silvered grey brown (no teal, no green outside the vines), the roof holes are dark jagged gaps with a dim warm sky
patch and no blue, the dusk frame is a neutral grey brown (no mauve, shaft pools no longer pink), and the board bay and plaque
now read (stone back wall, cork frame, scraps, six sockets with lit rims). At 1x the frame reads as an abandoned hall at once
(dim stone, two broken table halves, holes, weeds, a cold hall). Judged on `v6r4-hall-ruined-3x.png`,
`v6r4-hall-ruined-dusk-3x.png`, `v6r4-hall-mixed-3x.png` and `v6r4-ruin-set-8x.png` against the V6r2 images and
`v6q13-hall-3x.png`, with a 1x whole frame and 3x crops of the table, the entry hall, the Hearth room, the Last Seat, the Larder
and dusk. Answers to the coordinator's look: (a) confirmed, (b) confirmed in part, (c) confirmed (see items 1, 2 and 3).

V6r3 items: 1 met, 2 met, 3 met, 4 met, 5 mostly met (two groups and a gap, but see item 1 below), 6 met, 7 met (wreath no
longer a noose; basket and bell jar read at 3x), 8 met at 3x (small at 1x), 9 met, 10 met, 11 met, 13 to 15 met, 12 left for
the hand draw round by design.

1. **Should:** (a) confirmed. The table wreck (both halves, about 3x x 660 to 1900, y 540 to 700) reads olive or green grey at 1x,
   a cooler and greener hue than the hall stone and the oak of the restored table. It looks like mossy slabs, not old oak, and it
   is the largest mass in the frame. Shift its planks to a silvered brown (the same hue family as the Hearth room boards),
   keep the lit faces one step above the stone, and leave the grey only in the grain lines. The red cloth scrap is right.
2. **Should:** (b) confirmed in part. The two shafts are now a pale floor patch (about 3x x 700 to 830 and x 1700 to 1830,
   y 190 to 330) with a darker band below, and the dim body from the hole down is nearly invisible, so at 1x the patch reads as a
   bleached floor, not light from the hole. The hole, the patch and the motes do still line up under each other, so the logic is
   recoverable. Add a faint two step lighter column of floor and wall between each hole and its patch (a dither on every other
   pixel), or a narrow lit streak on the wall face under the hole, so the eye connects them.
3. **Should:** (c) confirmed. The Larder slate (the chequer floor, about 3x x 1700 to 2150, y 1250 to 1450) is a dark olive
   green grey with lighter pink grey diamonds, the one remaining green floor and cooler than the Shelf and the Last Seat. Shift
   the dark checks to the same grey brown as the hall stone so only the cask, sacks and shelves carry colour.
4. **Should:** the Hearth room boards are now lighter and yellower than the hall flags (a warm tan at 1x), so the west bay looks
   like a lit room next to the dim hall. Pull the boards one step darker and one step greyer, so the Foragers' Shelf and the Hearth
   room sit at the same value as the Larder.
5. **Should:** the cold hearths and the Hearth room's window are at best small dark shapes at 1x (the hearth at about 3x x 260 to
   400, y 190 to 250 in the Hearth room). Raise the soot hood's lit lip one step and put the ash heap two tiles wide so the
   hearth reads at 1x.
6. **Could:** the water bay tank and the board bay are fine at 3x, but the board is smaller than the bay and its scraps are one
   pixel each at 1x; make two scraps two pixels wide.
7. **Could:** the vines are all one bright green, the highest chroma in the frame. Take them one step darker and make half of
   them dry brown, so the weeds stay a small accent.
8. **Could:** the dusk frame is a flat multiply, as agreed. The scrolls are one step dimmer and still the brightest thing, which is
   right; no change.

Procedural textures the hand draw round must replace, concretely:

- the diagonal rubble heaps: the same two or three shapes in about 20 places (great hall floor, both bays, passages);
- the dust drifts along every wall foot, a continuous uniform brown scalloped band (dark triangles under the wall in the great
  hall, entry hall and both side rooms);
- the floor pits: the Hearth room and Shelf slots (dark horizontal bars of two widths, about 10 in the Shelf) and the round
  craters in the great hall and the Shelf (the same oval, about 8 times);
- the floor cracks: the same short vertical stroke, plus the cracked flagstone joints that repeat one pattern across the hall;
- the wall vines (the same two sprites, about 12 times) and the grass tufts on the floor (one sprite);
- the wall gaps and the wall breach (the same dark patch with the rubble below);
- the table plank grain (identical horizontal line rows on both halves and the stub);
- the Last Seat chequer tiles and its irregular pits (the same four pits);
- the ash and soot spill around the two hearths and the cobwebs (the same four corner webs).
Vary each by hand and cluster them, leaving the big floors bare.

### Built: V6r6 (2026-12-16)

The V6r5 fixes and the floor marks round on the ruined hall key frame. `art-source/interiors/kingdom/hand_v6r6.py` is a one-shot
(refuses a second run by hashing the six V6r4 pieces it rewrites) with explicit spans, polylines and pixel lists, existing
palette only; it also writes `marks-v6r6.json` (5623 pixels before the one-mark-per-pixel merge). Compose changes are in
`keyframe_hall_ruined.py`. `hall.json`, game code and the restored frame are untouched. Review images (not committed):
`v6r6-hall-ruined-3x.png`, `v6r6-hall-ruined-dusk-3x.png`, `v6r6-hall-mixed-3x.png`, `v6r6-ruin-set-8x.png`. Median grey: ruined
day 100, dusk 68, mixed 100, restored 149 (all unchanged from V6r4).

Part A (V6r5 items):

1. **Table wreck:** the lit timber steps are now wool steps, so after the dim the planks are a silvered brown (timber 2 and a
   grey brown) with no olive.
2. **Light logic:** a dithered column (every other pixel, a narrow core) runs from each roof hole to its floor patch.
3. **Larder:** the dark checks sit at the hall stone grey brown and the light checks one step above; no green floor anywhere.
   The Larder now reads a little lighter than the hall at dusk (a leftover).
4. **Hearth room boards:** greyer (hall stone value) with a few tan boards kept for grain.
5. **Cold hearths:** the hood lip is one step brighter across the full width and a five row ash fan runs wider than the firebox.
6. **Coulds:** board scraps A, C and E are one pixel wider; vines are one step darker, with `vine-wall` and `vine-corner` variants
   (dark green, dry brown, half dry, mirrored), picked by hand per placement (6 dry, 4 half, 10 dark green of 20).

Part B (marks round, floors only): the uniform drift band, the repeated crack stroke, the round craters (`hole-a`, `hole-big`) and
the dust blobs are no longer drawn. Hand placed instead, by explicit lists: **drifts** about 150 spans (thick triangles in every
corner, thin streaks along wall feet, none on the aisle), **cracks** 60 polylines along flag joints (rows 143, 191, 239 and the
16 px columns) with branches, in all rooms, passages and the entry hall, **stains** 12 damp patches (rim and dark core),
**scuffs** about 50 dashes on the old walk lines (passages, hall centre line, the aisle edges) plus 10 thin pale streaks, and
**36 dry leaf flecks** in the two shaft pools and under the holes. No marks on scrolls (floor tiles only).

- **Weakest left:** the thin wall foot drifts merge into the wall foot shadow and barely read; the stains under rubble are hidden;
  the hand draw round still owns the piece textures (rubble, pits, vines, chequer, plank grain, ash, cobwebs, wall gaps).

### Built: V6r7 (2026-12-16)

The hand draw round on the ruined hall pieces. `art-source/interiors/kingdom/hand_v6r7.py` is a one-shot (refuses a second run by
hashing the 17 V6r6 pieces it reads and by checking that no V6r7 piece exists): pixel rows with one glyph per palette step, explicit
dash, split and pixel lists, no loops that generate texture (the only loops remove the old repeated grain streaks before the hand
grain is placed), no random, existing palette only. New PNGs sit next to the old ones in `ruin/`; the old rubble, board gap, hole,
vine, weed, wall gap and cobweb pieces stay as files but the frame no longer uses them. `keyframe_hall_ruined.py` assigns the new
pieces by hand per placement (dictionaries keyed by position). `hall.json`, game code and the restored frame are untouched. Review
images (not committed): `v6r7-hall-ruined-3x.png`, `v6r7-hall-ruined-dusk-3x.png`, `v6r7-hall-mixed-3x.png`, `v6r7-ruin-set-8x.png`.
Median grey: ruined day 100, dusk 68, mixed 100, restored 149 (unchanged).

Counts per kind (pieces drawn, then placements):

1. **Rubble heaps:** 7 new heaps (`rubble-d` to `-j`, 9 to 25 px wide, each with its own stones, a lit top, a contact shadow and loose
   chips) plus the one big `rubble-c`; 42 placements assigned by hand (the old `rubble-a` and `-b` are no longer used).
2. **Pits:** 12 broken-board pits (`bh-a` to `-l`, 16 placements in the Hearth room and Shelf), 3 broken-flag holes (`hp-a` to `-c`,
   4 placements), 1 long hole (`hl-a`), 4 missing chequer tiles (`tg-a` to `-d`, one per placement). Ragged edges, splinters, a lit far lip.
3. **Vines and grass:** 6 wall vine runs (`vw-a` to `-f`, 15 placements) and 4 corner vines (`vc-a` to `-d`, 5 placements), still
   coloured per placement (dark, dry, half dry, mirrored) at compose time; 5 new grass tufts (`weed-c` to `-g`), with `weed-a`, `-b`
   and `-tall` kept, over 34 placements.
4. **Wall gaps:** 5 gaps (`wg-a` to `-e`), each its own outline; the spill under each is its own heap from item 1.
5. **Table wreck:** `table-wreck-r7`, the repeated grain streaks removed and 665 grain, knot, split and chip pixels placed by hand on
   the four slabs (the two halves no longer share rows).
6. **Last Seat chequer:** `marks-v6r7.json`, 346 pixels: 11 chipped corners, 5 cracked tiles, grime runs along 25 joints, plus the four
   different tile pits from item 2.
7. **Hearths:** `hearth-cold-r7` and `hearth-wide-cold-r7`, 338 hand shaped ash and soot pixels, a left spill on the narrow hearth and a
   central heap with a toppled stone on the wide one, soot streaks on the hoods that differ.
8. **Cobwebs:** 4 webs (`cw-a` to `-d`, different span and sag, `-d` torn), 14 placements, right corners mirrored.

- **Other stamps, not done (leftovers):** `flag-gap` (6 placements, one shape), `tile-lift` (5), `plank-a/-b/-c`, `debris-beam` (7),
  `crack-wall`, and the `rubble-a`, `dust-a`, `crack-b` pieces the mixed-frame seams still use for the restored rooms.
- **Weakest:** the long hole reads as a plain dark oval at 1x, the new vines are close to each other at 1x, and the hearth soot is
  faint under the dim.

### Review: V6r8 (2026-12-16)

Verdict: one Must (the Larder floor). Everything else is Should or Could. At 1x the frame reads as an abandoned hall at once (cold
stone, two broken table halves, roof holes with light, weeds, holes in the floors), and each room shows its own kind: the Shelf and
Hearth room as boarded floors with pits, the Last Seat as a chequer with chipped tiles and a throne, the Larder as casks, sacks and
shelves. Judged on `v6r7-hall-ruined-3x.png`, `v6r7-hall-ruined-dusk-3x.png`, `v6r7-hall-mixed-3x.png` and `v6r7-ruin-set-8x.png`
against `v6r4-*` and `v6q13-hall-3x.png`, with 3x crops of every room, the entry hall, both bays and the table, and a dusk and a
mixed look.

V6r5 items: 1 met (table is a silvered brown), 2 met (the dithered column joins hole, patch and motes), 3 met in hue (no green) but
see Must 1, 4 met (Hearth room boards now at hall value), 5 mostly met (hood lips read at 3x, the ash fans read; soot is still faint
at 1x), 6 met, 7 met (vines dark, dry and half dry), 8 no change needed.

Coordinator's look (Larder pale): confirmed, with one correction. Mean grey of the floor, ruined day: Larder 92.9, Last Seat 93.0,
hall 88.2, Hearth room 88.7, Shelf 86.0 (V6r4 Larder was 63.3, so it went from too dark to the brightest floor). The mean is only
about 5 over the hall, but the floor reads much paler than that because the light checks now form big merged, lobed pale masses (the
chequer lost its grid and looks like bleached flags), with soft edges and a mid grey rather than the hall's grain, and the dark
checks are only slightly darker. It is the brightest large area in the frame after the shaft pools, and at dusk it still glows
(63.7 against the hall's 61.9). In the mixed frame the restored blue grey Larder makes it look as if the pale floor is what the
restore is the cleaner copy of; it should read dimmer and dustier than the restored one.

Must:

1. **Larder floor:** pull the light checks two steps down toward the hall stone (so the light and dark checks differ by one clear
   step, not two) and restore a visible dark joint grid between the checks. Aim for mean grey 86 to 88 day (the hall's value), and
   keep the floor a grey brown, not a pale grey pink. Then the soft pale masses stop being the brightest floor.

Should:
2. **Hearth room and Shelf pits (`bh-a` to `-l`, 16 placements):** at 1x they are all the same dark maroon oval with a thin rim; 10
   to 12 of them read as blobs spotted on the floor, as the V6r5 "round craters" did. Give about half a lit far lip and a visible
   splintered board end (a pale line on two sides), make four of them elongated along the board run (a plank gap, not an oval), and
   put no two of one shape in the same column of boards.
3. **Wall gaps over the two shaft holes (the top wall at about 3x x 660 and x 1490):** the two roof or wall breaches (dark star with
   a beam laid across) are the same size and the same silhouette, and they sit one under each of the matching shafts, so they read
   as a pair of copies. Make the right one smaller and lopsided, with no crossing beam, the beam on the left only.
4. **Broken flag holes (`hp-a` to `-c`, 4 placements):** the same grey gravel in the same ragged brown hole appears four times in
   the hall (about 3x x 130, 460, 1240, 1440 in the table crop). Give each a different outline, and leave gravel in two and a bare
   black cavity in one.
5. **`debris-beam` (7 placements):** the same long diagonal beam shows in 7 places (the hall corners, the Hearth room, the Larder
   foot, the Shelf); twice it sits on a hole in the same pose. Draw two more variants (a short splintered stub, a beam with a
   cross joint), and mirror one or more per placement. `plank-a/-b/-c` are the same family and read as repeats in the Hearth room
   and Shelf; vary them with it.
6. **`hl-a`:** confirmed a plain dark oval at about 3x x 1200 to 1260, y 320 (north of the aisle). Add a splintered flag rim on
   two sides and a lit lower lip, or replace it by a `hp` style hole with a different edge.
7. **Hearth soot:** confirmed faint at 1x in the Hearth room and Shelf. Raise the hood's soot streaks and the ash fan one more
   step, so the two hearths read at 1x.

Could:
8. **`flag-gap` (6) and `tile-lift` (5):** the same short dark gap and lifted tile each time; in the hall they sit on the
   joint lines and do not shout, but vary the lengths and turn two by 90 degrees.
9. **Vines:** at 1x the 15 wall runs are the same green or brown dash on the wall cap; make every third one longer and trailing to
   the second wall row, and put two over a window frame. The corner vines are fine.
10. **`crack-wall`:** the same wall crack in the hall wall; mirror it or shorten it in the bays.
11. **Mixed frame seams (`rubble-a`, `dust-a`, `crack-b`):** at 3x they do not clash, and the heaps at the bay doors are small;
    swap `rubble-a` for a `rubble-d` to `-j` heap at each of the two door seams so the last old stamp is gone. Dust at the doors is
    fine.
12. **Black drapes:** the same dark fringed drape hangs in the Hearth room, the Shelf and the Larder at about the same size; one
    could be torn short.
13. **Dusk:** the neutral multiply holds, the scrolls stay the brightest, and the Larder is the only floor that keeps glowing (fixed
    by Must 1). No other change.

Hand draw round status: not complete. Rubble, cobwebs, table grain, chequer marks, vines in kind and the wall gaps are by hand and
read as varied at 3x. Pits, the four flag holes, the beams, the wall gap pair, the long hole and the leftover flag-gap, tile-lift
and plank stamps still repeat noticeably. Items 2 to 6 are the ones the owner would see.

### Built: V6r9 (2026-12-16)

The V6r8 fixes, which also finish the hand draw round on the ruined hall. `art-source/interiors/kingdom/hand_v6r9.py` is a one-shot
(refuses a second run by hashing the 18 V6r7 pieces it reads and by checking that no V6r9 piece exists): pixel rows with one glyph per
palette step, explicit pixel patches and span lists, no random, existing palette only. 35 new PNGs sit next to the old ones in `ruin/`
and `marks-v6r9.json` (8598 pixels). `keyframe_hall_ruined.py` assigns them by hand per placement. `hall.json`, game code and the
restored frame are untouched. Review images (not committed): `v6r9-hall-ruined-3x.png`, `v6r9-hall-ruined-dusk-3x.png`,
`v6r9-hall-mixed-3x.png`, `v6r9-ruin-set-8x.png`. Median grey: ruined day 100, dusk 68, mixed 100, restored 149 (unchanged).

Done:

1. **Must, Larder floor:** the whole slate is one grey brown (hall stone value); the soft pale masses are gone. A hand placed dark joint
   grid (9 horizontal and 10 vertical joint lines, a few gaps) and 36 lit checks (a one step lighter square in a chequer, four inset
   variants) now carry the pattern, plus 10 chipped joint corners. Mean floor grey, ruined day, on the floor tiles of each room (same
   mask for all): Larder 86.9 (V6r7 90.2), hall 89.1, Hearth room 87.9, Shelf 90.0, Last Seat 93.2. Dusk: Larder 60.2 (V6r7 62.4), hall
   61.1, so it no longer glows. Mixed frame: the Larder is restored there, the ruined rooms are unchanged.
2. **Pits:** 4 elongated plank gaps along the boards (`bh-m` to `-p`, 22 to 40 px, a lit far lip, splintered ends) and 6 pits with a pale
   splintered rim on two sides (`bh-a2`, `-c2`, `-e2`, `-f2`, `-h2`, `-j2`); 16 placements, no piece repeats.
3. **Roof hole pair:** `roof-hole-b` (24 x 23, lopsided, beam on the left only) replaces the right one at x 561.
4. **Broken flag holes:** `hp-a2` and `hp-e` with gravel, `hp-c2` with a few pebbles, `hp-d` a bare black cavity; four outlines.
5. **Beams and planks:** 4 new beams (`db-a` to `-d`) and 7 mirrors; the 7 `debris-beam` placements are 7 different pieces or mirrors.
   3 new planks (`pl-d` to `-f`) and mirrors of `plank-a`, `-b`, `-c`, `pl-e`; 13 placements, neighbours differ.
6. **`hl-b`:** splintered rim on both ends and a lit lower lip replace `hl-a`.
7. **Hearth soot:** soot boxes one step darker (stone 1 to 0, 7 boxes) and the ash fan one step lighter (`hearth-cold-r9`,
   `hearth-wide-cold-r9`).
8. **Could, partly:** `flag-gap-t` (2 placements) and `tile-lift-t` (2) turned 90 degrees; `crack-wall-m` mirrored at 3 bay placements.

- **Leftovers (Could 8 lengths, 9, 11, 12):** no varied lengths of `flag-gap` and `tile-lift`, no longer vines or vines over windows, the
  mixed seams still use `rubble-a`, the three black drapes are unchanged.
- **Weakest:** the Larder chequer now reads as clean square tiles, tidier than the rest of the ruin; the new beams `db-a` to `-d` are
  small hand drawn shapes that are plainer than the old long beam; the flag-gap and tile-lift turns are only rotations.

### Review: V6r10 (2026-12-16)

Verdict: one Must (the Larder floor kind). The rest is Should or Could. At 1x the frame still reads as an abandoned hall at once (cold
stone, two broken table halves, light shafts through the roof, holes, weeds, dark drapes), and the Larder no longer glows. Judged on
`v6r9-hall-ruined-3x.png`, `v6r9-hall-ruined-dusk-3x.png`, `v6r9-hall-mixed-3x.png` and `v6r9-ruin-set-8x.png` against `v6r7-*` and
`v6q13-hall-3x.png`, with the whole frame at 1x, 3x crops of the Larder (beside the restored one), the Last Seat, the Shelf, the
Hearth room and the hall, and the dusk and mixed frames.

V6r8 items: 1 met in value (Larder floor now sits at the hall's grey, no pale masses, no dusk glow) but see Must 1; 2 met (the Hearth
room has plank gaps along the boards and rimmed pits, no two alike); 3 met (the right breach is smaller and lopsided, the pair no
longer copies); 4 met (four different holes, one gravel, one pebbles, one bare black); 5 met (the beams and planks differ, none sits
twice in one pose; the new short beams are plainer but fine); 6 met (`hl-b` has a rim and reads as a hole); 7 met (the hood soot and the
ash fan read at 1x); 8 and 10 partly met (turned, not varied in length); 9, 11 and 12 not done (listed as leftovers, still Could);
13 met (dusk neutral, scrolls brightest, no glowing floor).

Coordinator's look (Larder too clean and too like The Last Seat): confirmed. In V6r9 the Larder floor is a regular grid of square
checks, about 16 px a side, in a light and a dark step that alternate, with a straight dark joint grid, a few chips at the corners and
one hole. The Last Seat is the same thing at the same size in a near identical grey brown. The two rooms now differ only in their
furniture, and the Larder is tidier than the hall, whose flags are irregular and cracked. The restored Larder in v6q13 is the opposite
of a chequer: a pale blue grey slate of irregular, rounded flags of several sizes, no straight joint lines at all, with a faint
mortar line and a few joints that do not meet. The ruin has lost the slate kind; it kept the value and swapped the pattern for the
other room's. A chequer is also an order the player expects to be broken by ruin, and here it is nearly whole. What would fix it:
redraw the Larder floor as slate. Irregular flags of 3 or 4 sizes (about 12 x 10 to 24 x 16) in a running bond with the joints
offset, rounded corners, each flag given its own step (not an alternation) across three close greys, a slightly cooler grey than the
hall stone (one step toward blue, still neutral under the multiply), a few flags cracked across or missing a corner, and only a thin
dark joint where flags break. Drop the lit one step checks and the straight 9 by 10 joint grid. Keep the Last Seat as the only
chequer, and keep it more broken than it is (see Should 3).

Must:

1. **Larder floor (the kind):** replace the square chequer by irregular slate as above, so the restored room (blue grey slate) and the
   ruined room (a duller, cracked version of it) are the same kind, and the Larder and The Last Seat stop sharing a pattern. Keep
   the mean grey at the hall's value (about 87 day), and keep the dark joint, the hole, the gravel and the chips by hand.

Should:
2. **Mixed frame:** with Must 1 done, check that the Larder reads as the same floor before and after the restore (slate to slate, not
   chequer to slate). At present the ruined Larder in the Larder-ruined frame jumps from squares to blue slate.
3. **Last Seat chequer:** it is nearly as regular as the Larder is. Break it more: skip or sink about five checks to bare joint or
   dark, crack two across, and let a pile of fallen stone sit on one more check, so the chequer is the hall's own kind but
   visibly ruined.
4. **Shelf pits:** the Hearth room plank gaps now read well, but the Shelf (the left room) still shows three or four round dark
   ovals (`bh-` pits near the lower left and right) of one size. Swap two for plank gaps or give them the lit lip.
5. **Plank gaps in the Hearth room:** six or seven dark horizontal slots of similar length lie at about the same angle; vary two in
   length and turn one 90 degrees, so they do not read as a set.

Could:
6. **Leftovers from V6r8 Could 8, 9, 11, 12:** varied `flag-gap` and `tile-lift` lengths, longer vines (every third, two over a
   window), a `rubble-d` to `-j` heap at the two mixed door seams instead of `rubble-a`, and one black drape torn short.
7. **Short beams `db-a` to `-d`:** plain beside the long beam; add one cross joint or a nail to one.
8. **Hall breaches:** the left roof breach still has the beam laid across and the right is smaller; fine, but the left one could lose
   one of its pale rim stones.

Hand draw round status: complete for the hall pieces. Pits, holes, beams, planks, the wall gaps, the long hole, cobwebs, rubble, vines
and the chequer marks are all by hand; no stamp repeats noticeably in the hall, the Hearth room or the Larder at 1x or 3x. The only
repetition left is of kind, not of stamp: the two chequers (Must 1) and the group of Hearth room slots (Should 5). Once Must 1 is
done and the room is looked at again, it is ready for the owner's look.

### Built: V6r11 (2026-12-16)

The V6r10 fixes. `art-source/interiors/kingdom/hand_v6r11.py` is a one-shot (refuses a second run once `ruin/bh-q.png` exists): explicit
spans, rectangles and polylines and pixel rows, no random, existing palette only. It writes `marks-v6r11.json` (2650 floor marks) and 5 new
PNGs in `ruin/`. `keyframe_hall_ruined.py` now reads `marks-v6r11.json` instead of `marks-v6r9.json` (the V6r9 Larder chequer marks are no
longer read; the file stays). `hall.json`, game code and the restored frame are untouched. Review images (not committed):
`v6r11-hall-ruined-3x.png`, `v6r11-hall-ruined-dusk-3x.png`, `v6r11-hall-mixed-3x.png`, `v6r11-ruin-set-8x.png`. Median grey: ruined day 100,
dusk 68, mixed 100, restored 149 (unchanged).

Done:

1. **Must, Larder floor as slate:** the restored slate pattern (irregular flags on joints, the `floor-hall-slate` tile) now runs through the
   ruin dim instead of being flattened (`FLOORMAP` and `SLATE_LEVEL` in `keyframe_hall_ruined.py`). 21 flags each get their own grey (hall
   stone wool 2 for 14, lit wool 3 for 7), the joints dim to a dirty brown with thin dark gaps, so ruined and restored are the same floor. By
   hand: 5 cracks across flags (one with a branch), 2 flags with a missing corner (bare dark with a dim ring), 1 sunk flag (stepped down, dark
   rim), and grime in the joints near the walls (10 rectangles). The chequer and the 9 by 10 joint grid are gone. Mean floor grey, ruined day
   (floor tiles, my mask): Larder 85.4, hall 88.5 (the V6r9 report used a slightly different mask: Larder 86.9, hall 89.1). Dusk: Larder 58.9,
   hall 60.6, so it does not glow. A cooler grey (stone 2) read green olive in the hall light and was dropped: the palette has no cooler
   neutral, so the slate is only cooler by its dirty brown joints and the lit flags.
2. **Mixed frame:** the Larder is restored there (slate), the ruined rooms are unchanged, and the ruined Larder is slate, so the room goes from
   slate to slate whichever way it is restored.
3. **The Last Seat chequer:** 5 checks sunk to bare joint (dark core, dim ring), 2 cracks across checks, and `rubble-j` fallen stone on one more
   check (802, 238).
4. **Shelf pits:** `bh-b` and `bh-i` replaced by two plank gaps, `bh-q` (27 px) and `bh-r` (18 px, slanted); the round pits left are the three
   with a pale rim and the small `bh-d`.
5. **Hearth room slots:** `bh-m` replaced by the long `bh-s` (40 px), `bh-n` by the slanted `bh-t`, and `bh-g` turned 90 degrees (`bh-g-t`).

- **Already done:** the mixed door seams use `rubble-e` and `rubble-i` (not `rubble-a`) since V6r4.
- **Leftovers (Could):** varied `flag-gap` and `tile-lift` lengths, longer vines, one drape torn short, a nail on one short beam, one pale
  rim stone off the left roof breach.
- **Weakest:** the lit flags are a few large pale blocks, brighter than the hall's flags, and the dark joint gaps are fainter than in the
  restored room because the mean grey had to stay near the hall's.

### Review: V6r12 (2026-12-16)

Verdict: no Must. The ruined hall key frame is ready for the owner's look. Judged on `v6r11-hall-ruined-3x.png`,
`v6r11-hall-ruined-dusk-3x.png` and `v6r11-hall-mixed-3x.png` against `v6r9-*` and `v6q13-hall-3x.png`, with the whole frame at 1x and 3x
crops of the Larder (day, dusk, mixed, beside the restored one), the Last Seat, the Shelf and the Hearth room.

V6r10 items: 1 met (the Larder floor is irregular slate, flags of several sizes with faint joints, no square grid, no chequer); 2 met (the
mixed frame goes from slate to slate; the restored room is bluer and cleaner but the same kind of floor); 3 met in part (five checks are
sunk, two cracked, one rubble heap, but see Should 2); 4 met (the Shelf now has two plank gaps among the pits, no row of identical ovals);
5 met (the Hearth room slots now differ in length and angle, one turned, one slanted, one long); 6 to 8 still Could, listed as leftovers.

The Larder against The Last Seat: distinct. The Last Seat is a hard grid of brown squares with dark joints; the Larder is a soft grey
slate with rounded flags and only pale dashed joints. They no longer read as one pattern at 1x or 3x. Against the restored Larder it is
the same floor: the same flag shapes and the same joint layout, dulled to the hall's grey and cracked. Dusk is neutral, no glow.

The 7 lit flags at 1x: they show, but they do not clash. They read as worn, pale patches (three at the left edge and the centre, one
near the barrels) in a floor that is otherwise a flat grey, a little like light on stone. They are lighter than the hall flags and a
touch flat in shape, so they are the one thing in the room that looks drawn rather than worn. Not a Must. Because the Larder is the
room restored next, a lit patch that goes bright once restored is no loss.

Should:

1. **Lit flags:** pull the two largest (left edge by the door seam, and the one left of the barrels) down one wool step, or break each
   with one crack and a chipped corner, so they read as worn flags and not as pale blocks. The other five are fine.
2. **Last Seat sunk checks:** the five sunk checks are tidy dark squares with a thin ring and read as a pattern of dark tiles, not
   as holes. Take one corner off two of them (a missing chip into the neighbouring check) and give one a pale lip, so they look broken.
3. **Larder joints:** the dark joints are fainter than the restored room's, as the fixer says. Add three or four short dark joint runs
   where flags break (by hand), no more, so the slate is still visible after the mean grey is kept.

Could:
4. The leftovers from V6r10 Could 6 to 8: varied `flag-gap` and `tile-lift` lengths, longer vines, one drape torn short, a nail on one
   short beam, one pale rim stone off the left roof breach.
5. The Larder hole at the top (bare gravel patch under the left wall) sits the same dark ring as the hall holes; fine, but one
   plank edge across it would tie it to the Hearth room.
6. The Shelf and Hearth room are close in value and joint colour; a slightly darker board line in the Shelf would tell them apart.

Hand draw round status: complete. Nothing new clashes at 1x. The Last Seat chequer is still the most regular floor in the frame, which
is right for a different floor kind, but see Should 2.

### Owner ruling: V6s, the hall in game (2026-12-17)

1. **Baked region pictures.** The approved key frames (`keyframe_hall.py` restored, `keyframe_hall_ruined.py`
   ruined) go into the game as baked pictures cut by the seven regions (six rooms and "shared"), each region with a
   ruined and a restored picture. Every hand mark stays, so the hall equals the approved frames. This is not the
   Outpost's plan-from-sheets route (V6k2). Stardew's way (ruined and restored map tiles patched per area) was the
   other option and was not taken.
2. **Swap by `Hall.completedRooms`:** a room's region shows restored once that room is done. "Shared" stays ruined
   until the last room is done (handoff 2026-12-16d, note 40 decisions 3 and 6).
3. Pieces a person can stand behind are drawn in front of the player by foot row, so depth reads as in the rest of
   the game; collision stays the map's.

### Built: V6s1 (2026-12-17)

The hall in game as baked region pictures (ruling V6s), no art changed and `hall.json` untouched.

- **Export:** `kingdom/bake_hall.py` composes the restored and ruined day key frames at 1x without the review figures
  and cuts them by the seven region rects (walls included; "shared" is the whole map with the room rects clear).
  `export.py hall` packs `art/interiors/interior-hall-<region>` (restored and ruined), `-seams` and `-fronts`, and
  writes `src/content/hall-art.json` (rects, rooms, seams, fronts, lamps, windows).
- **Game:** `src/core/hall-art.ts` picks each region's state from `Hall.completedRooms`; "shared" is ruined until all
  six rooms are done. `drawHall` (`farm-draw.ts`) draws the pictures with the ground, so a room finished at its scroll
  shows as soon as the hand-in panel closes (the scene redraws on resume), not only on the next entry.
- **Seams:** one picture per seam room (Foragers' Shelf, Larder, Hearth room, Last Seat): the pixels the key frame's
  `seams` change, drawn while the room is restored and "shared" ruined. The bays have no seam, as in the key frame.
- **Depth:** `hall.json` blocks only the walls, so every standing piece is walk through. Each piece's pixels over
  walkable cells north of its foot row are a front (59: restored and ruined), sorted by foot like other tall pieces.
- **Lamps:** the ten built-in lamps light (lit picture and a radius 2 glow, as the Outpost) in restored regions only;
  the night glass goes over the windows.
- **Match:** `review_v6s1.py` rebuilds the hall from the sheets: 99.87 percent of pixels equal the ruined and the
  restored day key frames (100.00 without the review figures), mixed 99.86 (99.98). Review images
  `v6s1-hall-game.png`, `-mixed.png`, `-restored.png` (people behind the entry hall crates).
- **Not shown:** the grey wash for rooms not ready, the V6r12 polish, the plaque's marks by finished room (baked
  all lit), the dusk dither pools and the fires' glow (the game's light stands in), furniture collision.

### Owner ruling: V6s collision (2026-12-17)

**Ruling 4. Hall collision follows the room's state.** A restored room blocks its furniture (tables, benches, counters,
the reward object). A ruined room blocks only big wreckage (rubble heaps, fallen beams, the reward stand); small
debris and holes stay walkable. Collision changes when the room flips. The main aisle and every door stay clear.

### Built: V6s2 (2026-12-17)

Hall collision per room state (ruling 4). No art and no `hall.json` change.

- **Data:** `bake_hall.py` writes `blocks` (state, then region, then `[tx, ty]`) into `hall-art.json` from the pieces' foot row
  bands (at least 40 opaque pixels in the tile's base, so the overhang `fronts` draws stays walkable). Restored: every built-in
  (tables, benches, counters, shelves, rewards, hearths, crates, planters, lectern, pole) except the Long Table benches and
  stools. Ruined: rubble heaps, beams, trestles, barrel staves, standing planks and the reward stands; the cold hearths, shelves
  and crates of the ruin, holes and small debris stay walkable.
- **Game:** `blocking.ts` adds the hall's tiles for each region's state from `Hall.completedRooms` (`hallTileBlocked` in
  `hall-art.ts`); the map's walls stay the map's. It follows a room flipping with the art.
- **Counts:** restored 79 tiles (foragers 12, hearth 17, larder 17, last-seat 9, shared 23, water 1), ruined 29 (shared 14,
  foragers 3, hearth 3, larder 4, last-seat 4, guests 1).
- **Unblocked to keep a guarantee** (`UNBLOCK`): restored 9 tiles (lectern 29,16 holds a feast start; log rack ends, Larder
  counter and crate ends, a Shelf end) and ruined 11 (rubble at the Larder and Last Seat scroll tiles, and corner heaps that
  left a one tile nook). Some pieces are therefore blocked only in the middle.
- **Judgement:** the Long Table is already blocked by the map (rows 11 and 12); its benches stay walkable as the feast seats
  and so row 13 stays a cross corridor. Dead ends are counted against the bare map, four way.
- **Tests:** `tests/hall-collision.test.ts` floods from the door in nine states (all ruined, all restored, each room alone,
  five of six): door, scrolls, plaque, seats and feast starts reachable, aisle x 25 to 28 clear, no new nook, no cut off floor.
- **Fix (owner, 2026-12-17):** the restored `UNBLOCK` list is gone. The owner found the lectern, the Foragers' herb shelf
  and the Larder cupboard walk through; the log rack, the Hearth reward, the Larder crock shelf and chest were the same.
  Every restored piece now blocks its base, and `fill_nooks` (`bake_hall.py`) blocks the one tile dead ends this leaves
  (the tiles behind the tall back wall shelves, 10,21 and 35 to 37,21 and 42 to 43,21; the Hearth gaps 1 to 3,15 and 7,16;
  the Larder floor 38,28), repeated until none is left. Feast start 7 moved off the lectern to 22,16.
- **Ruined furniture (owner, 2026-12-17, extends ruling 4):** whole furniture left standing in a ruined room blocks like
  wreckage: the cupboard, crock shelves, sacks, casks, crates, cold hearths, the high seat, the herb stall, the ledger stand
  and the reward stands (`kr.KEEP`). Small debris and holes stay walkable. `fill_nooks` runs on the ruined state too; the
  rubble beside the Hearth and Last Seat scroll spots (3,7 and 50,7) stays walkable so those spots are not dead ends.
- **Review:** `art-source/build/review/v6s2-hall-collision.png` (mixed) and `-restored.png`, blocked tiles tinted red.

### Built: V6s3 (2026-12-17)

The room wash and the plaque's marks on the baked hall.

- **Wash:** on the hall map with the baked art, `drawRooms` washes only a room that is not ready (locked or no
  bundles), 0x606870 at 0.35 over its region rect; done and ready get none (`hallWash` in `hall-art.ts`). Other maps
  keep the placeholder wash.
- **Plaque:** `bake_hall.marks` cuts one unlit mark from the ruined frame's socket (round mask, not darkened) and six
  lit marks (the six gems of the restored plaque, one colour each); `export.py hall` writes `interior-hall-marks` and
  `plaque` (rect, six spots) in `hall-art.json`. `drawPlaqueMarks` draws lit or unlit by `roomComplete` in the hall's
  order (`rooms.json`) in both states; the placeholder squares are gone on the hall.
- **Review:** `review_v6s3.py` writes `v6s3-hall-wash.png` and `v6s3-plaque-6x.png`.

### Built: V6s4 (2026-12-17)

The owner found the Long Table footprint (14,11,26,2) blocked in the ruined hall, the gap in the wreck included. The
base `collision` layer of `hall.json` no longer blocks it; `bake_hall.py` blocks the whole footprint in restored
"shared", and in ruined "shared" the tiles of rows 11 and 12 the wreck picture covers (150 of 256 pixels or more, one
tile gaps filled). Rows 10 and 13 (feast seats, cross corridor) and the gap at the aisle stay open. The feast layer
still blocks the table while the feast is held. The aisle test skips rows 11 and 12 when "shared" is restored.
