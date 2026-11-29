# 115 Sprite sheet pipeline

Status: **settled in outline** (2026-11-29; details still open, see the end). The owner chose image files seeded from the code art (note 99,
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
   `["egg", "milk", "honey", ...]`). An editor's own working file (an `.aseprite` file, say)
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
5. **Seeding.** A one-time export script (`scripts/art/export-sheets.mjs`) runs the game in a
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
  which places every tile by hand (saved page Modding:Maps). Left to design: how the detail
  layer is stored in the map files.
- **Piece set: 16 per ground type per season, dual grid** (owner, 2026-11-29, after comparing
  `art-source/autotile-test/compare_16_vs_47.png` and `compare_matched.png`; the owner preferred
  the 16 look in both). Pieces sit on cell corners, half a tile off the map grid; the map
  painter places them offset with one extra row and column at the edges. Ground types are drawn
  over each other in a fixed order. - **Look: A** (owner, 2026-11-29, `look_choices.png`): every ground type, water included, is
  drawn full width (the drawn edge is the cell edge, so it matches where you can walk) and cells
  touching only at a corner join. Staircase edges on diagonals are handled by:
  - **Diagonal pieces** (`diagonals_and_edges.png`): 10 more per ground type (4 outer corners, 4
    inner corners, 2 joins) cut at 45 degrees. The painter uses one only where the same piece
    repeats one cell along the 45 degree line, so diagonal runs become straight lines while
    plazas, lone cells and holes keep round corners. That makes 26 pieces per type per season.
  - **Edge variants:** 2 or 3 versions of each straight edge piece (a grass notch, a path bulge,
    a tuft), picked by a stable random per spot, to break the regular rhythm.
  - **The detail layer** on diagonals that matter, and the map habit of straight runs with bends.

## Still open

- Where a diagonal meets a straight path or a plaza corner, the joint pieces need a look on the
  style target (the test shows a cut plaza corner where a diagonal runs into it).
- How the detail layer sits in the map files (a Tiled layer with its own small tileset is the
  likely fit with ADR 0014).
- The sheet list and cell names per family, made by the export script.
- Portraits: pencil or pixel, after the owner's look at the witch test (note 99).
