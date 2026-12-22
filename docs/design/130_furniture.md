# 130 Furniture: kinds, sizes, uses and the people styles

Status: settled with the owner on 2026-12-12 (the furniture design talk). Builds on note 10
(customisation: daily stock, catalogue, grid, no stacking), note 41 (Oriel's cottage, rulings
2026-12-12), note 85 (the house plan), note 126 (who builds how) and note 129 (night lights).
Per ADR 0002 this follows the idea of Stardew's furniture, not its art, names or data.

## Why

Furniture today is 68 one tile placeholders, coloured squares (`src/content/furniture.json`):
25 general pieces with the workbench and the catalogue, 13 festival pieces, 31 villager
keepsake tokens from heart events, 2 mailed keepsakes and 5 small pieces. Nothing had settled
sizes, rotation, wall pieces or what furniture does, so the art could not start. The owner
wants the whole picture first (note 17), so this note sets the system before any drawing.

## Stardew, as read from the saved Furniture page (2026-12-12)

- About 250 pieces in the general catalogue, in about 25 kinds: chairs, benches, couches,
  armchairs, tables, long tables, bookcases, dressers, fireplaces, rugs, floor dividers,
  cushions, lamps and wall sconces, windows, TVs, beds, plants, paintings, wall hangings,
  fish tanks, torches, large and small decorations, catalogues.
- The general pieces come in wood sets (oak, walnut, birch, mahogany chairs and tables).
- Seats can be sat on. Tables and long tables show an item put on them. Lamps light about 6
  tiles at night, wall sconces about 2. Fireplaces turn on and off with Action.
- Windows, paintings, sconces and wall hangings hang on the wall.
- Some pieces rotate (which ones, and how many ways, is from memory: SC-244).
- Themed catalogues come from different sellers: the general one at the carpenter after the
  first house upgrade (200,000g), the Wizard Catalogue from Krobus (150,000g), the Junimo
  (70,000g) and Retro (110,000g) catalogues from the travelling cart, Joja's from JojaMart.
- The farmhouse starts furnished, a set per farm map: a single bed, a fireplace, a TV, a rug,
  a window, a table, a chair and a plant or keepsake, varied per farm.
- Footprints are from memory (the page shows pictures only): SC-243.

## Owner rulings (2026-12-12)

