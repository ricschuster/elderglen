# 99 Art polish and style sheet

Status: **building** (2026-11-13). The owner asked for an art pass over everything the
player sees, aimed at the finish of Stardew Valley, ahead of M3d. This note is the shared
style sheet for that pass and records how the art is put together. It does not change any
map layout, rule or number. All art stays original and drawn in code (ADR 0002,
`ASSET_LICENCES.md`); nothing is copied or traced from Stardew Valley or any other game.

## What the pass covers

Everything on screen: the land, water, trees, buildings outside and inside, the mines,
people, animals, creatures, crops, forage, objects, item pictures, the HUD, every menu
screen, the title screen, light and weather.

## Style rules

- **Pixel grid.** Tiles are 16 px (note 06). Art is painted at 1x and shown at a whole
  number zoom. No smoothing, no sub-pixel art, no rotated or scaled sprites (a wind up
  swell and such excepted).
- **Light** falls from the top left. Tops and left sides are lit, bottoms and right sides
  shaded. Standing things cast a short soft shadow on the ground, down and to the right.
- **Colour.** Each material has a ramp of four or five tones. Shade by shifting hue as
  well as value: shadows lean cool (toward blue and purple), lights lean warm (toward
  yellow). Saturated, warm and friendly, never grey mud. No pure black: the darkest
  outline is a deep tone of the thing itself.
- **Outline.** Figures, animals, creatures, objects and item pictures carry a one pixel
  dark outline, tinted to the thing (dark brown for skin and wood, dark green for leaves).
  Terrain has no outline.
- **Texture.** Large surfaces are broken by clusters, not noise: grass tufts, plank
  seams, shingle rows, stones. No single pixel speckle fields, no flat fills over 8 by 8.
- **Seasons.** Outdoors the land and the trees change by season: fresh green spring,
  deep green summer, gold and rust fall, snow in winter. Interiors and the mines do not.
- **Sizes.** People are 16 by 32 px with four facings and a four frame walk (note 15).
  Farm animals are up to 32 by 32. Trees are tall (up to 48 by 80) and rise from the tile
  they stand on. Buildings are drawn whole, with a roof, eaves, windows and a door, over
  the block of wall tiles the map gives them.
- **Draw order** (`src/scenes/depth.ts`). Flat things lie on the ground. Standing things
  sort by their feet, so a figure walks behind a tree and in front of the next one.
  Canopies and roofs nobody can stand in front of use the `above` depth.

## How the art is put together

- **The painted map** (`src/scenes/mapart.ts`). The map files keep their twelve
  placeholder tile ids (ADR 0014: the committed map JSON is the source). The scene no
  longer stamps one picture per id. Each visible tile layer is painted once onto a canvas
  by passes that see a cell's neighbours, the layers under it, the season and the kind of
  place. Under the sky `art-terrain.ts` paints grass, flowers, path, water, earth and
  the map trees, and `art-structures.ts` paints wall, roof, door and bin as buildings,
  stone walls and bridges. Indoors and underground `art-interiors.ts` paints every id.
  A pass can also add tall, depth sorted props and moving water.
- **Sprites** are canvas textures painted at start up, as before: `art.ts` and its
  companions. A picture taller or wider than a tile stands on its tile's bottom centre.
- **The interface** has its own pixel font and framed panels, shared by the HUD and every
  menu screen.

## How art is made from now on (decided 2026-11-29)

The owner chose image files, seeded from the code art. Today's painters export their
pictures once as PNG sprite sheets, which become the source and are edited in a pixel
editor (Aseprite or LibreSprite) by the owner, Claude or a hired artist. The game loads the
sheets. The code painters retire sheet by sheet. Not yet designed: the sheet layout, the
file names, the export script, the loader and how seasons and tints are kept.

