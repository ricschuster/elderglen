# 135 The rest of the farm house (I2)

Status: owner rulings 2026-12-13 (Q1 to Q4, Q5 folded into Q4); proposals 4 to 7 are Claude's,
not yet asked.
Follows note 133 (interior art: rulings 1 to 5, I0 to I1e built) and note 85 (the farm
house plan, tiers, renovations, the cellar). I2 is note 133's build plan item: "tier 2 upper
floor, spouse room, renovations, cellar; wallpaper and flooring redrawn as wall faces and
floors (ruling 2)".

## What is built (2026-12-13)

- I1e paints every ground layer of `house.json` with the human cottage set: cob faces, caps,
  the sandstone flag blocks, doorways and the passage, at every tier, with the spouse room
  and all eight renovations. So the shells of the upper floor, the spouse room and the
  renovations already draw, all in the ground floor's look.
- The stairs (A, B, C, attic, southern, corner) drew as plain floor until I2a (built this
  session, see Built).
- Still placeholder: the TV, the built-in hearth, the crib and two child beds, the divorce
  chest, the fridge and stove, the spouse prop block (note 12, 4 by 4), and the cellar
  (`cellar.json`, its own map, no art).
- Wallpaper and flooring are 2 each (`src/content/decor.json`), drawn as a flat tint over
  the art.

## What Stardew does (saved pages and memory)

- Wallpaper and flooring cover the whole room; hall walls take only their upper part. A
  random one a day at the general store for 200g; the rest from catalogues. Over a hundred
  of each. (Saved `Wallpaper.html` and `Flooring.html`, checked.)
- The upstairs of the tier 2 house uses the same wood walls and floor as downstairs (from
  memory, SC-250 style check on the owner's 2026-12-12 upgrade screenshot).
- The start fireplace is a furniture piece the player can move (from memory, unchecked).
- The TV gives the forecast, a luck report and a cooking show (note 57, SC-33).

## Proposed (Claude; 1 to 3 settled by the rulings below)

1. **One set, three surfaces.** The human cottage set gains an upper floor variant and the
   cellar gets its own small set; everything else (spouse room, southern room, cubby,
   dining room, corner room) is ground floor cob and flags, as built.
2. **The upper floor is the roof storey** seen from outside (note 41 ruling 2: the dormers):
   the top wall face shows the slope of the roof as rafters and a purlin over the cob, the
   windows are dormers where the outside has them, and the floor is oak boards (an upper
   floor is boards on joists). The attic is the same storey's loft: rafters, the thatch
   underside between them, rough boards. (Q1, Q2)
3. **Wallpaper and flooring are drawn** as 16 by 48 face strips (I1 settled the repeat) and
   48 by 48 floor blocks cut in ninths, as the cob and the flags are, so a covering is a
   real change of look (ruling 2). The tint goes. (Q3 for how many)
4. **The fixed pieces in the set:** fridge as a cold larder cupboard (the I1 larder), stove
   as a cast iron range on the hearth wall, crib and child beds in oak, divorce chest as an
   oak chest, all as 16 by 32 or 32 by 32 pieces. The TV and the built-in hearth are Q4
   and Q5.
5. **The cellar is its own small set:** rough dressed stone walls with a barrel vault rib in
   the top wall, a stone and packed earth floor, cool against the warm house, so going down
   reads. Its stairs are the house set's stairs in stone.
6. **The spouse room** stays the shared room with a 4 by 4 prop block per spouse (note 12,
   settled). I2 draws the room's shell only; the 14 prop blocks are drawn with each
   villager's art batch, not here.
7. **Packages:** see Build plan (superseded by the rulings).

## Owner rulings (2026-12-13)

1. **The upper floor's walls are the ground floor's cob (Stardew, from memory).** The spare
   room, the nursery and the attic use the human cottage faces as built; no roof storey art.
   This drops proposal 2. Considered: the roof storey (rafters, purlin, dormers), the cob as a
   choice of ours.
2. **One floor in every room (Stardew, from memory):** the sandstone flags, upstairs and in
   the attic too, until the player lays flooring. Considered: flags down and boards up, the
   note 85 draft swatches (checkered kitchen, dark attic, wood dining, violet corner).
3. **Ten wallpapers and ten floors, two a people style,** each sold at that people's
   furniture corner (note 132), plus the two built ones redrawn and kept at the carpenter.
   Drawn as 16 by 48 face strips and 48 by 48 floor blocks (proposal 3). Considered: the two
   only, Stardew's daily random one and over a hundred in catalogues.
4. **A weather glass, one hearth.** The TV becomes a weather glass on the start room's back
   wall, giving the same forecast (note 57; luck and recipes stay out, SC-33). The built-in
   hearth fixture goes; the start hearth piece stands under the chimney where it was and
   moves like any furniture (Stardew from memory, unchecked). Considered: an almanac on a
   lectern, Stardew's TV and a fixed hearth.
5. **The owner's look at I2a to I2c (2026-12-13): approved,** with two changes, built the same
   day: the weather glass loses its placeholder name tag (`isAlwaysDrawn` in
   `core/nametags.ts`), and the way down to the cellar is a one tile doorway through the
   kitchen's south wall at (24, 38 to 40), drawn and entered as the front door, not a 3 by 3
   opening in the floor ("one slot is enough").
6. **The cellar is a cool stone room (Stardew, from memory, unchecked):** dim grey stone walls
   and floor, plain, bare until casks stand in it; no barrel vault rib. Its stairs up are one
   slot, as the house side. This replaces proposal 5. Considered: our own set with a vault rib
   and packed earth (proposal 5), and the house cob and flags.

## Build plan

- **I2a stairs:** built (note 133).
- **I2b weather glass and hearth:** the `tv` fixture becomes `weather-glass` (art in the
  human set, 16 by 32, a wall piece); the built-in hearth fixture and its map marker go; the
  start hearth piece's tile moves under the chimney; saves keep working (a placed hearth
  stays where it is).
