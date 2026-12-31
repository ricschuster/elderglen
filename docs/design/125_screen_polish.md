# 125 Screen polish: why the art reads less finished, and rules for the whole screen

Status: **settled** (2026-12-05): colour direction, zoom, key frame 1 approved, build order. The owner, 2026-12-05: "the art we have looks less polished
than what Stardew has". Stardew's own route (one artist placing everything by hand for
years) is not open to us, so this note asks how to reach a finished look with what we have:
generated art, px, sub-agent shape passes and the owner's eye.

Note 99 holds the construction rules for single pieces (a leaf, a shingle, a tilled tile)
and note 117 the palette direction. Both work at the level of one sprite. This note works at
the level of the whole screen, which is where the gap shows.

## Evidence (2026-12-05)

Same window as the Stardew study set (2050 by 1210, 3x), spring, morning. Ours from
`scripts/playtest/look-compare.mjs`; Stardew from the git ignored season set (`Spring_yard`).
Measured at 1x on the world area, HUD cut off. Review pictures (git ignored, Stardew pixels,
never committed): `art-source/build/review/polish-yard-compare.png`, `polish-yard-values.png`
(the same in grey), `polish-farm-default-zoom.png` (ours at the default zoom).

| Measure | Stardew yard | Stardew trees | Ours, farm |
| --- | --- | --- | --- |
| Value spread (standard deviation) | 0.25 | 0.22 | 0.13 |
| Pixels lighter than value 0.8 | 59% | 22% | 2% |
| Pixels darker than value 0.3 | 9% | 10% | 5% |
| Pixels over saturation 0.7 | 86% | 87% | 0% |

Our source sheets measure the same as the screen (grass, earth, buildings: 0% over
saturation 0.7), so this is the palette, not a filter.

## The gaps, largest first

1. **Values, not colours, carry the picture.** In grey (`polish-yard-values.png`) Stardew's
   ground is one light, calm plane and every object on it is clearly darker: trees, machines,
   the player. Ours collapses into one middle grey: grass and dirt are the same value, the
   player and the trees sink into the ground. Note 117 (P1 muted land, P5 lower key) lowered
   saturation and the top of the value range together. A muted palette can look finished;
   a muted palette with a narrow value range looks flat.
2. **Pixel size is not one size.** The world camera zoom is not always a whole number (at
   960 by 540 it is 1.985, `baseZoom` in `src/core/view.ts`, and the zoom setting steps by
   5 percent), so world pixels come out uneven. The HUD scales by its own percent, and its
   pixel size differs from the world's. Fonts come in several pixel sizes on one screen.
3. **Too many small things, too few big ones.** At the default zoom (2 on a desktop window)
   the farm shows about 64 by 37 tiles; Stardew's shot at 3x shows about 43 by 25. Our
   screen holds some sixty small, similar things (thin birches, pebbles, twigs, flowers);
   Stardew's holds about fifteen bold ones on a calm ground. Our house is small for the
   frame and the trees are airy and pale.
4. **Ground shapes are tile blocks.** Dirt areas are rectangles with stepped notches.
   Stardew's dirt and grass meet in loose organic shapes with a fringe (note 99 rule 5 is
   about the pixel edge, not the shape of the area).
5. **Detail is spread evenly.** Flowers and stones are scattered at one density over the
   whole map. Stardew bunches them by paths, walls and buildings and leaves rest areas.
6. **Shadows are uneven.** Trees and the house have them; the crate, the sign, stones and
   the player have little or none, so they float.
7. **The HUD looks like another game.** Pale vellum and thin lines beside the world; the map
   labels ("Cart", "Ancestors' Shrine") read as debug chips. Stardew's HUD shares the
   world's warmth and its outline weight.
8. **Motion** (not measurable in a still): swaying grass and leaves, footstep dust, tool
   swings, water shimmer. Much of the finished feel is movement.

## How we can get there with what we have (proposed)

The art is made piece by piece by agents and checked piece by piece. Every piece can pass
and the screen still fail, because nobody owns the screen. Proposal:

- **A. Screen rules (S1 to S6, below)** next to note 99's piece rules, so an agent knows what
  a piece must do on the screen, not only in its own frame.
- **B. A key frame per place before its build.** For each place (farm yard first, then the
  village), one mock screenshot at the target zoom, approved by the owner, then the build
  matches it. One picture to aim at replaces many small reviews.
- **C. A screen check script.** `look-compare.mjs` plus a measure step: value spread, light
  and dark shares, a grey version, figure against ground contrast for the player. Each art
  package that touches a place ends with this check against the key frame, not only the
  8x piece sheet.
- **D. Compose the most seen screens by hand.** Generation places the bulk; the farm yard and
  the village square get a composition pass (where the big shapes go, where detail bunches,
  where the eye rests), done by a sub-agent through the map data and reviewed as a screen.
- **E. A motion pass** after the stills settle (its own package): grass and leaf sway,
  dust, water.

## Proposed screen rules

- **S1. Ground light, objects dark.** The walkable ground is the lightest large area on the
  screen; standing things are at least about 0.25 darker in value at their body, and the
  player is darker still. Check in grey.
- **S2. Value range.** Each screen spans about value 0.15 to 0.95, with at least about a
  tenth of pixels above 0.8. Saturation may stay muted (note 117); the range may not.
- **S3. One pixel size.** The default world zoom lands on a whole number; percent zoom stays
  (owner, 2026-12-05) and its in-between steps are smoothed or accepted (open). The HUD
  drawn at the same pixel size as the world or a whole multiple; one pixel font in two
  sizes at most.
- **S4. Few big shapes.** A screen reads as a handful of large masses (a building, a stand
  of trees, a field) on calm ground; small decoration bunches at edges and paths.
- **S5. Organic ground shapes.** Area edges wander off the tile grid in outline (the dual
  grid allows it); no straight runs longer than about four tiles unless built (a wall, a bed).
- **S6. Everything standing casts a shadow**, the same soft shape and direction.
- **S7. Muted light, rich shade** (owner, 2026-12-05, version 3). Light tones stay earthy and
  golden (note 117, P1 to P3). Shade tones climb in saturation as they darken, greens to
  teal, warm materials to wine, never grey. Strong colour is otherwise kept for living and
  usable things (crops, flowers, people, items).

## Owner answers (2026-12-05)

1. **Colour direction: version 3, earthy with rich shade (owner, 2026-12-05).** Four mocks
   from one game frame (ground and standing things recoloured apart; a filter on a
   screenshot, not real art), `art-source/build/review/mock-grid.png` and
   `mock-grid-values.png`: 1 today, 2 earthy with a wide value range, 3 earthy with rich
   shade, 4 Stardew-like saturation. The recipe is `scripts/art/mock_grade.py`.

   | Mock | Value spread | Over value 0.8 | Under value 0.3 | Over saturation 0.7 |
   | --- | --- | --- | --- | --- |
   | 1 today | 0.13 | 2% | 5% | 0% |
   | 2 earthy | 0.21 | 25% | 8% | 0% |
   | **3 earthy, rich shade (chosen)** | 0.22 | 24% | 11% | 21% |
   | 4 Stardew-like | 0.21 | 25% | 8% | 83% |

   What version 3 means for the ramps (rule S7 below): walkable ground lifted (dirt light,
   paths lightest, grass a step under the dirt), standing things darker with more contrast,
   lights muted and golden, and every step under value about 0.6 gains saturation as it
   darkens (up to about +0.45), greens bending to teal and warm materials to wine.
2. **Zoom: the cheap version (owner, 2026-12-05).** Percent zoom stays as it is (75 to 200
   percent, steps of 5, note 64). The default zoom lands on a whole number for the window
   (2 or 3); in-between steps the player picks keep slightly uneven pixels. No smoothing pass.
3. **Key frames (B): agreed.** Every place's build starts from a key frame the owner approves.

## Key frame 1: the farm yard (2026-12-05)

The first key frame (B), asked for by the owner 2026-12-05. A target picture, approved by the
owner before the build; not art that ships.

- **Place and view:** the farm yard around the cottage, spring, 10:00, sunny, 3x zoom, window
  2050 by 1210 (the Stardew study set's size), hints off. The HUD stays as today (gap 7 is a
  later frame).
- **Built from a real game frame** (`look-ground-split.mjs`), so every piece in it is our own
  art; the changes are of placement, shape and tone, each one something the build can do.
- **K1, colour:** version 3 (`mock_grade.py`, S7).
- **K2, ground shapes:** the earth areas get wandering outlines from our own earth and grass
  (no straight run over about four tiles, S5), with note 99 rule 5's fringe and lip. The path
  from the door to the cart track reads as the main path.
- **K3, detail bunched:** weeds, twigs, flowers and pebbles leave the open grass and gather
  along path edges, the wall foot, the cottage corners and the pond rim (S4); open grass rests.
- **K4, shadows:** everything standing has the soft ground shadow (S6): crate, sign, stones,
  woodpile, the player.
- **K5, fewer, bolder masses:** the airy tree stand reads as two or three clumps with deep
  shade under them, not many separate thin trees.
- **Deliverables:** `art-source/build/review/keyframe-farm-yard.png`, a grey copy, today's
  frame beside it, and a list of each change with the system that would build it.

### Key frame 1: approved (owner, 2026-12-05)

Made in five rounds from one game frame with `scripts/playtest/keyframe-farm-yard.mjs` and
`scripts/art/keyframe_ground.py` (they run only for this frame; positions are fixed). The
picture is `art-source/build/review/keyframe-farm-yard.png` (git ignored; rerun the two
scripts against the dev server to make it again). Stats: value spread 0.17 today, 0.21 in the
key frame; over value 0.8 5% to 17%; over saturation 0.7 0% to 26%.