Portraits: pixel art from the owner's pencil drawings (owner, 2026-11-29; note 15 decision 1). Owner asked
whether a pencil drawing can be the base of a pixel portrait (2026-11-29).
Test the same day (`art-source/witch-pixel-portrait-test/`, `compare.png`): the witch drawing,
cropped to head and shoulders, shrunk to 64 by 64, each part sorted by material onto its own
ramp, a tinted outline, then a hand pass on the face (eyes, mouth, blush). Shrinking and
cutting the colours alone gives mud (`auto-steps-only.png`); the material ramps and the
hand-drawn face are what make it read. The owner chose this way after looking.

## Style target (2026-11-29, in progress)

A scripted mock-up sets the look before any sheet is drawn: a farm start of 20 by 12
tiles with a cottage corner, bin, plaza and a 45 degree path, tilled soil with crops at
four stages, fence, tree, rocks, bush, pond with dock and reeds, small props, and one
villager on the note 15 body (`art-source/style-target/make_target.py`, output
`target-v2-3x.png` to `target-v7-4x.png`, `palette-draft.png`). Decided so far (owner):

- **Outline: dark all round** (Stardew, from memory). The darkest tone of the thing's own
  ramp on every edge. A softer outline, one tone lighter on the lit top and left, was
  shown beside it and read less well on busy grass.
- **Richer, Stardew level of detail.** Dense grass tufts, sunlit patches, clover and
  flower groups; stones and creeping grass on paths; clods and watered tiles in soil;
  small props (weeds, twigs, stumps, mushrooms, reeds, pots, a barrel, ivy, moss).
  Version 1 was calmer and was judged too plain.
- **Palette: shared core, a land palette per ring, an accent set.** The core (skin, hair,
  cloth, and accent ramps such as pink, gold and red) is the same everywhere, so a person
  looks the same in every ring. The land ramps (grass, leaf, soil, path, wood, stone, roof,
  water, plaster and so on) are a set per ring or region: ring 1 gentle green and the
  mines, ring 2 an elven valley and wild lands, ring 3 grim dark lands and a white stone
  city. Items, fish, gems and effects may also use an accent set. Every ramp has five tones,
  shifted cool in shade and warm in light. A sheet checker enforces the palettes per sheet
  family (note 115). The ring 1 draft is 15 ramps of five plus three inks; the target
  uses 77 colours and none outside the palette.

After version 2 the owner showed a Stardew farm screenshot (1920 by 1080, 4x zoom) and said
it still looked much better. Looking at it, density was not the gap; these were, and
version 3 applies them (observed look only, nothing copied):

1. **Ink outline.** A near black outline tinted per family (warm, cool, green), on the
   outer edge and on inner part lines: each plank, shingle, rail, frame and shutter.
2. **Wider ramps.** Highlights near cream and yellow, shadows deep; not a narrow middle.
3. **Chunky shapes.** Fence posts about 6 px wide with rounded caps and thick rails;
   props a little larger than their tile.
4. **Depth on buildings.** A 3/4 roof with a hip side and ridge, a deep eave shadow,
   recessed windows with frames, sills and shutters, a plank deck with steps.
5. **Calm ground, busy objects.** Ground is low in contrast; the strongest detail sits in
   objects and tall grass clumps (no outline, dark at the root, light at the tips). Corrected
   by version 5: the ground is low in contrast but textured all over, never flat.
6. **Strong cast shadows**, two tones down in the middle, one at the rim.

The target is judged at 4x, the zoom of that screenshot. Version 4 adds trees of hard
edged leaf clumps with inked gaps between them, bigger crops with leaf ovals, tile seams
and rim stones on tilled soil, and stones along the pond bank (`target-v4-4x.png`,
`target-v4-closeups.png`). The villager stays 16 by 32 (owner, note 15).

Version 5 (`target-v5-4x.png`, `target-v5-closeups.png`) follows eleven more screenshots
from the owner (farm, pond, river, town street, trail, interiors; spring and rain). Looking
at them, again observed look only:

1. **Ground textured all over.** Grass is a dense field of small blade marks in three tones
   over soft shade, mid and sunlit zones; dirt has a fine speckle, pebble groups and dents.