- **I2c fixtures art:** crib, two child beds, divorce chest, fridge as the larder cupboard,
  stove as an iron range; seed, shape pass, reviewer.
- **I2d coverings:** ten wallpapers and ten floors (ruling 3), data in `decor.json` with a
  people style and seller, the tint replaced by drawn faces and floors in the shell
  renderer; shape pass and reviewer; the owner's look with a render of every room.
- **I2e the cellar set** (ruling 6: cool stone room, one slot stairs up).

## Built

- **I2a stairs (2026-12-13):** see note 133 Built, "I2a stairs".
- **I2b weather glass and one hearth (2026-12-13):** the `tv` fixture is a `weather-glass`
  fixture on the same tile (35,30), with a `weather-glass` service point on it so Action says
  the forecast (`forecastLine`, as the board). The TV had no Action before, only the bed
  screen's forecast, so the service is new. The built-in hearth object, its collision cells
  and fixture tile ids (36 and 37, row 30) are gone; the start hearth piece stands at
  (36,30) in the current frame, the old built-in tile (the old tile 32 stays as a fallback).
  Old saves keep a placed hearth where it is; the built-in was never saved, so no migration.
  The art is `human/weather-glass.png` (16 by 32, seeded once by `seed_weather_glass.py`,
  structure pass only; a shape pass is next), packed by `export.py` into
  `interior-human-16x32` and drawn on the fixture like the counter. Judgement calls: the
  start window and its lintel strip moved from column 35 to 34 (the glass hangs on column 35's
  face); the worn hollow before the built-in hearth is dropped (the hearth is furniture
  now). Review: `art-source/build/review/i2b-weather-glass.png` (`review_i2b.py`).
- **I2b2 shape pass on the weather glass (2026-12-13):** redrawn by hand with `px` as a banjo
  barometer: a small brass finial and oak hood, a narrow neck with a thermometer tube, a
  round dial as the widest part (oak ring, brass bezel, cream face with rim ticks, one
  needle with a short tail, two lettering marks), and a small drop below. The case outline
  is continuous oak. The art now sits in rows 5 to 29 of its 16 by 32 cell with a one pixel
  cast shadow on the cob to the lower right, and the picture is lifted 8 px off the
  fixture's foot (`HUNG_LIFT` in `art-interiors.ts` and `keyframe_farmhouse.py`; the map
  object stays), so it hangs in the middle of the face above the ochre worn foot. The PNG is
  the source now: `seed_weather_glass.py` refuses to overwrite it without `--force`.
  Judgement calls: shadow drawn into the picture in limewash 2 (no alpha in the set); the
  needle points up-left with a tail so it does not read as a clock hand. Review:
  `art-source/build/review/i2b2-weather-glass-before-after.png`.