The owner's comments along the way, now rules for the build:

- **K6, woods floor** (round 3, the owner: "not the trees, but the ground"): the ground under
  the edge woods is grass shading into teal pools under each tree, lighter between, with a
  dappled fringe 1 to 3 tiles wide into the field. No flat dark fill, no straight boundary.
- **K7, trees keep their value** (round 4, the owner: the trees too dark, worst in the east):
  trees and stumps are not darkened with the other standing things (S1 covers props, people
  and decor). They take only the rich shade bend; no canopy pixel under about value 0.18;
  about a fifth of canopy pixels above 0.6. Conifers (base hue past 140) take a quarter of the
  hue bend and less saturation, so they stay dark green, never blue (round 5).
- **K8, cast shadows follow the ground they fall on:** teal pools on grass, the dirt's own
  red brown ramp on dirt (note 99 rule 6), two steps at the centre, one at a dithered rim.
- Built features (walls, fences, the brick patch) are not lifted with the ground; they sit a
  little darker with more contrast than today (round 2).
- The main path from the door to the cart track is the lightest dirt and stands alone; other
  earth sits a step darker, broken from it by grass (round 2).

## Build order (agreed 2026-12-05)

**Steps 1 to 5 and the whole number default zoom approved as is (owner, 2026-12-05):** the
woods floor as built, the litter clumps with the earth rims lined (all starting pieces
kept), and 3x as the 100 percent zoom on a 1080p window (75 percent, 2.25x, stays the
floor; no wider range).

Each step ends with the screen check against key frame 1 (C): the same capture, the stats
and the grey copy.

1. **Colour ramps** in the palette: version 3 (S7), K7 and K8, built from the rules, never
   from the mock's pixels.
2. **Ground shapes and edges** (K2, S5): the ground painter passes in `src/scenes/mapart.ts`
   and `map-passes.ts`; the main path lightest.
3. **Shadows under everything standing** (K4, S6): `footShadow` and `ensureShadowOval` in
   `src/scenes/shadows.ts`, today called only by boulders, stumps and the bin.
4. **The woods floor at the map edge** (K6).
5. **Detail bunched** (K3, S4): the decor placer.
6. **Tree masses** (K5): denser or bigger tree art; a tree art job, later.
   **And the cottage (K9, owner 2026-12-05):** today 118 by 70 pixels (about 7 by 4.5
   tiles), small for the frame (gap 3). Redrawn at about 10 by 7 tiles, clearly the
   biggest shape in the yard but still a thatched cottage, with a shape pass, a bigger
   footprint on the farm map and the yard items around it moved; key frame 1 updated with
   the tree masses. One footprint for every house tier: an upgrade changes the cottage's
   detail, not its outline (checked 2026-12-05 from the owner's wiki pictures: Stardew's
   starting house and upgrades 1 to 3 share one outline, about as tall as wide). At least
   one upper floor (owner, 2026-12-05): the cottage grows taller, a full storey under the
   thatch or a roof storey with dormers and a chimney, not only wider; the 10 by 7 target
   is about the ground footprint, the picture is taller. Today the cottage sprite draws at
   tier 0 only (`src/core/cottage.ts`), so the tiers' looks come with this job.

### Step 6 rulings (2026-12-05)

