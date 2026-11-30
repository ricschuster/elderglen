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
  yellow). Warm and friendly, never grey mud; land muted and life saturated (note 117, P1). No pure black: the darkest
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
sheets. The code painters retire sheet by sheet. Not yet designed: the loader and how
seasons and tints are kept.

Workflow (decided 2026-11-29, ADR 0018, working page `art-source/README.md`): indexed PNGs
are the source, one append-only palette, Claude draws through the `px` text view with
stamps and a mass map (form first), Aseprite built from source for the owner and for a
headless sheet export. Three passes: structure (Claude), shape (a separate Claude
sub-agent), leaf-level hand pass (the owner or an artist, optional). Test objects: the
tree (eight rounds) and the house front (one round, close) in `art-source/objects/`.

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
`target-v2-3x.png` to `target-v7-4x.png`, `palette-draft.png`; retired after version 8,
which `make_target_v8.py` builds from the indexed PNGs). Decided so far (owner):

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

### Style basics study (2026-11-29)

Owner, 2026-11-29: for this study, tracing and sampling pixels from the screenshots is
allowed, to understand how the art is built. Nothing sampled goes into game files or the
committed palette: our ramps are built from the rules below. The screenshots and any side
by side picture with them stay in the git ignored `docs/reference/stardew/screenshots/`.

Method: the screenshots are an exact 4x zoom, so each was brought back to its 1x pixels
and measured (tones per material in hue, saturation and value; how much neighbouring
pixels differ; how big same colour groups are), then compared with version 7. The
construction rules, with the numbers behind them:

1. **One hue track for light and shade.** Every material bends toward yellow in its light
   and away from yellow in its shade. Orange wood runs hue 38 (light) to 16 and then a
   wine red at 348 (shade); red roof 22 to 348; grass and leaves 88 (light) to 158, a teal
   (shade); bark 42 to 20; water 204 to 228. The swing is 30 to 70 degrees over a ramp.
   Shadows are not a shared blue: warm things go red in shade, greens go teal.
2. **Saturation stays high down to the darkest tone.** Middle and shade tones sit at
   saturation 80 to 95, the darkest leaf tone too (value 11, saturation 90). Only the top
   highlight drops (45 to 60). Weathered wood and stone are the exception (25 to 60). In
   the screenshots 64 to 89 percent of pixels have saturation over 70; version 7 has 47.
   This is most of the warmth the owner sees.
3. **The outline is the darkest step of the material's own track.** House: wine red
   (hue 348, value 35, saturation 90). Fence: dark red brown (value 24). Canopy: its
   darkest leaf green (value 11), as the canopy edge itself, not an added line. Version 7's
   ink is near black (value 7 to 18) and reads harsher.
4. **Ground: dirt nearly flat, grass busy but low.** Dirt is one tone with a fine grain of
   two or three near tones (value differs by 2 to 4) and a few separate pebbles; neighbouring
   pixels differ by 0.016 in value, version 7's path by 0.146, nine times busier. Grass is
   fine noise (72 percent single pixels, neighbours differ by 0.11, so not clean tufts) in
   four main tones whose bulk is the low middle (value 52 to 64); the lightest grass
   (value 78) is a tenth of the pixels. Version 7's grass sits one tone higher (63 and 77)
   with an extra lime tone at 90.
5. **Grass meets dirt with a fringe and a lip.** Blade tips hang 1 to 3 px over the dirt,
   and the dirt along the grass is one tone darker for 1 to 2 px.
6. **Cast shadows step the ground down its own ramp.** Under a tree the dirt goes red brown
   and the grass goes teal: two tones down in the middle, one at a dithered rim.
7. **Canopies are dense small leaves.** A leaf is about 4 by 3 px: a lit tip, a middle
   row, a one pixel dark gap below. Tips are brightest at the top left of the canopy and
   darken downward. Seven tones from value 11 to 100, saturation 85 to 93 throughout.
8. **Round things are lit in a band.** Trunks and posts have a dark rim on both sides and a
   highlight band just off centre, not a lit left side.
9. **Buildings use more tones.** Seven to nine per material (wood, roof), saturated orange
   wood and red roof, wine trim boards 2 to 3 px wide at corners and around windows.
10. **The frame is warm.** Warm hues are 37 to 76 percent of the pixels even in the grassy
    scenes (version 7: 31); the farm ground is a saturated gold.

The owner's four named causes, checked against the numbers: outline colour (rule 3) and
warm light (rules 1, 2 and 10) hold; rounded volume holds (rule 8); "drawn tufts" does not,
the grass is noise, and the calm comes from the dirt being flat (rule 4).

Test panels (`make_basics.py`, `basics-4x.png`), all original, built from the rules: five
panels (path, fence, tree, house, crops), each the size and subject of a reference panel cut
from the screenshots (owner, 2026-11-29: stitched parts as a 1:1 reference). The script
writes the reference beside ours to `screenshots/basics-compare.png` when the git ignored
`screenshots/ref/` holds the panels. Working panel against panel added these rules:

<!-- markdownlint-disable MD029 -->

11. **Canopy leaves tile the whole crown.** About 5 by 4 px pointed leaves, in four shapes, on
    a staggered lattice with a pixel of jitter, painted top to bottom so each covers the dark
    lower edge of the leaf above. No flat body shows. Lit leaves sit all over the crown; the
    light only nudges the top tone (top left lightest). The value spread to aim for: about
    55 percent of canopy pixels under value 42, 11 percent over 78. Rows without jitter read
    as stripes; scattered leaves without a lattice merge into blotches. The silhouette is a
    union of lobes with its darkest tone as the rim, and the trunk forks into the lower crown,
    mostly hidden.
