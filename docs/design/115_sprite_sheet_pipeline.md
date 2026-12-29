# 115 Sprite sheet pipeline

Status: **settled** (2026-11-29; the last details were settled the same day). The owner chose image files seeded from the code art (note 99,
2026-11-29). This note designs how that works: where the files live, how they are laid out
and named, how today's code art becomes the first sheets, how the game loads them, and how
the code painters retire. It changes no rule, number or map layout. Open questions are at
the end; nothing is built.

## What there is today (counted 2026-11-29)

The running game paints about 1,000 pictures at start up (`makeArt` in `src/scenes/art.ts`
and its companions, about 7,000 lines):

| Family | Count | Size |
| --- | --- | --- |
| Item icons (`icon-*`: goods, seeds, fish, tools, artisan goods, minerals) | 634 | 16 by 16 |
| Crop growth stages | 108 | 16 by 16 |
| Furniture | 68 | 16 by 16 |
| Forage | 39 | 16 by 16 |
| Machines, lights, chests, farm decor, decor, sprinklers, tappers | about 70 | 16 by 16 |
| Creatures | 16 | 16 by 16 |
| Villagers and the player | 13 | 16 by 16, one frame each |
| Trees, fruit trees, rocks, stumps, weeds | about 30 | 16 by 16 |
| Farm animals and the horse | 9 | up to 26 by 16 |
| The UI frame | 1 | 24 by 24 |

Two kinds of art are not fixed pictures at all:

- **The land** (`mapart.ts`, `art-terrain.ts`, `art-structures.ts`, `art-interiors.ts`). Each
  map's tile layers are painted once into one big canvas by passes that look at a cell's
  neighbours, the layers under it, the season and the kind of place. The map files keep twelve
  placeholder tile ids (ADR 0014).
- **Text labels** (name tags and such), drawn by the browser. They stay as they are.

People do not yet match note 15: they are 16 by 16 with one frame, not 16 by 32 with four
facings and a four frame walk.

## Decisions proposed

1. **Files.** The source of each picture is a PNG sheet under `art/` at the repo root,
   one folder per family (`art/items/`, `art/crops/`, `art/people/`, `art/terrain/`, ...). A
   sheet is a grid of fixed cells (16 by 16 for most families). Beside each sheet sits a
   small JSON file naming its cells in order (`items-goods.png` and `items-goods.json`:
   see "Sheet list and cell names" for the format). An editor's own working file (an `.aseprite` file, say)
   may sit beside the PNG, but the PNG is what the game reads.
2. **One sheet per kind, not one per picture.** About 30 sheets, so an artist sees a whole
   kind side by side (all fish, all spring crops) and keeps them consistent. Cells are added
   at the end; a name moves only with its JSON line.
3. **Same texture keys.** The loader registers every named cell under the key the game uses
   today (`icon-egg`, `crop-parsnip-3`, `villager-hattie`). No scene code changes when a
   picture moves from code to a sheet.
4. **Retire sheet by sheet, with a fallback.** At start up the loader reads the sheets first,
   then runs the code painters only for keys no sheet gave. A family moves when its sheet is
   committed; its painter is deleted once the sheet covers every key. The game never shows a
   missing picture during the move.
5. **Seeding.** A one-time export script (`scripts/art/export-sheets.mjs`, deleted after step 2) ran the game in a
   headless browser, takes every painted canvas texture and writes the first sheets and their
   name files. After that the sheets are the source and the script is not run again over them
   (as with the map generators, ADR 0014).
6. **Variants by recolour, not by copy**, where today's code already recolours: hair, skin and
   clothes on people, dyed and tailored clothes, chest colours. The sheet holds one grey or
   base version and a palette table maps it to each colour at load. Things that differ in
   shape (quality stars aside) are drawn cells.
7. **Seasons as their own sheets** for the land and trees (spring, summer, fall, winter), since
   snow and fall colour change shapes as well as colours. Interiors and the mines have one.
8. **The land from tile sheets.** Each ground type (grass, path, water, earth, wall, roof...)
   gets an autotile sheet: a fixed set of cells for every edge and corner case. The map
   painter keeps its passes and its twelve ids but picks cells from the sheets instead of
   drawing pixels. See open question 2.
9. **People on the note 15 body.** The people sheets follow note 15: 16 by 32, rows down,
   right and up (left mirrored), four walk frames, in layers (body, clothes, hair, hat)
   recoloured per person. Seeding gives only the current one-frame look, so people are the
   one family that needs new drawing before its sheet is useful. See open question 3.
10. **Checks.** A unit test reads every name file and fails on a duplicate name, a name the
    game never asks for, or a sheet whose size does not match its cell count. A palette lint
    warns on pure black and on colours far from the shared ramps (note 99). `npm run
    wiki:images` reads the same sheets.
11. **Editing loop.** Sheets are served by Vite, so saving a PNG and reloading the page shows
    the change. A small debug view (Debug, Art) lists every key and whether it comes from a
    sheet or a painter.
12. **Licences.** `ASSET_LICENCES.md` gets one row per folder under `art/`. Work by a hired
    artist is listed with its own licence before it is merged.

## Order of work (when built)

1. The loader with the fallback, and the checks, with no sheets yet (nothing changes on screen).
2. The export script; commit the seeded sheets for the 16 by 16 families. The game looks the
   same, now read from files. Delete those painters.
3. The land: autotile sheet layout, seeded from the terrain painters, and the map painter
   switched to it.
4. People on the note 15 body (new drawing), then the animals.
5. From here on, art improvement is editing sheets (note 99's style rules), family by family.

## Owner answers (2026-11-29)

- **People: yes**, the note 15 body as part of this work (16 by 32, four facings, walk frames,
  layers). Stardew does the same (saved page Modding:NPC data).
- **Who draws: Claude**, family by family, with the owner's review before each merge.
- **Editor:** follows from Claude drawing. Claude works on the PNG files directly with scripts
  (palette indexed edits, looking at each result as an image), so no editor is required. The
  owner may open any sheet in any PNG editor to look or touch up. Aseprite stays optional; it
  has a command line mode Claude could drive if layered working files are ever wanted.
- **The land: autotile sheets with a detail layer** (owner chose, after discussing
  consistency). The ground and walls come from autotile sheets picked by the map painter (the
  twelve ids and ADR 0014 stay), so every edge looks the same on every map and a fixed piece
  fixes everywhere; a few variant pieces picked at random break up open ground. Buildings,
  trees, rocks and fences are whole sprites (note 99). A sparing, hand-placed detail layer
  adds one-off touches where a map needs character (the square, festival spots). Not Stardew,
  which places every tile by hand (saved page Modding:Maps). Storage: see below.
- **Piece set: 16 per ground type per season, dual grid** (owner, 2026-11-29, after comparing
  `art-source/autotile-test/compare_16_vs_47.png` and `compare_matched.png`; the owner preferred
  the 16 look in both). Pieces sit on cell corners, half a tile off the map grid; the map
  painter places them offset with one extra row and column at the edges. Ground types are drawn
  over each other in a fixed order. - **Look: A** (owner, 2026-11-29, `look_choices.png`): every ground type, water included, is
  drawn full width (the drawn edge is the cell edge, so it matches where you can walk) and cells
  touching only at a corner join. Staircase edges on diagonals are handled by:
  - **Diagonal pieces** (`diagonals_and_edges.png`): 10 more per ground type (4 outer corners, 4
    inner corners, 2 joins) cut at 45 degrees. That makes 26 pieces per type per season.
  - **Painter rule and joints** (owner, 2026-11-29, `joints.png` panel 3, script
    `make_joints.py`): the painter uses a diagonal piece only where the same piece repeats in a
    run of 3 or more along the 45 degree line, and never on an outer corner that sits on a
    straight edge of 2 or more pieces. So diagonal runs become straight lines, while plaza
    corners, path feet, lone cells and holes keep round corners. No joint pieces: where a
    diagonal meets a straight path or a plaza a one-tile step stays, and the detail layer
    smooths it where a map needs it. Not Stardew, which places every tile by hand.
  - **Edge variants:** 2 or 3 versions of each straight edge piece (a grass notch, a path bulge,
    a tuft), picked by a stable random per spot, to break the regular rhythm.
  - **The detail layer** on diagonals that matter, and the map habit of straight runs with bends.
- **Detail layer storage** (owner, 2026-11-29):
  - **Named objects.** Each map gets a Tiled object layer `detail`. A mark is a point object
    whose `name` is a detail sheet cell name (for example `path-crack-2`), at a pixel
    position. No tile numbers, so the export script can reorder sheets freely. Tiled shows
    the marks as dots, not pictures. Not Stardew, which uses tile layers by tile number (saved
    page Modding:Maps, which also warns that reordering a tilesheet breaks maps).
  - **Snapped to 4 px**, so a mark can sit on the dual grid joints half a tile off the map
    grid. Not Stardew (tile grid only).
  - **Seasons:** a mark is placed once. Each season's detail sheet has its own picture for
    that name; a season with no cell for it draws nothing (flowers gone in winter).
  - **Two layers** (Stardew has Front and AlwaysFront): `detail` is flat, drawn over the
    ground and autotile pieces and under people, crops and objects. `detail-front` is drawn
    over everything, the player included, for overhanging leaves and roof edges. Neither has
    collision or any game effect; anything that blocks or sorts by depth stays a whole sprite
    (note 99).
  - **Defaults, not asked:** festival and other variants use the existing suffix rule
    (`detail-night-market`, `detail-front-night-market`), shown under the same flags as the
    other variant layers (ADR 0014). No flip or rotate; a mirrored mark is its own cell. A
    map test checks that every name exists in the detail sheets and every position is a
    multiple of 4. Claude places marks by script; the layout page (note 87) shows them later.

## Sheet list and cell names (owner, 2026-11-29)

Counted from the running game on 2026-11-29: 1,035 textures, of which about 990 are painted
pictures in about 40 key families (the rest are text labels, the two map canvases and the
placeholder tile strip, which get no sheet).

- **File names:** `art/<family>/<family>-<kind>[-<season>].png`, with the name file beside
  it under the same name. Season sheets hold the same names in each season; the loader picks
  the current season's sheet.
- **Name files list full texture keys** (owner): `items-fish.json` lists `"icon-carp"`, the
  exact key the game asks for, so a code search for a key finds its cell. The file is
  `{ "cell": [16, 16], "names": [...] }`; the cell size is per sheet. Not Stardew, which finds
  sprites by position with no names.
- **Layout (default, not asked):** 16 cells to a row, filled left to right, new cells at the
  end. Pictures smaller than the cell sit bottom centre, so anchors match today's sprites.
- **Item icons by kind, about 12 sheets** (owner): `items-seeds`, `items-crops`,
  `items-forage`, `items-fish`, `items-minerals` (ores, gems, geodes), `items-artifacts`,
  `items-dishes`, `items-artisan`, `items-tools`, `items-wear` (rings, boots, hats, clothes),
  `items-materials`, `items-misc`. The export script sorts each icon with the same lookups
  the game uses today (`iconKey` in `src/scenes/art.ts`); anything unmatched goes to
  `items-misc`. Not Stardew, which (from memory, not checked) keeps most items on one big
  object sheet.
- **The other families (default, not asked):**

  | Folder | Sheets | Keys today |
  | --- | --- | --- |
  | `art/crops/` | `crops-stages`, one row per crop | `crop-<id>-<stage>` (108) |
  | `art/placed/` | `placed-machines` (machines, tappers, sprinklers, crab pots, garden pot), `placed-furniture`, `placed-decor` (farm decor, wallpaper and floors, lights, chests), `pond-body`, `pond-parts` and `pond-fish` (the fish pond, note 93) | `machine-*`, `furniture-*`, `farmdecor-*`, `decor-*`, `light-*`, `chest-*`, `fish-pond*` |
  | `art/nature/` | `nature-<season>` (trees, fruit trees, stumps, weeds, grass, twig), `nature-rocks` (no season), `nature-forage` | `tree-*`, `fruit-*`, `stump-*`, `weed`, `grass`, `twig`, `rock-*`, `forage-*` |
  | `art/creatures/` | `creatures` | `creature-*` (16) |
  | `art/animals/` | `animals` (32 by 32 cells, the horse included) | `animal-*`, `steed` |
  | `art/people/` | named when the note 15 body is drawn (layers: body, clothes, hair, hats) | `player`, `villager-*`, `hat-shape` |
  | `art/terrain/` | `terrain-<ground>-<season>`, one per ground type; interiors and the mines have no season | none (painted into the map canvas) |
  | `art/detail/` | `detail-<season>`, flat and front marks together (the map layer decides the draw order) | none (new) |
  | `art/ui/` | `ui-frame` | `ui-frame` |

- **Autotile cell names, descriptive** (owner). Pieces are named by where the ground type
  sits in the four corners (tl, tr, bl, br) of the dual grid piece:
  - `full` (all four), `corner-tl` and so on (one corner), `edge-top`, `edge-bottom`,
    `edge-left`, `edge-right` (two on one side), `inner-tl` and so on (three, named by the
    missing corner), `join-tlbr` and `join-trbl` (two opposite). The empty piece is not drawn.
    That is 15 cells.
  - Diagonals: `diag-corner-tl` and so on, `diag-inner-tl` and so on, `diag-join-tlbr`,
    `diag-join-trbl` (10).
  - Variants add `-v2`, `-v3`: `edge-top-v2` (edge variants), `full-v2` (open ground).
  Not Stardew, whose map tiles are numbered positions on a tilesheet (saved page
  Modding:Maps).

## Still open

Nothing in this note. Portraits were settled 2026-11-29 as pixel art from the owner's pencil
(note 15 decision 1); they go in `art/portraits/`, one sheet per person,
`portraits-<person>.png`, 64 by 64 cells named `portrait-<person>-<expression>`
(`portrait-hattie-neutral`), neutral first. Next: the style target (note 99).

## Icon polish round and the next icon sets (owner, 2026-12-07)

The owner asked for another polish round on the item icons, hand drawn with px where that
helps, and for the remaining sets to join the build list. A contact sheet of every item
sheet at 3x on the slot colour found old placeholder pictures still inside the sheets that
were redrawn. Packages, in order (two agents at once this session; a `b` package is the
shape pass of the one before it):

- **IP1 artisan polish (hand pass):** the open points from I6b: cloth reads at 1x, the dye shows
  in the crock (wider mouth, the dye colour on the belly), morel unlike a pine cone, and the red
  heaps (apple, pomegranate, tomato, spice berry) told apart by silhouette, not only inner marks.
- **IP2 dishes and materials polish (hand pass):** the plated dishes read at 1x (the food stands
  up, the plate is only a base), the pomegranate crown not a beet top, simpler treat ends, and
  the brass button not a ring pendant.
- **IP3 tools polish (hand pass):** the three baits as three distinct readable forms, the tangled
  line, and the tool tiers told apart at 1x.
- **I9, I9b the forage goods** in `items-forage` (7 old pictures): elderfruit, goat milk, maple
  syrup, milk, pale lichen, pondweed, truffle.
- **I10, I10b the fish sheet goods and shellfish** (18 old pictures): five jellies, frostfin,
  lamp minnow, midnight gar, pearl, shell and the eight shellfish.
- **I11, I11b roe and aged roe** (124 old blobs): two shared forms tinted from each fish's own
  colours; the shape pass works on the two forms, the tints are colour only.
- **Then the sets not yet drawn,** most seen first: minerals (69, I8 and I8b), seeds (39), misc
  (23), wear (112), artifacts (42).

## Icon drawing rules: redraw for solid, lit items (owner, 2026-12-07)

The owner, after the polish round: the tools "still don't look great"; compare with Stardew's
item icons (the saved wiki bundle page). Side by side at 8x
(`art-source/build/review/tools-vs-ref-8x.png`, git ignored) the gap is in how the items are
drawn, not in single pixels, so polishing again will not close it. The owner chose a redraw,
as close to the Stardew way of drawing items as possible (the ideas, never its pixels,
ADR 0002), in iterations. Every icon drawn from now on, and every set redrawn, follows these
rules:

1. **A solid object seen a little from above.** Show a top face and a front face (a bar is a
   block, a pot shows its rim, a can shows the top of its body), not a flat side cut-out.
2. **Lit from the top left in four bands.** A small bright shine (the ramp's top step, or
   `cream` or `linen` top for a near white glint) on the top left edges, a light face, a mid
   tone, and a deep shadow on the bottom right. Bands follow the form: along a cylinder, across
   a block's faces.
3. **Bulk.** The item fills about 13 to 16 pixels in its long direction and covers about 90 to
   200 pixels. No part that carries the read is one pixel wide: handles, rods and shafts are
   two pixels with a lit side and a shadow side.
4. **Diagonal pose for long items.** Tools, rods, weapons, bars and logs lie across the cell
   from the bottom left to the top right, the working end (head, tip) at the top right.
5. **Shadows and outline in the item's own hue.** The outline is the darkest step of the part's
   own ramp (deep red brown under copper, deep navy under steel), never a grey or a near black
   shared by every part. The outline may drop on the lit top left edge where the shine meets
   the slot colour.
6. **One bold shape and one detail.** Pick the silhouette that names the item and one telling
   detail (a gem stud, a hook, a worm). No clutter that turns to noise at 1x.

Check each icon at 1x and 3x on the slot colour beside its neighbours; it must read alone at 1x.

World objects that double as icons (placed machines, IR15a4) match the icons' finish: the full
value range (a near white shine down to the darkest outline step), one cream shine on the main
shape's lit corner, and clean saturated ramps (wood on `hair`, iron on the bright `silver` steps).

Redraw packages, one agent at a time (Opus: a redesign of the whole look):

- **RT1 the main tools:** axe, hoe, pickaxe and watering can with their tiers (t1 to t4),
  scythe, tapper, heavy tapper. Tiers keep the ramps of I1 (basic `stone`, copper `amber`,
  steel `silver`, gold `gold`, Hearthsilver `sage`) and the top tier's gem stud.
- **RT2 the fishing gear and weapons:** rods, baits, floats, lures, hook, tangled line, slings,
  rolling pins, switches.
- Then the owner's look; the same rules then go to the other sheets.

Owner's look at RT1 to RT2b (2026-12-07): "much better", but make the shapes more obvious.
The pickaxe is good. Answers:

- **Hoe and axe heads face-on, bigger than Stardew's.** The head is a big flat plate seen from
  its broad side, over half the icon, on a shorter straight handle from the bottom left. Hoe:
  a wide rectangular blade across the handle end. Axe: a broad wedge with a curved cutting
  edge on one side and a short poll on the other.
- **Tiers:** one shape per tool, the metal colour changes and the top tier keeps its red gem.
- **Scope (RT3):** the main tools. Hoe and axe redrawn; the pickaxe kept; the can, scythe and
  tappers checked against the same idea (big, plain silhouette) and redrawn only where not
  obvious enough. Fishing gear and weapons stay as RT2a and RT2b left them.
- **Handles:** keep the current warm wood (RT1b), only longer and straighter where needed.

Owner's look at RT3 (2026-12-07): the hoe reads as a hammer; the axe makes no physical sense;
the can looks weird; the scythe faces the wrong way; the tapper is not recognisable. Answers
for RT4 (the pickaxe and the I1 tiers stay):

- **Head across the handle end, edge facing down.** With the handle rising from the bottom
  left, the head sits at right angles to it along the other diagonal. Axe: a short poll at the
  top left, the blade flaring to the bottom right, the bright cutting edge facing down. Hoe:
  a broad rectangular plate, the handle through a socket near its top left corner, the plate
  hanging down to the right with its bright edge at the bottom. Heads stay bigger than
  Stardew's (the RT3 answer).
- **Scythe:** the long handle rises from the bottom left; at the top the blade sweeps out to
  the right and curves down, its sharp inner edge facing down toward the handle.
- **Watering can:** it reads as a kettle and the hoop is odd. A taller body with straight
  sides (a garden can), and a handle along the top from the back to the middle or on the
  back; spout and rose stay.
- **Tapper:** a short piece of tree trunk with bark, a metal spout driven into it and a bucket
  hanging below with sap dripping in. The heavy tapper is the same with a bigger bucket and a
  metal band.

Top tier colour (owner, 2026-12-07): Hearthsilver stood too close to the stone and steel tiers
in `sage`. It moves to the `azure` ramp (already in the palette), with the red gem stud kept.
This applies to every Hearthsilver item: the t4 tools, the Hearthsilver sling, rolling pin and
switch, the Hearthwell rod's reel, and the Hearthsilver ore and bar in `items-minerals`.

## Built

Step 2, first half (2026-12-04): `scripts/art/export-sheets.mjs` (`npm run art:seed`) seeded 963 painted
16 by 16 pictures into 20 sheets with name files: `items/` 634 keys in 11 kind sheets (artifacts 42,
artisan 43, dishes 30, fish 194, forage 7, materials 24, minerals 69, misc 23, seeds 39, tools 51, wear
112), `crops/crops-stages` 108, `placed/` machines 25, furniture 68, decor 37, ponds 2 (80 by 80),
`nature/` forage 39, rocks 11, plants 23, `creatures/creatures` 16. `--verify` reports `963 keys, 0
differ`. Left on the painters: people, animals, the UI frame, soil, the tile strip, text labels, shadow
strips, small ambient bits (303 keys, outside the 16 by 16 families) and the map canvases (264, made
at run time); no key had more than one frame or changed with season, since the trees that change by
season are already in the version 10 sheets. The painters stay as the fallback until the next package
deletes them, and "glimpse art off" now skips only the version 10 folders.

Step 2, second half (2026-12-04): the painters for the 963 seeded keys are deleted, so those families
read only from the sheets. `src/scenes/art*.ts` went from 8563 to 3449 lines: `art-crops.ts` (1296)
is gone, `art.ts` 2516 to 539, `art-goods.ts` 915 to 147, `art-fish.ts` 420 to 63, `art-creatures.ts`
359 to 17, `art-shell.ts` 255 to 32, `art-tools.ts` 164 to 13. The look tables (shapes, palettes) went
with them; what stays is the key helpers and plain id sets (`FISH_IDS`, `SHELL_IDS`, `GOOD_IDS`) that
`iconKey` uses, with a test that every id's key is in an item sheet's name file. Still painting, because
the sheets do not give them: the tile strip, the player, the people, the animals, soil, the UI frame,
and the map, ambient and shadow canvases. The export script and `npm run art:seed` are deleted with
`--verify` (it needs the painters). Proof: the set of 3876 texture keys (random-id canvases aside) and
every size after the farm scene starts was the same before and after.

Package I1, the tool icons, structure pass (2026-12-05): all 51 icons of `items-tools` redrawn in the
version 10 palette, top left light, a dark outline per part, written by
`art-source/icons-tools/tools-seed.py` (one `icon-<key>.png` per key beside it, 16 by 16; it refuses
to overwrite without `--force`; the shape pass I1b edits the PNGs and freezes it).
`scripts/art/export_glimpse.py` (`tool_icons`) packs them into `art/items/items-tools.png` with the
same keys and order, on the `home` palette, so no scene code changed.
`art-source/icons-tools/tools-review.py` writes `art-source/build/review/i1-tools-8x.png` (old beside
new). Tiers part by metal ramp: basic `stone`, copper `amber`, steel and iron `silver`, gold `gold`,
Hearthsilver `sage`; handles `timber`. For I1b to fix: the hoe heads read as round blobs (give them
a flat blade with a clear edge); the axe heads are plain wedges (add a bit and a bevel); watering
cans are a squat body (a taller body, a longer spout, the water band is a placeholder); the rods and
the hazel switch outline to near black at one pixel wide (lighten the line); the tangled line is
a pink scribble; the glint lure and magpie hook hooks are untidy; the slings and the heavy tapper
are heavy and dark; the pickaxe heads are fat arches; weapon families (switch, rolling pin, sling)
were guessed from their names and the combat families.

Package I1b, the tool icons, shape pass (2026-12-05): the hoe heads are a flat blade with a bright edge, the
axe heads have a socket, a bit and a cheek, the pickaxe heads are slim and pointed, the watering cans
have a taller body, a hoop, a longer spout with a rose and a handle (the water band is gone), the rods
and the hazel switch are a lit line with a shadow side and no black outline (mid brown, so they hold on
the slot colour), the tangled line is a cream cord knot, the glint lure and magpie hook have a clean
hook, and the slings and tappers are lighter. Tier ramps unchanged; steel (grey navy) and Hearthsilver
(teal) read apart at 1x. `tools-seed.py` is frozen; the PNGs are the source. Review:
`tools-review.py --seed-rev wp/tool-icons` writes `i1b-tools-8x.png` and `i1b-tools-1x.png`.
Weapon families not in the I1 list (switch, rolling pin) are untouched.

Package I2, the forage icons, structure pass (2026-12-05): the forage pictures live in
`art/nature/nature-forage` (39 keys, `forage-<id>`, one per wild good in `forage.json`), not in
`items-forage` (its 7 are animal and tree goods such as milk and elderfruit, not wild forage,
and stay as they are). One picture serves the ground in the world and the pack icon
(`iconKey` returns `forageKey`), so each stands on row 15. All 39 redrawn in
`art-source/icons-forage/forage-seed.py` (one `forage-<id>.png` per key beside it; refuses to
overwrite without `--force`), version 10 palette, top left light, a dark outline per part,
greens on `crop`, no land ramp. `scripts/art/export_glimpse.py` (`forage_icons`) packs them
into the same sheet and keys on `home`, so no scene code changed. `forage-review.py` writes
`art-source/build/review/i2-forage-8x.png` (old beside new). For I2b to fix: the old pictures
had a soft ground shadow on row 15 and the new have none (add a small one, or leave it to the
note 125 shadows); the periwinkle and pin urchin read as plain blue balls (periwinkle needs a
spiral and a lip, the urchin short spines and a darker body); the chestnut husk and the
holly sprig are shapeless masses (spiked husk with a nut; a leaf with a spiked edge and berry
pair); crocus, snowdrop, sweet pea and wild garlic flowers are tiny; the leaves are all the
one lens shape (vary and add veins); the berry clusters (bramble, grape, salmonberry) are
round dots with no lit highlight; the snow tuber, wild ginger and spiral shell are muddy;
the plum on `linen` is a pale mauve, ask for a purple ramp if it should be darker; the
dark berries on `azure` read blue rather than black.

Package I2b, the forage icons, shape pass (2026-12-05): 23 of the 39 pictures redrawn with the seed
helpers in a one-off script (judged at 8x, then 1x and 3x on grass green and on the slot colour
(207,191,165)); the other 16 (mushrooms, shells, nuts, roots) were left as seeded. Periwinkle has
a spiral whorl and a pale lip; the pin urchin is a dark purple (`root`) body with a ring of
twelve short spines; the chestnut is a spiked green husk split to show a glossy nut; the holly
sprig is two spiked leaves with a vein and a red berry pair. Crocus (purple, gold stamens),
snowdrop (two hanging bells), sweet pea (three blooms) and wild garlic (a star umbel) fill the
tile. Leaves vary by plant: daffodil straps, dandelion rosette, horseradish broad veined leaves,
leek flat blades, spring onion tubes, winter cress round lobes, and pointed veined leaves on
the crab apple, plum and rose hip. Bramble, grape and salmonberry berries each carry a lit
pixel. Snow tuber, wild ginger (knotted rhizome, heart leaves) and spiral shell (banded whorl,
bright mouth) are redrawn. The plum is now purple (`root`). No ground shadow in the picture:
note 125 step 3 lists forage under "No shadow", so forage gets none from the game either and
the pictures stand on the ground with none (a follow-up if the owner wants one: a `footShadow`
for forage, not a painted one). `forage-seed.py` is frozen (exits with a message). Review:
`art-source/build/review/i2b-forage-8x.png` (seed left, pass right) and `i2b-forage-1x.png`.

Package I3, the fish icons, batch 1, structure pass (2026-12-05): the fish pictures are the
`icon-fish-<id>` cells of `art/items/items-fish` (the other cells there, roe, goods and shells,
stay). Batch 1 is 43 of the 52 fish in `fish.json`: every fish of the river (9), forest lake (6),
marsh lake (7), sea (10) and mountain lake (6) plus the woods pond fernscale and four cove fish
(pearlback, cove lantern, still water gar, velvet koi). The pond's carp and perch borrow the lake
pictures. Batch 1 list: reedling, brookslip, millrun, ferrywhisker, salmon, hearthside dace,
tallow eel, silverthread, old mossback, carp, perch, fernfin, mushroom loach, moonmirror, hermit
trout, fernscale, marshlight, bogwhisker, sunk boot loach, reed cat, catfish, bullhead, glassy
elver, sardine, skiff sprat, mackerel, mullet, cod, kelp ribbon, harbour ray, herring, lantern
squid, crowned tunny, cold quill, arctic char, granite gudgeon, echo pike, ember trout, glacier
ghost, pearlback, cove lantern, still water gar, velvet koi (the data has no skill gate, so the
cut is by water and rarity: common and uncommon in the home valley, plus the rare ones that sit in
those waters). Left for batch 2 (9): hush, dusk opal, deepglow, shell ghost (rare cove fish), and
the legends hearthwell carp, grandmother hush, valley king, moonlit mother, great hearthfin; their
old pictures stay in the sheet meanwhile.
Drawn in `art-source/icons-fish/fish-seed.py` (one `icon-fish-<id>.png` each, 16 by 16; refuses to
overwrite without `--force`; the shape pass I3b edits the PNGs and freezes it): side view, head
left, top left light, a dark outline per part (tail, fins, body). Body shapes: torpedo, deep,
eel (sine path), ribbon, ray, squid, catfish with whiskers, beaked (gar); fins fork, fan, lunate,
long, spiny, tall frond, finlets; patterns stripe, bars, spots, belly, back, masks. The purple
`root` ramp is the cove lantern. `scripts/art/export_glimpse.py` (`fish_icons`) writes the 43
pictures into their own cells of `items-fish.png` in place on `home`, same keys and order, so no
scene code changed. `art-source/icons-fish/fish-review.py` writes
`art-source/build/review/i3-fish-8x.png` (old beside new). For I3b to fix: the old pictures had a
soft ground shadow on row 15 and the new have none (note 125 step 3 may cover it); the outlines
are heavy for the small fish and the dark ramps (carp, catfish, bullhead, old mossback) turn
muddy at 1x; the anal and tail fins make spiky points under and behind many bodies (carp, perch,
koi, pearlback, ember trout), trim them to one clean fin; whiskers are near black and read as
legs on bogwhisker, ferrywhisker and reed cat; the eels (tallow eel, glassy elver, kelp ribbon,
mushroom loach, sunk boot loach) are soft bent tubes: give a clear head, a fin line and a tail
point, and the boot toe on the sunk boot loach is a block; the lantern squid is a red blob (a
longer mantle, fewer tentacles); the cove lantern lure is a large yellow ball; the moonmirror
crescent and koi patches are loose; the sardine, skiff sprat and herring still look alike at 1x
(vary length and the dark back band); perch and echo pike bars need to run top to bottom.

Package I4, the fish icons, batch 2, structure pass (2026-12-05): the last 9 fish, seeded in
`fish-seed.py` (`BATCH2`; `--only <ids>` writes just named pictures, so the 43 of batch 1 stay
untouched): the rare cove fish hush (slim, pale blue, dawn pink stripe), dusk opal (purple `root`
body, opal spots), deepglow (dark body, glow spots, pale eye), shell ghost (pale, scale arcs), and
the legends, each filling the cell with a body 9 to 10 rows deep: hearthwell carp (gold, whiskers,
long crest, red scale spots), grandmother hush (purple `root`, tall crest, pale stripe), valley
king (blue, small gold crown, gold fins), moonlit mother (silver, moon crescent, long anal fin),
great hearthfin (red, tall gold sail, finlets). `fish_icons()` now writes all 52 pictures
(`fish-review.py --only <ids> --out i4-fish-8x.png` gives the review at
`art-source/build/review/i4-fish-8x.png`). For I4b to fix: the crest, sail and tail fins are
spiky on the legends (hearthwell carp, great hearthfin, valley king): round them to one fin
each; deepglow reads red (the `cloth` ramp), recolour it to deep blue or purple with the glow
spots kept; the moonlit mother crescent is a blotch, draw a clean arc; shell ghost scale
checks are too regular and dark, soften to a few arcs; hush is plain at 1x (add the dawn
stripe contrast); dusk opal spots are noisy; the legend outlines are heavy and the red ramps
muddy at 1x; the whiskers on the carp and grandmother hush are thin dark ticks.

Package I4b, the fish icons, batch 2, shape pass (2026-12-05): the 9 pictures redrawn in the I3b
house style with the I3b one-off pass helpers (one selective outline, pixel tails with lobes two
wide, despiked fins), judged at 8x, then 1x and 3x on water blue and the slot colour. The legends
keep their 9 to 10 row bodies and get one rounded crest each (a sine profile, no spikes): a long
low amber crest on the hearthwell carp, a tall red crest on the grandmother hush, a tall gold sail
on the great hearthfin (now the `cloth` ramp, steps 2 to 4, with an amber belly, since `roof` is a
house variant ramp and turned brown); the valley king's gold dorsal moves back clear of a five
pixel gold crown. Deepglow is deep blue (`azure` body, `water` fins) with cyan glow spots and the
pale eye; the moonlit mother is blue grey with a thin pale crescent; the shell ghost has two soft
`shoal` arcs; hush has a root pink stripe under a pale line; dusk opal has one soft opal glow on a
darker purple body. Barbels are one short pale pair (cream or linen) on the carp and grandmother
hush. Review: `art-source/build/review/i4b-fish-8x.png` (seed left, pass right, with 1x and 3x) and
`i4b-fish-1x.png` (beside six batch 1 fish).

Package I3b, the fish icons, batch 1, shape pass (2026-12-05): all 43 pictures redrawn with the seed
helpers in a one-off script (judged at 8x, then 1x and 3x on water blue and on the slot colour
(207,191,165)). One selective outline around the whole fish replaces the outline per part: step 1
of the touching ramp on the lit top and left, step 0 on the bottom and right, so small fish carry a
lighter line and fins no longer grow a ring each. Tails are pixel shapes with lobes two wide (fork
and lunate a clear V, fan a flared edge with a shallow notch); a fin pixel held by one neighbour is
trimmed, so no spikes under or behind the bodies. Dorsals are low rounded crowns; anal fins are one
row at most; the spiny dorsals (perch, cold quill) are one solid fin with light rays. Dark ramps
(bark, needle, stone, timber, sage, crop, shoal, root, leaf) move up one step and no body goes below
step 2. Whiskers are at most two short pale barbels per side (cream, amber, gold or the body's
light step), drawn over the outline. The eels (tallow eel, glassy elver, kelp ribbon) are an S with
a round head and a fin line along the back and belly; the loaches keep a gentle curve and a fin
line, and the sunk boot loach's tail ends in a drawn boot (leg, cuff, toe, sole). The lantern squid
is drawn by hand mantle up: a pointed mantle with fins at its tip, a head with two eyes and six
splayed arms, two glow spots. The cove lantern's lure is a thin stalk and a two pixel glow. The
skiff sprat is the smallest (8 long, a gold back line), the sardine is slim with a row of dark
flank spots, the herring the deepest with a two row dark blue back. Perch and echo pike bars run top
to bottom; the moonmirror crescent and the koi patches are clean blobs. No ground shadow (note 125
step 3, as for forage). `fish-seed.py` is frozen (exits with a message). Review:
`art-source/build/review/i3b-fish-8x.png` (seed left, pass right) and `i3b-fish-1x.png`.

Package I5, the materials icons, structure pass (2026-12-07): all 24 icons of `items-materials`
redrawn in the version 10 palette, top left light, a dark outline per part, 16 by 16, written by
`art-source/icons-materials/materials-seed.py` (one `icon-<key>.png` per key beside it; it refuses
to overwrite without `--force`; the shape pass I5b edits the PNGs and then freezes it).
`scripts/art/export_glimpse.py` (`materials_icons`) packs them into `art/items/items-materials.png`
with the same keys and order, on `home`, so no scene code changed. Fertilizers are dirt coloured
sacks with a tier label (basic `stone`, quality `amber`, speed `sage`); retaining soils are
terracotta pots heaped with dark soil (quality has amber flecks); wood is two split logs and
hardwood one dark log with growth rings on the cut end; sap an amber drop and oak resin a rounded
amber lump with a bark chip; fiber a tied twisted bundle on `cream`; hay a tied gold bundle; wool a
linen skein and moonwool a pale `silver` skein with blue sparks; moss a leaf clump; moth dust a
corked glass vial of pale powder; pine tar a grey pot of dark tar; wax a pale cream block; feather,
bat wing (on `wool` grey), glass bead (`azure`), brass button (`gold`), bug meat (`fruit`),
driftwood (`cream`) and ice shard (`shoal`) by name. No ground shadow. Review:
`art-source/icons-materials/materials-review.py` writes `art-source/build/review/i5-materials-8x.png`
(old beside new) and `i5-materials-1x.png` (1x and 3x on the slot colour). For I5b to fix: the
sacks read a little like jars (add a floppy top and a patch seam); the two retaining soil pots
differ only by flecks (give the quality pot a tier band or a second soil tone); the outline of the
linen and `cream` pieces (wool, feather, wax, fiber) is a pink brown, check it against the slot;
the wax block and the hardwood rings are blocky; the bat wing is a dark flat sheet (stronger
finger bones and a scalloped edge); bug meat is a plain red lump with two stub legs (read it as a
grub or a cutlet); the moonwool sparks and the wool wrap lines are noise at 1x; the glass bead and
the brass button are near circles with the same grammar (add a thread, a shank); moth dust and sap
are the strongest, keep their shapes.

Package I5b, the materials icons, shape pass (2026-12-07): 13 of the 24 icons edited with px,
judged crop by crop at 8x; the rest kept. Fertilizer sacks are now sacks (a tied neck on a
bark cord, a floppy gathered top with two ears, a stitched seam, a smaller sewn tier patch, a
bulging foot); the quality retaining soil pot has an amber tier band round its belly, amber
flecks and a lighter loam patch, so it differs from the basic pot by more than flecks; wool and
moonwool are puffy lobed clumps with no wrap lines or sparks (moonwool a silver clump with a pale
blue shade on its lower side); wool, feather and wax drop the pink `linen` outline for the brown
`cream` outline (m0), which holds on the slot colour; the feather has a quill, a notched vane
and a lit side; the wax is a rounded puck with a bevel, a dent and a drip; the hardwood is a
horizontal log with a round cut end and concentric timber rings and a furrowed bark side; the bat
wing has a wrist, three finger bones and a scalloped lower edge; bug meat is a drumstick (a plump
red lobe and a jointed chitin leg bone with spurs); the glass bead is lit and has a thread
through it with dark hole mouths; the brass button has a shank loop on top and two holes with a
thread between them. Moth dust, sap and the unlisted icons are untouched. `materials-seed.py` is
frozen (exits with a message, even with `--force`); the PNGs are the source. `fiber` was left
as it was (its outline is `cream`, not pink). Review: `materials-review.py --seed-rev HEAD`
(HEAD being the I5 commit) writes `art-source/build/review/i5b-materials-8x.png` (I5 left,
pass right) and `i5b-materials-1x.png`. Open: the button reads a little like a ring pendant at
8x; the gap is the two holes next to a thread.

Package I6, the artisan goods icons, structure pass (2026-12-07): all 43 icons of `items-artisan`
redrawn in the version 10 palette, top left light, a dark outline per part, 16 by 16, written by
`art-source/icons-artisan/artisan-seed.py` (one `icon-<key>.png` per key beside it; it refuses to
overwrite without `--force`; the shape pass I6b edits the PNGs and then freezes it).
`scripts/art/export_glimpse.py` (`artisan_icons`) packs them into `art/items/items-artisan.png`
with the same keys and order, on `home`, so no scene code changed. Bottles share a build (dark
outline, pale glass neck, cork, cream label): wine a tall deep red `fruit` bottle, mead a round
bellied `wall` orange bottle, juice a short salmon bottle with a green cap, oil a small round gold
flask, beer a brown mug with a foam head and handle. Jars share a body and differ by lid and
content: jam a berry red jar with a cream cloth lid tied with twine, pickles a pale green brine
jar with three dark spears and a stone lid, honey a squat amber jar with a dipper, mayonnaise a
cream jar with a gold lid and a red label. Cheese is a gold wedge with holes and an amber rind;
cloth three folded layers of `azure` with a cream selvedge. The 22 dried goods share one form, a
twine with two strings of two pieces, in three piece shapes: slices (apple, apricot, orange,
peach, melon, tomato, crab apple, pomegranate, wild plum) with a rim and a pale flesh, berries
(cherry with a stem to the twine, cranberry darker, grape, bramble berry, spice berry,
salmonberry), caps (cave mushroom, chanterelle funnel, field mushroom, morel with pits, snowcap),
plus rose hip (a tall oval with a crown) and hot pepper (two long curled pods). The tints come
from the crop and forage icons by ramp. The 9 dyes share one stone pot with the dye in its
mouth and in a band on its belly (blue `azure` 4, indigo `azure` 2, green `crop`, orange `wall`,
pink and purple `root`, red `fruit`, violet `limewash`, yellow `bloom`); green tea is a cream cup
of green tea with two leaves. No ground shadow. Review:
`art-source/icons-artisan/artisan-review.py` writes `art-source/build/review/i6-artisan-8x.png`
(old beside new) and `i6-artisan-1x.png` (1x and 3x on the slot colour). For I6b to fix:
the dried goods are the weakest family (two strings of two small pieces with a thick outline
read as a pattern, not as a bundle; give them a hanging twine knot, vary the piece sizes and
drop the pure grid); the look-alike reds (cherry, cranberry, tomato, pomegranate) still differ
mostly by shape, so give cranberry a smaller berry, tomato a seed cavity and pomegranate a
crown; the mushroom caps are 4 pixels wide and barely read (morel and cave mushroom especially);
violet is a grey purple and pink is mauve, check both beside the other dyes; the dye pots are
five identical blobs with a lid like ellipse, add a rim and a pour lip; the cheese holes are
single pixels; the cloth bolt looks like a book at 1x (add a loose fold or a thread); the
beer mug handle is thin; the honey dipper has no head and the juice and wine bottles have the
same label stamp; green tea is the least clear (a tin or a bigger cup with steam).

Package I6b, the artisan goods icons, shape pass (2026-12-07): 38 of the 43 icons redrawn or
edited, judged at 8x and on the slot colour at 1x; jam, mayonnaise, mead, oil and pickles kept.
The 22 dried goods are now one form, a small heap of three irregular pieces (or six small ones
for berries) with a dark rind outline and a lit top left, no twine, and a piece shape per
source: rings with a dark core for apple (red rim) and crab apple (gold rim); creased halves for
apricot, peach (pale cut face with a red pit hollow) and wild plum (dark prunes); wrinkled raisins
for grape; whole berries for cranberry (small, dark), spice berry (light red with a green calyx),
salmonberry and bramble berry (big, with sparse drupelet marks; bramble now `azure` like its
forage icon, not brown); cherries on three stems joined at a knot; three separate crinkled pods
for hot pepper; orange wheels with segment spokes; melon crescents (gold flesh, a green rind on
the lower edge, a seed); split halves with seeds for pomegranate (sparse arils, a crown on one)
and tomato (a centre wall and gold seeds); rose hips as tall ovals with a dark sepal crown; and
mushroom slices in profile, cap over stem (field mushroom a cream dome with a gill line, snowcap
silver, cave mushroom a pale `shoal` bulb, chanterelle a trumpet running into its stem, morel a
tall pitted cone). The dyes share one round crock seen a little from above: an open mouth (a
stone ring round the dye), a pour lip up right with a drip down the belly and a stained band.
Pink is `linen` 3 over `root` 5 and 4, purple `root` 3 to 1, violet `root` 3 and 2 into
`azure` 2; the palette has no pure pink or blue violet ramp, so these are the closest. Cheese has
2 by 2 holes shaded inside; cloth is a roll with its spiral end at the left and a loose end draped
down in front with folds and a cream selvedge hem; the beer mug has a 2 pixel handle and stave
marks; the honey dipper has a ribbed gold head; wine has a grape bunch label, juice a round label
with an orange; green tea is a cup on a saucer with a sprig of two leaves above it. Drawn with a
one-off script on the seed's helpers (not committed); `artisan-seed.py` is frozen (exits with a
message, even with `--force`); the PNGs are the source. Review: `artisan-review.py --seed-rev
<I6 commit>` writes `art-source/build/review/i6b-artisan-8x.png` (I6 left, pass right) and
`i6b-artisan-1x.png`. Open: the cloth is still a blue lump at 1x; the dye pots read as pots but
the dye shows mostly as the band, the mouth is small; morel reads close to a pine cone; the
heaps of the same size and red (apple, pomegranate, tomato, spice berry) still lean on their
inner marks at 1x.

Package I7, the dishes icons, structure pass (2026-12-07): all 30 icons of `items-dishes`
redrawn in the version 10 palette, top left light, a dark outline per part, 16 by 16, written by
`art-source/icons-dishes/dishes-seed.py` (one `icon-<key>.png` per key beside it; it refuses to
overwrite without `--force`; the shape pass I7b edits the PNGs and then freezes it).
`scripts/art/export_glimpse.py` (`dishes_icons`) packs them into `art/items/items-dishes.png`
with the same keys and order, on `home`, so no scene code changed. Families share forms. Soups
and stews share one `azure` glazed bowl seen from above with the broth's colour in an ellipse and
a few chunks (algae soup `leaf` green, fisher stew a brown broth with a `shoal` fish bit,
mushroom stew dark broth with two `roof` caps, pumpkin soup `amber` with a cream swirl, harvest
hotpot a `roof` broth with gold, amber, green and purple vegetables). Plated dishes share one
`cream` plate with a well (fried egg, hearty omelette, innkeepers roast with a bone end, cheese
melt on a slice, baked potato split with butter, mayo slaw with sage and amber shreds, garden
salad with tomatoes). Baked goods have no plate: bread an oval loaf with three scores, honey cake
a layered slab with an amber drip and a drop, market pie a round crust with a lattice over red
fruit, inn custard a small cream dish with a gold top. Herb tea is an `azure` cup on a saucer
with green tea and steam. Life elixir is a round glass flask of red with a cork and sparks, oil
of garlic a tall glass bottle of gold oil with a garlic bulb, miners treat a wrapped `amber` sweet
with twisted cream ends and a stone band. Eggs are plain (the duck egg larger, `sage` pale green
blue); frost berry a `azure` cluster of three with frost sparks; tea leaf one green leaf with a
midrib and a stem. Fruit is whole with a stem and a leaf, each its own shape: apple a cleft top
and two lobes, apricot small `amber` with a seam and a blush, cherry a pair on forked stems,
orange a dimpled sphere, peach a cleft with a `fruit` blush, pomegranate dark red with a crown.
Fruit tints come from the ramps the crop and artisan icons use. No ground shadow. Review:
`art-source/icons-dishes/dishes-review.py` writes `art-source/build/review/i7-dishes-8x.png`
(old beside new) and `i7-dishes-1x.png` (1x and 3x on the slot colour). For I7b to fix: the
bowl contents are a thin ellipse, so the soups differ mostly by colour (raise the chunks, add
steam or a ladle highlight, a bigger fish bit); mushroom stew and harvest hotpot are muddy dark
(lighten the broth, outline the caps); the plated dishes are low and wide, check them at 1x
(omelette and cheese melt especially); the tea leaf reads as a pickle (add a pointed tip,
notched edge, a curl); the leaves on apricot, peach, orange and cherry are blocky 4 pixel
wedges, shape them; pomegranate and apple are both red lobes, so give the pomegranate seed
glints and the apple a clearer cleft; the life elixir and oil of garlic share a silhouette, make
the oil bottle square shouldered; the miners treat is a barrel more than a sweet (a lump of
ore, a bow of paper); bread and honey cake need a light edge and a texture; fruit sizes are all
about 12 pixels, vary them (cherry and apricot smaller).

Package I7b, the dishes icons, shape pass (2026-12-07): 18 of the 30 icons edited, judged at
8x and at 1x on the slot colour; the rest kept. Soups: the broth sits lower in a deeper bowl and
the contents rise above the rim (a frond of algae, a big outlined fish with tail and eye in the
fisher stew, two outlined `roof` caps on cream stems in the mushroom stew, a seed crouton on the
pumpkin soup, gold, amber, green and purple pieces in the hotpot), each with a wisp of steam; the
mushroom stew and hotpot broths are the lighter `dirt` tan. The omelette is a tall folded dome and
the cheese melt a taller toast with a dripping cheese blanket, so both stand up from the plate
(the plate is lower and wider only as a base). The tea leaf is a longer pointed leaf with a
serrated edge, veins, a folded tip and a stem. Apple, orange, peach and apricot have pointed
outlined leaves in place of the 4 pixel wedges (cherry two small ones), the apple a deeper cleft
round its stem, the apricot and cherry are smaller (about 8 and 5 pixel fruit), the pomegranate a
darker red with a spiked outlined crown and seed glints. Oil of garlic is a square shouldered
bottle with a wide neck, so it no longer matches the round life elixir flask. The miners treat is
an oval sweet with a gloss stripe and fanned paper ends crimped with lines. Bread has a light
crust edge, lighter scores and speckle; honey cake a light top edge and crumb flecks. `dishes-seed.py`
is frozen (exits with a message, even with `--force`); the PNGs are the source. Review:
`dishes-review.py --seed-rev HEAD` (HEAD being the I7 commit) writes
`art-source/build/review/i7b-dishes-8x.png` (I7 left, pass right) and `i7b-dishes-1x.png`. No
crop or tree art exists for these fruits (the crops sheet has none of them), so the fruit tints
stay on the ramps I7 chose. Open: the pomegranate crown reads a little like a beet top, the treat
ends are busy at 8x, and the plated dishes are still wide at 1x.

Package IP1, the artisan goods icons, hand polish pass (2026-12-07): 15 of the 43 icons
edited with px helpers, judged at 8x and at 1x on the slot colour. Cloth is a bolt lying on its
side: a round end face with a lit outer ring, a dark inner ring and a cream tube core, the outer
layer edge running across the roll, and a cream selvedge down the right end. The 9 dye crocks
share a new body: a wide mouth whose dye surface is a full ellipse (a dark back line, a lit left,
a shaded right), a drip from the front lip down the shoulder, and the lower belly stained in the
dye colour; the stone is quieter (`stone` 2 and 3, `stone` 4 only on the rim) and the pour lip is
gone. The dye steps keep the I6b colours (the surface step is the old one). Dried morel is a tall
smooth capped morel with a honeycomb of dark `bark` 1 pits in lighter ridges and a pale `cream`
stem, plus a small one beside it. The red heaps now differ by silhouette and piece count: apple is
two rings standing up and overlapping, the cream flesh and dark core showing; pomegranate one wide
cut half with a spiked crown, pale pith walls and arils, and one loose aril; tomato three flat
wrinkled halves in a low wide spread; spice berry seven small round berries in a loose scatter
(green calyx dots on the big ones). `artisan-review.py` gained `--prefix`; `--seed-rev e704866c
--prefix ip1` writes `art-source/build/review/ip1-artisan-8x.png` (I6b left, IP1 right) and
`ip1-artisan-1x.png`. Open: the orange heaps (apricot, orange, salmonberry, rose hip) and the
purple heaps (grape, wild plum) are still alike in silhouette at 1x, the same fix as the reds
would part them; the honey jar reads as a box at 1x; peach is a soft pink blob; the cloth end
face rings are faint at 1x (the bolt reads by its cylinder and cream core).

Package IP2, the dishes and materials icons, hand polish pass (2026-12-07): 10 icons redrawn
with px helpers, judged at 8x and at 1x on the slot colour. The seven plated dishes now have the
food as the main mass (rows 3 to 11, up to 14 wide) and the plate only a base rim 3 pixels tall,
narrower than before: fried egg (a tall gold yolk dome on an outlined white splat), hearty
omelette (a tall folded gold dome with a crease, herb and tomato flecks), innkeepers roast (a
brown joint with a cream bone knob and a herb sprig), cheese melt (a tan toast with a gold cheese
blanket and dripping edges), baked potato (a tall brown oval, split top with cream flesh and a
butter pat), mayo slaw (a cream and sage mound with a jagged top and carrot flecks), garden salad
(a leafy mound with two outlined tomatoes). The pomegranate has a short stiff calyx of four dark
`bark` points sitting on the shoulder, and keeps its glint streak and seed dots. Miners treat is
a plain amber body with two twisted cream ends of two columns each. The brass button is a face-on
disc with a raised lit rim, a dark groove, four dark holes and no loop. `dishes-review.py` and
`materials-review.py` gained `--prefix`; `--seed-rev e704866c --prefix ip2` writes
`art-source/build/review/ip2-dishes-8x.png`, `ip2-dishes-1x.png`, `ip2-materials-8x.png` and
`ip2-materials-1x.png` (before left, after right). Open: the bat wing and the pine tar are dark
masses at 1x; wood and moonwool are soft; the fried egg white is pale on the cream plate; the
button face could take a second glint.

Package IP3, the tool icons, hand polish pass (2026-12-07): 11 icons redrawn or touched with px helpers
(a scratch script, not committed), judged at 8x and at 1x on the slot colour. The three baits differ by
silhouette: plain bait is a squat brown crock with red worms wriggling over the rim, fine bait a wide
silver tin with the lid propped open on its hinge and pink grubs on dark bait inside, salted bait a
tied cream paper twist beside a spill of dark bait with white salt. The tangled line is a dark cord
snarl of three loops with a red and white float at the top left and a hook at the right. Tiers: the
base to t3 metals already read apart at 1x (stone grey, copper, steel navy, gold), so their shapes and
colours are unchanged; steel and Hearthsilver (teal) were close in the slings and rolling pins, so
every top tier (axe, can, hoe and pickaxe t4, and the Hearthsilver rolling pin, sling and switch) gets
a small red gem stud (two pixels, one on the switch guard). `tools-review.py` gained `--prefix`;
`--seed-rev e704866c --prefix ip3` writes `art-source/build/review/ip3-tools-8x.png` and
`ip3-tools-1x.png` (before left, after right). Open: the hook in the tangled line is a plain J and
the float is small; the worm crock reads as a plant pot until the worms are seen; the pale ovals
(wide float, sounding float) and the storm lure are soft at 1x; the base axe, hoe and pickaxe head
(stone grey) sit close to the steel tier at 1x.

Package IP4, the leftovers of IP1 to IP3, hand polish pass (2026-12-07): 20 icons redrawn or
remapped with px helpers (a scratch script, not committed), judged at 8x and at 1x on the slot
colour. Artisan: dried apricot is two big creased halves with pit hollows, leaning together;
orange a single wheel standing up (outer rind, cream pith ring, eight segments with cream
spokes); salmonberry a loose trio of big drupelet berries with green calyxes; rose hip three tall
red-orange ovals with dark crowns; grape a dense pyramid of ten small raisins; wild plum two big
wrinkled prunes with highlights and stem nubs; peach one big half with a rosy rim, a pit hollow
holding a brown stone, and a dimple; honey a round-shouldered jar under a tied cream cloth lid
with a frill, a label, and a gold dipper standing beside it. Materials: bat wing tones lifted one
step (membrane `wool` 4, fingers 2, light `wool` 5 edge); pine tar a stone pot with a tar surface
and a bright gloss streak and drip; wood two logs with dark ring cores, a lit top stripe and
a clean outline; moonwool shaded by diagonal bands (`silver` 5 to 2) so the light side is clear.
Tools: the worm crock has a wide lip and two big red worms with pink highlights and a third
peeking; wide float and sounding float have a dark `bark` outline and a red band edged dark; the
storm lure has a navy and dark brown outline and a red stripe on the gold; the base axe, hoe and
pickaxe heads move from `stone` to the warm grey `wool` 1 to 5 (the t1 copper icons are not
`stone` and are unchanged). Dishes: the fried egg plate is two steps darker and the white's
shade one step darker. `--seed-rev edf08bd6 --prefix ip4` writes
`art-source/build/review/ip4-artisan-8x.png`, `ip4-artisan-1x.png` and the same for `materials`,
`tools` and `dishes` (before left, after right). Open: the base heads are only a mild warm grey
against steel (a rougher chipped edge would part them more); the peach is a red-rimmed half that
could be read as an apple at 1x; the pine tar gloss is a single pixel streak.

Package I8, the minerals icons, structure pass (2026-12-07): all 69 icons of `items-minerals`
redrawn in the version 10 palette, top left light, a dark outline per part, 16 by 16, no ground
shadow, written by `art-source/icons-minerals/minerals-seed.py` (one `icon-<key>.png` per key
beside it; refuses to overwrite without `--force`; the shape pass I8b edits the PNGs and then
freezes it). `scripts/art/export_glimpse.py` (`minerals_icons`, also called from `main()`) packs
them into `art/items/items-minerals.png`, same keys and order, on `home`. Families: ores (copper,
iron, gold, Hearthsilver) are one grey `stone` chunk with flecks or a vein in the metal's ramp;
bars share one ingot (lit top face, bevel) tinted `amber`, `silver`, `gold`, `sage`; geodes are
one round rough stone with a cut window (plain purple, frozen ice, magma glowing, omni with
colour flecks); coal a black faceted lump with a sheen; stone, clay, hazel stone plain chunks
of their own shape; slag obsidian and lava glass jagged glassy shards. Cut gems share one
faceted engine (eight crown facets round a lit table, a white glint) over different outlines:
round (cinder ruby, clover peridot), cushion (low a), horizontal rectangle (ember topaz),
emerald (low b, aquamarine, alexandrite two toned), oval and a mirrored oval (mid a, hoar
sapphire), pear (mid b, kunzite), hexagon (high a), pointed hexagon (glacier topaz), triangle
(northlight spinel), kite (diamond), heart (heartfire diamond). Crystals: single points
(quartz, snow beryl, a short zircon, a tourmaline with a dark cap and stripes, a downward
selenite icicle), clusters on a rock (citrine, amethyst, rime, loam, cinder), blades (kyanite
with ember tips, celestine), octahedra (the two fluorites), a rhombohedron (calcite). Cabochons
(sunstone, moonstone, garnet, jade disc), tumbled stones (carnelian, rhodonite, serpentine,
labradorite, onyx, chalcedony, amber drop), banded slabs (moss agate, forge and rust jasper,
scorch agate, sardonyx), two opals (frost, pyre) and the winter pearl. Colours follow the
names (cinder, ember, pyre warm; frost, rime, sleet, glacier icy; moss, fern, clover green).
Review: `art-source/icons-minerals/minerals-review.py` writes
`art-source/build/review/i8-minerals-8x.png` (old beside new) and `i8-minerals-1x.png` (1x and
3x on the slot colour); `--seed-rev <rev> --prefix i8b` for the shape pass. For I8b to fix:
too many gems are the same faceted blob at 1x (cinder ruby, peridot, low a, topaz differ mainly
by colour and a little outline); crystal clusters are three squat blocks on a flat rock, give
them lean and different heights; the ore flecks are single dots, add a rougher chipped
silhouette; the slabs read as concentric rings (tilt the bands); jade disc, opals and pearl
need a stronger glint; the two shards (obsidian, lava glass) and glimmerstone are the least
shaped; quartz and selenite are tall rectangles with a cap, bevel their tips.

Package I8b, the minerals icons, shape pass (2026-12-07): 27 of the 69 icons edited by one-off
scripts on px helpers, judged at 8x and at 1x on the slot colour; the rest kept. Gems: cinder
ruby stays the round brilliant with compass creases, peridot is a horizontal marquise with a
diamond table, low a a square princess cut with X facets, ember topaz a step cut with a ring of
bevels, so the four no longer read alike. Crystals: the five clusters (citrine, amethyst, rime,
loam, cinder) are three or four points of different heights and lean out of a rough chipped rock
base; quartz and selenite are bevelled points with a lit face and a faceted tip (selenite leans,
points down). Ores: chipped silhouettes, cracks, three fleck clusters of 2 to 3 pixels in the
metal's ramp with a light pixel. Slabs: wavy parallel bands across an irregular slab, a different
tilt and wave for each. Jade disc, both opals and the pearl have a white glint (opals also pairs
of colour play); obsidian and lava glass are faceted conchoidal shards with a top left edge
highlight; glimmerstone is a rough teal stone with scattered sparks and two four point stars.
`minerals-seed.py` is frozen (exits with a message, even with `--force`). Repacked with
`minerals_icons`. Review: `art-source/build/review/i8b-minerals-8x.png` (I8 left, pass right)
and `i8b-minerals-1x.png`. Open: the marquise peridot and the loam cluster are still close to
their neighbours in tone, selenite is thin at 1x, opal colour play is small; blades, octahedra,
cabochons and tumbled stones were kept as drawn.

Package I9, the forage goods icons, structure pass (2026-12-07): all 7 icons of `items-forage`
redrawn in the version 10 palette, top left light, a dark outline per part, 16 by 16, no ground
shadow, written by `art-source/icons-forage-goods/forage-goods-seed.py` (one `icon-<key>.png` per
key beside it; it refuses to overwrite without `--force`; the shape pass I9b edits the PNGs and
then freezes it). `scripts/art/export_glimpse.py` (`forage_goods_icons`) packs them into
`art/items/items-forage.png` with the same keys and order, on `home`, so no scene code changed.
Forms: milk a tall glass bottle with a cream body and a `linen` cloth cap; goat milk a wide
`wool` stoneware jug with a handle, cork, `sage` band and a cream goat tag, so the two milks
differ by silhouette; maple syrup a squat `amber` bottle with a cork and a cream label with a red
leaf; elderfruit a drooping cluster of dark `root` purple berries on thin `cloth` red stems; pale
lichen a flat frilly `sage` patch over a bark twig; pondweed a green strand with five oval leaves
and a `water` drip; truffle a dark knobbly `bark` lump with a pale marbled cut face. Review:
`art-source/icons-forage-goods/forage-goods-review.py` writes
`art-source/build/review/i9-forage-goods-8x.png` (old beside new) and `i9-forage-goods-1x.png`
(1x and 3x on the slot colour). For I9b to fix: the elderfruit berries touch and merge into a
purple mass (open gaps, a clearer drooping outline, stems visible between berries); the milk
body is a flat beige and the glass is faint on the slot (a brighter milk, a clearer highlight
stripe); the goat milk handle and band are heavy and the tag is busy at 1x; the lichen is
teal grey rather than pale green and its lobes are even (a ragged frill, a clearer twig); the
pondweed leaves are crowded, the strand is hidden and the drip is a pale smudge; the truffle's
cut face is a flat disc (a rough face edge, finer marbling) and its warts are dots; syrup and
milk share a bottle outline (give syrup a rounder belly).

Package I9b, the forage goods icons, shape pass (2026-12-07): 6 of the 7 icons edited by hand
(a one-off px script in scratch space), judged at 8x and at 1x on the slot colour; maple syrup
kept. Elderfruit is five round outlined berries with a light glint each and open gaps, hung on a
red stem fan from one stalk. Milk has a dark outline, a light glass rim and highlight stripe on
the left and a whiter cream body with a shade side. Goat milk is a wide stoneware jug with a
closed loop handle and a plain `sage` band; the tag is gone, so it differs from the milk bottle
by silhouette. Pale lichen is a pale grey green and greige frilly patch with scalloped lobes over
a bark twig (`sage` pale tone with `wool` shade, so no longer teal). Pondweed is a stem with
three clear pointed leaves and a crisp `water` drop with a glint. Truffle is a darker knobbly
lump with a shaded rind round a marbled cream cut face. `forage-goods-seed.py` is frozen (exits
with a message, even with `--force`); the PNGs are the source. `items-forage` repacked with
`forage_goods_icons` only. Review: `forage-goods-review.py --seed-rev HEAD` (HEAD being the I9
commit) writes `art-source/build/review/i9b-forage-goods-8x.png` (I9 left, pass right) and
`i9b-forage-goods-1x.png`. Open: the pondweed leaves are still flat bars at 8x, the truffle face
marbling is fine grained and may read as noise, the lichen is close to the milk glass in tone,
and syrup still shares the milk bottle outline.

Package I10, the fish sheet goods and shellfish icons, structure pass (2026-12-07): 18 icons of
`items-fish` redrawn in the version 10 palette, top left light, a dark outline per part, 16 by 16,
no ground shadow, written by `art-source/icons-fish-goods/fish-goods-seed.py` (one `icon-<key>.png`
per key beside it; it refuses to overwrite without `--force`; the shape pass I10b edits the PNGs
and then freezes it). `scripts/art/export_glimpse.py` (`fish_goods_icons`) packs them in place into
`art/items/items-fish.png` by key, on `home`, so no scene code changed. Forms (from the item
data): brook, tide and glow jelly are sea creatures with a bell and tendrils (brook a tall `water`
bell with three short tendrils, tide a wide flat `cloth` bell with a scalloped rim and long arms,
glow a dark `root` bell with `gold` spots and two glowing tails); gloop jelly a squat `meadow`
slime mound with a drip and gilded jelly a tall `gold` teardrop with sparkles (slime drops).
Frostfin is an icy `azure` fish with a pale crest, lamp minnow a small `root` fish with a glowing
lure stalk, midnight gar a long dark fish with a beak (all three use the I3b fish helper, head
left). Pearl is a round `cream` bead, shell a ribbed scallop fan. Shellfish by silhouette: crab
wide with two raised claws, crayfish upright with claws and a tail fan, pearl lobster long with
two pincers left and an `azure` fan tail, spiny shrimp a curled C with back spines, ladle snail a
spiral shell on a foot with eye stalks, reef periwinkle a tall `amber` cone, marsh clam a round
`sage` fan, river mussel a long blue wedge. Review: `fish-goods-review.py` writes
`art-source/build/review/i10-fish-goods-8x.png` (old beside new) and `i10-fish-goods-1x.png` (1x
and 3x on the slot colour). For I10b to fix: the pearl lobster is the weakest (pincers and body
read as a tube at 1x, tail colour jumps); the midnight gar is a thin bar whose beak barely shows;
the crayfish is purple and close to the lobster in tone (give it a muddier red-brown); the spiny
shrimp is busy (spines, legs and tail merge); the shell fan is murky grey and its ribs faint; the
brook jelly is a dark teal, not a pale freshwater jelly; the gloop jelly and gilded jelly differ
mainly by colour above the blob, check the drip.

Package I10b, the fish sheet goods and shellfish icons, shape pass (2026-12-07): nine of the 18
icons redrawn by hand on the px helpers (a one-off script, not committed), judged at 8x and at 1x
on the slot colour. Crayfish is now a small `bark` brown red crayfish seen from above: two pincers
forward with a notch each, eyes, short legs, a banded tail and a small fan. Pearl lobster is a big
`cloth` red lobster lying head left: two heavy notched claws reaching up and down, antennae swept
back into the corners, a banded body, a fanned tail and a `linen` and `azure` pearl sheen on the
carapace; it is clearly larger and redder than the crayfish. Marsh clam is a closed `bark` mud
brown clam with a rounded hinge on top, a light umbo and three concentric growth ridges. River
mussel is a long blue black wedge (`azure` 1 on a `silver` 0 outline), pointed at the lower left,
with a `silver` lip line along the lower edge and a short lit streak on top. Spiny shrimp is a
`skin` curled C, head top right with an eye and antennae, banded back, small legs, a tail fan
tucked under, and two short spines on the back. The shell is an `amber` scallop: a dome with five
clean radial grooves, light top left, and a hinge with ears. Brook jelly is two `water` steps
paler. Gilded jelly is a narrow tall teardrop with a pointed top (the gloop jelly stays the wide
squat mound), so the two differ by shape. Midnight gar is drawn by hand: a long two row beak, a
pale eye, the dorsal fin set back over the tail with an anal fin under it, a fan tail. Frostfin,
lamp minnow, tide and glow jelly, gloop jelly, pearl, crab, ladle snail and reef periwinkle are
kept. `fish-goods-seed.py` is frozen (exits with a message, even with `--force`); the PNGs are the
source. `items-fish` repacked with `fish_goods_icons` only. Review: `fish-goods-review.py
--seed-rev 6c29b088` (the I10 commit) writes `art-source/build/review/i10b-fish-goods-8x.png` (I10
left, pass right) and `i10b-fish-goods-1x.png`. Open: the shrimp spines are small and the body is
close to a sausage at 1x; the scallop grooves step slightly at 8x; the crayfish legs are single
outline pixels; gloop jelly kept its drip unchanged.

Package I11, the roe and aged roe icons, structure pass (2026-12-07): the 124 old blobs of
`items-fish` (`icon-roe-<fish>`, `icon-aged-roe-<fish>`, 62 fish each) replaced by two shared
forms tinted per fish. Roe is a stepped mound of nine glossy 3 by 3 eggs (glint top left, a dark
gap in the bottom right corner of each egg, a dark outline round the mound). Aged roe is a glass
jar with a `linen` cloth cover tied with a `thatch` cord, the same eggs seen through the glass in
the lower third, so it differs by silhouette. Tint rule: in the untinted bases only the `silver`
steps 0 to 5 are egg colour (outline, gap, shades, light, glint); each fish maps to one ramp (the
`TINT` table in the seed: its own icon's main ramp, dull grey and brown pushed toward `amber`,
`siding`, `wall`, `thatch`, `dirt`) and the six steps are spread over that ramp's steps. Glass,
cover, cord and jar outline stay as drawn. Pin urchin and sea fan have no icon, so `root` and
`cloth` were picked by hand. Files: `art-source/icons-roe/roe-seed.py` (draws the bases and all
124 `icon-<key>.png`; refuses to overwrite without `--force`; `--tint-only --force` re-tints from
the edited `base-roe.png` and `base-aged-roe.png`), `roe-review.py`. `scripts/art/export_glimpse.py`
(`roe_icons`) packs them in place into `art/items/items-fish.png` by key. Review:
`art-source/build/review/i11-roe-8x.png` (12 fish, old beside new, and the two bases) and
`i11-roe-1x.png` (all 124 at 1x and 3x on the slot colour). For I11b to fix: the eggs read as
blocks, not round (the 3 by 3 egg has no round corners at this size, try gap pixels or varied egg
sizes); the mound is a flat pyramid and wide at the base; the jar glass is a flat grey blue slab
(add a streak, thinner rim) and the eggs fill only the lower third; the gap step is near black on
brown ramps (`bark`, `hair`, `thatch`, `wall`), so those fish read as dark mounds; ramps with
five steps lose one shade (`[0,1,2,2,3,4]`); several fish share a ramp (azure, cloth, root,
silver, crop, thatch), so tell them apart by egg size or count if the shape pass wants it. Then
freeze the seed.

Package I11b, the roe and aged roe base forms, shape pass (2026-12-07): both bases redrawn by hand
(a one-off script on the px helpers, not committed), judged at 8x and at 1x on the slot colour.
Roe is a soft dome heap, two lumps on top, a flat base, filling the cell: round eggs of five pixels
(a plus shape) in staggered rows four apart, offset by two, each lit in the centre with mid top
and left and a shade right and below, gap pixels between, a few eggs with a glint. Aged roe is a
round jar: a lit glass rim, a short neck, curved shoulders, a pot belly, a `sage` outline, a
`glass` 3 vertical sheen stripe on the left, eggs filling the jar from the shoulders down (six of
nine rows, a lumpy top), a `cream` cloth cover tied with a `post` cord with a loose end; no
`linen` (its dark steps read purple). Gap rule: `STEPMAP` in the seed now maps the gap to the step
one below the shade (step 1 on five step ramps, 2 on six and seven, 3 on eight), so no brown ramp
makes near black gaps; five and six step ramps merge the glint into the light, not a shade. The 124 icons were
re-tinted from the bases, `roe-seed.py` is frozen (exits with a message, even with `--force`;
the bases and icons are the source), and `items-fish` repacked with `roe_icons` only.
`roe-review.py` gained `--seed-rev` and `--prefix`: `--seed-rev b524c8ac --prefix i11b` writes
`art-source/build/review/i11b-roe-8x.png` (I11 left, pass right, both base sets) and
`i11b-roe-1x.png`. Open: `soil` (four steps, dark) still makes a dark heap with a gap near
L 38; fish sharing a ramp are still identical (no egg size or count variants); the egg lattice is
regular on purpose, a hand pass could vary egg sizes; re-tinting needs the freeze line lifted.

Package RT1, the main tools redrawn under the icon drawing rules (2026-12-07): 23 icons of
`art-source/icons-tools/` redrawn by hand, one role map per family (outline, shadow, mid, light,
shine, handle sides, gem) written per tier through the I1 ramps, so the tiers share one shape;
`items-tools.png` repacked, keys and order unchanged. Every handle is two lit and shadow pixels in
`timber` with a `timber` outline, running to the bottom left. The axe has a steep handle and a
bulky head: a lit top face, a short poll and a flared bit with a bright `cream` edge and a beard.
The hoe is a socket with a lit top and a wide plate hanging to the right, flaring to a bright
cutting edge at the bottom. The pickaxe is a 45 degree handle under a thick arched head with a lit
ridge and two points. The watering can is a bulky body seen a little from above (a rim with the
dark opening, a lit top band, four vertical bands), a top hoop and a spout with a rose to the upper
right. The scythe is a crescent blade sweeping left from the handle top, curling down to a point,
a bright inner edge near the root. The tappers are a `timber` bucket seen from above (a lit rim
with `amber` sap inside, two `silver` hoops) under a thick `silver` spout; the heavy tapper is
wider with a three pixel spout. The top tier keeps its red gem stud on the head or socket. Review:
`tools-review.py --seed-rev b790c024~1 --prefix rt1` writes
`art-source/build/review/rt1-tools-8x.png` (I1b left, RT1 right) and `rt1-tools-1x.png`. Still
weak: the axe and hoe share a top bar, so at 1x they part mainly by the hoe's tall plate; the
`timber` handles are grey brown on the `home` palette and duller than the reference wood; the
heads have fewer shine pixels and a narrower value range than the reference icons; the can's hoop
reads as a dark slot; the fishing gear and weapons beside them are still the old flat style (RT2).

Package RT1b, a fix pass on the RT1 main tools (2026-12-07): the axe is now a wedge head across
the handle top, a short blunt poll on the left and a tall bearded blade on the right with a bright
`cream` cutting edge, so at 1x it reads as a fan beside the hoe's flat plate hanging down at a
right angle (a plain upside down U). Every handle moved from `timber` to the warm `hair` ramp
(outline step 0, shadow 2, lit 3, shine 4): a dark warm outline and two lit and shadow pixels
that hold on the slot colour and stay darker than the copper heads. The tappers have a chunky
`silver` spout entering from the top right and turning down over the bucket with a sap drip; the
bucket shows a lit back rim, the dark inner wall and the `amber` sap surface from above, then a
front rim and warm staves with light bands and a wooden hoop; the heavy tapper is wider with a
thicker spout and a `silver` band. The top tier's gem is a 2 by 2 red stud with a shine pixel,
and the can's hoop is an arch with an open hole. Review: `tools-review.py --seed-rev c2bfed65
--prefix rt1b` writes `art-source/build/review/rt1b-tools-8x.png` (RT1 left, RT1b right) and
`rt1b-tools-1x.png`. Still weak: the copper heads and the warm handles are close in hue; the axe
blade edge is near straight at 8x; the hoe and the axe share the same handle angle.

Package RT2a, the fishing gear redrawn under the icon drawing rules (2026-12-07): 14 icons of
`art-source/icons-tools/` redrawn with px helpers (hand role maps plus shaded ellipse shapes lit
from the top left, a scratch script, not committed); `items-tools.png` repacked, keys and order
unchanged. The rods are one shape: a thick diagonal shaft (two lit and shadow pixels in their own
outline) from the bottom left to the tip at the top right, a grip four pixels wide at the butt,
and a pale line hanging from the tip to a float on the right. Reed pole: a straw `thatch` cane
with dark nodes, a twine wrapped grip and a plain `amber` cork bob. Hazel rod: warm `hair` wood
(as RT1b), a banded cork grip, a dark ferrule and a red and white float. Heron rod: the same with
a `silver` reel on the upper left of the grip, a `silver` ferrule and a ring guide on the shaft.
Hearthwell rod: dark wood, a `sage` reel with a red gem stud at its hub, a `sage` ferrule and
ring. Plain bait: a brown crock seen from above (rim, dark earth inside, a glaze band) with two
red worms arching out. Fine bait: a deep `silver` tin from above with its lid lying open behind
it, three pale pink grubs on dark bait. Salted bait: a cream paper twist tied with a red string
beside a spill of brown bait with white salt. Wide float: a fat lens, red over white, with
`amber` stems. Sounding float: a tall red and white float over a round lead weight. Glint lure:
a bright teardrop spoon with a cream glint streak, a red dot, a ring and a hook. Moth lure: a
moth with four wool grey wings, `amber` eye spots and a brown body over a hook. Storm lure: a
fish shaped plug, navy back and gold belly, a lightning bolt on the flank, an eye, a lip and a
forked tail. Magpie hook: a big two pixel `silver` J with an eye, a barb and a star glint, a
short line tied on. Tangled line: two linked `leaf` green loops of two pixel cord, one passing
over the other, a red bob on the top right and a hook at the bottom left. Review:
`tools-review.py --seed-rev c7a7e355 --prefix rt2a` writes
`art-source/build/review/rt2a-tools-8x.png` (before left, after right) and `rt2a-tools-1x.png`.
Still weak: the reed pole and hazel rod part at 1x mainly by colour; the hearthwell gem is small;
the fine bait tin reads as stacked bands at 1x; the moth wings are dull grey; the sounding float
is narrower than the rest; the hook on the tangled line is crowded by the loops.

Package RT2b, the weapons redrawn under the icon drawing rules (2026-12-07): 14 icons of
`art-source/icons-tools/` redrawn from one hand role map per family (outline, shadow, mid, light,
shine, warm `hair` wood, gem) written per tier through the I1 ramps (copper `amber`, iron
`silver`, gold `gold`, Hearthsilver `sage` with the 2 by 2 red stud), a scratch script, not
committed; `items-tools.png` repacked, keys and order unchanged. Slings: an upright Y fork with
two pixel arms (lit left, shadow right) spreading to the top corners, dark leather bands running
in to a leather pouch with a pale pebble, and a warm wooden handle with dark wrap bands; the fork
carries the tier, the pocket sling's fork is the same shape in `hair` wood, and the Hearthsilver
stud sits in the fork's crotch. Rolling pins: a fat metal cylinder on the diagonal, about five
pixels thick, banded along its length (shine stripe, light, mid, shadow), a bright rim and a groove
at each capped end and two warm wooden handles running to the corners; the stud sits mid body.
Switches: a two pixel `hair` wood rod from the bottom left to a tapered tier metal tip at the top
right, a short tier guard across it, a leather wrapped grip three pixels wide and a round tier
pommel at the butt (the Hearthsilver stud is the pommel); the hazel switch is all wood with no
guard, a wooden knob and a green leaf sprig off the shaft. Review: `tools-review.py --seed-rev
78f1e1d5 --prefix rt2b` writes `art-source/build/review/rt2b-tools-8x.png` (before left, after
right) and `rt2b-tools-1x.png`. Still weak: the copper switch's tip and guard are close in hue to
its wood shaft, so at 1x the tier reads mostly by the pommel; the switches with a guard lean
towards little swords; the rolling pin's capped ends are a staircase at 8x; the pocket and copper
slings part mainly by hue.

Package RT3, the hoe and axe redrawn with big face-on heads (2026-12-07): after the owner's look
("make the shapes more obvious"), 11 icons of `art-source/icons-tools/` redrawn from the RT1b role
maps (a scratch script, not committed); `items-tools.png` repacked, keys and order unchanged. The
hoe is a wide rectangular plate seen from its broad side, set across the end of a short 45 degree
handle and covering about 12 by 12 pixels: a bright `cream` and shine band along the far cutting
edge, a lit top left end and a shadowed bottom right end. The axe has a steeper handle (two rows a
step) under a head across its top: a short poll on the left, a narrow neck at the eye and a broad
blade flaring up and down to a curved cutting edge on the right, with a `cream` edge band and a
shine band; the head covers about 14 by 12 pixels. So at 1x the hoe is a block on a diagonal, the
axe a fan on a steep handle and the pickaxe an arch. Tiers keep one shape per tool through the I1
ramps, the top tier's 2 by 2 red stud sits on the hoe's plate above the handle and in the axe's
neck, and the handles keep the RT1b warm `hair` wood. Checked against the same idea: the scythe's
blade is one pixel thicker along its sweep, so the crescent holds at 1x beside the pickaxe's arch;
the watering cans and the two tappers are already one big plain shape (a can body with spout and
hoop, a bucket under a spout) and stay as RT1b left them. Review: `tools-review.py --seed-rev
d3ffa635 --prefix rt3` writes `art-source/build/review/rt3-tools-8x.png` (before left, after
right) and `rt3-tools-1x.png`. Still weak: the hoe plate's 45 degree corners and its handle in the
middle of the back edge lean towards a mallet; in the tiers below the top one the stud's place
shows as a single lighter or darker pixel; the axe handle's two row steps are a staircase at 8x.

Package RT4, the main tool shapes fixed after the owner's look at RT3 (2026-12-07): 18 icons of
`art-source/icons-tools/` redrawn from hand-placed role maps (a scratch script, not committed);
`items-tools.png` repacked, keys and order unchanged; the pickaxe untouched. The axe head now sits
across the handle end at right angles, along the other diagonal: a short poll at the top left, a
dark eye where the handle ends, and a blade flaring to the bottom right with a `cream` and shine
band along its curved cutting edge, which faces down; the head covers about 13 by 12 pixels. The
hoe is a broad plate set the same way, about 12 by 11 pixels: the handle enters its lower left side
and ends in a dark socket near its top corner, and the plate hangs down to the right with the
bright edge band along its bottom. The scythe's snath rises steeply from the bottom left with a
small hand grip, and the blade sweeps out to the right from its top and curves down, its bright
sharp edge on the inside facing the handle. The watering can is a tall straight sided body with a
lit top face, a handle on the back with a gap, and a long spout rising to a round rose at the top
right; no hoop. The tapper is a short upright trunk in the `bark` ramp (light ridges, dark
furrows) with a cut top in `hair` wood, a steel spout driven into it, an amber drip and a wooden
bucket of sap hanging below; the heavy tapper has a wider bucket with a steel band. Tiers keep one
shape per tool through the I1 ramps; the top tier's 2 by 2 red stud is laid over the map only in
that tier (on the axe's poll, the hoe's plate beside the socket and the can's body), so the lower
tiers show no stray pixel there. Review: `tools-review.py --seed-rev af51fc61 --prefix rt4` writes
`art-source/build/review/rt4-tools-8x.png` (before left, after right) and `rt4-tools-1x.png`, and
`rt4-main-tools-3x.png` (git ignored) shows the main tools and the pickaxe tiers at 3x and 1x on the
slot colour. Still weak: the hoe plate at 45 degrees is close to a cleaver at 1x and tells from the
axe mainly by its straight edge and missing poll; the scythe's snath is a two row staircase at 8x
and its grip is small; the tapper spout is small beside the trunk. RT4b (owner) lengthened the scythe blade down the right side of the
cell; RT4c (owner: it looked like dripping) laid it out sideways as a long shallow crescent, about
11 pixels from a four pixel heel at the snath top to a one pixel tip that curves down only over the
last three columns, with the lit band along the back and the bright edge on the inner side.

Package RT5 (colour only): Hearthsilver moved from `sage` to `azure`, step for step, red gem stud
kept. Files: the t4 axe, hoe, pickaxe and can, the Hearthsilver sling, rolling pin and switch, the
Hearthwell rod (reel and ferrule), and the Hearthsilver ore (its rock stays) and bar. Packs
`items-tools` and `items-minerals` re-exported. No other tool icon used `sage`.
The mine node `rock-hearthsilver` in `art/nature/nature-rocks.png` (an old placeholder with pale
flecks) has its flecks in `azure` too, so every Hearthsilver picture is blue; scene code holds no
tier colours of its own.

Package IR1 (2026-12-07): the first non-tool sheets redrawn under the icon drawing rules, all
24 icons of `items-materials` and all 7 of `items-forage`. Each icon is a hand-placed role map
written through the palette ramps (`art-source/icons-materials/redraw/` and
`art-source/icons-forage-goods/redraw/`, shared helper `iconmap.py`); both sheets re-exported.
Review: `art-source/build/review/ir1-materials-forage-3x.png` (before and after at 3x, new rows
at 1x). Judgement calls:

- **Bag families told apart by shape.** Fertilizer is a tied sack with two ears and a green
  sprout mark; retaining soil an open bag with a rolled rim, soil on top and a blue drop mark;
  speed fertilizer a tall paper bag with a folded top and two cream up chevrons. Tiers share
  the shape: basic in `dirt` burlap, quality in `amber`; speed in `sage`.
- **Long items on the diagonal:** wood (`bark`, pale `siding` end grain with a ring and pith),
  hardwood (thicker, `paint` plum bark, `amber` end grain), driftwood (bleached `timber`, a
  forked branch), feather (white vane, tan shaft and quill).
- **Soft goods with volume:** fiber a sheaf tied at the waist, hay a bale with two twine bands,
  wool a three-lobed fleece heap in `limewash`, moonwool a wound yarn ball in `glass` (told from
  wool by silhouette and the wrap lines), moss a cushion on a strip of soil.
- **Syrup, tar, resin by silhouette:** maple syrup a tall corked bottle with a red leaf label,
  pine tar a squat clay pot with a tar drip over the rim, oak resin a faceted orange-gold lump
  with a dark trapped speck (sap stays a drop).
- **Milk and goat milk:** milk a glass bottle with a blue cap, goat milk a glazed `sage` jug
  with a handle; both show white milk.
- Retaining soils left the terracotta pot of I5 for a bag (the rule); the pot shape went to
  pine tar. Elderfruit is a hanging bunch of small dark berries under a red stalk; lichen pale
  `meadow` cups on a grey stone, so it is not mistaken for the darker moss.

IR1b (2026-12-07): fix pass on five weak icons (`art-source/build/review/ir1b-fixes-3x.png`): wax is now an amber block with a honeycomb top and a wick (no longer cheese), maple syrup has a clear five-point maple leaf label, bug meat is a segmented green grub with a plum head, eyes and legs, pondweed three bundled ribbon fronds with a drip, and the bag marks (sprout, drop, two chevrons) are about 5 by 6 px with strong contrast.

Package IR2 (2026-12-07): all 27 crop harvest icons of `items-crops` redrawn under the icon
drawing rules, as hand-placed role maps through the palette ramps
(`art-source/crops/redraw/`, reusing `iconmap.py`); only `items-crops` repacked, the stage
sheets are unchanged. Review: `art-source/build/review/ir2-crops-3x.png`. Judgement calls:

- **Long produce on the diagonal,** working end top right: corn (husk peeled back at the bottom
  left, kernel rows), green bean (two pods, the back one showing its shadow side), eggplant
  (teardrop, cap top right), hot pepper (slim curved pod), parsnip (pale cone, leaves top
  right), radish (round bulb with a white tail), sweet potato (`hair` spindle with eyes),
  wheat (three ears with a band round the stalks).
- **Red rounds by silhouette:** tomato a wide flat round under a green star calyx; radish a
  diagonal bulb with tail and leaves; beet an upright dark wine bulb (`cloth` with a `root`
  outline) with a taproot and two leaves on red stalks; cranberry a heap of four small glossy
  berries with a twig; ember berry three `amber` berries with `gold` hearts hanging from a dark
  `root` bough, with sparks.
- **Green heads by silhouette:** kale a fan of crinkled `leaf` leaves with ruffled edges and pale
  ribs on stalks; red cabbage a `root` ball with leaf edge lines and outer leaves flaring at the
  base; cauliflower a cream curd dome in a cup of leaves; artichoke a pointed scaly bud with
  `root` bract tips on a short stem. Melon (round, pale stripes, stalk and leaf) is told from
  pumpkin (squat, ribbed, `amber`) by shape and stripes.
- **Flowers, one bloom on a short stem, own petal shape:** tulip a closed cup of three pointed
  petals, cornflower fringed toothed blue rays round dark florets, poppy four broad scarlet
  petals open round a black heart, zinnia a rosette of tiered rounded petals with a gold heart,
  sunflower pointed rays round a big seeded disc, dahlia a scalloped purple pompom; hops one
  pale `meadow` cone of overlapping bracts on a bine with a leaf.
- Potato moved to `dirt` and parsnip to `thatch` with a `cream` shine so the two pale roots
  differ in hue as well as shape.

IR2b (2026-12-07): fix pass on four weak crop icons: wheat a tied sheaf with fanned ears, zinnia a pink
layered rosette with a gold heart, artichoke regular V rows of scales, hops one cone of clean V rows
with a leaf; review `art-source/build/review/ir2b-fixes-3x.png`.
IR2c (2026-12-07): last fix on three crop icons (Opus). Wheat a tied straw sheaf on the diagonal
(`thatch` stalks, an `amber` band in the middle third) with three plump overlapping ears at the top
right, lit left, shadow right, bumpy edges and two fine awns; zinnia pink: there is no pink ramp,
so the petals use the top steps of `root` (3 to 5) with a `cloth` 1 outline and a `linen` 3 shine,
lighter and warmer than the dahlia's purple, two rings of petals and a small gold centre; hops a
pointed cone about 9 by 13 hanging from a stem with a leaf, four rows of scales with dark V edges.
Review `art-source/build/review/ir2c-fixes-3x.png`.

Package IR3 (2026-12-08): all 39 forage pickups of `nature-forage` redrawn under the icon
drawing rules, as hand-placed role maps through the palette ramps
(`art-source/icons-forage/redraw/`, reusing `iconmap.py`); only `nature-forage` repacked. The
pictures are also the pickups on the ground, so the review lays them on a grass tile and a
sand stand-in at 1x and 2x: `art-source/build/review/ir3-forage-3x.png`. Judgement calls:

- **Ground read first:** every icon keeps a dark outline in its own hue, so the greens (holly,
  fiddlehead, winter cress, seaweed, wild garlic leaves) still read on grass and the pale
  shells and pine nuts on sand.
- **Mushrooms by silhouette:** field a wide white dome over brown gills, cave three small
  `silver` caps on long pale stems from one clump, chanterelle an `amber` funnel with a hollow
  top, morel a tall tan honeycomb cone on a white stem (no pine cone is left in the set),
  snowcap a blue bell under a heap of snow.
- **Shells:** cockle a peach fan with ribs meeting at the hinge; pearly shell a smooth teardrop
  in `limewash` with blue nacre sheen (an inside view read as a plate); spiral a round `amber`
  coil with a cream lip; whelk a stepped spindle on the diagonal with a pink mouth; periwinkle
  a small dark `shoal` snail; razor clam a long bent `post` olive shell with cross bands and a
  pale seam (orange read as a carrot); pin urchin a purple knobbed ball with short spines; sea
  fan a wide crimson fan with pale branches over a dark net on a stalk (orange clashed with the
  chanterelle, an open lattice read as a tree).
- **Berries:** bramble one big knobbly `paint` berry and a leaf; salmonberry two orange
  thimbles hanging from a twig; spice berry two hanging strings of small crimson berries (a
  cone read as a strawberry, a bunch as red grapes); rose hip a tall `fruit` urn under dry
  sepals; crab apple two small apples, one red, one yellow, on long stalks; wild plum a tilted
  `root` oval with a pale bloom; grape a tapering blue bunch.
- **Roots, alliums, flowers, nuts:** horseradish a gnarled brown root with its white cut end
  (no leaves, unlike the parsnip crop); frost root a thick icy blue root with a forked tail;
  snow tuber a two-lobed lilac-white lump with sprouts; wild ginger a flat tan rhizome with pink
  buds (`root` 3 to 5). Leek a thick white shaft on the diagonal; spring onion two small bulbs
  with three thick leaves (no thin spikes); wild garlic a ball of white stars over two broad
  leaves. Crocus an open purple goblet showing orange stamens, daffodil six pale petals round
  an orange trumpet, dandelion a fringed yellow ball with a toothed leaf (no dark heart, unlike
  the sunflower), snowdrop a white bell on an arched stem, sweet pea two pink winged blooms and
  a tendril. Chestnut two glossy dark nuts with pale bases, hazelnut a tan nut in a green
  frilly husk, pine nut a heap of ivory teardrop kernels. Fiddlehead two coils on thick stalks,
  winter cress round glossy leaves under a yellow bud cluster, holly two spiny leaves and three
  berries, seaweed two ruffled ribbons (olive and teal) with a gold float.
- Still the weakest after IR3c: none known; the razor clam and seaweed reshaped in IR3c read at 1x.

IR3b (2026-12-08): fix pass on nine weak forage icons (Opus). Daffodil an orange trumpet with a
frilled mouth nodding left before six pale petals; pearly shell an open oyster half on the
diagonal with lilac and blue nacre and one bright pearl; razor clam two olive valves with a dark
seam, a gloss line, pale growth lines and a cream foot; spice berry a round clump of six
red-orange berries on a forked twig; bramble a purple-black blackberry of shining drupelets
under a green calyx, a small red one beside; salmonberry one orange cone of drupelets under a
leaf; seaweed a wavy olive ribbon with a frilled tip and two air bladders; periwinkle a small
round slate coil with dark bands and a pale lip; pine nut three ivory teardrop kernels with
brown tips, fanned. Review `art-source/build/review/ir3b-fixes-3x.png`.

IR3c (2026-12-08): razor clam and seaweed reshaped (Opus). Razor clam a stout curved shell (about
3:1) of two glossy brown-olive valves gaping in a V on cream-pink flesh, a big round foot out of
the lower end; seaweed a wet bladder wrack clump of three broad forked fronds (olive and amber
brown) from a holdfast, with paired amber air bladders. Review
`art-source/build/review/ir3c-fixes-3x.png`.

Package IR4a (2026-12-08): the first 26 of the 52 fish icons (`arctic-char` to `hermit-trout`)
redrawn under the icon drawing rules from a shared fish kit (`art-source/icons-fish/redraw/`,
`fishkit.py` with specs in `maps_fish.py`, reusing `iconmap.py`); only those 26 cells of
`items-fish` repacked, the other 26 wait for IR4b on the same kit. Review:
`art-source/build/review/ir4a-fish-3x.png`. Rules and judgement calls:

- **Kit:** body presets (torpedo, deep, eel, whiskered, gar, ray, squid), six tail shapes, named
  fins, markings (spots, stripe, scales, chevrons, speckle, plates), eye kinds and whiskers.
  Every fish lies on the diagonal, tail bottom left, head top right, back toward the light; it
  is scaled to fill 15 pixels, whiskers and glints left out of the fit. A back ramp lights the
  back and upper flank with a shine streak behind the head; a belly ramp gives the pale lower
  flank and the shadowed belly edge; outlines in each part's own darkest step.
- **Whiskered fish by silhouette:** catfish a long slate body with a flat head and long sweeping
  whiskers; bullhead a brown mottled tadpole with a huge head, round tail and stubby barbels;
  bogwhisker a slim bent olive loach with a row of dark spots; ferrywhisker a sturgeon, pointed
  snout, rows of pale plates, the tail's upper lobe longer; cod three dorsal fins, a pale
  lateral line and one chin barbel.
- **Carps and trouts:** carp a deep bronze body with a scale lattice and plain fins;
  hearthwell carp (legend) bigger, bright gold, red fins and a veil tail flaring to amber like
  flame, glints. Arctic char a slim teal back over an orange belly with pale spots; ember trout
  a red body with gold and dark spots and a square tail; hermit trout (rare) a hump backed grey
  trout with a hooked jaw, big dark spots and moss on the hump.
- **Rare and legends get one strong feature:** crowned tunny an upright gold crown with a red
  gem; deepglow a glowing eye and green glow spots on a dark teal body; dusk opal a purple to
  coral body with opal glints; glacier ghost a pale icy body with veil fins, a faint spine and
  frost glints; glassy elver a clear bent ribbon showing its spine; grandmother hush a big lilac
  grey matriarch with long pale veil fins and pearl spots; great hearthfin a blue sailfish
  under a flame sail (red rays, amber and gold tips).
- **Others:** brookslip a small olive minnow with one dark side stripe; hearthside dace small,
  gold back and red orange fins; cold quill a slim icy fish under a row of pale quill spines;
  cove lantern a round purple angler with fangs and a glowing lure; echo pike a long green duck
  billed pike, dorsal far back, pale bean spots; fernfin a slim green fish under a tall frond
  dorsal; fernscale (unique) a deep yellow green body with fern chevrons; granite gudgeon a
  stout grey speckled bottom fish; harbour ray seen from above, snout up, a sandy diamond with
  spots, eyes and a whip tail.
- Still the weakest: hermit trout (busy at 1x, the hooked jaw hardly shows), great hearthfin
  (the sail reads as a flame crest more than a sail), fins on the deep fish read small at 1x.

IR4a2 (2026-12-08): after the coordinator's look (slim fish on the diagonal read as sticks),
the kit changed so IR4b inherits it: a depth floor (a body under depth 0.55 of its length grows
to at least 0.46, 0.36 for a gar; eels keep theirs), the widest point a third back from the
head, tails 1.5 times wider (a veil 1.25), a tidy pass that clears one pixel stubs and fills
notches before the outline, whiskers kept inside the icon, and one dorsal plus one lower fin
(no adipose). Per fish: great hearthfin a full blue body under a long flame fan with rays;
hearthwell carp a plain gold carp with red fins; a bigger crowned tunny crown; hermit trout a
clear hump and hooked jaw, fewer spots; ferrywhisker barbels clear of the body; fernfin frond
fins with a dark midrib; bigger fins on carp, cod (two dorsals) and fernscale. Review (before,
IR4a, after): `art-source/build/review/ir4a2-fish-3x.png`.

Package IR4b (2026-12-08): the other 26 fish icons (`herring` to `velvet-koi`) redrawn on the
IR4a2 kit, specs in `maps_fish_b.py`; `items-fish` repacked. Review (before, after, and all 52
at 1x and 2x in one strip): `art-source/build/review/ir4b-fish-3x.png`. Judgement calls:

- **Small silver sea fish by size, back and marks:** mackerel the biggest, green blue back with
  black tiger bars and a moon tail; herring 14 pixels, plain blue back, deep fork; sardine 12,
  teal back with a row of dark spots; skiff sprat 10, a chubby gold backed sprat; silverthread
  (river, rare) a long slim all silver fish with a bright thread and one glint.
- **Lantern squid,** the kit's first squid: a red pointed mantle with fins at the top right, a
  big eye, three two pixel arms and two long arms trailing to the bottom left, their tips lit
  gold as lanterns, gold lights on the mantle.
- **Legends and rares:** valley king a green fish with a big gold crown of three points on its
  back (the tunny's crown sits on its head); moonlit mother a big night blue fish with a pale
  crescent and cool blue glints; old mossback (rare) a heavy brown fish, moss over its back and
  lumps on the ridge; hush a small slate fish with a mauve belly, plainer than grandmother hush.
- **Eels apart:** kelp ribbon a bent green ribbon with a gold frill and gold bands; tallow eel
  a thicker, gently curved candle tan eel; glassy elver stays the clear blue ribbon.
- **Others:** perch with a spiked dorsal and red fins; mushroom loach red with white toadstool
  spots; sunk boot loach a grey loach nosing out of an old boot; reed cat an ochre catfish with
  dark stripes; marshlight pale marsh green with a lamp in its flank; moonmirror a round silver
  disc; pearlback mauve with white pearls on its back; shell ghost pale with shell ridges.
- **Leftovers:** great hearthfin at a flatter angle under a flame fan sail as tall as its body,
  red to amber to gold with rays; cold quill three separate quill spines.
- Still weak: the moonlit mother's crescent barely shows at 1x; valley king's crown shrinks the
  body; moonmirror and hush are plain at 1x.

IR4b2 (2026-12-08): after the coordinator's look, six fish redrawn so each reads at 1x; the kit
gained a `rows` option for hand drawn icons. Tallow eel (hand drawn) an S bent candle tan eel
with a round head, eye, mouth and small pectoral, a fin ribbon meeting at a pointed tail;
moonmirror (hand drawn) a round silver white disc, big eye, short fork tail, a pale moon in a
dark mirror patch on the flank; sunk boot loach (hand drawn) a big brown boot with sole, heel
and laces, leaning back, a grey green loach with eye and whiskers out of its top; still water
gar (hand drawn) a fuller olive gar, a toothy beak of two jaws, dark spots, round tail; sardine
13 pixels, light silver flank and bright belly under its teal back; hush a pale mauve belly band
and a soft dark eye ring. Review: `art-source/build/review/ir4b2-fixes-3x.png`.

Package IR5 (2026-12-08): the 18 fish goods and shellfish of `items-fish` redrawn under the icon
drawing rules (`art-source/icons-fish-goods/redraw/`: a small shape kit in `draw_goods.py`, specs
in `maps_goods.py`, the three fish on `fishkit.py`); only those cells repacked. Review:
`art-source/build/review/ir5-fishgoods-3x.png`. Judgement calls:

- **Jellies:** brook, tide and glow are water finds, gloop and gilded slime drops; all five share
  one moulded jelly (lit top, two flutes, a shine, light through the foot), told apart by hue and
  one mark: brook pale water blue with bubbles, tide coral with a pale wave, glow violet with gold
  glow spots, gloop green with a drip off its foot, gilded gold with a sparkle.
- **Fish goods:** frostfin a deep blue fish under white frost fins; lamp minnow a small night blue
  minnow with a glowing gold belly; midnight gar a night blue gar with star speckles. Pearl a
  lilac white sphere with a warm bounce; shell (the Rock Crab's drop) an empty brown carapace with
  eye notches, side spikes and the H groove, its rim showing below.
- **Shellfish:** crab orange and wide with two raised notched claws and eye stalks; crayfish and
  pearl lobster on the diagonal with two claws side by side ahead of the head, the crayfish
  smaller and brown, the lobster red holding a pearl between its claws; spiny shrimp a pink
  curled C with back spines and a tail fan; river mussel a blue black teardrop on the diagonal
  with growth rings from the pointed end; marsh clam a wide sage clam with concentric ribs round
  an off centre beak; ladle snail a brown spiral shell on a pale foot with eye stalks; reef
  periwinkle a bright coral top shell of four stepped whorls with teal spots and a pale mouth.
- Still weak: the crayfish and lobster claws read at 2x more than at 1x; the shell carapace can
  read as a biscuit; the clam is plain at 1x.

IR5b (2026-12-08): shape fixes after the coordinator's look. The water jellies (brook, tide, glow)
became jellyfish (a glossy bell with a lit top and a light rim, an inner frill and four trailing
tentacles; brook pale teal with bubbles, tide coral red with a pale wave band, glow purple with
gold spots, glowing tips and glints); the slime drops (gloop green, gilded gold with a sparkle)
became glossy slime blobs with a drip and no tentacles. The crab shell is a stony carapace with a
spiked front, eye notches, grooves and leg sockets; the marsh clam a closed sage bivalve with ribs,
a hinge, the lip and mud; the pearl lobster and crayfish face up with two big claws spread wide,
the lobster red and bigger with the pearl in its right claw. Review:
`art-source/build/review/ir5b-fixes-3x.png`.

Package IR6 (2026-12-08): the roe and aged roe bases redrawn under the icon drawing rules
(`art-source/icons-roe/redraw/draw_roe.py`) and all 124 per-fish icons re-tinted from them with
the seed's own `tint` (imported; only the `silver` ramp is egg colour, so the contract holds).
Roe is nine glossy round eggs heaped in a shallow wooden dish, a near white shine dot on each;
aged roe a tall sealed jar (wooden lid, linen label band) with the eggs a step darker seen
through the glass. The marsh clam is now a side view fan: the umbo at the top centre, five ribs
radiating to a scalloped lip, the lower valve's darker lip showing below, in the grey green
`shingle` ramp (sage olive). Review: `art-source/build/review/ir6-roe-3x.png`.

IR6b (2026-12-08): the roe heap filled only about 10 by 6 pixels and read as beads, so it is
now seven bigger eggs (5 by 5 stamps) mounded about 14 by 12 in a shallow dish, each with a lit
rim, a fixed cream shine dot and a dark eye spot (`silver` 0, the embryo, survives 4 step ramps);
the aged roe label is warm cream, not pink. Review: `art-source/build/review/ir6b-roe-3x.png`.

Package IR7 (2026-12-08): the 43 artisan icons of `items-artisan` redrawn under the icon drawing
rules (`art-source/icons-artisan/redraw/`: the build in `draw_artisan.py`, hand-placed maps in
`maps_artisan.py`, the round bodies on the IR5 shape kit); the sheet repacked with
`artisan_icons()` only. Review: `art-source/build/review/ir7-artisan-3x.png`. Judgement calls:

- **Goods (11) and green tea:** each its own silhouette. Beer a glass tankard of amber beer with
  foam over the rim and a handle; wine a tall dark bottle with a red wax seal and a cream label;
  juice a clear tumbler of orange juice with an orange wheel on the rim; jam a short red jar under
  a checked cloth cap; pickles a wide jar of pale brine with three pickles and a screw lid; honey
  a round brown pot with gold honey running down and a dipper; mayonnaise a white lidded crock with
  a yolk band; cloth a folded bolt with scalloped folds and a linen tie; mead a squat stoneware jug,
  amber glaze over cream, with a cork and a gold drip; oil a slim green gold cruet with a glass
  handle; cheese a wheel seen from above with a wedge cut out, the paste and holes on the cut
  faces; green tea a white cup on a saucer with two leaves.
- **Dyes (9):** one squat inkwell bottle of dye with a cork, a drip down its side and a puddle at
  its foot, told apart by hue only.
- **Dried goods (22):** drafted as three pieces on a twine; that form failed (a 1 pixel twine,
  pieces of 5 to 7 pixels, far under the bulk rule, all alike at 1x) and was redone in IR7b.

IR7b (2026-12-08): the dried goods are now a small heap of big dried pieces seen a little from
above, about 14 by 12 pixels in the lower centre, no twine, drawn on the shape kit with the back
pieces a step darker. Ring fruits (apple, apricot, orange, peach, tomato, crab apple,
pomegranate, wild plum) are three wrinkled rings or halves showing their thickness, the rind and
the lit flesh face in two colours, one detail on the front piece: a dark core (apple, crab
apple), a stone (apricot, peach, wild plum), segments (orange) or seeds (tomato, pomegranate).
Melon is three wedges, orange flesh up and green rind below. Berries are a mound of seven
shrivelled berries with a wrinkle and a shine dot each (cherry with stalks, grape as raisins with
deep wrinkles, bramble berry and salmonberry with drupelet seams, spice berry with green calyx
specks); rose hip a mound of red orange ovals with dark calyx tips; hot pepper three thick
wrinkled pods fanned from their green caps. Mushrooms are dried caps in their own shape, the back
right one lying gill side up: dome caps on short stems (cave blue grey, field cream, snowcap dark
with white flecks), chanterelle wavy funnels, morel tall honeycomb caps with light ridges and
dark pits. Review: `art-source/build/review/ir7b-dried-3x.png` (before at the IR7 draft commit).

- Still weak: apricot, peach and orange are close in hue at 1x and told apart mainly by the
  front detail; the ring heap can read as one lobed blob at 1x; the dyes differ by hue only.

IR7c (2026-12-08): three dried groups reshaped after the coordinator's 6x look. The ring fruits
read as one lobed heart, so the front piece is now one big round slice about 11 by 9 pixels with
a rind band all round, a lit flesh face and its detail in the middle (core hole and pips, stone,
white segment lines, a ring of seeds), with two darker slices peeking out behind at the top left
and right; apricot is now a soft orange (`amber`), orange a bright `wall` orange with white
segment lines, peach stays pink gold. Melon is three thick wedges fanned and leaning, curved
green rind below, orange flesh with a seed row. Cave, field and snowcap are a touching heap of
dried caps: two domed caps on short stems and one tipped on the right to show its gills (field
gills brown). Review: `art-source/build/review/ir7c-dried-3x.png` (before at the IR7b commit).

- Still weak: the melon fan still reads partly as a bowl or crown at 1x; the ring stack's back
  slices can read as ears.

IR7d (2026-12-08): the ring fruits stack two darker slices behind the front slice, stepped up and
to the right so only their rims show along the top right (a short leaning stack, not ears); the
melon is two thick wedges on the diagonal, the back one darker, each with a curved green rind on
its lower left and a lit orange cut face with a seed row. Review:
`art-source/build/review/ir7d-dried-3x.png` (before at the IR7c commit).

Package IR8 (2026-12-08): the 30 dish icons of `items-dishes` redrawn under the icon drawing
rules (`art-source/icons-dishes/redraw/`: the build in `draw_dishes.py`, all on the IR5 shape kit
with a few hand touches; `dishes-seed.py` stays frozen); the sheet repacked with `dishes_icons()`
only. Review: `art-source/build/review/ir8-dishes-3x.png` (before at `origin/main`). Every icon
is now 13 to 16 px long and covers 91 to 165 px. Judgement calls:

- **Soups and stews (5):** one deep `azure` bowl seen a little from above (a foot, a lit outer
  wall with a glaze shine, the rim, a broth surface lit flat), its bands set to lean light so the
  bowl is glazed, not a dark pit; each broth has its own colour and one bold detail standing out
  of it. Algae soup two broad weed fronds; fisher stew a pale chowder with a grey fish tail
  standing up; mushroom stew a brown stew with a big cap on a cream stalk; pumpkin soup amber with
  a cream swirl and steam; harvest hotpot a red stew with a big carrot and a pea.
- **Plated dishes (7):** one `cream` plate with a lit rim and a front edge, the food piled high:
  fried egg (a thick white, a tall yolk), hearty omelette (a fat fold with herbs), innkeepers
  roast (a brown dome with a bone end), cheese melt (a slice of toast with round top lobes, the
  cheese running down the front), baked potato (split, the fluffy inside and a butter pat), mayo
  slaw (a cream mound with green and orange shreds), garden salad (leaves with two tomatoes).
- **Baked goods (4):** bread a tall domed loaf with three lit scores; honey cake a square slab
  with a cream top, two layers and a filling on the front face and a honey drip; market pie a deep
  round crust with a side face and a lattice over red fruit; inn custard a squat gold drum on a
  small plate with a caramel top running down.
- **Fruit, eggs, frost berry, tea leaf (10):** whole and lit, sizes varied (cherry and apricot
  smaller, apple, orange and pomegranate biggest). Apple two lobes with a clear cleft, stem and
  leaf; pomegranate a spiky crown and a split on its front with pith and seeds; eggs upright
  (the duck egg bigger, `sage`, speckled); frost berry three `azure` berries on a twig with frost
  sparks; tea leaf a big pointed leaf with a midrib and a small bud leaf.
- **Drinks and forge goods (4):** herb tea a deep cup of green tea on a saucer with a loop handle
  and steam; life elixir a round red flask with a glass neck and cork; oil of garlic a square
  shouldered bottle (front, side and shoulder faces) with a garlic label; miners treat a wrapped
  sweet on the diagonal with a stone band and paper twists.

Still weak: the baked potato reads as a brown round with a pale patch at 1x (the split is not
bold); the fried egg yolk is boxy; the five bowls share a large dark outline at the foot, so at 1x they
tell apart by broth colour and detail more than by shape; the tea leaf is thin for its length (91
px); the algae fronds read as lettuce.

IR8b (2026-12-08): six dishes reshaped after the coordinator's 5x look, the other 24 unchanged.
Innkeepers roast a bigger brown oval joint with crackling lines, a pale bone with a knob to the
top right and a green sprig; baked potato a long jacket potato on the diagonal, matte skin with
eye specks, split along its length with the cream inside showing and a butter square; mushroom
stew two round cream caps with curved rims floating in the brown broth (no square shoulders);
miners treat a sweet lying flat, a round amber middle with a stone band and symmetric paper
twists (a bow tie); fried egg a 5 by 5 round yolk with a shine on a wobbly white; inn custard a
round fluted cream ramekin seen from above, a glossy caramel top inside the lit rim with a spoon
dent. Review: `art-source/build/review/ir8b-dishes-3x.png` (before at the IR8 commit).

IR8c (2026-12-08): inn custard a round cream ramekin seen from above, a wide lit rim (about 14 by
9 px) round a glossy caramel disc with a shine arc and a short fluted side band; mushroom stew a
dark earthy brown broth, no green, with one big tan cap and a smaller one floating mid bowl, each
over a pale rim underside. Review: `art-source/build/review/ir8c-dishes-3x.png` (before at the
IR8b commit).

Package IR9a (2026-12-08): the first half of `items-minerals`, 34 of the 69 icons (ores, bars,
geodes, plain stones, shards and crystals), redrawn under the icon drawing rules
(`art-source/icons-minerals/redraw/`: a mineral kit `mineralkit.py` on the IR5 shape kit, the
build in `draw_minerals.py`, a README; `minerals-seed.py` stays frozen); the sheet repacked with
`minerals_icons()` only. The cut gems, cabochons, tumbled stones, slabs, opals and pearl wait for
IR9b on the same kit. Review: `art-source/build/review/ir9a-minerals-3x.png` (before at
`origin/main`, then all 69 at 1x and 2x). Every icon is now 13 to 16 px long and covers 94 to
154 px. Judgement calls:

- **Ores (4):** one chunky faceted `stone` rock seen a little from above (a lit top facet with
  a shine edge, a mid left front facet, a shadow right front facet, a chipped silhouette) with
  four lit metal nuggets of 4 or 5 pixels in the tier ramp; Hearthsilver in `azure`.
- **Bars (4):** one ingot on the diagonal (about 14 by 11): a lit top face with a shine edge and
  a stamped panel, a mid end face, a shadow front face; copper `amber`, iron `silver`, gold
  `gold`, Hearthsilver `azure`.
- **Geodes (4):** one round rough stone in a darker ramp, cut open toward the lower right: a pale
  rim, a toothed crystal lining lit on its far wall (so it reads hollow), a dark centre (purple,
  icy on `shoal`, glowing gold core on dark `wool` for magma, colour flecks on cream for omni).
- **Plain stones and shards (7):** coal a pointed faceted heap in near black with grey sheen
  flecks; stone a lit boulder with a flat top facet and one crack; clay a pinched two lobe lump
  with a thumb dent and a wet sheen; hazel stone a banded egg in `bark` with a cream band;
  slag obsidian a broad black glass shard on the diagonal with a blue glint edge; lava glass an
  orange faceted glassy chunk, a glowing core, a dark cooled crust below; glimmerstone a `sage`
  faceted stone with a big four point sparkle.
- **Crystals (15):** single points lean about 25 degrees (bottom left to top right; a 45 degree
  pose read as pencils at this size), three faces and a bevelled tip: quartz clear with a glint,
  snow beryl a flat capped prism with snow on the cap, sleet zircon double pointed, brook
  tourmaline green with a dark cap and striations, icicle selenite pointing down. Clusters of
  three to five points of different heights lean out of a small rock (citrine, amethyst with
  five, rime with frosted tips, loam with three and dark inclusions, cinder on a dark rock with
  embers); smoulder kyanite flat `azure` blades with gold ember tips; tundra celestine pale grey
  blue tabular points; the fluorites lit octahedra (aurora green over purple, fern green with a
  dark girdle band); barley calcite a pale gold rhomb with a doubled line and a glint.

Still weak: barley calcite reads as a butter block more than a crystal; the frozen and plain
geodes read a little like eyes (the round hollow in a round rim); lava glass sits close to the
orange tumbled stones at 1x; snow beryl and sleet zircon are small for single points (about 90
to 120 px); the five clusters share one rock and mostly tell apart by hue.

IR9a2 (2026-12-08): three fixes after the coordinator's look; the other icons are unchanged. The geodes
(plain, frozen, omni, and magma to match) are split in half: the whole rough back half at the
top left, a jagged crack, the cut half tilted toward the viewer with a pale rim round a lumpy
hollow that fills most of it, lined with lit crystal teeth pointing inward round a lighter
centre (no dark pupil). Barley calcite is a sheared rhombohedron in pale honey, with a light top,
a dark right face and three thin cleavage lines. It has no sparkle now. Snow beryl is a 15 px
hexagonal prism leaning like the other points: three pale aqua faces, a flat lit hexagonal cap,
and snow on a small rock at its foot. Review: `art-source/build/review/ir9a2-minerals-3x.png`
(before at the IR9a commit). Still weak: calcite still reads a little like a nugget at 1x.

Package IR9b (2026-12-08): the other half of `items-minerals`, 35 of the 69 icons (cut gems,
cabochons, tumbled stones, banded slabs, opals and the winter pearl), redrawn under the icon
drawing rules in `art-source/icons-minerals/redraw/draw_gems.py` (a `gem`, `dome`, `pebble` and
`slab` maker on the mineral kit); `draw_minerals.py` imports it, so one run builds all 69. The
sheet repacked with `minerals_icons()` only. Review:
`art-source/build/review/ir9b-minerals-3x.png` (before at the IR9a2 commit, then all 69 at 1x
and 2x). Every icon is 14 to 16 px long and covers 110 to 192 px. Judgement calls:

- **Cut gems (16):** one maker for all: the girdle outline, seen a little from above, with the
  pavilion as a dark band under the bottom edge, a ring of crown facets shaded by the way they
  face (brilliant cuts in alternating sectors, step cuts mitred into rings along the edges), a
  flat lit table framed by a mid crease on its near side and a lit ridge on its far side, and a
  white four point glint. Each has its own outline: cinder ruby round brilliant, hoar sapphire
  tilted oval, clover peridot marquise, crucible alexandrite a wide emerald cut split teal and
  purple, ember topaz a long baguette, drift kunzite a pear, heartfire diamond a heart,
  northlight spinel a trillion, glacier topaz a long hexagon, deepwater aquamarine an Asscher
  square in `sage`, diamond the side on kite (crown, girdle line, pavilion to a point). The five
  placeholder gems keep their `gems.json` hues: low a a rose red cushion, low b a green emerald
  cut, mid a a blue octagon, mid b a purple princess square, high a an orange hexagon with a
  bigger glint.
- **Cabochons (4):** smooth lit domes over a dark rim band, a curved shine: sunstone amber with
  gold glitter, pale moonstone a flat oval with a floating blue sheen, river garnet a deep wine
  tilted oval; dune jade stays a thick pierced disc (top ring lit, edge below, the far inner wall
  lit in the hole).
- **Tumbled stones (7):** lumpy pebbles from two lit ellipses, one mark each: carnelian a red
  spot, rhodonite (now `root` pink purple) a black vein, serpentine a sheen streak, labradorite
  a blue flash, onyx a white band, chalcedony a waxy arc; amber drop a drop with a speck inside.
- **Slabs (5):** a thick slice, the top face filled with tilted wavy bands (each its own tilt,
  period and wave) over an edge face lighter at the left, a dark crease between: moss agate pale
  with green moss, forge jasper red, rust jasper brown, scorch agate black and fire, kiln
  sardonyx a straight edged red and white slice.
- **Opals and pearl (3):** frost opal a pale dome with blue, green, pink flecks; pyre opal a tall
  salmon red dome with gold and green flecks (moved off amber so it does not match sunstone);
  the winter pearl a 14 px sphere with a cream highlight and a warm `linen` bounce inside the
  bottom right rim.

Still weak: the crown facets read as soft shading more than crisp cuts at 1x (the table frame
and the outline carry the read); orange is crowded (ember topaz, high a, sunstone, carnelian);
ruby and low a are both red and close in size; the slab edge faces are thin at 1x; carnelian's
spot and chalcedony's sheen are faint.

IR9b2 (2026-12-08): four fixes after the coordinator's look; the other icons are unchanged. Ember
topaz is a standing emerald cut (a tall octagon) in golden orange (amber shadows under `gold`
lights), so it no longer reads as a copper bar. High gem A is a yellow `gold` hexagon with pointed
side corners, a six sector crown and crisp star lines from the table corners. Amber drop is a
rounded honey resin lump glowing lighter at the lower right, with a glint and a dark insect
speck. Forge jasper, rust jasper and kiln sardonyx are rounded pebble slices (`lump` outlines)
with wavy bands curving round an off centre point and the edge face showing at the bottom right;
moss and scorch agate keep their slabs. Review: `art-source/build/review/ir9b2-minerals-3x.png`
(before at the IR9b commit). Still weak: the topaz step facets stay soft at 1x; the amber lump
is close to a round fruit.

IR9c (2026-12-08): six fixes after the coordinator's look at 8x and 1x; the other icons are
unchanged. Forge jasper, rust jasper and kiln sardonyx are now stones cut and polished on top
(`rind_stone`): a lumpy, angular rock rind (grey `stone`, grey brown `cream`, grey violet `wool`)
with pits, round a flat face of tight parallel bands (brick reds; browns and ochre; sard red and
brown with thin white layers), a lit lip and a dark crease at the face edge and a white glint.
Amber drop is a resin drip, point at the top: a dark rim and top, a gold glow in the lower inside,
one white streak and a dark insect. Barley calcite is a leaning pale straw rhomb (`thatch`) with
straight edges, three face values, a lit front ridge and a cleavage line on each side face. Bellows
sunstone and high gem A share a new `flat_gem` maker drawn pixel by pixel: flat crown facets with
a value step each, a framed table, the pavilion band, a glint; sunstone is an eight sided oval
with two gold sparks, high A keeps its pointed hexagon. Review:
`art-source/build/review/ir9c-minerals-8x.png` (before at the IR9b2 commit, after, neighbours,
then 1x rows). Still weak: the sardonyx's red and white stripes can still read as bacon; the
calcite top face is close to the sand slot colour; the amber drip can read as a flame.

IR9c2 (2026-12-08): three more fixes; the other icons are unchanged. Kiln sardonyx's bands now ring
an off centre eye (onyx style, `rind_stone` with `eye`) in sard browns and orange with two thin
white layers. Amber drop lies on its side, point to the upper left, all honey `gold` with a dark
rim all round, the glow at the lower right and the insect above it. Barley calcite has a darker
outline and a cool grey brown shaded face. Review: `art-source/build/review/ir9c2-minerals-8x.png`
(before at the IR9c commit). Still weak: the amber drip is a little lumpy at its point.

IR9c3 (2026-12-08): amber drop only, after the drip read as a chick. It is now an irregular resin
nodule, wider than tall on a flat-ish base, all honey `gold`: a dark rim all round, darker at the
upper left, a lighter see-through window in the middle with a bounce inside the bottom rim, a white
streak at the upper left and a 3 px insect with a wing low in the window. Review:
`art-source/build/review/ir9c3-amber-8x.png` (before at the IR9c2 commit). Still weak: at 1x it sits
close to a gold nugget in hue; the insect is small.

Package IR10 (2026-12-08): the 39 icons of `items-seeds` redrawn under the icon drawing rules
(`art-source/icons-seeds/redraw/`: the build in `draw_seeds.py`, review in `review_ir10.py`).
Review: `art-source/build/review/ir10-seeds-3x.png` (before at `origin/main`, after, then a 1x
row). Judgement calls:

- **The packet (27 crops):** a new `art-source/crops/packet-ir10.png` (the frozen C6 `packet.png`
  is left as it was and no longer read), 15 by 16 on the `cream` ramp, outlined in `cream` 0:
  a ridged crimp strip on top (lit ridges over a darker underside and a fold shade), a lit front
  face (x 1 to 11) with a `cream` 4 edge on the left, a shaded side face (x 12 and 13, steps 2
  and 1) and a foot. `seed_packets()` now reads `PACKET_PNG`, paints the band on rows 4 and 5
  across the front face (steps 3 and 2) and one step darker across the side face, and pastes the
  mini at x 3, y 7 (centred on the front face). The mini stays 7 by 7: scaling it would need
  new minis, not a simple paste.
- **Pine cone, tree seed, maple and mahogany seeds:** a leaning cone with a scale lattice (a dark
  lip under each scale, a lit tip); an acorn with a glossy amber nut, a rough cap seen a little
  from above with its rim, and a stalk; a pair of amber winged samaras spread up in a V from two
  joined brown nuts, one vein each; a woody pod split at the top with a pale winged seed rising
  out of the split.
- **Mixed seed:** a `sage` cloth pouch with a ruffled mouth, tied at the neck with amber twine,
  four seeds in four colours spilled at its front.
- **Six fruit saplings:** one form, a light brown whip with four leaves on a `thatch` burlap
  root ball seen a little from above (a dark soil top, a twine tie), and one big fruit hanging at
  the left in that fruit's colour: apple `fruit` red, apricot a smaller `gold`, cherry two small
  `cloth` cherries, orange `amber`, peach pale `linen` with a red blush, pomegranate deep `cloth`
  with a crown at its blossom end.
- **Good tea sapling:** the same root ball under a bushy sprig of five glossy `crop` leaves with
  shine pixels, no bare whip, so it stays apart from the fruit saplings.

Still weak: the minis are still small in the packet window; the six saplings tell apart by the
fruit colour only, and apricot, orange and peach sit close at 1x; the peach blush reads as a
stripe; the maple nuts are a little like a bow.

Package IR10b (2026-12-08): the shape pass on the IR10 seeds sheet. Review:
`art-source/build/review/ir10b-seeds-3x.png` (before at the IR10 commit, after, then a 1x row).
After it the PNGs are the source and `draw_seeds.py` is frozen (`--write` refuses).

- **Packet (27 crops):** a toothed crimp edge over lit ridges (`linen` 4 glints) and a dark fold
  line, a lit left edge, a `cream` 3 strip where the front turns, a darker side face (steps 2 and
  1) and a darker foot. The band moved up to rows 3 and 4; the mini is drawn 9 by 9 at x 2, y 5
  by doubling its inner rows and columns 2 and 4 (nearest, the outline stays one pixel;
  `PACKET_MINI_DOUBLE` in `seed_packets()`). Doubling the middle row instead merged the
  multi-berry minis; 2 and 4 kept all 27 apart at 1x.
- **Maple seed:** a hand map: two slim tan `thatch` wings with rounded tips in a narrow V, a
  darker vein on each outer edge, one `amber` pixel of warm tint near each tip, two plump nuts
  with a notch between them and a short shared stalk.
- **Mahogany seed:** a hand map: a warm `thatch` woody pod split open at the top, the valves'
  lit inner lips round a dark hollow, seams down the body, and a pale `cream` winged seed rising
  out of the hollow with its `amber` seed in the mouth.
- **Saplings:** the fruits are small hand sprites with rounded corners and a one pixel gap from
  the whip. Orange: glossy, a near white glint and a green leaf dimple. Peach: pale `linen` with
  a diagonal cleft and a soft rose blush on the right (outlined in `fruit` 1). Apricot: a smaller
  5 by 5, paler `gold`, one warm blush pixel. Apple: a stalk dimple; pomegranate: a crown at the
  blossom end. Cherry, tea sapling, acorn, pine cone and pouch unchanged.

Still weak: the scaled minis are blocky where a doubled row crosses a fine detail (sunflower,
corn); the mahogany wing reads a little like a quill; apple and pomegranate still differ mostly
by colour; the pomegranate crown is faint at 1x.

Package IR11 (2026-12-08): the 23 icons of `items-misc` redrawn under the icon drawing rules
(`art-source/icons-misc/redraw/`: the build in `draw_misc.py`, review in `review_ir11.py`).
Review: `art-source/build/review/ir11-misc-3x.png` (before at the IR10b commit, after, then a 1x
row). Frostveil and hush lantern stay fish: the content makes them Night Market pier fish
(`market-pier.json`), so they are drawn on the fish kit, not as objects. Judgement calls:

- **Blocks seen from above (battery pack, coop heater, elf letter, warp totem):** one `box()`
  helper, a lit top face, a front face with a lit left edge and a shaded right side. Battery: a
  navy `azure` block, two silver terminals, a gold bolt. Heater: an iron `stone` stove, a
  stovepipe, three glowing `amber` and `gold` grill bars, feet. Letter: a `cream` envelope, the
  flap folded down to a green leaf seal. Totem: a `timber` post on a sand mound, a round head with
  an azure sea stone, two carved wings, a pale shell on its face and a wave band low down.
- **Long items on the diagonal (bent spoon, deepmark key, homeward pin, old tools, rolling pin,
  whirligig):** spoon in light `silver`, the handle kinked, the bowl's hollow at the top right;
  key in blue iron `shoal`, a big bow at the bottom left with a glowing `azure` deep mark, the bit
  at the top right; pin a silver stick, its head a gold disc with a green stone; old tools a
  rusty `dirt` spanner and a hammer (`timber` handle, `stone` head) crossed; rolling pin a pale
  `thatch` barrel with darker turned handles; whirligig a red and cream spinner lure, a silver
  propeller at its nose and a hook at its tail.
- **Round things:** melon striped green with a blue prize rosette; cracked jar a clay crock, its
  wide mouth seen from above (lit rim round a dark inside), a crack with a lit lip; paper lantern
  a ribbed red globe between dark caps, a warm glow inside; pocket coin a thick gold coin tilted
  toward us, its edge below, a square hole; sodden rope a coil seen from above, grooves between
  the turns, a loose end and a water drop; warm ember a charcoal lump split by glowing `amber`
  cracks with a gold heart and two sparks; candle a `cream` pillar on a brass dish, a wax drip
  and the flame.
- **Keepsakes:** promise token a rose `fruit` heart pendant on a gold bail; cracked locket a tall
  silver oval on a chain V, a crack across the lit inner face (silver oval against the red
  heart, so the two keepsakes and the coin stay apart).
- **Bouquet and boot:** wildflowers (pink, gold, blue) over leaves in a `cream` paper cone tied
  with a red ribbon; old boot a hand map, `bark` leather, its shaft mouth seen from above and the
  sole flapping loose at the toe.
- **Fish:** frostveil a pale ice blue fish with long `limewash` veil fins and a fan tail;
  hush lantern a deep round slate `shingle` fish with a glowing eye and a row of gold lamps.

Still weak: the bouquet's flower heads blur together at 1x; the battery terminals read a little
like ears; the locket is close to a pocket watch; the hush lantern's lamps are small and the fish
is dark on dark; the coin face is domed like a bun; the paper lantern is close to a red fruit at
1x.

Package IR11b (2026-12-08): the shape pass on the misc sheet, after the coordinator's review of
IR11. Nine icons redrawn in `draw_misc.py`, written into `items-misc.png` in place, then the script
frozen (`--write` refuses; the PNGs are the source). Review:
`art-source/build/review/ir11b-misc-3x.png` (before at the IR11 art commit `7117991e`, after, a
1x row). Fixes:

- **Bouquet:** a hand map posy: four flower heads (red `cloth`, `gold`, `azure`, pink `linen`),
  each a 3 by 3 lit at the top left with a bright heart, green stems out of a `cream` paper cone
  tipped to the bottom left, a red ribbon across the cone.
- **Frostveil:** a darker `azure` back, a big eye, shorter pale veil fins and tail, so the fish
  leads. **Hush lantern:** a slate `shoal` body with a lit back, two bigger 2 by 2 gold lamps with
  a bright `bloom` core.
- **Pocket coin:** a flat ellipse face in flat steps, a rim ring lit at the top left and shaded at
  the bottom right, the square hole, the edge band below (lit on the left).
- **Sodden rope:** two turns with a dark groove and a hole, diagonal strand marks, a loose end
  trailing to the bottom right, darker wet `thatch` with `azure` sheen pixels, the drop at the
  bottom left.
- **Warp totem:** a straight `timber` post in three sections split by grooves notched into the
  outline: the sea stone set in the top, a carved shell on the middle, a wave band on the foot; no
  wings or head.
- **Whirligig:** a short fat silver body with a red band, a red hub and two `gold` blades at
  different twists spread wide at the nose, a thicker hook at the tail.
- **Battery pack:** the terminals are short flat posts on the top face. **Cracked locket:** a
  wider oval with the lid seam round its edge, hinge knuckles at the left, the crack, a fine
  chain loop at the top.

Still weak: the whirligig's blades are narrow at 1x; the frostveil's veil fins are small after the
cut.

Package IR12a (2026-12-08): the first 21 icons of `items-artifacts` (amber-fly to ice-bell, sheet
order) redrawn under the icon drawing rules, replacing coloured placeholder blobs
(`art-source/icons-artifacts/redraw/`: the build in `draw_artifacts.py --batch=a`, review in
`review_ir12.py`). Review: `art-source/build/review/ir12a-artifacts-3x.png` (before at git HEAD,
after, then a 1x row). The content gives only names, so each look follows the name; age shows
through colour (rust, verdigris, faded dye, a stained tip, a chip), not noise. Judgement calls:

- **Metal finds kept apart from the misc sheet:** bent key in browned brass `post`, a ring bow and
  a kinked shaft (the deepmark key is straight blue iron); drowned locket a round gold locket gone
  green at the lower right, a lid seam, a dangling broken chain and barnacles (the cracked locket
  is a tall silver oval); cold iron ring a thick dark `shoal` ring tilted to show its hole, frost on
  top; ember signet a gold band under a wide bezel with a glowing red stone; bronze buckle a gold D
  frame with a silver prong and verdigris on the curve.
- **Blocks seen from above (`box()`):** cinder die charred `stone` with glowing `amber` pips and a
  chipped corner; hermit's ledger a brown `paint` leather book, the cream page block on the front
  and a brass strap.
- **Long items on the diagonal:** climber's pick a `timber` haft, a rusty one sided pick and adze
  at the top right, a leather wrist loop at the foot (the tool pickaxe is two sided); first hall
  nail a forged iron nail, the head at the bottom left, rust along it; flint arrowhead a barbed
  knapped point; heron quill pen a grey vane at the top right (the head, not the nib, is taken as
  the top right end), an inked nib at the bottom left.
- **Round and upright things:** amber fly a tilted amber drop with a dark fly and pale wings; carved
  bead a barrel jade `sage` bead on a red cord with a carved zigzag; clay bottle a red `roof` clay
  bottle with a cork and a chipped lip; dwarf cup a squat pewter tankard with a gold band; ember
  lantern an iron cage lantern glowing inside (apart from the red paper lantern); frozen thimble a
  dimpled silver thimble, frost and icicles; ice bell a clear `azure` bell with a clapper; hollow
  acorn charm a scaly cap over a bored nut on a cord; fox tooth whistle a curved fang with a mouth
  hole, a yellowed point and a cord loop; faded ribbon a pale rose `linen` bow, a frayed tail.

Still weak (for the shape pass over all 42 after IR12b): the first hall nail's head reads like a
shovel blade; the flint arrowhead's outline is ragged and reads like a torn flag; the carved bead
is close to a spinning top; the bronze buckle is boxy at 1x; the frozen thimble is close to a tin
can; the clay bottle is close to a potion flask.

Package IR12a2 (2026-12-08): the shape pass on batch a of `items-artifacts` (the first 21 cells),
after the coordinator's review of IR12a. Eight icons were redrawn in `draw_artifacts.py`, the other
13 kept as they were; the cells were written once and batch a's PNGs are now the source (the script
refuses `--write` for `--batch=a` and `--batch=all`; batch b is still to come). Review:
`art-source/build/review/ir12a2-artifacts-3x.png` (before at the IR12a art commit, after, a 1x row).

- **Amber fly:** a lopsided nodule of warm orange `amber` (warmer and bigger fly than the minerals'
  yellow amber drop), a dark rim, a lighter oval glow window, and a fly seen from above: red eyes,
  a dark body, legs and pale `linen` wings folded back in a V.
- **Bronze buckle:** an open rounded rectangle frame by hand (`grid()`), the slot showing through,
  an iron prong from its hinge round the near bar to a point over the far bar, `sage` patina in
  the corners.
- **Carved bead:** a round jade bead, a dark string hole bored in its top, three carved grooves
  curving down its sides like a melon; no cord (a cord out of the top read as a fuse).
- **Clay bottle:** unglazed terracotta (`hair`, no shine step): a flat based cylinder with round
  shoulders, a narrow neck, a thick lip with an open mouth and a chip showing bare clay.
- **First hall nail:** a long square shank on the diagonal (a lit side and a shaded side, two
  pixels wide), a small flat head at the top right, the point at the bottom left, rust on the
  shaded side.
- **Flint arrowhead:** a straight edged point at the top right, two barbs and a notched stem, the
  lit half `wool` 3 and 4 against a shaded half, pale flake scars and a glossy lit edge.
- **Fox tooth whistle:** a curved fang on the diagonal, the root darker, a drilled hole near the
  root and a thin brown leather loop (a red loop read as blood).
- **Frozen thimble:** a short dome dimpled in offset rows, a rolled rim, pale blue frost along the
  top and ice drips off the rim.

Still weak: the amber fly is the softest read at 1x (a dark insect mark on an orange nodule); a
leaf-level hand pass could sharpen the fly.
IR12a3 (2026-12-08): the amber fly redrawn by hand on its PNG as an angular broken chunk, wider than
tall (a lit top face, a glinting break edge, a darker front face), the fly a dark body with pale
wings spread in a V; review `art-source/build/review/ir12a3-amberfly-8x.png` beside the amber drop.

Package IR12b (2026-12-08): the second 21 icons of `items-artifacts` (lamp-wick-tin to
wooden-spindle, cells 21 to 41) drawn under the icon drawing rules in `DRAW_B` of
`draw_artifacts.py` and written with `--write --batch=b` (cells 0 to 20 and `items-artifacts.json`
unchanged). Review: `art-source/build/review/ir12b-artifacts-3x.png` (before at git HEAD, after, a
1x row). Each look follows the name; age shows through colour. Judgement calls:

- **Kept apart from look-alikes:** tin spoon a short dull `glass` tin spoon with a big round bowl
  showing its hollow and a hanging hole (the bent spoon is long silver); tide worn coin a thick
  dull silver coin with its edge showing, worn flats, a ghost crowned head and sand (the pocket
  coin is gold with a hole); sea glass lantern a round bellied pale `water` glass lantern, a
  verdigris brass cap and foot and a wire bail (the ember lantern is a square iron cage, the paper
  lantern red); ship bell a squat brown `post` bronze bell with two raised bands, verdigris and a
  rope pull (the ice bell is clear blue); old seed packet a tan foxed paper packet lying askew, a
  fold, a faded sprout and a torn corner (the seeds packet is white); rusted hoe head a loose head
  by hand (`grid()`): an empty eye collar, a neck and a flared blade with a nick, no handle.
- **Round finds:** miner's button a thick copper button, four thread holes in a dished middle,
  patina; mossy compass a brass case with a bow ring, a cream face, a red needle and moss over the
  lower left rim; mudlark trinket a puffy gold heart charm with mud caked over its lower right;
  old ward stone a flat grey `wool` stone with a carved eye ring, a faint green dot and lichen;
  lamp wick tin a squat faded red painted tin chipped to bare tin, a wick tape out of a slot in
  the lid with a burnt tip; net sinker a pear of dull lead with pale bloom and twine round its
  neck.
- **Long items on the diagonal:** rimed chisel (wood handle, ferrule, steel blade, rime on top),
  smelter's tongs (two iron arms, a pivot rivet, temper colours at the jaws), tin spoon, wooden
  spindle (a whorl near the foot, a cream wool cop); scrimshaw tooth a fat curved ivory tooth with
  a little inked ship.
- **Others:** reed flute as pan pipes (five reed pipes, level mouths, stepped ends, a red cord);
  pressed flower a faded violet bloom with browned tips on a cream card; shell comb a mother of
  pearl fan back with pink and blue sheen and a row of teeth, one broken; slag figurine a little
  near black `shingle` idol with an oily blue and violet sheen and gas pits; slate tablet a
  standing `shingle` slab with four scratched stave runes and a broken corner.

Still weak (for the shape pass): the lamp wick tin reads as a box more than a tin; the mudlark
trinket's mud blurs the heart's lower point; the shell comb's back reads soft (a jellyfish at a
glance); the scrimshaw ship is small; the hoe head is upright and symmetric; the net sinker's
twine tail runs off the cell.

Package IR12b2 (2026-12-08): the shape pass on batch b of `items-artifacts` (cells 21 to 41) plus
the amber fly (cell 0), after the coordinator's review of IR12b. Nine batch b icons were redrawn in
`draw_artifacts.py` and written once with `--write --batch=b`; the amber fly was edited on its PNG
and only cell 0 pasted. The other cells and `items-artifacts.json` are unchanged. All 42 PNGs are
now the source: `draw_artifacts.py --write` refuses for every batch with a FROZEN message. Review:
`art-source/build/review/ir12b2-artifacts-3x.png` (before at the IR12b art commit, after, 1x rows;
`review_ir12.py --cells=0,21-41`).

- **Tin spoon:** a solid oval scoop on the diagonal, a lit rim on its top left, the hollow dark near
  the handle and lit at the far end; a flat two pixel handle with a hanging hole (no longer a
  magnifying glass).
- **Shell comb:** a wide comb on its side by hand: a scallop back with ribs fanning up from a lit
  spine bar, a row of straight teeth with dark gaps, one tooth broken off and one chipped.
- **Rusted hoe head:** a loose blade by hand lying across the cell: an empty socket collar at the
  top left, a short neck, a broad rust plate with darker pits and bare iron along its bottom right
  edge.
- **Tide worn coin:** a thick flat coin: an elliptical face inside a rim lit at its top left, an edge
  band below, a faint worn head, dull silver with green sea wear.
- **Lamp wick tin:** a short red cylinder: an elliptical lid with a lit rim and a dark seam under it,
  the body shaded in upright bands, a coiled cream wick out of a slot with a burnt tip.
- **Old ward stone:** an upright standing stone with a lit top, one thin carved rune (a stave with
  two raised arms, a dark groove and a lit lip) and lichen on its shoulder.
- **Small fixes:** the mudlark heart keeps its point clear, the mud a few smears on its right lobe;
  the net sinker's twine tail stays inside the cell; the scrimshaw tooth carries one bold inked ship
  (a solid hull, a mast and a sail).
- **Amber fly:** the fly made small and asymmetric (a 2 by 3 body turned at 45 degrees, low right of
  centre, one pale wing showing more than the other) and the amber's front face lighter honey inside,
  deeper orange at its edges.

Still weak: the shell comb's back still reads a little like a dome at 1x; the coin's worn head is a
glyph more than a face; a leaf-level hand pass could sharpen both.

IR12b3 (2026-12-08): the rusted hoe head redrawn on its PNG (only its cell pasted) as a wide flat
plate lying along the bottom left to top right diagonal, its face a broad lit parallelogram in rust
browns and oranges, a bright bare iron cutting edge along its lower long side and a short round
socket collar standing up off its upper left corner, the hole dark; review
`art-source/build/review/ir12b3-hoe-8x.png` (before, after, the tools sheet hoe for reference).

Package IR13a (2026-12-08): the 21 single icons of `items-wear` (14 rings, 6 boots, the ring box)
redrawn under the icon drawing rules, replacing the coloured placeholder blocks
(`art-source/icons-wear/redraw/`: the build in `draw_wear.py`, review in `review_ir13.py`). The sheet
is in name order, so the singles sit among the pair cells; the script finds them by name and pastes
only those 21 cells. Review: `art-source/build/review/ir13a-wear-3x.png` (before at git HEAD, after,
a 1x row, then `pair-preview.png` at 3x). Judgement calls:

- **One shared band (coordinator's ruling):** every ring uses the step map `BAND` (outline, shadow,
  mid, light, shine), a thick band seen a little from above: the far rim lit on the top left, a one
  row dark inner wall, a 9 by 3 hole open to the slot, the near rim with a glint, a two row front
  face shaded left to right; it spans x 0 to 14, y 6 to 15. Metals: gold, silver, iron (`shoal`),
  copper (`amber`); brass (`post`) is in the table but unused (it read as a brown blob at 1x).
- **Fixed setting box:** x 4 to 10, y 1 to 7 (7 by 7), the same for all 14; its lower rows overlap
  the far rim, so each stone sits on the band. Identities: small glow and glow pale gold stones
  (3 wide with two sparks, 5 wide with a corner halo) on silver; small magnet and magnet red
  horseshoes with silver tips (5 by 4 and 7 by 7) on iron; defense a blue shield stone on gold;
  crabshell a ridged orange plate with two eye stalks on gold; slime proof a green drop on silver;
  burglar a dark smoky cut gem with a gold glint on gold; vampire a crimson round gem with two
  cream fangs on silver; savage an amber claw hooked down to the right on silver; warrior a square
  faceted ruby on gold; protection a round ice blue stone on copper; thorns a dark green bramble
  knot with pale thorn points on copper; sturdy band a raised ridged iron boss on iron.
- **Forged pair band:** `PAIR_BAND`, the single band widened by one column (x 0 to 15) with a seam
  at x 7 and 8 on the near rim and face; boxes A at x 1 to 7 and B at x 8 to 14 (y 1 to 7); x
  below 8 takes A's metal. `pair(a, b)` composes a cell for IR13b. Sources:
  `art-source/icons-wear/pair-band.png` (greys, the boxes as faint red frames) and
  `pair-preview.png` (glow+magnet, defense+vampire, sturdy band+thorns, crabshell+burglar).
- **Boots:** one shared step map `BOOT` (side view, toe right, the opening at the top of the shaft,
  a sole row), recoloured per boot with one detail: worn faded `bark` with a stitched patch; padded
  quilted `sage` with diamond stitches and a cream cuff; sturdy dark `paint` leather with an iron
  toe cap; delver's tan `siding` with a dark strap and a brass buckle; warded deep `azure` with
  silver studs and a ward cross; ember red `cloth` with an orange flame trim off the sole.
- **Ring box:** a wooden `siding` box with the lid open behind, a red lining, and a gold ring
  standing in the slot (the purple placeholder dropped).

Still weak (for the shape pass, IR13a2): the boot form is boxy (a square shaft and a flat
opening rim; the heel and the toe want a curve); the padded quilt is busy at 1x; the worn boots'
patch reads as a smudge; the sturdy band's iron boss on iron is low contrast; the crabshell reads a
little like a crown; the vampire fangs read as legs at 1x; the savage claw is a blob at 1x; the
ring box reads close to a treasure chest.

Package IR13a2 (2026-12-08): the shape pass on the 21 wear singles drawn in IR13a, after the
coordinator's review. Review: `art-source/build/review/ir13a2-wear-3x.png` (before at IR13a
`eab7e247`, after, a 1x row, then `pair-preview.png` at 3x). Changes, by fix:

- **Rings read as rings, not bowls:** `BAND` is now a finger ring hoop, 11 wide (x 2 to 12) and 10
  tall (y 6 to 15): one outline in the metal's darkest step, a 2 px band on the far side and the
  sides, 2 px at the near front with a glint, a 5 by 4 hole open to the slot, lit top left and
  shaded bottom right. The setting box moved down one row to x 4 to 10, y 2 to 8, so each stone
  sits on the hoop's top and overlaps its far side. `PAIR_BAND` matches (x 2 to 13, the seam at x 7
  and 8 on the near rim), its boxes now A at x 1 to 7 and B at x 8 to 14, y 2 to 8.
- **Identities:** vampire is a round crimson gem with two one pixel cream fang points framed in dark
  red under it; savage is an amber crescent claw, a thick root on the left thinning to a point at
  the right; crabshell is a rounded ridged shell with no points or stalks; the sturdy band carries a
  wide ridged brass (gold ramp) boss, bright on the iron hoop. Small and full glow and magnet still
  differ by size.
- **Ring box:** a small rounded jewellery box, 12 wide, in crimson velvet (`fruit`), the domed lid
  open behind with a dark velvet inside, a cushion with a slot, the gold ring standing in it; no
  straps or lock plate.
- **Boots:** the shared form has a rounded opening at the top, a shaft narrowing at the ankle, a
  heel that bulges back and rounds into the sole and a rounded toe. Padded has two quiet stitched
  seams instead of the diamond quilt; worn has a clear lighter 4 by 4 patch with dark stitch dots.
  The toe cap, strap and buckle, studs and ward cross and flame trim moved to fit the new form.
- **Hand pass:** none of the 21 needed a `px` edit after the script changes (each judged at 8x
  and 1x); the PNGs equal the script output. `draw_wear.py` is FROZEN (`--write` refuses); the
  PNGs are the source. IR13b reads `PAIR_BAND` from the script and each identity from its single
  PNG's box (the README says how).

Still weak: the hoop is a little square at the sides at 3x (six straight rows); the vampire fangs
are small at 1x; the savage claw reads as a hook or beak rather than a claw at 1x; the sturdy
band's boss with the hoop can read as a lidded jar; in pairs the B box overhangs the hoop's right
side by one column.

IR13a3 (2026-12-08): a fix pass on the ring hoop after the coordinator's review of IR13a2 (at 3x
and 1x the rings read as cups). Review: `art-source/build/review/ir13a3-wear-3x.png` (before at
`62c42046`). Changes:

- **Hoop:** `BAND` is a round oval, 13 wide (x 1 to 13) and 11 tall (y 5 to 15), no straight side
  run longer than 3 px; a 2 px band round a 7 by 5 hole (rounded corners) open to the slot. The
  inner face is dark (step 1) at the back under the setting and on the left, lit (step 3) on the
  right; the outer face is lit top left, the near front band 2 px with a short glint, shaded bottom
  right.
- **Positions:** `BOX` moved up one row to x 4 to 10, y 1 to 7, so the hole below the stone is
  clear. `PAIR_BAND` is the hoop widened by one column to x 1 to 14 (seam at x 7 and 8 on the near
  rim), `PAIR_BOXES` A at x 1 to 7 and B at x 8 to 14, y 1 to 7: both boxes sit inside the hoop's
  width.
- **Identities:** the vampire fangs are 2 px long; the sturdy band boss is a ridged brass arch
  wrapping the hoop top, flush with the band, not a lid.
- Only the 14 ring cells changed in `items-wear.png`; boots and ring box untouched. No `px` hand
  edits: the PNGs equal the script output. The rewrite ran through an outside call of `build()`,
  the script's `--write` guard stayed in place, so the script is still FROZEN.

Still weak: on silver the dark inner face is only mid grey (silver's step 1 is its step 2); the
vampire fangs sit on the pale band top and are faint at 1x; the savage claw still reads more as a
hook than a claw.

Package IR13b (2026-12-08): the 91 forged ring pair cells of `art/items/items-wear.png` composed by
`art-source/icons-wear/redraw/compose_pairs.py` from the passed single PNGs. Per pair: `PAIR_BAND` in
A's metal left of the seam and B's right of it; each identity is the single PNG's setting box (x 4 to
10, y 1 to 7) keeping only pixels that differ from `ring_band(metal)`, laid in box A (x 1 to 7) or box
B (x 8 to 14), so it is clipped to its own box. Nothing redrawn. Verified by script: exactly the 91
pair cells differ from HEAD, the 21 singles, the singles' PNGs, `draw_wear.py` and `items-wear.json`
are unchanged. Review: `art-source/build/review/ir13b-pairs-3x.png`.

How it reads: every pair shows two distinct settings on one hoop with two metals, and the identities
stay inside their boxes at 3x. Still weak: the two boxes touch with no gap, so two wide settings
(sturdy band with a gem, glow with magnet) crowd at the middle; at 1x the small identities
(fangs, thorns) are faint, as in the singles.

Package IR14a (2026-12-08): the 11 mine rock nodes of `art/nature/nature-rocks.png` (old flat grey
domes with colour dots) redrawn by the icon drawing rules as world objects, by
`art-source/nature-rocks/redraw/draw_rocks.py` (`--write` writes `art-source/nature-rocks/<key>.png`
and pastes the 11 cells; `nature-rocks.json` unchanged). Review:
`art-source/build/review/ir14a-rocks-3x.png` (before and after at 3x on the cave floor, a row on
the farm green beside a farm stone and boulder, the 11 at 1x).

- **Body:** one shared lump in the farm's own `stone` ramp, so mine and farm read as one world: a
  lit top face (step 3, a step 4 shine on its top left rim) over a front face (step 2 left of a
  crease, step 1 right and on the ground row), outline `stone` 0, a flat contact edge on the bottom
  row. Three variants: `ROUND` (stone, gold, coal), `WIDE` (copper, Hearthsilver, gem), `TALL`
  (iron, diamond), about 14 by 11 to 13.
- **Ores:** copper three `amber` nuggets with a `sage` verdigris touch; iron two `hair` rust streaks
  (2 px veins); gold three `gold` nuggets with a `cream` glint; Hearthsilver three `azure` crystal
  flecks; coal the body one step darker with two `sage` near black seams and `silver` glints;
  diamond a `glass` and `silver` white stone in a darker body with three sparkles; gem a `cloth`
  red crystal point breaking the top line plus one small red nugget.
- **Own shapes:** hard rock a blocky slab in `wool` (cooler, darker, mostly front face) with cracks;
  the geode a round lump with an oval opening of `root` purple crystal; quartz three `glass` points
  (the middle one tallest) on a small stone base.
- **Judgement calls:** ores carry a socket in their own darkest step on the rock below and right of
  them; gem red (`cloth`) and geode purple (`root`) so the two do not share a colour; quartz `glass`
  is paler and greyer than Hearthsilver's `azure`; hard rock in `wool` for its own hue rather than
  a darker `stone`, which merged with the outline.

Still weak (for the shape pass IR14a2): the bodies are wide loaves, the top face is only a band, more
facet and lumpiness would help; the hard rock's cracks vanish on its dark front face and it reads
plum; the geode's opening reads as a cut bowl more than a cracked crust (wants a jagged crack); coal
seams are faint at 1x; the diamond is small and reads grey white at 1x; quartz's side points are
thin. Then set `FROZEN = True` in the script.

Package IR14a2 (2026-12-08): the shape pass on the 11 mine rock nodes. Review:
`art-source/build/review/ir14a2-rocks-3x.png` (IR14a before, after on the cave floor and the farm
green beside the farm stone and boulder, then 1x).

- **Bodies:** the polygon loaves replaced by three hand maps in `stone` (step 4 top face, step 3,
  2 and 1 bands, outline step 0 dropped to step 3 on the top left rim, a `cream` glint):
  `ROUND` a high left shoulder, a notch and a lower right shoulder; `WIDE` a high mass right of
  centre and a low left lump; `TALL` a lump leaning left with a ledge on its right. About 13 to 14
  tall, 14 to 15 wide, the lit top left face a third of the body, the shadow at the bottom right.
- **Ores:** iron three `hair` rust blotches with a light pixel (no stripes); coal three glossy
  near black chunks (`stone` 0, a `silver` top edge, a `linen` and `silver` glint) on the normal
  body; diamond a bigger white stone (`linen` and `glass`) on a dimmed body with a `linen` cross
  glint and an `azure` sparkle; copper, gold, Hearthsilver and gem re-placed on the new bodies, the
  front ones a step darker.
- **Own shapes:** hard rock a full cell block in `shoal` (cool blue grey, outline `silver` 0) with
  a lit top face, a dark right face and a broken top corner, one jagged crack with a `shoal` 4 lip
  and a short one on the right; the geode a bumpy `timber` crust with a jagged crack across it,
  `root` purple crystal glinting only inside; quartz three `glass` points two to three px thick
  with a lit and a shadow side (`point()`).
- `draw_rocks.py` is FROZEN: the 11 PNGs and their cells are the source.

Still weak: the three coal chunks with glints can read a little like a face at 3x; the stone node's
crack is faint at 1x; the iron's lower blotch is small; the geode's top face is plain (a bun more
than a crust); all three `ROUND` nodes share one silhouette.

IR14a3 (2026-12-08): hand fix on `rock-coal`: the three small chunks became two big connected
black `sage` masses with a mid facet and `silver` glints, the rock a step darker; review `ir14a3-rocks-3x.png`.

Package IR15a (2026-12-08): the 25 placed machines of `art/placed/placed-machines.png` redrawn by
the icon drawing rules, as world objects that also serve as backpack icons
(`art-source/placed-machines/redraw/draw_machines.py`, PNGs in `art-source/placed-machines/`).
Review: `art-source/build/review/ir15a-machines-3x.png` (before and after on the farm green, after
on a shed floor, the use row, then 1x).

- **Materials:** wood `siding` (pale wood a step lighter), frames and legs `post`, iron `silver`,
  stone `stone`, brick and roof tiles `roof`, copper `amber`, glass `azure` with a `cream` shine,
  clay pot `wall`. Each part outlined in its own ramp's darkest used step by the shape kit.
- **Silhouettes:** keg an upright bulging barrel with two bands and a copper tap; cask a barrel
  on its side on a post cradle with a round head; preserves jar a glass jar of red fruit under a
  cream cloth lid tied with red; cheese press a post frame, iron screw and T handle over a cream
  wheel; mayonnaise machine a squat `sage` painted box with a crank arm and a white egg; loom a
  post frame with blue and gold warp over red cloth; oil maker a stone block with a millstone and
  a copper spout dripping gold; furnace a tall brick stack on stone with a glowing arched mouth;
  charcoal kiln a dark stone dome with a vent and red glow; geode crusher an iron hopper over a
  body with pale steel jaws; crystalarium a glass dome on an iron base with a `root` crystal;
  dehydrator a tall slatted cabinet with orange and red slices; dye vat a wide tub of purple dye;
  recycler a dark iron bin with a green turning arrow; seed maker a wooden box under a copper
  funnel with green seeds; worm bin a low crate of soil with a pink worm; bee house a pale hive
  box on legs under a red roof with an entry slit and a bee.
- **Small ones:** garden pot an empty clay pot with a rim ring round dark soil (the crop draws
  over it); sprinkler a copper stem and head in a soil mound, quality sprinkler wider and iron
  with four nozzles; shellfish pot a round wicker trap with a dark mouth, a rope to a red and
  cream float, the ready one with a red claw on top; tappers a spout and hanging bucket mid cell
  (about 6 by 8 px), the heavy one bigger with an iron spout and two bands.
- **machine-ready:** a cream bubble with a gold four-point star in rows 0 to 5, shown over the
  keg, furnace and crystalarium in the review.
- Judgement calls: the mayonnaise machine is painted `sage` so it does not read as another wood
  box beside the seed maker and worm bin; wood is `siding`, not the farm props' orange `wall`, so
  machines read apart from barrels and bins.

Still weak (for the shape pass IR15a2): the garden pot is dark and blobby at 1x; the bee house
roof is a heavy slab; the oil maker's millstone stub reads a little like a face; the keg's tap
is faint; the dehydrator's slices are small; the geode crusher's jaws are busy; the light
tapper's copper spout is hard to see on a trunk; the shellfish float sits apart from the trap.
Then set `FROZEN = True` in the script.

Package IR15a2 (2026-12-08): the shape pass on the 25 placed machines, then a hand pass, then the
freeze. Review: `art-source/build/review/ir15a2-machines-3x.png` (same layout as IR15a; the before
row is the IR15a drawing).

- **Redrawn in `draw_machines.py`:** garden pot a terracotta pot on the `amber` ramp drawn as a
  role map (a thick rolled rim round dark soil, sides tapering to a narrow foot, 11 by 10); bee
  house a pale `siding` hive box on two short legs under a pitched `fruit` red gable roof that
  overhangs it, an entry slit over a light landing board, a gold and dark bee beside it; oil
  maker a stone block with a pale wooden lever on a post, a copper spout and one gold drip into a
  cream cup (nothing pairs up like eyes); shellfish pots a rounded wicker cage of crossed light
  and dark strands, a dark funnel ring on the left end, the float tied on by a short rope that
  touches the trap, the ready one with a red two-prong claw on top; mayonnaise machine an upright
  tapered `sage` churn with a lid and knob, a crank on the right and the egg on the front; dye vat
  a round tub (top ellipse, two curved iron bands, a rounded foot) of bright `azure` dye with a
  gold cloth dipped over the rim; keg a lit 3 px copper tap with a downturned spout; light tapper
  a bigger lit copper spout with a cream glint over a pale bucket with a lighter rim; dehydrator
  open dark racks of 2 by 2 orange and red slices; seed maker a wide copper hopper full of seeds.
- **Hand fixes (`redraw/hand_ir15a2.py`, the record):** the oil maker lever given a lit top edge,
  a hole in its block's side face filled, its copper spout given lit and mid pixels; the bee
  house ridge seam softened to the shadow slope and its legs lit and shaded; the mayonnaise
  crank handle no longer a solid dark block; the geode crusher's side face hole filled and its
  jaws calmed to a lit plate, a zigzag bite and a lower plate (the pink stub removed); a stray
  bright wicker pixel on each shellfish pot's shadow edge.
- **Freeze:** `FROZEN = True`; the 25 PNGs and their cells in `placed-machines.png` are the
  source, edited with px, and `--write` refuses. The sheet cells match the PNGs, index 0
  transparent.

Still weak: the mayonnaise churn's lid and knob can read a little like a kettle; the oil maker
is busy for its size; the bee house roof is a plain red triangle (no visible gable board); the
worm bin's worm is faint at 1x.

Package IR15a3 (2026-12-08): a hand fix on two placed machines, each cleared and redrawn whole in
`redraw/hand_ir15a3.py` (named palette steps at named pixels; the PNGs stay the source, and the
script pastes all 25 cells into `placed-machines.png`, index 0 transparent). Review:
`art-source/build/review/ir15a3-machines.png` (the two cells at 6x, the 25 in one row at 3x on
the farm green).

- **Bee house:** no longer a face under a pointed hat. A pale `siding` hive body 12 by 7 with one
  board line on two short `post` legs, under a wide low `fruit` red gable roof 14 by 5 that
  overhangs it by one px each side, lit on the left slope; one dark entry slit 4 by 1 low on the
  front over a lighter landing board, and one gold and dark bee off to the right of the roof.
- **Oil maker:** one bold read. A squat round `stone` millstone seen from above (lit top left, a
  short side band, a dark centre hole with a lit lip) on a low `siding` base, and one bright gold
  drip from the base's front right corner into a small cream cup at the bottom right. The lever,
  post and copper spout are gone.

Still weak: the oil maker's cup is small and sits tight against the base.

Package IR15a4 (2026-12-08): a style match of the 25 placed machines to the redrawn item icons'
finish (the owner: the machines were less polished than the icons), in
`redraw/hand_ir15a4.py` (reads the PNGs at the IR15a3 commit, so a rerun gives the same result;
all 25 pasted into `placed-machines.png`, index 0 transparent). Review:
`art-source/build/review/ir15a4-machines-3x.png` (16 icons over 16 machines at 6x, the 25 before
and after at 3x, then the 25 and the icons at 1x).

- **Ramps:** wood (`siding`), frames (`post`) and wicker (`thatch`) moved onto `hair`, the tool
  handles' orange brown, with the lit face on steps 4 and 5 and the outline on step 0; the bee
  house hive stays pale on `cream` steps; iron lifted onto `silver` 4 and 5 (the recycler a step
  more); furnace brick moved from `roof` to `fruit` with `fruit` 1 mortar.
- **Finish:** an outer corner pixel of every block 3 px or more each way cleared (no hard
  rectangles); a rim light (the face pixel just inside the outline on the top and left edges one
  step up); one crisp `cream` 4 shine of 1 or 2 px per machine on the lit top left (the
  preserves jar, crystalarium and light tapper already had one).
- **Redrawn whole:** keg an upright bulging barrel (13 to 15 px wide) with stave seams on the lit
  half, a left to right gradient, two bands lit on the left and a gold tap; charcoal kiln one
  smooth dark stone dome with a vent and one glowing arched mouth; oil maker a bigger millstone, a
  lit base and the cup clear of it; dehydrator a 14 px cabinet with one dark window of four big
  slices.
- **Simplified:** geode crusher jaws one dark slot with a pale tooth row; loom's doubled side
  outlines turned into lit and shaded posts; worm bin a low soil heap with one pink worm; cheese
  press T handle and screw lit instead of solid dark; sprinkler stem lit on the left.

Still weak: the keg's tap can read a little like a mouth; the worm bin's worm is still small at
1x; the charcoal kiln dome is flat grey beside the warm machines; the shellfish pots and seed
maker got only the ramp move (no hand pass); the tappers and sprinklers stay narrower than 14 px
by design (they sit on a tree or in soil).

## Package IR15b1 (2026-12-08): person-height machines, the plumbing

Owner ruling (2026-12-08): placed machines are 16 wide by 32 tall, like a person, on a one tile
footprint, drawn from the tile's bottom centre (a machine rises one tile above its own). This
package is code and sheets only; the art is redrawn in IR15b2.

- **Sheet split:** the 17 machines (`machine-bee-house` to `machine-worm-bin`, not
  `machine-ready`) moved to `art/placed/placed-machines-tall.png` and `.json`, cell 16 by 32, 16
  columns by 2 rows. Placeholder art: each old 16 by 16 picture in the bottom half of its cell,
  the top half transparent. `placed-machines.png` keeps 8 cells (garden pot, `machine-ready`,
  shellfish pots, sprinklers, tappers) in an 8 by 1 strip with their pixels unchanged. The
  sources in `art-source/placed-machines/` are untouched. The a2 to a4 redraw scripts there
  still write the old 25 cell sheet and need updating before IR15b2.
- **World:** machines already stand from the tile's bottom centre, so the taller picture
  rises a tile and sorts by its row like a tree. The ready mark over a standing machine
  (`readyMark` in `farm-draw.ts`: farm machines, casks, indoor machines, the cave dehydrator) is
  lifted 16 px to the machine's top; tappers, shellfish pots and the lightning rod keep theirs.
- **Slot fit helper:** `fitIcon(image, key, box)` (`src/scenes/icon-fit.ts`, math in
  `fitSize` in `core/artsheets.ts`) sets the texture and scales it to fit a square slot whole,
  keeping aspect, crisp. Used by the backpack slots, its drag icon and worn slots, the toolbar,
  the chest slots and drag icon, and the gallery shelf and pack cells. Square pictures show as
  before in the pack and toolbar; the chest and gallery used to keep the scale of their blank
  placeholder image, and now size to the slot like the pack.

## Package IR15b2 (2026-12-08): person-height machines, the art

The 17 placed machines of `art/placed/placed-machines-tall.png` redrawn at 16 wide by 32 tall in
`art-source/placed-machines/redraw/draw_machines_tall.py`, grown from the 16x16 designs (same
silhouette idea, colours and naming detail), then a hand pass (`redraw/hand_ir15b2.py`) and the
freeze: the 17 PNGs in `art-source/placed-machines/tall/` are now the source, edited with px.
Review: `art-source/build/review/ir15b2-machines-3x.png` (the 17 before and after at 3x on grass,
after on a shed floor, five beside the player, three with `machine-ready` lifted 16 px, the 17 at
1x and 2x beside the tool icons).

- **Sizes:** most stand 14 to 16 px wide and 24 to 30 tall on a flat foot; the bee house (24),
  dye vat and worm bin (about 18) and the lying cask (17) lower.
- **Kit:** parts filled with shaded steps (a lit top face over a front face shaded left to right,
  round bodies with a five step gradient and a bulge), then one `finish` pass rounds the convex
  corners, outlines the silhouette in each part's darkest step (stone on its warm step 1, not the
  cool near black) and lays the rim light on the top and left edges. One `cream` 4 shine each.
- **The extra part per machine:** keg lid seen from above and a brass tap; furnace chimney and
  glowing mouth; charcoal kiln iron vent pipe; cheese press tall screw and T handle over a round
  wheel; crystalarium glass dome over a tall crystal on an iron base; loom warp, woven cloth and
  roll; preserves jar tall with a tied cloth lid; recycler bin with a rolled rim and arrow loop;
  seed maker copper hopper of seeds over a drawer box; dehydrator three racks of slices; geode
  crusher hopper with a geode over one jaw mouth; oil maker millstone disc with an axle handle,
  the gold drip and cup; mayonnaise churn with crank and egg; bee house on legs under a gable;
  dye vat with a paddle and a blue cloth over the rim; worm bin a low crate with a soil heap.
- **Hand pass:** the bee roof's shaded slope lost its rim pixels (pillowing) and a stray wing;
  the dye vat, geode crusher and recycler rims got back the outline that later details had
  overwritten; the mayonnaise lid knob lit; the worm bin's heap and worm redrawn bigger.
- **Old scripts:** `draw_machines.py` and `hand_ir15a2` to `hand_ir15a4` are the record for the 8
  small cells only and exit before writing; the 8 cells of `placed-machines.png` are unchanged.

Still weak: the geode crusher's iron body is cold and its jaw mouth reads as one dark band; the
oil maker's millstone reads more as a drum than a stone; the dye vat's blue cloth is a small blob;
the mayonnaise lid is small; the worm is still small at 1x. Not yet checked in game.

## Package IR15b3 (2026-12-08): bee house roof and oil maker wheel

A hand fix on two of the 17 tall machines, in `art-source/placed-machines/redraw/hand_ir15b3.py`
(named (ramp, step) values at named pixels of the PNGs in `tall/`, then all 17 cells pasted into
`placed-machines-tall.png`). Review: `art-source/build/review/ir15b3-machines.png` (the two at
8x, the 17 at 3x on grass).

- **Bee house:** the tall pointed hat roof is now a wide, low gable: 16 px at the eaves (2 px
  over the body each side), 7 rows, ridge in the middle, the left slope lit, the right shaded,
  a pale `cream` fascia board along the eaves over a dark under-eave line. Body, slit, landing
  board, legs and bee kept.
- **Oil maker:** the drum millstone and tall iron axle are now a flat stone wheel seen from
  above: a 14 by 6 top face lit top left with one furrow, a dark centre hole holding a short
  wooden axle stub, and a 3 px side band, sitting on the wooden base. The machine is now 23 px
  tall. Gold drip and cup kept.

## Package IR15c1 (2026-12-08): the keg, the style key for the tall machines

The owner rejected the IR15b machines ("certainly not done"): thin straight pillars, flat three
band shading, no texture, a weak outline and pastel colours, with a generated look. The keg is
now drawn truly by hand, one character per pixel, in
`art-source/placed-machines/redraw/hand_keg_c1.py` (a 16 by 32 grid and a legend of home
palette (ramp, step) values, no shape kit), which writes `tall/machine-keg.png` and pastes only
the keg cell into `placed-machines-tall.png`. Review: `art-source/build/review/ir15c1-keg.png`
(new and old at 8x and 3x, at 1x on grass and on a shed floor, at 3x beside the player). The
other 16 machines follow these five rules, measured on the keg:

1. **Fat and heavy.** 16 px wide at the belly (rows 13 to 23 of 32), 14 px at the bands under
   the lid and over the foot, 12 px at the lid's far rim and at the foot: narrower by 1 to 2 px
   each side, stepped every few rows so the body bulges. 29 rows tall (rows 3 to 31), flat foot
   on the bottom row.
2. **Round shading, many values.** The wood uses 8 values (seven wood steps and one `cream` 4
   shine) across the body: dark at both side edges, the light column 2 to 3 px left of centre
   (columns 5 and 6), the right third two to four steps darker than the left third. Base row,
   columns 1 to 14: `3 4 2 6 7 8 5 6 6 3 4 3 1 2`. A shade row (one or two steps darker) under
   each band.
3. **Texture.** Stave seams every 3 to 4 px as pixels two steps darker than the stave, broken
   (the seam lightens or shifts by a pixel every few rows), plus single darker grain pixels; no
   flat run of more than 3 px of one value in a row on the staves (only the lit near chime
   and the foot shade have one).
4. **One unbroken outline.** Every pixel on the silhouette edge is `timber` 1, a dark warm
   brown (checked in the script's look: no edge pixel of another colour). Bands stop inside it.
   `amber` 0 was tried and read too red. Small parts on the front (the tap, the cup) take the
   same outline so they read on the lit wood, with a 1 px cast shadow (`amber` 1) on their right.
5. **Deep, rich ramps from the palette.** Wood, dark to light: `soil` 2, `amber` 1, `wall` 2,
   `amber` 2, `wall` 3, `amber` 3, `wall` 4, `amber` 4 (the richest warm steps, mixed across
   two ramps; `hair` 2 read too red as the deepest step). Iron bands: two rows, a lit row
   (`stone` 3 left of centre, `stone` 2, `stone` 1 to the right) over a dark row (`stone` 1 with
   a little `stone` 2). Brass: `gold` 1 to 4. No new palette entry was needed.

The keg's own parts: a round lid seen from above (lit far chime, the head in its shadow, a
wooden plug, a lit near chime), three iron bands, a brass tap low on the front (T key, spigot,
spout, one drip) over a small brass cup with beer inside.

## Package IR15c2 (2026-12-08): the keg redrawn lying on a stand

The owner preferred the reference keg to IR15c1, so the keg is redrawn by hand with the same
grid method in `art-source/placed-machines/redraw/hand_keg_c2.py` (IR15c1's script stays as
the record). Review: `art-source/build/review/ir15c2-keg.png`. The barrel now lies on its side,
its round end to the viewer: the top curve above with two iron hoops arching over (lit row in
the middle, the ends a row lower at the sides), the end a 14 by 14 disc ringed by an iron hoop
with one plank ring inside and a plain iron spout low in it, on a plank stand with two short
legs. This updates the IR15c1 finish rules:

1. **Shape:** a clean, simple silhouette (16 px at the body, 14 at the round end, 12 at the
   stand), few parts; the shape kept, the detail cut.
2. **Honey wood:** six light warm steps, `amber` 2, `wall` 3, `amber` 3, `wall` 4, `amber` 4,
   `wall` 5, and one `cream` 4 shine. Dark only at the outline and the deepest edge (`amber` 1,
   used on the stand only); `soil` 2 and `amber` 1 are gone from the body.
3. **Calm shading:** broad soft gradients, the big lit area top left of each face (the top
   curve and the end disc), darker towards the right and bottom edges; no scattered grain
   pixels, only long quiet lines (the plank ring).
4. **Outline and bands kept from IR15c1:** one unbroken `timber` 1 outline (checked), iron bands
   two rows (`stone` 3 lit row over `stone` 1), hoops following the form.

## Package IR15c3 (2026-12-08): the keg refined

A refining pass on the IR15c2 keg, by hand in `art-source/placed-machines/redraw/hand_keg_c3.py`
(from the c2 grid; c1 and c2 stay as the record). Review:
`art-source/build/review/ir15c3-keg.png` (c2 as the old). Rules added to the IR15c2 set:

- **A front face reads in front.** The end disc has a continuous iron hoop all round (a `stone`
  1 dark row, with a `stone` 3 lit row inside it on the top left arc); its face is one step
  lighter than the side wood, and the side wood just above it is one step darker.
- **One smooth gradient per face.** A soft round light (`wall` 5) top left, the rest `amber` 4
  and `wall` 4 towards the bottom right, no blotches and no inner plank ring.
- **Small parts stay clean.** The spout is 2 px wide, a lit pixel on top and a dark tip, with
  one bright `gold` 4 drip below.
- **Soft tops.** The dome loses one to two pixels at each top corner, the outline following.
- **Wooden supports read as wood.** Legs have a lit left edge and a darker right edge; a cross
  board joins them.

The honey ramp, outline weight and size are unchanged.

## Package IR15c4 (2026-12-08): the keg after an independent review

A reviewer judged IR15c3 a sidegrade (a nicer surface, but it read as an upright honey pot on a
crate). Redrawn by hand in `art-source/placed-machines/redraw/hand_keg_c4.py` from the c3 grid;
review `art-source/build/review/ir15c4-keg.png` (c4, c3, c2 at 8x, then 3x, 1x and beside the
player). The finish rules change as follows:

- **Value order:** the silhouette outline is the darkest value in the sprite (`timber` 0, the
  deepest warm brown), darker than any inner line.
- **One wood ramp:** `amber` 1 to 4 only, saturation falling as value rises; no mixed `wall`
  steps, no near white speck. The lightest step is the only highlight.
- **Iron:** two colours, a cool dark line (`shoal` 1) under one lighter row (`shoal` 3); the tap
  adds `shoal` 0 for its shade and tip. The end's rim hoop is the line only.
- **Form:** a front face sits inside the body (the end disc 12 wide in cols 2 to 13, the side
  staves showing beside it), flat (one base step, a 1 px chime shadow under its top hoop, a
  lighter bottom rim, a small light top left), and the body turns with a 2 px form shadow and a
  1 px reflected light on the right. The end is 10 rows tall, so the top shows fewer rows and
  the perspective agrees.
- **Small parts and supports must read at 1x:** the tap is 3 wide with a handle stub and a spout
  breaking the end's bottom edge; the stand is a cradle with a lighter top plane over a darker
  front and two legs (lit left, shaded right) curving out, open between them from the cradle
  down.
- **Soft tops:** the dome steps 6, 2, 1, 1 px at the corners.

## Package IR15c5 (2026-12-08): the keg's palette pass

The reviewer found IR15c4 the first keg that reads as a keg (structure good, palette not yet).
A palette pass by hand in `art-source/placed-machines/redraw/hand_keg_c5.py`; review
`art-source/build/review/ir15c5-keg.png` (c5, c4, c3 at 8x, then 3x, 1x and beside the
player). Changes to the finish rules:

- **Iron is neutral grey:** `stone` 2 line under a `stone` 3 light row, `stone` 1 for the tap's
  shade and tip; no blue `shoal`. One hoop over the top; the middle hoop became wood.
- **Honey wood:** base `hair` 5, shade `amber` 3, 2 and 1, and two small `amber` 4 highlight
  clusters (2 to 3 px, on the top and on the end, top left). One faint stave seam in `amber` 3.
- **The end's top edge is wood shadow,** not a hoop line, so the face adds no stripe; the iron
  rim shows only on its sides and bottom.
- **Dome:** 8 wide, then 12, then full, the outline following.
- **Legs:** widen a pixel before they flare, no single jog; inner faces a step darker than the
  outer faces.
- **Metal at 1x:** the tap has a light grey handle and a light left column.

## Package IR15c6 (2026-12-08): the keg's form pass

The reviewer found IR15c5's colour right but its form a cupboard. A form pass by hand in
`art-source/placed-machines/redraw/hand_keg_c6.py` (palette, end face, tap and legs kept);
review `art-source/build/review/ir15c6-keg.png` (c6, c5, c4 at 8x, then 3x, 1x and beside the
player). Rules added:

- **A round body needs at least two hoops** arching over it: a second thin `stone` 2 line (row
  11, its ends a row lower at the sides), so flat wood areas do not read as panels.
- **Staves lean inward:** faint seams as a lighter step on the base (not darker), a pixel nearer
  the middle higher up; no flat lighter or darker blocks that read as a door panel.
- **Domed top and bulge:** the top steps 6, 10, 14, 16 wide, and the outline steps in a pixel at
  the top and bottom of the sides, so the body is widest in the middle.

## Package IR15c7 (2026-12-08): the keg locked as the style key

Two polish items on IR15c6 in `art-source/placed-machines/redraw/hand_keg_c7.py`: the middle
hoop gets the top hoop's light row (`stone` 3, row 10), and the upper stave seams are a shade
step (`amber` 3), not a shine. Review: `art-source/build/review/ir15c7-keg.png` (c7, c6, c4 at
8x, then 3x, 1x and beside the player). The keg is now locked; the other 16 tall machines follow
this style key (it replaces the IR15c1 to IR15c6 rules where they differ):

- **Wood:** honey on `hair` 5 as the base, `amber` 3, 2 and 1 for the shade, `amber` 4 only for
  two or three small highlight clusters (2 to 3 px) top left. Seams are a shade step, faint,
  leaning with the form.
- **Metal:** neutral `stone`: a `stone` 2 line under a `stone` 3 light row (bands, hoops),
  `stone` 1 for the darkest metal (a tap's shade and tip). No blue ramps.
- **Outline:** one closed `timber` 0 line, the darkest value in the sprite, darker than any
  inner line.
- **Light and shadow:** lit from the top left; each face one smooth gradient, no blotches or
  pillowing; a 2 px form shadow and a 1 px reflected light down the right side of round bodies;
  a front face sits in front (a step lighter, the side above it a step darker, a shadow under
  its top edge).
- **Silhouette:** bulging (a domed top stepping 6, 10, 14, 16 wide, the sides widest in the
  middle; superseded by IR15c8: a flat lid stepping 12, 14, 16 wide and the full 16 px width
  for most of the height), at least two hoops or bands arching with the form, and supports open between the
  legs (lit outer faces, darker inner faces), so the shape reads at 1x on grass and on a floor.

## Package IR15c8 (2026-12-09): the keg at player height

Owner ruling 2026-12-09, after comparing our keg with Stardew's at the same scale: **our tall
machines are as big as Stardew's relative to the player.** A tall machine stands about 29 to 31
px in its 16 by 32 cell, its top level with the player's head, and uses the full 16 px width
(outline included) for most of its height. The IR15c7 keg was 28 px (rows 4 to 31), sat at ear
level and looked thin (a dome stepping 6, 10, 14, 16 wide over four rows, legs with a 4 to 6 px
gap).

Redrawn by hand in `art-source/placed-machines/redraw/hand_keg_c8.py` (c7 kept as the record):

- **Height:** rows 1 to 31, 31 px, feet on row 31 as before; the top is level with the head
  top of the human-m player (frame 0 composed from the sprite layers).
- **Width:** a flat lid, 12 then 14 wide (rows 1 to 3), then the full 16 px from row 4 to
  row 25; the sides tuck in a pixel at the top hoop and the bottom hoop (rows 3 and 26 to 28)
  for a slight bulge.
- **Hoops:** three (top, middle, bottom), each a `stone` 3 light row over a `stone` 2 line,
  their ends a row lower at the sides; the middle hoop line now runs the full width.
- **Legs:** stubby, a cradle bar (row 28) and three leg rows with a 4 px gap, so the barrel
  body carries the mass.
- Everything else of the IR15c7 style key is unchanged: the honey ramp, the `timber` 0
  outline, light top left, the 2 px form shadow and 1 px reflected light down the right, the
  inset front end a step lighter with the tap.

Review: `art-source/build/review/ir15c8-keg.png` (c8 and c7 at 8x, both beside the player at 8x,
3x and 1x on grass and on a wood floor). The other tall machines follow this size rule.

**IR15c9 (2026-12-09), a fix pass from an independent review** (c8 read as a cabinet at 1x and
3x), in `art-source/placed-machines/redraw/hand_keg_c9.py`, the 31 px height kept:

- The bulge is back: rows 2 to 4 and 24 to 28 are 14 wide, the full 16 only from row 5 to row
  23, the top and bottom hoop ends moved in to match.
- The lid is two rows of wood (rows 2 and 3) with the top hoop under it (rows 4 and 5), so the
  top no longer reads as a grey cap.
- The front end loses its iron side rim (a shade step at the sides) and its square corners
  (wood at rows 14 and 23, cols 2 and 13), so it reads as a lighter face, not a door.
- The dark band over the end is broken up: row 12 back to the base with only the seams in
  shade, row 13 a mid shade, one shadow row (14) under the end's top edge.
- Three highlight clusters (lid, upper body, front end); the 2 px shadow and 1 px reflected
  light run down the whole right side; the legs stay within cols 1 to 14.
- The hoop curvature direction is unchanged, for the owner to rule on.

Review: `art-source/build/review/ir15c9-keg.png` (c9, c8 and c7 at 8x, then beside the player
at 8x, 3x and 1x on grass and on a wood floor).

**IR15c10 (2026-12-09): c7's barrel shape at c9's height.** The owner's look at c9: the 31 px
size reads well and stays (rows 1 to 31), but c7 looks most like a barrel and c9 still a bit
like a cabinet (its straight 16 px run over rows 5 to 23). **Hoop ruling (all tall machines):**
hoops keep their ends a row lower at the sides, as drawn. In
`art-source/placed-machines/redraw/hand_keg_c10.py`:

- c7's outline stretched over 31 rows: a domed top stepping 8, 12, 14 wide (rows 1 to 3), 14
  wide to row 10, the full 16 only across the belly (rows 11 to 20), then 14 again from row 21;
  the top and bottom hoops sit on the narrower parts, the middle hoop's ends wrap onto the belly.
- c7's splayed legs (a cradle bar, a 4 px gap opening to 6 at the feet, lit outer and darker
  inner faces), so the legs reach cols 0 and 15 again.
- The front end and tap as in c7, a lighter face with a shade step at the sides (no iron side
  rim), an iron bottom edge with wood corners, and a rounded shadow under its top edge (cols 4
  to 10, not the full width).
- The c9 fixed points stay: three highlight clusters, the 2 px shadow and 1 px reflected light
  down the right, the closed `timber` 0 outline.

Review: `art-source/build/review/ir15c10-keg.png` (c10, c9 and c7 at 8x, then beside the player
at 8x, 3x and 1x on grass and on a wood floor).

**IR15c11 (2026-12-09): a tall barrel with staves.** The owner liked c10 even less than c9 and
ruled for a tall barrel with staves, the approach of the Stardew keg: no front panel, the lid
seen from above, the tap low. c8 to c10 read as a cabinet because of big flat honey faces with
faint seams, straight thick hoops that read as shelves, a framed front panel with the tap as a
door handle, and (c10) a stepped outline like stacked blocks. A new design in
`art-source/placed-machines/redraw/hand_keg_c11.py`, still 31 px (rows 1 to 31), the IR15c7
finish kept:

- One barrel curve and no legs: the lid 8 then 12 wide, 14 from row 5, 16 across the belly
  (rows 10 to 21), 14 from row 22, 12 at rows 29 and 30, the bottom outline on row 31.
- The lid as an ellipse from above: the back of the rim in shade, the lit lid face inside it,
  the near rim's inner shadow.
- Staves: vertical lines every 2 to 3 px (cols 4, 6, 9 at the narrow parts, the outer ones
  bowing out to col 3 across the belly), mid shade on the lit left, a darker shade in the
  middle, merging into the 2 px shadow and 1 px reflected light on the right.
- Four thin hoops, one `stone` 2 line each (lit `stone` 3 ends on the left), their ends a row
  lower at the sides; the top and bottom hoops sit on the narrow parts.
- A small tap low on the body (rows 22 to 25) on a plain wood bung plate where the staves
  stop; two highlight clusters (lid, upper left band).

Review: `art-source/build/review/ir15c11-keg.png` (c11, c10 and c7 at 8x, then beside the player
at 8x, 3x and 1x on grass and on a wood floor).

**IR15c12 (2026-12-09): a barrel lying on a stand, seen end-on.** The owner sent reference
screenshots (look only, nothing copied or sampled, ADR 0002), and the keg now follows the
approach of the Stardew keg: a barrel lying on its side on a low stand, seen from its end and
slightly above, about as tall as the player. A new design in
`art-source/placed-machines/redraw/hand_keg_c12.py`, drawn by hand pixel by pixel, 31 px (rows 1
to 31), the IR15c7 finish kept:

- Width: 8, 12 and 14 across rows 1 to 3 (the rounded top), the full 16 px from row 4 to row
  26, then two corner legs (rows 27 to 31) with a 6 px gap between them.
- The upper part (rows 1 to 12) is the body seen from above, on mid shade (`amber` 3) so the end
  reads lighter: short plank seams running away from the viewer (cols 4, 7, 10), three thin
  `stone` 2 hoops arching with the form (middle on rows 3, 7 and 11, ends a row and two rows
  lower at the sides, lit `stone` 3 on the left), the 2 px form shadow and 1 px reflected light
  down the right.
- The lower part (rows 12 to 25) is the round end: a disc on base honey (`hair` 5), 14 px across,
  with a thin `amber` 1 rim that curves in at the corners (6, 10, 12, then 14 wide), faint boards
  at cols 6 and 10, and shade growing to the lower right. The lowest hoop hugs its top edge.
- The tap at the bottom centre of the disc: a light `stone` 3 fitting (rows 20 and 21), then a
  dark `stone` 1 spout pointing down, two wide and then one, its tip just below the barrel.
- Three highlight clusters (the top, the upper left band, the disc's upper left); the legs keep
  c7's lit outer and darker inner faces.

What changed from c11: the barrel lies down instead of standing, the vertical staves become
short seams on the top, the lid ellipse becomes the round end facing the viewer, the tap moves
from the side of the body to the bottom of the end, and the legs return.

Review: `art-source/build/review/ir15c12-keg.png` (c12, c11 and c7 at 8x, then beside the player
at 8x, 3x and 1x on grass and on a wood floor).

**IR15c13 (2026-12-09): polish of the end-on barrel.** The owner approved c12's direction ("much
better, direction is right"). A polish pass in
`art-source/placed-machines/redraw/hand_keg_c13.py`, the grid edited by hand, the shape and size
kept (31 px, 16 wide from row 4 to row 26):

- The round end's rim is one shade step darker than the disc all round, with a lit arc on the
  upper left (`amber` 3) and a darker arc on the lower right (`amber` 1). The disc is now 12 px
  across, so 1 px of body wood stands between the rim and the outline on each side (rows 15 to
  21) and the edge is no longer two dark lines.
- A lit cradle row (row 25) separates the rim's bottom arc from the dark leg tops, so the
  disc's bottom curve reads round.
- The hoops curve in 1 px steps: a flat 6 px middle, then single pixels dropping a row at a time
  to the outline, three rows lower at the sides.
- The tap keeps its light fitting, now with a dark edge under it on the left, and the dark spout.

Review: `art-source/build/review/ir15c13-keg.png` (c13 and c12 at 8x, then beside the player at
8x, 3x and 1x on grass and on a wood floor).

**IR15c14 (2026-12-09): fixes from an independent review of c13** (verdict: approve with small
fixes), in `art-source/placed-machines/redraw/hand_keg_c14.py`, shape and size unchanged:

- The tap moves down to sit at the disc's bottom: the light fitting on rows 20 and 21 (a dark
  edge on its left), the two wide spout on row 22 and the tip on row 23. The whole tap is 4 rows
  and nothing dark reaches row 26; the rim's bottom arc closes where the old spout crossed it.
- The disc's lower right (rows 20 to 23) moves from `amber` 2 to `amber` 3, so the disc stays a
  step lighter than the body around it; the `amber` 1 rim is kept.
- Row 24 is the barrel's underside, darker at the corners, and row 25 stays light as the
  stand's top rail, so barrel and stand separate.
- All three hoops step 6, 2, 1, 1 from the middle to the outline.
- One highlight pixel on the upper left band goes back to base honey.

Review: `art-source/build/review/ir15c14-keg.png` (c14 and c13 at 8x, then beside the player at
8x, 3x and 1x on grass and on a wood floor).

**Owner approved c14, 2026-12-09: the keg is locked as the tall machine key.** The other 16
tall machines follow it: about 31 px tall (rows 1 to 31, level with the player's head), full
16 px width for most of the height, the IR15c7 finish, hoop and band ends lower at the sides,
and the lessons of c8 to c14: no full width dark bands, no framed door panels, round parts read
round at 1x, spouts and fittings short (no part hangs into a gap), and the body separates from
its stand by a darker underside row.

## Package IR16a (2026-12-09): tall machine shapes

A quick shape round before any finish work: all 16 tall machines as blockouts in one sheet,
judged in one look. Each is a hand drawn character grid (one character per pixel, no scripted
shapes) in `art-source/placed-machines/redraw/shapes_ir16a.py`, with a closed `timber` 0 outline
and three flat tones per material (light, mid, dark), light from the top left, and no texture,
seams or highlights yet. The script writes only the review image; the sheet and
`art-source/placed-machines/tall/` keep the placeholders until the finish passes.

References: two screenshots from the owner of the Stardew machines beside the farmer (look only,
not committed, nothing copied, sampled or traced, ADR 0002). The first shows the cheese press,
charcoal kiln, cask, bee house, mayonnaise machine, loom, geode crusher, furnace, dehydrator and
crystalarium; the second the seed maker, recycling machine (our `recycler`), preserves jar, oil
maker and worm bin. The dye vat is ours and has no reference. Heights were measured against the
farmer and scaled to our 31 px player; feet on row 31 in a 16x32 cell.

| Machine | Height (px) | Idea |
| --- | --- | --- |
| cheese-press | 29 | screw press: T handle, crossbeam, two posts, a cheese wheel, a base box |
| charcoal-kiln | 29 | clay dome, a chimney to the right, a dark arched mouth with embers, stone footing |
| cask | 28 | upright barrel of darker wood, lid seen from above, three hoops |
| bee-house | 31 | hive box under a thatched peak, an entrance slot, two legs |
| mayonnaise-machine | 27 | wooden churn: plunger knob, lid, a round window of cream, two hoops |
| loom | 26 | upright frame loom: top beam, warp threads, beater bar, red cloth, legs |
| geode-crusher | 29 | iron housing, a hopper on top, a round grindstone, an output slot |
| furnace | 28 | stone body with a rounded top, a chimney stub, a glowing mouth |
| dehydrator | 30 | wooden drying cabinet: vented cap, louvred door (a real cabinet), short legs |
| crystalarium | 27 | glass dome with a blue crystal on an iron base |
| seed-maker | 22 | wooden box with a funnel on top and a tray of seeds, short legs |
| recycler | 22 | sage painted box with a lever up the right and a wide mouth in front |
| preserves-jar | 26 | big glass jar of fruit under a red cloth lid, on a wooden crate |
| oil-maker | 22 | wooden press box with a glass flask of oil and an iron funnel on top, a spout |
| worm-bin | 24 | low green painted wooden bin, domed lid with a handle, side grips |
| dye-vat | 25 | wooden tub open at the top: purple dye, dye stains on the rim, a paddle |

Review: `art-source/build/review/ir16a-shapes.png` (two rows of 8 at 4x on a light floor, each
named, with the c14 keg and the player at the start of each row; then all 16, the keg and the
player at 1x on grass and on a wood floor).

**Owner approved IR16a, 2026-12-09:** all 16 shapes and ideas as drawn, including the own takes
(frame loom, grindstone geode crusher, sage recycler, dye vat tub, green wood worm bin, dark
upright cask), and the heights; they read as one family with the keg. Next: the finish in
batches of four (the c14 finish rules and the keg lessons), each batch drawn by one agent,
checked by an independent reviewer, then one owner look per batch.

## Package IR16b1 (2026-12-09): tall machines batch 1, wood barrels and tubs

The first finish batch on the approved IR16a shapes, each grid drawn by hand (one character per
pixel) in `art-source/placed-machines/redraw/hand_ir16b1.py`, to the IR15c7 finish and the c14
keg lessons. The script writes the four PNGs in `art-source/placed-machines/tall/` and pastes only
their cells into `art/placed/placed-machines-tall.png`. Silhouettes, ideas and heights are as
approved; feet on row 31.

**Built, cask (28 px).** A darker, redder wood than the keg: base `hair` 4, `amber` 2 and `hair` 3
for the shade, `amber` 1 for the 2 px form shadow, `hair` 2 only on the underside, `amber` 3 for
two highlight clusters (the back chime and the body's upper left). The lid seen from above is a
recessed, darker disc with two board seams, inside a lit chime that curves in at the corners.
Three `stone` hoops with a flat 8 px middle stepping 8, 2, 1 down to the outline (the keg's 6, 2,
1, 1 is too strong an arch for an upright barrel); stave seams as faint shade steps at cols 4, 8
and 11; the full 16 px width from row 9 to row 28.

**Built, dye vat (25 px).** The keg's honey wood. The open top: a lit back rim, the dye on `root`
3 with shade by the left rim, a 2 px glint (`root` 5 and 4) and ripples where the paddle enters;
the paddle's handle crosses in front of the back rim, two wide outside and one wide inside. The
lit front rim carries two dye stains that run down the rim band (`root` 3 on lit wood, `root` 2 in
shade). Hoop one steps 6, 2, 1 on the wide top; hoop two steps 6, 2 on the narrower tub below,
which starts in shade under the top. A darker underside row, then two short legs, lit outer and
darker inner faces, open between.

**Built, worm bin (24 px).** Green paint on the `crop` ramp (4 lit, 3 base, 2 shade, 1 form shadow,
5 for two highlight clusters). A domed lid with a small iron grip, its lip catching the light and
a shadow row under it. The side grips are cleats standing out 1 px, their shadow on the bin.
Judgement call: the IR16a green rib became two iron bands (6, 2, 1) so the bin carries the
family's hoops; board seams as shade steps; two low feet under a darker underside row.

**Built, bee house (31 px).** The thatch on the `thatch` ramp: the left slope lit (6), the right
slope shaded (5), strands as single darker pixels running down each slope, a 3 px highlight near
the peak, and a ragged straw fringe (4 and 3) under the 16 px eave instead of a full width
outline. The honey box sits in the eave's shadow on its top row, with a faint seam between two
boxes, the dark entrance slot, a darker underside, and two legs (lit outer, darker inner faces).
Judgement call: the box face is flat, so no form shadow or reflected light; it may read plain.

Review: `art-source/build/review/ir16b1-batch1.png` (the c14 keg and the four at 8x on a light
floor, then the keg, the player and the four at 3x and 1x on grass and on a wood floor).

**IR16b1 fixes (2026-12-09)**, from an independent review (approved all four with fixes), one
pass in the same script:

- Cask: the wood moves one step down every ramp (base `hair` 3, form shadow `amber` 0, lit chime
  `hair` 4) so it reads as the approved dark cask. The lid is a flat dark disc (`amber` 0, seams a
  step lighter) inside the lit chime. The lit runs of the hoops are 4 px, and the lit half of the
  staves is one smooth gradient.
- Dye vat: the row under the back rim is dye in shade, so the handle just dips in and no longer
  reads as a purple bow; the glint moves to the next row. One drip is left on the right of the
  rim, and the 2 px form shadow carries down the top section.
- Worm bin: back to the owner-approved green rib (a lit `crop` 4 row over a `crop` 2 line, ends a
  row lower), replacing both iron bands. The paint has one seam per zone instead of pinstripes,
  and the highlight is a 2 by 2 cluster at the upper left. The iron lid grip stays.
- Bee house: a handhold on each box (a shade dash over a lit row), a lit top edge on the lower
  box, the entrance slot one row lower with a lit landing board and its shadow, and an eave
  fringe lit on the left and shaded on the right, with three straws hanging onto the box.

**Owner approved IR16b1 with its fixes, 2026-12-09:** the cask, dye vat, worm bin and bee house
are finished. Review images now stand every sprite on the game's ground shadow
(`art-source/placed-machines/redraw/review_shadow.py`, mirroring `src/core/shadow.ts`).

## Package IR16b2 (2026-12-09): tall machines batch 2

The second finish batch on the approved IR16a shapes, each grid drawn by hand (one character per
pixel) in `art-source/placed-machines/redraw/hand_ir16b2.py`, to the IR15c7 finish and the c14
keg lessons. All four use the keg's honey wood (base `hair` 5, `amber` 3 to 1 for the shade,
`amber` 4 for highlight clusters) and its `stone` iron, with one shared key. The script writes the
four PNGs in `art-source/placed-machines/tall/` and pastes only their cells into
`art/placed/placed-machines-tall.png`. Silhouettes, ideas and heights are as approved; feet on
row 31.

**Built, cheese press (29 px).** A T handle of lit iron (`stone` 4 at its left end) with rounded
ends, the screw drawn as alternating lit and dark rows for its thread, a crossbeam with a lit top
and a mid tone front (not a dark band), and two round posts (lit left face, `amber` 1 form shadow
and reflected light on the right). The press plate has a lit top over a darker underside. The
cheese wheel on the `cream` ramp (4 to 1): a lit top face upper left, a darker rind below, its
corners left as the dark back of the press so it reads round. The base box has a lit top edge,
plank seams as shade steps, a darker underside and the keg's corner legs, short. Judgement call:
the cheese stays on `cream` as in IR16a, so it reads pale rather than yellow.

**Built, mayonnaise machine (27 px).** The plunger knob and rod in iron, a lid with a lit top and
a lip, then one shadow row on the body under the lid. Hoop one steps 6, 2 on the narrow upper
body; hoop two steps 6, 2, 1 on the wider body. The round window is an outlined octagon with wood
at its corners: one row of `glass` above the cream, the cream lit upper left (`cream` 4) and in
shade lower right (`cream` 1). Stave seams as shade steps, a darker underside, two short legs.

**Built, seed maker (22 px).** Judgement call: the funnel is tin (`stone`) rather than honey wood,
as a wooden cone read oddly; seen from above, seeds in its dark mouth, a highlight at the cone's
upper left. The box has a lit top edge and one seam. The seed tray: a shade row for the slot (an
outline there read as a framed mail slot at the first look), seeds of `gold` 4 and 3 and `wall`
2, a lit lip and its shadow on the box. Darker underside, two short legs.

**Built, oil maker (22 px).** The flask: a cork, a `glass` shoulder, then oil on `gold` (4 to 1)
with a two pixel glass glint and a lit cluster upper left, rows 1, 3, 5, 5, 5, 3 wide so it reads
round at 1x. The small iron funnel beside it shows a dark mouth and a stem into the box. The box
has the 2 px form shadow and reflected light, seams at cols 5 and 10, and a short spout in the
keg's manner (a light fitting, a dark spout two wide, a one pixel tip). Darker underside, the
keg's corner legs, short.

Review: `art-source/build/review/ir16b2-batch2.png` (the c14 keg and the four at 8x on a light
floor, then the keg, the player and the four at 3x and 1x on grass and on a wood floor, every
sprite on its game ground shadow).

**IR16b2 fixes (2026-12-09)**, from an independent review (approved all four with fixes; all in
one honey wood the batch read as one block), one pass in the same script, each machine with its
own key for the wood characters:

- Cheese press: keeps the keg's honey as the batch's anchor. The cheese moves from `cream` to
  `gold` (4 lit, 3 rind, 2 and 1 shade, one `cream` 4 glint) so it reads as cheese at 1x and not
  as the mayonnaise's cream. Its four corners are the dark back instead of wood, so the opening
  reads as a press with a wheel in it rather than a framed panel. The frame itself stays: it is
  the approved posts, plate and base, not a door panel.
- Mayonnaise machine: chestnut, one step darker than the honey (base `hair` 4, `hair` 5
  highlights, `amber` 2, `hair` 3 and `amber` 1 for the shade). The window drops the `glass` row
  and the brown `cream` 1: cream on `cream` 4 and 3 with one `glass` 3 glint and one `cream` 2
  pixel of shade, so it reads cream, not grey.
- Seed maker: painted barn red on the `cloth` ramp (3 base, 4 highlight, 2, 1 and 0 for the
  shade), so it no longer twins the oil maker; the gold seeds and the tin funnel read on it. The
  tin funnel is kept: a metal hopper reads better than a wooden cone.
- Oil maker: dark walnut (base `post` 3, `post` 2 to 0 for the shade, `siding` 5 highlights), so
  the gold flask and the iron stand out. The keg style T tap becomes a small iron nozzle with a
  bead of gold oil under it, so the two are not confused at 1x. A lit iron strap with its shadow
  under it breaks the large plain front.

**Owner approved IR16b2 with its fixes, 2026-12-09:** the cheese press, mayonnaise machine, seed
maker and oil maker are finished, including the four woods (honey, chestnut, barn red paint,
dark walnut) and the barn red seed maker as drawn. Next: their working loops.

## Package IR16b3 (2026-12-09): tall machines batch 3, mining machines

The third finish batch on the approved IR16a shapes, each grid drawn by hand (one character per
pixel) in `art-source/placed-machines/redraw/hand_ir16b3.py`, to the IR15c7 finish and the c14
keg lessons. Following the IR16b2 lesson, each machine has its own material key so the batch does
not read as one block at 1x; all four keep the keg's closed `timber` 0 outline. The script writes
the four PNGs in `art-source/placed-machines/tall/` and pastes only their cells into
`art/placed/placed-machines-tall.png`. Silhouettes, ideas and heights are as approved; feet on
row 31.

**Built, charcoal kiln (29 px).** Warm fired clay on the `roof` ramp (base 4, highlight 5, shade
3, form shadow 2, underside 1). The chimney shows a dark opening at its top and a lit left face.
The dome has a highlight cluster at its crown upper left, one clay coil seam as a shade step
arching lower at the sides, the 2 px form shadow and 1 px reflected light down the right, and a
darker underside row over the footing. The arched mouth stays dark (`trim` 1 and 3) with small
embers at its foot (`wall` 2 and 3, one `wall` 5 core pixel), not an orange block. The footing is
two staggered courses of grey fieldstone on `timber` (lit tops, joints as shade steps).

**Built, furnace (28 px).** Warm grey fieldstone on the `wool` ramp: stones lit top left (`wool`
5), mortar in `wool` 2, staggered so no mortar line runs the full width, the right side in shade
with `wool` 1 mortar and a reflected light column. The chimney stub is stone. The arched mouth is
dark above (`trim` 1 and 3) with the fire low and small: coals in `wall` 2, flame in `wall` 4 and
a two pixel `bloom` 2 core. A lit sill stone under the hearth, a darker underside row.

**Built, geode crusher (29 px).** Dark iron on `stone` (base 2, shade 1, lit 3, rivets and the
top edge's highlight 4) so it reads apart from the furnace's warm stone. The hopper is seen from
above with two geode pixels (`wool`) in its dark mouth and a cone lit left. The pale grindstone
on `limewash` (5 lit upper left, 4 base, 3 for grit and shade, 2 at the rim lower right) with a
small iron hub. Four rivets frame the wheel. The output slot shows one chip of amethyst (`root`
4), a lit lip and its shadow on the housing; a darker underside, two short iron legs.

**Built, crystalarium (27 px).** A clear glass dome on `glass` (3 for a highlight streak down the
upper left, 2 base, 1 for the form shadow, a reflected light column, darker at its foot). The
blue crystal inside is outlined in its own darkest step (`azure` 1), not the timber line, so it
reads through the glass: a pointed prism with a lit facet left (`azure` 4) and a shaded facet
right. The iron base has a lit top edge and a highlight cluster, a small blue gem set in its
front, a darker underside and two short legs.

Review: `art-source/build/review/ir16b3-batch3.png` (the c14 keg and the four at 8x on a light
floor, then the keg, the player and the four at 3x and 1x on grass and on a wood floor, every
sprite on its game ground shadow).

**IR16b3 fixes (2026-12-09)**, from an independent review (approved all four with fixes; the
materials already read apart at 1x), one pass in the same script; heights, ideas and feet on row
31 unchanged:

- Charcoal kiln: the dome read boxy (a flat crown and a square right shoulder). The crown narrows
  to 4 px and the shoulders step out round on both sides (4, 2, 1, 1 on the left; the chimney
  keeps its place on the right shoulder, the outline stepping out under it); the form shadow
  starts on the shoulder, not at the top.
- Furnace: the mottled stonework was busy at 8x. Fewer, larger stones in clear courses, each 3
  rows (a lit top left corner, base, a shaded bottom row) with staggered joints, one long lit
  sill stone under the hearth; the right side stays in shade with its reflected light.
- Geode crusher: the disc in a box read as a washing machine or a clock. The grindstone becomes a
  heavy wheel: its thick edge shows lower right in deeper shade, dressed furrows as shade pixels,
  the iron hub with its axle's boss on the housing's side face, and a chute from the hopper
  dropping a geode onto the wheel. The slot sits one row lower.
- Crystalarium: its base twinned the crusher's (a plain grey box, the same legs). It is now a lit
  collar under the dome over a dark iron drum (`stone` 1, lit left and round), with two bands of
  rivets, the gem in the front, a `timber` 1 underside and short round bun feet.

**Owner approved IR16b3 with its fixes, 2026-12-09:** the charcoal kiln, furnace, geode crusher
and crystalarium are finished as drawn. Next: their working loops. Batch 4 is the farm crafts in
wood, cloth, paint and glass: loom, dehydrator, recycler and preserves jar.

## Package IR16b4 (2026-12-09): tall machines batch 4, farm crafts

The last finish batch on the approved IR16a shapes, each grid drawn by hand (one character per
pixel) in `art-source/placed-machines/redraw/hand_ir16b4.py`, to the IR15c7 finish and the c14
keg lessons. Each machine has its own material key, apart from each other and from the woods
already used (honey, chestnut, barn red, dark walnut, the cask's red); all four keep the keg's
closed `timber` 0 outline. The script writes the four PNGs in `art-source/placed-machines/tall/`
and pastes only their cells into `art/placed/placed-machines-tall.png`. Silhouettes, ideas and
heights are as approved; feet on row 31.

**Built, loom (26 px).** A pale oak frame on the `siding` ramp (base 5, highlight 6, shade 4,
form shadow 3). The top beam has a lit top with a highlight cluster upper left and the warp
wound over it (`linen` 3 pixels on the beam's shaded front). Four separate pale warp threads run
from the beam to the beater over the loom's shadow (gaps `siding` 3), in the beam's shadow
(`linen` 2) for the first row, with a pointed honey shuttle (`amber` 4, `hair` 5, `amber` 3 and 2)
lying across them. The beater bar is a lit stick over the fell (the newest weft in its shadow);
under it a tall panel of woven cloth on `cloth` (4 lit, 3 base, 2 shade) with a pale woven stripe
(`linen`), and the cloth continues wound onto the cloth beam, with a darker underside row. Posts
lit on the left, the right post in shade; legs with lit outer and darker inner faces.

**Built, dehydrator (30 px).** A weathered grey-brown cabinet on the `timber` ramp (base 3,
highlight 4, shade 2, gaps and underside 1). A vented cap, a low hip lit top left and shading to
the right, with three slots; a lit eave front and its dark underside. The louvred door sits in
dark gaps under a lit top rail: close set slats, each a lit top edge over a darker face that
tips down into shadow at the hinge end, so they read angled; two dark iron hinge straps on the
left and an iron knob on the right. Under the door a drying tray is pulled out, with apricot,
apple and red slices (`wall`, `gold`, `fruit`, lit tops over shaded fronts) on its lit front
lip. The cabinet's right side in shade, a lit base rail, a darker underside, short legs.

**Built, recycler (22 px).** The approved sage paint (`sage` 3 base, 4 lit top edge and
highlight, 2 and 1 for the shade). The lever is an iron rod up the right with a round ball knob
and an iron collar where it enters the box. The wide mouth is dark (`trim` 1) under the
hood's shadow, with no framed rim, and scraps spill out over its lit chute lip: an amber bottle
(`amber` 3, 2, 1) sliding out neck first and a paper sheet (`linen` 3, 2) whose corner hangs down
the box. A darker underside, short legs.

**Built, preserves jar (26 px).** A red cloth lid puffed over the neck, tied with a pale string
(`linen`, the knot on the right), its skirt in folds. Clear glass on `glass` (a highlight streak
down the left, form shadow and reflected light down the right, darker at its foot). Judgement
call: the fruit sits in golden syrup (`gold` 2 and 3), not dark red, so three large round red
fruit (`fruit` 4 lit upper left, 3, 2) read as separate fruit at 1x rather than one red block
(the first look).
The light pine crate on `dirt` (2 base, 4 lit, `thatch` 5 seams, 1 shade, 0 underside), two
planks, short corner legs.

**IR16b4 fixes (2026-12-09)**, from an independent review (the loom and the recycler approved
with fixes for what they read as, the dehydrator and the preserves jar approved with small fixes),
one pass in the same script; heights, ideas, materials and feet on row 31 unchanged:

- Loom: the warp read as a pale panel (a chair back or a window with a curtain), because the
  gaps between the threads were transparent and the threads pale on a light floor. The gaps are
  now dark (`timber` 1), so four separate threads run the full height from the beam to the
  beater, thread, gap, thread, and a lit shuttle lies across them; it reads as a frame loom at 1x.
- Recycler: the framed dark mouth read as an old television or radio screen. The rim outline is
  gone: the mouth sits under the hood's shadow and opens onto a lit chute lip, with an amber
  bottle sliding out neck first and a paper sheet spilling over the lip, its corner hanging down
  the box, so it reads as an opening things go into. The sage box, the lever and the height stay.
- Dehydrator: flat and a bit like a bookshelf. The cap is a low hip lit top left and shading to
  the right, with a lit eave front over a dark underside; the door has visible rails and stiles
  inside dark edge gaps; every louvre is the same dark gap, lit slat edge and shaded face, with a
  tray of fruit slices seen through one gap. Still the weakest read of the four at 1x.
- Preserves jar: the fruit was busy at 8x. Three larger round fruit, staggered in the syrup.

**IR16b4 round 2 (2026-12-09)**, from a second independent review against the batch 3 bar,
one round in the same script; silhouettes, heights, materials and feet on row 31 unchanged:

- Loom: still read as a chair back with a seat cushion at 3x and 1x. The warp gaps are now a mid
  shade (`siding` 3), so pale threads lie over the loom's shadow rather than dark cage bars; the
  shuttle is a pointed honey boat; the boxed cushion is gone: the cloth is a taller woven panel
  starting at the fell under the beater, with a pale woven stripe, running onto the cloth beam.
- Dehydrator: still read as a cabinet with shelves. The door now sits in dark gaps with close
  set louvres (lit top edge over a darker face, darker at the hinge end, so they read angled),
  dark iron hinge straps and knob that show against the wood, and a drying tray pulled out under
  the door with apricot, apple and red slices, so it reads at 1x as a drying cabinet at work.
- Recycler and preserves jar: rechecked at 3x and 1x, they hold; unchanged.

Verdict: all four approved as finished game art, level with batch 3.

Review: `art-source/build/review/ir16b4-batch4.png` (the c14 keg and the four at 8x on a light
floor, then the keg, the player and the four at 3x and 1x on grass and on a wood floor, every
sprite on its game ground shadow).

## Working loops for the tall machines (owner, 2026-12-09)

The owner noted that Stardew's machines move while they work (the keg and the cask for sure).
Rulings:

- **Every tall machine gets a working loop** (owner chose this over Stardew's set, which is not
  checked): 2 to 4 frames that show what it does, for example bubbles in the keg and cask,
  smoke from the kiln, a glow in the furnace, bees at the bee house, a turning grindstone, the
  loom's beater. Idle machines stay on the still frame; the ready mark is unchanged.
- **Drawn now, per batch:** first one shape round for all 17 loops (one review sheet, like
  IR16a, one owner look); then a frame pass for the keg and batch 1, and batches 2 to 4 draw
  their still and working frames together, so each machine is finished once.
- The loop changes only a small part of the sprite (the moving bit); outline, silhouette and
  height stay those of the still frame, so the machine never jumps.
- Not built yet: the sheet cells for the frames and the renderer playing the loop while a
  machine works (`src/scenes/farm-draw.ts`, where the ready mark is drawn). Plan that
  plumbing with the frame pass.

## Package IR16w (2026-12-09): working loop shapes

One shape round for the working loops of all 17 tall machines, judged in one look before the
frame passes. `art-source/placed-machines/redraw/shapes_ir16w.py` reads each still grid from its
source (the c14 keg and batch 1 in their finished colours, the other 12 as the approved IR16a
blockouts in flat tones) as frame 0, and every other frame is a hand typed edit of the rows that
move, one character per pixel. The script asserts the rulings per frame (round 2: see below). It
writes only review images; the sheet, the tall PNGs and `src/` are
untouched. Timings are multiples of 100 ms, so all loops meet on one 2400 ms cycle.

| Machine | Frames | ms per frame | What moves | Pulse (w, h / period) | Particles |
| --- | --- | --- | --- | --- | --- |
| keg | 9 drawn in 20 px cells, played 0 1 2 3 4 5 6 7 8 4 3 2 1 0 (14, 2.8 s) | 400 200 100 100 100 200 300 400 200 100 100 100 200 300 | drawn squash, one step a frame: the top down a row, the body bulging 1 px a side, the second row, 2 px at the middle, spreading, the 1 px span lengthening, then back in reverse; the tap bead swells while squashed and falls as it rises | drawn (code pulse removed) | gold bubbles, 1 px, rise 14 px / 1200 ms, every 400 ms |
| cask | 11 drawn in 20 px cells, played 0 1 2 3 4 5 6 7 8 9 10 2 1 0 (14, 2.8 s) | as the keg | drawn squash, one step a frame as the keg: the lid down 2 px, the chime widening 1 px a side, the body bulging up to 2 px a side; bubbles cross the lid and pop while squashed | drawn (code pulse removed) | amber bubbles, 1 px, rise 12 / 1200, every 600 |
| dye-vat | 5 drawn, played 0 1 2 3 4 0 (6) | 300 | the paddle rocks from its lean to upright and back with ripples; the tub settles 1 px and rises | drawn, 1 px (code pulse removed) | dye bubbles, 1 px, rise 10 / 1000, every 600 |
| worm-bin | 10 drawn, played 0 5 0 1 2 3 3 4 4 1 6 7 8 9 8 6 (16, 3.2 s) | 200 | the lid lifts 1 px, a worm rises over the lip, looks left, looks right, ducks back; a rest with the lid up; a second worm peeks on the right; the lid settles; the bin settles 1 px on and off throughout | drawn, 1 px (code pulse removed) | none |
| bee-house | 4 | 200 | a bee walks the board to the slot; two fly round the box (each bee a body and a light wing pixel above) | none | bees, 1 px body and wing, from the slot, sway, rise 14 / 1600, every 800 |
| cheese-press | 4 | 300 | the T handle turns (foreshortens to end-on and back); thread marks run down | +2, -1 / 1200 ms | none |
| charcoal-kiln | 4 | 300 | the embers flicker | none | smoke, 2 px shrinking to 1, drifts right, rise 16 / 1600, every 800 |
| mayonnaise-machine | 4 | 200 | the plunger pumps down two rows and back; the cream swirls | +2, -1 / 800 ms | none |
| loom | 4 | 300 | the shuttle crosses the warp, the beater swings down onto the cloth | none | none |
| geode-crusher | 4 | 200 | a spoke turns round the grindstone's hub; grit in the slot | none | none |
| furnace | 4 | 300 | the fire swells to a near white core and settles | none | sparks, 1 px, rise 12 / 600, every 800 |
| dehydrator | 4 | 300 | steam wisps leave the cap, left then right | none | steam, 1 px, sway, rise 10 / 1200, every 600 |
| crystalarium | 4 | 200 | a glint on the crystal: a point, a small star, fading | none | none |
| seed-maker | 4 | 200 | the funnel jiggles right and left as a seed drops in; the tray's seeds shuffle | none | none |
| recycler | 4 | 300 | the lever pulls down two rows and springs back; scrap through the mouth | none | none |
| preserves-jar | 4 | 300 | pale bubbles rise through the fruit | +2, -2 / 1200 ms | fruit bubbles, 1 px, rise 12 / 1200, every 600 |
| oil-maker | 4 | 300 | oil beads at the spout and drips; a bubble in the flask | +2, -2 / 1200 ms | none |

Round 1 judgement calls (the plunger, lever and paddle kept still under the old silhouette
ruling) are replaced by round 2 below; the table shows round 2. The loom's beater frame is the largest edit (32 px): the bar moves
down one row over the cloth's top row, inside the frame. Particles (kiln smoke, dehydrator
steam, furnace sparks, bees) were 1 or 2 px within 2 px of the silhouette in round 1.

Review: `art-source/build/review/ir16w-loops.png` (one row per machine in two columns, the frames
at 4x on a light floor, named, with the idea and timing) and
`art-source/build/review/ir16w-loops.gif` (the player and all 17 at 3x on grass on the game's
ground shadows, each looping at its own timing).

**Owner rulings on IR16w, 2026-12-09:**

- **Moving parts may change the outline:** a plunger pumps, a lever pulls, a paddle stirs. The
  still frame keeps the approved silhouette and height; the working frames may differ where
  the part moves.
- **Stronger motion (owner's clip of the Stardew keg, look only, not committed):** there the
  working keg pulses as a whole, squashing and stretching a little, and bubbles drift up well
  above its top. Ours: **drawn frames plus a pulse.** The drawn frames keep the moving part; the
  game adds a gentle whole-sprite squash pulse, anchored at the feet, for the machines that
  bubble or churn, and particles (bubbles, smoke, steam, sparks) that may rise above the
  machine's cell. The pulse and particles are code (`src/scenes/`), so they need no extra
  frames; their sizes and timings are set per machine in the loop table.

**Round 2 (2026-12-09)**, on the rulings above, in the same script. Real moving parts: the
mayonnaise plunger pumps down two rows, the recycler lever pulls down two rows, the dye vat
paddle rocks upright, the cheese press handle foreshortens to end-on as it turns, and the seed
maker funnel jiggles a pixel each way; the loom's beater already swung. The checks now assert
only that the still frame is the approved grid, 2 to 4 frames on the 100 ms tick, and the feet
on row 31 in every frame. Each machine also has a pulse (`PULSE`: extra width and height in
whole source pixels at the peak, eased over a period, nearest-neighbour from the bottom centre)
and a particle spec (`PARTICLES`: kind, colour, size, spawn points, rise, life, interval, up to
16 px above the cell); both are what the game will do in code and the GIF previews them, with a
16 px margin above each machine. The pulse goes to the machines that bubble, ferment, churn or
press (keg, cask, dye vat, mayonnaise machine, preserves jar, oil maker, cheese press), all +1
wide and -1 tall. The kiln's smoke and the furnace's spark moved from drawn pixels to particles,
so they rise well above the top; the dehydrator keeps its drawn wisps at the cap and adds rising
steam, and the bee house keeps its drawn bees and adds bees leaving the slot. The furnace's
brighter fire was `gold` 4 on `gold` 4 in round 1 (no change); it is now a `cream` 4 core.

**Owner look at IR16w round 2, 2026-12-09:** the particles are right and the kiln smoke and
the bees read well. Changes:

- The pulse is too faint on the keg, cask, preserves jar and oil maker; the cheese press and
  the mayonnaise machine want a little more too.
- The worm bin wants more movement and a pulse.
- The bees may be a little bigger (the owner is unsure; try it).
- **Art first, then animation:** the loops of the 12 unfinished machines are hard to judge on
  blockouts, so batches 2 to 4 finish their still frames first and get their loops after the
  owner approves the stills. The loops for the keg and batch 1 go ahead now.

**Round 3 (2026-12-09)**, on the owner's look above, in the same script. The pulse is stronger
on the keg, cask, preserves jar and oil maker (+2 wide, -2 tall at the peak, eased over 1200 ms,
bottom anchored: it reads as breathing, the steps come one pixel at a time), and in between on
the cheese press and the mayonnaise machine (+2 wide, -1 tall; the mayonnaise pulse still peaks
with the plunger's lowest point). The worm bin's lid lifts 1 px on a dark gap while a worm
looks out, then a second worm peeks under the lip on the right, with a gentle +1, -1 pulse.
Bees are a 1 px body with a light `cream` 4 wing pixel above it, drawn and as particles. The
review keeps all 17; `art-source/build/review/ir16w-loops-batch1.gif` shows only the player, the
keg and batch 1 at 3x on grass for the owner's next look (the other 12 wait for their stills).

**Owner look at IR16w round 3, 2026-12-09:** the bees are right. The pulse on the keg and cask is
still a bit jumpy, and the worm bin reads but wants more frames. Rulings:

- **More frames, smoother pulse.** The pulse is drawn into the frames by hand (6 to 8 frames a
  loop, the squash shown by moving rows and hoops a pixel at a time, not by resampling the
  sprite), so the game plays frames only; this replaces "the pulse is code" above. Particles
  stay code.
- **Machines out of step:** each placed machine starts its loop at its own phase, and its
  speed varies a little, both fixed from its tile so they stay the same between visits. Rows of
  machines then move like living things, not in lockstep.

**Round 4 (2026-12-09)**, on the rulings above, for the keg and batch 1 only (the other 12 keep
their round 3 data and wait for their stills). The pulse is drawn into the frames: a squashed
frame drops hand chosen plain body rows (`drop`: everything above moves down a pixel, so the
top, lid and hoops come down with the body), then rows are retyped by hand where the form
widens (`post`), with no resampling. The keg and cask go down 2 px over two frames, hold
there, come back up and hold at rest (frame order `seq`); the dye vat and worm bin settle 1 px.
The moving parts ride on the squash (the tap bead, the lid bubbles, the paddle, the worms). The
code pulse is removed for these five; particles stay code. Checks: the still frame is the
approved grid, the feet stay on row 31, and between consecutive frames of a loop every
silhouette pixel lies within 1 px of the other frame's silhouette (bees and beads left out),
so nothing jumps. The bee house keeps its 4 drawn frames.

Out of step, for the later code package: each placed machine hashes its tile (tx, ty) to 32
bits, `h = (tx * 0x8DA6B343) xor (ty * 0xD8163841)`, then murmur3's finaliser (`h ^= h >> 16;
h *= 0x85EBCA6B; h ^= h >> 13; h *= 0xC2B2AE35; h ^= h >> 16`, all mod 2^32). Its phase offset
is `h mod loop_ms` (the loop's length, ms per frame times the sequence length) and its speed is
`0.9 + 0.2 * ((h >> 8) & 255) / 255`; local time is `phase + now * speed`, which picks the frame
and drives its particles. The same tile always gives the same phase and speed.
`art-source/build/review/ir16w-loops-batch1.gif` now shows a farm corner at 3x on grass with
shadows: the player, a row of 3 kegs, 2 casks, the dye vat, the worm bin and 2 bee houses, each
at its own phase and speed, over 5 s. The all-17 GIF plays everything in step and is capped
at 4.8 s.

**Owner look at IR16w round 4, 2026-12-09:** the pulse is better and the group feels organic.
Changes: the keg and cask should **bulge at the sides** as they squash (now they only get
shorter and taller), and the worm bin loop is not long enough. The keg and cask already fill
the 16 px width, so working frames sit in **18 px wide cells** (1 px spare each side) and the
body may bulge past the 16 px still width at the peak; the still frame stays 16 wide. Owner,
later the same day: in Stardew neighbouring machines overlap as they bulge, so there is no
strict size limit; a bulge may reach into the next machine's tile.

**Round 5 (2026-12-09)**, on the owner's look above, for the keg, cask and worm bin only. The
keg and cask working frames sit in **20 px wide cells**, the still frame centred in them and
unchanged. The bulge ended up **2 px a side at the peak**: one row down (frames 1 and 4) the
middle of the body widens 1 px a side (keg rows 9 to 20, cask rows 14 to 24 of the squashed
frame); two rows down (frames 2 and 3, the held peak) it widens 1 px a side over a longer span
and 2 px over the middle (keg 1 px rows 7 to 22, 2 px rows 10 to 19; cask 1 px rows 12 to 26,
2 px rows 15 to 23), tapering to no change at the top's curve and at the stand or base. A bulged
row moves its outline out and repeats whole pixels, nothing resampled: the lit edge column on the
left, and on the right the form shadow 1 px and, at 2 px, the mid tone before it 1 px, so the
reflected light stays at the edge and the shadow band does not get heavy; the hoop ends widen
with the staves. Stands and legs do not widen. The play order and timing are unchanged (0 1 2 3
4 0 0 at 200 ms). The worm bin now has 10 drawn frames played 0 5 0 1 2 3 3 4 4 1 6 7 8 9 8 6,
16 frames at 200 ms (3.2 s): a rest with the bin breathing (0 5 0), the lid lifts with a head
in the gap (1), the worm rises (2), looks left (3, held), looks right (4, held), ducks back (1),
a rest with the lid up and the gap empty (6 7), the second worm peeks on the right and rises
over the lip (8 9 8), the gap empties (6) and the lid settles back into frame 0. The 1 px settle
(a row out of the bin's body) comes and goes throughout, and no step moves the lid 2 px at once.
`check` now asserts the still frame is the approved grid centred in its cell, every row fits
the cell (16 or 20 px), the feet stay on row 31, and each frame's silhouette lies within 1 px
of the previous one (bees and beads left out); a loop may have up to 10 drawn frames and 16
played. The review PNG and both GIFs draw the wide frames centred on the machine's 16 px spot,
so in the farm corner the bulging kegs and casks reach into the gap and may overlap their
neighbours.

**Owner look at IR16w round 5, 2026-12-09:** the worm bin is approved, and the keg and cask
look better with the 2 px bulge. The owner wants more frames, so the squash is smoother and
slower: one change per frame, the height and width steps interleaved, longer holds, eased.

**Round 6 (2026-12-09)**, for the keg and cask only. Each frame changes one thing: one row down;
the body bulges 1 px a side over the middle; the second row down; 2 px at the core of the
middle (keg rows 12 to 17, cask 17 to 21 of the squashed frame); the 2 px spreading outward
(keg 10 to 19, cask 15 to 23); the 1 px span lengthening to the peak (keg 7 to 22, cask 12 to
26). The release runs the same steps in reverse. A loop may now carry per frame timings
(`durs`, one per played frame, multiples of 100 ms, 100 to 400): both play 14 frames over 2.8 s,
400 ms at rest, 200 on the first step, 100 for the middle steps, 200, 300 and 400 into and at
the peak, then 200, 100, 100, 100, 200 on the way out and 300 back at rest. The keg has 9 drawn
frames, played 0 1 2 3 4 5 6 7 8 4 3 2 1 0: the tap bead forms at the peak (6), hangs while it
holds (7) and falls on the first step out (8, the spreading shape again with the bead below the
tip). The cask has 11, played 0 1 2 3 4 5 6 7 8 9 10 2 1 0: a bubble shows at the front of the
lid once the lid is 2 rows down (3, 4), rises and swells as the bulge spreads (5, 6), pops at
the chime as the second rises at the peak's end (7), lingers on the first step out (8), and
the last steps out (9, 10) are clear. The game's frame pick and the tile phase use the loop's
total time. `check` allows up to 12 drawn and 18 played frames and asserts one timing per
played frame on the tick; the 1 px silhouette rule still holds between every pair of
consecutive frames. The module docstring now describes the current rules.

**Owner approved IR16w round 6 for the keg and batch 1, 2026-12-09:** the loops, the drawn pulse
and bulge, the particles and the out-of-step phases are kept for this art pass (a later pass
may revisit them). Next: the code package that plays them in the game.

## Package IR16w-A (2026-12-09): working loops, export and timing

Built: `shapes_ir16w.py --export` (art-source/placed-machines/redraw) writes
`art/placed/placed-machines-working.png` and `.json` for the five approved machines only (keg,
cask, dye vat, worm bin, bee house; the other 12 wait for their stills). Cells are 20 by 32, 16
to a row, `home` palette, a 16 px frame centred in its cell and the feet on row 31. Names are
`machine-<id>-work-<n>` for drawn frame n, frame 0 the still frame, so playback never switches
sheets (39 frames). `src/content/machine-loops.json` has, per machine, `frames`, `order` (the
play order), `durs` (ms per played frame, expanded to a list), `cellWidth` (20) and `particles`
(the PARTICLES spec with RGB colours; spawn points moved +2 px in x, from the 16 px spot to cell
pixels). `src/core/machineloop.ts` (pure, tested in `tests/machineloop.test.ts`) has
`tileHash(tx, ty)`, the round 4 formula with murmur3's finaliser, matching the Python
`tile_hash`; `loopPhase` is `hash mod loop_ms` and `loopSpeed` is `0.9 + 0.2 * ((hash >> 8) &
255) / 255`; `loopFrame(loop, timeMs, tx, ty)` plays from `phase + timeMs * speed` through
`order` with `durs`, and `loadMachineLoops` validates the JSON. No scene code changed; package B
wires playback and particles into the game.

## Package IR16w-B (2026-12-09): working loops in the game

Built: the keg, cask, dye vat, worm bin and bee house play their approved loops while they work.
`drawGround` and `drawWorld` still draw the 16 px still with its shadow and sort, then
`startLoop` (`src/scenes/machine-loops.ts`) swaps it to the working sheet's frame 0 (a 20 px cell
with the same bottom centre foot, so depth and position are unchanged) and lists it on
`farm.loopers`, cleared on each redraw. `FarmScene.update` sets `machine-<id>-work-<n>` from
`loopFrame` only when the frame changes, and moves a pool of rectangles per machine (`particleAt`
picks each slot's spawn and age from the loop-local time, so nothing allocates per frame; bees
sway and carry a wing pixel). Working means `machineWorking` (a job in, not done, and not a bee
house in winter) or `caskWorking` (a job in, not yet Hearthsilver) in `src/core/machineloop.ts`;
idle and finished machines keep the still and the ready mark. "Glimpse art off" or a missing
sheet leaves the still. Tested in `tests/machineloop.test.ts`. Review (a farm with a loaded keg,
cask, dye vat, worm bin and bee house working, and a finished keg still): `art-source/build/review/ir16w-ingame.png`.

**Batch 2 loops (2026-12-09)**, IR16w-b2: the working loops of the cheese press, mayonnaise
machine, seed maker and oil maker, drawn in `shapes_ir16w.py` on their approved IR16b2 grids
(imported from `hand_ir16b2.py`, so frame 0 is the finished still), to the keg's round 6 rules:
the pulse drawn into the frames (`drop` rows, a side bulge of whole repeated pixels up to 2 px a
side, 20 px cells, nothing resampled), one change a frame, eased `durs` on the 100 ms tick,
holds at rest and at the peak, the feet on row 31, and the 1 px silhouette rule between every
pair of consecutive frames. Their code pulse (`PULSE`) is removed. A bulge may now also list the
still row's columns to repeat (half to a side), for rows whose outline is inset or whose inside
should widen.

| Machine | Frames | Play order | Time | Moving parts |
| --- | --- | --- | --- | --- |
| cheese press | 11 drawn, 20 px | 0 1 2 3 4 5 6 7 8 9 10 0, ms 400 200 100 100 100 200 300 400 200 100 200 300 | 2.6 s | the T handle turns half round (full, 3/4, half, end-on as its lit end, and back) with the thread marks running; the plate presses a pixel down and the wheel loses a row, its dark top corners filling; the press settles a row (row 26 out); the posts bow 1 px, then the wheel and plate widen 2 px (2 px a side at the peak); a drop of whey shows at the wheel's foot and runs down; the plate lifts last |
| mayonnaise machine | 8 drawn, 20 px | 0 1 2 3 4 5 6 7 6 5 4 3 2 1, ms 300 200 100 100 100 100 200 300 200 100 100 100 100 200 | 2.2 s | the plunger pumps down two rows, the knob ending on the lid; the churn settles two rows (rows 23 and 22 out), interleaved; the body bulges 1 px, then 2 px over the window and hoop two, the window widening, while the cream turns; back the same way |
| seed maker | 10 drawn, 16 px | 0 to 9, ms 400 100 100 100 200 400 100 100 100 200 | 1.8 s | a shaker: the tin funnel jiggles a pixel right, the box shivers down a row (row 24 out), the funnel a pixel left, a seed shows in the slot, the tray's seeds jostle; again, and they shuffle back |
| oil maker | 11 drawn, 20 px | 0 1 2 3 4 5 6 7 8 9 10 2 1, ms 400 200 100 100 100 200 300 400 200 100 100 200 300 | 2.7 s | breathes like the keg: rows 20 then 27 out, the box bulging 1 px, then 2 px centred on the nozzle; the oil sloshes up the flask's left and right sides; the bead stretches at the nozzle, hangs bright at the peak, falls down the strap on the way out and forms again |

Particles: none for the four (spare); the whey and the oil bead are drawn, as the keg's tap
bead is, since particles only rise.

Judgement calls: the seed maker does not ferment, so it shivers a row and has no bulge (and
stays in a 16 px cell). The cheese press's bulge widens its inside (the wheel and plate) rather
than only the posts, so the squash reads as the cheese pressed flat. The handle's end-on frame
is its lit end face over an outline row, so it reads as the bar pointing at the viewer and not
as the top of the screw. The oil maker's 2 px bulge first ran down to the strap and made the
box bottom heavy; it is centred on the nozzle rows instead (2 px over 5 rows at the peak, the
underside tapering to none). The mayonnaise window widens with the churn, so the cream reads as
squeezed at the low point.

Review: `art-source/build/review/ir16w-loops-batch2.gif` (a farm corner at 3x on grass with
ground shadows: the player, 3 cheese presses, 3 mayonnaise machines, 3 oil makers and 3 seed
makers, each at its own tile phase and speed, 5 s) and
`art-source/build/review/ir16w-loops-batch2.png` (each loop's frames at 4x on a light floor,
named, with the play order and timing). Not exported yet: the `--export` list is unchanged
until the owner looks at the GIF.

**Owner look at batch 2 loops, 2026-12-09:**

- Seed maker: approved as is.
- Cheese press: no wide bulge (left to us: no side bulge at all). The posts do not bow and the
  wheel and plate do not widen; the handle turn, the plate pressing 1 px into the wheel, the
  wheel losing a row, the 1 row settle and the whey drop stay.
- Mayonnaise machine: no side bulge and the window does not widen; the plunger pumps two rows
  and the cream turns; the body settles at most 1 row, so it no longer goes round and squat.
- Oil maker: a little bulge, less than before: at most 1 px a side over the middle rows only,
  centred on the nozzle rows and tapered, never 2 px; the settle at most 1 row; the oil slosh
  and the bead stay.

**Batch 2 loops round 2 (2026-12-09)**, on the look above, in the same script; the seed maker is
untouched. Cheese press: 10 drawn frames in a 16 px cell, played 0 to 9 then 0 (400 200 100 100
200 200 300 400 200 200 300 ms, 2.6 s), the bulge frames gone; after the whey runs, the plate
lifts and the press rises. Mayonnaise machine: 6 drawn frames in a 16 px cell, played 0 1 2 3 4
5 4 3 2 1 (300 200 100 200 200 400 200 200 100 200 ms, 2.1 s), the body settling only row 23,
the cream turning at the low point. Oil maker: 9 drawn frames in a 20 px cell, played 0 to 8
then 0 (400 200 100 200 300 400 200 100 200 300 ms, 2.4 s), only row 20 out, 1 px a side over
the nozzle rows, then over six rows at the peak, tapering to none at the top and the underside;
the slosh and the bead as before. The review GIF and frames PNG are rebuilt at the same paths;
still not exported.

**Owner approved batch 2 loops round 2, 2026-12-09:** all four as drawn. Exported to the game:
`EXPORT` in `shapes_ir16w.py` now lists the nine approved machines, so
`art/placed/placed-machines-working.png` and `src/content/machine-loops.json` carry the cheese
press, mayonnaise machine, seed maker and oil maker too (74 frames; the 16 px wide frames sit
centred in the 20 px cells). The export writes JSON that Prettier reformats, so run
`npx prettier --write` on the two JSON files after each export.

**Batch 3 loops (2026-12-09)**, IR16w-b3: the working loops of the charcoal kiln, furnace,
geode crusher and crystalarium, drawn in `shapes_ir16w.py` on their approved IR16b3 grids
(imported from `hand_ir16b3.py`, so frame 0 is the finished still). Stone and iron do not
bulge, widen or settle: the script asserts that every frame keeps the still's silhouette
exactly (16 px cell, 4 to 10 drawn frames, each loop dividing the 2400 ms cycle). The motion is
in parts, light and particles; the glow stays a few bright pixels.

| Machine | Frames | Play order, ms | Time | What moves | Particles |
| --- | --- | --- | --- | --- | --- |
| charcoal kiln | 7 | 0 to 6, ms 400 300 300 300 400 300 400 | 2.4 s | the embers flicker, the hot point wandering left and back; the glow rises into the mouth and lights 3 px of clay under the sill; a spark lifts off the embers, rises a row and goes out; the embers dim and brighten again | smoke from the chimney as the table (2 px shrinking to 1, drifting right, rise 16 / 1600, every 800) |
| furnace | 7 | 0 to 6, ms 400 300 300 400 400 300 300 | 2.4 s | the fire stirs, rises, swells to a near white core (3 px, then 2) held two frames, and settles low; the sill stone under the mouth lights (2 px, then 4, then back); a spark rises in the dark of the mouth | sparks from the chimney as the table (1 px, rise 12 / 600, every 800) |
| geode crusher | 6 | 0 to 5, 200 ms each | 1.2 s | the wheel turns 60 degrees a frame (a full turn per loop): its furrow pixels step clockwise round the hub, and a dressing notch runs down its thick edge; a geode drops down the chute behind the wheel, the chute stays empty a beat while the hopper's geodes jostle, and the next one drops in; grit and the amethyst chip slide out along the output slot | none |
| crystalarium | 6 | 0 1 2 3 4 5 0 0 0, ms 400 100 100 100 300 200 400 400 400 | 2.4 s | a glint (a cream point) runs up the lit facet in three quick steps, opens into a small 5 px star at the crystal's tip while the glass beside the crystal lights faintly, fades to a point with pale arms, and the crystal rests 1.2 s | none |

Judgement calls: the crusher's furrows keep the still's light shade step, so the turn reads as
a gentle shimmer at 1x rather than a strong spoke; the edge notch is the darker mark that
carries it. The crystalarium plays its glint fast and rests long, so a row of them twinkles
rather than flashes. The kiln and furnace keep their table particles unchanged.

Review: `art-source/build/review/ir16w-loops-batch3.gif` (the player and 3 of each at 3x on
grass with ground shadows, each at its own tile phase and speed, 5 s) and
`art-source/build/review/ir16w-loops-batch3.png` (each loop's frames at 4x, named, with the
play order and timing). Not exported: `EXPORT`, `art/placed/placed-machines-working.png` and
`src/content/machine-loops.json` are unchanged until the owner looks at the GIF.

**Owner approved batch 3 loops, 2026-12-09:** all four as drawn. Exported to the game: `EXPORT`
in `shapes_ir16w.py` now lists the 13 approved machines, so
`art/placed/placed-machines-working.png` and `src/content/machine-loops.json` carry the charcoal
kiln, furnace, geode crusher and crystalarium too (100 frames), with the kiln's smoke and the
furnace's sparks. `tests/machineloop.test.ts` lists the 13.

**Batch 4 loops (2026-12-09)**, IR16w-b4: the working loops of the loom, dehydrator, recycler
and preserves jar, drawn in `shapes_ir16w.py` on their approved IR16b4 grids (imported from
`hand_ir16b4.py`, so frame 0 is the finished still), to the owner's loop lesson: none of the
four ferments or breathes, so nothing bulges or widens. The script asserts per frame that the
loom, the dehydrator and the jar keep the still's silhouette exactly (the dehydrator's steam
wisps above the cap aside), that outside its lever the recycler is the still or the still with
one plain row out (a 1 row jolt), that nothing jumps more than 1 px between consecutive frames,
16 px cells, 4 to 10 drawn frames, and each loop dividing the 2400 ms cycle.

| Machine | Frames | Play order, ms | Time | What moves | Particles |
| --- | --- | --- | --- | --- | --- |
| loom | 8 | 0 to 7, ms 400 200 200 300 200 400 300 400 | 2.4 s | the shuttle slides right across the warp and out behind the post, trailing the new red weft through the shed; the beater swings down a row onto the cloth (the fell in its shadow), beating the weft in, and back; the shuttle is thrown back from the right; the cloth keeps its length (IR16w-b4 review) | none |
| dehydrator | 8 | 0 to 7, 300 ms each | 2.4 s | steam wisps (2 px, thinning to a light puff) leave the cap's left vent, then the right, then the middle; with each puff a warm amber glow climbs the louvres' faces from the tray towards the cap (IR16w-b4 review); for the second half the fruit's lit tops on the tray darken a step as it dries; nothing shakes | steam as the table (1 px, sway, rise 10 / 1200, every 600) |
| recycler | 5 | 0 1 2 3 2 4 0, ms 400 300 300 300 300 400 400 | 2.4 s | the lever pumps down a row, then two (the knob pressed onto the box's top, the outline unbroken), the box jolts a row and rises, the lever springs back; with the pull the bottle is drawn up the mouth and the paper lifts, then the bottle slides out again and the paper's corner swings | none |
| preserves jar | 8 | 0 to 7, 300 ms each | 2.4 s | a pale bubble rises slowly up the syrup between the fruit, a second from the lower left; the lowest fruit bobs up 1 px for three frames and settles; the cloth lid's light spreads a pixel as it puffs; the glass never moves | none |

Judgement calls: the jar's code pulse and its bubble particles above the lid are removed (no
bulge, and the cloth lid is closed, so its bubbles stay in the syrup, drawn); `PULSE` is now
empty. The jar's lid puffs in its light only, not its outline, so the glass and lid keep the
silhouette exactly. The dehydrator's fruit darkens and resets each loop rather than drying
for good, kept to one step on the lit tops so it reads as warmth, not a flicker. The loom's
cloth keeps its length; the new weft shows in the shed and vanishes at the beat (IR16w-b4
review; first drawn as the cloth growing a row and resetting, which stepped at 1x).

Review: `art-source/build/review/ir16w-loops-batch4.gif` (the player and 3 of each at 3x on
grass with ground shadows, each at its own tile phase and speed, 5 s) and
`art-source/build/review/ir16w-loops-batch4.png` (each loop's frames at 4x, named, with the
play order and timing). Not exported: `EXPORT`, `art/placed/placed-machines-working.png` and
`src/content/machine-loops.json` are unchanged until the owner looks at the GIF.

**IR16w-b4 review (2026-12-09)**, an independent look at the four loops at 1x, 3x and 8x, one
fix round:

- Loom: approve with fixes. The cloth's reset (a row longer at the beat, shorter as the shuttle
  landed) stepped at 1x; the cloth now keeps its length and the new red weft trails the shuttle
  through the shed (frames 1 to 3) and is beaten in at frame 4. The frame is unchanged.
- Dehydrator: approve with fixes. It read only by its 1 px wisps; a warm amber glow now climbs
  the louvres' faces with each puff (row 16, 14, then 12 and 10, fainter as it rises), inside
  the silhouette, so it reads at 1x without shaking. Wisps and fruit darkening kept.
- Recycler: approve with fixes. At the lever's low point the knob's iron replaced two pixels of
  the box's top outline; the outline now stays whole and the knob sits pressed onto it. The pump
  and jolt read at 1x.
- Preserves jar: approve. The bubbles and the 1 px bob read at 1x; no pulse, no bubbles above
  the lid, the glass and lid exact.

**Owner approved batch 4 loops with the review fixes, 2026-12-09:** all four as drawn. Exported
to the game: `EXPORT` in `shapes_ir16w.py` now lists all 17 tall machines, so
`art/placed/placed-machines-working.png` and `src/content/machine-loops.json` carry the loom,
dehydrator, recycler and preserves jar too (129 frames). `tests/machineloop.test.ts` lists the
17. Every tall machine now has its finished still and its working loop.

## Package ID1 (2026-12-10): decor shapes

A quick shape round before any finish work, in the IR16a method: the 25 standing decor pieces
of `art/placed/placed-decor.json` as blockouts in one sheet, judged in one look. Each is a hand
drawn character grid (one character per pixel, no scripted shapes) in
`art-source/decor/shapes_id1.py`, with a closed `timber` 0 outline and three flat tones per
material (light, mid, dark), light from the top left, and no texture, seams or highlights yet.
The stone chests and the dark doghouse and cat tree are the same grids in another material. The
script writes only the review image; `art/placed/placed-decor.png` and its json keep the
placeholders until the finish passes. The flat pieces (bombs, fertilizers, floors, wallpapers,
artifact spot, mine ladder) are not in this round.

References: screenshots from the owner of the Stardew decor beside the farmer (look only, not
committed, nothing copied, sampled or traced, ADR 0002). Heights were measured against the
farmer and scaled to our 31 px player; feet on the bottom row. One tile pieces stand in a 16x32
cell, the bird house in 16x48 (the owner picked the tall post), and the 2x2 doghouses and cat
trees in 32x32 (they keep their 2x2 footprint; the art is narrower than 32). The keepsake lantern, the hollow lantern and the gourd lantern are our own.

| Piece | Height (px) | Idea |
| --- | --- | --- |
| light-torch | 11 | short stick with an iron collar and a flame |
| light-campfire | 12 | ring of stones, crossed logs, a flame (16 wide) |
| light-wood-brazier | 24 | deep wooden bowl of fire with a hoop, on a post and a round foot |
| light-stone-brazier | 24 | deep stone bowl of fire on a thick stem and a stepped foot |
| light-wood-lamp-post | 32 | honey wood post, a lantern under a wooden cap |
| light-iron-lamp-post | 32 | dark iron post with collars, a lantern under a pointed cap |
| light-lightning-rod | 30 | spike and three stacked grey green balls on a rod, a wooden stand |
| light-gourd-lantern | 14 | squat carved gourd (16 wide), a glowing face, a curled stem |
| chest-chest, chest-stone-chest | 17 | box with a rounded lid, two bands, a brass lock |
| chest-big-chest, chest-big-stone-chest | 21 | taller box with a domed lid |
| chest-open-chest, chest-open-stone-chest | 21 | lid tilted back behind the box, its lighter inner face (rim and panel), a dark inside |
| chest-open-big-chest, chest-open-big-stone-chest | 25 | the same for the big chest |
| farmdecor-gravestone | 25 | pale slab, rounded corners, engraved dashes, a darker right edge, a sunk base |
| farmdecor-ornamental-hay-bale | 22 | three upright straw bundles (vertical strands), two bands, a low board |
| farmdecor-bird-house | 43 | wooden box under a clay roof, a round hole, a tall dark post and a foot |
| farmdecor-doghouse | 26 | clay tile roof (side gable) over plank walls, a dark arched door (28 wide) |
| farmdecor-dark-doghouse | 26 | the same in grey brown wood under a slate roof |
| farmdecor-cat-tree | 31 | two thick (3 px) cream carpet pads on posts, a toy on a string, a cubby with a round hole (28 wide) |
| farmdecor-dark-cat-tree | 31 | the same in grey brown wood and grey carpet |
| farmdecor-keepsake-lantern | 20 | own take: a glowing paper lantern with red caps hung from a wooden crook |
| farmdecor-hollow-lantern | 20 | own take: a hollowed log with a moon and a star cut out, a lid and an iron bail handle |

Review: `art-source/build/review/id1-shapes.png` (three rows at 4x on a light floor, lights,
chests and farm decor, each named, with the c14 keg and the player at the start of each row;
then all 25, the keg and the player at 1x on grass and on a wood floor; the game's ground shadow
under every standing sprite).

Owner look 2026-12-10: approved except doghouse and cat tree too big; fix round as above. The
owner approved the own takes (keepsake lantern, hollow lantern, doghouse roof, gourd lantern).
The fix round: the doghouses and cat trees went from 32x48 (47 and 48 px) to 32x32 (26 and
31 px, 28 wide), the open chests got a lid tilted back with a lighter inner face and a three
row dark inside, the hay bale became upright straw bundles, the cat tree pads 3 px thick, and
the wood brazier a deeper bowl.

## Package ID2 (2026-12-10): standing decor plumbing

Code and sheets only, in the IR15b1 style; the finish art comes later. Owner rulings: standing
decor is drawn at its own height from the footprint's bottom centre, rising above its tile and
sorting by its row like the tall machines.

- **Sheet split:** `art/placed/placed-decor.png` and `.json` (37 cells) became four sheets, every
  cell name unchanged. `placed-decor` keeps the 12 flat cells (artifact spot, 2 floors, 2
  wallpapers, 3 fertilizers, 3 bombs, mine ladder) at 16 by 16, pixels unchanged.
  `placed-decor-tall` holds the 20 one tile standing pieces (8 chests, the lights, the gourd and
  keepsake and hollow lanterns, gravestone, hay bale) at 16 by 32. `placed-decor-bird` is the
  bird house alone at 16 by 48. `placed-decor-wide` holds the doghouse, dark doghouse, cat tree
  and dark cat tree at 32 by 32 (still a 2 by 2 footprint).
- **Placeholder art:** the ID1 shapes, written by `art-source/decor/place_id1.py` (the grids in
  `shapes_id1.py` are untouched). Each piece is also saved to `art-source/decor/tall/<name>.png`.
  They stand until the finish batches.
- **World:** chests (and the camp chest) and lights already stood from the tile's bottom centre,
  so the taller picture rises. A 2 by 2 decoration is now one picture at the footprint's bottom
  centre, sorted by its bottom row, instead of one copy per covered tile. The ready mark over a
  lightning rod is lifted 16 px like the machines' (`readyMark`).
- **Slots:** the pack, toolbar, chest and gallery already size icons with `fitIcon`, so the tall
  and wide pictures fit their slots whole. The placement ghost is a footprint, with no art.

## Package ID3 (2026-12-10): decor batch 1, fire pieces

The first decor finish batch on the approved ID1 shapes, each grid drawn by hand (one character
per pixel) in `art-source/decor/hand_id3.py`, to the IR15c7 finish and the c14 keg lessons. The
script writes the four PNGs in `art-source/decor/tall/` and pastes only their cells into
`art/placed/placed-decor-tall.png`. Ideas and heights are as approved (torch 11, campfire 12,
both braziers 24); feet on row 31. The fire is a static still.

**Built, the fire (shared look).** Real flame shapes: one tall middle tongue with a lick on each
side at different heights, the colours nested from the outside in (`cloth` 3 at the tips, `wall`
3, 4 and 5, `bloom` 2, and a 2 to 3 px `gold` 4 core low in the flame where it leaves the cup or
bowl). Judgement call: the fire has no `timber` outline; its outer edge is its own deepest warm
step, so it reads as light, not as a solid. On the braziers the fire rises from a mouth narrower
than the bowl (8 px at the rim, 10 at its widest), with the back rim's ends and the dark inside
(`trim` 2) showing at each side, so the bowl reads as a bowl of fire and the fire no longer reads
as a crown or a lampshade.

**Built, torch (11 px).** A 5 row flame in an iron cup (`stone` 3 one lit pixel, `stone` 2 line,
`stone` 1 on the dark right), on a 2 px honey stick (`hair` 5 lit, `amber` 2 shade, `amber` 1 at
the foot).

**Built, campfire (12 px, 16 wide).** Two logs in the cask's dark wood (`hair` 4 lit upper face,
`hair` 3, `hair` 2 in shade), crossing as an X with the crossing hidden in the fire, fire light
(`wall` 2) on their inner ends and charred wood (`trim` 2). A front ring of four stones in grey
fieldstone on `wool` (the furnace's stone, so stone never reads as the iron): 5 lit, 4 base, 3
shade, 2 form shadow.

**Built, wood brazier (24 px).** Judgement call: the bowl and post are the cask's dark, fire
darkened wood (base `hair` 3, `hair` 2 shade, `amber` 1 seams, `amber` 0 form shadow and underside,
`hair` 4 highlights) instead of the ID1 honey, so the bowl stands apart from the fire. The lit rim
band, one iron hoop with a flat 6 px middle stepping down at the sides, a 2 px form shadow and 1 px
reflected light, a darker underside row. Judgement call: the 2 px stem became a 4 px squared post
(lit face, shaded face), so the piece reads as a stand, not a goblet; the round foot is as
approved.

**Built, stone brazier (24 px).** Fieldstone on `wool`. A 16 px lip with a lit top edge, its face
in front of the bowl and a shadow row under it, a 2 px highlight on the bowl's upper left, a 2 px
form shadow and 1 px reflected light, a darker underside row; the stem in the bowl's shadow at
its top, then the stepped foot.

Review: `art-source/build/review/id3-batch1.png` (the c14 keg, the player and the four at 8x on a
light floor, then at 3x, then at 1x on grass and on a wood floor; every sprite on the game's
ground shadow).

**ID3 fixes (2026-12-10)**, from one strict self review against the keg bar and the style key,
one pass in the same script:

- Torch: the flame drops a row so the stick shows three rows; the cup's 4 px lit iron row became
  one lit pixel, the `stone` 2 line and dark iron on the right (it read as a white band).
- Campfire: the stones lose their 2 px top left highlights (one lit pixel each) and darken to
  the right as one ring, so they no longer read as four pillowed tiles.
- Stone brazier: the lip's 6 px highlight cluster became a lit top edge and a 2 px cluster on the
  bowl; the lip gained a face and a shadow row under it, so the flat grey bowl has a moulding.

**ID3b review and fixes (2026-12-10)**, an independent strict review at 8x, 3x and 1x against
the keg bar, two look and fix cycles in `hand_id3.py`:

- Fire (all four): the flames read as symmetric spiky crowns. Each fire is now asymmetric: one
  main tongue leaning right, one or two shorter licks at different heights, red only on one or
  two tips, the `gold` 4 core low and left of centre. The braziers have their own fires
  (`FIRE_WOOD`, `FIRE_STONE`), one family, not copies; the wood brazier's right side is one
  smooth slope (second cycle).
- Torch: verdict good apart from the flame; only the flame changed.
- Campfire: the V of log tops read as antlers. Now two logs pointing at the viewer, each ending
  in a round cut end (lit end grain top left, ringed in outline), the right end higher, the fire
  rising between them. The stones have rounded (stepped) tops, four different widths and
  heights, embers showing in the gaps, still a low front ring.
- Wood brazier: verdict good; only its fire changed.
- Stone brazier: read as a bird bath. Now a deep straight sided fieldstone bowl with two faint
  seams (one shade step), a short 8 px pedestal and a wide 14 px stepped base, so the mass sits
  low; the base is narrower than the bowl so it does not read as an hourglass. Height stays 24.

## Package ID4a (2026-12-10): fire loops

The owner approved decor batch 1 (torch, campfire, wood brazier, stone brazier) and ruled: "Fire
needs animation." These lights burn all the time (`onlyAtNight: false`), so their loops always
play. They reuse the machine working loop system (IR16w-A and IR16w-B): the same sheet layout,
the same loop table format, the same tile hash phase and speed in `src/core/machineloop.ts`.

Built: `art-source/decor/hand_id4.py` imports the approved still grids from `hand_id3.py` as
frame 0 and types each other frame by hand as whole cell rows that replace the still's rows. The
script asserts per frame: only flame pixels (`R # & % Y @`) change, plus charred wood flaring to
an ember on the campfire; no tongue rises more than 2 rows above the still's top; no flame pixel
floats (8 neighbour); no frame repeats; frame 0 equals the still. Tongues sway and change height
by 1 to 2 px, licks appear and vanish, the core slides a pixel, red tips come and go, and no
frame goes back to a symmetric crown (ID3b).

| Piece | Frames | Play order | ms per played frame | Loop | Sparks |
| --- | --- | --- | --- | --- | --- |
| torch | 5 | 0 1 4 3 2 3 | 120 90 140 80 110 100 | 640 ms | none |
| campfire | 6 | 0 3 1 5 2 4 1 | 130 90 110 80 150 100 90 | 750 ms | one every 700 ms |
| wood brazier | 5 | 0 2 4 3 1 3 | 110 140 90 120 80 130 | 670 ms | one every 900 ms |
| stone brazier | 5 | 0 4 2 3 1 2 | 140 80 120 100 90 160 | 690 ms | one every 1100 ms |

Frames per piece: the torch leans and stretches, ducks with a low left lick, swings to the
middle, flicks tall and thin; the campfire stretches with a lick peeling right, ducks with the
core sliding right, leans hard over the right log, breathes low with the embers flaring, flicks
up with licks both sides; the wood brazier sways left and tall, goes short and leans right with a
low dark stub on the left, leans further right with one red tip, settles low and broad; the stone brazier
stretches with the right lick leaning out, hands over to the right lick, leans so the two
tongues touch, settles low. Timing is fast and uneven (80 to 160 ms, no two pieces share an
order or a loop length), so it reads as fire, not a pulse; the tile hash adds each placed
piece's own phase and speed. Sparks: `kind` "spark", 1 px, `wall` 5, rising 10 px over 500 ms,
from two points just above the flame; none on the torch.

Files: `art/placed/placed-decor-working.png` and `.json` (16x32 cells, 16 to a row, `home`
palette, names `light-<id>-work-<n>`, frame 0 the still, 21 frames) and
`src/content/decor-loops.json` (the `machine-loops.json` format, `cellWidth` 16), written by
`python3 art-source/decor/hand_id4.py --export`. Tested in `tests/machineloop.test.ts`: the
file passes `loadMachineLoops` and its frames match the sheet's names. Not wired into the game;
ID4b does that (the sheet key is `light-<id>-work-<n>`, not `workKey`'s `machine-` prefix).

Review (`--review`): `art-source/build/review/id4-fire.gif` (the four at 4x beside the player on
a light floor, each on its own tile phase at real timing, and a 1x strip on grass) and
`art-source/build/review/id4-fire-frames.png` (every frame at 8x, one row per piece). One fix
pass after the 8x look: three frames still read as crowns (two or three tips at one height: the
torch's frame 2, the campfire's frame 2, the wood brazier's frame 2); each now has one tip lower
than the other.

**ID4a review (2026-12-10)**, an independent strict review stepping through each loop in play order
(text strips of the flame rows, the 8x frame sheet), two look and fix cycles in `hand_id4.py`. Frame
0 is still the approved still in every piece; only flame pixels move (the asserts hold); timing
stays 80 to 160 ms; the sparks are 1 px gold and read at 1x as a brief twinkle.

- Wood brazier: most frames still read as crowns, a separate 1 px red dot on two or three peaks
  across the top (frames 1, 2 and 3). Now each frame has one red tip, on the main tongue; the side
  licks end in the deep warm step (`#`) and sit low; frame 4 (low and broad) gained a small dark
  lick on the right so it is no longer a symmetric dome, and its red tip sits on a dark pixel. Play
  order 0 2 4 3 1 3 (was 0 2 4 1 3 1), so the top no longer jumps three rows from frame 4 to 1.
- Stone brazier: the same crown read in frames 2 and 3 (red on the far left, the middle and the
  right lick). Now one red tip per frame, the right lick dark except in frame 2, where it takes
  over from the ducked main tongue; the left stub is gone from frame 2.
- Campfire: good apart from frame 5, which had three red tips (both licks and the tongue); the
  left lick is now dark.
- Torch: good apart from frame 2, where the left lick and the tongue showed two red tips side by
  side (a small crown); the lick is now dark.

## Package ID4b (2026-12-10): fire loops in the game

The four fire lights now animate wherever they are placed. `src/content/decor-loops.json` is loaded
beside `machine-loops.json` in `src/scenes/machine-loops.ts` through the same
`loadMachineLoops` validator, and the one `startLoop` and `updateLoops` code plays both: same
tile hash phase and speed, same pooled particles (the sparks). `startLoop` takes a `light` flag
that picks the light table and the new pure key helper `lightWorkKey` (`light-<id>-work-<n>`) in
`src/core/machineloop.ts`; `workKey` is unchanged.

In `farm-draw.ts` every placed non-decor light calls `startLoop(..., true)`. It does nothing for
lights without a loop (lamp posts, rod, gourd lantern), which keep their still, and when the
sheet is missing or "Glimpse art off" is set. Placed lights are drawn only on this path (the
`lightKey` use in `art.ts` is the item icon lookup), so every map that places lights is covered.
Tested in `tests/machineloop.test.ts`: the key helper, and every id in `decor-loops.json` is a
placeable light.

**Owner look on the fire loops (2026-12-10):** the movement is approved; "maybe a tad fast". `hand_id4.py` now holds every frame 1.3 times longer (`SLOW`, rounded to 5 ms), so frames run about 105 to 210 ms and the loops 830 to 970 ms. The ID4a table above keeps the drawn timings.

## Package ID5 (2026-12-10): decor batch 2, lamps, rod and gourd

The second decor finish batch on the approved ID1 shapes, drawn by hand (one character per pixel)
in `art-source/decor/hand_id5.py`, which reuses the `hand_id3.py` build, paste and scene helpers.
It writes the four PNGs in `art-source/decor/tall/` and pastes only their cells into
`art/placed/placed-decor-tall.png`. Ideas and heights are as approved (both lamp posts 32, rod
30, gourd 14 and 16 wide); feet on row 31. Stills only: the light keeps characters of its own
for a later flicker (lantern glass `f g h`, lantern flame `Y @`, gourd face `y Y @`).

**Built, the light (shared look).** Glass and the face have no `timber` outline: the glass edge
is `wall` 3 (its deepest warm step), then `wall` 4 and 5, a 2 by 3 flame in `bloom` 2 leaning
right and a `gold` 4 core low and left, the batch 1 fire family.

**Built, wood lamp post (32 px).** The keg's honey wood (`hair` 5 base, `amber` 4 highlights,
`amber` 3, 2, 1 down to the form shadow). A knob on a low hipped cap: a lit upper slope, an
overhanging eave face and its dark underside; a box lantern between thick wooden corner posts
(lit left, shaded right), a tray, the post with a highlight cluster under the tray's shadow and
two grain marks, and a foot seen a little from above.

**Built, iron lamp post (32 px).** Dark iron on `silver` 1 to 3 with `silver` 4 glints: blue grey
with hard 1 px lights, so it never reads as the warm `wool` stone. A pointed cap with a brim; the
lantern is a different shape from the wood one: wide glass in a thin 1 px frame tapering to a
socket collar. Collars on the post and the stepped foot, lit top left.

**Built, lightning rod (30 px).** Three grey green balls on `silver` (3 base, 4 lit, 2 and 1 for
the shade and form shadow), each with one hard `cream` 4 glint in a small lit halo and a light
crescent gathered low right inside the shadow, so they read as glass, not peas. The stand is the
cask's dark wood (`hair` 5 to 2). Judgement call: the rod gaps between balls went from 2 rows to
1 and the balls grew taller (5, 7 and 7 rows instead of 4, 5 and 6), so they read round, not as
flat discs; the total height stays 30.

**Built, gourd lantern (14 px).** A `wall` rind (4 lit, 3 base, 2 shade and rib grooves, 1 form
shadow) with a hollow round the stem, a `crop` stem curling over to the right. The face: two
triangle eyes, a nose and a grin with two teeth, edge `wall` 5, body `bloom` 2, a 2 px `gold` 4
core in the mouth.

Review: `art-source/build/review/id5-batch2.png` (the c14 keg, the player and the four at 8x on a
light floor, then at 3x, then at 1x on grass and on a wood floor; every sprite on the game's
ground shadow).

**ID5 self review fixes (2026-12-10)**, two look and fix cycles at 8x, 3x and 1x:

- Wood lamp: the lantern's bottom outline ran a pixel past the frame.
- Rod: the balls read as grey pebbles. Each gained one hard white glint with a lit halo (in place
  of a large lit area) and the light crescent low right.
- Gourd: the lit left edge ran the full height as a flat band; it now ends above the middle.

**ID5b review and fixes (2026-12-10)**, an independent strict review at 8x, 3x and 1x against
the batch 1 and keg bar, two look and fix cycles in `hand_id5.py`:

- Wood lamp post: verdict good (clean cap, eave and tray, lit left, closed outline); unchanged.
- Iron lamp post: verdict good; blue grey iron with hard glints, never stone. The pair holds as
  a family (same height, the same glass and flame, own caps and lantern shapes); unchanged.
- Lightning rod: the balls shared the iron's `silver` ramp, so glass and iron mixed and the balls
  read as stone beads. The balls are now `sage` glass (1 to 4, the `cream` 4 glint kept); the
  spike and rod stay `silver` iron (new keys `r R k`). The plank and 1 px legs read as a toy
  bench: the stand is now a stout block wider than the big ball (a lit top, a face with a grain
  mark, two 2 px legs, a closed underside). The rod under the big ball went from 2 rows to 1;
  ball sizes and the total of 30 are kept.
- Gourd lantern: the triangle eyes and toothy grin read as a generic Halloween pumpkin. Now our
  own face: two happy arched eyes and a soft toothless smile, the core low in the middle. The
  pale face on a bright rind faded at 1x, so the rind went one `wall` step deeper (3 lit, 2 base,
  1 shade, 0 form shadow), a burnt orange that makes the glow pop. The stem now rises left of
  centre and hooks over, its tip curling onto the rind (about twice the green at 1x). The bottom
  outline was open under both corners; now closed.
- Flame and face characters unchanged: `f g h Y @` on the lamps, `y Y @` on the gourd.

## Package ID6 (2026-12-10): gentle flicker on the lamps and gourd

Owner ruling: the wood lamp post, iron lamp post and gourd lantern get a gentle flicker, slower
and smaller than the fire, only the core and the glow changing a little; the lightning rod gets no
loop. They burn all the time (`onlyAtNight: false`), so the loops always play. Built in
`art-source/decor/hand_id6.py` in the ID4a method: frame 0 is the approved ID5 still, the other
frames are hand typed rows over it. Asserts: only light pixels change and stay light (lamp `f g h
Y @`, gourd `y Y @`, so the glass and face keep their shape), at most 4 pixels per frame, the
core never vanishes, the lamp flame stays connected, no frame repeats, frame 0 equals the still,
180 to 320 ms, and no two pieces share an order or a loop length. No sparks.

| Piece | Frames | Play order | ms per played frame | Loop |
| --- | --- | --- | --- | --- |
| wood lamp post | 4 | 0 1 2 0 3 | 300 220 260 240 200 | 1220 ms |
| iron lamp post | 3 | 0 1 0 2 | 280 200 240 300 | 1020 ms |
| gourd lantern | 4 | 0 1 0 3 0 2 | 260 200 300 180 240 220 | 1400 ms |

Movement: the wood lamp's flame tip sways a pixel left, then dips a row while the glass round the
core dims a step, then the core slides right and the glass above the tip warms a step. The iron
lamp's tip sways left, then the core slides right with the glass left of the flame a step dimmer.
The gourd's core shifts left in the mouth, spreads right across it (a bright breath), and shrinks
to one pixel with the eyes a step dimmer (a dim breath). Frame 0 sits between most frames.

Export: one combined light export. `hand_id4.py` gained `loop_table`, and `export(b, loops)` now
writes whatever it is given; `hand_id6.export_all` writes the four fire loops first, then the
three new ones (32 frames). `hand_id4.py --export` and `hand_id6.py --export` both call it. The
21 fire cells, names and loop entries are identical to before (checked by diffing the cells).
In game nothing changed: ID4b's `startLoop(..., true)` already picks up the new entries.

Review (`hand_id6.py --review`): `art-source/build/review/id6-glow.gif` (the three at 4x beside
the player and the campfire at real timing, and a 1x strip on grass) and
`art-source/build/review/id6-glow-frames.png` (every frame at 8x, one row per piece).

**Owner look on batch 2 (2026-12-10):** the stills and the gentle flicker are approved as built.

## Package ID7 (2026-12-10): decor batch 3, chests

Owner ruling 2026-12-10, chest paint: a painted chest shows the paint on its body only; the bands,
the lock and the outline keep their own colours (the Stardew way, from memory, not checked). Each
chest is drawn as its normal still (unpainted) plus two layers: a pale grey body that the paint
colour tints, and a trim layer (bands, lock, outline, the dark inside of an open chest) laid on
top untinted. The game stacks the two when `colour` is set, in place of tinting the whole
picture. The stone chests are recolours of the wood grids.

**Built, materials (2026-12-10).** Hand finished (one character per pixel) in
`art-source/decor/hand_id7.py`, which reuses the `hand_id3.py` build, paste and scene helpers. It
writes `art-source/decor/tall/<key>.png`, `<key>-paint.png` and `<key>-trim.png` for the eight and
pastes only the eight still cells into `art/placed/placed-decor-tall.png` (every other cell
checked unchanged). Shapes and heights are the approved ID1 ones (17, 21, 21, 25), feet on row 31.
The chest wood is a sturdy red brown on `hair`: `amber` 3 highlight clusters, `hair` 4 lit,
`hair` 3 base, `hair` 2 shade, `hair` 1 form shadow; two steps below the keg's honey (`hair` 5
base), so a chest never reads as a barrel and the brass pops. The stone is cool grey `wool` (5
highlight, 4 lit, 3 base, 2 shade, 1 form shadow). Shared trim: `timber` 0 outline, dark iron
bands on `silver` (3 lit, 2 base, 1 at the foot), a 2 by 2 brass lock plate on `gold` (4 glint,
3, 2), the inside `timber` 1 with `trim` 1 deepest under the front rim.

**Built, the pieces.**

- Chest (17): a rounded lid with a lit top and a highlight cluster top left, its front curving
  under to the seam; the box starts in the lid's shadow, lit left edge, shade and form shadow
  right and below, one grain mark, a glint on the left band. The lock plate hangs from the seam.
- Big chest (21): the same box under a domed lid (crown, lit upper slope, darker underside), the
  bands closer in as approved, the lock plate between them.
- Open chest (21) and open big chest (25): the lid tilted back shows a lit inner rim and a clean
  wood inner panel (`amber` 3, stone `wool` 5) lighter than the box, darker toward the hinge; the
  three row dark inside; the box front's top edge lit; the lock plate one row below the rim.
- Stone chest, big stone chest, open stone chest, open big stone chest: the same four grids with
  the stone KEY.

**Built, paint layers.** By character class from the same grid: the body characters `H L P b s
f` (lid and box surfaces, the open lid's inner face included) go to the paint layer as neutral
greys (`H` 255, `P` 244, `L` 236, `b` 204, `s` 166, `f` 128), so the light and shade survive the
multiply tint and the form shadow stays a mid grey; every other character goes to the trim layer
with the still's own index. The paint layer is RGBA (the greys are not palette colours); the trim
layer is indexed like the still. Wood and stone share the same paint greys, so a painted wood and
a painted stone chest of one shape look alike in colour. Asserts: paint and trim never overlap,
their union is exactly the still's opaque pixels, trim pixels equal the still's.

**Judgement calls.** The first wood try (`hair` 4 base, `amber` 3 lit) sat too close to the keg's
orange; one step deeper gave a brown chest. The open lid's inner face first matched the lit wood
and did not read as the inside; it went one step lighter. The lock plate is 2 by 2 (no keyhole,
there is no room) and on the closed chests hangs from the seam, one row higher than the ID1
blockout. The stone grain mark reads as a small crack; kept.

Review: `art-source/build/review/id7-chests.png` (the c14 keg, the player and the eight at 8x on
a light floor, then at 3x, then at 1x on grass and on a wood floor, every sprite on the game's
ground shadow; then at 3x the wood chest and big chest painted in six colours, paint times the
colour with the trim on top, beside the same six as a whole picture tint). Painted, the bands and
lock stay iron and brass and white and near black chests keep their form; the whole tint muddies
the dark colours and tints the bands.

**ID7b review and fixes (2026-12-10).** An independent strict review at 8x, 3x and 1x against the
batch 1 and 2 bar and the c14 keg. Heights kept (17, 21, 21, 25).

- Chest: pass. The lid curve, the bands at the box's quarters and the lock plate hung from the
  seam read at every scale. Unchanged.
- Big chest: pass. The dome, the closer bands and the lock between them read. Unchanged.
- Open chest: failed (the lid read as a small box stacked on the box, the inside as a flat dark
  stripe); redrawn. The lid is the box's full width, a front lip with the band ends wrapping it,
  then its lighter inner face (`amber` 3), darker toward the hinge; the hinge line is a dark row
  with two iron hinges under the bands and the lid's corners cut in, so the silhouette waists
  where lid meets box. The lid is four rows, one shorter than the closed lid. The inside: a lit
  back rim, the back wall (`hair` 2) two rows, the floor a step darker (`hair` 1) with the left
  wall's shadow down its left side and the right inner wall lit, the deepest dark (`trim` 1)
  under the lit front rim. No contents hint: it would not stay clean at 1x.
- Open big chest: failed for the same reasons; redrawn the same way (a domed lid of six rows,
  one shorter than the closed dome, hinges under the bands).
- Stone chest, big stone chest: pass on material (cool grey against the red brown wood at 1x;
  the iron bands are quieter on stone but still read at 3x). The grain mark read as a crack:
  dropped on stone (a `g` grain character that is the base on stone).
- Open stone chest, open big stone chest: redrawn with the wood grids; inner face `wool` 5, back
  wall `wool` 2, floor `wool` 1.
- The set: the eight share the outline, bands, lock and lighting, and open and closed pairs now
  match in width and box height.

Paint: the back inner wall joins the body (paint grey 100, under the form shadow's 128), so a
painted open chest's inside takes the colour; left as trim it showed a red stripe inside a blue
or green chest. The floor and the deepest dark stay trim, as ruled. The review adds a fourth row:
the four open chests painted in the six colours. Asserts pass; only chest cells of
`placed-decor-tall.png` changed (the wood chest and big chest are pixel identical).

**Owner look on ID7 (2026-12-10): redraw as upright chests.** The owner's Stardew screenshot of
a room of chests (`docs/reference/stardew/decor/chests-room.png`, git ignored, look only) shows
chests and tall chests as upright boxes seen from above at an angle: the lid's top face takes the
upper part, bands run the full height, the lock sits in the middle of the front. Ours read as
squat front-view treasure chests. Measured against the farmer and scaled to our 31 px player:
the chest is about 20 px tall and 14 wide, the big chest about 24 tall and 15 wide (a fuller,
rounded lid and small feet). The open chests become the same boxes with the lid raised up
behind and a dark inside. Stone chests stay recolours; the paint and trim layers stay.

**ID7c upright redraw (2026-12-10).** The four grids in `art-source/decor/hand_id7.py` redrawn
after the owner's ruling, measured against the reference beside the farmer and scaled to our 31
px player. Materials, paint and trim layers, asserts and the paste kept.

- Sizes: chest 20 tall and 14 wide, big chest 24 tall and 15 wide, open chest 24, open big chest
  28 (the open box matches the closed one row for row; the raised lid adds its height above).
- Chest: an upright box; the lid's top face takes rows 12 to 20 (lit, a highlight cluster top
  left, the base creeping in from the front right), then two rows of lid front and the seam. Two
  iron bands, two columns each, run the full height, lit on the lid and base on the box. The lock
  is a 4 by 3 brass plate with a 2 px keyhole, centred, hung from the seam.
- Big chest: the same box with a fuller rounded lid (a 7 px crown, corners stepping out over
  three rows) and two small feet at the corners on row 31; a 5 by 3 lock with a 1 px keyhole two
  rows tall.
- Open chest and open big chest: the box front and lock exactly as closed; above it the front
  rim lit with the band tops, a near black void three rows deep with the right inner wall one
  step out of it, one row of dark back wall, the lit back rim, a hinge row with the lid's corners
  cut in and two iron hinges, then the raised lid: its inner face in shade (`hair` 2, darker to
  `hair` 1 at the hinge) framed by a lit left edge and a lit rim where the bands wrap over.
- Stone chests: the same four grids in the stone KEY.
- Judgement calls: the open lid's inner face is now dark, not the lighter wood of ID7b; a light
  inner face read as a second closed lid at 1x, the dark face with a lit rim reads as open, as
  in the reference. The void is `trim` 0 on wood and `silver` 0 on stone (the wood's maroon read
  as a red stripe in a grey chest); the floor and its left wall shadow are gone, too small to
  read. The big chest is 15 wide, one column right of centre (an odd width in a 16 px cell). The
  `P` inner face character is dropped (the inner face uses the body tones `s` and `f`, so it
  still takes the paint). Two look and fix cycles against the reference crops in scratch.

Review: `art-source/build/review/id7-chests.png` (same layout and painted rows as ID7). Asserts
pass; only the eight chest cells of `placed-decor-tall.png` changed against HEAD.

**Owner ask (2026-12-10): a lid opening animation.** After the ID7c redraw the owner asked for
another strict review and to see the lid open: frames between the closed and the open still for
each chest, shown as a review animation, played in game when a chest is opened (and backwards
when it closes) in the wiring package.

**ID7d review and lid frames (2026-12-10).** A strict independent review of the ID7c upright
chests at 8x, 3x and 1x against the reference crops (`chests-room.png`, `open-chest-mine.png`,
look only) and the c14 keg, then the lid opening frames the owner asked for.

- Chest and big chest: pass. Upright beside the player, the lid's top face takes the upper part,
  the bands run the full height, the lock hangs mid front from the seam; closed outline.
- Open chest and open big chest: pass. The raised lid's dark inner face with its lit rim and the
  near black void over the lit front rim read as open at every scale. Fix: the open big chest's
  grain mark sat one row above the closed big chest's; moved down, so the box matches row for row.
- Stone chests (all four): pass. Cool grey against the red brown wood at 1x.
- Bands, all eight: changed. The light blue grey (`silver` 3 and 2) read as pale steel; one
  step darker (`silver` 2 lit, 1 base, 0 at the foot) reads as dark iron on both wood and stone,
  as in the reference, and frames the stone chest better. Painted, the bands stay darker than
  every paint colour; on the near black paint they sink, but the outline keeps the form.
- Painted rows: pass, unchanged.

Lid frames, in `art-source/decor/hand_id7.py` (`CHEST_LID`, `BIG_CHEST_LID`, `LIDS`): three
hand drawn in-betweens per chest, shared by wood and stone, so four animations (chest, big
chest, stone chest, big stone chest), each five frames: the closed still, 1 the front lifts
over a one row dark slit above the lit front rim (top face one row shorter), 2 the lid tilted
back (top face four rows, front one row) over the back inner wall and the void, 3 past upright,
the inner face one row short of the open still, then the open still. The height grows one row a
frame (chest 20 to 24, big chest 24 to 28). The box below the seam never moves (asserted); the
row under the seam keeps the lid's shadow in frame 1 and is the open still's after. Frame 0 and
the last are asserted equal to the stills; each frame has paint and trim layers by the same
character class rule and asserts.

Timing: 70 ms per in-between, the stills held; closing plays 3, 2, 1 backwards. A whole open
takes 210 ms.

Export: `art-source/decor/tall/<key>-lid-<n>.png` with `-paint` and `-trim`, `<key>` the closed
still's (`chest-chest`, `chest-big-chest`, `chest-stone-chest`, `chest-big-stone-chest`), n 1
to 3. Not added to `placed-decor-tall.png`: new cells need the sheet json and the cell count in
`tests/artsheets.test.ts` to grow, left to the wiring package. Planned cell names there:
`chest-lid-<id>-<n>`, `chest-lid-<id>-<n>-paint`, `chest-lid-<id>-<n>-trim`, and
`chest-<id>-paint`, `chest-<id>-trim`, `chest-open-<id>-paint`, `chest-open-<id>-trim` for the
stills. Only the eight chest cells of the sheet changed (the darker bands).

Review: `art-source/build/review/id7-lid.gif` (the four at 4x beside the player opening, held
open 800 ms, closing, held closed 800 ms, at real timing; a second row of the wood chest and big
chest painted blue and white) and `art-source/build/review/id7-lid-frames.png` (every frame at
8x, one row per chest); `id7-chests.png` regenerated.

**Owner look on ID7d (2026-12-10):**

- **A slower lid.** More in-between frames so the lid opens more slowly (about half a second
  to open), closing the same frames backwards.
- **Stone looks like stone when painted.** Painted, the stone chests read the same as the wood
  ones, because they share the grids. The stone chests get a look of their own: masonry in the
  body that survives the paint (the paint layer keeps the block seams and texture as grey
  steps), and their own trim and feet, as the reference's stone chest has (own drawing, nothing
  copied).

**ID7e own stone look and slower lid (2026-12-10).** Both owner asks from the ID7d look, in
`art-source/decor/hand_id7.py`, plus the owner's mid-package note to look at the stone's shape.

- Stone shape: the two stone chests and their open stills have their own grids
  (`STONE_CHEST`, `BIG_STONE_CHEST`, `OPEN_STONE_CHEST`, `OPEN_BIG_STONE_CHEST`): a squared
  block, flat top and square corners, straight sides, no rounded lid or dome. Sizes kept (20 x
  14 and 24 x 15, open 24 and 28), lock in the middle front, feet on row 31.
- Stone texture: the lid is pale cut slabs (`wool` 4, lit `wool` 5) with a seam across and
  staggered upright seams (`m`, `wool` 3) and one chipped stone; the box below the seam is rough
  rubble (`wool` 3 base, `c` chips `wool` 2, `p` pale flecks `wool` 4); a dark plinth (`wool` 1)
  at the foot. The open slab's underside is shaded (`wool` 2 and 1) with its seams in the darker
  step. `m`, `c` and `p` are body characters with their own paint greys (190, 150, 230 beside
  the lit 236 and base 204), so the slabs and rubble stay as grey steps under every paint colour.
- Stone trim: no iron bands. Brass corner caps on the lid's top corners, the slab's front
  ends, the hinge line and the open front rim; stubby feet at the corners under the plinth,
  brass capped; the brass lock as wood. Wood chests unchanged.
- Lid frames: six in-betweens per chest (`CHEST_LID`, `BIG_CHEST_LID`, `STONE_LID`,
  `BIG_STONE_LID`), stone on its own grids: 1 the front lifts over a slit, 2 tilted back over
  the back wall and the void, 3 nearly upright (top face two rows and the front), 4 edge-on (the
  lid swings through pointing at the viewer: only the lit rim and the front, the box's back rim
  showing), 5 past upright with the inner face one row, 6 the inner face one row short of open.
  ID7d frames 1, 2 and 3 are the new 1, 2 and 6. The sprite top per frame (chest, closed to
  open): 12, 11, 10, 11, 13, 11, 9, 8; big chest 8, 7, 6, 7, 9, 7, 5, 4; big stone 8, 7, 6, 7,
  10, 7, 5, 4. The assert on a top that only rises is replaced by steps of at most three rows and
  no two frames alike; frame 0 and the last equal the stills, the box below the seam never moves,
  and every frame has paint and trim layers by the same rule and asserts.
- Timing: 85 ms per in-between, the lid opens in 510 ms; the stills held; closing plays 6 to 1.
- Export: `art-source/decor/tall/<key>-lid-<n>.png` with `-paint` and `-trim`, n 1 to 6 (no old
  file to delete: 1 to 3 are rewritten). Planned cell names unchanged (`chest-lid-<id>-<n>`, n
  now 1 to 6). Only the four stone cells of `placed-decor-tall.png` changed against HEAD.
- Judgement calls: the edge-on frame is the shortest, so the lid dips and rises again, as a lid
  hinged at the back looks from above when it points at the viewer; a tall edge-on lid would
  read as a third face. The stone keeps the shared outline and `wool` family (passed in ID7d);
  brass on both stone chests (the owner's note asked for metal caps on the big one). One look
  cycle at 8x, 3x and 1x passed: painted side by side, the squared outline, slab seams, rubble
  and brass feet tell stone from wood in all six colours.

Review: `art-source/build/review/id7-chests.png` (a new last row: wood chest, stone chest, big
chest, big stone chest painted in each of the six colours), `id7-lid.gif` (the painted row now
the four in blue then in white) and `id7-lid-frames.png` (eight frames a row).

**Owner look on ID7e (2026-12-10):** the stone look is approved ("reads great"), and the lid
speed is good. The motion must be one smooth swing: today it reads as a two step process (the
outline rises, dips at the edge-on frame, then rises again, and the wood back rim pops in).

**ID7f one smooth swing (2026-12-10).** The owner's ask from the ID7e look, in
`art-source/decor/hand_id7.py`: the six in-betweens of all four lids redrawn so the opening reads
as one swing. Stills, stone look and sheet unchanged.

- Method: the frames are no longer hand grids. One plan (`swing`, `SWING_*`) builds every
  in-between from the two stills' own rows, top to bottom: the lid's far edge, the lit top face
  (evenly picked rows, the darkest kept last as the face turns from the light), the front band,
  the inner face in shade (the open still's rows, growing up from the hinge), the lid's lower
  edge, then the opening and the box.
- Per frame: 1 the lid lifts a row over the box's lit front rim; 2 the first void row, the top
  face shorter; 3 the box front loses the lid's shadow; 4 the lower edge turns into the hinge
  line (the big chest's crown takes its open shape here); 5 the void reaches three rows; 6 the
  back wall comes in and the outer face is down to its front band, a lit rim strip over the
  inner face (the edge-on moment, between its neighbours in height); 7 (the open still) the back
  rim comes in. Each swap is one row in one frame; nothing pops in as a band.
- Measured (the script prints and asserts it), frames 0 to 7:

| Chest | Top row | Outer face | Inner face | Opening | Dark |
| --- | --- | --- | --- | --- | --- |
| chest, stone chest | 12 11 11 10 10 9 9 8 | 9 8 6 5 4 3 1 0 | 0 1 2 3 4 5 6 7 | 0 1 2 3 3 4 5 6 | 0 0 1 2 2 3 4 4 |
| big chest | 8 7 7 6 6 5 5 4 | 9 8 6 5 4 3 1 0 | 0 1 2 3 4 5 6 7 | 0 1 2 3 3 4 5 6 | 0 0 1 2 2 3 4 4 |
| big stone chest | 8 7 7 6 6 5 5 4 | 10 9 7 5 4 3 1 0 | 0 1 2 4 5 6 7 8 | 0 1 2 3 3 4 5 6 | 0 0 1 2 2 3 4 4 |

- Asserts: the top step assert is replaced by a monotonic one (the top only rises, a row at
  most a frame, no row held over three frames, the shared `SWING_TOP`); every measure above
  moves one way only, at most two rows a frame; frame 0 and the last equal the stills, the box
  below the seam never moves, paint and trim layers per frame as before. The top must rise four
  rows over seven steps, so it holds a row three times (every other frame); the opening holds
  once (frames 3 to 4), where the lid's faces still change.
- Timing: eased, 100, 80, 70, 70, 80, 100 ms (`LID_MS`, per in-between), 500 ms in all (ID7e:
  510); multiples of 10 ms so the GIF plays the game's timing exactly. Closing plays them
  backwards.
- Judgement calls: no thin edge-on frame. With the top only rising and the opening only
  growing, the lid must stay 10 to 12 rows tall, so the edge-on moment is the frame where the
  outer face has shrunk to its front band. The lid darkens steadily as it turns (lit face rows
  out, shaded rows in), which carries the swing. Looked at 8x frame by frame and the GIF at 4x in
  order: one rise, no dip, no pop.

Review: `art-source/build/review/id7-lid-frames.png` (eight frames a row) and `id7-lid.gif`.

**Owner look on ID7f (2026-12-10): chests approved**, stills, stone look, paint layers and the
smooth lid swing.

**ID7g chests in the game (2026-12-10).** The approved chests, paint layers and lid swing are
wired into the game.

- Sheet: `hand_id7.py --export` writes `art/placed/placed-chest-frames.png` and `.json` (16 by 32
  cells, 16 to a row, 88 cells). The sheet is RGBA, not indexed, because the paint layers are
  greys that are not palette colours; the trim and still cells are the palette's colours
  converted to RGBA. `placed-decor-tall` is unchanged. The sheets load by the `/art/**` glob in
  `art-sheets.ts`, so the new one needed no registration. The lid timing is exported to
  `src/content/chest-lid.json` (`{"ms": [100, 80, 70, 70, 80, 100]}`), read by `src/core/chestlid.ts`.
- Cells, for each closed id (`chest`, `big-chest`, `stone-chest`, `big-stone-chest`):
  `chest-lid-<id>-<n>`, `-paint` and `-trim` for n 1 to 6, and `chest-<id>-paint`,
  `chest-<id>-trim`, `chest-open-<id>-paint`, `chest-open-<id>-trim`.
- Painted chests: `src/scenes/chest-lids.ts` draws a chest with `colour` set as the `-paint`
  layer tinted with `CHEST_COLOURS[colour - 1]` and the `-trim` layer above it (depth +0.01)
  untinted. Unpainted chests draw the normal still. Without the sheet, or with "Glimpse art
  off", it falls back to the old whole picture tint.
- The swing: `lidFrame(open, elapsed)` in `core/chestlid.ts` (pure, `tests/chestlid.test.ts`) gives
  frame 0 closed, 1 to 6 the in-betweens, 7 the open still; closing plays 6 to 1 then 0 with the
  same timings. `FarmScene.chestLid` holds which chest moved last (`key`, `open`, `since`): set
  open in `FarmScene.open("chest")`, set closing in the farm's `resume` event. The farm is
  paused behind the chest screen, so `ChestScene.update` drives `updateChestLids`; the farm's own
  `update` drives it once the screen is shut. Painted layers move in step.
- Camp chest: uses the same swing (key `camp`, the big chest still), simple enough; it keeps the
  old open picture if the sheet is missing.
- Review: `art-source/build/review/id7g-painted.png` (painted wood, stone, an unpainted wood
  chest, then a painted big chest and big stone chest on the farm house wall) and
  `id7g-open.png` (the painted chest early in the swing and open, screen hidden for the shot).
  Captured in the running game with a throwaway playwright probe (not committed).

## Package ID8 (2026-12-10): decor batch 4, gravestone, hay bale, two lanterns

The fourth decor finish batch on the approved ID1 shapes, drawn by hand (one character per pixel)
in `art-source/decor/hand_id8.py`, which reuses the `hand_id3.py` build and paste helpers and the
`hand_id5.py` review layout. It writes the four PNGs in `art-source/decor/tall/` and pastes only
their cells into `art/placed/placed-decor-tall.png`. Ideas and heights are as approved
(gravestone 25, hay bale 22, both lanterns 20); feet on row 31. Stills only: the light keeps
characters of its own for a later flicker (keepsake paper `f g h`, keepsake glow `Y @`, hollow
lantern cut outs `y Y @`).

**Built, ramps.** The gravestone is the stone chest's cool grey `wool` (5 to 1), a slab, not
masonry. The hay bale is `gold` straw (4 to 0) with bands of the cask's dark wood (`hair` 4 to 2)
on a board of the keg's honey wood. The keepsake crook is the wood lamp post's honey wood
(`hand_id5.WOOD`) with red `cloth` caps (4 to 2). The hollow lantern is a grey brown `bark` log
(5 to 2), a lid and foot of the cask's dark wood (`hair` 5 to 2) and a dark iron bail on `silver`
(4 to 1).

**Built, the light.** Both lanterns follow the ID5 rules: no `timber` outline round the light,
the deepest warm step as its edge, a small `gold` 4 core. The keepsake paper is edged `wall` 3,
then `wall` 4 (two ribs) and `wall` 5, the glow `bloom` 2 down the middle with a 1 px core. The
hollow lantern cut outs are the gourd face's set: edge `wall` 5, body `bloom` 2, a `gold` 4 core.

**Built, gravestone (25 px).** A pale slab with rounded top corners, a lit top and left edge, three
engraved lines (a `wool` 2 groove over a `wool` 5 lit lower lip, so they read carved), the form
shadow gathering low right, a 2 px darker right side face, sunk into a darker plinth.

**Built, ornamental hay bale (22 px).** Three upright bundles with rounded tops (the middle one a
row higher, a dip between), vertical strands with one highlight strand per bundle and a few strand
gaps, a crease between bundles, two bands pinched in by a pixel each side with a shadow row under
each, the straw's foot darker on a honey board.

**Built, keepsake lantern (20 px).** A 2 px wooden arm on a post with highlight clusters and a
foot, a cord, a red top cap, a round paper lantern lit from inside with two ribs broken by the
glow, a red bottom cap and a tassel.

**Built, hollow lantern (20 px).** An iron bail with a glint, a lid seen a little from above (lit
top, an edge), a bark log lit left with a ridge and a dark right side, the bark under the lid in
shadow, a crescent moon opening right and a four point star sparkle, on a wooden foot.

**Judgement calls.** The hollow lantern's bail took a row (an arc, shoulders and legs with a hole)
and the lid an outline, so the body is 9 rows, not 11; the moon and star still fit, one above the
other. The star is a four point sparkle, not five points: at 3 px a five point star read as an
"A". The hay bale's flat bundles with straight bands read as a crate, so the bands now pinch the
bundles in and the tops are rounded. One look and fix cycle was enough (the keepsake post also
had a 1 px kink at the arm, fixed).

Review: `art-source/build/review/id8-batch4.png` (the c14 keg, the player and the four at 8x on a
light floor, then at 3x, then at 1x on grass and on a wood floor; every sprite on the game's
ground shadow).

## Package ID8b (2026-12-10): decor batch 4 review and fixes

An independent strict review of ID8 at 8x, 3x and 1x on grass and on a wood floor, against the
c14 keg, the stone chest, the stone brazier, the wood lamp post and the gourd lantern. One fix
round in `hand_id8.py`, one confirming look. Heights kept (25, 22, 20, 20); light characters
unchanged.

- Gravestone: material pass (the same `wool` ramp as the stone chest and brazier, so the slight
  warmth is the family's stone, kept), light pass. Failed on read: the near square top and the
  left aligned lines made a plain tablet, a phone or a door at 1x. Now an arched top (the top two
  rows step in by two a side), a centred epitaph (long, short, long), and a small moss patch at
  the lit foot on `meadow` 4 and 3 (new keys `G g`). A `sage` lichen was tried first and read
  as a blue stain. The face stays otherwise plain: single pits on stone read as noise or a crack
  (ID7b).
- Ornamental hay bale: no longer a crate, but at 3x the straight strands in every row read as
  the staves of a yellow barrel beside the keg. The highlight strands now wander a pixel between
  rows, and two stray wisps leave the silhouette (lit on the left, shaded on the right). Bands,
  rounded tops and the board unchanged.
- Keepsake lantern: pass, unchanged. The paper reads as light at 1x (the brightest thing in the
  row with the hollow lantern's cut outs), the crook is lit left like the lamp post.
- Hollow lantern: pass, unchanged. The crescent and the sparkle read as two light shapes at 3x
  and as two warm points on the dark bark at 1x; enlarging them would cost the bail or the lid.

Left: the moss is a saturated green at 8x; it reads as a tuft at 1x, so it stays unless the
owner wants it quieter (`meadow` 3 and 2). The hay bale's band shadow rows still show dark
slots at 8x; fine at 1x and 3x. Sheet diff against HEAD: only the gravestone and hay bale cells.
Review: `art-source/build/review/id8-batch4.png`.

**Owner look on ID8b (2026-12-10):** the gravestone and the ornamental hay bale are approved. The
keepsake and hollow lanterns need light and a flicker, in the ID6 way (package ID8c).

## Package ID8c (2026-12-10): gentle flicker on the keepsake and hollow lanterns

Owner ruling: the two batch 4 lanterns need light and a flicker, in the ID6 way. Built in
`art-source/decor/hand_id8c.py`: frame 0 is the approved ID8 still, the other frames are hand
typed rows over it. Asserts as ID6: only light pixels change and stay light (keepsake paper and
glow `f g h Y @`, hollow cut outs `y Y @`, so the paper and the moon and star keep their shapes),
at most 4 pixels per frame, the core never vanishes (the hollow lantern keeps a core in the moon
and in the star), no frame repeats, frame 0 equals the still, 180 to 320 ms, and no two of the
nine light loops (fire, ID6, ID8c) share an order or a loop length. No sparks.

| Piece | Frames | Play order | ms per played frame | Loop |
| --- | --- | --- | --- | --- |
| keepsake lantern | 4 | 0 2 0 1 3 | 280 240 200 300 250 | 1270 ms |
| hollow lantern | 4 | 0 3 1 0 2 | 320 220 260 240 300 | 1340 ms |

Movement: the keepsake's glow cools on its left arm and foot (a dim breath), then the ribs warm a
step either side of the glow (a bright breath), then the core rises a pixel, the flame inside
lifting. The hollow lantern's moon tips warm and the star's core spreads right (a bright breath),
then the star dims to its core while the moon's lower tip warms, then the moon's core slides down
a pixel and the star's top arm brightens.

Still: the keepsake paper's edge `f` went one step up (`wall` 3 to `wall` 4, in `hand_id8.py`'s
keepsake key only, shapes unchanged): beside the gourd lantern at 1x the paper sat too close to
the honey crook. The hollow lantern's cut outs are already the three brightest warm steps
(`wall` 5, `bloom` 2, `gold` 4), so no step up was possible without merging them; unchanged.

Export: `hand_id6.export_all` now writes the fire loops, the ID6 loops, then these two (40
frames); `hand_id4.py`, `hand_id6.py` and `hand_id8c.py --export` all call it. The 32 earlier
cells, names and loop entries are identical (checked by diffing the cells). In game the two are
decor, not lights, so the decor branch of the farm drawing gained one `startLoop(..., true)` call;
it is a no-op for decor without a loop entry. They still cast no light at night (decor has no
light radius); that would be a separate ruling.

Review (`hand_id8c.py --review`): `art-source/build/review/id8c-glow.gif` (the two at 4x beside
the player and the gourd lantern at real timing, and a 1x strip on grass) and
`art-source/build/review/id8c-glow-frames.png` (every frame at 8x, one row per piece).

**Owner ruling on lantern light (2026-12-10):** "glow" means a night light. The keepsake and
hollow lanterns become lights with a light circle of about 3 tiles, lit only at night, and the
gourd lantern's light (radius 5) turns night only as well (Stardew's jack-o-lantern lights the
ground at night, from memory, not checked). Package ID8d.

### Package ID8d: the three lanterns as night lights

`placeables.json`: `keepsake-lantern` and `hollow-lantern` are now kind `light` with light radius 3,
`onlyAtNight` true (other fields kept); `gourd-lantern` keeps radius 5 and is `onlyAtNight` true. So
they are placed and lifted by the light path (`placeLight`, `pickUpLight`), no longer by the farm
decor path (`farmDecorIds` lost the two lanterns; `isFarmDecor` is false for all three).

Drawing: the farm light branch starts the flicker loop (`startLoop(..., true)`), so the ID8c line in
the decor branch is removed. The two keepsakes have no `light-<id>` still, only `farmdecor-<id>`
(no art changes), so `art.ts` gained `lightStillKey`, used by the light branch and by `iconKey`.

Flicker by day: no existing light uses `onlyAtNight` true (torch, campfire, braziers, lamp posts all
have false), and nothing reads the flag: the glow layer is painted only when it is dusk outdoors or
in a mine (`drawGlow`), which already makes every placed light a night light. The flicker loops are
sprite frames drawn lit, as the lamp posts and torches are, so they play all the time. Left as is.

Tests: `machineloop.test.ts` checks the three are lights, not decor, with radius 5, 3, 3,
`onlyAtNight` true, and loop entries; `farmdecor.test.ts` and `lanterns.test.ts` updated.

Checks: format:check, lint, typecheck clean; vitest on lights, lanterns, farmdecor, placeables,
home-place, interact, machineloop, artsheets, contentshape, showing, decor, screens passes. No
in-game check (no quick night and place hook used).

**Owner look on ID8c (2026-12-10):** no flicker is visible on the gourd lantern, and the hollow
lantern hardly looks like it flickers. The ID6 cap (at most 4 pixels a frame, one step) is too
small to read. Package ID8e makes the gourd and hollow flickers clearly visible: the whole lit
area may brighten and dim together, not only a few pixels.

## Package ID8e (2026-12-10): the gourd and hollow lanterns breathe

Owner look on ID8c: no flicker visible on the gourd lantern, hardly any on the hollow lantern. The
cause: their three light steps (`wall` 5, `bloom` 2, `gold` 4) are within 23 of each other in
brightness, and at most 4 pixels moved a frame. The keepsake lantern was not criticised and is
unchanged.

Method: whole-light breaths. On some frames every light pixel steps along one ramp together, so
the whole face or both cut outs swell and fade. The ramp, dimmest first, is `e y Y @`: `e` is a
new dim step, `wall` 4 (the warm step under the edge `wall` 5), added to the two pieces' keys in
the scripts only (stills unchanged). Shape moves of the core from ID6 and ID8c are kept as frames
of their own. Built with `hand_id6.breath` and `breathe`; the hollow lantern in `hand_id8c.py` uses
the same helpers.

Asserts (`hand_id6.check_breaths`, in place of the ID6 cap of 4 pixels, for these two only): frame
0 is the still; only light pixels change and stay light, so the face and the moon and star keep
their shapes; the core never drops below `Y` (the gourd's face, and the moon and the star each);
no frame repeats; no pixel moves more than one ramp step from the frame before it in play order,
the wrap included; 120 to 320 ms; no two of the nine light loops share an order or a loop length.
The lamp posts and the keepsake keep the ID6 asserts.

| Piece | Frames | Play order | ms per played frame | Loop |
| --- | --- | --- | --- | --- |
| gourd lantern | 7 | 0 4 6 1 5 0 2 3 2 0 1 0 2 | 260 180 150 220 190 240 160 130 150 280 170 210 140 | 2480 ms |
| hollow lantern | 7 | 0 1 2 0 6 3 4 3 0 5 0 2 1 0 3 | 250 170 210 190 230 150 140 170 260 200 180 160 220 300 140 | 2970 ms |

Movement: the gourd's core shifts left in the mouth and the face swells a step (edges to glow,
glow to core), eases back across a mouth spread right, then dims a step, gutters (the whole face
at the dim step, the core still glowing) and recovers, with a short second swell and a quick dim
before the loop. The hollow lantern's moon tips warm and the star spreads, the whole light swells,
settles, the moon dims while the star holds, then the light dims a step, gutters and recovers,
the moon's core slides down a pixel, and a last swell and dim close the loop. The dips are the
short frames (130 to 170 ms), the rests the long ones, so it reads as a candle catching a draught,
not a blink.

Brightness swing (mean luma, 0 to 255, of the still's light pixels per frame, brightest less
dimmest; `hand_id8c.py --review` prints it):

| Piece | Light pixels | Before (ID6, ID8c) | After (ID8e) |
| --- | --- | --- | --- |
| gourd lantern | 20 | 2.2 (220 to 222) | 48.0 (184 to 232) |
| hollow lantern | 13 | 3.9 (221 to 225) | 44.5 (186 to 231) |
| keepsake lantern | 45 | 4.2 | 4.2 (unchanged) |

Export: `hand_id6.export_all` as before, now 46 frames. The 32 cells of the fire loops, the lamp
posts and the keepsake, frame 0 of the gourd and the hollow lantern, and every other loop entry
are identical (checked by diffing the cells by name). The exported JSON files are run through
Prettier. In game nothing changed: the light branch's `startLoop` picks up the longer loops.

Review (`hand_id8c.py --review`): `art-source/build/review/id8e-glow.gif` (the three lanterns at 4x
beside the player at real timing, and a 1x strip on grass) and
`art-source/build/review/id8e-glow-frames.png` (every frame at 8x, one row per lantern).

## Package ID8f (2026-12-10): the lanterns flicker as a candle

Owner look on ID8e: "I think the flicker is off." Independent review, then one fix round.

Diagnosis (mean brightness of the light pixels per played frame, measured in play order): ID8e
read as a pulse, not a candle. The gourd's curve went 221, 221, 231, 232, 222, 221, 204, 184,
204, 221, 232, 221, 204: the still sat in the middle, the light swelled about 10 above it for
half a second and sank up to 37 below it in a slow V of three frames (440 ms), and it changed
every 130 to 280 ms with no rest longer than 280 ms. Every face pixel stepped together, so each
change was a whole-face dimmer step, and the constant up and down at about 5 changes a second
read as breathing with a stutter. The hollow lantern had the same shape (a 600 ms stepped fade).
A real flame is the other way round: a steady light most of the time, with brief, irregular dips
and small flutters. Not the cause: the review gif shows each loop at its true timing (20 ms gif
ticks, none shorter, identical frames merged; phase and speed per tile as in the game), and the
game's `startLoop` plays order and durs as stepped frames with the same tile phase and speed, no
easing. The gif's own 6 s loop cut the lantern loops at an odd point once a loop; the new gif is
10 s.

Fix: the still (frame 0) is the resting light and holds most of each loop in long rests (520 to
1300 ms). Every other frame is brief (60 to 130 ms): a dip (the light a step down with the core
holding), a deep dip reached only through a dip (a double dip, as a draught), a flutter of the
core a pixel, or a one-sided draught (the gourd's core bent left with the face dimmed; the hollow
lantern's moon dimming while the star holds; the keepsake's glow arm and foot cooling). Nothing
swells above the still. Shapes, the light-pixels-only rule, the core rule and the one-step rule
are kept (`check_breaths`, now with a ramp argument), and a new `hand_id6.check_candle` asserts
the timing: frame 0 at least 70% of the loop with at least two rests of 600 ms or more, other
frames at most 130 ms, 60 to 1400 ms, and no frame more than 4 ramp steps above the still.

Keepsake: its ID8c flicker moved a few pixels a step (swing 4.2), so beside the two new candles
it read as unlit, the odd one out. It gets the same kind of flicker on its own ramp `g h Y @`
(paper `g` at the bottom; the paper's edge `f` never changes): a dip turns the ribs to paper and
the glow down a step. Its ID8c frame 2 (glow foot to paper, two steps) became one step.

| Piece | Frames | Play order | ms per played frame | Loop |
| --- | --- | --- | --- | --- |
| gourd lantern | 6 | 0 3 0 4 0 1 0 1 2 1 0 3 5 3 0 4 0 1 | 1000 80 140 90 760 80 60 100 70 90 1180 90 100 70 620 80 520 90 | 5220 ms |
| keepsake lantern | 5 | 0 3 0 1 0 1 2 1 0 4 0 3 0 1 | 900 90 1300 80 70 110 70 80 1000 100 160 80 690 100 | 4830 ms |
| hollow lantern | 6 | 0 4 0 1 2 1 0 1 0 3 0 4 0 5 0 1 | 1150 90 700 90 80 70 130 100 1050 80 110 70 880 120 90 80 | 4890 ms |

Brightness (mean luma of the still's light pixels): gourd rests at 221, dips to 206 and 184,
flutters at 221 to 222 (swing 38); hollow rests at 221, dips to 204 and 186 (swing 38); keepsake
rests at 192, dips to 184 and 181 (swing 12, over 45 pixels, the ribs vanishing). The curve
(gourd, one loop): a 1 s rest, two flutters, a 0.8 s rest, a dip, a double dip, a 1.2 s rest, a
draught, a 0.6 s rest, a flutter, a 0.5 s rest and a dip into the wrap.

Export: the 28 cells of the fire loops and the lamp posts, frame 0 of each lantern and every other
loop entry are identical (checked by diffing the cells by name); 45 cells now. In game nothing
changed beyond the loop data.

Review (`hand_id8c.py --review`): `art-source/build/review/id8f-glow.gif` (the three lanterns at
4x beside the player at true timing, and a 1x strip on grass, 10 s) and
`art-source/build/review/id8f-glow-frames.png` (every frame at 8x, one row per lantern).

**Owner ruling on lamp flames (2026-12-10):** the fire in `id4-fire.gif` reads well because the
flame itself moves. The lamps and lanterns get the same: a small visible candle flame showing
through each opening (the gourd's mouth, the hollow lantern's moon, the keepsake's paper, the
glass of both lamp posts), moving like the torch flame with swaying, licking tips, and the ID8f
dips kept. The stills may change a little. Package ID8g.

## Package ID8g (2026-12-10): a candle flame in the lamps and lanterns

Owner ruling above: the five lamps and lanterns show a small candle flame through each opening,
moving like the torch flame, with the ID8f dips kept. Built in the ID4a method: frame 0 is the new
still, the other frames are hand typed rows over it (the lamps' frames typed as their glass
window, the gourd's as its smile, the keepsake's as the paper round the flame, the hollow
lantern's as the moon), plus whole-light dips along each piece's ramp. The frames live in
`hand_id6.py` (lamps, gourd) and `hand_id8c.py` (keepsake, hollow); the review is the new
`art-source/decor/hand_id8g.py`.

**The flame (shared look).** A teardrop in the torch's flame colours: `%` (`wall` 5) edge and tip
where there is room, `Y` (`bloom` 2) body, `@` (`gold` 4) core low in the flame, with a halo a step
under the flame round it, so the flame is the brightest shape in its opening, not one more glow
pixel. No red tips and no sparks (enclosed).

- Wood lamp post: a flame 2 wide and 3 rows tall in the 4 wide glass, its tip leaning right, on a
  2 px candle stub (`cream` 3 and 2) at the bottom of the glass. It leans left with its tip (and
  from there licks up a row), stands back, licks straight up a row, leans right with the core
  sliding right.
- Iron lamp post: the same flame on a stub in the socket, its tip leaning left in the wider glass.
  It leans right, licks up curling right, leans far left with the core sliding left.
- Gourd lantern: the flame stands in the middle of an open smile, the core at the bottom, the tip
  just under the upper lip. It leans left, leans right with the core sliding right, and flicks
  tall and thin (the halo gone). The tip cannot lick above the lip; the eyes (thin 3 px arches)
  are too small for a flame and only glow and dip with it.
- Keepsake lantern: an upright flame shape glowing through the paper (tip, a 3 wide middle with
  the core, narrowing to the wick), a halo round it on the paper. It leans left, leans right with
  the core sliding, and stretches (the core lifting) and then licks a row higher.
- Hollow lantern: the flame stands in the thick of the moon, its tip under the upper horn, the
  core low. It leans right and from there licks up into the horn, ducks (the core lifting), and
  leans its base left while the star flutters. The star (5 px) is too small for a flame; it keeps
  its glow and dips with the flame.

Every piece also has a dip (the whole light a step down, the core holding: the flame shrinks to its
core) and a deep dip reached only through the dip (a low ember), as in ID8f.

Asserts (`hand_id6.check_flame`, in place of `check_breaths` and `check_candle` for these five):
frame 0 is the still; every pixel outside the opening never changes and the opening keeps its
shape; in each window (the glass, the smile, the paper, the moon, the star) the flame is one
connected mass and never goes out (a pixel at `Y` or above); no frame repeats; no pixel moves more
than one ramp step from the frame before it in play order, the wrap included; 60 to 320 ms per
played frame; a dip lasts at most 130 ms and the dips together at most a quarter of the loop; the
still holds at least a quarter; nothing swells more than 4 steps above the still; no two of the
nine light loops share an order or a loop length.

| Piece | Frames | Play order | ms per played frame | Loop |
| --- | --- | --- | --- | --- |
| wood lamp post | 7 | 0 1 6 1 0 3 0 2 0 4 0 1 0 4 5 4 0 3 0 2 | 280 200 140 160 300 220 260 150 320 80 240 210 290 70 90 60 310 190 230 170 | 3970 ms |
| iron lamp post | 6 | 0 3 0 1 0 2 0 4 5 4 0 1 0 3 0 2 0 4 | 300 210 260 230 280 140 250 90 70 80 320 200 270 180 300 150 240 100 | 3670 ms |
| gourd lantern | 6 | 0 1 0 2 0 3 0 4 0 2 0 1 0 4 5 4 0 3 | 310 220 270 240 290 150 260 80 300 200 250 230 280 70 100 60 320 160 | 3790 ms |
| keepsake lantern | 7 | 0 1 0 3 6 3 0 2 0 4 0 1 0 4 5 4 0 2 | 290 230 250 180 130 170 310 210 270 90 300 240 260 80 60 90 280 200 | 3640 ms |
| hollow lantern | 7 | 0 2 0 1 6 1 0 4 0 3 0 1 0 4 5 4 0 2 0 3 | 300 200 260 190 140 170 280 90 310 220 250 180 290 70 100 60 270 210 240 160 | 3990 ms |

The still sits between most frames (54 to 60% of each loop), so the flame sways out and back, as
the torch's does but slower (140 to 320 ms against about 105 to 210); the dips are 60 to 100 ms.

**Stills changed** (in `hand_id5.py` and `hand_id8.py`, characters kept: lamp glass `f g h`, lamp
flame `Y @`, gourd face `y Y @`, keepsake paper `f g h` and glow `Y @`, hollow cut outs `y Y @`):

- Both lamp posts: the glass one step darker (`f g h` now `wall` 2, 3, 4) so the flame shows
  against it; a new flame edge `%` (`wall` 5); the glass's bottom row became a candle stub (`v V`,
  `cream` 3 and 2).
- Gourd lantern: the soft one-row smile became an open smile three rows deep (10, 8 and 4 px),
  still toothless, its edge `y`, its inside `e` (`wall` 3, new in the key, the dim step of the
  dips) behind the flame.
- Keepsake lantern: the paper is `g` (`wall` 4) with the ribs a new `r` (`wall` 3) and a halo `h`
  (`wall` 5) only round the flame (the bright paper rows were as bright as the flame); the plus
  shaped glow became the flame.
- Hollow lantern: the moon holds the flame and dims to `e` (`wall` 4, new in the key) at its horn
  ends; the moon's and the star's shapes are unchanged.

Export: `hand_id6.export_all` as before, now 54 cells. The 21 fire cells (torch, campfire, both
braziers) are byte identical (diffed by name); every lamp and lantern cell changed or is new. In
`art/placed/placed-decor-tall.png` only the five pieces' cells changed (diffed by name). The
exported JSON is run through Prettier. In game nothing changed beyond the sheets and loop data.

Review (`hand_id8g.py`): `art-source/build/review/id8g-flames.gif` (the player and the five at 4x
on the light floor with ground shadows, then the torch to compare, each on its own tile phase at
true timing, a 1x strip on grass, 10 s) and `art-source/build/review/id8g-flames-frames.png`
(every frame at 8x, one row per piece, the torch last). One look and fix round: the gourd's mouth
inside went from `wall` 4 to `wall` 3, as at `wall` 4 the flame hardly stood out from the mouth
round it.

**Owner look on ID8g (2026-12-10):** the candle flames in the two lamp posts and three lanterns
are approved. Decor batch 4 is done.

## Package ID9 (2026-12-11): decor batch 5, bird house, doghouses, cat trees

The fifth and last standing decor finish batch on the approved ID1 shapes, drawn by hand (one
character per pixel) in `art-source/decor/hand_id9.py`, in the ID8 method with its own build,
paste and review scene for the 16 by 48 and 32 by 32 cells. It writes the five PNGs in
`art-source/decor/tall/` and pastes only their cells into `art/placed/placed-decor-bird.png` and
`art/placed/placed-decor-wide.png` (json unchanged). Heights as approved: bird house 43 (the tall
post), doghouse 26 and cat tree 31 (28 wide); feet on the bottom row. Stills only. The dark
doghouse and dark cat tree are the same grids with a second key: one grid, two materials.

**Built, ramps.** Wood is the keg's honey wood (`h5.WOOD`'s steps: `amber` 4, `hair` 5, `amber`
3 to 1), its dark variant the grey brown `bark` (5 to 1, the ID1 offset). Roofs are clay `roof`
(5 to 1) and, on the dark doghouse, `shingle` slate (5 to 1). Carpet is `cream` (4 to 1), grey
`wool` (4 to 1) on the dark cat tree. The bird house post is the cask's dark wood (`hair` 5 to 1);
the toy is red `cloth` (5 to 2) on both cat trees; holes and the door are `timber` 0 and 1.

**Built, bird house (43 px).** A front gable of clay tiles lit on the left slope, one course line
with staggered joints, an eave that flares a pixel each side and a row of tile ends, the eave's
shadow on a box of vertical boards (seams, lit left, shaded right), a round hole dark through
with its inner wall lit low right, a lit sill and a perch peg with its shadow, the post in the
box's shadow with highlight clusters, grain and a knot, darker at a two step foot.

**Built, doghouse and dark doghouse (26 px).** A side gable roof of four tile courses, joints
every 4 px staggered per course, each course with a darker lower edge, a lighter ridge cap, the
right end in shade and tile ends at the eave. Walls of horizontal planks (two rows and a seam each,
staggered board joints, highlight clusters on the left), corner posts lit left and shaded right,
the eave's shadow along the top, a foot board in shade and a dark arched door.

**Built, cat tree and dark cat tree (31 px).** Two 3 px carpet pads with rounded corners (lit top,
a face with nap specks, a darker underside edge), wooden posts with the pad's shadow at the top and
highlight clusters, a red ball with a lit spot on a string, a carpet cubby with a lit top, a round
hole dark through and a lit lip under it, on a honey board with board joints.

**Judgement calls.** The bird house roof took two rows (the flared eave and the tile ends), so the
box is one row taller and the post two rows shorter (20 rows); the height stays 43. The pads got
rounded corners, as square ones read as boards, not carpet. The hole of the bird house is a 4 px
pixel circle with shaded corners; at 8x it reads a little as a cross, at 1x as a dark round hole.
The dark doghouse door sits close in value to the darkest bark at its right side; the outline
keeps it apart. Two look and fix cycles (the hole, the pad corners).

Review: `art-source/build/review/id9-batch5.png` (the c14 keg, the player and the five at 8x on a
light floor, then at 3x, then at 1x on grass and on a wood floor; every sprite on the game's
ground shadow).

## Package ID9b (2026-12-11): decor batch 5 review and fixes

An independent strict review of ID9 at 8x, 3x and 1x on grass and on a wood floor, against the
c14 keg and the batch 1 to 4 decor, with the owner's reference screenshots as look only (ADR
0002). One fix round in `hand_id9.py`, one confirming look and a carpet trial. Heights, cells,
silhouettes and feet kept (43, 26, 31); the dark variants still share their grids.

- Bird house box: confirmed flat. The honey square read as one board with a hole. Now three
  vertical boards (lit edge, mid, a darker seam; the right board in shade), a lit sill under the
  hole that stands a pixel proud of each side with its shadow on the boards below, and the
  boards' foot in shade. The hole kept its 4 px shape, but its four corners went to the darkest
  wood (`amber` 1), which rounds it off: no longer a cross at 8x, a round hole at 3x and 1x. The
  sill replaced the perch peg, which was a brown blob on the honey boards.
- Clay roof: confirmed. `roof` reads pink and muted beside the reference's warm tiles. The clay
  key (bird house and doghouse) is now `fruit` 4 to 0, the tile ramp the machines already use
  (`draw_machines.TILE`, `hand_ir15a4.py` maps `roof` to `fruit`). No new colours. It reads as
  warm red clay at every scale and stays clear of the honey walls.
- Dark doghouse door: confirmed, the door sat on the dark bark. The door (both doghouses) now has
  a lit frame (`H`: a head over the arch and two jambs), an opening dark through with the outline
  merged into it, the floor inside lit low right in `timber` 1 for depth, and a lit threshold.
  On the honey doghouse the frame is quiet (the walls are already light); the dark opening carries
  it.
- Cat tree cubby and pads: confirmed. The cubby has a lit top row, a front face of `c` with light
  and dark nap specks and a shaded right side, a 5 px round hole with a dark back wall, the
  carpet floor inside lit low right, and a lit lip under it. The pads got more and darker nap
  specks in each row. The posts took a sisal rope wrap (new keys `S s u` on `thatch` 6 to 4,
  alternating rows, the same beige on both trees), six rows on each post with wood above and
  below; it reads as rope at 3x and as a light band at 1x.
- Grey carpet: checked. With the nap and the rounded pads, the pads read as felt; the cubby box is
  the closest to a stone block. Tried `wool` one step lighter and `limewash`: both lose the dark
  variant's contrast with the cream tree at 1x, and `limewash` puts a purple floor in the hole.
  Kept `wool` 4 to 1, the ID1 steps.

Left: the honey doghouse's door frame is barely visible at 1x (fine, the opening reads). If the
owner sees the grey cubby as stone, the next step is a warmer grey or a fuzzy edge pixel on the
cubby top. Sheet diff against HEAD: only the five ID9 cells. Review:
`art-source/build/review/id9-batch5.png`.

**Owner look on ID9 and ID9b (2026-12-11):** all five approved as built (bird house, doghouse, dark
doghouse, cat tree, dark cat tree): the grey cubby, the red clay roofs, the honey doghouse door
and the bird house height stand.

## Plants round (2026-12-11): owner rulings

What the 23 cells of `art/nature/nature-plants` still draw: on the farm, the wild tree stages,
stumps, log, grass, weed and twig already have the version 10 pictures in all four seasons, so
their 16x16 cells show only on the other maps. Only the fruit trees (`fruit-tree-0` to `-4`),
the fruit on them (`fruit-on-<id>`, six) and the tea bush (a green tinted fruit tree,
`farm-draw.ts`) are old art everywhere.

- **Scope:** the fruit trees, their fruit and the tea bush. Off the farm the other 15 use the
  farm's pictures (a small code change); they get their own art with each map.
- **Size (Stardew):** a grown fruit tree is a big tree picture standing on its one tile, like
  the farm's big wild trees, roughly 3 tiles wide and 4 to 5 tall. Measured from the owner's
  screenshots before drawing.
- **Seasons (Stardew):** season looks, and the fruit shown on the crown (up to `MAX_FRUIT`, 3)
  when ready. The references show no spring blossom: green in spring and summer, yellowing in
  fall, bare in winter.
- Sizes and looks come from the owner's Stardew screenshots in
  `docs/reference/stardew/plants/` (look only, ADR 0002).

**References (2026-12-11):** the owner saved the Fruit Trees and Tea Bush wiki pages, complete,
in `docs/reference/stardew/plants/` (git ignored, look only). The fruit tree images are 2x:
a seed packet, four growth stages (small sprout, a taller sapling, a leafy sapling, a young
tree), the grown tree with three fruit, and a strip of the grown tree in the four seasons, each
48x80 at 1x (3 tiles wide, 5 tall) on one tile. The tea bush images are about 3x of a 16x24
bush: three growth stages and a bearing look with pale fresh leaves on top.

## Package PT1 (2026-12-11): fruit tree and tea bush shapes

A shape round before any finish work, in the ID1 method: the fruit tree growth stages, the grown
tree in four seasons, the six fruits and the tea bush as blockouts, judged in one look. Each is a
hand drawn character grid in `art-source/plants/shapes_pt1.py`, with a closed `timber` 0
outline, three flat tones per material, light from the top left, and no texture yet. The script
writes only the review image; `art/nature/nature-plants` keeps the placeholders until the finish
passes.

References: the owner's saved Fruit Trees and Tea Bush wiki pages (look only, nothing copied,
sampled or traced, ADR 0002), for proportions, the stage progression and silhouettes. The grown
tree stands with our version 10 oak (scale beside it in every review row), not with Stardew's
tree. Stages follow the game: `stageOf` in `src/core/fruittrees.ts` shows `fruit-tree-0` to
`-4` (7 days each, grown at 28); the tea bush has stages 0 to 2 (10 days each, mature at 20)
and a bearing look.

| Piece | Cell | Height (px) | Idea |
| --- | --- | --- | --- |
| fruit-tree-0 | 16x32 | 6 | a sprout: a stem and two first leaves |
| fruit-tree-1 | 16x32 | 14 | a sapling: a thin stem, a small leaf tuft and one side leaf |
| fruit-tree-2 | 16x32 | 22 | a leafy sapling: two side shoots and a top tuft |
| fruit-tree-3 | 32x48 | 37 | a young tree: an open crown of five leaf clumps on bare limbs |
| fruit-tree-4 (spring, summer, fall) | 48x80 | 60 | one round scalloped crown (44 wide) of leaf clumps on a short trunk with a root flare; season tones only: fresh green, deep green, yellowing gold |
| fruit-tree-4 winter | 48x80 | 60 | its own grid: the same trunk, three bare limbs, two side branches and forked twigs |
| fruit-on-apple | 6x7 | 7 | round red, a stem and a leaf |
| fruit-on-apricot | 6x6 | 6 | small, pale yellow orange, a short stem |
| fruit-on-cherry | 7x7 | 7 | a dark red pair on a forked stem |
| fruit-on-orange | 7x7 | 7 | larger, round orange, a leaf on top |
| fruit-on-peach | 6x6 | 6 | rosy, a crease and a leaf |
| fruit-on-pomegranate | 7x7 | 7 | deep red, a little crown on top |
| tea-bush-0 | 16x32 | 7 | a cutting: a small tuft of dark blue green leaves |
| tea-bush-1 | 16x32 | 12 | a young bush of three clumps |
| tea-bush-2 | 16x32 | 19 | grown: a round dense bush the width of its tile |
| tea-bush-bearing | 16x32 | 21 | the grown bush with pale fresh leaf tips standing on top |

Species call: one tree for all six species; only the fruit tells them apart. The references
give cherry a pink crown and pomegranate an orange one, but the rulings say green in spring and
summer, so a species crown would fight the season looks; the fruit (shown on the crown up to
three, at three fixed spots) carries the species. The tea bush uses the darker blue green `crop`
ramp so it never reads as a fruit tree sapling.

For the finish pass: a fruit is one small sprite drawn at up to three fixed spots on the grown
crown (`FRUIT_SPOTS`), so `fruit-on-<id>` becomes one fruit, not a whole tree overlay. The young
stages are one look for all seasons. The review shadow uses a 16 px foot for the grown tree and
the oak (the game draws fruit trees with a 10 px foot).

Review: `art-source/build/review/pt1-shapes.png` (four rows at 4x on a light floor: growth
stages, the four seasons, fruit on the crown with 1 and 3 and the six fruits, the tea bush; each
row starts with the player and our grown summer oak, every piece named; then everything at 1x
on grass, and the six fruits at 8x; the game's ground shadow under every standing sprite).

**Owner look on PT1 (2026-12-11), all four the Stardew way:**

- **Silhouettes:** lumpy leaf masses on a flared, slightly gnarled trunk, not a ball on a post;
  the tea bush a jagged leafy outline, not a smooth blob.
- **Own crowns per species:** in the references each species has its own crown shape and season
  colours (apple round and dense, apricot airy and open, cherry tall, orange round and dark,
  peach tall, pomegranate low and shrubby). Cherry flowers pink in spring and orange shows white
  blossom in its season; the fall colours differ (cherry deep red, peach red, apricot orange,
  others yellowing). This corrects "no spring blossom" above. Winter stays one bare tree for all.
- **Height:** the full 5 tiles, about 78 px in the 48x80 cell.
- **Winter:** bare branches, no snow.
- Settled by Claude: each `fruit-on-<id>` is one small fruit that code places at up to three
  spots on the crown (a small `farm-draw.ts` change in the finish).

## Package PT1b (2026-12-11): fruit tree and tea bush shapes, second round

The second shape round after the owner's look on PT1, in `art-source/plants/shapes_pt1b.py`
(PT1 left as it is; its stages 0 to 2, fruit grids and helpers are reused). Same method: hand
drawn character grids, a closed `timber` 0 outline, three flat tones per material, light from the
top left, no texture. The crowns were drafted by stamping hand drawn leaf lump grids at hand
picked spots, then pasted as whole grids that are the source from now on.

A grown tree stands on a shared 10 row root flare 27 px wide. After the coordinator's review
(cobble walls, box crowns, a post for a trunk) the crowns were redrawn as three to five big
irregular leaf masses each, shaded per mass (light top left, dark underside), with notches and a
few sky gaps between them; the trunk is drawn into each crown grid with its own lean and a fork
of two or three limbs entering the crown. Apricot keeps its first round crown on the shared
stem. Grown trees are 78 px, except pomegranate at 72 px, the shortest.

| Species | Crown | Spring | Summer | Fall | Fruit spots (top left in the cell) |
| --- | --- | --- | --- | --- | --- |
| apple | round and dense: four big masses, a two limb fork, 43 wide | fresh green | mid green | yellowing gold green | (31,20) (7,25) (17,35) |
| apricot | airy and open: separate clumps on bare limbs, sky between | mid green | dark green | orange | (32,12) (4,26) (27,28) |
| cherry | tall, tapering to a rounded ragged top: four masses, 40 wide | pink flowers | mid green | deep red | (19,8) (30,26) (19,39) |
| orange | round and dark: three masses in a ball, three limbs on a long trunk | dark blue green | dark green, white blossom | pale yellowing | (16,9) (33,22) (10,26) |
| peach | tall and narrow (34 wide), leaning right, hanging strands | light green | light green | red | (23,9) (12,28) (30,40) |
| pomegranate | low and shrubby: five masses of small lumps, widest near the foot, short trunk, 47 wide | green | yellow green | gold orange | (20,22) (35,30) (18,43) |

Other pieces:

- **Winter:** one bare tree for all six, redrawn at 78 px: two fork limbs and a centre limb,
  each splitting into forks and a few fine twigs (thinned at the top in the rerun), no snow.
- **fruit-tree-3:** rescaled, since 37 px no longer read as a step towards a 78 px tree: about
  50 px (the references' young tree is about that), clumps on three limbs in a 48x56 cell. The
  finish needs the cell size in `farm-draw.ts`.
- **Tea bush:** stages 0 to 2 and bearing redrawn jagged, pointed leaf blades standing out of
  the outline; bearing has pale fresh blades on top. Stages 0 to 2 of the fruit tree and the six
  fruits stay as PT1.

Judgement calls: orange blossom shows in summer, its fruit season, as the reference does; it is
a white five pixel flower placed on the summer crown (baked into the summer sprite in the
finish), and the fruit view uses the summer crown without blossom. The season tones come from
existing palette ramps (pink from `root`, reds from `cloth`, orange from `amber`, yellowing from
`gold` and `meadow`). The trunks are 7 px plus outline; a wider trunk is a shape pass call. Mass shading was drafted
by position within each mass and pasted as grids, so the shape pass should break up the even
light to dark bands.

Review: `art-source/build/review/pt1b-shapes.png` (at 4x on a light floor, one row per species
with the player and our grown summer oak, spring, summer, fall, summer with three fruit and the
fruit; a row of growth stages with the winter tree and PT1's `fruit-tree-3` for comparison; the
tea bush row; then everything at 1x on grass; the game's ground shadow under every standing
sprite, a 16 px foot for the grown trees and the oak).

## Package FT1 (2026-12-11): apple tree finish, structure pass

The first of the six fruit trees finished to the stage of the version 10 growable oak
(`art-source/objects/oak.png`); the method here is the one the other five copy. A px shape pass
(FT1b) follows; nothing was polished by hand.

**Method:** `art-source/plants/apple-seed.py`, the growable oak's seed
(`objects/legacy/oak-grown-seed.py`) with its helpers copied. The PT1b apple grid is read as
the silhouette: its leaf pixels and the outline pixels touching them are the mass map's extent,
so the finished outline lands where PT1b drew it; PT1b's inner outlines and its slit of sky
between the left and right masses become dark pockets. Eight clumps, two to each of PT1b's four
masses, are lit domes with lumps on their upper rims (the oak's bumps), so where a clump in front
meets the dark underside of the one behind the edge is a row of lumps, not a band; cast shade
under the clumps in front; a pixel outside every clump takes its nearest. The wood layer is drawn
by curves: a trunk 10 px wide with a slight S lean, a root flare of three toes, a two limb fork
into the crown and a centre leader; the bark is broken into short scaly plates rather than the
oak's long ridges. Then the crown from `stamps/apple.list` read as relative steps, and the
outline.

**Files:** `art-source/plants/apple.png` (48x80, anchor (24, 79), one tile base),
`apple-mass.png`, `apple-wood.png`, `apple-fall.png` with `apple-fall-mass.png` and
`apple-fall-wood.png` (its own gust layers, as `export_glimpse.py` wants of a sibling),
`fruit-on-apple.png` (6x7); `art-source/stamps/apple-a.png`, `apple-b.png`, `apple-c.png` and
`apple.list`; review script `art-source/plants/review_ft1.py`. `palette/materials.txt` gains two
groups, `gold,bloom,bark` (the fall crown) and `fruit,bark,leaf` (the fruit). No new colours.

**Stamps:** new `apple-a` (a pointed tuft of two leaves), `apple-b` (two small leaves split by a
notch), `apple-c` (one leaf for rims), 3 to 7 px against the oak's 4 to 9, on a 5 by 3 px
lattice against the oak's 6 by 4: the oak's lobed stamps made clumps too big for an apple's
small dense leaves.

**Seasons:**

- Spring and summer: the one picture, recoloured by `home` and `home-summer` (the reference
  shows the apple green in both, no blossom, and the rulings name blossom only for cherry and
  orange).
- Fall: its own picture, `apple-fall.png`, the same pixels mapped step for step to core ramps
  the variants never touch (outline `bark` 0, pockets `gold` 0 and 1, body `gold` 2, `bloom` 1,
  `gold` 3, lit tips `gold` 4). A recolour cannot do it: `home-fall` turns `leaf` russet and
  brown (the oak's fall), and the apple yellows (owner's look on PT1). A green core on `crop`
  was tried and read as holes in the gold. The other yellowing species can share this map.

**Fruit:** `fruit-on-apple` is one 6x7 apple on the `fruit` ramp (outline `r0`, lit upper
left with an `r4` fleck, dark lower right), a bark stem and a two pixel leaf. Spots for the new
crown (top left of the fruit in the cell): (33, 22) on the right mass, (7, 24) on the left
mass's rim, (19, 37) on the low front mass; the first is the one used alone.

**Judgement calls:** the mid crown sky gap PT1b kept was closed (at 1x it read as a hole through
a ring); the trunk was made 10 px (PT1b's 7 px plus outline looked a post under the crown, the
reference trunk is stout); fall is all gold with no green left, a little warmer than "yellowing
gold green"; the left fruit hangs over the crown's rim on purpose.

**For the shape pass (FT1b):** gnarl the trunk (a knot or a bulge, a deeper fissure line; it is
still straighter than the oak's); a glimpse of a limb through the crown low on the right, the oak
shows its limbs and the apple does not; break the top mass's dark underside where it still runs
level for a few pixels at its right end; a few lit leaf tips standing out of the top silhouette;
check the fork limbs' join to the crown's underside reads as holding it.

Review: `art-source/build/review/ft1-apple.png` (at 4x on a light floor the player, our oak in
summer and the apple in spring, summer, fall and summer with three fruit, feet on one line, the
game's ground shadow with a 16 px foot under each; an 8x crop of the apple crown beside the oak
crown, and the fruit; then all at 1x on grass).

## Package FT1b (2026-12-11): apple shape pass

The px shape pass on the FT1 apple, judged crop by crop at 8x against the growable oak, shape
level only. `art-source/plants/apple.png` and `apple-fall.png` are now the source;
`apple-seed.py` is frozen (it refuses to write over them; `--out` for a trial).

**Trunk:** redrawn. It leans a little to the right going up, forks asymmetrically (a thick limb
forking low and running out left at a shallow angle, a thin upright limb to the right), has a
knot with a bulge on its right side and a broken fissure line down its face, and stands on three
toes of different lengths: a long low toe to the left, a short front toe and a steeper middle
length toe to the right, split by notches. The old centre leader is gone so the fork reads.

**Crown:** the flat top is two lobes with a notch and two lit leaf tips standing out; the left
and right edges are round lobes with notches between them (the straight runs at the top left,
the left and the right are gone); the underside hangs in three lobes, the leaves overlap each
limb where it enters, and a short piece of the right limb shows through the low right of the
crown. A lit lump of the right mass rises into the level dark underside at the top mass's right
end. New edge pixels took mirrored tones of the pixels inside them, so no new texture was drawn.

**Fall:** the same pixels through FT1's map, then a mass level evening of the lit gold: a lone
pixel whose four neighbours all differ takes their most common body tone (167 pixels). Fall and
spring share silhouette and trunk; only inner tones differ. The fruit was left as it was; the
three spots still sit on the crown.

**Left for a leaf-level pass:** single leaf shapes along the new lobes (the mirrored fills are
plain), the highlight rhythm on the top lobes, the knot and bark plates (still placed rather than
drawn), the limb glimpse's join with the leaves round it, and the fall's gold to bloom rhythm.

Review: `art-source/build/review/ft1b-apple.png` (`review_ft1.py` now takes an output path).

## Package FT2 (2026-12-11): apricot tree finish, structure pass

The second fruit tree, by FT1's method; a px shape pass (FT2b) follows.

**Method:** `art-source/plants/apricot-seed.py`, the apple's seed adapted to the airy crown.
PT1b's apricot leaf pixels and the outline touching them are the masses (five separate masses
plus a small one added on the centre leader); each mass grows out one or two pixels with a
noise edge but never into a neighbour, so a sky gap of three pixels or more stays between
them. PT1b's thin trunk and limbs are dropped for a drawn wood layer that carries the masses: a
stout trunk (the apple's 10 px) forking at y 53 into three limbs that branch to each mass
(eight limb curves), shown in the sky gaps and over each mass's lowest rows; three root toes
with the long one to the right (the apple's is left). Bark: the apple's plates, longer and
softer. Nine clumps shade the masses, each lit on its own, with little shade going down.

**Leaves, the Stardew way (owner feedback on the apple, received mid package):** each leaf reads
on its own. The stamps are one pointed leaf 4 to 5 px long in seven orientations (`apricot-d`,
`-dr`, `-dl`, `-r`, `-l`, `-ur`, `-ul`; none straight up), each with a lit upper edge (+2), body
(+1) and a dark lower side (-2), the mass between leaves a step down. Placed on a jittered 4 by
3 px lattice, each pointing out and down from its clump's centre, top to bottom so lower leaves
lie in front; tips may poke two pixels past the mass, so the silhouette is saw toothed; lone
tip pixels are dropped. This replaced first drafted hanging tuft stamps and hanging points.

**Files:** `plants/apricot.png` (48x80, anchor (24, 79)) with `apricot-mass.png`,
`apricot-wood.png`; `apricot-fall.png` with `apricot-fall-mass.png`, `apricot-fall-wood.png`;
`fruit-on-apricot.png` (5x6); the seven stamps and `stamps/apricot.list`.
`palette/materials.txt` gains `amber,bloom,bark` (fall) and `amber,gold,bark,leaf` (fruit).
`plants/review_ft1.py` takes `--species` (and `--src`) and shows the finished apple beside
another species. No new colours.

**Seasons:** spring and summer are the one picture through `home` and `home-summer` (PT1b's
apricot is mid then dark green, which the variants give). Fall is its own picture, `leaf` steps
mapped to core ramps: outline `bark` 0, steps 1 to 4 `amber` 0 to 3, step 5 `bloom` 1, step 6
`amber` 4. Winter is the shared bare tree.

**Fruit:** one small pale yellow orange apricot on `amber` (outline a1, body a4, shade a3, lit
`gold` 3 with a g4 fleck), a bark stem and a leaf pixel. Spots (top left in the cell): (34, 29)
on the right low mass, (8, 25) on the left mass, (19, 9) on the top mass; the first is used
alone.

**Judgement calls:** the masses were grown past PT1b's (its balls on sticks read as pompoms on
a candelabra) and a small centre mass added, but a first try that grew them freely closed the
crown into the apple's dome, so the gaps are kept by rule; the trunk is the apple's stout one,
not PT1b's thin stem; two fix rounds were used.

**For the shape pass (FT2b):** the trunk is long, straight and plain below the fork (give it a
lean, a knot or bulge and a fissure, uneven toes); the centre leader's glimpse in the top mass
reads as a square block; the limbs run as smooth even curves (kinks, a thicker left limb, a
broken twig); the top mass and the right mass nearly touch at their join; the top mass's top
edge still has a few flat runs between tips; even out leaf noise at mass level where leaves
pile into speckle (the lit top of the top mass).

Review: `art-source/build/review/ft2-apricot.png` (`review_ft1.py --species apricot`: the
player, our summer oak, the finished apple and the apricot in spring, summer, fall and with three
fruit at 4x; an 8x crop of the apricot crown beside the oak's; all at 1x on grass).

## Package FT1c (2026-12-11): apple leaves

**Owner ruling (2026-12-11, for all six fruit trees):** "make the leaves more like Stardew;
there leaves show much more than for us." On the apricot after FT2: "better but not enough,
make more like Stardew." The leaf rule every species follows, judged at 1x and 4x beside the
Stardew reference crop at the same scale:

1. Coverage: the whole crown is leaves, edge to centre, every leaf readable; no flat or soft
   patch anywhere inside.
2. Contrast: each leaf sits on the darkest leaf tones in the gaps between leaves and has a
   bright lit edge, so the full leaf ramp is used per leaf (dark gap, mid body, bright edge).
3. Direction: leaves point outward and downward from the crown centre, an overlapping fan:
   top leaves up and out, lower leaves hanging down.
4. Shading by mass still: the lit top left leaves get the brightest edges, the lower right
   ones sit darker overall but stay readable one by one.
5. Outline: saw toothed all round from leaf tips, the dark outline following each tip.

**Method:** a scratch script over the FT1b PNG (the seed stays frozen; its docstring notes
FT1c), so the FT1b trunk, limbs, limb glimpse and silhouette stay. The zone is a one pass 3x3
blur of the FT1b leaf steps, stretched 1.8 about its mean and shifted 0.6 down (the masses'
light top left and dark underside kept at mass level). Leaves are the apricot's method with
smaller stamps: one pointed leaf 3 to 4 px long, 2 px wide, in seven orientations (as
`apricot-d`, `-dr`, `-dl`, `-r`, `-l`, `-ur`, `-ul`), lit edge +2, body at the zone, dark
side and gaps 2 to 3 steps down; on a jittered 3 by 2 px lattice (against the apricot's 4 by
3) for full coverage; direction by `pick()` from the crown centre (24, 24) with a lean down
growing below the centre; rim leaves added on every third outline pixel, pointing out, so the
tips poke up to two pixels past the FT1b outline; lone tip pixels dropped; then the outline.
Four short branch bits (bark 4 into bark 2, a dark leaf pixel under) show in the crown's dark
pockets. No mass level evening was needed. Fall is the same pixels through FT1's fall map.

**Files:** `art-source/plants/apple.png`, `apple-fall.png` (same silhouette and trunk);
`review_ft1.py` (new apple fruit spots; for the apple it shows the apricot beside it). The
working layers (`apple-mass.png` and others) are left as FT1 made them, as after FT1b.

**Fruit:** the three spots moved onto lit leaves: (31, 18) right mass, (7, 20) left mass,
(19, 35) low front mass (were (33, 22), (7, 24), (19, 37)); the first is the one used alone.

**Judgement calls:** a first pass with the apricot's own stamps and contrast (4 to 5 px
leaves, gaps one step down) read as streaks on soft masses, softer than the reference, so
after the owner's second ruling leaves were made smaller and denser and the gaps darker. Our
crown stays lighter than Stardew's on its lit side (our `leaf` ramp's top is pale); the fall's
gold reads busier than the spring at 4x; the branch bits read grey in fall (the variant).

**Left over:** the apricot needs the same push (coverage, darker gaps, smaller leaves); the
other four species take this rule from their structure pass.

Review: `art-source/build/review/ft1c-apple.png` (`review_ft1.py
art-source/build/review/ft1c-apple.png`: the apricot beside the apple, an 8x crop of the apple,
the oak and the apricot crowns).

## Package FT2b (2026-12-11): apricot shape pass

The px shape pass on the FT2 apricot, shape level only, judged at 8x against the oak and the
finished apple. `art-source/plants/apricot.png` and `apricot-fall.png` are now the source;
`apricot-seed.py` is frozen (it refuses to write over them; `--out` for a trial).

**Method:** a scratch script over the FT2 PNG: the FT2 leaf pixels kept as they were, the old
wood removed, its pixels inside a mass filled from their leaf neighbours, the wood redrawn as
shaded limb curves (lit left, dark right, bark plates) under the masses, then the outlines.

**Trunk:** leans left going up (the apple leans right), a bulge with a knot low on its left
side, a broken fissure line with a jog down its face, and three toes: a long low toe to the
right, a medium one to the left and a short front one, split by notches.

**Limbs:** the left limb is thicker and kinks steeper half way; the centre limb kinks right
then left; a broken twig with a blunt end stands off the right limb in the sky gap. One limb
glimpse shows through the top mass's low right, where the limb to the top mass enters it. The
centre leader's square block in the top mass is gone (filled with leaves).

**Masses:** the top mass's low right lobe is pulled in and the right mass's top left corner cut,
so a clear sky gap opens between them; the top edge gets a notch and small lobes so no flat
runs are left. The masses stay separate with sky between them and the limbs showing (the airy
crown, owner's ruling).

**Fall:** the same pixels through FT2's fall map; the wood is the same bark steps in both, so
the fall limbs stay brown. Fall and spring share silhouette and trunk.

**Fruit:** the three spots moved onto lit leaves: (32, 26) right mass, (4, 26) left mass,
(14, 7) top mass (were (34, 29), (8, 25), (19, 9)); the first is the one used alone.
`review_ft1.py` carries the new spots.

**Leaves:** the FT1c leaf push was not applied: the owner judged the apple's FT1c leaves as
streaks, not single drawn leaves, so the apricot keeps FT2's leaves and waits for the hand drawn
leaf pass being worked out on the apple first.

**Left over:** the leaf pass; the trunk's bark plates are still placed, not drawn; the knot is
small at 1x.

Review: `art-source/build/review/ft2b-apricot.png` (`review_ft1.py --species apricot`, the
finished apple beside it).

## Package FT1d (2026-12-11): apple hand drawn leaves

**Owner (2026-12-11, on FT1c):** "leaves look like streaks and not like individually drawn
leaves; worth doing a hand draw pass." FT1c's procedural leaf grid is dropped. This method
replaces FT1c's leaf rule where they differ; the other five species copy it.

**The leaf rule (looked at beside the Stardew apple at the same scale, look only):**

1. Each leaf is a solid small shape, 4 to 5 px long and 2 to 3 px wide, in three tones: a dark
   edge on its shaded side, a mid body, a highlight of 1 to 3 px at its lit end or upper edge.
   No 1 px lines on dark (that is hatching).
2. The mid tones carry the crown; the darkest leaf tone shows as 1 px gaps under leaves, not as
   flat areas.
3. The highlight is the warm end of `leaf` (`leaf` 5, an olive yellow green, `leaf` 6 only on
   the brightest few); no new colours and no other ramp were needed. Our gaps stay a little
   cooler than the reference's (the `leaf` ramp's dark end is teal).
4. Leaves overlap in layers, back leaves darker, lit leaves on top, each placed by hand, not on
   a lattice; tips stand past the silhouette all round.

**Method (copy per species):**

- `art-source/stamps/<species>-leaves.list`, written by hand in two parts. A leaf library of ten
  grids (`.` empty, `o` dark edge, `m` body, `h` highlight): `u`, `ur`, `r`, `dr`, `d` and the
  mirrors `ul`, `l`, `dl`, a small filler `s` and a broad `f`. Then the placements, one line a
  leaf, `<leaf> <cx> <cy> <tone>` (the leaf's centre in the cell), chosen leaf by leaf: a back
  layer of deep leaves over the whole crown, a middle layer per mass (mid on the upper left of
  each mass, shade on the right and underneath), leaves in the dark pockets between masses so
  they read as leaves, a rim of leaves pointing out all round, then a front layer of lit leaves
  on the upper left of each mass. Direction follows place: up and out on top, out at the sides,
  drooping below. Tones give `o`, `m`, `h` as `leaf` steps: D (1, 2, 3), S (2, 3, 4),
  M (2, 4, 5), L (3, 4, 5), B (4, 5, 6). `tip <x> <y>` adds a one pixel spike past the rim (the
  outline turns it dark, the saw toothed edge); `bark <x> <y> <step>` a branch bit in a gap.
  The apple has 213 leaves, 21 tips and six branch bit pixels.
- `art-source/plants/leaves_hand.py <species> --base <png>` composites the list onto a base
  picture holding the silhouette and the wood (the apple: the FT1b picture, git `977ed2e1`). The
  crown is filled with `leaf` 1, each leaf drawn in list order with a cast shade (`leaf` 1) on
  the pixel under each of its lower pixels, so it parts from the leaves behind it; tips may stand
  three pixels past the silhouette, lone tip pixels are dropped, a tip joined only by a corner
  gets an edge neighbour, then the outline, the wood (kept as the base had it) and the branch
  bits. It writes `<species>.png` and `<species>-fall.png` (FT1's fall map), refusing to write
  over them without `--force` (`--out` for trials).
- Cleanup of the PNG (px, at 8x region by region): a sweep turned the pixels whose four
  neighbours all share one other tone into that tone (7) and lone `leaf` 1 holes among lit leaves
  into a step below their darkest neighbour (12); by hand, a vertical gap seam in the top mass
  (x 16, y 7 to 9) was broken. No 4 by 4 flat area is left. Then the fall picture is mapped
  again from the cleaned spring picture through FT1's map, so the two stay in step (branch bits
  and wood are `bark`, unchanged).

**Fix round (one used):** the first composite left a flat dark pocket between the masses and a
flat dark lower right, and leaves merged into each other; the cast shade, three mid leaves in
the pocket, mid tones for the low right leaves and the rim leaves with tips fixed them.

**Files:** `art-source/plants/apple.png`, `apple-fall.png` (same silhouette and trunk; the
crown is the FT1b silhouette plus the leaf tips); `art-source/stamps/apple-leaves.list`;
`art-source/plants/leaves_hand.py`. The old stamps (`apple-a` to `-c`, `apple.list`) and the
working layers stay as FT1 made them.

**Fruit:** the spots stay (31, 18), (7, 20), (19, 35), each on a lit leaf.

**Judgement:** at 1x and 4x the crown now reads as single small leaves with a saw toothed edge,
close to the reference's texture; it stays lighter and a little cooler than the reference (our
`leaf` ramp), and its mass shading is softer than the oak's clumps (the apple's dense crown, as
the reference). The fall's gold reads busier than the spring at 4x (FT1c's leftover, still).

**Left over:** the fall could take a gold only evening at mass level; the right underside is
still the darkest part and could take two or three more mid leaves; the other five species take
this method (the apricot first, its leaves still FT2's).

Review: `art-source/build/review/ft1d-apple.png` (`review_ft1.py --species apple
art-source/build/review/ft1d-apple.png`). The comparison with the Stardew crown at the same
scale was looked at in the session scratchpad only, never written to the repo.

## Package FT1e (2026-12-11): apple leaves, second hand round

**Coordinator's critique of FT1d (beside the Stardew apple at the same scale, look only):** the
leaves were about 3 px and read as fine mottling; their directions were mixed (noise); the dark
gaps did not part them; the outline spikes were 2 px L shapes; the `leaf` ramp is teal at the
dark end. This round replaces FT1d's leaf rule where they differ; the other five species copy
this one.

**The leaf rule, revised:**

1. Each leaf is 5 to 7 px long and 2 to 3 px wide: a broad base, a pointed tip, a highlight
   streak along the upper edge toward the tip, the dark edge on the underside. About 100 leaves
   cover the crown (the apple: 107), not 200.
2. Flow by band, not a star: on top the leaves point up and out, in the middle out to the side,
   below they hang (down, leaning a little left or right so they do not stack in columns). The
   middle column of each band takes the plain direction (`u` on top, `d` below). A first trial
   pointed every leaf away from one crown centre and read as a starburst.
3. Each leaf casts the gap tone on the pixel under and the pixel right of each of its pixels
   (light from the upper left), so every leaf is parted by a crisp dark line.
4. Rim leaves point along the outward normal of the silhouette and may stand 2 px past it; the
   outline turns what stands out into dark pointed spikes. Pointed tips (`tip` lines): a 2 px
   base on the rim and a 1 px point past it, all outline, about every 4 px along the top and
   sides; never a lone corner joined pixel.
5. Tones as FT1d (D, S, M, L, B); a D leaf shows only its body and highlight, so pockets take
   S leaves, not D.

**Method (copy per species):**

- The library in `art-source/stamps/<species>-leaves.list` is redrawn at the new size: `u`,
  `ur`, `r`, `dr`, `d` and the mirrors `ul`, `l`, `dl` (5 to 7 px), and a small filler `s`.
- Placements in four layers: a back layer of deep leaves about 4.5 px apart over the crown, a
  rim layer about 4.5 px apart along the silhouette (S, M on the lit upper left, D below), a
  middle layer of S and M leaves, then pocket leaves by hand in every flat dark pocket (a 3 by 3
  area of gap tone), then a front layer of L and B leaves on the upper left of each mass. For
  the apple a scratch script drafted the back, rim, middle and front layers from these rules
  (spacing, band direction, light per mass); the pocket leaves, the leaning of the hanging
  middle column and the tips were then set by hand. Leaves that changed two pixels or fewer
  when left out were removed (22), which is how the count came down to 107.
- `leaves_hand.py` (FT1e changes): the cast shade on the right as well as below, `REACH` 2, and
  a pointed tip joined by one edge is kept (only corner joined pixels are dropped).
- Cleanup at 8x region by region (px): FT1d's orphan sweep (23 uniform orphans, 13 lone holes),
  then five pixels by hand breaking two vertical gap seams in the top mass (x 23, y 7 to 18;
  x 27, y 6 to 9). Then the fall picture is mapped again from the cleaned spring picture through
  FT1's map, so spring and fall stay in step.

**Colour, two versions for the owner:**

- (a) the source: `art-source/plants/apple.png` and `apple-fall.png` on the `leaf` ramp as
  before.
- (b) a warm green review render only, `art-source/build/review/ft1e-apple-warm.png`: `leaf`
  steps 0 to 6 mapped to `turf` 0, `turf` 1, `turf` 2, `meadow` 1, `turf` 3, `turf` 4,
  `turf` 5 (existing colours; `turf` and `meadow` are already one material group in
  `materials.txt`, so no new group was needed). A first mapping up to `turf` 6 was too bright
  and lime. The olive `meadow` 1 as the dark edge warms the crown; the gaps stay a dark blue
  green, since the palette has no near black olive.

**Judgement:** at 8x every leaf reads on its own, the flow reads top up, sides out, below
hanging, and the outline is spiked with pointed tips, close to the reference's texture; the
masses now read as one leafy mass, as the reference does, softer than FT1b's lobes. Version (a)
stays cooler and a little lighter than the reference; (b) is nearer its hue but brighter and
still not as dark; neither is a clear winner, so (a) stays the source and the owner chooses.
The underside (x 20 to 26 and 36 to 42, y 40 to 47) is the darkest part, flat gap tone in a few
3 by 3 areas, as the reference's shaded underside.

**Fruit:** the spots stay (31, 18), (7, 20), (19, 35).

**Left over:** if the owner picks (b), map the PNGs to it (a `<species>-warm` variant or the new
ramp mapping in `leaves_hand.py`) and decide whether the fall keeps FT1's map; a near black
olive would need a palette addition (an ADR level palette change, not done); the other five
species take this method.

Review: `art-source/build/review/ft1e-apple.png` (`review_ft1.py --species apple
art-source/build/review/ft1e-apple.png`) and `ft1e-apple-warm.png` (`--src` a folder with the
warm render). The comparison with the Stardew crown at the same scale was looked at in the
session scratchpad only, never written to the repo.

## Package FT1f (2026-12-11): warm leaves

**Owner ruling (2026-12-11):** the fruit trees' leaves use warm greens, version (b) of FT1e
(`leaf` steps 2 to 6 as `turf` 2, `meadow` 1, `turf` 3, `turf` 4, `turf` 5), plus one new near
black olive for the gaps between leaves and the crown's darkest step, so the leaves pop the
Stardew way. This holds for all six fruit trees.

**Palette:** one entry appended, `olive` 0 (index 242, letter `d`, HSV (66, 80, 12), `#1c1f06`),
by the append only rule (`make_palette.py`, lock checked, no existing colour changed). A core
ramp, never in a variant, so the gaps are the same in every season. Its value sits just under
`turf` 0 (12 against 14), so it reads as near black beside it, and its hue is olive, not teal.
`materials.txt` gains `turf,meadow,olive,bark` (the crown and wood), `gold,bloom,olive,bark`
(apple fall), `amber,bloom,olive,bark` (apricot fall) and `fruit,bark,turf,olive` (the fruit's
leaf). The `README.md` ramp table lists it.

**Mapping (one map, `WARM` in `plants/leaves_hand.py`):** `leaf` 0 (outline) and 1 (gaps) to
`olive` 0; 2 to `turf` 2; 3 to `meadow` 1; 4 to `turf` 3; 5 to `turf` 4; 6 to `turf` 5. `turf`
has no variant, so spring and summer differ only where `meadow` 1 sits (the leaves' dark
edges, a touch more olive in summer).

**Fall:** FT1's gold map with the gaps and the outline on the olive: 0 and 1 to `olive` 0, 2 to
`gold` 1, 3 to `gold` 2, 4 to `bloom` 1, 5 to `gold` 3, 6 to `gold` 4. Three were compared at 6x
and 1x: the olive gaps with `gold` 1 for step 2 (chosen: crisp, gold leaves on near black, as
the green), `bark` 0 gaps (read plum red) and the olive with `gold` 0 for step 2 (muddier).
Spring and fall come from the same cleaned leaf picture, so they stay in step (checked: the
FT1e fall equals the cleaned spring through FT1's map).

**Files:** `plants/apple.png`, `apple-fall.png` remapped (pixels otherwise unchanged);
`fruit-on-apple.png` (its leaf pixels `leaf` 0 and 5 to `olive` 0 and `turf` 4);
`plants/leaves_hand.py` now writes the warm set and the olive fall directly (`WARM`, `FALL`,
the apricot's orange in `FALL_BY`); rerun on the FT1b base it reproduces the apple but for the
41 cleanup pixels.

**Judgement:** at 1x and 8x the leaves now pop on near black gaps, close to the reference's
read; our greens stay brighter and a little lighter than its, as (b) did. The olive is 37 % of
the picture's pixels (the old gap and outline share), which is what gives the pop.

Review: `art-source/build/review/ft1f-apple.png` (`review_ft1.py --species apple
art-source/build/review/ft1f-apple.png`). The side by side with the Stardew crown was looked at
in the session scratchpad only.

## Package FT2c (2026-12-11): apricot hand drawn leaves

The apricot's leaves by the FT1e method, in FT1f's warm colours, composited onto the FT2b
picture (git `9518f8d8`): trunk, limbs, limb glimpse and the airy masses with their sky gaps
unchanged.

**Method:** `art-source/stamps/apricot-leaves.list` with the apple's FT1e library (5 to 7 px
pointed leaves) and its own placements. A scratch script drafted the back, rim, middle and front
layers by FT1e's rules, per mass: the five masses (top, left, centre, low left, right) each with
its own height bands (top up and out, middle out to the side, below hanging, the middle column
plain `u` or `d`) and its own light (upper left lit). Rim leaves point along each mass's outward
normal, so their tips stand past each mass's outline; the flat dark pockets got hand set pocket
leaves; leaves that changed two pixels or fewer when left out were removed (25 of 123, leaving
98). Pointed tips (a 2 px base and a 1 px point) were proposed along the tops and sides and the
two that reached into the sky gap over the trunk dropped, leaving 13. `leaves_hand.py apricot
--base <FT2b>` writes the warm spring and the orange fall.

**Cleanup:** FT1d's orphan sweep on the warm picture (17 uniform orphans, 17 lone holes); then
the fall mapped again from the cleaned spring, so the two stay in step. No vertical gap seams
were left to break by hand.

**Fall:** FT2's orange map with the gaps and the outline on the olive: steps 0 and 1 to
`olive` 0, 2 to `amber` 1, 3 to `amber` 2, 4 to `amber` 3, 5 to `bloom` 1, 6 to `amber` 4
(`FALL_BY` in `leaves_hand.py`).

**Fruit:** the spots stay (32, 26), (4, 26), (14, 7), each on lit leaves (checked: within a
tenth of a step of the best lit spot nearby). `fruit-on-apricot.png`'s leaf pixels moved to the
warm set (`leaf` 0 and 5 to `olive` 0 and `turf` 4); `materials.txt` gains
`amber,gold,bark,turf,olive`.

**Files:** `plants/apricot.png`, `apricot-fall.png`, `fruit-on-apricot.png`,
`stamps/apricot-leaves.list`. The FT2 stamps (`apricot-d` and the rest, `apricot.list`) and the
working layers stay as FT2 made them.

**Judgement:** at 1x and 8x every leaf reads on its own on the olive gaps, the masses stay
separate with the limbs showing, and the fall reads orange with a darker red brown shade. Beside
the Stardew apricot (look only) ours is airier by the ruling and lighter in its greens, as the
apple. One fix round used (two tips in the gap dropped, the sweep).

**Left over:** the top mass's middle band is mostly level `r` and `l` leaves, which reads a
little streaky at 8x; a few more drooping leaves on the masses' undersides would bring it nearer
the reference's hanging clusters; the other four species take this method.

Review: `art-source/build/review/ft2c-apricot.png` (`review_ft1.py --species apricot
art-source/build/review/ft2c-apricot.png`). The side by side with the Stardew apricot was looked
at in the session scratchpad only.

## Package FT3 (2026-12-11): cherry tree finish, structure pass

The third fruit tree, by the apple's and the apricot's method; a px shape pass (FT3b) and hand
drawn leaves (FT3c) follow.

**Method:** `art-source/plants/cherry-seed.py`. PT1b's cherry leaf pixels and the outline touching
them are the mass map; its two inner slits of sky are closed to dark pockets (dense, as the
apple) and three small lumps break the straight right side. Nine clumps shade the four masses
(top, right, left, low front), lit on the upper left, with a stronger dome contrast than the
apricot's so the masses part at 1x, and shade going down the tall crown. Leaves: the apricot's
seven pointed stamps, reused (no new stamps), on its 4 by 3 lattice (`stamps/cherry.list`).
The crown is written straight in FT1f's warm set (`WARM`: olive gaps and outline, `turf` 2 to
5, `meadow` 1).

**Trunk, its own character:** it bows right low down and comes back left to a fork at y 61
(the apple leans right, the apricot left), a tall central leader into the top mass (the
cherry's upright habit) between two side limbs, a short low limb to the right, a twig into the
left mass; a wide shallow flare of four short toes (no long toe). Bark: smooth, with the
cherry's horizontal lenticel bands as short dark dashes every three to four rows, no fissures.

**Seasons:** summer is `cherry.png` through `home-summer` (the mid green; the peach is to be
the light one). Spring is the sibling `cherry-spring.png`: the same green with small five
petal clusters (a plus of petals round a darker heart, some with diagonal petals) on a jittered
3 by 3 lattice, petals `root` 3 to 5 by the zone's light and `linen` 3 on the lit tops, hearts a
step darker; the deep pockets mostly stay green, about one cluster in twenty is skipped so green
shows through. `bloom` is the buttercup yellow, so the pink is PT1b's `root` (a land ramp:
unchanged in the `home` variants, a future region variant would recolour it). Fall is the
sibling `cherry-fall.png`: 0 and 1 to `olive` 0, 2 to 4 `cloth` 0 to 2, 5 `cloth` 3, 6 `fruit`
3. Each sibling has its own `-mass` and `-wood` layers. `materials.txt` gains
`turf,meadow,olive,bark,root,linen`, `cloth,fruit,olive,bark` and `fruit,bark,turf,olive`.

**Fruit:** `fruit-on-cherry.png`, 7 by 7: two dark red cherries (4 by 4 each, `fruit` 0
outline, 2 body, 1 shade, a 4 fleck), the right in front, on a forked `bark` 1 stem with a
`turf` 4 and olive leaf. Spots: (30, 26) on the right mass, (19, 8) on the top, (19, 39) on the
low front (PT1b's, which still sit on the new crown); the first is used alone.

**Judgement calls:** two fix rounds: the first draft's trunk was too pale and plugged into a
flat crown bottom (fork lowered to y 61, bark darker), its crown read lime and as one cone
(darker base, stronger dome light), its blossom too sparse (denser lattice, fuller clusters),
and its leader glimpse a square block mid crown (dropped, a shape pass call).
`review_ft1.py` gains the cherry's spots and reads a `<species>-spring.png` sibling for spring
when there is one.

**For the shape pass (FT3b):** the top tapers to a point at rows 2 to 4 (round it into two or
three lumps, a few lit tips); the left side below the top mass and the bottom edge run straight
for several pixels; the flare reads as a pale flat triangle (darker toes, notches between them);
the fork's join to the crown is a flat line (let the leaves overlap the limbs); add a glimpse of
the leader through the crown; a knot or bulge on the bow. The blossom is procedural speckle at
8x: in FT3c the clusters should be hand placed with the leaves, clumped by mass. Fall's lit
tops in `fruit` 3 are a little bright.

Review: `art-source/build/review/ft3-cherry.png` (`review_ft1.py --species cherry`: the player,
our summer oak, the finished apple and the cherry in spring, summer, fall and with three fruit
at 4x; an 8x crop of the cherry crown beside the oak's; all at 1x on grass).

## Package FT3b (2026-12-11): cherry shape pass

The shape pass on the FT3 cherry, shape level only (no single leaves; FT3c draws them), judged
at 8x against the oak and the finished apple. `art-source/plants/cherry.png`,
`cherry-spring.png` and `cherry-fall.png` (and their `-mass`, `-wood` layers) are now the
source; `cherry-seed.py` is frozen (it refuses to write over them; `--out` for a trial).

**Method:** a scratch copy of the seed with new geometry (as FT2b, a script, not hand pixels),
written once into the three pictures so they share silhouette and trunk exactly.

**Crown:** the box on a stick is gone. The silhouette is now the union of fifteen clumps with
small bumps on their rims, so the outline is lobed all round with no straight runs: a tall
rounded crown, widest about two thirds down (y 36 to 40), tapering up to a top of two rounded
lumps (left the higher) with a small third in the dip, carved by three arcs so leaves cannot
square them off. The underside is uneven: the left clumps hang to y 51, the right ones stop at
about y 46. Sky holes inside the crown are closed. Cast shade between clumps is broken by noise
so the masses part without a field of square holes.

**Trunk:** taller below the crown (the crown lifted from y 52 to about 46 on the right). It
leans left going up from a base at x 25 to an asymmetric fork at y 61: the main limb swings
back right and up into the crown (its leader shows once through the crown at y 31 to 35), a
thinner limb goes up left, a twig off the main limb to the right mass. A bulge with a knot on
the right side at y 68; the lenticel bands kept. Three toes (a longer one left, a short right,
a front stub), darker, with notches between them.

**Colour (mass level):** summer to the apple's darker warm green: zone 5 now `turf` 3, the lit
`turf` 4 tips only on the crown's upper left, no `turf` 5. Spring: the blossom clumped by a
coarse noise over the lit masses (thinning toward the right), `linen` 2 for the pale pink,
`linen` 3 on the lit top left, `root` 5 the mid pink, `linen` 1 the shade; green and olive
pockets between. `root` 3 and 4 (the violet steps that read lilac) are no longer used. Fall:
the deep red kept; the `fruit` 3 tops toned to `cloth` 3 except a few tips on the upper left.

**Fruit:** spots unchanged, (30, 26), (19, 8), (19, 39); they still sit on lit lumps.

**Judgement calls:** the palette has no true cherry pink (`root` leans violet, `linen` is
dusty); the pass makes do with `linen` 2 and `root` 5 rather than appending a ramp. Fix
rounds: the first reshape read as a wide dome with square top lumps (leaves past the mass
squared them; the top arcs had cut the lower sides too), then too pale a spring.

**Left over (FT3c):** the hand leaves and hand placed blossom clusters; `stamps/cherry.list`
is stale (the FT3 crown) until `cherry-leaves.list` replaces it; the right masses' blossom is
thin; the left limb is a 1 px line between crown and fork.

Review: `art-source/build/review/ft3b-cherry.png` (`review_ft1.py --species cherry
art-source/build/review/ft3b-cherry.png`).

## Package FT3c (2026-12-11): cherry hand drawn leaves and pink ramp

The cherry's leaves by the FT1e method in FT1f's warm colours, composited onto the FT3b picture
(git `dcece4b8`): silhouette, the two top lumps, trunk and the leader glimpse unchanged.

**Leaves:** `art-source/stamps/cherry-leaves.list` with the apple's library and its own
placements. A scratch script drafted the back, rim and middle layers by FT1e's rules over eight
masses (two top lumps, upper middle, left, centre, right, low left, low right), each with its own
height bands and light (upper left of each mass lit, the crown lit toward the top left, darker
going down), skipping middle leaves over FT3b's dark seams so the masses still part. Rim leaves
on the underside hang inside the outline, so the right underside stays higher than the left.
Pocket leaves went into 4 flat dark pockets; leaves changing two pixels or fewer were removed
(39), leaving 101, plus three lit leaves set by hand under the fruit spots and 19 pointed tips
along the top and sides. Cleanup: FT1d's orphan sweep (17 orphans, no lone holes), then the fall
mapped again from the cleaned summer.

**Fall:** `FALL_BY["cherry"]` in `leaves_hand.py`: steps 0 and 1 to `olive` 0, 2 to 4 `cloth` 0
to 2, 5 `cloth` 3, 6 `fruit` 3. No leaf uses step 6, so five lit tips on the upper left were set
to `fruit` 3 by hand (FT3b's few bright tips).

**Pink ramp (owner ruling 2026-12-11):** `blossom`, letter `p`, entries 243 to 245, appended by
the append only rule (`make_palette.py`, lock checked, no existing colour changed): `p0`
`#e66594` the saturated cherry pink, `p1` `#faafc3` the light pink, `p2` `#ffe6ea` the near
white highlight (hues 338 to 350, rose, not lilac or dusty). Core, never in a variant.
`materials.txt` gains `turf,meadow,olive,bark,blossom`; the README ramp table lists it.
`root` and `linen` are no longer used in the cherry.

**Spring:** `cherry-spring.png` is the cleaned summer with 95 small blossoms (five shapes of 3
to 5 px: light petals, a white highlight on the upper left, a saturated pink shade and heart)
in 13 clumps placed by hand per mass, denser and lighter on the lit upper left, shaded (pink
heart turns olive) low on the right; the thin right masses now carry clumps too. Each blossom
casts an olive pixel under and right of it where it overlaps an earlier one, so they part as
the leaves do; no petal sits on the outline, so the silhouette keeps its dark edge. Green
leaves and olive pockets show between the clumps.

**Limb:** the left limb between crown and fork (y 52 to 58) is now two pixels of bark (`bark`
4 lit, 2 and 3 shade) inside its outline in all three pictures.

**Fruit:** spots unchanged, (30, 26), (19, 8), (19, 39), each on a lit leaf (within half a
step of the best lit spot nearby).

**Files:** `plants/cherry.png`, `cherry-spring.png`, `cherry-fall.png`,
`stamps/cherry-leaves.list`, `plants/leaves_hand.py`, the palette files and `materials.txt`.
`stamps/cherry.list` is marked superseded (the frozen seed's input only); the `-mass` and
`-wood` layers stay as FT3b left them.

**Judgement:** beside the apple at 1x and 8x the leaves read one by one on the olive gaps with
the apple's size and density; the crown reads more as one leafy mass than FT3b's lumps, as the
apple does. Beside the Stardew cherry (look only) our spring is greener, by the ruling (green
pockets between clumps), and a lighter pink. One fix round on the leaves (tone and density) and
two on the blossom (coverage, then parting and the outline).

**Left over:** the middle right of the summer crown is a little even in tone; the spring could
take a few more clumps on the lower left if the owner wants it pinker; fallen petals under the
tree are not drawn (not in scope).

Review: `art-source/build/review/ft3c-cherry.png` (`review_ft1.py --species cherry
art-source/build/review/ft3c-cherry.png`). The side by side with the Stardew cherry was looked at
in the session scratchpad only.

## Package FT3d (2026-12-11): cherry spring all blossom

Owner ruling (2026-12-11): cherry blossom comes before the leaves, so the spring crown shows no
green. Only `cherry-spring.png` changed; summer, fall, the trunk and the limbs are as FT3c left
them, and the silhouette and every non green pixel are unchanged.

**Method:** a scratch script replaced each of the 425 `turf` and `meadow` pixels. Each pixel's
light is its old leaf step plus its place in the crown (lit upper left, darker low right). The
gaps fill first: `p0` where lit, `cloth` 2 (a dark pink brown, the deep pink shade) in the
middle tones, `olive` 0 deep in the underside. Small blossoms then sit on a staggered three
pixel lattice inside the old leaf area: a plus of `p1` petals with `p2` on the top and left arms
where lit, a `p0` heart in the shade, and `p0` petals with a `cloth` 2 heart on the shaded
underside, so flowers read one by one on the darker gaps. FT3c's hand placed blossoms stay.

**Check:** `px lint` shows bark, cloth, olive and blossom only (no `turf` or `meadow` pixel);
`materials.txt` gains `olive,bark,blossom,cloth` so the cloth shade is not read as an edge.
`px check-all` clean.

**Left over:** the lattice is regular in places on the lower left; a hand pass could break it
up if the owner wants. Fallen petals are still not drawn.

Review: `art-source/build/review/ft3d-cherry.png` (`review_ft1.py --species cherry
art-source/build/review/ft3d-cherry.png`).

## Package FT4 (2026-12-11): orange tree finish, structure pass

The fourth fruit tree, structure pass only (cut short at the session's end after two fix
rounds); a px shape pass (FT4b) and hand drawn leaves (FT4c) follow.

**Method:** `art-source/plants/orange-seed.py`, by the cherry's method, with FT3's lesson
applied from the start: the crown is not read off the PT1b grid (its right side runs straight)
but is the union of eleven clumps with bumps all round their rims (top mass three clumps, right
three, left three, a low front lobe two), PT1b's ball scaled to the apple's crown size, sky
holes filled. The underside is uneven: the left mass hangs to about y 46, the right stops near
y 41. Leaves: the apple's small tufts reused (`stamps/orange.list`, no new stamps; an orange's
leaves are small, glossy and dense). Colour: FT1f's warm set a step darker (`DARK`: olive gaps
and outline, `turf` 1 and 2, `meadow` 1, `turf` 3, lit tips `turf` 4), so it reads darker and a
little bluer than the apple.

**Trunk:** long; it bows left low down and comes back right (apple right, apricot left, cherry
bows right). Asymmetric fork: the right limb parts low (y 58), the leader and the left limb at
y 53, a twig into the left mass. Smooth grey brown bark with short fissure strokes and a knot
on the left of the bow at (21, 64). Three darker toes, a long one right behind, a short left, a
front stub, notched between.

**Seasons:** spring is `orange.png` on `home` (also the fruit view, PT1b). Summer is the
sibling `orange-summer.png`: the same crown with 31 small white star flowers (a plus of `linen`
4 lit and `linen` 3 shaded petals round a `bloom` 2 or `gold` 2 eye) in ten clumps by mass,
denser on the lit upper left, an olive pixel under each so they part, none on the outline. Fall
is the sibling `orange-fall.png`, pale yellowing: steps 2 and 3 stay `turf` 2 and 3, 4 to 6
`gold` 2 to 4 (`FALL_BY["orange"]` in `leaves_hand.py`). `materials.txt` gains
`turf,meadow,olive,bark,linen,bloom,gold`, `turf,gold,olive,bark` and `amber,bark,olive,turf`.

**Fruit:** `fruit-on-orange.png`, 6 by 7, the apple's layout on `amber` (outline 0, body 3,
shade 2, a 4 fleck), a bark stem and a dark leaf. Spots PT1b's (16, 9), (33, 22), (10, 26),
which sit on the new crown's lit top, right and left masses. `review_ft1.py` gains the orange's
spots and reads a `<species>-summer.png` sibling for the summer look (the fruit view keeps the
plain crown).

**Fix rounds:** the first draft read as a lollipop on a stick (crown too small, long bare
limbs): the clumps scaled up and the fork raised; then the right low clump raised for the
uneven underside and deeper seams between masses.

**For the shape pass (FT4b):** the three masses still part weakly at 1x (one ball with
speckle): deepen the seams between top, left and right; the limbs between crown and fork are
long and thin, thicken them a little and let leaves overlap them; the knot reads as a hole,
soften it; the fissures read as dashes; check the outline for short straight runs on the upper
right. For FT4c: `leaves_hand.py` writes leaves in `WARM`, so the orange needs a darker per
species map there (as `DARK` here); blossom to be hand placed with the leaves; fall's lit gold
may want one step paler.

Review: `art-source/build/review/ft4-orange.png` (`review_ft1.py --species orange`).

## Package FT4b (2026-12-11): orange shape pass

The shape pass on the FT4 orange, shape level only (no single leaves and no hand placed
blossom; FT4c draws them), judged at 8x against the finished apple. `art-source/plants/orange.png`,
`orange-summer.png` and `orange-fall.png` (and their `-mass`, `-wood` layers) are now the source;
`orange-seed.py` is frozen (it refuses to write over them; `--out` for a trial).

**Method:** as FT3b, a scratch copy of the seed with new geometry, written once into the three
pictures so they share silhouette and trunk exactly (`stamps/orange.list` rewritten with them),
then one px touch up (a one pixel spike on the top edge).

**Crown:** the three masses and the front lobe now read as separate lumps at 1x. Each mass is
shaded as one dome as well as by its clumps (half and half), a dark seam band one to two pixels
wide runs where a mass meets one in front of it, and full cast shade falls only across masses;
inside a mass the clumps step down softly, so the web of dark lines is gone. The low clumps
moved down (the left hangs to about y 49, the front lobe to 47, the right still stops highest),
and a small right lobe hangs over the right limb. No straight outline run of four or more: a
bump out in the middle of top and side runs, a notch in underside runs (the upper right had
three).

**Trunk:** the bow, fork heights and toes kept. Limbs thicker (about 2.7 to 1.5 px radius, was
2.3 to 1.0), and with the lower crown the left limb is hidden and the right one shorter. The
dashes are now three long wavy fissures along the trunk, broken every few rows, each with a lit
ridge on its left. The knot at (21, 64) is a small upright dark lens with a lit lip above left,
not a hole.

**Colour:** `DARK`, `FALL` and the summer flowers unchanged (31 flowers, same placement rule).

**Fruit:** spots unchanged, (16, 9), (33, 22), (10, 26); no lump moved, and they still sit on
the top, right and left masses (the right one beside the front lobe's seam).

**Judgement calls:** the right mass stays the darkest (away from the light), so the right fruit
sits near shade; the right limb's outer edge keeps a four pixel straight run (wood, not
crown). First trial: the seams were two pixels on both sides of every mass edge and the crown
went near black; cut to the far side only.

**Left over (FT4c):** hand leaves (darker per species map in `leaves_hand.py`), hand placed
blossom, fall's lit gold one step paler; some single dark pixels from the leaf tufts remain.

Review: `art-source/build/review/ft4b-orange.png` (`review_ft1.py --species orange
art-source/build/review/ft4b-orange.png`).

## Package FT4c (2026-12-11): orange hand drawn leaves

The orange's leaves by the FT1e method on the FT4b picture (git `bea82010`): silhouette (plus
the leaf tips), trunk, limbs and the fruit spots unchanged.

**Leaves:** `art-source/stamps/orange-leaves.list`, the apple's library with its own placements.
A scratch script drafted the back, rim, middle and front layers over the four masses (top, left,
right, low front lobe), each with its own height bands and a light half FT4b's mass shading and
half a dome per mass (lit upper left, the right mass and the underside darker); middle leaves
skip FT4b's seams. Leaves changing two pixels or fewer were removed (38; three lit leaves set
under the fruit spots stay), then 13 pocket leaves went by hand into the flat dark pockets:
102 leaves (6 B, 19 L, 33 M, 24 S, 20 D, more lit than the apple so the darker map reads
glossy) and about 12 pointed tips, sparser than the apple's so the round crown does not bristle.

**Colour:** `GREEN_BY["orange"]` in `leaves_hand.py`, FT4's `DARK` (steps 0 and 1 `olive` 0,
then `turf` 1, `turf` 2, `meadow` 1, `turf` 3, `turf` 4). The composite is now a `compose()`
function; apple, apricot and cherry rerun from their bases to a scratch path are byte identical.

**Cleanup:** FT1d's orphan sweep (6 uniform orphans, 9 lone holes); no 4 by 4 flat area, two 3
by 3 dark pockets left on the rim only. The crown is redrawn from the gap tone, so FT4b's single
dark tuft pixels are gone. The fall is mapped again from the cleaned spring.

**Summer:** FT4's flowers dropped; 30 white star flowers (FT4's flower: `linen` petals, a `bloom`
2 or `gold` 2 eye, an olive pixel under the right petal) in 14 clumps on the cleaned spring,
denser on the lit upper left, none touching the outline.

**Fall:** `FALL_BY["orange"]` kept: beside the apple's fall the pale gold reads light, not heavy,
so the lit gold was not made paler. **Fruit:** spots unchanged, (16, 9), (33, 22), (10, 26),
each on a lit leaf; the right one nearer shade (the right mass is the darkest, as FT4b).

**Judgement:** at 1x and 8x the leaves read one by one on the olive gaps at the apple's size and
density, darker and bluer than the apple, round and glossy. As with the apple and cherry the
masses read more as one leafy mass than FT4b's lumps. One fix round (pocket leaves, fewer tips).
**Left over:** a darker seam pass if the owner wants FT4b's lumps back; the `-mass` and `-wood`
layers stay as FT4b left them.

Review: `art-source/build/review/ft4c-orange.png` (`review_ft1.py --species orange
art-source/build/review/ft4c-orange.png`).

**Owner look (2026-12-11):** the orange approved as is (leaves, darker green, summer blossom,
fall gold, one leafy crown).

## Package FT5 (2026-12-11): peach tree finish, structure pass

The fifth fruit tree, structure pass only; a px shape pass (FT5b) and hand drawn leaves (FT5c)
follow; `peach-seed.py` is not frozen yet. **Method:** `art-source/plants/peach-seed.py`, by the orange's method with FT3's and FT4's
lessons from the start: the crown is the union of 13 clumps in four masses (top, set right for
the lean; right; left; a low front mass over the limbs), bumps all round the rims, narrow
strands (tall thin ellipses) hanging from every lower rim so the underside is an uneven fringe,
sky holes filled. Each mass is shaded half as one dome and half by its clumps (FT4b), undersides
softened so they shade rather than go black, a dark seam on the far side only where a mass meets
one in front, cast shade only across masses. Crown about 35 wide (39 with bumps), y 2 to 56.

**Leaves:** new stamps `stamps/peach-d.png`, `-dl`, `-dr`, `-s`: one long narrow drooping leaf
each (2 px wide, 4 to 6 long, lit upper edge, dark lower side) on a jittered 4 by 3 lattice
(`stamps/peach.list`); FT5c can reuse them as the peach's library (5 = h, 4 = m, 2 = o).

**Trunk:** it rises straight from the foot and turns right at an elbow at y 68, so the crown
leans right (apple leans right all along, apricot left, cherry bows right, orange bows left
low). A low asymmetric fork: a thick right limb at y 61, the left limb and a short leader at y
59, overlapped by the low mass so only about five rows of limb show. Dark red brown bark in
small scaly plates (short cracks in a brick pattern with a lit lip above) and a gum knob on the
right of the elbow. Three dark toes, the long one to the left front, notched at x 20 and 28.

**Colour:** FT1f's `WARM` map unchanged; the peach reads lighter than the apple through its
zones (about half a step higher, shallower pockets). A first map one `turf` step up read lime.
Fall is red (`FALL` in the seed: `cloth` 1 to 3, `fruit` 3, lit tips `cloth` 4), brighter and
warmer than the cherry's deep red. Spring and summer are `peach.png` on `home` and
`home-summer` (no blossom; the rulings give it to the cherry and the orange only).

**Fruit:** `fruit-on-peach.png`, 6 by 6: `fruit` 4 body lit upper left, `fruit` 3 rosy blush,
a `fruit` 2 crease from the stem, `fruit` 1 outline, a bark stem and a two pixel leaf. Spots
(24, 7), (11, 25), (30, 38) on lit lumps of the top, left and low masses (PT1b's moved with
the new crown); `review_ft1.py` gains them. `materials.txt` needs no new line (the warm green,
red fall and fruit groups already cover it).

**Fix rounds:** two. A near black core and a lime first map (an inner clump fills the core,
lighter seams, `WARM` back); then a dark shelf across the crown (softer undersides, the top mass
moved right for the lean, the top lowered so the tree is 78 px).

**For the shape pass (FT5b):** the crown reads as three stacked tiers (top, middle pair, low):
let the masses overlap more so it reads as one leaning tree; the left side runs straight at x 7
for ten rows (y 29 to 38) and at x 9 and 11 for four to five; short runs on the right at x 41
and 43; the far side seam under the left mass is still a dark band; the strands inside the
crown read as vertical speckle at 1x; the knob and the plates want a px look at 8x. Review:
`art-source/build/review/ft5-peach.png` (`review_ft1.py --species peach <out.png>`).

## Package FT5b (2026-12-11): peach shape pass

The shape pass on the FT5 peach, shape level only (no single leaves; FT5c draws them), judged at
1x beside the approved apple and orange and crop by crop at 8x. `art-source/plants/peach.png` and
`peach-fall.png` (and their `-mass`, `-wood` layers) are now the source; `peach-seed.py` is
frozen (it refuses to write over them; `--out` for a trial).

**Method:** as FT3b and FT4b, a scratch copy of the seed with new geometry, written once into
both pictures so they share silhouette and trunk exactly (`stamps/peach.list` rewritten with
them); the knob and the outline bumps are hand pixel tables in that copy.

**Crown:** the layer cake is gone. The 13 clumps now lie in four masses that run diagonally
with the lean: a tall back mass top right (y 2 to 28), a left mass that starts lower and hangs
to y 41, a front right mass over the core, and the low mass (left lobe lowest, right lobe
highest). The masses overlap, so their undersides step down left to right instead of running
as flat bands. Undersides softer (the left mass softest), the left mass's far side seam lighter
(no dark band above the low mass), cast shade lighter. No outline run of four or more: ten one
pixel bumps (left side at y 5, 20, 29, 33, 41; right at y 19 and 48; top at x 11, 17, 26).

**Strands:** full on the lower rims (the fringe, four rows above the sky); inside the crown
they thin to a soft half step mottle, so the vertical speckle is gone at 1x.

**Green:** `LIGHT` without `turf` 5 (5 and 6 both `turf` 4), zones 0.3 lower so `turf` 3 and
the olive gaps show: the apple's warm family, lighter, no lime. `meadow` 2 and 3 were tried and
dropped: `home-summer` turns them khaki. **Fall:** `cloth` 0 to 3 for depth with olive gaps;
the lit tips (`cloth` 4, a few `fruit` 3) only on the upper right (the top mass, y < 24,
x 22 and over); still warmer and brighter than the cherry, which tops out on `fruit` 3.

**Trunk:** elbow, fork and toes kept. The gum knob is now a round lump out of the right side
at the elbow (x 29 to 30, y 66 to 68) with a lit cap and a dark crease against the trunk. The
trunk below the fork lost the Bayer checker (flat tones with soft noise) so the plate cracks
read; the limbs keep it.

**Fruit:** spots unchanged, (24, 7), (11, 25), (30, 38), on lit lumps (zones 5.0, 3.5, 3.9);
`review_ft1.py` unchanged.

**Judgement calls:** the brief's "lit tips on the upper right" was read as the top mass (which
the lean puts upper right), lit on its own upper left. A small dark pocket at about (28, 14),
where the left mass meets the top mass, was kept as an olive gap. Two fix rounds.

**Left over for FT5c:** hand drawn leaves from the peach stamps; the low mass still reads a
little as its own lighter lobe under a soft step on the left; plate lips at 8x are faint.

Review: `art-source/build/review/ft5b-peach.png` (`review_ft1.py --species peach
art-source/build/review/ft5b-peach.png`).

## Package FT5c (2026-12-11): peach hand drawn leaves

The peach's leaves by the FT1e method on the FT5b picture (git `d85cfe3e`): silhouette (plus
the leaf tips), trunk, limbs and the fruit spots unchanged.

**Leaves:** `art-source/stamps/peach-leaves.list` with its own library after the FT5 stamps
(`peach-d`, `-dl`, `-dr`, `-s`): long narrow drooping leaves, 2 to 3 px wide and 5 to 6 long,
plus `d3` (a broader hanging leaf), `ldl` and `ldr` (long leaves arching out and down on the side
rims) and narrow `u`, `ul`, `ur` on the top rim only. Flow: up and out on the top rim, drooping
everywhere else, leaning out at the sides, hanging on the lower rims (the fringe, with hanging
points under it). A scratch script drafted the back, rim, middle and front layers, lit from the
FT5b tones smoothed; leaves changing four pixels or fewer were removed, then pocket leaves went
into 3 by 3 dark pockets and long gap seams: 104 leaves, 18 pointed tips. The peach reads as
drooping chevrons, not the apple's round tufts.

**Colour:** `GREEN_BY["peach"]` in `leaves_hand.py`, `WARM` with step 6 on `turf` 4 (no `turf`
5, FT5b's lime finding). Because a B leaf's body and highlight are then one colour, B leaves
(blobs in green) are kept to the top mass and the fruit spots; the crown reads lighter than the
apple through more M and L leaves. Gap share 41 % (apple 47 %, orange 45 %). **Fall:**
`FALL_BY["peach"]` (`cloth` 0 to 3, `fruit` 3 on the brightest, olive gaps) and a new
`FALL_TIPS["peach"]`: step 6 in the top mass (x 22 and over, y under 24) is `cloth` 4, the lit
tips on the upper right. Apple, apricot, cherry and orange rerun from their bases to a scratch
path with the old and new script are byte identical.

**Cleanup:** FT1d's orphan sweep (12 uniform orphans, 29 lone holes); no 4 by 4 flat area. The
fall is mapped again from the cleaned spring. **FT5b leftovers:** the low mass now takes the
same leaves as the rest, its light lowered by half a step and more toward the bottom, so it no
longer reads as its own lighter lobe; the bark plate lips at 8x got darker cracks (`bark` 1)
and a brighter lip (`bark` 5) on the lit left of four plates (19 pixels by hand, both pictures).

**Fruit:** spots unchanged, (24, 7), (11, 25), (30, 38), each over a B leaf between two L leaves
(the top spot sits on the rim, so its left side meets the outline).

**Judgement:** at 1x and 8x the leaves read one by one on the olive gaps, a little denser than
the apple's (narrow leaves), lighter and warmer, and different in kind (hanging). Two fix
rounds: wider leaves and lighter tones (the first draft was 2 px streaks, 55 % gaps), then a
sparser back layer and fewer seam fillers (the gaps had closed to 39 %).
**Left over:** the lower right underside is the darkest part, as the apple's; the `-mass` and
`-wood` layers stay as FT5b left them.

Review: `art-source/build/review/ft5c-peach.png` (`review_ft1.py --species peach
art-source/build/review/ft5c-peach.png`).

**Owner look on the peach (2026-12-11):** not approved. (1) The leaves line up into regular
chevrons and read like a feather or a fir: break them up so they read as single hanging leaves,
not a pattern. (2) The crown goes lower and wider (replaces the PT1b row's "tall and narrow"): a
spreading peach, not a column. (3) More colour difference between spring and summer. Rework in
FT5d (crown) and FT5e (leaves and season colours).

## Package FT5d (2026-12-11): peach crown lower and wider

The owner's ruling on the peach (point 2): the crown goes lower and wider, a spreading peach,
not a column (replaces PT1b's "tall and narrow"). Shape level only, masses shaded, no single
leaves: FT5c's chevron leaves are gone from `art-source/plants/peach.png` and `peach-fall.png`
(and their `-mass`, `-wood` layers), now FT5d and the source; `peach-seed.py` stays frozen
(its header says so).

**Method:** a scratch copy of the FT5b script with new geometry, written once into both
pictures so they share silhouette and trunk exactly, the outline fixes as pixel tables in it.

**Crown:** 12 clumps in four masses: a broad, slightly flat top set a little right (the lean),
a left and a right wing that slope out and droop at the edges (the right one lowest), and a
front mass over the open centre with two low lobes. About 45 wide (x 2 to 46) and 39 tall
(y 14 to 53): wider than tall, the top 14 rows lower than the apple's, so the tree is 66 px.
Bumps all round, no outline run of four or more, sky holes and two deep sky channels in the
underside filled, seams on the far side only, the drooping strand fringe kept on the lower
rims; inside the crown a soft mottle only.

**Trunk:** the foot, toes, elbow, gum knob and FT5c's hand plate lips (15 of 19 pixels, y 64
down) kept; above the elbow a short rise to a low fork at y 63 into three spreading limbs (a
vase): left to x 12, a leader, a thicker right one to x 39, overlapped by the crown so about
eight rows of limb show.

**Colour:** `GREEN_BY["peach"]`, `FALL_BY["peach"]` and `FALL_TIPS["peach"]` from
`leaves_hand.py`, unchanged. **Fruit:** spots (24, 15), (5, 27), (36, 36) on lit lumps of the
top, the left wing and the right wing (zones 5.0, 5.4, 4.3); `review_ft1.py` updated.

**Judgement:** at 1x beside the apple and orange it reads as a low dome on a vase of limbs, not
a lollipop. Fix rounds: the first crown sat high on long bare limbs (lowered), then a boxy
outline with straight sides (the upper wings dropped two rows so it slopes out to the droop).

**For FT5e:**

- Hand leaves on this crown (the peach library); `stamps/peach-leaves.list` and
  `stamps/peach.list` are stale (FT5c and FT5 crowns).
- Break the leaves up into single hanging leaves, not chevron rows (owner point 1).
- More colour difference between spring and summer (owner point 3).
- The right wing is the darkest mass, so its fruit sits nearer shade.

Review: `art-source/build/review/ft5d-peach.png` (`review_ft1.py --species peach
art-source/build/review/ft5d-peach.png`).

## Package FT5e (2026-12-11): peach hand drawn leaves and season colours

The owner's ruling on FT5c, points 1 and 3, on the FT5d crown (git `c9dd3ac0`): silhouette
(plus the leaf tips), trunk and fruit spots unchanged.

**Leaves:** `art-source/stamps/peach-leaves.list`, rewritten with a wider library of long
narrow peach leaves: `d` straight, `d4` and `d5` short, `d7` long, `dl1` and `dr1` a slight
lean, `dl2` and `dr2` a stronger one, `ldl` and `ldr` arching out, `u`, `ul`, `ur` on the top
rim, `s` a filler. A scratch script drafted the layers with no lattice: centres scattered at
random spacing (back, middle and front layers, the front on the lit parts), each hanging
leaf's lean picked at random and not mirrored by side (the mirrored side leans made FT5c's
chevrons), rim leaves at irregular steps (arching out on the sides, up and out on top,
hanging on the lower rims for the fringe), then pocket leaves in 3 by 3 dark pockets; leaves
changing four pixels or fewer removed: 108 leaves, 16 tips. Tones from FT5d's mass shading
smoothed, with a little random spread. Olive 48 % of the crown (apple about 44 %).

**Colour:** spring and summer are now two pictures. `GREEN_BY["peach"]` is the spring: steps
2 to 6 on `turf` 2, `meadow` 3, `turf` 4, `meadow` 4, `meadow` 5 (the soft yellow greens of
`home`, no `turf` 5). A new `SUMMER_BY` in `leaves_hand.py` writes `peach-summer.png` in
FT5c's deeper warm green near the apple (`WARM`, step 6 on `turf` 4). Side by side at 1x the
spring reads lighter and yellower, the summer deeper. `FALL_BY["peach"]` unchanged;
`FALL_TIPS` moved to the new top mass (x 22 to 39, y 10 to 26). Apple, apricot, cherry and
orange rerun from their bases with the old and new script are byte identical.

**Cleanup:** FT1d's orphan sweep on the step map (12 uniform orphans, 5 lone holes), then all
three pictures painted from it, so they stay in step; no 4 by 4 flat area. **Fruit:** spots
unchanged, (24, 15), (5, 27), (36, 36), each over a B filler and an L leaf.

**Review:** `review_ft1.py` gains `CROP` (the 8x window per species; the peach's is y 8 to
58) and the fruit view uses the summer sibling unless the species is the orange (its sibling
is blossom). **Judgement:** at 1x and 8x the leaves read as single hanging leaves at random
angles, no rows; the crown is a little busier with olive than the apple. One look, no fix
round beyond the spring map (`meadow` 3 for step 3, lighter than `turf` 3).
**Left over:** the game does not yet pick a `-summer` sibling (the orange's waits too); until
it does, `peach.png` on `home-summer` turns its `meadow` khaki.

Review: `art-source/build/review/ft5e-peach.png` (`review_ft1.py --species peach
art-source/build/review/ft5e-peach.png`).

**Owner look (2026-12-11):** the peach approved as is after FT5e (low wide crown, single
hanging leaves, spring and summer siblings, red fall).

## Package FT6 (2026-12-11): pomegranate tree finish, structure pass

The sixth and last fruit tree, structure pass only; a px shape pass (FT6b) and hand drawn leaves
(FT6c) follow; `pomegranate-seed.py` is not frozen yet (it writes over its own pictures).
**Method:** `art-source/plants/pomegranate-seed.py`, by the peach's method with the owner's
peach lessons from the start. The crown is one mound, the union of 24 small clumps in five
masses (top, right, left, low right, and the low left in front, the widest and lowest), small
bumps all round the rims, sky holes filled. Any outline run of four or more gets a one pixel
bump at its middle (an automatic check, none left). The underside is uneven: the low left lobe
hangs to y 67, the low right stops near y 65, the middle lifts over the stems. Each clump is
shaded a third as itself, a third as its mass and a third as the whole mound, so the five masses
read as one shrub; seams on the far side only and broken by noise. Two fix rounds: a first
draft read as two stacked tiers on bare stems (staggered, lowered), then a summer too near spring.
**Size:** 63 px tall (y 17 to 79), 46 wide, widest near the foot: PT1b's 72 was the shortest,
and with the peach at 66 since FT5d, 63 keeps the pomegranate the shortest.
**Wood, its own character:** a short knobby base (y 73 to 79) that splits at once into three
short stems (a shrub, not a trunk): left out to the low left mass, the middle a little left, the
right the thickest. Grey brown bark (higher on `bark` than the peach's dark red brown) that
twists in fine diagonal ribs, a groove and a lit ridge every fourth diagonal; two toes and a
front knob, notched.
**Leaves:** new stamps `stamps/pomegranate-u`, `-ul`, `-ur`, `-v` (a V pair, a bunch), `-ol`,
`-or`, `-s`: small, narrow, glossy, one pixel wide with a bright tip, scattered by dart throw
(about 2.6 px apart, no lattice; `stamps/pomegranate.list`), the gloss only on lit zones. The
hand leaf package can reuse them (5 = h, 4 = m, 2 = o).
**Seasons:** spring `pomegranate.png` on `home` in FT1f's `WARM` (the apple's green). Summer
the sibling `pomegranate-summer.png`, yellow green on `leaf` 3 to 6 (these keep their hue on
`home-summer`; `meadow` and `lawn` turn khaki there, `turf` 5 and 6 read lime), a step lighter
throughout so the two read apart at 1x. Fall `pomegranate-fall.png`, gold orange (`amber` 1 to
3 and `gold` 2 and 3). No flowers: the rulings give blossom to the cherry and the orange only.
`materials.txt` gains `leaf,olive,bark`.
**Fruit:** `fruit-on-pomegranate.png`, 7 by 7, deep red on `cloth` (outline 0, body 2, lit 3, a
4 fleck, shade 1), a three pointed crown on a lit tube. Spots (18, 21), (32, 45), (9, 42) on lit
lumps of the top, low right and low left masses (zones 5.7, 4.5, 5.4). `review_ft1.py` gains
the spots, a `CROP` (y 14 to 72) and shows the orange and peach beside the apple.
**For the shape pass (FT6b):**

- The gloss dots read as an even speckle at 1x (FT6c's leaves replace them); the far side seams
  on the left mass still draw short dark strokes at 8x.
- The three stems are thin straight strokes for about ten rows; a slight twist or a sucker.
- Spring's lit crest on `turf` 5 is the brightest green of the six; watch it for lime.
- Check that the bark ribs do not turn into stripes at 1x and that the fruit's crown reads.

Review: `art-source/build/review/ft6-pomegranate.png` (`review_ft1.py --species pomegranate
art-source/build/review/ft6-pomegranate.png`).

## Package FT6b (2026-12-11): pomegranate shape pass

The shape pass on the FT6 pomegranate, shape level only (no single leaves; FT6c draws them),
judged at 1x beside the approved apple, orange and peach and crop by crop at 8x.
`art-source/plants/pomegranate.png`, `pomegranate-summer.png` and `pomegranate-fall.png` (and
their `-mass`, `-wood` layers) are now the source; `pomegranate-seed.py` is frozen (it refuses
to write over them; `--out` for a trial, `--force` would undo the pass).

**Method:** as FT5b, a scratch copy of the seed with new shading and stems, written once into
all three pictures, so they share silhouette and trunk exactly. Silhouette unchanged: 63 px
(y 17 to 79), x 1 to 46, no outline run of four or more.

**Crown:** the gloss tips are gone (the even speckle at 1x). In their place small lumps of
about 4 px, each lit on its upper left and shaded on its lower right, with darker gaps between,
the bright step only on the lit side of the crown; then an orphan sweep. Each clump is now
shaded more by its mass (0.48) and less by the whole mound (0.22), so the five masses read as
lumps of one shrub. Far side seams deeper (`2` and under) except the top mass's (softer) and
the left mass's (soft, no dark strokes at 8x).

**Colour:** summer to a deeper warm yellow green with dark gaps: steps 2 to 6 on `meadow` 0,
`meadow` 1, `leaf` 4, `leaf` 4, `leaf` 5 (on `home-summer` `meadow` 0 and 1 are warm dark
greens, not khaki; `leaf` 6, the pale sage, dropped). Spring's step 6 to `turf` 4 (the large
`turf` 5 crest read lime). At 1x spring reads brighter and purer, summer deeper and yellower.
Fall map unchanged: with the lumps it shows `amber` 1 and 2 gaps under the gold.

**Stems:** each bows a little (the middle one swings right then back left) and tapers from
about 2.5 to 1.5 px radius; the bark ribs are softer (groove -0.9, ridge +0.4), broken by
noise and stepped every five rows, so they twist without stripes at 1x. A short sucker leaves
the base on the left with a three leaf tuft.

**Fruit:** spots unchanged, (18, 21), (32, 45), (9, 42), on lit lumps (zones 5.6, 4.7, 5.5);
the fruit's crown reads at 1x; `review_ft1.py` unchanged.

**Judgement calls:** the masses' parting is a broken one pixel dark line under the top mass
(kept: it reads as the parting, not a stroke). The sucker is small at 1x (a green fleck at the
foot); kept, as it reads at 4x. One fix round (a first smooth draft read as plastic).

**Left over for FT6c:** the hand leaves on these lumps (the FT6 stamps are the library;
`stamps/pomegranate.list` is stale, the FT6 crown); the game does not yet pick a `-summer`
sibling (as the peach and orange).

Review: `art-source/build/review/ft6b-pomegranate.png` (`review_ft1.py --species pomegranate
art-source/build/review/ft6b-pomegranate.png`).

## Package FT6c (2026-12-11): pomegranate hand drawn leaves

The pomegranate's leaves by the FT1e method with FT5e's random placement, on the FT6b picture
(git `7395c10e`): silhouette (plus the leaf tips), stems, sucker and fruit spots unchanged.

**Leaves:** `art-source/stamps/pomegranate-leaves.list`, its library after the FT6 stamps
(`stamps/pomegranate-*`): small, narrow, glossy leaves 2 to 3 px wide and 3 to 5 long, the
highlight on the tip and upper edge: `u`, `u4`, `ul`, `ur`, `l`, `r`, `dl`, `dr`, `d`, `d5` and
a filler `s`. FT6's `-v` pair was left out (a V reads as a chevron). A scratch script drafted
the layers with no lattice: centres scattered at random spacing (a little wider in the shade),
each leaf's angle picked at random within its band (up and out on top, out or any way in the
middle, hanging below), never mirrored by side; rim leaves at irregular steps; pocket leaves in
3 by 3 and then 2 by 2 dark pockets, but not in the deepest partings between masses; leaves
changing three pixels or fewer removed; nine lit leaves round the fruit spots drawn last:
219 leaves, 12 tips (two pixels each). Tones from FT6b's mass shading (smoothed one pixel,
contrast 2.2, a little random spread), so the five masses stay lumps of one shrub, lit on
their upper left. Olive 49 % of the crown (apple 47 %, peach 48 %).

**Colour:** FT6b's season maps as `GREEN_BY`, `SUMMER_BY` and `FALL_BY` entries
"pomegranate" in `leaves_hand.py` (spring `WARM` with step 6 on `turf` 4; summer `meadow` 0,
1, `leaf` 4, 4, 5; fall `amber` 1, 2, `gold` 2, `amber` 3, `gold` 3). Apple, apricot,
cherry, orange and peach rerun from their bases with the old and new script are byte
identical. At 1x spring reads brighter and purer, summer deeper and yellower.

**Cleanup:** FT1d's orphan sweep on the step map (25 uniform orphans, 17 lone holes), then all
three pictures painted from it, so they stay in step; the sucker's tuft (x under 20, y 67 on)
restored from FT6b (the composite fills it with the gap tone). No 4 by 4 flat area. **Fruit:** spots unchanged, (18, 21), (32, 45), (9, 42); round each, 41 to 55 % of the pixels
are lit leaves (steps 4 to 6); the fruit's crown reads at 1x.

**Judgement:** at 1x beside the apple, orange and peach the leaves are finer (small leaves, as
the species), single, with no rows or chevrons; the top mass reads lit, the right and low right
in shade. Summer shows its highlight only on B leaves (FT6b's map gives steps 4 and 5 one
colour), so it reads a little flatter than spring; kept, as the rulings keep the maps. Two
looks; the fix went to tone contrast for the masses and lit leaves round the low right fruit.
**Left over:** the five masses part less sharply than in FT6b (the gap runs through all of
them now); the game does not yet pick a `-summer` sibling (as the peach and orange).

Review: `art-source/build/review/ft6c-pomegranate.png` (`review_ft1.py --species pomegranate
art-source/build/review/ft6c-pomegranate.png`).

**Owner look on the pomegranate (2026-12-11):** leaves and shape kept as they are, no flowers;
wants a bit more colour difference between spring and summer (FT6d, colour only).

## Package FT6d (2026-12-11): pomegranate season colours

The owner's ruling on FT6c: leaves, shape and fall kept, no flowers; spring and summer further
apart. Colour only: `GREEN_BY` and `SUMMER_BY` "pomegranate" in `leaves_hand.py` changed.
**Method:** FT6c's cleaned step map recovered from its spring and summer pairs (each pair
maps to one step), both pictures repainted from it; the step map of each new picture equals
the old one, wood and every other pixel unchanged. `pomegranate-fall.png` untouched; apple,
apricot, cherry, orange and peach rerun with the old and new script are byte identical.
**Spring:** steps 2 to 6 on `meadow` 2, `turf` 3, `turf` 4, `meadow` 4, `meadow` 5, a
fresher, lighter young green (FT6c's steps 2 and 3 were near one colour on `home`; no
`turf` 5, which read lime). **Summer:** `meadow` 0, `lawn` 1, `meadow` 1, `leaf` 4, `leaf` 5
on `home-summer`: deeper, warm in the mid tones (`meadow` 1 on step 4, the largest), and step
6 a real highlight (FT6c gave 4 and 5 one colour). No khaki, no lime there.
**Judgement:** at 1x side by side spring reads light and fresh, summer deep and warm green,
clearly apart; beside the peach's summer the pomegranate summer is darker and warmer. Two
looks: a first summer with `lawn` 2 and 3 on the lit steps read dusty khaki, so the lit steps
went to `leaf` 4 and 5 and the warmth to the mid tones.

Review: `art-source/build/review/ft6d-pomegranate.png` (`review_ft1.py --species pomegranate
art-source/build/review/ft6d-pomegranate.png`).

**Owner look (2026-12-11):** the pomegranate approved as is after FT6d.

## Winter fruit trees: owner rulings (2026-12-11d)

The owner, 2026-12-11d, replacing "Winter stays one bare tree for all" (PT1) and the shared
PT1b winter grid: our six fruit trees have their own crowns, so one shared bare tree would not
work. Stardew uses one shared bare tree (checked in the saved wiki season strips); ours differ
on purpose.

- **Own winter tree per species:** built from that species' finished trunk and limbs (its
  `-wood.png`), with bare branches forking up to fill its own crown outline, so the bare apple is
  round, the peach low and wide, the pomegranate a short three stem shrub.
- **All six go bare (owner, 2026-12-12):** the orange too, by the same method; this replaces
  the earlier "orange stays leafy" ruling (a darker, duller winter crown).
- **Fully bare:** no dead leaves hanging on (Stardew), no snow (PT1).
- **Order:** the apple first (structure, then a shape pass), the owner's look, then the other
  species in batches by the approved method.

## Package FT7 (2026-12-11): apple winter tree, structure pass

The apple's own bare winter tree, by the winter rulings above; a px shape pass (FT7b) follows.

**Method:** `art-source/plants/apple-winter-seed.py`. The source is `plants/apple.png`
(`apple-wood.png` predates the FT1b trunk redraw): its bark from row 51 down is kept exactly,
its leafy pixels are the crown outline to fill. Four main limbs make the vase, curves 5 then
4 px wide with a closed bark 0 outline: the two visible limbs carried on (the left one out
left, the right one through its glimpse), one from the crotch and one off the right limb.
From each limb end and two low side buds, `objects/bare_tree.py`'s `Bare` forks branches
3, 2, then 1 px wide towards the sky, forking a share of the way to the outline, so the tips
reach the round 78 px silhouette evenly with sky between. No leaves, snow or fruit.

**Files:** `plants/apple-winter.png` (48x80, anchor (24, 79), one tile base),
`apple-winter-wood.png` and `apple-winter-mass.png` (the outer 1 px twigs, a leaf 4 mask, as
the oak's). Deterministic (seed 11); it refuses to overwrite without `--force`, `--out` for a
trial. Freeze it once FT7b edits the PNGs.

**Judgement calls:** bark stays on the apple's own `bark` ramp, not the oak's pink `paint`:
`home-winter` leaves bark unchanged, so the winter trunk grades exactly as the summer one. A
3 px branch is bark 4, 3, 1 across (lit upper left), 2 px bark 3, 1, a twig bark 2; only the
main limbs carry a bark 0 outline (an outline round 1 and 2 px branches filled the sky).
Seed 11 of eight tried, for the clearest vase.

**For the shape pass (FT7b):** the left limb and its first branch read as one long post; the
top right twigs cross into a small scribble; diagonal twigs step as dashes; the low side buds
barely show; the join where outlined limbs turn into unoutlined branches.

Review: `art-source/build/review/ft7-apple-winter.png` (`review_ft1.py --winter --species
apple`).

## Package FT7b (2026-12-11): apple winter shape pass

The crown of `plants/apple-winter.png` above row 51 was redrawn bold by px, to the winter
oak's weight; the trunk from row 51 down is unchanged.

**What changed:** a clear vase of four limbs (left out, two inner, right out), 5 px with the
closed bark 0 outline and lit bark 4 on the upper left, staying thick up to about row 25.
Each forks into two outlined branches, 4 px at the fork tapering to 3 px (bark 0, 4, 0
across), then short 2 px twigs (bark 3, 0) and 1 px tips (bark 1) only at the rim. The
outline opens where a branch flows into its twig, so the joins are smooth. Diagonals step
1:1 or 2:1; one low bud each side. The tips reach the leafy apple's round outline evenly
(rows 1 to 46, x 1 to 46). No leaves, dead leaves, snow or fruit.

**Layers:** `-mass` is the 1 px bark 1 tips (as a leaf 4 mask), `-wood` the rest.
`apple-winter-seed.py` is frozen: it refuses to write into `plants/`, `--out` for a trial.

**Left:** the top is a fan of near vertical tips, a little flatter than the leafy crown's
dome; the owner's look decides. Review: `art-source/build/review/ft7b-apple-winter.png`.

## Package FT7c (2026-12-11): apple winter fix pass

The crown above row 51 was redrawn from hand placed strokes (a scratch script, not kept) and
fixed by px, after the FT7 review found a candelabra with a flat top; the trunk is unchanged.

- **1, 2 limbs:** the outer limbs leave low to x 5 and x 42, then bend up; the inner left
  leans left with an elbow at row 34, the inner right bends right at row 28. No posts.
- **3 dome:** two leaders reach rows 1 to 3 in the middle; outer tips lean out, stop lower.
- **4, 9 laterals:** staggered 2 then 1 px tiers fill the V and side holes (no sky gap of 60 px
  or more inside the leafy outline); the low buds became one low lateral each side.
- **5, 6 taper and crotch:** 5 px at the crotch to 1 px at the rim; the inner left leaves at
  row 50, the right outer off the inner right at row 47.
- **7 outline:** closed bark 0 below row 35; above it shadow side only, bark 3 lit edge.
- **8, 10 rhythm:** tip gaps of 2 to 6 px, one twig crossing behind at row 22; at 1x it sits
  inside the leafy apple's round outline, wider than tall below.

Layers: `-mass` the bark 1 tips above row 51, `-wood` the rest. Review:
`art-source/build/review/ft7c-apple-winter.png`. Left: three thin leaders close together at the
top centre; the owner's look decides.

## Package FT7e (2026-12-11): apple winter from its own wood

The owner after FT7c: "Can you just try to remove the leaves? Looks a bit odd right now. Not
like the same wood." The FT7 to FT7c crown (thin dark branches, not grown from the apple's own
limbs) is dropped; its history stays in git.

**Method:** start from `plants/apple.png` with the leaves stripped: every bark pixel from row 40
down kept exactly (trunk, left stub, right stub and its glimpse). The two stubs grow on from a
scratch script of hand placed strokes (not kept): same width at the stubs (6 and 4 px), the
trunk's bark shading (closed bark 0 outline, lit 4 and 5 upper left, 1 and 2 on the shade
side), tapering 6, 5, 4, 3 px through two or three outward forks, 2 px branches bark 3 or 4
with a bark 1 shade side, 1 px bark 1 tips only at the rim. A third limb rises off the left
stub into the middle; the right stub sends one inner branch up left. The tips fan out to fill
the leafy round outline with a domed top. No leaves, snow or fruit.

**Layers:** `-mass` the 1 px tips (leaf 4 mask), `-wood` the rest. Review:
`art-source/build/review/ft7e-apple-winter.png`, strip `ft7e-apple-strip.png`.

## Package FT7f (2026-12-11): apple winter small fixes

Pixel edits on FT7e, same wood and method; rows 40 down and the left limbs kept. The dome tips
now fan: the outer ones lean out 30 to 45 degrees and stop on the shoulders, two in the middle
reach rows 1 and 2, lengths varied. Two short twigs (2 px body, 1 px tip) grow into the middle
gap, one off the right limb and one off the left stub. The right side Y and the flat 2 px caps
taper to single pixels. `-wood` and `-mass` rebuilt. Review: `ft7f-apple-winter.png`, strip
`ft7f-apple-strip.png`.

**Owner look (2026-12-11d):** the apple winter tree approved after FT7f. The method for the other
species: start from the leafy tree with its leaves removed and grow its own limb stubs on in the
same wood (width, light bark tones, outline), not thin dark branches (FT7 to FT7c, dropped).

## Package FT8 (2026-12-12): apricot winter tree

The apricot's own bare tree by the approved apple method (FT7e, FT7f).

**Method:** `plants/apricot.png` with the leaves stripped; every bark pixel from row 42 down
kept exactly, and the middle and right stubs from row 38 (where they show below the leaves).
The three stubs (left, middle, right, each 4 px with the closed bark 0 outline) grow on from a
scratch script of hand placed strokes (not kept): 4 px, then 3 px (bark 3, 4, 0), 2 px (bark
3 or 4 over bark 1) and 1 px bark 1 tips at the rim. The left limb leans out to the low left
lobe, the right limb out to the right lobe, the middle leader leans right as the summer glimpse
does and forks into the top lobe; the small right stub at row 46 grows into a low lateral. Then
two px rounds at 8x: a clean 1 px droop and limb outline at the low left lateral, a tidier twig
off the right outer branch, a tip into the low left gap, flat 2 px tops tapered to single
pixels, doubled diagonal tips made single.

**Files:** `plants/apricot-winter.png` (48x80, anchor as the apple), `apricot-winter-mass.png`
(the 1 px tips, leaf 4 mask) and `apricot-winter-wood.png` (the rest).

**Judgement calls:** the stubs are 4 px, not the apple's 6 and 4, so the apricot is lighter in
limb than the bare apple, as its summer tree is. The kept stub pixels keep their bark 1 left
edges (leaf shade in summer). Tips fill the apricot's outline: the narrower top lobe, the
wide low sides, the empty top right corner left empty.

Review: `art-source/build/review/ft8-apricot-winter.png` (`review_ft1.py --winter --species
apricot`), strip `ft8-apricot-strip.png` (apple and apricot winter beside the four leafy trees,
4x and 1x).

**Owner look (2026-12-12):** the apricot winter tree approved as drawn.

## Package FT9 (2026-12-12): cherry winter tree

The cherry's own bare tree by the approved apple and apricot method (FT7e, FT7f, FT8).

**Method:** `plants/cherry.png` (summer, not the blossom sibling) with the leaves stripped;
every bark pixel from row 52 down kept exactly (trunk and left stub), and the leader from row
43 where it shows below the leaves, with the side branch's B0 underside at rows 47 to 51. The
stubs grow on from a scratch script of hand placed strokes (not kept): the leader at 4 px
(closed bark 0 outline) to row 34, then 3 px (bark 3, 4, 0) and 2 px (bark 4 over bark 1) to
a top fork at rows 5 to 12; the left limb at 4 px to row 40 and 3 px to row 35, forking into a rising inner
branch and two outward laterals; the right side branch at 2 px (its summer wood lit tones over
the kept underside) out to the low right lobe; tiers off the leader, two to the right and two
to the left, as a cherry's whorls. Long tips run as 2 px first, 1 px bark 1 for the last two
or three pixels at the rim. Then two px rounds at 8x: the flat 2 px bars and flat tip runs
(top left fork, right at rows 28 and 41, left at rows 24 and 36) made single leaning tips,
the striped fork base below the top widened (bark 3), a long droop shortened.

**Files:** `plants/cherry-winter.png` (48x80, anchor as the apple), `cherry-winter-mass.png`
(the 1 px tips, leaf 4 mask) and `cherry-winter-wood.png` (the rest).

**Judgement calls:** the cherry's limbs are 4 px at most (its summer stubs), so it is the
slimmest of the three bare trees, as in summer. The crown follows the leafy outline: the
narrow tall top, the wide middle out to both edges, the low left lobe to row 49. The middle
between left limb and leader keeps a gap with two short twigs, as the apple's.

Review: `art-source/build/review/ft9-cherry-winter.png` (`review_ft1.py --winter --species
cherry`), strip `ft9-cherry-strip.png` (apple, apricot and cherry winter beside the leafy
cherry, 4x and 1x).

**Owner look (2026-12-12):** the cherry winter tree approved as drawn.

## Package FT10 (2026-12-12): peach winter tree

The peach's own bare tree by the approved method (FT7e, FT7f, FT8, FT9).

**Method:** `plants/peach.png` (the plain leafy tree; `peach-summer.png` is its deeper green
recolour, the fruit is an overlay) with the leaves stripped; every visible bark pixel kept
exactly (all from row 47 down), and the three stubs' hidden wood under the summer leaves (rows
44 to 55) filled from `peach-wood.png` with the outer edges closed in bark 0. The stubs grow on
from a scratch script of hand placed strokes (not kept): the left and right limbs at 5 px
(bark 0, 4, 4, 3, 0) to 4 px, the leader at 4 px, then 3 px (bark 3, 4, 0) and 2 px (bark 4
over bark 1), 1 px bark 1 tips at the rim. Low and wide: the left limb forks at row 41 into an
outer lateral to the left edge, a rising branch up the left shoulder and an inner branch to the
top left; the leader splits three ways at row 40 (left, centre to the top, right); the right
limb forks at row 42 into an outer lateral, a rising branch to the right top and a twig; a
droop off each outer limb into the low lobes. Then two px rounds at 8x: the striped three way
fork base of the leader made one solid flare (bark 3 and 4, shade side 2 and 0), the doubled
2 px strands at the left and right forks and at the top right single, the crossing tips at
the right edge and the low left droop untangled into one Y each, flat 1 px tip runs leaning
out, a lost lit pixel on the leader's left fork restored.

**Files:** `plants/peach-winter.png` (48x80, anchor as the apple), `peach-winter-mass.png`
(the 1 px tips, leaf 4 mask) and `peach-winter-wood.png` (the rest).

**Judgement calls:** the peach's stubs are 5, 4 and 5 px, so its limbs are a little heavier
than the cherry's and lighter than the apple's, and the bare crown spreads from a low vase
fork as the leafy one does. Tips fill the whole outline, the top to row 13 and both wings to
the edges; the lower middle between the limbs stays open (the summer crown's underside). The
`--winter` review labels `peach.png` "summer", but for the peach that file is the spring
picture (its summer is `peach-summer.png`); the script is unchanged.

Review: `art-source/build/review/ft10-peach-winter.png` (`review_ft1.py --winter --species
peach`), strip `ft10-peach-strip.png` (apple, apricot, cherry and peach winter beside the leafy
peach, 4x and 1x).

**Owner look (2026-12-12):** the peach winter tree approved as drawn.

## Package FT11 (2026-12-12): pomegranate winter tree

The pomegranate's own bare tree by the approved method (FT7e, FT7f, FT8 to FT10), a short
three stem shrub as the ruling asks, not a single trunk vase.

**Method:** `plants/pomegranate.png` (the plain leafy tree; `pomegranate-summer.png` is its
recolour) with the leaves stripped; every visible bark pixel kept exactly (all from row 59
down), the stems' hidden wood under the leaves (rows 53 to 64) and the sucker's tuft at the
base filled from `pomegranate-wood.png` with the outer edges closed in bark 0. The three stems
grow on from a scratch script of hand placed strokes (not kept) at their own 4 px (bark 0, 4,
3, 0), then 3 px (bark 3, 4, 0), 2 px (bark 4 over bark 1) and 1 px bark 1 tips at the rim;
side branches drawn after their parent keep its pixels, and a parent's bark 0 edge between
two bark pixels opens to bark 3 at the joint. The left stem leans out: a low droop and an
outer lateral into the low left lobe, a shoulder limb that bows out to the left rim, an inner
limb forking into the upper left. The middle stem forks at row 45: a left limb to the top
left, the leader to the top (row 14), a twig to the right top that splits into a fanning Y,
a short twig into the gap. The right stem forks at row 48: a droop and an outer lateral into
the low right lobe, a shoulder limb, an inner limb that forks to the top right bump and the
right shoulder. Twigs (1 px) off each stem into the middle gaps. Then two px rounds at 8x:
the doubled 2 px strands at the top left, the leader's right fork and the left shoulder split
apart, the three near parallel uprights at the top broken by a Y and a later fork, the
shoulder limb bowed, flat 1 px tip runs made single leaning tips, the low left twig removed,
a fork base closed, and tips kept inside the leafy outline (none outside).

**Files:** `plants/pomegranate-winter.png` (48x80, anchor as the apple),
`pomegranate-winter-mass.png` (the 1 px tips, leaf 4 mask) and `pomegranate-winter-wood.png`
(the rest).

**Judgement calls:** the stems are 4 px at their stubs (3 inner in places), so the bare
pomegranate is the slimmest of the five and reads as a shrub of many thin stems, as in
summer. The crown fills the wide low mound: the top to row 14, both shoulders and the low
lobes out to the edges; the underside below row 60 and the middle between the stems stay
open (the summer crown's underside). The narrow notches in the leafy outline (rows 20, 27 and
31 to 33 on the right) bend a few tips inward rather than poke out.

Review: `art-source/build/review/ft11-pomegranate-winter.png` (`review_ft1.py --winter
--species pomegranate`), strip `ft11-pomegranate-strip.png` (apple, apricot, cherry, peach and
pomegranate winter beside the leafy pomegranate, 4x and 1x).

**Owner look (2026-12-12):** the pomegranate winter tree approved as drawn.

## Package FT12 (2026-12-12): orange winter tree

The orange's own bare tree by the approved method (FT7e, FT7f, FT8 to FT11); the orange goes
bare too (owner, 2026-12-12).

**Method:** `plants/orange.png` (the plain leafy tree; `orange-summer.png` is its blossom
sibling) with the leaves stripped; every visible bark pixel kept exactly (all from row 40
down), and the limbs' hidden wood under the leaves (rows 38 to 49) filled from
`orange-wood.png` with the outer edges closed in bark 0. The limbs grow on from a scratch
script of hand placed strokes (not kept): the leader at its own 5 px (bark 0, 4, 4, 3, 0),
the right limb at 4 px, the left limb's two strands (it forks low, as in the wood) at 4 and 3
px, then 3 px (bark 3, 4, 0), 2 px (bark 4 over bark 1) and 1 px bark 1 tips at the rim. Tall
egg crown: the leader forks in stages (left at row 30, right at row 26, the centre on to a Y
at row 19); the left strands lean out to the left rim and up into the top left lobe; the
right limb sends an outer lateral, a rising branch to the right shoulder and a droop into the
low right edge; a droop and a low twig fill the low left lobe. Then two px rounds at 8x: the
four parallel uprights at the narrow top broken into a left lean and two Ys, a crowded fork
on the left (A and B tips) untangled, two twig pairs that crossed or merged into a branch
separated, flat 1 px runs made single leaning tips, two short twigs (2 px body, 1 px tip, the
leader's bark 0 opened to bark 3 at the joint) into the gaps either side of the leader, and
every tip kept inside the leafy outline.

**Files:** `plants/orange-winter.png` (48x80, anchor as the apple), `orange-winter-mass.png`
(the 1 px tips, leaf 4 mask) and `orange-winter-wood.png` (the rest).

**Judgement calls:** the limbs keep the orange's own widths (leader 5, right 4, left strands 4
and 3), so the bare orange sits between the apple and the cherry in weight, with the long
leader showing as in summer. The crown is the tallest and narrowest of the six: the top's
straight sides (x 14 to 36, rows 2 to 9) force near upright outer tips, so the fan comes from
the Ys between them. The left limb's two close strands (rows 33 to 44) come from its wood and
stay. The ragged leafy outline bends a few tips inward at its notches rather than poke out.

Review: `art-source/build/review/ft12-orange-winter.png` (`review_ft1.py --winter --species
orange`), strip `ft12-orange-strip.png` (all six winter trees beside the leafy orange, 4x
and 1x).

**Owner look (2026-12-12):** the orange winter tree approved as drawn; all six winter fruit
trees are now approved.

## Package TB1 (2026-12-12): tea bush finish

The four tea bush pictures finished from the PT1b blockouts to the approved fruit trees'
standard, each in a 16x32 cell standing on one tile: `tea-bush-0` (a cutting, 7 px), `-1`
(young, three clumps, 12 px), `-2` (grown, the width of its tile, 20 px) and `-bearing` (22
px), as PT1b's grids.

**Method:** FT1d's hand placed leaves at bush scale, drawn as one digit a pixel grids
(`crop` steps) in `art-source/plants/tea-bush-seed.py`, which refuses to write over the PNGs
without `--force`. Each blade is a pointed lens two pixels wide and three to five long, its
lit left a step above its shaded right, a crisp `crop` 0 parting under it and `crop` 1 in the
deep gaps; blades stand up on top, point out at the sides with notches between, droop at the
foot; each tip is one pixel capped by the closed `crop` 0 outline (the jagged edge). The
layouts were drafted with a scratch blade line script (not kept, it read as streaks), then
drawn by hand at 8x in two look rounds: round 1 the blade layouts; round 2 notches on the
grown bush's right side, deeper notches between the young bush's three clumps, and a stronger
bearing top (the bush under the fresh blades a step darker). The PNGs are the source now.

**Files:** `art-source/plants/tea-bush-0.png`, `-1.png`, `-2.png`, `-bearing.png`,
`tea-bush-seed.py`, `review_tb1.py`. No `-mass` or `-wood` layers: they are working layers of
the seeded trees, which `export_sheets.py` skips, and the bush has no wood and no seed layers.

**Judgement calls:** only the `crop` ramp (`crop` 4 the brightest on the body). The bearing's
fresh blades are `crop` 5 with a `crop` 4 shade, the only `crop` 5 pixels, rather than PT1's
`emerald`, which turns gold in `home-fall` and beige in `home-winter` while the bush bears in
fall too. `crop` is a core ramp, so the bush looks the same in all four variants: an
evergreen, which tea is. It reads on the snow ground as a dark blue green bush; a winter look
needs no own picture (a snow dusting could come later as a sibling if the owner wants one).
The grown bush keeps PT1b's oval bulk with a dark three row foot; no stem shows.

Review: `art-source/build/review/tb1-tea-bush.png` (`review_tb1.py`: at 4x on a light floor
the player, the grown apple and the four stages; the grown and bearing bushes under `home`,
`home-summer`, `home-fall` and `home-winter`; the four at 8x; everything at 1x on grass and the
four at 1x on winter ground; the game's ground shadow under every standing sprite).

**Owner look (2026-12-12):** the tea bush approved as drawn, one look for all four seasons
(no winter picture of its own).

## Package TS1 (2026-12-12): fruit trees and tea bush in game

The approved fruit tree and tea bush art replaces the placeholders. **Sheets** (all four
seasons, `export_glimpse.py`): `art/trees/fruit-trees-<season>` holds
`tree-fruit-<species>-grown-<season>` (48 by 80, anchor (24, 79)) through the sibling mechanism
(`cherry-spring`, `orange-summer`, `peach-summer`, `pomegranate-summer`, and every `-fall` and
`-winter`), plus `tree-fruit-orange-plain-<season>` (always `orange.png`, the crown without
blossom). `art/objects/fruit-on-<season>` holds `fruit-on-<species>-<season>` (7 by 7 cells,
anchored at the picture's top left) and `art/objects/tea-bush-<season>` the four
`tea-bush-<0|1|2|bearing>-<season>` (16 by 32, foot anchor).

**Draw:** `src/core/fruittreeart.ts` (pure, tested) gives the keys and the fruit spots from
`review_ft1.py`. A stage 4 fruit tree draws its species picture for the season with the wild
trees' wide soft ground shadow (owner, 2026-12-12, after the first look showed the
placeholder's 10 px foot shadow too small under a 48 px crown), and one fruit sprite per `t.fruit` at the spots in order. An orange with fruit
in summer takes the plain key (FT4). The tea bush draws `tea-bush-<stage>` untinted, the
bearing look when grown with leaves to pick; pots too (`potLook` now carries `leaves`).
Touch registration, blocking and the tree's touch area are unchanged. Where a sheet is missing
("Glimpse art off") the old placeholders draw.

**Judgement calls:** a sheet of its own for the fruit trees keeps the trees sheet's layout;
no `trees-parts` (the fruit trees do not sway, the fruit is separate sprites, and
`peach-summer` has no gust layers); the greenhouse draws summer looks all year; fruit shows
whenever `t.fruit > 0`, in any season.

**Follow-ups:** finished young stages 0 to 3 (done in package YT8, below);
gust sway for fruit trees (parts plus fruit following the crown); a mass layer for
`peach-summer`.

Review: `art-source/build/review/ts1-in-game.png` and `ts1-in-game-winter.png` (the six
grown trees with three fruit each and the four tea bush stages on the farm; fruit forced on in
winter for the look).

## Young fruit trees (2026-12-12): plan and rulings

The young stages 0 to 3 (`stageOf` in `src/core/fruittrees.ts`, 7 days each) still draw the old
`fruit-tree-<n>` placeholders. PT1 planned one look for all six species; the saved wiki pages
(`docs/reference/stardew/plants/`, look only) show each species with its own four young stages,
growing towards its own grown crown.

**Owner rulings (2026-12-12):**

1. **Own young stages per species (Stardew):** six species times four stages, 24 pictures. Each
   species' stages grow towards its approved grown tree: its crown shape, its leaf greens, its
   trunk (the orange round and dark, the peach tall and thin, the pomegranate low and shrubby).
2. **One look all year (Stardew, SC-238):** no season pictures and no bare winter
   stages; the young trees use their species' summer leaf greens in every season.

**Packages:** YT1, a shape round of all 24 as blockouts in one review (Opus: a full set of growth
stages); the owner's look; then the finish in batches of four, one species a package, each with
its shape pass; then the stages in game (keys like TS1).

## Package YT1 (2026-12-12): young fruit tree shapes

A shape round of the 24 young stages (six species, stages 0 to 3) as blockouts, in
`art-source/plants/shapes_yt1.py`; nothing goes into `art/` or the game, and the old
`fruit-tree-<n>` placeholders keep drawing. Method as PT1 and PT1b: a closed `timber` 0
outline, three flat tones per material, light from the top left, no texture. Stages 0 and 1 are
hand drawn grids. Stages 2 and 3 are drafted the PT1b way: a hand drawn wood grid per species
(trunk, limbs, root flare), then hand drawn leaf lump grids stamped top to bottom at hand picked
spots; outline pixels inside a crown and small enclosed holes become the dark tone, and any open
edge gets the outline. `--dump` prints the composed grids to paste as plain grids for the shape
pass. Cells and feet as PT1b: stages 0 to 2 in 16x32, stage 3 in 48x56.

Leaf greens are each species' approved grown summer picture's own (read from its pixels): apple,
apricot and cherry `turf` 4, 3, 2; orange the darker `turf` 3, 2, 1; peach `meadow` 4, `turf`
4, `turf` 2; pomegranate `meadow` 5, `turf` 4, `meadow` 2. Bark `bark` 4, 3, 2, apricot a step
paler (`bark` 5, 4, 3) for its open wood.

| Species | Stage 2 | Stage 3 | Heights 0, 1, 2, 3 (px) |
| --- | --- | --- | --- |
| apple | a wide lumpy crown on a two limb fork, a stout flared stem | a round dense crown of big masses, a thick slightly gnarled trunk, a root flare | 7, 15, 26, 50 |
| apricot | a V of two bare limbs, a clump at each tip, sky between | three bare limbs with clumps at their tips and along them, sky between, a pale trunk | 7, 15, 28, 48 |
| cherry | a tall crown tapering to a rounded top on a curving stem | a tall crown, widest low, on a curving trunk | 8, 15, 27, 52 |
| orange | a compact dark ball on a long straight stem | a round dark ball on three limbs and a long straight trunk | 8, 15, 27, 51 |
| peach | a slim stem leaning right, leaves and hanging strands along it | a narrow crown leaning right with hanging strands, a slim trunk | 9, 15, 28, 52 |
| pomegranate | two short stems under a low crown, widest near the foot | a low wide shrubby crown of small masses on two short stems | 6, 12, 23, 44 |

Judgement calls: stage 2 is about 26 px rather than PT1's 22, so the heights climb steadily
(about 7, 15, 26, 50); pomegranate is the shortest at every stage, as its grown tree is. Apple,
apricot and cherry share their grown trees' greens, so shape tells them apart. Peach stays tall
and thin (ruling 1) and only starts to widen at stage 3 towards its lower, wider grown crown.
For the shape pass: the stamped crowns still read as round bubbles in places and want ragged
leafy edges; the stage 3 trunks are thinner than the grown trunks; apricot 3 may want more leaf.

Review: `art-source/build/review/yt1-shapes.png` (at 4x on a light floor, one row per species:
the player, stages 0 to 3 and the approved grown summer tree; then all 24 at 1x on grass; the
game's ground shadow under every standing sprite, foot 8 for stage 0, 10 for the others, 16 for
the grown trees).

**Owner look on YT1 (2026-12-12):** all 24 shapes approved as drawn ("all good"). The
coordinator's notes go to the finish and shape pass: ragged leafy crown edges, the grown trees'
warm bark ramp on the young trunks (apricot most), stage 3 trunks thicker towards the grown
trunk, crown tones matching the grown pictures. Finish order: apple, apricot, cherry, orange,
peach, pomegranate, one species a package (YT2 to YT7), each followed by its shape pass.

## Package YT2 (2026-12-12): apple young stages finish

The apple's four young stages finished from the approved YT1 blockouts to the grown apple's
(FT1d to FT1f) and the tea bush's (TB1) standard, keeping each stage's silhouette, height, cell
and foot: `apple-young-0` (16x32, 7 px), `-1` (16x32, 15 px), `-2` (16x32, 26 px), `-3` (48x56,
50 px). One look all year, the grown apple's summer greens. Nothing goes into `art/` or the
game yet.

**Method (the other five species copy it):**

- `art-source/plants/apple-young-seed.py` writes the four PNGs and refuses to write over them
  without `--force` (the PNGs are the source after the shape pass; `--out` for trials).
- Stages 0 to 2 are hand drawn grids, one character a pixel, as the tea bush: a digit is a
  `leaf` step as `leaves_hand.py` writes them (0 the closed outline and the gaps, 2 to 6 the
  tones), mapped through the species' greens (`WARM` for the apple: the near black `olive` 0,
  `turf` 2, `meadow` 1, `turf` 3, `turf` 4); `a` to `f` are `bark` 0 to 5, the grown trunk's
  warm ramp (`a` its outline, `f` the lit left). Each leaf is a pointed lens lit on its upper
  left, shaded right and below, its tip one pixel capped by the outline, so the crown edges are
  ragged, not bubbles. Stage 0 two leaves; stage 1 five leaves in a tuft and the side leaf;
  stage 2 four leafy masses, tips on top, drooping below.
- Stage 3 uses `leaves_hand.compose` on a base, not a hand grid: at 48x56 a pixel grid would
  either shrink the leaves below the grown tree's 5 to 7 px or take far longer, and the
  composer gives the same leaf library, cast shade and tips as the grown apple, so stage 3
  reads as a smaller version of it. The base is the YT1 crown silhouette (read from
  `shapes_yt1.py`) and the hand drawn wood `WOOD3`; the leaves are
  `art-source/stamps/apple-young-3-leaves.list` (the grown apple's library, 62 hand placed
  leaves in back, rim, middle, pocket and front layers, flow up on top, out at the sides,
  hanging below).
- Wood: the trunk is 8 px with its outline (YT1's 7, the grown trunk's 10), with a few knots
  and a root flare 20 px wide; the limbs fork into the crown's lower gaps as YT1's do.

**Judgement calls:** no `turf` 5 (step 6): the grown apple has none and a first round's bright
front leaves read lime, so they became L. The first round's grids carried too much `turf` 4;
the bodies went to `turf` 3 with `turf` 4 only on the lit tips. Tone shares now sit beside the
grown picture's (olive about 40 to 50 %, `meadow` 1 14 to 15 %, `turf` 3 17 to 24 %, `turf` 4
7 to 8 % against 47, 18, 16, 5). Ten pocket leaves were added after the first look to break flat
olive pockets in stage 3. The root flare's open gap between the roots read as legs, so it was
closed into a crease. One fix round used.

**For the shape pass (YT2b):** stage 3's trunk is plain vertical bands; it wants the grown
trunk's mottling and a little gnarl, and the root crease at y 52 to 54 could part more softly.
Stage 3's low side lumps (y 27 to 33) read faintly; one or two more hanging leaves each would
lift them. Stage 2's masses still read a little as rounded clusters; a tip or notch on the
sides of the middle masses would roughen them. Stage 1's side leaf is a blob at 1x.

**Files:** `art-source/plants/apple-young-0.png` to `-3.png`, `apple-young-seed.py`,
`review_yt.py` (reusable: `python3 art-source/plants/review_yt.py <species>`),
`art-source/stamps/apple-young-3-leaves.list`.

Review: `art-source/build/review/yt2-apple.png` (at 4x on a light floor the player, the four
finished stages, the YT1 blockouts of the same stages and the grown apple; the four at 8x;
everything at 1x on grass; the game's ground shadow under every standing sprite).

## Package YT2b (2026-12-12): apple young stages shape pass

The px shape pass on the four finished young apple stages, judged crop by crop at 8x and at 1x
on grass, shape level only. `art-source/plants/apple-young-0.png` to `-3.png` are now the
source; `apple-young-seed.py` is frozen and must not be re-run with `--force`. Silhouette size,
height, cell and foot of every stage are kept; only existing palette colours are used.

- **Stage 3:** the trunk keeps its 8 px width and 20 px flare but is redrawn with the grown
  trunk's warmer, mottled bark (a lit `bark` 5 left edge, `bark` 3 and 1 flecks in the body), a
  slight right jog through y 38 to 43 and a knot with a one pixel bulge on its right at y 41 to
  42. The root crease at y 51 to 54 now tapers from one pixel to two, with `bark` 1 and 2 edges,
  instead of a three to four pixel open wedge. The two low side lumps (y 27 to 33) gain hanging
  leaves: two on the left, two on the right, each a lit left, shaded right pointed leaf one to
  two pixels below the lump.
- **Stage 2:** the middle masses are roughened: a bite in the left mass's outline (y 15), a
  hanging tip under the left mass (x 3, y 19) and a side tip on the right mass (x 15, y 18). The
  trunk is warmed and mottled (lit `bark` 5 left, flecks), with a one pixel bulge on its right
  at y 24 to 25 and a darker fleck in the flare.
- **Stage 1:** the side leaf is redrawn as a diagonal pointed leaf (lit upper left, shaded lower
  right) reaching up and out from the stem, so it reads as a leaf at 1x, not a blob.
- **Stage 0:** unchanged.

**Judgement calls:** a trunk of 3 px interior (stage 2) can only be mottled, not gnarled, so it
gets a bulge and flecks. Stage 3's bend is a one pixel jog, not a lean, to keep the limb join
at y 33 untouched. One round only; no leaf-level work (single leaf shapes, highlight rhythm)
was attempted.

Review: `art-source/build/review/yt2b-apple.png` (the same sheet as YT2's, `review_yt.py
apple`).

## Package YT3 (2026-12-12): apricot young stages finish

The apricot's four young stages finished from the approved YT1 blockouts by the YT2 method,
keeping each stage's silhouette, height, cell and foot: `apricot-young-0` (16x32, 7 px), `-1`
(16x32, 15 px), `-2` (16x32, 28 px), `-3` (48x56, 48 px). One look all year, the grown
apricot's summer greens. Nothing goes into `art/` or the game yet.

**Method:** `art-source/plants/apricot-young-seed.py` (frozen after the shape pass, `--force`
to overwrite) as the apple's: stages 0 to 2 are hand grids with digit leaf steps and `a` to `f`
bark (the grown apricot's paler ramp, `bark` 3 and 4 the body, a lit left, `a` the outline);
stage 3 is `leaves_hand.compose` on a base of the YT1 crown silhouette plus the YT1 limbs and a
hand drawn trunk, with `art-source/stamps/apricot-young-3-leaves.list` (the grown library; 119
leaves in five clumps, deep body, outward rim, lit upper left, a few hanging leaves; the
placements were laid out per clump by a script and then fixed in the file).

**Owner ruling 2026-12-12 (leaf size):** the leaves of stages 1 and 2 are no bigger than
stage 3's. They are hand grid leaves of 2 by 3 pixels (a lit tip, a shaded lower right), so a
clump holds several small leaves; stage 0 keeps its two larger leaves. The apple stages 1 and
2 get the same fix in another package.

**Judgement calls:** stage 3 trunk 8 px (YT1's 6) with a root flare 20 px wide closed to a soft
crease, mottled with `bark` 1 to 5 flecks and a knot with a one pixel bulge at y 41 to 42.
Stage 2 trunk 3 px interior with a bulge and a side tuft. The five stage 3 clumps keep YT1's
sky between; leaves may stand two pixels past the YT1 silhouette (the composer's reach), so
the clumps are a little fuller. Tones were not measured against the grown picture's shares.

**For the shape pass (YT3b):** stage 3 crown reads a little heavy and flat on the lit upper
left, and the hanging leaves merge into the low clumps; stage 3 limbs are one pixel and the
left limb's join to the trunk is thin; stage 2's right clump top is ragged but busy; stage 1's
left tuft and low leaf touch; trunk flecks could be rhythmically placed.

Review: `art-source/build/review/yt3-apricot.png` (the same sheet as YT2's).

**Owner look on YT2b (2026-12-12):** the apple stages approved as stages ("look good and
work"), except the leaves: on stages 1 and 2 they are too big. Ruling: young stage leaves are
the size of stage 3's (the grown tree's leaf library) or smaller, drawn as single hand placed
leaves (the grown trees' FT1d hand drawn leaf pass), for every species.

**Coordinator's look on YT3 (2026-12-12):** the apricot stage 0 leaves grew past YT1 (14 px
wide), the stage 1 and 2 leaves read as a grid of square tiles, and the stage 3 trunk is a thick
straight post where the grown apricot forks low into slender limbs. Next: YT2c, a hand drawn
small leaf pass on apple 1 and 2 and apricot 0 to 2 (Opus: it sets the small leaf method after a
Sonnet miss); then YT3b, the apricot stage 3 wood and the apricot shape pass.

## Package YT2c (2026-12-12): small leaf hand pass

A hand placed small leaf pass on apple stages 1 and 2 and apricot stages 0 to 2, after the
owner's leaf size ruling on YT2b. Heights, cells, feet and the trunks' bark are kept; the stage
3 pictures are unchanged.

**Stage 3's leaf size (measured):** the grown library in `apple-young-3-leaves.list` is 5 to 7 px
long and 2 to 3 px wide, 12 to 17 px a leaf (the filler `s` 7 px). As placed, overlap and the
cast shade leave about 2 to 3 px by 3 to 4 px of each leaf showing. The old apple stage 1 and 2
clumps were 4 by 5 px solid lumps (13 to 46 px joined), the old apricot stage 0 leaves 6 by 5 px
each (14 px across), the apricot stage 1 and 2 leaves 2 by 3 px blocks on a grid.

**The small leaf recipe (cherry, orange, peach and pomegranate copy it):**

1. Draw the stage's wood only (trunk, limbs, twigs) as a hand grid in the seed's letters.
2. Place leaves from the small library in `art-source/plants/leaves_small.py`: 3 to 4 px long, 2
   px wide, 3 to 6 px, a lens or teardrop with a one pixel tip: `u`, `ul` (up, leaning), `U`,
   `UL` (up and out), `r`, `l` (out), `dr`, `dl`, `d`, `dd` (hanging) and the filler `s`. Each
   leaf is lit on its upper left (`h`), shaded on its lower right (`o`).
3. Order: back leaves (S, D only low down) first, then mid leaves (M), then a few lit leaves
   (L) on the upper left of each clump. Direction follows place: up on top, out at the sides,
   hanging below. Tones as FT1d: D (1, 2, 3), S (2, 3, 4), M (2, 4, 5), L (3, 4, 5); no B.
4. `compose(base, places)` casts the gap tone under and right of each leaf onto the leaves
   behind it, then closes an olive outline round the sky, so each tip on the rim becomes a one
   pixel spike past the closed outline.
5. Finish by hand at 8x: limbs into the clumps, the fork, flat olive pockets. The PNG is the
   source. Check the leaf size beside stage 3 at the same zoom and at 1x on grass.

Apple: dense and round, leaves overlap with olive only as thin gaps. Apricot: small clumps of
four to six leaves at limb tips with sky between. Stage 1 a handful of leaves (about ten), stage
0 two or three.

**Per picture:**

- `apple-young-1`: the two 4 by 5 lumps and the side leaf become a round tuft of 12 small
  leaves on the stem, 11 px across (was 14 with the side leaf), top still y 17.
- `apple-young-2`: the four masses become 35 small leaves in layers (tips up on top, out at the
  sides, hanging below); the bottom rows were redrawn by hand with a two limb fork into the
  crown's dark underside and hanging leaves on both sides. The trunk below y 21 is unchanged.
- `apricot-young-0`: the two big leaves become three small ones (up left, up, up right) on the
  stem, 9 px across (was 14), 7 px tall.
- `apricot-young-1`: the grid tiles become two airy clumps of six leaves on the old twigs and a
  low side clump of three; bark unchanged.
- `apricot-young-2`: two clumps of nine and twelve leaves, sky between; the two limbs of the V
  were extended by hand up into the clumps (rows 12 to 15), and the side tuft on the trunk is
  three small leaves.

**Judgement calls:** two of the four tones (S, M) carry the crowns; a first round with D
backs read darker and busier than stage 3, so the apricot backs went S and the lit leaves L.
Apple stage 1 stays a flat topped tuft rather than a ball, so it reads as a sapling at 1x. One
fix round used.

Review: `art-source/build/review/yt2c-apple.png` and `yt2c-apricot.png` (`review_yt.py apple`
and `apricot`, copied).

## Package YT3b (2026-12-12): apricot young wood and shape pass

The apricot stage 3 wood redrawn and the px shape pass on the four young apricot stages. The
PNGs were edited in place by small scripts on the token grid (the seed was not re-run);
`apricot-young-seed.py` is frozen now and must not be re-run with `--force`. Heights, cells and
feet are kept; only existing palette colours are used.

- **Stage 3 wood:** the 8 px post is gone. The trunk is 6 px with outline (interior x 23 to 26)
  from the ground to a low fork at y 38, about a third of the height as on the grown apricot,
  with the grown trunk's warm bark (a lit `bark` 5 left edge broken by `bark` 4, `bark` 3 and 1
  flecks, a `bark` 2 right side) and a soft concave root flare (6 to 12 px interior over y 50
  to 54, a 14 px foot row) with no leg gap. Three slender limbs leave the fork: left and right
  2 px interior at the crotch tapering to 1 px, slightly crooked, up to the bottoms of the two
  low clumps; the centre limb 2 px tapering to 1 px with a one pixel jog at y 28, into the
  centre clump. All three show in the sky under the crown; the old limb glimpses inside the
  clumps above y 22 are kept. The leaf tuft on the old post (y 31 to 35) was removed, since
  the right limb now runs there.
- **Stage 3 crown:** the lit upper left broken with a sky notch on the left clump's rim (y 14),
  a darker under leaf below it and a darker seam in its flat lit block (x 5, y 12), and a notch
  and darker seam on the centre clump's upper left (x 17 to 21, y 11 to 12). Hanging leaves
  under the low clumps are set apart by an olive seam above them (left x 13 to 14, y 25; right
  x 33 to 34, y 26), the left one relit with a lit tip. Leaves touching new sky were closed
  with olive; two lone holes in the crown filled.
- **Stage 2:** the left clump's top left corner rounded, a notch on its left edge (y 12 to 13)
  so a small hanging leaf sits apart below it, the limb shown one pixel further into the clump
  and its right side outlined. The trunk base slimmed by one pixel a side (foot row 10 px, was
  12) and the root crease pixel removed. A lone hole and two gaps in the trunk's right outline
  beside the side tuft closed.
- **Stage 1:** a one pixel `bark` 2 twig joins the low side leaf to the trunk.
- **Stage 0:** unchanged.

**Judgement calls:** the limbs end at the low clumps' undersides rather than running visibly
to the top clumps, since the low clumps sit in front; the old glimpses inside the crown carry
the rest. The fork height follows the grown apricot's proportion, not YT1's (which forked at
y 28, under the crown). Limbs are 3 to 4 px with outline, under the grown tree's 4 to 5. The
stage 1 and 2 leaves of YT2c are kept as they are. One fix round (holes) used.

Review: `art-source/build/review/yt3b-apricot.png` (`review_yt.py apricot`, copied).

## Package YT4 (2026-12-12): cherry young stages finish

The cherry's four young stages finished from the approved YT1 blockouts by the YT2 method and
the YT2c small leaf recipe, keeping each stage's silhouette, height, cell and foot:
`cherry-young-0` (16x32, 8 px), `-1` (16x32, 15 px), `-2` (16x32, 27 px), `-3` (48x56, 52 px).
One look all year, the grown cherry's summer greens (`WARM`: `olive` 0, `turf` 2, `meadow` 1,
`turf` 3, `turf` 4) and its warm bark ramp. Nothing goes into `art/` or the game yet.

**Per picture:**

- `cherry-young-0`: a pointed top leaf and two side leaves angled up and out on a short stem,
  a small cross as YT1's.
- `cherry-young-1`: a tall tuft of about ten small leaves (`leaves_small` library) on the stem,
  a low hanging leaf on the right; the stem steps right towards the foot (YT1's curve).
- `cherry-young-2`: about 35 small leaves in a crown tapering to a single tip on top, widest
  low, tips up on top, out at the sides, hanging below; the stem curves left then right to a
  small flare. Olive pockets in the composed draft were filled by hand (rows 3 to 4 and 8 to 10).
- `cherry-young-3`: `leaves_hand.compose` with the grown cherry's library, 67 hand placed leaves
  in `art-source/stamps/cherry-young-3-leaves.list` (back, rim, mid and pocket, front). The YT1
  seam between the two low lobes is cleared to sky (`LOBE_GAP`), and the two limbs show in it
  from a fork at y 32. The trunk is new wood (`WOOD3`): 4 px interior at the fork, 5 px by y 41,
  an S curve (out to the right at y 37 to 41, back left below) as the grown cherry's, a root
  flare to the right, the grown trunk's warm bark (lit `bark` 5 left, `bark` 4 and 3 body,
  `bark` 2 and 1 flecks).

**Judgement calls:** leaf tones mostly S (body `meadow` 1, highlight `turf` 3) with M and L
only on the upper left, since a first round with M bodies read too bright: stage 3's tone shares
now sit on the grown cherry's (olive 46 %, `meadow` 1 18, `turf` 3 18, `turf` 2 13, `turf` 4 5
against 46, 20, 16, 13, 4). The small stages keep more olive (48 to 62 %), as outline and cast
shade dominate at that size. Density: leaves overlap less than the apple's, with olive seams
between masses and the sky gap between the low lobes, but no open clumps as the apricot's. A
first round left a flat olive hole in the middle of stage 3; six pocket leaves fill it. Two fix
rounds used.

**For the shape pass (YT4b):**

- Stage 3 crown reads rounder than the grown cherry's tall crown; lift the top mass with a few
  up leaves and roughen the left and right rims so the widest part sits low.
- Stage 3's lobe undersides are flat dark bands; one or two lit hanging leaves each, and the
  lobe gap could open a pixel wider.
- Stage 3 trunk: plain vertical bands in places; mottle as the grown trunk and soften the
  step at y 41 to 42 on the right edge; the flare may be a little wide.
- Stage 2 stem: the 1 px shifts of the curve leave notches in the outline; smooth into a
  rounder curve. Stage 2's crown top spike could be a small rounded leaf pair.
- Stage 1: the tuft is a little flat topped and the right hanging leaf reads as a blob at 1x.
- Stage 0: side leaves read a bit chunky; thin their outer tips.

**Files:** `art-source/plants/cherry-young-0.png` to `-3.png`, `cherry-young-seed.py`,
`art-source/stamps/cherry-young-3-leaves.list`.

Review: `art-source/build/review/yt4-cherry.png` (`review_yt.py cherry`).

## Package YT4b (2026-12-12): cherry young stages shape pass

The px shape pass on the four finished young cherry stages, judged crop by crop at 8x and at 1x
on grass, shape level only. The PNGs were edited in place by small scripts on the token grid
(existing palette colours only); `cherry-young-seed.py` is frozen now and must not be re-run with
`--force`. Heights, cells and feet are kept.

- **Stage 3 crown:** now a tall crown widest low, not a round ball. The upper left rim (y 10 to 14)
  and upper right rim (y 9 to 13) were cut back so the crown is 13 px wide at y 10 to 13 and 28 px
  wide at y 26, with stepped shoulders between. The lobe gap is one pixel wider on the left
  (x 21 to 24 at y 28 to 31, the left limb's outline kept). Four lit hanging leaves under the
  lobes (a lit `turf` 4 top left, `turf` 3 and 2 body, olive point): two under the left lobe,
  two under the right.
- **Stage 3 trunk:** the lit `bark` 5 left edge is broken by `bark` 4 in four rows, with a few
  `bark` 5 flecks inside, `bark` 3 and `bark` 1 flecks in the body; the right edge bump at
  y 39 to 42 is shortened by a pixel at y 43; the root flare is one pixel narrower a side on
  its last two rows (foot row 16 px, was 18).
- **Stage 2:** the stem's zigzag of one pixel shifts is replaced by monotone edges (right edge
  7, 8, 9 down to the flare, left edge 5, 6, then 5, 4 into the foot), so the outline has no
  notches; the crown top is a two pixel rounded tip with a lit leaf, not a one pixel spike.
- **Stage 1:** the right hanging leaf is redrawn as a clean diagonal pointed leaf (lit top left,
  `turf` 2 right) hanging from the crown, and the tuft gets a second small tip on the upper
  right so the top is no longer flat.
- **Stage 0:** the side leaves are thinner: the underside slants up to the outer tip, and the
  outermost outline pixel is gone on each side, so they read as angled leaves, not blobs.

**Judgement calls:** the top of stage 3 was not lifted with new up leaves, since the height
is kept; narrowing the shoulders below it does the work. The trunk keeps its 5 px width, only the
bump and the flare edge were softened. No leaf-level work was attempted. One round used.

Review: `art-source/build/review/yt4b-cherry.png` (`review_yt.py cherry`).

## Package YT5 (2026-12-12): orange young stages finish

The orange's four young stages finished from the approved YT1 blockouts by the YT2 method and
the YT2c small leaf recipe, keeping each stage's silhouette, cell and foot: `orange-young-0`
(16x32, 8 px), `-1` (16x32, 16 px), `-2` (16x32, 28 px), `-3` (48x56, 53 px; the top tips stand
one or two pixels over YT1's 15, 27 and 51, as the apple's stage 3 does). One look all year:
the grown orange's darker summer greens (`GREEN_BY`: olive gaps, `turf` 1, `turf` 2, `meadow` 1,
`turf` 3, `turf` 4 only if a B tone is used, none is). Nothing goes into `art/` or the game yet.

- **Method:** `art-source/plants/orange-young-seed.py`. Stages 0 to 2 are a hand drawn wood
  grid (`WOOD`) with small leaves from `leaves_small.py` placed by hand (`PLACES`, back first)
  and composed by `leaves_small.compose`; a `FIX` table holds hand fixes (empty so far). Stage 3
  is `leaves_hand.compose` on the YT1 crown silhouette and the hand drawn wood `WOOD3`, with
  `art-source/stamps/orange-young-3-leaves.list` (the grown orange's library, which is the
  apple's; 62 placements started from the apple's young crown, moved one pixel right and up to
  the orange's crown, which has the same bounds).
- **Stage 0:** a tiny dark ball of five small leaves (two shaded fillers behind, two up leaves,
  one lit filler) on a one pixel stem.
- **Stage 1:** a small dark ball of 16 small leaves: a back row of out and filler leaves so no
  sky shows through, up leaves on top, hanging dark leaves below; a thin stem widening to the
  foot.
- **Stage 2:** a compact dense ball of 36 small leaves on a long straight 2 px stem (`bark` 4
  lit, 2 shade), with a short flare at the foot; a back fill of shaded out leaves under the
  others closes the sky holes a first round had.
- **Stage 3:** the round dense crown (overlapping leaves, olive only as thin gaps and the dark
  underside); three slender limbs (one pixel bark inside their outline) fan from a crotch at y 34
  into the crown's underside; a long straight round trunk 5 px inside its outline (YT1's 4),
  from the grown orange's dark ramp (`bark` 4 lit left edge, 3 and 2 body, 1 shade right, small
  mottling), and a soft root flare on both sides with no leg gap.

**Judgement calls:** YT1's dark V under the stage 3 ball (rows 30 to 34) is cleared to sky from
y 32, so the three limbs show as the brief asks; the ball itself keeps its outline. The trunk
stays darker than the apple's (no `bark` 5, `bark` 4 only on the left edge) for "round and
dark". Stage 3's tone shares sit at the grown orange's (olive 49 %, `meadow` 1 17, `turf` 2 14,
`turf` 1 11, `turf` 3 9 against 45, 17, 15, 12, 10). One fix round used (stage 2 holes, stage 0
shape, darker trunk, symmetric flare).

**For the shape pass (YT5b):**

- Stage 3: the limbs are short one pixel posts under a flat dark underside and read a little as
  a comb; thicken them (2 px inside) and let the underside hang a few leaves between them. The
  crown's lower left edge (x 9 to 13, y 18 to 27) is bitty; round it into the ball. The trunk
  is plain vertical bands; add the grown trunk's mottling and a slight lean or knot.
- Stages 0 to 2 carry more olive (54 to 61 %) and less `turf` 2 than the grown tree; move a few
  M leaves to S so the bodies sit on `turf` 2.
- Stage 1's crown is flat topped with two lumps; round its top a little towards the ball.
- Stages 1 and 2 stand one pixel over YT1 at the top tips; trim if the shape pass wants the
  exact heights.

Review: `art-source/build/review/yt5-orange.png` (`review_yt.py orange`).

## Package YT5b (2026-12-12): orange young stages shape pass

The px shape pass on the four young orange stages, judged at 8x beside the grown orange and at 1x
on grass. The PNGs were edited in place by small scripts on the token grid (the seed was not
re-run); `orange-young-seed.py` is frozen now and must not be re-run with `--force`. Heights,
cells and feet of every stage are kept; only existing palette colours are used.

- **Stage 3 limbs:** the three one pixel posts are now 2 px interior limbs with outline, leaving
  the crotch (a flared join row at y 33 to 34) and fanning to the crown's underside: left to
  x 17 to 18, centre straight at x 24 to 25, right to x 31 to 32 at y 29. Lit `bark` 4 on the
  left, `bark` 3 and 2 on the right. The gaps between the limbs are filled with hanging leaves
  (`meadow` 1, `turf` 3, 2, 1, a small triangle each side), so the flat dark underside no longer
  shows a comb.
- **Stage 3 crown:** the bitty lower left edge (x 9 to 12, y 15 to 27) is rounded into the ball:
  two spur pixels at y 15 and y 20 removed, the concave bite at y 22 to 27 filled with outlined
  leaf tones.
- **Stage 3 trunk:** the plain bands are broken: a knot with a three pixel bulge on the right
  (y 40 to 42) and a dark `bark` 1 eye on it, `bark` 4 flecks in the body, `bark` 1 and 2 crack
  pixels, and the lit left edge broken by `bark` 3 pixels at three rows.
- **Stage 2:** olive leaf share cut from 54 % to 50 % (the grown orange's is 45 %): six dark
  interior gap pixels became `turf` 2 or `meadow` 1.
- **Stage 1:** the flat top with two lumps is rounded into a ball (a four pixel top row, then a
  seven pixel row, over the existing nine pixel row); four interior gap pixels lightened as
  above (54 % to 49 %).
- **Stage 0:** one olive gap pixel became `meadow` 1, one outline pixel `turf` 2 (61 % to 57 %).

**Judgement calls:** the limb gaps are enclosed triangles, so the hanging leaves read as
leaf fill between the limbs, not as a fringe below them. Stage 0 has too few pixels to reach the
grown share without losing its dark outline, so it stays a little darker. Tops of stages 1 and 2
were not trimmed (stage 1's top row is the same y as before). The trunk keeps no `bark` 5 and no
lean, only the knot. One round used, plus a stage 0 fix (a misplaced pixel, redrawn).

Review: `art-source/build/review/yt5b-orange.png` (`review_yt.py orange`).

## Package YT6 (2026-12-12): peach young stages finish

The peach's four young stages finished from the approved YT1 blockouts by the YT2c small leaf
recipe, keeping each stage's silhouette, height, cell and foot: `peach-young-0` (16x32, 9 px),
`-1` (16x32, 15 px), `-2` (16x32, 28 px), `-3` (48x56, 52 px). Tall and thin (ruling 1), one look
all year. Nothing goes into `art/` or the game yet.

- **Stage 0:** a slim one pixel stem (`bark` 3 with a lit `bark` 4 fleck), one narrow upright
  leaf on its tip, a drooping leaf out to the left and a small filler low on the right.
- **Stage 1:** a thin stem leaning right (one pixel inside its outline, two at the foot), small
  leaves along it: an upright top pair, drooping leaves out right and left, a low left leaf with
  a hanging leaf under it and an outward leaf on the right; ten leaves.
- **Stage 2:** a slim stem leaning right (two pixels below the crown, one inside it, a small
  flare at the foot) running up through the crown; an upright tuft on top, drooping leaves
  along the stem, and two hanging strands of three leaves each at the sides, hanging lower than
  the middle; 17 placements.
- **Stage 3:** `leaves_hand.compose` on a base of the YT1 crown silhouette and the hand drawn
  wood `WOOD3`, with the grown peach's long narrow leaf library (`peach-leaves.list`, FT5e) in
  `art-source/stamps/peach-young-3-leaves.list`: up and out on the top rim, arching out at the
  sides, hanging below, and hand placed hanging leaves on the four strands and the lower rim.
  The sky between the strands is kept to YT1's gaps: the seed clears leaf pixels the composer
  let reach into it and closes the leaves beside it with the outline. Wood: a trunk 3 px inside
  its outline (YT1's 3 to 4), leaning right, forking low at y 34 into two slim limbs (the grown
  peach's Y) that reach the crown's underside in the sky beside the middle strand, and a small
  root flare widening from y 49 to a 15 px foot row; the grown trunk's warm ramp (`bark` 0
  outline, `bark` 4 lit left with `bark` 5 flecks, `bark` 3 body, `bark` 2 right, `bark` 1
  flecks).

**Judgement calls:** the greens are the grown peach's summer as the game shows it
(`peach-summer.png`, `SUMMER_BY["peach"]`: the warm set, `turf` 2, `meadow` 1, `turf` 3, `turf`
4), not `peach.png`'s spring greens that YT1 read (`meadow` 4, `turf` 4, `turf` 2): on
`home-summer` the spring picture's `meadow` tones turn tan, and the rulings give the young trees
the summer greens. So the young peach shares the apple's greens and its shape tells it apart.
Note `review_yt.py` shows `peach.png` as the grown tree, so the review's grown peach looks tan;
the summer peach is `peach-summer.png`. Stage 3's placements were drafted once by a script (a
jittered scatter over the silhouette, leaf kind by place) and then edited by hand: the strand
and lower rim leaves placed by hand, back leaves on the right and low down moved to D and mid
leaves there to S, so the tone shares sit by the grown summer peach (olive 45 %, `meadow` 1
13 %, `turf` 3 22 %, `turf` 4 11 %, `turf` 2 6 % against 47, 13, 15, 11, 11). One top leaf was
moved down a row to keep the height at 52. Two fix rounds used (stage 2 trunk nubs and its
missing outline pixel; stage 3 trunk thinner and the root flare made less one sided).

**For the shape pass (YT6b):**

- Stage 3: the four strands read only faintly at 4x; olive seams above each strand and a lit
  tip or two on the strands would part them from the crown. The crown is a little even and
  round on top; a notch or two would let it lean right more as YT1 does.
- Stage 3: the trunk bark is regular bands; it wants the grown trunk's mottling and a crease or
  two at the root flare, which is still heavier on the left.
- Stage 2: the strands blend into the middle at 1x; a pixel of sky between each strand and the
  stem low down would show them. The crown sits a little dark at its foot.
- Stage 1: the low left leaves read as a blob at 1x; one sky pixel between them and the stem.
- Stage 0: fine; the right filler leaf could go if it reads as noise.

**Files:** `art-source/plants/peach-young-0.png` to `-3.png`, `peach-young-seed.py`,
`art-source/stamps/peach-young-3-leaves.list`.

Review: `art-source/build/review/yt6-peach.png` (`review_yt.py peach`).

## Package YT6b (2026-12-12): peach young stages shape pass

The px shape pass on the four young peach stages, judged at 8x beside the grown summer peach
and at 1x on grass. The PNGs were edited in place by small token scripts (existing palette
colours only); `peach-young-seed.py` is frozen and must not be re-run with `--force`. Heights,
cells, feet and silhouettes are kept.

- **Stage 3 crown:** a notch on the upper left shoulder (y 11 to 12, x 15 to 16) so the crown
  leans right. The four strands are parted from the crown by olive seams above them (x 14 at
  y 25, x 20 at y 26, x 28 to 29 at y 26) and given lit tips (`turf` 4 at the foot of the left,
  second and third strands and the small leaf beside them).
- **Stage 3 trunk:** the regular bands are broken with `bark` 5 and `bark` 3 flecks in the lit
  left edge, `bark` 1 flecks in the body and `bark` 3 breaks in the right side (y 36 to 47).
  The root flare now has a lighter left (a `bark` 5 edge stepping down y 50 to 54) and
  `bark` 1 and 2 creases on its right, so it is no longer heavier on the left.
- **Stage 2:** sky between the left and right side strands and the stem low down (the left
  strand's inner pixels at y 16 and the right strand's at y 16 to 17 cleared and re-outlined),
  and a stray outline pixel at the right strand's foot removed.
- **Stage 1:** a one pixel notch of sky between the low left leaves and the stem (x 5, y 28),
  the leaf re-outlined, and a lit pixel (`turf` 4) on its top so it reads as a leaf at 1x.
- **Stage 0:** unchanged (the right filler leaf kept, it reads as a leaf).

**Judgement calls:** one fix round (a first attempt put flare edits four pixels off and was
redone from the backup). The crown notch is a single shoulder bite, not a full redraw of the
top rim. Stage 2's dark foot was left as it is. The review's grown tree is `peach.png`
(spring tones, tan); judge greens against `peach-summer.png`.

Review: `art-source/build/review/yt6b-peach.png` (`review_yt.py peach`).

## Package YT7 (2026-12-12): pomegranate young stages finish

The pomegranate's four young stages finished from the approved YT1 blockouts by the YT2 method
and the YT2c small leaf recipe, keeping each stage's silhouette, height, cell and foot:
`pomegranate-young-0` (16x32, 6 px), `-1` (16x32, 12 px), `-2` (16x32, 23 px), `-3` (48x56,
44 px), the shortest at every stage. One look all year. Nothing goes into `art/` or the game yet.

**Greens:** the grown pomegranate's summer (`SUMMER_BY["pomegranate"]`, as
`pomegranate-summer.png`: the olive gaps and outline, `meadow` 0, `lawn` 1, `meadow` 1, `leaf` 4,
`leaf` 5 the gloss), not YT1's `meadow` 5, `turf` 4, `meadow` 2, which are the grown tree's
spring (`GREEN_BY`, `pomegranate.png`) and render pale and yellow on `home-summer`.

**Per picture:**

- `pomegranate-young-0`: three small leaves low and wide (out left, a small filler in the
  middle, out right) on a one pixel stem, 14 px across.
- `pomegranate-young-1`: two short stems that part into a small V and lean out, a clump of
  small leaves on each top (up leaves, a lit filler, a drooping leaf on the outer side) and a
  low side leaf on each side at y 25 to 26; 11 leaves.
- `pomegranate-young-2`: 25 small leaves in layers over the YT1 crown (up on top, out at the
  sides, hanging below), widest low; two stems of 2 px interior that stand apart under the
  crown (sky at x 8, y 22 to 25) and join above a soft flare, foot row 12 px.
- `pomegranate-young-3`: `leaves_hand.compose` on the YT1 crown with the grown pomegranate's
  small glossy leaf library, 62 leaves and 15 pocket fillers in
  `art-source/stamps/pomegranate-young-3-leaves.list`, placed as FT6c (random spacing, tone
  from the YT1 shading, angle by band) plus 13 tip pixels on the top rim. Wood: two stems of
  3 px interior on the grown trunk's lighter ramp (`bark` 4 and 3 bodies, `bark` 2 shade, a
  `bark` 5 fleck, `bark` 0 seam and outline), parting into a V under the two low masses (sky
  between them, y 32 to 41), joined from y 42 down into a soft root flare 18 px wide with no leg
  gap. Above y 40 the wood stays behind the crown, so the stems come out from under the masses.

**Judgement calls:** the summer greens above. Stages 0 to 2 carry a `soften` step in the seed:
an olive pixel inside a crown with no sky beside it and three or more leaf neighbours goes to
`meadow` 0, so the crowns are not darker than the grown tree; tone shares (greens only, olive
first) now stage 0 61 %, stage 1 58 %, stage 2 49 %, stage 3 51 % against the grown summer's
49 %, with `leaf` 4 at 3, 14, 9 and 10 % (grown 9). Stages 0 and 1 stay high on olive since
nearly every pixel at that size is a rim pixel. Stage 3's `leaf` 5 gloss is 3 % (grown 5).
The stems are thicker than YT1's (3 px interior each at stage 3, YT1's 2) towards the grown
trunk cluster. One fix round used (stems parted, lighter bark, more glossy leaves, tips, the
soften step).

**For the shape pass (YT7b):**

- Stage 2: the crown's bottom edge reads as a straight line above the stems and its sides as
  squared corners; break both with a hanging leaf or a notch. The stems still read a little as
  one dark block at 1x; a lit `bark` 4 pixel or two and a softer seam would part them.
- Stage 3: the trunk below the V (y 42 to 49) is plain parallel bands; it wants the grown
  trunk's mottling and a little twist. The tip pixels on the top rim could be checked one by
  one (some read as stray pixels at 8x). A few more `leaf` 5 glossy highlights on the upper left
  of the masses would bring the gloss to the grown tree's share.
- Stage 1: the two stems meet in a short block at y 27 to 30; a pixel of sky or a seam would keep
  the "two stems" read. The left clump's lit leaf sits a little flat.
- Stage 0: the middle filler could stand one pixel taller as an up leaf, if the height allows.

**Files:** `art-source/plants/pomegranate-young-0.png` to `-3.png`, `pomegranate-young-seed.py`,
`art-source/stamps/pomegranate-young-3-leaves.list`.

Review: `art-source/build/review/yt7-pomegranate.png` (`review_yt.py pomegranate`, with the
grown tree shown as `pomegranate-summer.png`, the summer the young stages follow; the stock
script shows `pomegranate.png`, the spring).

## Package YT7b (2026-12-12): pomegranate young stages shape pass

The px shape pass on the four young pomegranate stages, by small scripts on the existing palette
colours (the seed was not re-run; `pomegranate-young-seed.py` is frozen now and must not be re-run
with `--force`). Heights, cells and feet are kept.

- **Stage 3:** the trunk below the V (y 44 to 47) now jogs one pixel right and back, so it reads
  as a slight twist, with a lit `bark` 5 fleck, a `bark` 1 fleck at y 43 and the seam between the
  two stems softened to `bark` 2 on two rows. A stray tip pixel above the crown (x 28, y 12) was
  removed. Seven `leaf` 5 gloss pixels were added on the upper left of the masses.
- **Stage 2:** the squared corners are rounded (the four corner pixels at y 14 and 20 to 21 cut),
  and a small two by two hanging leaf now sits under each low side, so the crown's bottom edge is
  no longer one straight line. The stems got lit `bark` 4 and 3 pixels and the seam between
  them alternates dark and `bark` 2 at y 26 to 28, so they part at 1x.
- **Stage 1:** the stems now stay apart one row longer: the V's seam is two pixels wide at y 27 and
  the join is at y 28, a diagonal instead of a four row block. The left clump's lit leaf has a
  `leaf` 5 gloss pixel.
- **Stage 0:** unchanged. The middle filler cannot stand a pixel taller: the stage is held at
  6 px (ruling 1).

**Judgement calls:** stage 2's right hanging leaf touches the stem outline at x 12 to 13, accepted
at 1x. The crown sides of stage 2 stay near the cell width, so the rounding is one pixel only.
One round used; no leaf-level work.

Review: `art-source/build/review/yt7b-pomegranate.png` (`review_yt.py pomegranate`).

**Coordinator's look on YT4 to YT7b (2026-12-12):** all four species pass for the owner's look.
For the owner to judge: the orange stage 3 trunk is stout under the ball; the cherry stage 3
shoulders step a little square at the top; the pomegranate stage 2 is still boxy (a square crown
on a stem block). `review_yt.py` now shows the grown summer picture (`<species>-summer.png`)
where the summer is its own recolour (peach, pomegranate); the peach and pomegranate young
stages use `SUMMER_BY`, the others their grown greens. Reviews: `yt4b-cherry.png`,
`yt5b-orange.png`, `yt6b-peach.png`, `yt7b-pomegranate.png`.

## Package YT8 (2026-12-12): young fruit trees in game

The 24 finished young stages (six species, stages 0 to 3) replace the `fruit-tree-<n>`
placeholders. **Sheets:** `art/trees/fruit-trees-<season>` now also holds
`tree-fruit-<species>-young-<0..3>-<season>` in every season's sheet: stages 0 to 2 are 16 by 32
with the foot anchor (8, 31), stage 3 is 48 by 56 with (24, 55), sources
`art-source/plants/<species>-young-<n>.png`. **Draw:** `fruitTreeYoungKey` in
`src/core/fruittreeart.ts` (pure, tested); `farm-draw.ts` draws it for stages 0 to 3 when the
texture exists, else the old placeholder ("Glimpse art off"). Stages 0 to 2 keep the foot shadow
(foot 8 for stage 0, 10 for 1 and 2); stage 3 takes the wild trees' ground shadow like the grown
tree (owner, 2026-12-12). Young trees show no fruit. Touch, blocking and touch area unchanged.

**Judgement calls:** the season palette variants recolour the leaf ramp (fall brown, winter
white), unlike the tea bush, whose greens sit outside the recoloured ramps and so look the same
all year. To keep the one-look ruling the exporter draws the young pictures on the summer palette
in every season (`fixed=` in `objects`); the grown trees are unchanged.

Review: `art-source/build/review/yt8-in-game.png` (summer, one row a species: stages 0 to 3 and
the grown tree, the player at the left) and `yt8-in-game-winter.png` (winter, stage 0 above and
stage 3 below, six species across; the crop shows the first four or five).

**Owner look on YT4b to YT7b (2026-12-12):** cherry stage 3 mirrored, its trunk bent the wrong way against the grown tree, then re-lit from the upper left; orange stage 3 trunk too big against the grown tree; peach stage 3 trunk shortened so the main branches sit no higher than the grown tree's; pomegranate stage 3 wants a third main branch as the grown tree. Fixed in YT4c to YT7c below; the fruit tree sheets re-exported after them.

## Package YT4c (2026-12-12): cherry stage 3 mirror and re-light

At the owner's request the coordinator first mirrored `cherry-young-3.png` horizontally so the
trunk bends the same way as the grown cherry. That put the light on the upper right, so this
package moves it back to the upper left, per the owner ("re-light cherry please just to be
consistent"). Silhouette, trunk curve, height, cell, foot and outline are unchanged.

- **Method:** a small script reversed the colour order inside every horizontal run of same-class
  pixels (leaf tones or bark tones), runs bounded by the outline, transparency or the other class.
  Existing palette colours only, no new colours, no pixel moved off its run.
- **Trunk and limbs:** the lit `bark` 5 and 4 edge is on the left again, dark `bark` 2 and 1 on the
  right, as the grown cherry.
- **Leaves:** within each leaf mass the lit `turf` 4 and 3 tips sit on the left of each run, shade
  (`turf` 2 and olive) to the right.
- Judged at 8x beside stage 2 and the grown tree, and at 1x on grass; one pass, no second fix.
  `cherry-young-seed.py` stays frozen.

## Package YT5c (2026-12-12): orange stage 3 trunk

Owner fix: the stage 3 trunk was too big beside the grown tree. In `orange-young-3.png` the trunk and root flare (rows 35 to 55) were resampled row by row from the existing pixels: the trunk went from 7 px to 5 px wide (6 px at the knot rows), centred on x 24, and the flare was narrowed to about 78 percent of its width (foot row 17 to 13 px). Dark ramp, mottling, knot, the three limbs, crown, height, cell and foot centre are unchanged. Edited in place; the seed stays frozen. Review: `art-source/build/review/yt5c-orange.png`.

## Package YT6c (2026-12-12): peach stage 3 fork

Owner fix: the stage 3 main branches left the trunk higher than the grown peach's. In `peach-young-3.png` four plain trunk rows (old rows 37 to 40) were cut and the crown and limbs shifted down 4 px, so the fork now sits lower in proportion. The picture is 4 px shorter (48 px of art, top row 8), the foot row stays at the bottom of the 48x56 cell. Crown, strands, lean and bark are unchanged (trunk x stays 24 to 28 across the cut). Edited in place; the seed stays frozen. Review: `art-source/build/review/yt6c-peach.png`.

## Package YT7c (2026-12-12): pomegranate third branch

Owner fix on `pomegranate-young-3.png`: "stage 3 needs a third main branch showing
to match the grown tree." The grown pomegranate shows three main stems leaving the
base (left, centre, right, the right one leaning out under the crown). Stage 3 had
two stems in a V.

- Added a third stem on the right, rising from the shared trunk at about y47 and
  leaning right into the crown at y39 to y40 (cols 28 to 35). It is 5 px wide with the
  same outline, bark ramp and light-left, dark-right shading as the other two, and a
  sky gap shows between it and the centre stem, as in the grown tree.
- Edited in place with a small script on existing palette indices only (rows 40 to 47).
  Crown, height, cell (48x56) and foot unchanged. Seed stays frozen.
- Review: `art-source/build/review/yt7c-pomegranate.png`; judged at 8x and 1x beside the grown tree.