- **I2c fixtures art (2026-12-13):** five new pieces in the human set, structure pass only
  (`human/seed_fixtures.py`, which refuses to overwrite a PNG without `--force`; a shape pass
  is next): `stove` (cast iron range, brass rail, hob, oven door), `fridge` (oak cupboard with
  a meshed vent over a plain door, no longer the slatted `larder`, which stays in the set),
  `divorce-chest` (oak with iron bands and a brass lock), all 16 by 32 in
  `interior-human-16x32`, and `crib` and `child-bed` (both child beds), 32 by 32 in the new
  `interior-human-32x32` sheet. `FIXTURE_ART` in `art-interiors.ts` draws each on its fixture;
  `FIXTURE_ROWS` makes the 2 by 2 pieces stand on their second row and the placeholder tile
  skip both rows. Judgement calls: the stove had only a `cooking` service marker, no fixture
  tile, so it gets one placeholder tile (id 9) at (25,28) and a `stove` fixture object (the
  tile already blocked movement, so collision and the service are unchanged); the chest's
  marker is named `chest-divorce`, which is the art key; pieces stand on row 31 and the game
  draws the ground shadow, as for the counter. Review: `art-source/build/review/i2c-fixtures.png`
  (`review_i2c.py`).
- **I2c2 shape pass (2026-12-13):** crib and child bed redrawn in the oak bed's view (head at
  the wall, foot at the bottom, filling the 32 by 32 cell, so they stand on both footprint rows
  with no code change); the child bed has a blue and green patch quilt, the crib a hood, slatted
  sides, a green blanket and rockers. The stove is a range with a black flue pipe up the wall
  and a hob of two plates; fridge and chest get a bevel and brass highlight. The PNGs are now
  the source (`human/hand_i2c2.py` is the record). Review:
  `art-source/build/review/i2c2-before-after.png`.
- **I2d1 coverings (2026-12-13):** the flat tint goes; wallpaper and flooring are drawn.
  `decor.json` now holds 20 coverings (10 wallpapers, 10 floors) with a `people` and a
  `seller`. Call: the four built ones count inside the 10 + 10 (linen and planks human, moss
  elf, slate dwarf), keep their ids (saves hold them), are redrawn, and stay at the carpenter
  (`seller: carpenter`); six new of each kind are added. The halfling pairs are the Brimmer
  people's and there is no halfling corner (note 132), so the carpenter sells those four too;
  the human, elf, wizard and dwarf corners each sell their own pieces beside their furniture
  (`offerIds`, `offerPrice` and `shopBuy` in `core/shopoffers.ts`, 200g still a placeholder).
  Art: `art-source/interiors/coverings/` (`seed_coverings.py`, refuses to overwrite;
  `export_coverings.py`) gives `art/interiors/interior-wallpaper-16x48` (face strips, tile left
  to right) and `interior-floor-48x48` (blocks, periodic so any joins any), keys `int-<id>`.
  Renderer: `drawDecor()` composes the covered cells on one canvas texture (floor ninth by the
  cell's place in its 3 by 3 group, wall strip row by `faceRow()` clipped to `wallpaperRect()`,
  stairs left bare), rules in `core/coverings.ts`; the tint stays as the fallback when the
  textures are missing. Seeds only (greens and the daisy orange read loud on the `home`
  palette, the earth floor is pale, the iron plate floor greenish): I2d2 shape pass follows.
  Known gap: a covered floor no longer shows the wall shade the bare flags carry (the tint
  never did either). Review: `art-source/build/review/i2d-coverings.png`.