12. **Roof shingles are rounded tongues in courses along the slope**, the body hatched in two
    dark reds, the down slope tip lit 2 px deep, wine joints; the edge board is thick (about
    6 px) with a 2 px lit band, and throws a shade on the wall beside it.
13. **Tilled soil is the dirt's own hue, darker** (about value 60, saturation 84, not a dull
    brown), with a fine grain and a scatter of dark dots on a loose 4 px grid, and a soft
    two step edge into the dirt.
14. **Crops are fans of pointed blades** with an outline in their darkest tone, a 1 px stem,
    lit tips, one plant per tile. Each crop has its own ramp (the reference kale is teal),
    following rule 1.

<!-- markdownlint-enable MD029 -->

Left for the target: the fence, path and wall already match closely; the tree is near (its
leaves are a touch less distinct); windows want chunkier frames.

### Version 8 plan (owner answers 2026-11-29)

Version 8 is built from the real pictures, not drawn in code: a new script places indexed
PNGs on the shared palette (`palette/elderglen.gpl`) in the same 20 by 12 farm corner as
version 7, so the two compare directly. `make_target.py` and its draft palette are then
retired (kept for history). Owner answers:

- **Ground: grassy with dirt areas**, as version 7. Field earth shows at the plaza, the path
  and around the beds; the ground is the note 116 pieces through the `dualgrid` painter, with
  tone zones, the shade lip under the grass fringe and cast shadows one step down each
  ground's own ramp (rule 6).
- **Villager: append core ramps and redraw.** Skin, hair and cloth ramps (the shared core)
  are appended to the palette by rules 1 to 3, and the 16 by 32 villager, front and side, is
  redrawn on them.
- **Water: a water round inside version 8.** A water ramp is appended, and the pond gets
  pieces with the version 5 look (diagonal ripples, a submerged stone shelf with a foam
  line, a raised bank of rounded lumps), so every main surface is shown.