1. **Stardew footprints, drawn to our scale.** Each kind takes its Stardew footprint: chairs
   1 by 1, tables 2 by 2, long tables and couches 3 wide, beds 2 (single) or 3 (double) wide,
   rugs up to about 4 by 3 (from memory, SC-243). Pictures are drawn to person height, like
   the 2026-12-10 decor ruling (2 by 2 pieces smaller than Stardew's), not at Stardew's size.
   Considered: Stardew's sizes too (Stardew), all one tile as now.
2. **Rotation by kind (Stardew).** Chairs, armchairs and couches face 4 ways; tables, beds and
   rugs turn 2 ways; lamps, plants and small things do not turn. Up to 4 drawings a seat.
   Considered: two ways (mirrored), none.
   **Amended 2026-12-13 (owner, Stardew):** square pieces stay one way, as Stardew's square
   small table and rugs did (SC-244). Only pieces whose footprint changes when turned keep
   their turns; square beds, tables and rugs (2x2, 3x3) do not turn. Considered: keep turning
   square pieces (turn 1 a quarter turn drawing), no furniture turns at all.
3. **Wall pieces (Stardew).** Windows, paintings, wall lamps, banners and hanging plants go on
   the back wall above the floor. Needs wall placement in the game. Considered: floor only.
4. **A first set that covers every kind,** then more in batches. Considered: Stardew's 250
   (Stardew), only redrawing the 68.
5. **People styles from the start.** Five styles, one per people, from note 126's building
   lore:
   - **Human country:** the cottage's own look, oak, rush seats, wool, pottery, whitewash.
   - **Brimmer:** burrow homely, round shapes, hat pegs, ledgers and favour boards, warm
     quilts.
   - **Elf:** grown pale timber with curved lines, living plants, woven screens.
   - **Dwarf:** dressed stone and smithed metal, square and exact, lamps that stay lit.
   - **Wizard:** odd and starry, glass, brass and books (the witch is a wizard, note 121).
   Considered: one cottage style first, Stardew's wood sets (Stardew).
6. **A core set in each style:** about 10 core kinds each (chair, table, bed, rug, floor
   lamp, window, painting, shelf, plant, hearth), so about 50 pieces, enough to furnish a
   room fully in one style. Couches, banners, dressers, small decorations and the other kinds
   follow in later batches. Considered: full sets in two styles first; one general set plus
   themed catalogues (Stardew).
7. **Each people's catalogue is sold by its people (Stardew).** Brimmer at the carpenter
   after house tier 1 (today's 200,000g catalogue becomes the Brimmer one), elf from the
   healer, dwarf from the librarian, wizard from the witch, human country from the Outpost
   traders, each at its own price (placeholders, note 07). This settles note 10's open
   "where each per-people catalogue comes from". Considered: by friendship mail, one
   catalogue with every style.
   **Amended 2026-12-13:** the general store sells the human country set, and each seller also
   sells a few fixed pieces from a furniture corner (note 132).
8. **All four uses (Stardew):** sit on seats; put an item on a table to show it (lifts note
   10's "later"); floor lamps light at night (about 6 tiles) and wall lamps (about 2) through
   the note 129 light map; fireplaces light and go out with Action, as campfires and braziers
   do (note 129 ruling 6).
9. **The cottage starts furnished with Oriel's leftovers,** in the human country style: a
   bed, a hearth, a table and chair, a rug, a window, a plant and one small keepsake of
   Oriel's. They are ordinary furniture: moved and picked up, never sold (note 10).
   Considered: a set per farm type (Stardew), an empty house; the player's people's style,
   pieces mixed from Oriel's travels.
   **Amended 2026-12-13 (note 133 ruling 4):** the start pieces come in the player's people
   style, as things the player brought along; Oriel's keepsake stays.
10. **Each villager keepsake token is its own small object** that says whose it is, 1 by 1,
    for a table or shelf: 31 small drawings. Considered: one token shape recoloured. Stardew
    has no known match (not checked).

## Proposed (Claude, not asked)

- **The carpenter's daily stock** draws from all five core sets, so every style can be seen
  and bought piece by piece before its catalogue. The festival and keepsake pieces stay out
  of it, as now.
- **The 68 today:** the 25 general pieces are re-sorted into the five styles (each keeps its
  id, so saves keep working; a piece that fits no core kind joins a later batch). The 13
  festival pieces stay festival only and are drawn in the style of the people who hold the
  festival. The workbench stays a station.
- **Placement rules for the new sizes:** a piece fits only where every footprint tile is free
  floor (rugs: free floor or under other pieces, as now); wall pieces only on the back wall
  row of a room; a bed only inside the house or a cabin. A rotated piece swaps its width and
  depth. Guests get rotation once the host has it (note 110 said no rotate because the host
  had none).
- **Order:** the system first (footprints, rotation, wall pieces, sitting, the table slot,
  lamps and fireplaces, with placeholder rectangles at the new sizes), then the art by people,
  human country first because Oriel's set and the cottage need it.
- **Art flow** as for the decor: the owner's Stardew interior screenshots first, one shape
  round, the owner's look, then batches of four, each with a separate shape pass.

## Build plan (Claude, 2026-12-12)

The system first, with placeholder rectangles at the new sizes, one work package each:

- **F1, footprints and rotation in the rules** (`src/core/`): each piece gets a kind, a
  footprint and how many ways it turns; a placed piece keeps its turn and covers every tile of
  its footprint; rugs lie on their own layer so pieces stand on them; saves keep working.
- **F2, in the game:** pieces drawn at their footprint, a preview of the footprint before
  placing, a rotate key and a touch button, guests too.
- **F3, wall pieces:** placing on the back wall row and drawing there.
- **F4, sitting and the table slot.**
- **F5, lamps and fireplaces** through the note 129 light map.
- **F6, the five core sets** as placeholders, the catalogues at each people's seller, the
  daily stock across styles and Oriel's start set.

Then the art, human country first, after the owner's screenshots (SC-243, SC-244).

### Footprint rules for F1

- The anchor is the footprint's top left tile. A turn of 1 or 3 swaps width and depth.
- From the faced tile, the footprint runs away from the player: facing up, the faced tile is
  its bottom left; facing down or right, its top left; facing left, its top right.
- A rug needs free floor and no other rug; pieces may stand on a rug and a rug may go under
  pieces already standing. A rug with a piece on it cannot be picked up.
- An older save's piece that no longer fits at its tile goes to the stash, as after an upgrade.

### Built

F1 (2026-12-12): `FurnitureDef` has `kind`, `size` and `turns`; a placed piece keeps `rot` (omitted at 0)
and the `Furniture` class indexes every covered tile, with rugs on their own layer. `canStand`,
`placeFurniture`, `pickUpFurniture` and `carryFurniture` work on whole footprints; `anchorFromFaced`
sets the anchor from the faced tile. A guest's `home-place` intent may carry `facing` (default down).
Drawing, rotate input and the overlap check against the floor in `Furniture.load` (it checks piece
overlap only, as it has no map) are left to F2.

F2 (2026-12-12): placed pieces draw as a placeholder block over the whole turned footprint (def colour, 1 px
outline, a 3 px darker strip on the facing side; rugs flat at decal depth, other pieces sorted by their bottom
row). The turn is the rules' `rot`, clockwise from the front: 0 faces down (south), 1 left, 2 up, 3 right
(`TURN_FACING`; a 2 turn piece uses 0 and 1). Q (`rotate`) or the touch Turn button steps the held piece
(`nextTurn`), the aim highlight becomes the whole footprint (green fits, red not), and `rot` rides the use
context and the `home-place` intent. Renovation refund, bed move and divorce checks test every footprint tile.
Look: `scripts/playtest/furniture-look.mjs` writes `art-source/build/review/furniture-f2.png`.

F3 (2026-12-12): `FurnitureDef.wall` pieces (the hanging planter) hang on a back wall tile (`FarmMap.isBackWall`: ground
wall tile with floor below), on their own layer in `Furniture`, never turn and never block; facing up at the wall tile places them and picking up works the same way. They draw above the wall and under standing things, a placeholder box with a lighter inner frame.

F4 (2026-12-12): sitting and table items. Action on a seat (`chair` or `seat`) sits: the player moves onto the seat tile, faces its turn
(`seatAt`), draws 3 px lower, and any move input stands up one tile that way if free, else back where they sat from (scene state, not saved). Seats are lifted with the axe or pickaxe.
Action on a table (`kind: table`) with a plain item held puts one on it (`PlacedFurniture.item`, drawn as the item icon on the top); Action on a table that shows an item takes it back (pack room needed); Action on an empty table with nothing to put picks it up as before. A table showing an item cannot be lifted by Action or tool. A table that moves house keeps its item; one sent to the stash, the lost and found box or the divorce chest takes its item along.

F5 (2026-12-12): `FurnitureDef.light` is a glow radius in tiles through the note 129 light map (`lightLayer`, house maps only), from the middle of the turned footprint. The standing lamp has 6 and burns when it is dark; a wall lamp will have 2 (F6); a hearth has 4 and burns only while lit by hand
(`PlacedFurniture.lit`, kept by save, load and moving house). Action on a hearth lights it or puts it out (`toggleHearth`); the axe or pickaxe still lifts it, and it goes out. A lit hearth draws a small flame block.

F6a (2026-12-12): the five core sets as placeholder data. `FurnitureDef.style` (`human`, `brimmer`, `elf`, `dwarf`,
`wizard`, ruling 5) and `CORE_KINDS` in `furniture.ts`. Each style has the ten core kinds (chair, table, bed, rug, floor
lamp, window, painting, shelf, plant, hearth) plus a wall lamp (`light: 2`), 11 new pieces a style and 55 in all, each
`catalogue: true` for now (not in the daily pick; F6b moves each style to its people's seller and opens the carpenter's
stock). Windows and paintings are `wall: true`; floor lamps `light: 6`, hearths `light: 4`; the colour is one family per
style. The 16 general pieces were re-sorted by `style` with ids unchanged (human: stool, oak chair, bookshelf, chest, oil
lamp, rag rug, reed mat, pine wardrobe, writing desk; Brimmer: round table, armchair, braided rug; elf: fern, window bench,
hanging planter; dwarf: hearth screen); the braided rug now turns 2 ways (the round table stays one way). Festival pieces, the workbench,
keepsakes and the catalogue book have no style. Prices are placeholders (note 07 has no furniture price list). Item table
refreshed. Left for F6b: the catalogues at each seller, the daily stock across styles, Oriel's start set.

F6b (2026-12-12): five catalogues, one per style. `FurnitureDef.catalogueStyle` marks a catalogue book; `furniture-catalogue`
keeps its id and is now the Brimmer Catalogue, and `human-catalogue`, `elf-catalogue`, `dwarf-catalogue` and
`wizard-catalogue` are new. Action on a placed book opens the catalogue screen for its style (`open("catalogue", { style })`),
which gives free copies of that style only (`catalogueStock(style)`); the Brimmer book also gives the pieces with no style
that the old book gave. Ownership of the non-Brimmer books is where the item is (pack, stash or placed), so the save is
unchanged; `g.catalogue` stays the Brimmer flag. No seller has a catalogue shop yet (the healer, library and witch have
buildings but no stock screen, and the Outpost trader sells a fixed table), so all four sit at the carpenter as
"(placeholder seller)" rows after house tier 1 (`carp-catalogue` takes a `style`); moving each to its seller is a follow-up.
Prices are in note 07. The daily stock now draws from every style's core pieces: `inDailyPool` is any piece that is not
festival, keepsake, station or a book, and, if marked `catalogue`, is a styled piece of a core kind (`isCorePiece`); a
dresser or other later kind stays catalogue only. A new game's cottage starts with Oriel's leftovers (`giveStartFurniture`):
oak bed, cottage hearth, farmhouse table, rush chair, wool rug, cottage window, pottery plant and the new unstyled keepsake
`oriel-keepsake` (placeholder, never sold, story open in note 09), placed on fixed free tiles of the start room, or stashed
if one does not fit. Existing saves are not changed.

F7 (2026-12-13): square pieces one way (ruling 2 amended). `turns` is 0 for the nine square tables, beds and rugs (braided rug, farmhouse table, oak bed, round burrow table, curved table, grown bed, slab table, stone bed, brass table); chairs keep four turns. `Furniture.add` and `load` keep a turn only when `canTurnTo` allows it, so an old save with `rot` 1 reads as turn 0. The nine turn 1 source pictures are gone and the sheets are re-exported.

FW1 (2026-12-12): furniture pictures are wired in. `art-source/furniture/export.py` packs `art-source/furniture/<style>/<id>-<rot>.png`
and `<id>-<rot>-lit.png` into `art/placed/furniture-<W>x<H>` sheets by picture size (cells named `<id>-<rot>` and `<id>-<rot>-lit`; it
writes nothing without pictures and drops sheets it wrote before; `FURNITURE_SRC` points it at a test folder). A placed piece draws its
`<id>-<rot>` picture when one exists, else its F2 block; turn 3 with no picture mirrors turn 1 (`furnitureFrame` in `core/furnitureart.ts`).
The picture's bottom sits on the footprint's bottom edge and its left on the footprint's left; depth, rugs at decal depth and wall pieces on
the wall tile are as in F2 and F3, and a standing piece (not rug, not wall) gets the ground shadow. A hearth while lit, and a lamp while it
burns (the F5 conditions), show the `-lit` picture; a lit hearth with a lit picture draws no flame block. The held piece's preview shows its
picture over the footprint. The pack and shop icon of a piece with a turn 0 picture is `furniture-icon-<id>`, the picture scaled to fit 16 by
16 at boot (`makeFurnitureIcons`). Look: `scripts/playtest/furniture-fw1-look.mjs` writes `art-source/build/review/fw1-wired.png`.

## Art plan: human country set (Claude, 2026-12-12)

The first art set, by the flow in Proposed: reference look, one shape round for the whole set,
then finish with a separate shape pass. Owner's rulings above stand; the sizes here are Claude's.

- **View:** the game's three quarter top down view, light from the top left, as the decor (ID1 to
  ID9) and the machines. Materials (ruling 5): pale and mid oak, rush seats, wool in muted
  madder red, woad blue and undyed cream, glazed brown and green pottery, whitewashed plaster,
  iron only for small fittings. Solid warm outline, rounded shading, deep colour (the
  2026-12-08 hand pass rule).
- **Picture size:** width is the turned footprint width times 16. Height is the footprint depth
  times 16 plus how far the piece rises above its footprint, drawn to person height (human about
  31 px): the bottom row of the picture is the bottom edge of the footprint. Sizes per turn 0:

| Piece | Footprint | Picture (turn 0) | Turns drawn |
| --- | --- | --- | --- |
| rush chair, oak chair | 1x1 | 16x32 | 0, 1, 2 (3 is 1 mirrored) |
| wooden stool | 1x1 | 16x32 | 0 |
| farmhouse table | 2x2 | 32x48 | 0 (square, no turn) |
| writing desk | 2x1 | 32x32 | 0, 1 (16x48) |
| oak bed | 2x2 | 32x48 | 0 (square, no turn) |
| wool rug, rag rug, reed mat | 4x3, 3x2, 2x1 | flat, the footprint exactly | 0, 1 |
| rushlight stand, standing lamp | 1x1 | 16x32 | 0, plus lit |
| oak shelf, bookshelf | 2x1 | 32x32, 32x48 | 0 |
| clothes chest, pine wardrobe | 2x1 | 32x32, 32x48 | 0 |
| pot of herbs | 1x1 | 16x32 | 0 |
| cottage hearth | 2x1 | 32x48 | 0, plus lit |
| cottage window, country painting, wall lamp | 1x1 on the back wall | 16x32 | 0, wall lamp plus lit |
| Oriel's keepsake | 1x1 | 16x16 | 0 |

- **Turned beds (Claude, 2026-12-13):** only beds that are not square turn (ruling 2 as
  amended). Their turn 1 picture is tall, so the bed lies top to bottom, seen from above: the
  headboard low across the TOP, the pillows just under it, the cover flat with its fold and
  pattern seen from above, the foot board at the BOTTOM, and only a thin near side rail down one
  side. It must not read as a tall cabinet. The Brimmer quilt bed (FBt) is the reference.
- **Files:** sources in `art-source/furniture/human/<id>-<rot>.png` and `<id>-<rot>-lit.png`;
  the export script packs them into `art/placed/furniture-<W>x<H>` sheets named `<id>-<rot>`.
  A piece or turn with no picture keeps its F2 block, so art lands piece by piece.
  Human reviewer pass FAr done 2026-12-13 (`hand_far.py`: farmhouse table and writing desk tops
  lifted to scrubbed pale oak seen from above, the table's double seams made single, the turned
  oak bed redrawn by the turned bed rule as the reference for the Brimmer and elf beds).
  Hand draw round FAh done 2026-12-13 (`hand_fah.py`: grain, knots and plank ends placed by
  hand on the table and desk tops, a cast shadow under the desk paper, soft pillow surrounds and
  a stitched patch hem on both bed turns, turned bed headboard and foot board grain, braid,
  weave, fringe and reed flecks on the rugs and mat, hearth brick courses, small marks on the
  chairs, stool, chest, wardrobe, shelves and pot); FAh2 softened the quilt patch band.
  Leftovers FL done 2026-12-13 (`hand_fal.py`: the wool rug border's every-6-rows side dots laid again by hand).

### The other four styles (Claude, 2026-12-12)

Drawn after the human set, one package per people, each followed by its shape pass, with the
same view, outline and sizing rule. Sizes not in the table above: a 3x2 bed 48x48 (turn 1
32x64), a 3x3 rug 48x48, a 2x1 seat 32x32 (turns 0 and 2; turn 1 16x48, 3 mirrored), a 2x2
table that does not turn 32x48. Each package also draws its style's older pieces (F6a sort).

- **Brimmer:** burrow homely and low, round and soft shapes, honey oak and walnut, patchwork
  quilts, brass hat pegs, ledgers and favour boards, round windows. Pieces sit a little lower
  than human ones (Brimmer height, about 30 px, with a round build).
  Reviewer pass FBr done 2026-12-12. Hand draw round FBh done 2026-12-12 in two parts (bed,
  armchair, table tops; then FBh2: the bed's side turn, the rugs, hearth, burrow chair, shelf
  and plant box).
  Turned bed FBt redrawn 2026-12-13 by the turned bed rule.
- **Elf:** grown pale timber (ash and birch tones) with curved, branching lines, living leaves
  and vines, woven reed screens, moonpetal glow in cool silver green.
  FE first draw 2026-12-12; shape pass FEb done 2026-12-12.
  Reviewer pass FEr done 2026-12-12.
  Hand draw round FEh done 2026-12-12 (bed and bench side turns redrawn as tops; potted fern
  leaflet pass left, done 2026-12-21).
  Leftovers FL done 2026-12-13 (`hand_fel.py`: hand placed tassels on both leaf rugs; the fern redraw read worse in two tries and was put back).
  Ferns done 2026-12-21 (`hand_fern.py`, hand placed leaflets): the owner kept two of the candidates
  as separate pieces, the potted fern (redrawn) and the new **Curled fern** (`curled-fern`, 110g
  placeholder, sold like the other core pieces).
- **Dwarf:** dressed grey and slate stone, smithed dark iron with brass rivets, square and
  exact, forge red glow, rune plates.
  FD first draw 2026-12-12; shape pass FDb done 2026-12-12.
  Reviewer pass FDr done 2026-12-12.
  Hand draw round FDh done 2026-12-12.
- **Wizard:** deep blue and violet cloth with stars, brass and glass, books, odd tilted shapes,
  a glass orb's soft cyan light.
  FW first draw 2026-12-12; shape pass FWb done 2026-12-12.
  Reviewer pass FWr done 2026-12-12.
  Hand draw round FWh done 2026-12-12.
  Leftovers FL done 2026-12-13 (`hand_fwl.py`: pleats in the canopy valance and drape on both bed turns, books on the middle and bottom shelves).

## Open

- Night indoors: built (note 131, N1 and N2); lamp and hearth glows show indoors.
- SC-243 and SC-244: answered 2026-12-12 from shots in the owner's game (beds not checked).
- Prices for each piece (note 07 placeholders); the catalogue prices are set (note 07).
- Move the four placeholder catalogues from the carpenter to the healer, librarian, witch and Outpost traders.
- What each villager's token is (31 objects); written with each person's heart events.
- Oriel's keepsake piece, tied to the story (note 09).
- The interior shell art (cob walls, beams, flagstone floor, hearth; note 41 ruling 3) and
  how wallpaper and flooring look on it.