- **I2d2 shape pass (2026-12-13):** all twenty coverings pulled toward the warm, muted `home`
  palette of the farm house (sandstone flags and cob faces), with floors kept calm and low in
  contrast so furniture reads on them. Human: linen is now a cream cloth paper with a fine
  weave of light dots and two rose ticking stripes (no longer boards); sprig keeps its motif in
  muted needle green with a dull red bud; planks are long boards running left to right, 6 rows
  tall, one staggered butt joint a board in 48, grain runs and the odd knot, two tones of oak;
  checker is a quarry floor of 12 pixel terracotta and sandstone squares with a dark grout line
  (was a bright red 8 pixel check). Elf: moss is a muted sage green with wavering darker bands
  and pale flecks; fern stands on pale birch, not green; birch is pale vertical boards with
  staggered joints and dark lenticel dashes (stronger than the washed out seed); leaf is a calm
  moss floor in soft mounds with nine fallen leaves. Wizard: stars and starlit keep their look
  with dimmer gold (floor stars small and soft); runes and rune floor unchanged. Halfling:
  burrow is now plaster with trowel marks over an oak dado rail and peg panelled wainscot (was
  plain); daisy is white daisies on straw, not orange; earth is darker packed earth with a few
  worn pale patches, cracks and pebbles; rush is a basket weave mat of 8 pixel cells (was
  coursed brick). Dwarf: slate is irregular flags (wrapped Voronoi cells, blue grey, dark
  joints, a lit upper edge), apart from the coursed ashlar wall; iron plate is warm dark iron
  with lit and shaded edges and silver rivets (was greenish); ashlar and iron band unchanged.
  The owner approved I2d, the twenty coverings, on 2026-12-13 (ruling 3 stands as built).
- **I2e cellar (2026-12-13):** the cellar is a cool stone room in its own set,
  `int-stone-*` (`art-source/interiors/stone/seed_stone.py`, exported by `export.py` to
  `art/interiors/interior-stone-16x16.png/.json`): dim grey ashlar faces in courses, grey
  irregular flags (`flag-a` to `flag-d`), the same wall tops as the house from the human
  `render` rule in stone steps, no barrel vault rib, no fixtures, bare until casks stand in it.
  The map is reshaped to 19 by 17: a 3 row top wall like the house, and the stairs up are one
  slot, a 1 tile doorway through it at (2, 0 to 2) built as the house's front door (tile 9
  column, collision open, exit 1 by 1 on the far row, entry `from_above` at (2, 3)); the floor
  area is about the same (221 tiles, was 238). Drawn as `doorway` (treads rising into the dark)
  over `stair-tread` rows, by a 1 wide `stairs` marker. The renderer takes a set per map
  (`setOf` in `src/scenes/art-interiors.ts`: house `int-human-`, cellar `int-stone-`), falling
  back to the placeholders when the textures are missing. Judgement calls: a cask may not stand
  in the stair slot (`placeCask` refuses the exit's column two tiles on); the stone caps reuse
  the human structure rule with the faces, flags and door swapped; the `wear` hollow is left
  out (bare room). The cellar stairs tap target test (40 px) is replaced by a one tile doorway
  test. Review: `art-source/build/review/i2e-cellar.png` (review_i2e.py). I2e2 shape pass
  below.
  Calls: slate stays cool blue grey as the one cool floor (slate is that colour, and it marks
  the dwarf pair); the wizard pair is left near the seed because it was not flagged and already
  sat in the muted range. Every floor tiles 3 by 3 and every strip 4 wide with no seam by eye;
  `px wrap` flags the board, grout and joint lines that fall on a block edge, which is the
  pattern, not a seam. The PNGs are now the source (`seed_coverings.py` is frozen and says so).
  Review: `art-source/build/review/i2d2-before-after.png` and the refreshed `i2d-coverings.png`.
- **I2e2 shape pass (2026-12-13):** the cellar's stone set redrawn by `px` edits, recorded in
  `art-source/interiors/stone/hand_i2e2.py` (the PNGs are now the source; `seed_stone.py` is
  frozen). Flags: a few large irregular flags a block, one pixel joints one step darker than the
  stone with a gentle jog or two, the odd flag lit along its upper edge, almost no speckle; the
  joint crossings on every block edge are unchanged, so the four blocks still join in any order.
  Faces: three courses of large dressed blocks per 48 px face, lit top edges, dithered shaded
  block bottoms, soft joints. Stairs up: clean treads with a lit nose and a shaded riser,
  `doorway` darkest and lost in the dark at the top, `stair-tread` lighter toward the floor, in
  the one tile slot of the house's front door. Calls and limits: the notch cells still use the
  flat floor (the picker draws them from the flat `flag` in the shared cap rule, so cutting them
  from the flag blocks is a picker change, left); the two `stair-tread` rows share one piece, so
  the light to dark ramp repeats in each row rather than running unbroken. Review:
  `art-source/build/review/i2e2-before-after.png` and the refreshed `i2e-cellar.png`.
- **I2f cellar casks (2026-12-13):** owner ruling: "Put casks into the cellar as Stardew does."
  Stardew's cellar comes with 33 casks in 3 rows of 11 and has no cap (SC-144, saved Cask page),
  ours has no cap either (note 24). `stockCellar` (`src/core/cask.ts`) stands 33 empty casks once
  per save when the house reaches the cellar tier (`cellarStocked` in the save, absent in old
  saves). Layout on the 19 by 17 cellar: x 4 to 14, rows y 7, 9 and 11, so a clear walking row
  sits between each pair and the stairs entry (2, 3), the stair cells and columns 1 to 3 stay
  open. Called from `advanceBuild`'s caller (`sleep.ts`), the debug tier steps, the multiplayer
  state patches (tier, marriage and nursery raises) and on load, so an old save already at tier 3
  gets them once. Casks the player picks up are not put back. Tests: `tests/cellar-casks.test.ts`.

## Built-in windows (added 2026-12-17)

Owner rulings 2026-12-17: the start window could be picked up, which it should not be; tier 0
with one window is fine, but tiers 1 and 2 need more, and at tier 2 the tier 0 window
(column 34) lands between the stairs. "Built into the wall. As Stardew, we should be able to
decorate them though." One window per room's top wall, two in wide rooms. Decorating means
swapping the window's style.

- **Spots** (x, the face's bottom row, current frame; `HOUSE_WINDOWS` in
  `src/core/house-windows.ts`): hall A (34, 29) at tiers 0 and 1, moved to (30, 29) from tier 2,
  where 34 is the stair gap, and drawn 8 px right so it is centred on the two tile wall piece
  there (owner 2026-12-17; its lintel is drawn moved with it, over plain cells); kitchen K at (26, 27) from tier 1, in the gap between the stove and the second counter, in
  the post's place on that wall (owner 2026-12-17; the first draft had 29 at tier 1 and 22 from
  tier 2, because the counters cover the bottom of the face at 23 to 28); bedroom B (45, 27) from tier 1; upstairs U1 (24, 15), U2 (31, 15), U3 (44, 15),
  U4 (49, 15) from tier 2. Tier 3 has the tier 2 picture.