- **Lock: decided 2026-11-30 (owner): the workflow only.** Versions 1 to 8 proved the
  workflow (ADR 0018), which is locked. Rules 1 to 14 stay in use but are not locked; the
  version 8 pictures are a workflow proof. The owner set the art direction the same day, an
  old world pastoral with a palette per region (note 117, ADR 0019): its rules P1 to P8
  replace the colour rules here where they differ (rule 2's high saturation to the darkest
  tone, rule 10's warm frame, the version 3 "more saturation" item). Style target version 9
  is in note 117.

Parts and where they come from:

| Part | Source for version 8 |
| --- | --- |
| Grass, field earth, path, tilled soil | Note 116 pieces (step 4) |
| Tree, house front | `objects/tree.png` (round 9), `objects/house.png` |
| Fence, crops | The basics panels moved to PNGs (`post`, `crop` ramps) |
| Rock, bush, bin, barrel, stump, tall grass, small props | Redrawn on the palette: structure pass, then shape pass |
| Villager | Redrawn on the new core ramps |
| Pond, dock, reeds | The water round |

Order: water ramp and pieces; core ramps and villager; fence and crops moved over; the other
props; then the scene script, `target-v8-4x.png` and close ups, and the owner looks. Each
picture follows ADR 0018's passes; the optional hand pass stays the owner's.

Built so far for version 8:

- **Water** (2026-11-29): the `water` ramp (entries 112 to 119) and the spring pond pieces
  (note 116).
- **Core ramps** (2026-11-29): `skin` (`s`, entries 120 to 125), `hair` (`h`, 126 to 131,
  chestnut), `cloth` (`c`, 132 to 137, a rose red apart from the house reds) and `linen`
  (`n`, 138 to 142, undyed cloth and eye whites, its shade a dusty rose). Lower case
  letters mark the shared core; land ramps stay upper case. Each follows rules 1 to 3:
  hue toward yellow in the light and wine red in the shade, saturation high to step 0,
  step 0 the outline. Skin runs a little less saturated in the mids (a face at saturation
  80 reads orange). The person is one material group in `palette/materials.txt`.
- **Villager** (2026-11-29): `art-source/objects/villager.png` (front) and
  `villager-side.png` (facing right), 16 by 32, only on the core ramps (the belt is hair
  4 and 5, the blush and hair clip cloth 4 and 5, the shoes hair 0 to 2). Version 7's
  proportions kept (head wider than the body, arms apart, apron, belt); new are the
  outline in each part's own step 0 instead of near black ink, fuller hair at the cheeks
  with locks tapering over the shoulders, puffed sleeves and a lit cheek. Structure pass
  seeded once by `objects/legacy/villager-seed.py`, then a shape pass and a light hand
  pass by Claude. Weak spots: the side view's back of the head is a heavy hair mass, its
  arm is a short strip, and the face's shaded right side (skin 3) reads a little dull; the
  clip is hidden in the side view (it sits on her left).
- **Fence and crops** (2026-11-29): moved from the basics panels onto the palette's `post`
  (`P`) and `crop` (`C`) ramps, no ramp appended. `art-source/objects/fence-post.png` and
  `fence-post-v2.png` (the chip and knot on the other side, to break the repeat) and
  `fence-rail.png`, all 16 by 24 and tile aligned: the post (8 px wide, rule 8's band, a
  cut top lit on its left) stands on x 4 to 11 of its tile, its foot on the bottom row; a
  rail piece joins two posts side by side at the left tile's x + 8, drawn under the posts.
  A run's end is a post with no rail on that side, so no end piece is needed.
  `crop-0.png` to `crop-3.png`, 16 by 24, bottom row on the tile's bottom row, root at
  x 7, y 20: sown soil (three mounds on the `soil` ramp), a sprout with two round seed
  leaves, a young five blade fan and the grown fan on a stem (rule 14). The tilled bed under
  them is the note 116 tilled pieces; cast shadows are the scene's (rule 6). Structure pass
  seeded once by `objects/legacy/fence-seed.py` and `crop-seed.py`, then a shape pass and
  a light hand pass by Claude. Weak spots: the `post` ramp is dark and dull beside the
  version 7 fence (rule 2's weathered wood exception, as in the basics panel); the seed
  mounds barely show on tilled soil; there is one crop (the teal kale of rule 14), so
  version 7's root and staked crops have no picture yet (each needs its own ramp); no
  pieces for a fence running up and down the map.
- **Other props** (2026-11-29): redrawn from version 7's props on existing ramps, no ramp
  appended. Every prop has an outline in its own ramp's step 0; round things are lit in a
  band (rule 8). Part seams (moss on stone, iron hoops on wood, flowers in leaves, cap on
  stem) are material groups in `palette/materials.txt`; `px lint` now lets a ramp sit in
  more than one group. Structure pass seeded once by `objects/legacy/props-seed.py` (the
  bush by its mass map `bush-mass.png` and `stamps/bush.list`), then a shape pass and a
  light hand pass by Claude. All in `art-source/objects/`. Standing props stand on their
  tile's bottom centre at the anchor below (x the half width, y the lowest opaque row)
  and sort by that row; flat props lie on the ground.

  | Prop | Size | Anchor | Ramps | Version 7 spot (tile) |
  | --- | --- | --- | --- | --- |
  | `rock` | 18 by 14 | bottom centre (9, 13) | stone, leaf moss | (15, 5) and (7, 10) |
  | `bush` | 20 by 18 | bottom centre (10, 16) | leaf, cloth berries | (19, 5) |
  | `bin` | 16 by 18 | bottom centre (8, 17), body x 1 to 14 | siding, stone, dirt | (7, 3) |
  | `barrel` | 14 by 20 | bottom centre (7, 19) | siding, stone | (2, 4) |
  | `stump` | 18 by 14 | bottom centre (9, 13) | bark | (12, 1) |
  | `tall-grass` | 16 by 16 | tile aligned, bottom row on the tile's | grass | ten tiles, as version 7 |
  | `pot-rose`, `pot-gold` | 10 by 14 | bottom centre (5, 13) | roof, leaf, cloth or dirt | pair at (3, 4) |
  | `mushrooms` | 12 by 9 | bottom centre (6, 8) | roof, linen | (18, 3) |
  | `twig` | 12 by 6 | flat, centre (6, 3) | bark | (14, 2), (8, 7), (17, 6) |
  | `dock` | 32 by 20 | flat, top left on the left dock cell | siding | cells (14, 9) and (15, 9), 4 px left (top left x 220, y 144) |

  The dock's deck is rows 0 to 15 (its front edge rows 14 and 15); the two posts, rows 16
  to 19, hang into the water row below, drawn over the water pieces and under standing
  things. Weak spots: the rock is a warm grey (the `stone` ramp's low saturation, rule 2's
  exception) where version 7's was blue grey, and its moss is a plain cap; the bush's
  leaves are the tree's stamps at a smaller scale, so it reads a little busy and its right
  side was patched by hand; the stump's ring pattern is lopsided; the bin's iron band is
  flat grey; the dock is plain planks; the twig and mushrooms are tiny and read only up
  close. Not drawn: version 7's lantern, ivy and chimney (house parts, left to the house)
  and the reeds (the water round's reed stamp).
- **Version 8 built** (2026-11-29): `art-source/style-target/make_target_v8.py` places the
  pictures above in version 7's farm corner and writes `target-v8-1x.png` (indexed, on the
  palette), `target-v8-4x.png`, `target-v8-closeups.png` (6x, as version 7's) and
  `target-v7-v8-4x.png` (the two scenes side by side). The ground is a 20 by 12 map of
  ground letters (`~` the pond) through the `dualgrid` painter with the rules table (tone
  zones, the lip, `diagonal.strip`); the plaza and a ring round the beds are field earth, the
  45 degree run to the dock is path, the beds are tilled with a watered patch. Objects stand
  at version 7's spots (the anchors above), sorted by their feet; flat things (twigs, the
  dock) go first. Cast shadows send the ground one step down its own ramp by the lip table
  (water one step too), two steps in the middle and one at a dithered rim (rule 6). One spot
  moved: the twig at (14, 2) went to (15, 2), off the fence post tops. Seen in the scene:
  the frame is far warmer and more saturated than version 7 (93 percent of pixels over
  saturation 70, against 47); the house is a facade crop (cut at its right edge, no full
  roof, no deck or steps), the pond outline steps with the tile grid, the sown crop row
  barely shows, the fence is dark and dull, and the grass shade zones read as dark blotches
  in open grass. `make_target.py` and its draft palette (`palette-draft.png`) are retired,
  kept for history; version 7's pictures stay for comparison.
- **Owner verdict on version 8** (2026-11-29): everything is an improvement on version 7
  except the pond: "The pond outline (a bit ragged) and sort of reflection look from v7 is
  better than what v8 has." The owner chose a fix round before deciding the lock.
- **Pond fix** (2026-11-29): water is now a field ground (note 116, "Pond fix"): a free
  outline off the tile grid from a blurred cell map plus world noise, a lumpy earth bank
  with a dark grass contact line, an ink rim, a visible shelf of lit pebbles with dotted
  foam, version 7's dotted diagonal glint lines on the `water` ramp, lily pads scattered by
  hash (two new stamps, `stamps/water-lily-2.png` and `-3.png`, mirrored as well) and
  reeds again (`objects/reeds.png`, three clumps on the bank). No palette entry appended.
  Review crop: `art-source/build/review/pond-fix-4x.png` (version 7, version 8 before, the
  fix; git ignored). Against version 7 the outline is rounder and wavier (version 7 had
  straight runs with sharp dents) and the shelf is busier and bluer.
- **House fix** (2026-11-29, structure pass only): `objects/house.png` is now a whole
  cottage, 118 by 74, top left at scene (0, 0): hip roof with rake boards, ridge cap and
  eave board (shingle), stone chimney, siding wall with corner trims, a shuttered window, a
  window box, the door over col 4 with a lantern, a plank deck (front on row 4's top) and two
  steps onto the plaza, ivy on the left corner. No palette entry appended; one material
  group added (stone and leaf with the house parts). Seeded by
  `objects/legacy/house-seed.py`; the old facade crop is `objects/legacy/house-front.png`.
  The bin moved 6 px right and the pots 2 to 3 px left, clear of the eave and steps.

  **House shape pass (2026-11-30).** Built into `objects/legacy/house-seed.py` (rerun it
  until the hand pass starts; the PNG is the source after that), same size and anchor.
  Shingles are courses of rounded 8 by 5 tongues staggered 4 px, a shade row under each
  course, the tip lit 2 px deep, a tile a step darker or lighter now and then by hash. Hip
  faces left and right of a hip cap line: the left hip two steps lighter, the right one a
  step darker, the edge boards lit left and shaded right; ridge cap joints, its right end
  in shade. Warm fieldstone chimney: blocks of varied width, stone bodies with a pale sand
  (`D4`) lit corner, some sand faced, dark rust mortar (`D0`, stone 1 on the shade side),
  the right three columns shaded, a cap slab with a lit top and a dark flue, a shade row at
  its foot. Deck boards with lit top edges, staggered end joints with nail heads, grain
  streaks and a lantern light pool. Steps with a lit tread, a bright nosing, a shaded
  riser, lit left and shaded right ends. Ivy in clusters of 3 by 3 pointed leaves, lit
  tips, siding showing between. The lantern is bigger (7 by 11), left of the door on a
  bracket, with a two step glow on the siding. A last pass sets any silhouette pixel off
  step 0 or 1 to step 0 (the 6 stray ivy pixels). No palette entry or material group
  added. Review: `art-source/build/review/house-fix-4x.png` (version 7, the structure
  pass, the shape pass; git ignored). Still weak, for the hand pass: the roof is darker
  and redder than version 7's terracotta and the tongue tips read a little as spots; the
  hip faces carry the front's horizontal courses instead of their own; the chimney's
  regular 2 px courses read closer to brick than fieldstone; the ivy is still crowded at
  the corner; the lantern bracket is plain; windows and door are untouched.

  **House hand pass (2026-11-30).** Same size and anchor. Systematic fixes went into
  `objects/legacy/house-seed.py` (sections marked "Hand pass"), it was rerun once, then the
  PNG was patched with `px txt` / `px png`. **From now on `objects/house.png` is the
  source**: the seed is frozen (its header says so and it refuses to write over
  `objects/house.png`; give it another path to experiment). Roof: the tongue lifted about
  a step toward version 7's terracotta (body on shingle 4 and 5, a lit shingle 6 band, a
  shingle 2 shade row instead of 1), the tip a 2 px lit band instead of a single bright
  pixel, so tiles read as rounded tongues, not dots. Hips: their own courses, 4 px bands
  running parallel to the 45 degree rake, lit on the down slope side, joints every 5 px
  staggered per band; the left hip lit, the right a step or two darker. Chimney: a hand
  drawn stone map (one letter a stone) of varied, rounded fieldstones, lit tops, shaded
  feet and right sides, grey mortar (stone 1) in uneven gaps, a sand glint on some stones;
  no courses. Ivy: one full cluster where the vine turns under the eave, small clusters and
  single leaves below and along, a drooping tip; the siding shows between. Lantern: a wall
  plate on the door frame, an arm with a lit top, a curl at its tip and a diagonal brace.
  Windows: a sky gradient in the glass (the head's shade row, lighter above, darker low),
  two diagonal glints per pane (mirrored on the right pane), a lit sill on the left window
  with a two step shade on the siding under it. Door: redrawn with stiles and rails, a
  glazed upper light, two sunk lower panels (shaded top and left, lit bottom and right),
  the lintel's and jamb's shade across its top and left, a brass knob on the siding ramp
  (the material group). Cleanup: one trim pixel inside the ivy fixed by hand; `px lint`
  shows 0 outline violations. No palette entry or material group added. Review:
  `art-source/build/review/house-fix-4x.png` (version 7, structure, shape, hand pass; git
  ignored). Still weak: tongues still read a little blocky (full height joints, rounding
  only at the bottom corners); the right hip's diagonal texture is busy at 4x; the chimney
  is dimmer and greyer than the cottage's warmth and could use a warmer cap; ivy leaves sit
  dark against the eave shade; deck and steps were not touched in this pass. These are
  follow-ups for a later hand pass (owner or artist, Aseprite).

  **Grass shade fix (2026-11-30).** The shade zones read as dark blotches in open grass:
  a quarter of the grass one full turf step down, in patches several tiles across. Rules
  `zones.types.shade`: `below` 0.25 to 0.14 (rarer and smaller patches) and a new `mix`
  0.5 (px `zone_masks`: only that share of the zone's pixels, by the same Bayer dither, so
  a checkerboard of the two turf steps, a half step). Shade now covers about 7 percent of
  the grass pixels instead of 25; sunlit (above 0.9, one step up) and the dither band are
  unchanged. No palette entry added; house, pond, fence and crops untouched. The game
  painter does not read the rules table yet, so the game is not affected. Review:
  `art-source/build/review/grass-fix-4x.png` (version 7, version 8 before, after; same
  crop; git ignored). Still weak: at 4x the checkerboard reads as a mechanical screen tone
  (fine at 1x); the grass base is still darker and cooler than version 7's, whose
  variation came from warm lit patches more than shade; the sunlit zones barely show.

  **Fence fix (2026-11-30).** The fence read dark and dull beside version 7's (the `post`
  ramp: value 24 to 66, saturation 42 to 68). A new ramp `timber`, letter `M`, entries 143
  to 147, appended at the end of `palette/make_palette.py` (append only; `post` is kept but
  no longer used): M0 `#4c1f14` (hue 12, saturation 74, value 30), M1 `#7a4327` (20, 68,
  48), M2 `#ad743b` (30, 66, 68), M3 `#d1a154` (37, 60, 82), M4 `#f0d081` (43, 46, 94).
  Sunlit weathered wood: honey tan in the light, warm brown in the shade, the outline a warm
  deep brown, not near black (rule 3); hue swings 31 degrees toward yellow in the light
  (rule 1); saturation 46 to 74 (rule 2's weathered wood exception), below `siding` and
  `bark` (84 to 90 in the mids), so fence, cottage and stump stay three materials. No
  material group (posts and rails are one ramp). The ramp is step for step with `post`, so
  `fence-post.png`, `fence-post-v2.png` and `fence-rail.png` keep their shape and hand pass
  and were remapped P to M (the seed was not rerun: the PNGs carry hand edits); their `-4x`
  previews redrawn on turf 4. The game does not read the palette, so it is not affected.
  Review: `art-source/build/review/fence-fix-4x.png` (version 7, version 8 before, after;
  same crop; ramp swatches of `post`, `timber`, `siding` and `bark`; git ignored). Still
  weak: about a third of each post's pixels are M0 and another quarter M1 (the outline
  plus dark rims both sides of rule 8's band), so it reads heavier than version 7's lighter, flatter posts; the rail's grain
  marks and nail dots are regular; the lit band could carry a little more highlight at the
  cut top; no pieces for a fence running up and down the map.

  **Crops fix (2026-11-30).** The sown row (stage 0) barely showed on tilled soil and there
  was only one crop kind. A second kind, a root crop (a beet), chosen over a staked crop
  because it stays low inside its tile: a stake and fruit stand taller than the kale and
  would crowd the row above in the four row beds, while the beet's coloured shoulder adds a
  ground level accent, as version 7's root crop did. `art-source/objects/root-0.png` to
  `root-3.png`, 16 by 24, anchors as `crop-0` to `crop-3` (root at x 7, y 20): two sown
  mounds with a leaf green tip, a sprout with two round leaves on a violet stem, three
  young oval leaves with violet midribs, and the grown tuft of five leaves over the violet
  shoulder of the root. Leaves on `leaf` (greener and yellower than the kale's teal
  `crop`), so the two kinds read apart at a glance. Seeded once by
  `objects/legacy/root-seed.py`, then a hand edit of the shoulder (rounder dome). New
  ramp `root`, letter `Z`, entries 148 to 153, appended at the end of
  `palette/make_palette.py`: Z0 `#2a0c3d` (hue 276, saturation 80, value 24), Z1
  `#4b145c` (286, 78, 36), Z2 `#7c2480` (298, 72, 50), Z3 `#a33e92` (310, 62, 64), Z4
  `#cc66a7` (322, 50, 80), Z5 `#eb9bbd` (334, 34, 92). Violet in the mids, bending toward
  red in the light (rule 1), saturation high to the darkest step (rule 2); it stays apart
  from the house reds (`siding`, `shingle`, `paint`, hue 344 to 48), the pot flowers and
  `cloth` (332 to 18, lit coral) and `linen`'s low saturation lilac. Material groups
  `leaf,root`, `soil,crop` and `soil,leaf` added. Stage 0: `crop-0.png` redrawn (the
  seed was not rerun; stages 1 to 3 untouched): two mounds, each with a lit top, an S0
  foot that reads as its shadow on the S2 bed, and a 2 px tip in the crop's own colour
  (teal for the kale, leaf green for the beet), so the sown row reads at 1x on dry and on
  watered soil. Placement: two beds side by side in the same tilled block, the kale on
  cols 1 to 3 and the beet on cols 4 to 6, stage by row as before (rows 7 to 10), the
  same two gaps; the beet's last two rows stand on the watered patch. No other object
  moved. The game does not read the palette, so it is not affected. Review:
  `art-source/build/review/crops-fix-4x.png` (version 7 beds, version 8 before, after at
  4x and 1x; both kinds' stage strips at 8x on dry and wet soil; ramp swatch of `root`
  beside `cloth`, `linen`, `siding`, `shingle`, `paint`, `leaf` and `crop`; git
  ignored). Still weak: the beet's lit leaf tops (L5) read lime and loud beside the
  kale, close to the tree cap problem; its grown leaves merge into one round mass with
  few dark gaps between them; on watered soil the mounds are lighter than the bed, so
  they read as dry heaps; at 1x the stage 0 tips are single specks; no staked crop yet.

  **Shallows fix (2026-11-30).** Owner: version 7's water close to shore looked like
  seeing the bottom; version 8's was unclear (the rest of version 8's water stays). Version
  7 built its shelf as mid grey stones (a dark grey and a pale grey for some) mixed about
  half and half with the water tone, clumped rather than outlined, thinning out with
  distance from the bank, edged on the water side by a broken pale cyan line. Version 8's
  shelf was lit blue pebbles with dark crevices and a dotted foam row, all on the saturated
  water ramp, so it read as blue cobbles. Now the shelf and foam are gone and a shallows
  band (note 116, "Shallows") does what version 7 did: muted stones on a new ramp `shoal`,
  letter `O`, entries 154 to 158 (grey cyan, saturation 18 to 46, hue 222 to 194), whole
  Voronoi stones shown or hidden by hash with a cover that falls with depth, water between
  them, a broken X6 drop off line, glints over the top. Bank, ink, open water, glints, lily
  pads and reeds unchanged. Review: `art-source/build/review/shallows-fix-4x.png` (version
  7, version 8 before, after, same crop at 4x; version 7 and after shore at 8x; git
  ignored). It reads as seeing the bottom again. Still weak: version 8's open water is
  deeper and more saturated than version 7's, so the grey stones contrast harder and look
  a little laid on; the stones keep one tone set across the band instead of sinking into
  the blue with depth (they only thin out); the 3 px cells look slightly square at 8x; the
  drop off line is an even dash. The game painter's water field rule (not built yet) takes
  the shallows block instead of the shelf and foam when it is built.

  **House leftovers (2026-11-30).** The four leftovers of the house hand pass, edited on
  `objects/house.png` in place (the seed stays frozen) by a one-off patch kept as a record,
  `objects/legacy/house-leftovers-patch.py` (it refuses to run over the patched PNG). Same
  size, anchor and palette; no palette entry or material group added. Roof: the front
  tongues have short joints, a dark notch only at the bottom that fades up over three rows
  and is gone in the shade row, softer rounded bottoms (corners two steps down, the tip lit
  in the middle), and the shade row a step darker under the lip and notch of the course
  above; each tile keeps its hash variation and the ridge and chimney shades. Right hip:
  calmer bands (shingle 4 and 3 instead of 5 to 3), joints every 9 px instead of 5 and at
  shingle 2 only two pixels long, still a step under the front. Chimney: warm dark rust
  mortar (dirt 0) instead of grey stone 1, sand (dirt 4) lit tops on most stones, stone
  bodies and feet a step lighter off the shaded right columns, a cap with a sand top and a
  sand to stone 4 front face. Ivy: leaves and vine under the eave (rows 31 to 37) lifted a
  step, lit tips unchanged. `px lint` shows 0 outline violations. Review:
  `art-source/build/review/house-weak-fix-4x.png` (version 7, before, after at 4x; roof,
  right hip, chimney and ivy before and after at 8x; git ignored). Still weak: the tongues
  read rounder but still as an even grid of bright scales, busier and redder than version
  7's flatter terracotta; the warm mortar covers about 40 percent of the chimney, so at 4x
  it reads a little brown and busy (stones would need redrawing larger to fix that); the
  lifted ivy under the eave is now lighter than the leaves below it.

  **Fence leftovers (2026-11-30).** The leftovers of the fence fix, edited on
  `objects/fence-post.png`, `fence-post-v2.png` and `fence-rail.png` in place (the seed
  stays frozen) by a one-off patch kept as a record, `objects/legacy/fence-leftovers-patch.py`
  (it refuses to run over the patched PNGs). Same sizes, anchors and `timber` ramp; no
  palette entry or material group added. Posts: the lit side rim is gone (that column two
  steps up, the next three one step up), so the outline stays on the silhouette and the
  shade side keeps one M1 rim and an M2 column; the band just off centre is now M4, the
  knot and chip lifted with their columns. M1 falls from 27 to 15 percent of a post's
  pixels, M3 and M4 rise from 11 to 42 percent; M0 stays at 31 percent, because every M0
  left is silhouette (an 8 px post with a one pixel outline) or a knot, and the outline
  rule keeps it at step 0. This bends rule 8 toward version 7: a dark rim on the shade
  side only. Cut top: the top face is M4 across, the row under it a step darker than the
  body, so the cut edge reads. Rail: in the 8 px that show between two posts the two even
  vertical grain marks and the two lit nail dots are replaced by a small knot on the upper
  rail, horizontal streaks of different length and place on each rail, and a single dark
  nail on the lower rail. `px lint` shows 0 outline violations. `-4x` previews redrawn on
  turf 4; the target rerun. Review: `art-source/build/review/fence-weak-fix-4x.png`
  (version 7, before, after, same crop at 4x; the three pieces before and after at 8x; git
  ignored). The posts now read light and flat like version 7's. Still weak: every bay
  shows the same rail, so the knot and nail repeat along the fence (a second rail piece
  would break it); the full length M4 band is a little mechanical at 4x; the timber is
  tan where version 7's fence is orange, and the posts stand taller and pointier; no
  pieces for a fence running up and down the map.

  **Crops leftovers (2026-11-30).** The four leftovers of the crops fix, edited on
  `objects/crop-0.png` and `root-0.png` to `root-3.png` in place (the seeds stay frozen) by
  a one-off patch kept as a record, `objects/legacy/crops-leftovers-patch.py` (it refuses
  to run once no beet leaf is on L5). Same sizes and anchors (root at x 7, y 20, feet on
  row 21); no palette entry added. Beet leaves: capped at L4, so the lit edge is L4 over an
  L3 body with L2 shade and no lime step stands beside the kale's teal (the emerald step
  was considered and left out: as bright and saturated as L5, only a little less
  yellow). Grown beet (`root-3`): the tuft redrawn as five separate leaves, a tall centre
  leaf with its violet midrib, two fanned mid leaves and two low side leaves, with
  transparent notches between the tips and one pixel L0 gaps where a front leaf covers a
  back one; the side leaves carry an L2 crease and short Z2 stems at the base, so the
  violet stays on the centre and the root. The root and its hand edited shoulder are
  unchanged. Sown row (stage 0, both kinds): the two mounds became one low ridge across
  the tile (lit S4 top, S3 body, S0 foot) with two three pixel sprouts, two leaf tips over
  a stem, at x 4 and 12, so beds side by side carry the ridge on as a line and the
  sprouts every 8 px; kale on C4 to C2, beet on L4 to L2. Watered soil: new pictures
  `crop-0-wet.png` and `root-0-wet.png`, the stage 0 pictures with the soil recoloured to
  `wet` step for step, which `make_target_v8.py` uses for stage 0 on a watered cell (map
  letter `w`). Chosen over relative tones: the dry bed is S2 and the wet bed V2 (value 60
  against 44), so a fixed ridge top light enough to read on the dry bed is a dry heap on
  the wet one, and a dark enough one vanishes on the dry bed; the watered bed is already
  the dry bed recoloured (note 115 decision 6), and the game can swap the picture with
  the tile's watered state as it swaps the ground. Material groups `wet,crop` and
  `wet,leaf` added. No stage 0 stands on the watered patch in the target, so the wet
  pictures show only in the review strips. `px lint` shows 0 violations against another
  material (the sprouts and ridge top, which have no outline at this size, and a few
  stem pixels touch transparency off step 0, on purpose). `-4x` previews redrawn on soil
  2 (the wet ones on wet 2); the target rerun. Review:
  `art-source/build/review/crops-weak-fix-4x.png` (version 7 beds, before, after at 4x
  and 1x; both kinds' stage strips before and after at 8x on dry and wet soil; git
  ignored). Still weak: the grown beet's tuft is now open but a little stiff, a tall
  centre leaf over symmetric pairs, and darker than the kale at 1x; the side leaves are
  thin, three pixels across; stage 1 and 2 beet leaves keep their L4 lit tops, still the
  most saturated green on the beds; the ridges of beds side by side leave a 2 px gap at
  each tile edge; no staked crop yet.

  **Grass leftovers (2026-11-30).** The leftovers of the grass shade fix: the version 8
  grass was darker and cooler than version 7's, the half step shade read as a screen tone
  at 4x, and the sunlit zones barely showed. Measured as the mean hue, saturation and
  value of the green pixels in the open grass right of the path (1x, x 160 to 320, y 0
  to 120, the tree left out): version 7 H 101, S 79, V 67; version 8 before H 126, S 81,
  V 51; after H 110, S 83, V 63. Three rule changes in `terrain/dualgrid-rules.json`, no
  palette entry added, no source PNG changed: (1) base lift, `recolour.grass` is now
  `{"turf": {"shift": 1}}` (px `recolour_lut` takes a shift as well as a ramp), so the
  grass pieces (swatch U2 to U5, base U3) are drawn one turf step up, base U4 (hue 108,
  value 64), blade lights U6 (hue 86); (2) sunlit `above` 0.9 to 0.75, a quarter of the
  grass one step up (U5, hue 96, value 77), so the warm lit patches carry the variation
  as in version 7; the shade (0.14, `mix` 0.5) now sits at the old base U3; (3) a new
  `zones.mix_pattern` (octaves 0.25 and 0.125 tiles, `jitter` 0.35): the pixels a `mix`
  keeps are picked by small value noise plus a per pixel hash jitter, cut at the share's
  quantile, so the shade is ragged clumps of 1 to 4 px instead of a 2 by 2 checker. The
  bank (its turf contact goes two steps down, now to U2), the path and field earth lips
  and the tall grass still read against the lighter grass. px selftest derives the sunlit
  share from the rules and checks the pattern clumps; `terrain/preview-4x.png` and the
  target rerun. The game painter does not read the rules table yet (nothing in `src/`
  reads it), so the game is not affected; when it does, it takes the grass lift and the
  mix pattern from the table. House, pond, fence, crops and props untouched. Review:
  `art-source/build/review/grass-warm-fix-4x.png` (version 7, before and after on the
  same crop at 4x with the numbers, the whole scene before and after at 2x; git
  ignored). Still weak: the hue is 9 degrees cooler than version 7's, since U4 is a bluer
  green than version 7's base and the turf ramp has no step between U4 and U5 (appending
  one would break the ramp's order; a warmer turf ramp is a palette decision); the tall
  grass and tree crown now read darker than the ground (as in version 7); the shade
  clumps are sparse at 7 percent and read as texture more than patches.

  **Dock moved (2026-11-30).** Since the pond fix the bank outline and a pixel of water sat between the path's end and the deck, so the dock moved 4 px left (top left x 220, y 144): the deck covers the outline and the path runs onto it, the posts stay in the water; map letters unchanged. Review: `art-source/build/review/dock-fix-4x.png`.

  **Grass ramp (2026-11-30).** The leftover of the grass leftovers: open grass stayed 8 to
  9 degrees cooler than version 7's, because turf's U4 is a bluer green and turf has no
  step between U4 and U5. The owner approved a warmer grass ramp, appended (no existing
  entry changed): `meadow`, letter `I` (the last free upper case letter), entries 159 to
  166, eight steps, each about a turf step one up and 6 to 10 degrees warmer. I0 `#084227`
  (H 152, S 88, V 26); I1 `#106323` (134, 84, 39), the bank contact; I2 `#208a19` (116,
  82, 54), the shade; I3 `#4fa81e` (99, 82, 66), the base; I4 `#7cc72c` (89, 78, 78), the
  sunlit patches; I5 `#aae04c` (82, 66, 88) and I6 `#d1f274` (76, 52, 95), the blade
  lights; I7 `#e9fa96` (70, 40, 98), headroom for sunlit on a light. Rule 1: hue bends
  from 152 to 70 toward yellow in the light; rule 2: saturation 78 or more up to I4.
  Rules in `terrain/dualgrid-rules.json`: `recolour.grass` is now `{"turf": "meadow"}`,
  step for step (the swatch's U2 to U6 land on I2 to I6, base I3; the leftovers fix's
  shift form stays in px); both zones shift `meadow` (shade I2, sunlit I4); the bank
  `contact` shifts `meadow` two steps down (turf kept beside it); `lip.step_down` gains
  `meadow` one step down, so cast shadows step the grass down too. No source PNG changed;
  `palette/materials.txt` gets a `turf,meadow` group. Measured as before (green pixels,
  1x, x 160 to 320, y 0 to 120, tree left out): version 7 H 101, S 78, V 67; version 8
  before H 109, S 83, V 64; after H 101, S 81, V 66. The bank contact line, the path and
  field earth lips, the shade clumps and the tall grass still read; the tree crown, darker
  and cooler, now stands off the ground more clearly. Object renders (`px render --bg
  grass`) use the old `grass` ramp and were not changed. House, pond, fence, crops and
  props untouched. The game painter does not read the palette or the rules table yet
  (nothing in `src/` reads them); when it does, it must load the palette with entries 159
  to 166, recolour grass pieces turf to meadow step for step and shift zones, bank contact
  and cast shadows on `meadow`. Review: `art-source/build/review/grass-ramp-4x.png`
  (version 7, before and after on two crops at 4x with the numbers, the whole scene before
  and after at 2x, turf and meadow swatches; git ignored). Still weak: the tall grass
  (old `grass` ramp, hue 88 to 158) now reads cooler and darker than the ground; the I4
  sunlit patches and I5 blade tips lean lime at 4x; 11 more PNGs warn "older palette"
  until `px repalette`.

  **Tall grass on meadow (2026-11-30).** The owner approved moving the tall grass onto the
  `meadow` ramp. `objects/tall-grass.png` was repaletted (indices unchanged) and recoloured
  step for step, G0 to G5 as I0 to I5 (`px recolour`), shape and hand edits kept: the
  outline I0, the dark root I1 and I2, the blade body I3 (the ground base, held apart by
  the outline), the lit blades I4 and the tips I5. So the tufts are darker than the open
  grass at the foot and lit at the tips, as version 7's, and share the ground's hue. The
  -4x preview is rendered on `meadow:3` now (was `turf:4`, the old ground base). No
  palette entry changed; the `turf,meadow` group covers lint. Still on the old `grass`
  ramp: `objects/reeds.png` (with bark, at the pond edge; moved to meadow later, see "Reeds on meadow"). Review:
  `art-source/build/review/tall-grass-meadow-4x.png` (version 7, before and after on the
  fence crop at 4x, the piece before and after at 8x; git ignored). Still weak: the blade
  body is the ground base tone, so tufts read by outline and tips rather than by mass.

  **Reeds on meadow (2026-11-30).** The owner approved moving the reeds onto `meadow` too.
  `objects/reeds.png` was repaletted (indices unchanged) and its grass pixels recoloured
  step for step, G0 to G5 as I0 to I5 (`px recolour`), the same mapping as the tall grass;
  the bark cattail heads, the shape and hand edits are untouched. The stems are mostly
  I1 (was G1), one pixel wide without an outline: I1 is a touch lighter and warmer than
  G1, so the stems still read dark against the I3 ground and the bank, and the lit base
  (I3, I4) does not go lime; a lighter stem mapping was not needed. No palette entry
  changed and no materials group was needed (lint clean). The piece has no -4x preview.
  Review: `art-source/build/review/reeds-meadow-4x.png` (version 7, before and after on
  the pond bank crop at 4x, the piece before and after at 8x on `meadow:3`; git ignored).
  Still weak: the change is small at 1x; the stems are thin dark lines where version 7's
  were near black, and the cattail heads (bark) are now the only warm accent at the bank.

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