- **Tree masses: fuller crowns and clumps (owner, 2026-12-05).** Two parts. (1) The airy
  crowns become solid masses: the birch (drawn for `maple`, 53 on the farm) and the pine
  (115) lose their see-through gaps and wisps; the oak and yew are already solid and stay.
  (2) The farm's free standing trees move into groups of 2 to 4 with overlapping crowns
  and one deep shade pool under each group (the step 4 woods floor pool, extended to the
  field's groups). The tree count stays, so the wood supply does not change. Considered:
  fuller crowns with single trees (the Stardew study shot `Spring_trees`: trees stand
  singly, solid crowns, darker grass patches and round bushes), and bigger, fewer trees
  (changes the wood supply).
- **Cottage tiers (Claude, from note 41's rooms):** one outline; each tier adds detail on
  top: tier 1 (kitchen) a second chimney with smoke and a window box, tier 2 (spare room
  and nursery) lit dormer windows in the roof storey, tier 3 (cellar) a cellar hatch at
  the wall foot and a stone plinth. Drawn as overlays on the tier 0 picture, so the
  outline cannot drift.
- **Order:** the cottage first (the art, its shape pass, then the map footprint and the
  yard moved), then the trees (crowns, their shape pass, then the clumps placed around
  the new footprint and the litter bunched again), then key frame 1 updated with both.

Then the whole number default zoom (answer 2), and key frame 2 (the village or the HUD).

### Step 6 look and the cottage ladder (owner, 2026-12-05)

- **Approved:** the crowns (`crowns-shape.png`) and the clumps (`clumps-yard.png`; owner:
  like the start of a Stardew farm in places). The cottage art looks good.
- **The house grows up (owner, 2026-12-05).** The two storey cottage (`cottage2-ingame.png`)
  is the look after the upgrades. A new game starts with a ground floor only cottage, and
  the roof storey comes with an upgrade. This replaces the "one outline" line of the Step 6
  rulings above. Stardew's farmhouse outside also grows with its upgrades (note 41, SC-08).
- **The ladder (Claude, from note 41's rooms):**
  - tier 0: ground floor only. The same walls, door, ground windows and wall foot as the
    two storey picture, under a low hip thatch with no dormers; one chimney.
  - tier 1 (kitchen): tier 0 plus the second chimney with smoke and the window box.
  - tier 2 (spare room and nursery, the rooms that go upstairs): the two storey picture,
    with the tier 1 chimney and window box kept, the dormers lit at night.
  - tier 3 (cellar): tier 2 plus the cellar hatch and the stone plinth.
- **Same canvas and footprint.** Both base pictures are 160 by 145 on the same anchor and
  door, so placement does not change; the low picture leaves its top rows clear. The
  house's blocked tiles stay the same at every tier (note 41 decision 3, one footprint);
  at tiers 0 and 1 the rows behind the low roof are ground drawn up to the cliff fence.
  The house stays where it is (the chimney in front of the fence only shows from tier 2).

### Step 1 built (2026-12-05)

The home ramps are graded by rule in `art-source/palette/make_palette.py` (`grade_v3`, one
kind per ramp in `V3_KIND`); the drafts above it stay as they were, so the grade can be
tuned in one place. Never from the mock's pixels.

- **Lawn, meadow (grass):** value 0.12 + 0.84 v, saturation +5, hue 3.6 degrees yellower.
- **Path (track), pebbles (grain):** lifted to the lightest ground (path bulk about 0.95).
- **Field earth (dirt, earth):** lifted a step under the path (bulk about 0.78); dirt 0 and
  1 keep their dark red brown steps for shade on dirt (K8).
- **Soil, wet:** values kept, the rich shade only.
- **Leaf, emerald, bark, silver (trees):** values kept, no step under 0.18 (K7).
- **Needle (conifers):** a quarter of the hue bend, half the saturation, hue at most 176.
- **Siding, shingle, trim, roof, timber, thatch, limewash (built):** (v - 0.5) x 1.2 + 0.46,
  a little darker with more contrast. **Stone, door paint:** the same, half the bend.
- **Every graded ramp:** under value 0.62 saturation climbs as the tone darkens (up to +45,
  at most 96), greens bend toward teal (broadleaf at most hue 182), warm materials toward
  wine; lights over 0.8 lose a tenth of their saturation.
- Summer and fall take the same grade; winter keeps its snow ramps. Water, glass, crops,
  roots and the core ramps are not graded. The UI kit renders on a frozen `home-ui`
  variant (the ungraded ramps), so note 124's UI stays as approved.

Screen check (C), the farm at 3x, 10:00, measured at 1x with the HUD cut off:

| Measure | Before | After | Key frame 1 |
| --- | --- | --- | --- |
| Value spread | 0.16 | 0.20 | 0.20 |
| Over value 0.8 | 3% | 8% | 14% |
| Under value 0.3 | 11% | 15% | 14% |
| Over saturation 0.7 | 0% | 20% | 25% |
| Canopy under value 0.18 | 11% | 0% | |
| Canopy over value 0.6 | 23% | 23% | |

Per material the frame now matches the key frame (grass median value 0.59 against 0.57,
field earth 0.78 against 0.79, path 0.95 against 0.96); the share over 0.8 stays low
because our earth areas are larger than the key frame's (ground shapes are step 2).

**Tool C:** `python3 scripts/art/screen_check.py <frame.png> --hud-cut 30 --hud-box 110,90`
prints the line above and writes `<frame>-values.png`. `look-compare.mjs` now waits out
the camera fade after a map switch; before, its frames were taken mid fade, about a third
darker. Review picture (git ignored): `art-source/build/review/ramps-v3-compare.png`
(key frame left, the game right) and its grey copy.

Left for steps 2 to 6: ground shapes and the main path standing alone (2), shadows (3),
the woods floor (4), detail bunched (5), tree masses (6). Also open: the season variants'
own ramps get an owner look (summer, fall), winter's are not graded, and water is not graded.

### Step 2 built (2026-12-05)

Where grass meets field earth the edge now wanders off the tile grid (K2, S5), the way the
ponds' outline does (note 119 step 12.3). Visual only: the rules read the ground layer for
water alone, so where the player can till, walk or find things does not change.

- **Outline:** `src/core/groundshape.ts` (`groundShape`, unit tested): the earth tile mask
  blown up to pixels, box blurred (radius 8, twice), pushed by a smooth value noise (22
  pixel lattice, strength 0.3) seeded per map, cut at a half. Only tiles where grass and
  earth meet with nothing else in their 3 by 3 (no path, water, wall) are reshaped, so path
  and pond edges keep their own work. The outline stays within a tile of the tile mask, and
  a rectangle's edges run straight for at most four tiles (tests).
- **Painter:** `src/scenes/earth-edge.ts` (`paintEarthEdges`), called in `paintGround` after
  the grass, every season but winter (snow covers both). On those tiles it paints every
  pixel again from layers drawn as if unbroken: grass outside; inside, grass blade tips
  over the first 1 to 3 rows (longer under grass to the north), then the lip from the
  `ground-earth-lip-*` sheet (one broken row where the earth lies north of the grass, two
  to three rows under grass to the north), then earth.
- **Map edit (`src/content/maps/farm.json`, ground layer only):** the main path stands alone.
  Earth to grass at (60 to 61, 12), (69 to 75, 12), (61, 13), (61, 14), (61 to 71, 15) and
  (71, 16), the cells touching the path from the door to the cart track; grass to earth at
  (69, 10), (70, 10), (74, 10) and (75, 10), so the patch north of the path keeps a two row
  base (the farm ground test asks for 2 by 2 blocks). Earth stays 16.7% of the map.

Screen check (C), the farm at 3x, 10:00: spread 0.20, over value 0.8 8%, under 0.3 15%,
over saturation 0.7 21% (as step 1: the shapes move little area). Review pictures (git
ignored): `art-source/build/review/shapes-compare.png` (key frame left, the game right)
and `shapes-edge-8x.png`.

Follow-ups: the live tilled soil layer redraws its grass neighbours from the tile pieces,
so tilled soil at an earth edge shows the old stepped grass edge; the other farm maps get
the outline but no main path edit; the share over value 0.8 stays under the key frame's
(the main path is narrower than the key frame's earth).

### Step 3 built (2026-12-05)

Everything standing now has the same soft ground shadow (K4, S6), tinted by the ground it
falls on (K8). Visual only; no rules or map markers changed.

- **Tints** (`SHADOW_TINTS` in `src/core/shadow.ts`): grass a deep teal, rgb 10 56 64 at
  alpha 0.52 (the version 3 grass ramps shade toward teal); dirt and path the dirt's red
  brown, rgb 84 32 30 at 0.6 (dirt 0 and 1 of the field earth ramp); winter snow keeps its
  violet blue (60 50 95 at 0.38). Chosen from the ramps' shade direction, no sampled colours.
  The tile under the shadow's centre decides (`shadowTintFor`, tested): grass and flowers
  give the grass tint, earth and path the dirt tint, anything else the map's own ground. A
  shadow straddling an edge takes its centre's ground. The farm's ground painter tells the
  shadows the tile classes (`setShadowGround` from `paintGround`).
- **Masks** (`ovalShadowMask`, `stripShadowMask`; sizes unchanged): two steps at the centre
  (strength 1), one at the ring around it (0.5), and the outermost ring dithered between
  one step and none. Textures are keyed by size and tint.
- **Gained a shadow:** small stones (not pebble clusters), furniture, chests, the camp
  chest, machines (outdoors, indoors, casks), placed lights and farm decor (scarecrows,
  lamps), fruit trees and tea bushes (statics, strip through `footShadow`); the player,
  villagers and the pet (a `FollowShadow` oval, about 10 px, placed each frame at the foot
  and under every sprite); coop and barn animals. The wood margin trees' ovals take the
  ground tint too.
- **No shadow:** pebbles, twigs, weeds, grass tufts, flowers, crops, sprinklers, forage,
  and ground litter under 6 px.

Screen check (C), the farm at 3x, 10:00: spread 0.20, over value 0.8 8%, under 0.3 15%,
over saturation 0.7 21% (the same as step 2; shadows are small). Review pictures (git
ignored): `art-source/build/review/shadows-compare.png` (key frame left, the game right)
and `shadows-8x.png` (player, crate and sign, stones, a stump).

Follow-ups: the shadow of a tilled tile takes the tile under it (grass or earth), not the
tilled soil; the fence posts, the mine's creatures and monsters, remote players and the
steed have no shadow yet; the strip is a little pale on the light path.

### Step 4 built (2026-12-05)

The ground under the edge woods is now grass shading into the woods (K6), not a flat dark
fill cut on the tile grid. Visual only; no rules or map markers changed.

- **Shape** (`woodsFloor` in `src/core/woodsfloor.ts`, unit tested): a strength per pixel
  over the map and its margin. Deep on the wood cells; a pool under each wood tree,
  centred on its trunk base, half the crown wide and a little under half as tall, joining
  where trees stand close; lighter patches in the gaps (value noise, 14 px lattice); a
  dapple (7 px lattice); and a fringe into the field whose reach wanders from 28 to 48 px
  along the boundary (40 px lattice), seeded per map. Six steps; between two a seeded blotch (3 px
  lattice) picks the step, so no regular checker shows. Tests: stable per seed, every row's fringe reaches 1 to 3 tiles, no straight run over
  four tiles, pools deeper than the woods around them, more than one step under the woods.
- **Painter** (`src/scenes/art-terrain.ts`): the old flat multiply (`floorShade`) is gone
  from the woods and the margin (the cliff's top band keeps it). `floorFieldOf` makes the
  field once per map from the `objects` layer's wood cells and the trees as placed (the
  margin's too); `shadeMapFloor` lays it on each layer's canvas after the ground (the
  fringe on the ground layer, the floor under the trees on the objects layer), and
  `paintMargin` on the margin's own pixels. Each pixel is multiplied toward the K8 tint of
  what it shows (`SHADOW_TINTS`, strength `FLOOR_ALPHA`): teal on green pixels (0.85 at
  full), the dirt's red brown on redder grass (0.45). Water, path and field earth are left
  out (snow aside), so the light path keeps its tone; the margin's paths too. A multiply, so the grass keeps its grain and saturation.
- **Winter:** pools on snow take the snow shadow's violet blue (0.45 at full); they read as
  shaded snow under the woods, so they stay. Fall's tawny pasture takes the dirt tint where
  a pixel is redder than green. Fix round (coordinator): path and earth out of the floor,
  the checker dither replaced by the seeded blotch.

Screen check (C), the farm at 3x, 10:00: spread 0.20, over value 0.8 8%, under 0.3 13%,
over saturation 0.7 21%; canopy under 0.18 0%, over 0.6 23% (trees unchanged, K7). Review
pictures (git ignored): `art-source/build/review/woods-compare.png` (key frame left, the
game right), `woods-east-2x.png` (the east woods, key frame left) and `woods-winter-2x.png`
(spring left, winter right).

Follow-ups: the floor under the woods is a little lighter than the key frame's (the owner's
look decides); bare winter trees cast full pools (a thinner pool for leafless kinds is
possible); the fall look is not checked; the grass under the wood cells is the untoned
sheet, not the field's zone tones (hidden under the shade).

### Step 5a built (2026-12-05)

The farm's starting weeds, twigs and small stones now lie in small mixed clumps along
edges (K3, S4), and open grass far from any edge rests. A map edit plus a rule for the
seasonal debris; the counts of each kind are kept (wood and stone supply is balance).

- **Rule** (`bunchLitter` in `src/core/litterbunch.ts`, unit tested): an edge distance per
  tile (eight ways) from the features: walls, buildings and anything blocked (the wood edge
  is blocked), water, the path, field earth, the built brick patch, trees, stumps, logs and
  boulders. An edge tile touches a feature. Litter never lies on a blocked, water, path,
  service, exit, entry or forage tile, nor on a tree, log or boulder. A piece already on
  an edge tile stays when it joins a clump beside it or starts one clear of the others; the
  rest go, nearest first, into the nearest clump with room, or start one at the nearest
  free edge tile at least 5 tiles from another clump's start. A clump takes 2 to 5 pieces
  (seeded) within a tile of its start; at three or more it may grow one tile out from the
  edge. When the edges near a piece are full it takes the nearest free edge tile, then the
  tiles one out, and so on, so no piece is lost. Moved pieces swap kinds within 12 tile
  blocks, so a patch of one kind does not come out as a rim of one kind.
- **Map edit** (`scripts/art/bunch_litter.mjs`, run once with `npx tsx`, seed 125): only
  the moved markers' x and y change in `src/content/maps/farm.json`. The 11 boulders and
  the trees, stumps, logs and forage stay. Of 1089 pieces (450 twigs, 350 stones, 300
  weeds, counts unchanged) 684 moved; 96% now touch an edge, all lie within two tiles of
  one (before: 49% touching, 32% on a feature, nearly all field earth). The earth
  patches' weed fields are gone from the earth; their pieces line the rims.
- **Reserved ground** (fix round): the grid's optional `keep` mask marks ground where
  pieces stay put and none move in. The script reserves the coop, barn and greenhouse
  sites with a tile round them, the pond stage spot (50 to 54, 18 to 23), the zone
  markers (the spouse corner) and the Standard farm's stone field (its 100 stones and 11
  boulders stay as note 119 placed them). Four tests that took "the first tillable tiles"
  as clear ground (chests, interact, lightning, placedstore) now take the first tiles with
  no starting litter (`tests/helpers/clear.ts`); their premise was the old positions.
- **Seasonal debris** (`returnDebris`, note 65): takes an `edge` test (`litterEdge`: edge
  tiles from the map's rules, plus the tiles where the starting litter lay, which brings
  the field earth's rims in). Debris lands on free edge tiles while any are left, in clumps
  of 2 to 4 (each next piece within a tile of the clump's first), rocks and twigs taking
  turns so clumps mix; open ground only after. Both callers (farm and areas) pass it.

Screen check (C), the farm at 3x, 10:00: spread 0.20, over value 0.8 8%, under 0.3 13%,
over saturation 0.7 21% (the same before: litter is small). Review pictures (git
ignored): `art-source/build/review/litter-bunch-compare.png` (the farm yard before left,
after right) and `litter-bunch-farm.png` (the whole farm as a tile plot, before left,
after right: weeds white, twigs orange, stones purple, trees dark green dots).

Follow-ups: the farm holds 1089 pieces on 2897 open tiles, 1950 of them edge tiles, so
the earth rims fill almost all the way round; calm stretches along an edge need fewer pieces (a balance
call, not made here). The other maps' starting litter is not bunched (the script reads the
farm only). Weeds that spread during the season (`weeds.endDay`) still pick tiles at
random. The wildflower decor (`grassDecor`) is package 5b.

### Step 5b built (2026-12-05)

The wildflower clumps follow the same rule as the litter (K3, S4). In `meadowDecor`
(`src/core/meadows.ts`) a px clump outside a meadow patch is now kept only within
`MEADOW.strayReach` (2) tiles of an edge, with the chance of its distance (`strayEdge`: 0.10
at 1, 0.04 at 2); open grass further out has none. An edge is any tile that is not open
grass (path, wall, water, tree, building) or is field earth, measured with `edgeDistance`
from `litterbunch.ts`, so there is no second edge finder. Clumps inside patches, the
meadows' own clumps and the tufts (which never strayed) are unchanged; `grassDecor` and px
are untouched. Seeded by map id as before. Tests in `tests/meadows.test.ts`: no stray
beyond 2 tiles, all px clumps inside patches kept, same output per run.

Screen check (C), the farm at 3x, before and after: identical to the printed digit
(spread 0.20, over 0.8 8%, under 0.3 13%, saturation over 0.7 21%), as the strays are few.
Review picture (git ignored): `art-source/build/review/flowers-edge-compare.png`, before
left, after right.

Follow-ups: the strays' chance (0.10, 0.04) is a first guess for the owner's look; the
meadow patches themselves may sit on open grass by design (note 120).

### Whole number default zoom built (2026-12-05)

Answer 2 and rule S3: `baseZoom` in `src/core/view.ts` now gives the biggest whole number
from 2 to 3 that still shows about 30 by 17 tiles (a fit within 2 percent under a whole
number takes it, so 960 by 540 gets 2, a row short). A 1920 by 1080 window goes from 2 to 3,
the key frame's zoom: about 40 by 22 tiles instead of 60 by 34. Windows too small for 2 keep
their fit as before. The percent setting multiplies it as before (75 percent at 1080p is now
2.25, uneven, accepted by answer 2). Tests in `tests/view.test.ts`.

### Step 6 C1 built (cottage art)

The tier 0 cottage redrawn (K9), structure pass: `art-source/objects/cottage.png` and
`cottage-winter.png`, 160 by 145 (10 tiles wide, the old one was 118 by 70), seeded by
`objects/legacy/cottage2-seed.py` with the first cottage's methods, stamps and ramps
(placements in `stamps/cottage2-thatch.list`). Storey choice: a roof storey under a big
rounded hip thatch, lit by two eyebrow dormers (the cob wall rises into the thatch and the
eave sweeps up over each upper window), so it reads as two floors and stays a cottage. The
door is centred (column 80, a tile edge at 10 tiles wide), two ground windows under the two
dormers, one fieldstone chimney right of the ridge, the climbing rose right of the door.
Winter: a blanket on the upper roof, a broken lip along the eaves and brows, a chimney cap,
the rose bare. The game's numbers (door, panes, smoke, solid part 156 by 112, butt and
woodpile feet) and the tier spots (second chimney left of the ridge, window box under the
right ground window, the dormers' panes, cellar hatch left of the door, plinth along the
foot) are in `art-source/objects/cottage2-spec.json`. Review:
`art-source/build/review/cottage2-compare.png`. Follow-ups: the shape pass (the thatch
courses still read as stripes, the wall mottle dithers); then `COTTAGE_ART` and
`COTTAGE_DETAILS` from the spec, the export and the farm footprint (the door on a tile
edge needs the picture placed half a tile off, or the map's door spans two tiles);
`cottage-lit.png` placed on the new panes.

### Step 6 C2 built (cottage shape pass)

The shape pass on `art-source/objects/cottage.png` and `cottage-winter.png` (px, shape level
only, judged at 8x; two look-and-fix rounds). `objects/legacy/cottage2-seed.py` is now
frozen: the PNGs are the source. Size, outline, anchor, solid rect, smoke and the other tier
spots are unchanged.

- **Thatch:** recoloured on the same `thatch` ramp with a lit upper face, a lighter left and
  darker right, hips and lower roof falling away to the dark steps, soft lumps, irregular
  broken courses (varying spacing, wavy, in runs, not full width stripes) and a short
  vertical straw tone. The ridge cap keeps its scallops and only darkens at its flanks. A
  deep shadow line sits under the eave lip and the eyebrows (outline, two dark rows, then
  the lip's lit edge), and the wall shadow under it is a row or two deeper.
- **Windows:** 19 wide, 12 tall with a sill (about 15 with it), ground floor and dormers, a
  frame ring, a cross, 15 by 7 of glass. Left windows at x 31, right at x 111; ground floor
  top row 111 (level with the door lintel), dormers top row 80.
- **Wall foot:** the orange stripe is a broken mud splash band on the `dirt` ramp, uneven
  top edge (chunky 5 px steps plus a wander), limewash worn through in patches, and a few
  spatter pixels above it.
- **Door:** unchanged (opening 114 to 140 with the lintel is already 30 tall).
- **Winter:** the same changes carried over; snow pixels untouched, the thatch under it
  shifted by the same steps.

Spec changes (`cottage2-spec.json`): windows (lit panes 8 by 4) to (36, 115) and (116, 115);
dormer panes to (36, 84) and (116, 84); `windowBox` y 124 to 126 (the sill now ends at row
125; x 111, w 19 now matches the window exactly). The cellar hatch and plinth spots hold.

Follow-ups: the thatch courses are subtle at 3x (a stronger rhythm is a leaf-level pass);
the plinth overlay (tier 3) sits on the new band at rows 134 to 140; the wiring still waits
(`COTTAGE_ART`, `COTTAGE_DETAILS`, export, footprint, `cottage-lit.png` on the new panes).
Review: `art-source/build/review/cottage2-shape.png` (C1, C2, winter at 2x).

### Step 6 C3 built (cottage on the map)

The tier 0 cottage is in the game. Look and rules, no tiers drawn.

- **Export:** the `buildings-<season>` sheets hold the 160 by 145 cell, anchor (80, 144)
  (`BUILDINGS` in `scripts/art/export_glimpse.py`). `cottage-lit.png` is redrawn 15 by 7 to
  fit the new glass (four lit panes, the cross left open); the ambient sheets' cell grew
  from 11 by 10 to 15 by 10 (birds and smoke keep their odd widths). Spec window and
  dormer spots now name the glass's top left: (33, 114), (113, 114) and (33, 83), (113, 83).
- **Code:** `COTTAGE_ART` and `COTTAGE_DETAILS` from the spec; new `COTTAGE_TIER_SPOTS`
  (second chimney, window box, dormer panes, cellar hatch, plinth) in `src/core/cottage.ts`
  for the tier package. The lit window spill centres on the 15 wide glass (`+ 7`). The door
  rule is unchanged, so the picture sits half a tile off the grid (left edge at 57.5 tiles).
- **Map** (`scripts/art/cottage_footprint.mjs`, run once): the house grows from 9 by 5 tiles
  (x 58 to 66, y 7 to 11) to 11 by 7 (x 57 to 67, y 5 to 11), which is exactly what the solid
  rect touches as placed, so `cottageOpenTiles` opens nothing. Objects: roof 8 for rows 5 to
  7, wall 7, door 9 at (62, 11); `collision` blocks all but the door. The spouse layers hold
  no house tiles. The fence behind the house follows the house (x 56 to 69, tests updated).
  Moved (nearest free grass tile outside the footprint and its one tile ring, counts kept):

| Piece | From | To |
| --- | --- | --- |
| rock | 57,9 | 55,9 |
| rock | 57,8 | 55,8 |
| twig | 57,7 | 55,7 |
| weed | 62,6 | 55,6 |
| weed | 67,5 | 73,5 |
| weed | 63,12 | 61,13 |
| twig | 58,12 | 56,13 |
| weed | 68,12 | 68,15 |

  No tree, stump, log, forage, service or zone stood in the footprint or ring; the mailbox
  (68, 13), bin (66, 13) and furnace (60, 13) stay, and the main path, door entry and
  other sites are untouched.

- **Tests:** `tests/cottage.test.ts` (new numbers; the solid rect covers exactly the
  blocked house tiles; door tile walkable from the path; nothing else in the footprint and
  ring), `tests/boundaries.test.ts` (fence 56 to 69).
- **Checks:** format, lint, typecheck, the full vitest run and `farmstead.mjs` pass. Look
  run: `art-source/build/review/cottage2-ingame.png` (3x, 10:00) and `cottage2-night.png`
  (lit windows, spill, chimney).

Follow-ups: the tier overlays (spots are in `COTTAGE_TIER_SPOTS`); the smoke starts at the
chimney top (106, 1) right under the cliff fence at 3x, so it is easy to lose (look at it in
motion); the chimney now rises into the cliff band's depth, a visual check on other seasons;
`cottage-lit` is the same in every season; the other farm layouts keep the placeholder house.

### Step 6 T1 built (fuller crowns)

Structure pass on the airy crowns (the tree masses ruling, part 1), drawn into the current
PNGs (they carry earlier hand edits, so the frozen seeds were not rerun). A one off script
grew each crown from overlapping noisy lobes lit from the upper left, with shade pockets
under the front lobes, filled the new pixels with the tree's own zone steps and leaf
stamps, kept the old drawn pixels inside, and outlined the new silhouette.

- **Birch** (`birch.png`, still 36 by 80, anchor (18, 79)): a pointed top and two joined
  lobes, the left one in front; the hanging strings are gone, the droop is a scalloped lower
  edge of small rounds; the white stems show below the crown and in one small gap low in it.
- **Pine** (`pine.png`, 48 by 80): the pads merge into one flat topped tiered mass, the
  tiers marked by shade seams, not sky; the orange trunk shows below the crown and in one
  narrow slit under the top tier.
- **Pine winter:** `conifer-winter-seed.py` rerun on the new pine (its yew output is pixel
  identical and was not committed); the snow caps follow the new tier tops.
- **Layers:** the mass maps cover the new crowns; the wood layers are unchanged (the limbs
  were already drawn under the crown). Birch winter is bare and untouched.
- **K7 (raw palette values, canopy):** birch 0% under 0.18, 57% over 0.6 (was 60%); pine
  under 0.18 down from 29% to 17% (outline share), over 0.6 13%.
- **Review:** `art-source/build/review/crowns-compare.png` (before and after at 4x, the
  group at 1x and 3x) and `crowns-ingame.png` (farm, 3x, 10:00).

Follow-ups for the shape pass: the birch's lower scallops are even blobs and its side
outlines smooth; the pine's right edge runs straight at the cell's edge and its tier seams
are regular; the old pad textures and the new fill differ a little in grain.

### Step 6 T2 built (crowns shape pass)

Shape pass on the T1 birch and pine crowns, shape level only, drawn into the PNGs with a
one off script (no single leaf work; the cell, size, anchors, materials and ramps are
unchanged). New pixels sample the old interior, so the grain matches the old pads.

- **Birch:** the lower edge is now uneven scallops (seven blobs, two long drooping lobes,
  shallow notches between); the side outlines are broken into lumps (notches and bulges on
  both sides and the top); three lobes (top, right, left in front) with shade pockets
  between them and a lit upper left rim on each.
- **Pine:** the right edge is pulled in and ragged (no longer on the cell edge), the left
  edge and the underside are bitten unevenly; the tier seams run at different tilts and
  depths in two segments each, with a lit flat top below each seam and short clump ticks.
  The narrow trunk slit is kept.
- **Pine winter:** `conifer-winter-seed.py` rerun on the new pine, yew winter files restored
  from git (pixel identical, as in T1); snow stays on the tier tops.
- **Layers:** `birch-mass.png` and `pine-mass.png` follow the new crowns (zone 0 on the
  edge, sampled zones inside); winter mass is regenerated by the seed.
- **Lint:** outline violations on transparency 0 for birch and pine (the exposed stem and
  trunk top pixels were set to step 0); pine winter 57 (was 76).
- **Review:** `art-source/build/review/crowns-shape.png` (T1 above, T2 below at 4x for
  birch, pine and pine winter; the group at 3x and 1x).

### Step 6 T3 built (tree clumps)

Since note 164 (2026-12-31) a clump's pool follows the trees: it shrinks and goes as they are felled.

The farm's 228 free standing trees (the `tree` markers; the edge woods' wood cells keep
theirs) now stand in clumps, and each clump has one shared shade pool.

- **Rule** (`clumpTrees` and `clumpGroups` in `src/core/treeclumps.ts`, unit tested): trees
  with the most neighbours start clumps of 2 to 4 (seeded size). A clump takes the nearest
  trees within 9 tiles, a kind change costing 2.5 tiles (like with like first). Its anchor
  is the member nearest the others and stays home if it can; the others take the nearest
  free tile 1 to 2 tiles (Chebyshev) from a placed member. Clumps keep 3 tiles between
  them, so open grass rests. A tree needs 2 free walkable orthogonal neighbours, and so
  does each tree beside it. Leftovers join the nearest clump with room (within 14 tiles),
  else pair up. Only places change, so the counts per kind (oak 60, birch 53, pine 115) are
  kept.
- **Map edit** (`scripts/art/clump_trees.mjs`, seed 1256, run once): never on non grass
  ground, path, field earth, the cottage footprint and one tile ring, the coop, barn and
  greenhouse sites with a ring, the pond and stage spot, zones, exits and entries with a 2
  tile ring, services with a ring, forage, stumps, logs, boulders or the stone field. The
  script checks from the house door that no tile reachable before is cut off, every tree
  keeps a chopping tile, and every exit stays reachable; it throws otherwise. 84 litter
  pieces under a new tree went to the nearest free tile (counts kept).
- **Numbers:** 166 of 228 trees moved, mean 2.9 tiles, max 11.0; 80 clumps: 31 pairs, 30
  threes, 19 fours; no single left. All 228 stand on grass (before, many stood on earth).
- **Pools** (`clumpPool` in `src/core/woodsfloor.ts`, `woodsFloor` takes `clumps`): the
  union of the members' ovals, joined along a spanning tree of the trunks (a capsule
  between linked trunks), so one clump is one connected patch; a lone tree gets 0.7 of the
  oval. Depth 0.66 at the centre (the woods are 0.8 at most), with the same dapple, light
  patches and seeded blotch as the woods. `fieldClumps` in `art-terrain.ts` builds the
  clumps from the markers (trunk at the tile's bottom middle), the painter still leaves
  path, field earth and water out, so pools stay off them.
- **Litter:** `bunch_litter.mjs` run again (counts kept: 450 twigs, 350 stones, 300 weeds;
  97% touch an edge). Its reserved numbers had no cottage copy (the footprint comes from
  the layers), but the cottage ring was open to litter, so the script now forbids the
  footprint and its ring (x 56 to 68, y 4 to 12), as `tests/cottage.test.ts` wants.
- **Checks:** format, lint, typecheck pass; vitest on the new and nearby tests (178) pass;
  `farmstead.mjs` no findings. Look: `art-source/build/review/clumps-yard.png` (key frame
  left, game right, 10:00) and `clumps-farm.png` (tree positions before and after).

Follow-ups: pools under bare winter trees are full strength; the yard's north west stand
reads as one big mass where three clumps meet at the gap of 3 (a larger gap would thin it);
other farm layouts' trees are not clumped (only `farm.json`); the key frame is still the
old art (step 6 last item).

### Step 6 L1 built (tier 0 cottage art)

The ground floor only cottage of the ladder, structure pass:
`art-source/objects/cottage-low.png` and `cottage-low-winter.png`, 160 by 145 on the tall
picture's anchor (80, 144), door column 80 and baseRow 140, seeded by
`objects/legacy/cottage-low-seed.py` (refuses to overwrite without `--force`, like
`cottage2-seed.py`; thatch placements in `stamps/cottage-low-thatch.list`). Rows 105 down are
the shaped tall pictures' own pixels (walls, door, ground windows, rose, mud splash foot,
doorstep; the winter one's bare rose), so the walls cannot drift. Over them a low rounded hip
thatch (ridge top row 56, eave underside row 104, the same eave corners at x 1 and 158) with
the tall roof's ramps, mass shading, broken courses, straw stamps, scalloped ridge with
liggers, and the C2 eave (outline, two dark rows, the lit lip, then three dark and three mid
wall rows of shadow, ending just above the window and door tops at row 111). One fieldstone
chimney right of the ridge on the tall one's columns (x 100 to 112, rows 42 to 72). Rows 0 to
41 are clear. Winter: a blanket on the upper roof, a broken lip at the eave, a chimney cap.

Spec (`cottage2-spec.json`, new `low` block; the tall keys unchanged): `solid` the tall
footprint (2, 33, 156 by 112), `drawn` (1, 42, 158 by 103), `eave` 104, `smoke` (106, 43);
`tiers.secondChimney` (46, 44, 11 by 29, smoke (51, 43)) left of the ridge, `tiers.windowBox`
the tall one's (111, 126, 19 by 6). Review: `art-source/build/review/cottage-low.png` (top:
low spring, low winter, tall spring at 4x on grass; bottom: the same in the `home` and
`home-winter` game colours).

Follow-ups: the shape pass (the courses still read as stripes, the eave lip is thinner than
the tall one's rounded roll, the dithered thatch); the rose stops at the eave; the wiring
(the tier 0 and 1 picture, the second chimney overlay drawn for the low roof, the ground drawn
up behind the low roof).

### Step 6 A3 built (tier overlay art)

The overlay pictures of the cottage ladder, structure pass, each with a `-winter` file in
`art-source/objects/`, seeded by `objects/legacy/cottage-tiers-seed.py` (refuses to overwrite
without `--force`): `cottage-chimney2.png` (11 by 29, fieldstone and cap as the first chimney,
a straw flashing roll and a dark seat at the foot; one picture for the tall and the low spot;
winter a snow cap), `cottage-windowbox.png` (19 by 6, wooden box with small flowers; winter an
empty box with a snow line), `cottage-hatch.png` (16 by 10, slanted boards, iron ring, stone
sill and cheeks; winter a snow line), `cottage-plinth.png` (152 by 7, fieldstone band with the
doorstep gap at its pixels 65 to 87; winter a broken snow line). The spec's new `overlays` block
names file, size and spot keys; the lit dormer panes reuse `cottage-lit.png`. Review:
`art-source/build/review/cottage-tiers.png` (four tiers at 4x, spring over winter, game colours).

Follow-ups: the shape pass (the hatch is dim against the wall, the chimney joints and the
plinth stones are even); the wiring.

### Step 6 A2 built (low cottage and overlays shape pass)

The shape pass on the tier 0 cottage and the tier overlays (px-level edits judged crop by
crop at 8x, game palettes; one look-and-fix round plus small fixes). `cottage.png` and
`cottage-winter.png` were not touched. `objects/legacy/cottage-low-seed.py` and
`cottage-tiers-seed.py` are now frozen: both refuse to overwrite without `--force`, so the
PNGs are the source. Sizes, anchors, spot rects and spec numbers are unchanged.

- **Low thatch (`cottage-low.png`, `cottage-low-winter.png`):** the thatch below the ridge cap
  is repainted on the same `thatch` ramp to match the shaped tall roof: a lit upper face
  fading to the dark steps toward the eave, a lighter left and darker right, hips falling away
  to dark steps at the silhouette, soft lumps (smooth noise, no dither), irregular broken
  courses in short wavy runs with gaps, and a few short vertical straw strokes. The eave is
  the tall one's: a dark band, a two row lit lip that rounds off at the ends, then one mid
  dark and the deep shadow rows above the outline. Ridge cap, chimney and rows 105 down are
  as before, except the rose, which now climbs onto the eave (a few leaves and two buds).
- **Winter:** snow pixels stay on their ramp. The brown snag right of the chimney (the old
  chimney shadow, dark outline pixels) is now shaded snow, the dithered snow right of the
  ridge is smoothed, stray thatch specks and spikes in the snow and the floating moss clump
  are gone, and the sparse odd rose pixels on the wall are one continuous bare vine with
  three buds.
- **Overlays:** chimney 2 and the plinth are redrawn as uneven fieldstone (varied courses,
  stone widths, joint lines, lit top and left edges, shaded right and bottom; the cap, snow
  and the plinth's doorstep gap are unchanged). The window box has four clear 2 by 2 blooms
  (red, yellow, salmon, red) over a leaf row. The hatch has darker boards, a lit left jamb and
  top edge and a shadowed sill under the lip. Winter files carry the same changes.

Follow-ups: the low thatch lumps are a little blotchier than the tall roof's streaky look
(a leaf-level pass if the owner wants it smoother); the wiring still waits. Review:
`art-source/build/review/cottage-tiers-shape.png` (four tiers at 4x; top block before, bottom
block after; each block spring over winter).

### Step 6 A4 built (tiers in the game)

The cottage now draws at every house tier on the farm map. Export (`export_glimpse.py`):
`building-cottage-low-<season>` (anchor 80, 144) and the overlays `cottage-chimney2`,
`-windowbox`, `-hatch`, `-plinth` (anchored at their top left pixel) join the buildings
sheets, all four seasons; the tall cottage's key and anchor are unchanged. Core
(`src/core/cottage.ts`): `cottageBaseKey` (tiers 0 and 1 low, 2 and 3 tall),
`cottageOverlays` (tier 1 second chimney on the low roof and window box; tier 2 the chimney
at the tall spot; tier 3 adds hatch and plinth), `cottageSmokeSpots` (one chimney at tier 0,
two from tier 1, low or tall), `cottageWindowSpots` (the two ground windows, plus the two
dormers from tier 2), `cottageDraws` true at tiers 0 to 3. The solid part and blocked tiles
are the same at every tier (note 41 decision 3), a test checks. Scene: overlays sort a
hair above the base and take its alpha when it fades (`FADE_FOLLOW_DATA` in the canopy
fade); the ambient smoke takes several chimney spots. The ground above the low roof is the
yard grass (checked in the look). The spec's tall `windows` (33, 114) and (113, 114) stay:
they are the glass of the 15 by 7 lit panes in the picture (the C2 entry's (36, 115) was for
the old 8 by 4 panes), and the dormer panes (33, 83) match too. Look script:
`scripts/playtest/cottage-tiers-ingame.mjs`; review images
`art-source/build/review/cottage-tiers-ingame.png` (tiers 0 to 3, day) and
`cottage-tiers-night.png` (tier 2 and tier 1 at night, lit windows and two smokes).

**C1 follow-ups (checked, no code change).** The water butt and woodpile stand on the wall
foot, whose pixels are the tall picture's, so they sit right under the low roof at tiers 0
and 1. The perch bird reads the picture's own top pixels (`pictureTops`), so on the low
cottage it lands on the main chimney's top, not in the air. Summer and fall use the same
pictures as spring, recoloured by the season palette (by design; only winter has its own
files); at all four tiers they read right. The carpenter's house upgrade screen draws no
cottage picture, so there is no preview to switch. The look script takes a season and `day`
argument (`cottage-tiers-ingame.mjs <out> summer day`); images `c1-yard-items.png` and
`c1-seasons.png`.

## Checks

Stardew's zoom and UI scale settings are not checked here (from memory only); nothing in
this note copies a Stardew number.

### CH1 built (2026-12-06)

The owner's ruling: the second chimney moves left and gets smaller. `cottage-chimney2.png` (and
its winter sibling) is redrawn at 9 by 23 (was 11 by 29): a stone shaft of five courses with
the flue cap and the thatch foot redrawn at the new size, the winter snow cap kept as before.
It moved 12 px left on both pictures and sits 2 px lower than a straight move would put it, so
its foot stays on the thatch: tall picture (tiers 2 and 3) spot (34, 4), smoke (38, 3); low
picture (tiers 0 and 1) spot (34, 46), smoke (38, 45). The main chimney is unchanged. Nothing
else read the old rect; `COTTAGE_TIER_SPOTS` and `COTTAGE_LOW`, the tests and
`cottage2-spec.json` carry the new numbers. Review: `art-source/build/review/cottage-tiers.png`
and `ch1-chimney-before-after-4x.png`.

### Key frame 1 updated (step 6)

Rerun for the step 6 cottage and tree masses (K1 to K9), two frames from the game at 10:00,
spring, 3x (`worldZoom` 100), window 2050 by 1210: tier 0, a new game's low cottage
(`art-source/build/review/keyframe-farm-yard.png`), and tier 2, the two storey cottage
(`keyframe-farm-yard-t2.png`, tier set with `houseTier` as `cottage-tiers-ingame.mjs` does).
Each has a grey copy (`-values`) and a side by side with today's frame (`-before-after`, today
left). Rerun: `BASE_URL=... node scripts/playtest/keyframe-farm-yard.mjs <dir> <tier>`, then
`python3 scripts/art/keyframe_ground.py <dir> [-t2]`.

- **What moved:** steps 1 to 6 are built, so the game's frame now carries K1, K2, K4, K5 and
  K6 itself. The old scripts' fixed positions (tree hide list and clumps, shade ovals, hand
  shadows, the regrade and the woods slab) would have doubled them, so they are off: no
  second grade, no hand shadows (the old oval texture names no longer exist), no trees moved
  or hidden. What stays is K3: the cottage footprint (x 925 to 1079, y 104 to 190, both tiers)
  and 17 edge anchors (cottage corners, mailbox path, pond rim, wall foot, the three dirt
  patches' edges) for litter that still strays; 33 to 36 of about 110 pieces moved (1.6 to
  1.7 percent of pixels changed). The old rounds' pipeline stays under `KF_REGRADE=1`.
- **Stats** (value spread, over value 0.8, over saturation 0.7; approved 0.21, 17 percent,
  26 percent): tier 0 0.21, 10 percent, 20 percent; tier 2 0.21, 11 percent, 20 percent.
  Today's game frame is the same within 0.5 points: the key frame and the game now agree.
- **Gaps for the build:** (1) lights and saturation sit under the approved frame (over 0.8
  10 percent against 17, saturation 20 against 26): the grade (version 3) or the light colours
  need a small lift, or the approved numbers were set by the old, regraded pixels; accepted
  as is by the owner 2026-12-06, no lift. (2) The cottage's chimney and ridge reach the cliff fence at 3x, with no
  strip of grass above the roof. (3) The north west tree stand still reads as one large mass
  (T3 follow up). (4) About a third of the litter still sits off an edge by this script's
  stricter test. (5) The HUD covers the east end of the yard (gap 7, later).

### K3a, litter kept to its edge tile (2026-12-05)

Gap 4 above, worked. The finding first: the "third off an edge" is mostly the key frame
script's own geometry. Its test wants dirt within 7 pixels of the sprite's foot, so a piece
on the tile touching an edge passes only when the edge lies south of it (2 pixels away) and
fails on a north, east or west edge (8 to 14 pixels); the cottage test took only the two
side corners; and 4 of the 107 pieces it judged were grass tufts, not litter. By tile
distance the farm's litter was already 95.9 percent touching an edge and 99.8 percent
within two tiles (edge classes: path, field earth, brick patch, water, walls and the
cottage footprint, trees).

- **Placer** (`src/core/litterbunch.ts`): a clump no longer grows a tile out from the edge
  when it has three pieces. It keeps to its edge tile level while any edge tile is free
  (before, a clump of three or more could reach level 2). Everything else (counts kept,
  clump 2 to 5, gap 5, reserved ground, kinds mixed, seeded) is as in step 5a.
- **Map** (`scripts/art/bunch_litter.mjs`, now `LITTER_SEED`, default 126, run from the
  step 5a map): seed 126 moved 486 pieces. Seeds 125 and 127 broke `tests/sim.test.ts`
  (the expert persona misses the spring crops bundle in 56 days: the sim is layout
  sensitive); 126 and 128 pass. Counts unchanged (300 weeds, 450 twigs, 339 small stones).
  Share by tile, strict classes: touching 95.9 to 98.1 percent, within two tiles 99.8
  percent both; by the script's own grid 97 to 100 percent touching.
- **Tests:** `tests/litterbunch.test.ts` (a clump stays at level 1: over 90 percent
  touching on the test field; the default farm: counts 300/450/339, over 90 percent
  within two tiles and within one). `tests/layoutbrush.test.ts`: its "clear pad" now also
  avoids litter.
- **Key frame script:** a `tileReach` measure beside the old one (dirt within about 12
  pixels, water 16, wall foot, the whole cottage rim, kept trees' shade), litter only, and
  the pieces the old test sent to anchors listed in the report. New game yard, 3x: old test
  72.3 percent on an edge before and after (the 101 in view were nearly all there already;
  0.4 percent of the frame's pixels changed), tile reach 94.1 percent before and after; the
  six that fail even that are the same pieces before and after (probably reserved ground
  that never moves; not checked).
  The visible yard is therefore the same; the gain is in the rest of the farm.
- **Review picture** (untracked): `art-source/build/review/k3a-litter-before-after.png`.

## Key frame 2: the village (draft, 2026-12-05)

The second key frame (B, priority item 5): a target picture of the village in the new art,
for the owner to approve before the village is built in it. Not art that ships.

- **Place and view:** Hearthwell around the town square (note 77: square x 64 to 80, y 54
  to 70), the camera centred on world pixel (960, 970) so the library (lot x 36 to 46) on
  the west bank, the river with the middle bridge and the square to the east are in one
  screen; spring, 10:00, sunny, 3x (`worldZoom` 100), window 2050 by 1210, hints off. The
  HUD stays as today.
- **Built from real game frames,** as key frame 1: every piece is our own art and each
  change is something the build can do. The trick is that the village is painted by the
  farm's own version 10 passes: in the page, the farm type list gets one more entry naming
  Hearthwell, so every pass gated on `isFarmMap` (ground, path and water edges, meadow,
  colour v3) paints the village; the map json held in memory is edited before the repaint.
  Nothing in the game's files changes.
- **K1, colour:** version 3, from the game's own ramps (no regrade).
- **K2, ground shapes:** the square becomes one rounded patch of packed earth with a
  wandering outline (the earth painter's), the road crossing it stays the lightest path; the
  road west of the bridge narrows from five rows to four with a grass verge.
- **K3, detail bunched:** the litter gathers in eight small clumps at edges (library foot,
  square rim, river banks, road verge); open grass and the square rest.
- **K4, shadows:** cottages, props and trees carry the game's foot and crown shadows.
- **K5, fewer, bolder masses:** four tree clumps (an oak on the square, a stand on the
  square's north west, one between the library and the river, birches south west), not
  scattered trees.
- **K6, woods floor:** no edge woods in this view; open for a view that has them.
- **Buildings:** the farm cottage pictures in the thatch on cob style (v10), recoloured and
  placed on the lots, never drawn new: the library is the two storey cottage with its cob
  washed pale ochre; the sawmill is the low cottage turned round, its cob a dusty rose, with
  the farm's woodpile and a felled stump in its yard.
- **Deliverables:** `art-source/build/review/keyframe-village.png`, its grey copy
  (`-values`) and today's frame beside it (`-before-after`, today left). Rerun:
  `BASE_URL=... node scripts/playtest/keyframe-village.mjs <dir>`, then
  `python3 scripts/art/keyframe_village.py <dir>`.
- **Stats** (value spread, over value 0.8, over saturation 0.7): village today 0.14, 6
  percent, 10 percent; key frame 2 0.20, 23 percent, 13 percent; key frame 1 approved 0.21,
  17 percent, 26 percent (step 6 game frame 0.21, 10, 20). The lights run high because the
  wide road and the earth square are the lightest ground; the saturation runs low because
  the view has little shade (no edge woods, few trees).

| Change | System that would build it |
| --- | --- |
| Version 10 ground, path, water edges, meadow and colour v3 on the village | the `isFarmMap` gates in `art-terrain.ts` and `art-structures.ts` widened to outdoor valley maps (or a "painted ground" flag per map) |
| Earth square with a wandering outline, road narrowed to four rows | map edit in `hearthwell.json` (ground layer), painted by the existing earth and path passes |
| Lot placeholders gone, cottages on the lots | a building pass like `paintCottage`, one entry per lot (picture, tint, flip), reading the `lot-*` markers |
| Recoloured cob walls | palette swap on the cottage sheet (a tint per building), or tinted variants in `art/buildings/` |
| Tree clumps | `tree` markers in `hearthwell.json`; the village's trees drawn by the farm's tree drawing and T3 clump pools (today they do not reach the village) |
| Litter in clumps at edges | the decor placer (step 5) run on the village |
| Lamp posts, water butt, woodpiles | `markers` or `objects` placed props from the existing sheets |
| Labels, region washes and name tags hidden | already the hints setting and the shell placeholders, gone once the art is built |

**Open questions for the owner:**

1. **The square:** packed earth (this frame, recommended: it reads as a place and keeps the
   road the lightest path); grass with the road only (today's map); or a paved square
   (Stardew, from memory, not checked; new art, needs a design).
2. **The bridge:** Decided 2026-12-06 (owner): a timber bridge over unbroken water.
3. **Building variety:** every house is the farm cottage, tinted and flipped. Enough for
   the first village build (recommended), or a shape of its own for each building
   (Stardew, from memory, not checked), designed before the build.
4. **Lights:** over value 0.8 is 23 percent against 17 approved, from the wide road and the
   square. Narrow the road more and darken the earth a step, or accept a brighter village.
5. **Village trees:** the farm's tree drawing does not reach the village's world, so this
   frame places the tree pictures by hand. The build needs the village's trees drawn the
   farm's way (with the clump pools); agree that as part of the village build.

### Key frame 2: owner answers (2026-12-06)

1. The square: packed earth, as drafted.
2. The bridge: a timber bridge over unbroken water (BR1, below).
3. Building variety: a shape of its own for each building; a design list comes before the
   village build.
4. Lights: the brighter village is accepted.
5. Village trees: drawn the farm's way, as part of the village build.

### BR1 built (2026-12-06)

- **Picture:** `art-source/objects/bridge-road.png` (128 by 92, anchor bottom centre) and
  its winter sibling `bridge-road-winter.png` (snow on both rails, post caps and the deck's
  far edge), from `bridge-road-seed.py`. A clean seed, no shape pass yet (BR1b): planks
  across the road, a far rail, a near rail with posts, a beam fascia and a dark water
  shadow strip below the south edge. It spans the river's 7 tiles (112 px) plus half a tile
  of bank each side, 80 px deep like the 5 row road.
- **Sheet key:** `bridge-road-spring` (and the other seasons) in `art/buildings/buildings-<season>`,
  exported with only the buildings list, not the whole `export_glimpse.py`.
- **In the frame:** `keyframe-village.mjs` sets the crossing's 35 tiles (x 56 to 62, y 60 to
  64) back to water in the in-memory map, so the river paints unbroken, then places the
  picture with its far rail on the road's north edge (foot at y 1047), flat on the ground
  under the figures. The game's map files are unchanged; walkability is not part of BR1.
- **Look:** `art-source/build/review/br1-bridge-4x.png` (causeway left, bridge right). The
  deck reads grey-tan after the grade: the shape pass should lift its warmth.
- **Stats** (spread, over 0.8, saturation over 0.7): key frame 2 now 0.20, 19 percent, 13
  percent (was 0.20, 23, 13): the narrower paved crossing took the lights down.

### BR1b shape pass (2026-12-06)

- **Deck:** the grey `timber` ramp (the fence's weathered grey in the home palette) is
  gone. The planks are `siding` (the cottage door's warm tan) with uneven widths of 2 to 4
  px, a dark seam on under half of them, a lit edge on some, a few knots, nail dots only
  at the plank ends by the rails, a few worn dark and one or two fresh pale planks, and a
  dithered lighter band across the middle where feet go.
- **Rails and posts:** posts have a lit cap and left face and a shaded right face, and
  cast a short shade on the rail; the near post feet now end inside the beam instead of
  poking out under it. The rail faces got a few joints.
- **South edge:** the beam fascia is `bark` (lit top lip, dark foot, a few joints and
  grain flecks), over a 5 row shadow on the water (darkest at the beam, dithered at its
  lower edge, tapered at the bank ends).
- **Ends and outline:** both ends have a ragged worn lip, not a hard cut. `px.py lint`
  reports 0 outline violations on transparency or against another material on the
  spring picture (was 214 and 273). The winter picture still has the snow's seam against
  the wood (1230), as the seed had (1345); the snow is a different material on purpose.
- **Frozen:** the PNGs are the source; `bridge-road-seed.py` now refuses to overwrite
  them without `--force`. Re-exported `buildings-<season>` for the four seasons.
- **Stats** (spread, over 0.8, saturation over 0.7): key frame 2 now 0.20, 19 percent, 14
  percent (was 0.20, 19, 13). Look: `art-source/build/review/br1-bridge-4x.png` and
  `br1b-before-after-8x.png`.

### BR2 bridge variants (2026-12-06, mock)

The owner asked for a few bridge variants, at least one a stone arch. Four mock-ups, not
shipping art (no shape pass, no sheet export, no game change), made by
`scripts/art/mock_bridges.py` into `art-source/build/mock/bridge/` (git ignored), each 128
by 108 on the same crossing, the deck where `bridge-road.png` sits and the south face and
its water shade hanging below:

- **A, timber** (`bridge-a.png`): today's BR1b picture, the reference.
- **B, stone arch** (`bridge-b.png`, `bridge-b-winter.png`): one shallow arch, voussoir
  ring, dark soffit with a sliver of river light, coped parapets, buttress ends, a
  reflection-like shade on the water, a packed earth road. Winter has snow on the coping.
- **C, triple arch** (`bridge-c.png`): three small arches, rough field stone, two piers
  with cutwaters, moss at the waterline.
- **D, stone and timber** (`bridge-d.png`): stone abutments on each bank, the BR1b timber
  deck and rails between them.

In the frame: `KF_BRIDGE=a|b|c|d` (default `a`, the game's own picture) and `KF_FRAME`
(target file name) on `keyframe-village.mjs` place the mock in the page. Review:
`art-source/build/review/br2-bridges-4x.png`, `br2-bridges-1x.png` (game scale) and
`br2-stone-winter-4x.png`. The owner picks one; the pick then gets the shape pass.

### BR3 stone arch variants (2026-12-06, mock)

The owner picked B (stone arch) from BR2 and asked for variants on it, one where the road
rises too, with a photo of a rough granite humpback bridge as the shape and stonework
reference (not copied, not committed). Four pictures from `scripts/art/mock_bridges.py`
into `art-source/build/mock/bridge/` (git ignored), 128 by 124 (16 rows above B's canvas
for the crest, same foot and crossing), mock-ups only:

- **B** (`bridge-b.png`): BR2's picture, the reference.
- **B2, humpback with parapets** (`bridge-b2.png`, `bridge-b2-winter.png`): rough granite in
  three tones, a high round arch with long voussoirs, the road rising 16 px to a crest over
  mid river. The deck is lighter at the crest and shaded on the ramps, both parapet tops
  curve up toward the middle, the south face is 16 px taller there. Wing walls splay onto
  the banks; moss and ferns at the foot. Winter: snow on the coping, wing tops and road edges.
- **B3, humpback, no parapets** (`bridge-b3.png`): the same rise with a low kerb of large
  rough blocks along each edge, more open, closer to a path bridge.
- **B4, round arch, level road** (`bridge-b4.png`): a narrower, taller semicircular arch, the
  deck raised 10 px and level with a short ramp over the last 14 columns at each end, straight
  parapets, wing walls onto both banks, rougher stone and moss at the waterline.

In the frame: `KF_BRIDGE=b2|b3|b4|b2-winter` on `keyframe-village.mjs`. Review:
`art-source/build/review/br3-arches-4x.png`, `br3-arches-1x.png` (play size) and
`br3-b2-winter-4x.png`.

**Decided 2026-12-06 (owner):** B2, the humpback with parapets, is the village's middle
bridge. Walkers lift on the slopes: the sprite rises toward the crest and back down,
following the painted rise, on the bridge tiles only. Next: B2 as a seed picture, a shape
pass (the wing walls want hand work), then the key frame rerun; the lift is built with the
village build.

Open rules question (for later, not settled here): on a rising bridge the walkers would
need to read as climbing. Either the sprite lifts slightly on the ramp tiles (a small y
offset by position along the span), or the rise is painted only and walkers stay flat.

### BR4 built (2026-12-06)

- **Picture:** `art-source/objects/bridge-arch.png` (128 by 124, anchor bottom centre
  (64, 123)) and `bridge-arch-winter.png`, from `bridge-arch-seed.py`, which writes the B2
  drawing of `scripts/art/mock_bridges.py` (`humpback(2)`) as indexed pictures. A clean
  seed, still writable (the seed freezes after BR4b). Same crossing as the timber bridge.
- **Sheet key:** `bridge-arch-spring` (and the other seasons) in
  `art/buildings/buildings-<season>`, exported with only the buildings list. `bridge-road`
  stays in the sheets for other crossings.
- **In the frame:** `keyframe-village.mjs` now places `bridge-arch-spring` from the game's
  sheet by default (foot at y 1066); `KF_BRIDGE=a` is the timber bridge, the others the
  mocks. Look: `art-source/build/review/br4-arch-4x.png` (spring left, winter right) and
  the refreshed `keyframe-village*.png`.
- **Stats** (spread, over 0.8, saturation over 0.7): key frame 2 now 0.21, 21 percent, 13
  percent (was 0.20, 19, 14 with the timber bridge).
- **Rough spots for BR4b:** the wing walls are rough sloped bands and want a true splayed
  shape (they read as diagonal stripes with a hard top edge); the road deck is a paler,
  finer grit than the village road beside it, so it needs a tone and texture match at both
  ends; the near parapet's south face is a flat band of regular courses and wants more
  irregular blocks; the arch's inner dark is a flat block with a thin reflection line; ferns
  and moss are sparse single pixels; the winter snow on the deck is a flat wash.

### BR4b shape pass (2026-12-06)

- **Done by hand on the PNGs** (`bridge-arch.png`, `bridge-arch-winter.png`, scratch
  script on the indexed pictures, palette indexes only; `bridge-arch-seed.py` is now
  `FROZEN = True`):
  - Deck: repainted in the village road's own entries (track 0 to 2, with sparse brown dashes
    and pale ticks), so the road runs on at both ends with no seam; a shaded edge under each
    parapet fades out toward the end columns.
  - South face: irregular blocks of varied size and tone, a few darker weathered ones, lit
    quoins at both ends with a dark outline column where the wall ends.
  - Wing walls: three stepped lit capstones rising toward the bridge, a shaded foot at the
    bank and grass tufts below, mirrored left and right.
  - Arch inside: a lighter underside near the face fading to dark, broken ripples and a
    light patch in the water, reflections under the face.
  - Moss and fern clumps on the wings, the arch feet and the face, not single pixels.
  - Winter: the same shapes, snow on the coping and wing caps, snow banks with a shaded
    edge under each parapet, and broken wheel tracks on the deck.
- **Export:** buildings sheets only, four seasons. Look:
  `art-source/build/review/br4b-arch-4x.png` and `br4b-crossing-2x.png`.
- **Stats** (spread, over 0.8, saturation over 0.7): key frame 2 now 0.21, 22 percent, 13
  percent (BR4: 0.21, 21, 13).
- **Leftovers:** the wing steps read subtly at game scale (they are a few pixels wide next
  to the arch jamb), the arch's far-end light is broken ripples, not a distinct opening; the
  winter tracks are faint against the snow.

## K6b: a narrower wood margin round the farm (2026-12-07)

The owner, 2026-12-06: the woods round the farm read about 5 trees deep; 2 or 3 is enough.
Rulings (Claude):

- **W1 What narrows.** The band of woods the player sees on each side of the farm (the map's
  own wood cells at the border plus the drawn margin past it, `WOOD_MARGIN` in
  `src/core/edgewoods.ts`) reads 2 to 3 trees deep on screen, at the default zoom, wherever
  the camera can stand.
- **W2 Nothing placed moves.** Fields, the cottage, buildings, exits, entries, forage spots,
  stage marks and the farm's playable layout stay where they are. Wood cells inside the map
  that are cut from the woods become ordinary grass at the woods' edge (with the woods floor
  shading at the new edge, step 4), walkable unless something placed blocks them.
- **W3 No black.** Past the woods the camera shows no black and no bare map edge: if the
  camera's clamp shows more than the narrowed band, the band stays as deep as the camera
  needs (the south margin's room under the toolbar, `SOUTH_VIEW_ROWS`, is kept).
- **W4 Every farm type.** The same depth on each farm type's map; the farm type maps share
  the rule, not hand edits per map where a rule does it.

### Built: K6b narrower wood margin (2026-12-07)

What changed (`src/core/edgewoods.ts` only; no map tile was edited, so W2 and W4 hold by
rule for the farm and `farm-woodland`, which share the margin):

- `WOOD_MARGIN` left, right and top went from 6, 6, 3 to 3, 3, 3. The farm's own wood cells
  are 2 deep at the sides and the south, so the sides now read 5 cells (2 on the map, 3
  drawn) instead of 8. Top is unchanged: the cliff (4 rows of wall) plus 3 drawn rows.
- `SOUTH_VIEW_ROWS` went from 4 to 1: the camera shows 1 drawn south row plus the
  toolbar's room, instead of 4. The drawn south margin stays 12 deep so no black shows
  under the toolbar (W3).
- Depth before and after on screen at the default zoom (spring): west and east about 4 to 5
  trees to about 2 to 3; south about 5 to 6 rows of trees to about 3 to 4 (the map's own 2
  rows plus the bar room); north about 3 trees to about 2 to 3 over the cliff.

Deviations: a margin of 2 was tried first and dropped. With `PATH_END_ROWS` at 2 it leaves no
open rows, so the Forest gap and the east road would end in woods at the map edge with no
path past it (the test for path ends failed). 3 keeps one open row. The wood cells inside the
map were not cut: they are only 2 deep, so cutting them was not needed.

Review shots: `art-source/build/review/k6b-woods/` (`<edge>-before.png`, `<edge>-after.png`,
winter `-after-winter.png`), made by `scripts/playtest/farm-edges.mjs <out> <label> [season] [map]`.
In the winter shot an Orders Board dialog covers the middle (a fresh-save popup); the edge is
visible.

Follow-ups: none required. The farm-woodland map was not shot.

- **Owner look (2026-12-07):** approved ("looks great").