- **Built in:** a window is part of the house picture. The face gets the window lintel strip
  in that window's own wall only (the per column `HOUSE_STRIPS` entry at 34 goes), and the glass
  is drawn at the spot with the same picture as the human cottage window, with the same day
  patch on the floor. It is not furniture, so it cannot be picked up.
- **Swapping the style:** a bought window (any furniture of kind window) hung on a built-in
  spot replaces its look; picking it up shows the plain built-in window again. No other wall
  piece hangs on a built-in spot. Bought windows still hang anywhere else on the wall.
- **Start set:** no window slot any more. Old saves keep the start window they have as
  furniture; at (34, 29) at tiers 0 and 1 it sits on spot A, so it reads as a swapped style.

## The glass menu (note 146 G25, 2026-12-25)

Action on the weather glass opens a small menu (`GlassScene`; Stardew's TV also has several
channels, from memory, but ours is an old glass of shapes and voices). Four rows: tomorrow's
weather, the day's luck, a tip, and a recipe. Rows work by mouse, touch, arrows and 1 to 4.

- **Luck** (`core/dayluck.ts`): five steps from the day number, so every player and every reload
  agrees. Each season balances to zero. Numbers in note 07, "Day luck".
- **Tip** (`content/glass.json`): Tuesday and Friday; other days the row is faded. Each tip is
  true of the rules, so a rule change must check the list.
- **Recipe**: a neighbour shares one dish on Sunday, repeated on Wednesday. Opening the page
  teaches it (world flag `glass:<dish>`, the farm's for all players). Ten dishes that were learned
  by skill level only until now, then the list starts over. No heart, quest or festival recipes.