2. **No line where grass meets path.** A jagged fringe of blades hangs over the dirt, with
   a soft shade under the tips.
3. **More saturation.** Golden orange dirt, yellow green grass (the ring 1 path, grass,
   leaf and soil ramps were pushed this way).
4. **Leaves, not balls.** Canopies and bushes are small pointed leaf shapes, each lit at
   the top left, over a dark body, with a ragged outline and branches in the shaded
   underside. Big soft shadow pools under trees.
5. **Water** has diagonal ripples, a submerged stone shelf with a dotted foam line, and a
   raised earth bank of rounded lumps.
6. **Tilled soil** is one dark blob with a fuzzy edge and specks, watered tiles darker; no
   tile seams or rim stones (version 4 guessed those).

Version 6 (`target-v6-4x.png`, `target-v6-closeups.png`, owner asked for one more round)
fixes three gaps left in version 5: a livelier villager (red dress, white apron, gold belt,
wider hair shine, shaded hair side, blush), a pond edge that curves free of the tile grid,
and crops that fill their tile and stand taller (20 by 26).

Version 7 (`target-v7-4x.png`, `target-v7-closeups.png`, 2026-11-29, not locked) takes the
gaps left in version 6, from a second look at the screenshots (observed look only):

1. **People.** The head is wider than the body, with hair volume (crown shine, bangs, side
   locks over the shoulders), eye whites, brows, a mouth and a hair clip; the arms stand
   apart from the torso, with hands. A second facing (side, facing right) shows the turn.
2. **Buildings more saturated and deeper.** Warmer plaster, roof and wood ramps; chunky
   shingles 10 by 6, each shaded top to bottom with a lit top left and rounded lower
   corners; a shaded side wall under the hip roof.
3. **Grass zones dither into each other** at their borders instead of meeting in blotches,
   and the grass mid tone is a little more yellow.
4. **Lighter canopy.** The leaf body sits one tone lighter, with fewer dark specks; dark is
   kept for the gaps between clumps.
5. **Bolder tall grass and props.** Tall grass is a leaning clump of 2 pixel blades, each with
   a lit and a dark side and bright tips; the barrel has inked staves and lit hoops.
6. **Hand placed ground detail** (the note 115 detail layer): clover, small stones in the
   grass, fallen leaves under the tree, seed heads, and worn earth where people step off
   the plaza.

Seen but not applied, for the owner: the screenshots' building outlines are a dark wine red
rather than near black, and much of the farm in them is bare golden dirt with grass in
patches; the target keeps the settled ink and a grassier farm.

After version 7 the owner said Stardew still looks friendlier, more put together and warmer,
and agreed four causes fit: outline colour (a dark shade of the thing's own colour, not near
black), drawn texture (tufts in clean pixel groups, not scattered pixels), rounded volume,
and warm light (the most important). A test strip (`make_strip.py`, `target-strip.png`)
showed them three ways. The owner's verdict: some of the basics are the issue. Next: write
down the construction rules the screenshots show (description only, ADR 0002), rebuild a
small original tile set from them, then version 8.

## Checks

`npm run check` as always. Look with `node scripts/playtest/artsheet.mjs` (sheets and
close ups) and `node scripts/playtest/artwide.mjs` (whole screens at the game's own zoom).

## Built status

Filled in by the handoff of each session that works on the pass.

## Fish pictures (decided 2026-11-13)

The game has no fish art; fish only appear as names. The owner decided to draw simple fish art
once, in code, and use it in the game (bag, catch popup, journal) and in the wiki. Rules:

- One 16 by 16 item picture per fish, painted in `src/scenes/art-fish.ts` like the other items,
  with a one pixel outline and the shared ramps above.
- A small set of body shapes (slim, round, flat, eel, shellfish, crab, ray) recoloured per fish
  from a palette row in the data, so 51 fish need a handful of painters, not 51.
- The wiki picks the pictures up through `npm run wiki:images` like other items.
- Left: the shape and colour table per fish, then the painter. Build status: not built.
