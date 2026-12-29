# 120. How the seasons look

Status: settled 2026-12-03, design session with the owner. Not built. It reopens note 119 step
12.11 (the summer variant) and widens note 117's "Seasons are variants too" (2026-11-30) to
all four seasons. Open questions at the end.

## Why

The owner, 2026-12-03: summer as built (step 12.11) hardly differs from spring; it took a
while to see that the two differ at all. Stardew's seasons read at a glance. Step 12.11 moved
the grass ground 12 degrees at its base with the same values and darkened the trees 2 to 8
values, so the ground (most of the screen) barely moved and the darker trees hid what did.

## The Stardew study (2026-12-03)

The owner took the same eight spots in all four seasons from one save (method in
`docs/stardew-rules.md`, "Season screenshot method"; shots git-ignored). Measured with
`scripts/art/season_shift.py`, size and direction of the shift only, no colours taken
(ADR 0002). From the owner's screenshots, Stardew 1.6 on PC:

| | Spring | Summer | Fall | Winter |
| --- | --- | --- | --- | --- |
| Ground grass | leaf green (hue about 117) | lime: about 30 degrees yellower, saturation +10, value +11 | rust orange, near the earth's colour; green drops from about 60% of the frame to about 5% | snow over grass and earth, blue white (hue about 190, low saturation, value 85 to 95), 50 to 75% of the frame |
| Broadleaf trees and bushes | green; fruit trees in pink blossom | deep teal, unchanged, darker by contrast with the ground | crimson, maroon, orange, gold, mixed tree to tree | bare branches (new pictures); bushes frosted teal |
| Conifers | teal | teal | green, the one cool colour left | dark teal with snow on top |
| Tall grass | green, pale flecks | olive and brown seed heads | gold and brown | frosted teal |
| Weeds and flowers | white and blue flecks | new shapes (ferns), red and purple flowers | rust | mostly gone, twigs and stones stay |
| Earth and paths | ochre | ochre, a touch more saturated | redder (hue 38 to 26), a little darker | mostly under snow |
| Water | blue | a touch more cyan, lighter | bluer and greyer | dark navy, ice at the edges |
| Stone, cliffs, buildings | as is | as is | as is | snow on fences and roofs |

The lesson: every season moves the ground's main colour a long way (green, lime, rust,
white), and the ground covers most of the screen. Trees are the anchor in summer, the
colour in fall, and the shape change in winter.

## Decisions (owner, 2026-12-03)

1. **Summer: warm ground, deep trees.** The grass ground turns about 25 to 30 degrees toward
   yellow, as far as Stardew's, but only about 5 values lighter: a warm, sun-dried green, not
   lime. Trees and hedges keep spring's depth and go a touch cooler, so the contrast is the
   gap between ground and canopy. Replaces the 12.11 ruling's "trees darker".
2. **Straw only in the meadows and along path edges.** The mown lawn stays green; its sunlit
   patches go warm green, not straw. This needs the lawn zones and the meadow tone on
   separate ramps (today they share `meadow`, which is why straw blotches the whole lawn).
3. **Spring keeps its colours as built.** Spring reads through its own pictures (below).
4. **Redraw per season, as Stardew does.** A season may get its own pictures, not only a
   palette variant. This widens note 117's rule ("only shapes that change by season get
   their own pictures"); note 117 gets a pointer here when this note is settled.

## Proposal: the four seasons

The palette variants stay the base (ADR 0019): `home` (spring), `home-summer`, `home-fall`,
`home-winter`, recolouring the land ramps. On top, each season has a short list of its own
pictures. A colour only mockup of the proposal (git-ignored):
`art-source/build/review/season-mockup.png`, the spring farm recoloured by quick ramps;
it shows no new pictures, and its shaded wood floor (the floor multiply, not a palette
colour) reads too red in fall.

### Spring (as built, plus pictures)

- Colours: `home`, unchanged.
- Pictures: hawthorn blossom (white) on the hedgerows; blossom on one or two wild trees
  (blackthorn or wild cherry, a new tree type would need note 118); small white and blue
  flecks in the grass (daisy, speedwell, bluebell under the woods); fresh pale leaf tips on
  the hedges.

### Summer

- Colours: lawn hue about 25 to 30 degrees warmer and about 5 values lighter; meadows and
  path edges straw; trees, hedges and needles a touch cooler, same values as spring; water a
  touch more cyan.
- Pictures: tall meadow grass with seed heads; poppies and ox-eye daisies in the meadows;
  bracken in the woods floor; the hedge in full dark leaf.

### Fall

- Colours, old world not orange (note 117, land muted): the pasture tawny and russet, a
  step yellower than the earth so grass and bare earth still part; the earth a little redder
  and darker; oak russet and brown, beech copper (ring 2), birch clear yellow; Scots pine and
  yew stay dark, the cool notes; water greyer.
- Pictures: fallen leaves under broadleaf trees and on paths; haws and rosehips on the
  hedges (red dots, already named in note 117); bracken gone rust.

### Winter

- Colours: snow over grass, earth and paths, a cool blue white with lilac blue shade (P4);
  needles dark teal; water dark, iced at the edges; stone, bark and wood unchanged.
- Pictures (the most new art): bare oak and birch (branch outlines), bare hedges; snow caps
  on the pine and yew pads, the thatch roof, fence and wall tops, stumps and boulders; ice
  edging on ponds; trodden snow on the paths.

## What this touches (for the build, later)

- `art-source/palette/make_palette.py`: `home-summer` redone; `home-fall` and `home-winter`
  new; the lawn zones split from the meadow ramp (decision 2).
- `scripts/art/export_glimpse.py` and `src/core/artseason.ts`: fall and winter sheets, so
  every season shows the new art (today fall and winter fall back to placeholders).
- New pictures per season (the lists above), each a source in `art-source/` and a review
  sheet. The ambient keys, the woodland floor multiply and the cliff take the season too.
- Seasons swap at the morning of day 1 (as now); no gradual change inside a season.

## Rulings on the open questions (owner, 2026-12-03)

- Ruling 5: **Build order: all four seasons' colours first, then the pictures.** First the
   `home-summer` redo, `home-fall`, `home-winter` and the lawn split from the meadows, so
   every season shows the new art (as the mockup); then the pictures, season by season.
- Ruling 6: **Fall is tawny and russet**, the muted old world fall of the mockup, not Stardew's
   strong rust orange.
- Ruling 7: **Snow lies all winter** (as Stardew, from memory, unchecked; not a rule we copy, so no
   checks row). One winter look, no weather rules.
- Ruling 8: **Spring blossom on the hedgerows only** (hawthorn) and as flecks in the grass. No new
   blossom tree; note 118 unchanged.
- Ruling 9: **First pass of pictures: the must-haves only**, what colour cannot show: winter's bare
   oak, birch and hedge; snow caps on the pine and yew pads, the thatch, fence and wall tops;
   pond ice; then spring hawthorn blossom, summer seed head grass and fall leaf litter. The
   rest of the lists above (bluebells, poppies, ox-eye daisies, bracken, haws and rosehips,
   trodden snow) comes later.

## Winter pass (owner, 2026-12-03)

The owner looked at all four seasons in game after packages 4 to 12: spring, summer and fall
look good; winter still needs work. The owner asked for every known winter issue to be fixed
and left the order to Claude. Sorted by how much each one shows on a winter screen, most
first. Packages 13 onward, one item each, as `docs/agent-workflow.md`.

1. **W1, young trees bare in winter** (package 13): the sapling and bush stages of the oak
   and birch drop their leaves (twigs only, as the grown bare trees); the pine and yew young
   stages take a little snow. Seed and sprout stages stay. Opus: a full set of growth stages.
2. **W2, tall grass in winter** (package 14): no bright green on the snow. The farm's tall
   grass gets real pictures in every season, straw with snow in winter. Weeds are fine. Sonnet.
3. **W3, bare oak polish** (package 15): close together the bare oaks read as a dense grey
   brown tangle. Thinner, sparser twigs, a lighter crown haze and tidy twig ends, so each
   oak reads as one tree on the snow. Opus: art judgement on the most seen winter tree.
4. **W4, winter hedge lighter** (package 16): the bare hedge reads as a dark brown mass;
   lighter and greyer twigs, more snow showing through. Sonnet.
5. **W5, wider pond ice** (package 17): the ice is a thin rim; a wider band of ice inside
   the pond outline (`art-terrain.ts`), open dark water in the middle. Sonnet.
6. **W6, Scots pine bark stays orange** (package 18): its upper bark goes grey in winter;
   it keeps the orange (palette or picture, whichever is the cause). Sonnet.
7. **W7, yew snow inside the crown** (package 19): snow caps on the inner pads too, not only
   the dome top, as the pine. Sonnet.
8. **W8, cottage rose and wall tops** (package 20): the climbing rose shows no flowers in
   winter (bare stems); the wall top snow reads even, not patchy. Sonnet.
9. **W9, bare birch polish** (package 21): tidy the chunky twig ends, as W3. Sonnet, or Opus
   if W3 shows the method needs judgement.

Not in this pass: trodden snow on the paths and the rest of ruling 9's later lists.

## Art pass 2 build list (owner, 2026-12-03)

The owner asked for a build list and to keep building art. The winter leftovers first (the
open complaint), then ruling 9's later pictures season by season. One item a package, as
`docs/agent-workflow.md`; package numbers go on from 19.

1. **Tool: `artwide.mjs` camera and popup** (package 19): `AT=` centres the camera on the
   spot, and a flag closes the Orders Board notice on winter day 1, so agents stop making
   temporary copies. Sonnet.
2. **W6, Scots pine bark stays orange** (package 20). Sonnet.
3. **W7, yew snow inside the crown** (package 21). Sonnet.
4. **W8, cottage rose bare and patchy wall top snow** (package 22). Sonnet.
5. **Winter tall grass clump spikier** (package 23): the clump that reads as an open hand
   (`tallgrass-seed.py`). Sonnet.
6. **Snow caps on stumps and boulders** (package 24, winter list). Sonnet.
7. **Trodden snow on the paths** (package 25, winter list): a darker, greyer worn line along
   the paths. Opus if it needs terrain judgement.
8. **Haws and rosehips on the fall hedge** (package 26, fall list): red dots. Sonnet.
9. **Bracken on the woods floor** (package 27): green in spring and summer, rust in fall,
   gone in winter. Sonnet.
10. **Poppies and ox-eye daisies in the summer meadows** (package 28). Sonnet.
11. **Spring flecks: daisy, speedwell, bluebells under the woods** (package 29). Sonnet.
12. **Fresh pale leaf tips on the spring hedges** (package 30). Sonnet.

The owner's look at winter (and whether the hedge reads too pale) runs beside this list.

## Snow redo (owner, 2026-12-04)

The owner's look at fall and winter: fall good; winter still reads fake, not as snow. Why,
side by side with the Stardew winter farm: the snow was a mid grey lavender, darker than
the cottage walls; dark speckles all over read as gravel; it was flat, with no drifts or
shadows; the paths showed as grey rugs with brown dotted rims. Four mockups (git-ignored,
`art-source/build/review/snow-mock-1.png` to `-4.png`: muted warm white, near white cyan,
the roof's white, the roof's mid tone) all read poorly. The owner: use what Stardew does,
or close to it. The Stardew look below is from the owner's screenshots of 2026-12-04 and the
season set (`docs/reference/stardew/screenshots/seasons/Winter_*.png`); our own pixels,
never sampled ones (ADR 0002).

Rulings:

1. **Snow colour close to Stardew:** a pale cyan white base, near flat (no blade texture, no
   dark specks), a few sparse pale blue dots. This overrides note 117's muted land for the
   winter snow only. The `home-winter` land ramps (`lawn`, `meadow`, dirt, earth, track,
   grain) carry it.
2. **Two levels of snow:** the flat base, and raised drift fields in clean white with a wavy
   rim: a 1 to 2 px blue line with a lighter inner band. Fields are large and irregular,
   generated on open ground.
3. **Soft shadows** under trees, bushes, buildings and big objects: lilac grey ovals with a
   dithered edge.
4. **Snow covers all:** paths and untilled earth vanish under the snow; no path edging line
   in winter. Tilled soil still shows (Stardew, from the screenshots; unchecked tile by tile).
   For paths this is replaced by note 127 G9: a pale blue trodden snow track shows.
5. **Footprints** show where the player walks and fade over time (Stardew, as the owner
   recalls it; unchecked). Replaces build list item 7, trodden snow.
6. **Winter grass:** dense dark teal tufts with pale frosted lilac tips, so grass breaks up
   the bright snow (the owner likes that it keeps the snow from reading too bright). This
   is Stardew's ordinary grass in winter (`Winter_grass.png` and `Winter_yard.png` show it;
   Blue Grass is the deep saturated blue in the owner's 2026-12-04 farm shot, not this).
   Replaces W2's straw blades. Placement does not change (owner, 2026-12-04): where grass
   grows in fall, the same grass stays in winter, only its look changes. How much grass
   shows is up to the player; Stardew's dense carpets come from a farm grown for fodder.
7. **Bare trees redrawn bolder:** fewer, thicker branches reaching up, snow lining the top
   of every branch, warm pink brown bark lit on one side; not the fine lacy twig haze of
   packages 4, 5 and 13. Conifers carry heavy snow on every tier, not thin caps. From the
   owner's 2026-12-04 screenshot of Stardew winter trees.
8. **Small snow details:** footprint dents and small snow clumps on open snow.
9. **Night on the outer rim** (bug): the dusk wash covered only the camera bounds, so the
   edge tree rim past them stayed in daylight on a wide screen. Fixed in `FarmScene.ts`:
   the wash covers the whole map and a margin.

Build order, one package each (numbers go on from 31): snow colour and flat base with no
path edging (31, Opus: the look of a whole season); drift fields (32); shadows (33); winter
grass (34); bare oak and birch redraw (35, Opus); conifer snow (36); footprints (37); small
details (38).

## Built

- Package 1, lawn split (2026-12-03): a new land ramp `lawn` (letter `l`, palette
  indices 198 to 205, appended after `needle`) in `art-source/palette/make_palette.py`,
  with the same colours as `meadow` in `home` and `home-summer` for now (the base entry is
  one degree off in hue only, so px.py's RGB to index mapping stays unique). Moved onto
  `lawn`: the grass ground pieces (rules `recolour.grass`, turf to lawn), the zone rows
  base, shade and sunlit (rules `zones`), and the lip and contact steps for it. Still on
  `meadow`: the meadow tone row (`ground-zones-<season>-meadow`, now stepped on the
  `meadow` ramp itself), the meadow stamps. The path edging draws on no ramp of its own,
  so nothing moved there (the rules' bank contact and lip steps gained a `lawn` key beside `meadow`). Spring and summer re-export to the same pixels. The next
  package sets the seasons' own `lawn` and `meadow` colours.
- Package 2, four season palettes (2026-12-03): `home-summer` redone and `home-fall` and
  `home-winter` added in `art-source/palette/make_palette.py` (land ramps only, core ramps
  never overridden); `scripts/art/export_glimpse.py` writes every sheet in all four seasons;
  `src/core/artseason.ts` `GLIMPSE_SEASONS` holds all four, so no season falls back to the
  placeholders (every gate goes through `hasGlimpseArt`). Hue, saturation, value per ramp,
  in brief (the file has them in full):
  - Spring: as built. `meadow` takes each hue 1 degree warmer (2 at step 1) than `lawn`, only
    so every entry keeps its own colour, and package 1's shared colour exemption is gone.
    Spring sheets that hold meadow steps re-export a hair off; nothing visible.
  - Summer: `lawn` base hue 96 to 72, values about 5 up (base 61), saturation a few points
    under spring's, sunlit steps hue 68 to 56 (warm green, not straw); `meadow` straw from
    step 2 up (hue 58 to 40, saturation 50 to 26), so the meadow tone row and tufts read
    straw while the lawn stays green; leaf, emerald, needle about 5 degrees cooler at
    spring's values (12.11's darker trees gone); water about 8 degrees more cyan, a value
    up; shoal with it; track and grain as 12.11.
  - Fall: `lawn` tawny (base hue 40, saturation 46, value 58); `meadow` paler bleached tawny;
    field earth redder and darker (dirt hue 10 to 32, bulk value 50; earth hue 23 to 25),
    path and pebbles redder; soil 4 (the lip) to value 44 to stay under the earth; leaf
    russet and brown (hue 350 to 44, saturation 44 to 64); emerald dull gold; needle a
    little darker, the cool note; water and shoal greyer.
  - Winter: `lawn`, `meadow`, dirt, earth, track and grain snow, blue white (hue 196 to 214
    in the light) with lilac blue shade (hue up to 236), the dark lawn steps lifted to value
    46 so the blade texture reads as a soft sparkle, not specks; meadow a touch lighter;
    needle dark teal (values 10 to 60); water dark navy, light steps pale as ice; shoal
    pale ice. Stone, bark, wood, thatch, limewash, soil and crops unchanged.
  - Winter leaf choice: dry dead brown, dark and grey (leaf hue 10 to 40, saturation 24 to
    36, values 14 to 68; emerald a dull tan), the oak and beech leaves that hang on
    through winter. Frosted white (the mockup's) turned the canopies into white blobs on
    the snow; dead brown reads as winter and keeps the trees standing out until the bare
    trees (package 5).
  - Judgement calls: fall's first try (the mockup's earth) left pasture and field earth the
    same tawny, so the earth went darker and redder than the mockup and the pasture a step
    lighter and yellower. Summer's first try read lime at the sunlit steps; saturation came
    down 4 to 6 points there. Winter's first try showed the grass texture as dark specks.
  - Limits: oak, birch and the hedges share `leaf`, so fall cannot make birch clear yellow
    and oak russet by palette alone; birch reads paler and more golden only because it
    sits on the lighter steps. Fall's tilled soil stays as spring (dark brown). Winter: the
    wildflower clumps (core ramps) and the bright green weed tufts still show in the snow;
    the path's edging still draws its brown line on the snow; path and lawn snow part only
    by that line (trodden snow is a later picture).
  - For package 3: the woodland floor multiply reads dark teal over the winter snow and
    dark olive over the fall pasture, both well off; the cliff was not in these views.
  - Review: `art-source/build/review/seasons-p2.png` (git-ignored), the seven step 12.11
    views (yard, a meadow, the hedge gap, beds, south bed, pond, yard at zoom 1) in the four
    seasons side by side, from `LOOK_SEASONS=1 node scripts/playtest/look-grass.mjs` (it
    closes the orders board a season's first morning may open).
- Package 3, season floor, cliff and ambient (2026-12-03): the woodland floor multiply is
  per season, `src/core/floorshade.ts` (`floorShade(season)`, unit test
  `tests/floorshade.test.ts`), used by the edge woods and the cliff's top band. Spring and
  summer `rgb(92, 104, 96)` (summer kept); fall `rgb(104, 104, 108)` (near neutral, so the
  tawny pasture goes dark brown, not olive or red); winter `rgb(172, 180, 212)` (lilac blue
  shade over the snow; a first try at `rgb(150, 160, 204)` read too saturated blue).
  - Cliff: `art-cliff.ts` already draws the season's pieces (`cliffKey(p, env.season)`) and
    the stone stays as is; the four season look shot showed nothing wrong, so only its floor
    band took the new shade.
  - Ambient: `AmbientSources` gained `season`; the bird, smoke and lit pane keys go through
    `glimpseKey` for it (the sheets `ambient-<season>` already load with the others). The
    ambient already ran in all four seasons (the ground painter sets sources whenever the
    glimpse art draws). Judgement call: butterflies in spring and summer only (none in fall
    or winter); the bird and the chimney smoke in all seasons.
  - Winter wildflowers: the meadow flower stamps are skipped in winter in the ground
    painter (the grass tufts stay); weed objects untouched (gameplay).
  - Look script: `LOOK_SEASONS=1 LOOK_P3=1 node scripts/playtest/look-grass.mjs` shoots west
    woods, cliff, meadow and yard.
  - Review: `art-source/build/review/seasons-p3.png` (git-ignored).
- Package 4, bare winter oak (2026-12-03): the first winter picture (ruling 9).
  - Mechanism: `scripts/art/export_glimpse.py` reads every source through `source()`; a
    source `X.png` with a sibling `X-<season>.png` gives that season's sheets the sibling,
    the other seasons keep `X.png` recoloured. A tree's sibling brings its own gust layers
    (`X-<season>-wood.png`, `X-<season>-mass.png`). Later pictures are new files only;
    spring, summer and fall sheets stayed byte identical.
  - Picture: `art-source/objects/oak-winter.png` (48 by 72, anchor 24, 71, as the oak),
    seeded by `objects/oak-winter-seed.py`: the drawn limbs of `oak-wood.png` kept,
    branches grown from their ends into the oak's crown outline (space colonisation, rim
    points so the twigs reach the outline), then a second, finer growth (many points,
    densest at the rim) so 1 px twigs branch on into a lacy dome filling the leafy oak's
    outline. A twig leaves its branch at 50 degrees at most, so no square spurs. Bark ramp
    only: main limbs two pixels lit left (B4 over B2), twigs B3 to B2, tips B1 for a dark
    lacy fringe, and a faint haze of single B3 to B5 pixels between the twigs so the
    crown has mass at 1x. 22 dead leaf pixels on the `leaf` ramp hang on, sparse.
  - Gust: the mass map is the thin twigs, the haze and the leaves, so only the outer
    twigs bend; the wood layer is the rest (the limbs stay still, no doubled limbs).
  - Judgement calls: generated, not hand drawn; one polish pass after review (the first
    pass read as a dead tree: too sparse, square stubs). No outline on the twigs (the
    drawn limbs have none either).
  - Review: `art-source/build/review/bare-oak.png` (git-ignored): spring oak, dead leaf
    oak, bare oak at 4x on snow, and a winter crop of the farm woods in game.
- Package 5, bare winter birch (2026-12-03): the second winter picture (ruling 9).
  - Picture: `art-source/objects/birch-winter.png` (36 by 80, the anchor of `birch.png`) with
    `-wood` and `-mass`, seeded by `objects/birch-winter-seed.py`, the oak's method adapted:
    the white trunk and drawn limbs stay as drawn; fine 1 px twigs grow from the limb ends
    into the leafy birch's crown outline, with a downward pull so the tips droop (silver
    birch). Twigs leave at 50 degrees at most; bark ramp only (B3 to B2, tips B1) and a
    faint haze of single pixels. No dead leaves.
  - Gust: the mass map is the twigs and the haze; the wood layer is the rest.
  - Judgement calls: generated; one fill pass after review (the first was too sparse).
  - Review: `art-source/build/review/bare-birch.png` and `bare-birch-game.png` (git-ignored).
- Package 6, bare winter hedge (2026-12-03): the third winter picture (ruling 9).
  - Pictures: `art-source/objects/hedgerow-winter.png`, `hedgerow-v2-winter.png`,
    `hedgerow-end-l-winter.png` and `hedgerow-end-r-winter.png` (16 by 32, the silhouette
    of the leafy pieces), seeded by `objects/hedgerow-winter-seed.py`. The leafy hedge's
    form is kept: its outline on bark B0, rounded lobes and end corners, light-top and
    dark-base shading (each leaf step maps to a bark step). Twig strokes carry the lit
    grey-brown (B3, B4, leaf 4 and 5) on each lobe's upper side; gaps and base are dark
    (B0, B1). A 1 to 2 px snow dusting (lawn ramp) on the lobe tops; three dead leaves.
  - Seams: the twig field is one strip with period 32 columns (a is columns 0 to 15, b is 16
    to 31), so a-b-a-b tiles unbroken; the left end takes 16 to 31, the right end 0 to 15.
  - Mass: the game does not read the `hedgerow-mass` layers (only trees have gust layers),
    so there are no `-mass` siblings. Only `boundary-winter.png` changed in `art/`.
  - Judgement calls: generated; rebuilt once after review: the first version (a uniform
    dark tangle with vertical stems) read as an earth bank, so the second follows the leafy
    form per lobe. Snow on hedge tops is in keeping with ruling 9.
  - Review: `art-source/build/review/bare-hedge.png` and `bare-hedge-game.png` (git-ignored).
- Package 7, snow on the pine and yew (2026-12-03): the fourth winter picture (ruling 9).
  - Pictures: `art-source/objects/pine-winter.png` (48 by 80) and `yew-winter.png` (48 by
    64), anchors as the originals, with `-wood` (the original's) and `-mass` siblings, seeded
    by `objects/conifer-winter-seed.py` from the spring pictures. The needle pads stay as
    drawn; each pad top (a chain of top pixels, its upper envelope, so snow bridges the
    notches between clumps) carries a lawn ramp cap: lawn 7 on top, lawn 5, a lawn 3 shade,
    1 to 3 px, thickest mid pad, 1 px on clump flanks, and a dark needle line under it. The
    thickest middles rise 1 px above the pad; cap ends and lone spikes keep the outline.
    Lower pads carry less. The mass map gains the snow pixels added above the pads.
  - Judgement calls: generated; the yew, one rounded crown, gets a cap on its dome only (no
    snow flecks inside, they read as noise). Only the winter tree sheets changed in `art/`.
  - Review: `art-source/build/review/snow-conifers.png` and `snow-conifers-game.png`
    (git-ignored).

- Package 8, snow on the thatch, fence and wall tops (2026-12-03): the fifth winter picture (ruling 9).
  - Pictures: winter siblings `cottage-winter.png`, `fence-post-winter.png`, `-v2`,
    `fence-rail-winter.png` and the six `drystone-wall*-winter.png`, seeded by
    `objects/snow-caps-winter-seed.py`. Cottage: a lawn ramp blanket on the main roof with a
    ragged lower edge and a clean white ridge (outline above kept), shaded lawn 5 and lawn 3
    toward the right (shadow) side; a broken lip of snow at the eaves over a dark thatch line,
    a few gaps, small caps on the porch roof and chimney. Only thatch pixels change, so
    `cottage-lit.png` still lines up. Posts 1 to 2 px caps, rails a 1 px line, walls a 1 to 3
    px cap on the top stones (1 px at the edge columns so they tile; the side pieces snow
    their lit stone pixels per pixel).
  - Judgement calls: generated; the hedge pieces are untouched. Only the winter buildings and
    boundary sheets changed in `art/`.
  - Review: `art-source/build/review/snow-caps.png` and `snow-caps-game.png` (git-ignored).

- Package 9, pond ice (2026-12-03): the sixth winter picture (ruling 9).
  - Picture: the winter water sibling `art-source/terrain/water-spring-winter.png` (and its
    names file), seeded by `terrain/water-winter-seed.py` from `water-spring.png`. In each
    dual grid piece a band of ice 2 or 3 px wide lies past the bank's dark outline (the edge
    pieces hold only 4 px of water there, and must still meet open water), wavy on the open
    side, water 6 body with a water 7 rim and a few water 5 cracks; the open middle stays
    water 3. Floes (3 by 2 px) sit in open water in full-v4 to full-v6. The wave is zero at
    each piece's ends and the distance to the bank is taken on the edge padded piece, so
    pieces still join (checked on every pair that joined in spring). The lip sheet reads the
    same source and was re-exported.
  - Lily pads: none in winter (`padsFloat` in `src/core/lilypads.ts`, used in
    `art-terrain.ts`); the spring sheet's lily stamp pixels are painted over in the sibling.
  - Judgement calls: generated; floes only in the full variants, since the edge pieces have
    no water past the band. Only the winter water ground and lip sheets changed in `art/`.
  - Review: `art-source/build/review/pond-ice.png` and `pond-ice-game.png` (git-ignored).
- Package 10, spring hawthorn blossom (2026-12-03): the hedgerow blossom (ruling 8, ruling 9).
  - Pictures: `art-source/objects/hedgerow-spring.png`, `hedgerow-v2-spring.png`,
    `hedgerow-end-l-spring.png` and `hedgerow-end-r-spring.png` (16 by 32), seeded by
    `objects/hedgerow-spring-seed.py` from the leafy pieces, which stay the summer and fall art.
    Clusters of 2 to 4 px in the linen ramp (core 4, cream 3, pale pink-white 2, shaded
    underside 1), densest on the lit upper half of each lobe and thin below, about a third of
    the lit leaf surface; a few fresh pale leaf tips (leaf 5, 6) on the top edge. The outline
    (leaf 0) is never covered.
  - Seams: one periodic 32 column strip as the winter hedge, so a-b-a-b tiles and clusters
    cross the piece edges. `export_glimpse.py` `source()` already picks `-spring` siblings.
    Only `art/objects/boundary-spring.png` changed in `art/`.
  - Review: `art-source/build/review/hawthorn.png` and `hawthorn-game.png` (git-ignored).
- Package 11, summer seed heads (2026-12-03): seed head grass in the summer meadows (ruling 9).
  - Pictures: `art-source/stamps/tuft-a-summer.png` to `tuft-d-summer.png`, written by
    `stamps/meadow-summer-seed.py` from the spring tufts, which stay the other seasons' art.
    Each has 2 to 4 one pixel stems rising 3 to 5 px above its blades, some leaning, ending in
    oat heads (2 by 3), foxtail heads (1 by 2) and nodding heads, on the `meadow` ramp (light
    left, darker step on the shaded side). Flower stamps unchanged.
  - Cells: the summer tufts are 2 to 5 px taller (grown upward, same width). Stamps are placed
    by their top left, so the painter lifts a summer tuft by the rows it grew (`tuftLift` in
    `src/core/meadows.ts`, applied in `art-terrain.ts`), and its base stays where the spring
    tuft's is; the placement grid and the grass check are unchanged. Only
    `art/ground/ground-meadow-summer.png` and `.json` changed in `art/`.
  - Review: `art-source/build/review/seed-heads.png` and `seed-heads-game.png` (git-ignored).
- Package 12, fall leaf litter (2026-12-03): fallen leaves in fall (ruling 9).
  - Pictures: `art-source/stamps/litter-a.png` to `litter-f.png`, drawn as letter grids by
    `stamps/litter-seed.py`: single leaves of 1 to 2 px and drifts of 3 to 4 px on the
    `leaf` ramp (russet and brown in `home-fall`), a darker `leaf` step under each for its
    shadow; `litter-e` and `litter-f` are birch leaves on the light `leaf` and `emerald`
    steps (dull gold). Exported for fall only, as `art/ground/ground-litter-fall`; no other
    sheet changed.
  - Placement: `leafLitter` in `src/core/litter.ts`, seeded by the map id, none but in fall.
    One try per 5 px square, kept with a chance of 1 at an oak or birch trunk falling to 0 at
    1.5 tiles (gold stamps under a birch), none under the pine or yew, and 2.5 percent on a
    path tile; on grass, path and bare earth, off objects and the farmland. Even on all
    sides: the wind blows both ways, so there is no downwind side.
  - Drawing: baked into the ground after the path edges (`paintLitter` in `art-terrain.ts`),
    under the meadow chunks, trees and objects; it does not sway. Trees come from the map's
    tree markers (grown, stage 5), not the live farm state: a tree felled since keeps its
    leaves on the ground, and one grown since drops none until the ground is next painted.
  - Review: `art-source/build/review/leaf-litter.png` and `leaf-litter-game.png` (git-ignored).
- Package 13, young trees in winter (2026-12-03): W1 of the winter pass.
  - Pictures: winter siblings for the sapling and bush stages,
    `art-source/objects/young-<tree>-<look>-winter.png` for the oak, birch, pine and yew, same
    size and bottom centre anchor as the spring pictures. Seed and sprout stages unchanged.
  - Method: seeded by `objects/young-trees-winter-seed.py`. Oak and birch as packages 4 and
    5: the drawn trunk below the canopy stays; a leader and limbs grow from its top into the
    leafy canopy's outline by space colonisation, then fine 1 px twigs fill it (50 degrees at
    most off their branch), bark ramp B3 to B2, tips B1, a faint haze of single pixels. The
    leader is lit on the left (two pixels on the bush); the birch's leader and limbs stay
    white (limewash) and its twigs droop; the oak keeps two or three dead leaves. Pine and
    yew as package 7 but thinner: lawn 7 in the sky above each pad top, a lilac shade on the
    outline row (lawn 5 then lawn 3 on a thick middle), a dark needle line under it; the yew
    takes snow on its dome only.
  - Judgement calls: generated; one fix after review: the first conifer caps (lawn 7 on the
    outline only) vanished on the snow, so the cap now carries a shaded row. Young trees have
    no gust layers, so no `-wood` or `-mass` siblings. Only `art/trees/young-winter.png`
    changed in `art/`.
  - Review: `art-source/build/review/young-winter.png` and `young-winter-game.png`
    (git-ignored).
- Package 14, tall grass (2026-12-03): W2 of the winter pass.
  - Pictures: `art-source/objects/tallgrass-a..c.png` (16 by 16, bottom centre anchor), a fan of
    one pixel blades, taller and denser than a meadow tuft, on the meadow ramp so each season's
    palette recolours them; `tallgrass-a..c-winter.png` on the leaf ramp's straw and tawny steps
    (the meadow ramp is snow white in winter) with lawn snow on the bent tips and at the base.
    All written by `objects/tallgrass-seed.py` (fixed seeds).
  - Export and drawing: `grass-<season>-a..c` in the CLUTTER list; `grassLookKey` in
    `src/core/clutterlook.ts` (same pick as the weeds) with a unit test; `farm-draw.ts` draws it
    where `GRASS_KEY` was, by the `clutterLooks` season, falling back to `GRASS_KEY`. The touch
    registration (`g:`, rustle) is unchanged.
  - `art/`: only the four `objects-<season>` sheets changed.
  - Judgement calls: two fixes after review (the first blades were a solid claw, then too pale
    on the spring ground); no nudge offset on grass, unlike weeds.
  - Review: `art-source/build/review/tallgrass.png` and `tallgrass-game.png` (git-ignored).
- Package 15, bare oak polish (2026-12-03): W3 of the winter pass.
  - Method (`objects/oak-winter-seed.py`): the fine growth has fewer points (260 and 170 at
    the rim, from 500 and 260) and a wider kill distance, so fewer twigs; fine twigs B3 with
    B4 tips (were B2 with a dark B1 fringe); stair corners and 2 by 2 blobs in the twigs
    drop a pixel, so twig ends are one pixel lines; the haze is a third as dense, on B4 and
    B5. Flat limb tops inside the crown carry snow: a lawn 4 row, lawn 7 above it mid run.
    Limbs and trunk unchanged; the snow sits in the wood layer, the mass is the twigs, haze
    and leaves as before. Canvas and anchor unchanged.
  - `art/`: only `trees/trees-winter.png` and `trees/trees-parts-winter.png` changed.
  - Judgement calls: one fix after review: the first snow (lawn 7 alone) vanished on the
    snow ground, and the first thinning left the crown a little bare, so a few more twigs.
  - Review: `art-source/build/review/bare-oak-v2.png` (old, new, wood, mass, three new oaks
    overlapping, 4x on snow) and `bare-oak-v2-game.png` (farm woods before and after)
    (git-ignored).

- Package 16, bare birch polish (2026-12-03): W9 of the winter pass, moved up after W3.
  - Method (`objects/birch-winter-seed.py`): as the oak's package 15. Half the growth points
    (320 and 130 at the rim, from 640 and 260) and a kill distance of 1.8 (was 1.2); twigs B3
    (sometimes B2) with B4 tips (were B2 and B3 with B1 tips); the oak's tidy pass (no stair
    corners or 2 by 2 blobs, one pixel twigs still touching diagonally); a haze a third as
    dense, on B4 and B5. No limb snow: the limbs are white limewash, snow would not separate
    them. White bark, drooping twigs, canvas (36 by 80), anchor and the wood and mass layer
    split unchanged.
  - `art/`: only `trees/trees-winter.png` and `trees/trees-parts-winter.png` changed.
  - Judgement calls: no rerun needed; the twigs stay a moderate step darker than the bark.
  - Review: `art-source/build/review/bare-birch-v2.png` (old, new, three overlapping, 4x on
    snow) and `bare-birch-v2-game.png` (farm woods before and after) (git-ignored).

- Package 17, lighter winter hedge (2026-12-03): W4 of the winter pass.
  - Method (`objects/hedgerow-winter-seed.py`): the lobes are open twig work, not a solid
    fill. Twig strokes and a sparse fill (30 percent) use the cool grey-brown, leaf 3 to 5,
    with the ground showing between them; the lobed outline is B2 and B3 with a few gaps; a
    dense dark base band (B1, B2, the lowest five rows) and four 1 px stems (B1, B2) keep
    the weight; no 2 by 2 blobs in the twigs (the oak's tidy idea); snow on the lobe tops
    is 2 px deep on most lobes (was 1 to 2). About 70 percent of the old pixels remain, and
    the old mass was B0 to B3 throughout.
  - Seams: unchanged method (period 32 strip, all fields wrap), so a-b-a-b and the ends join.
  - `art/`: only `objects/boundary-winter.png` changed.
  - Judgement calls: one fix after review: the first version (a third of the fill, 2 px wide
    stems) read as a ghostly fence with posts, so more fill, 1 px stems and a firmer
    outline. The snow on top is faint on the blue shade ground; not raised further.
  - Rerun (coordinator, one round): the first version read as a ghostly speckled column in
    game, so the fill is 47 percent, the outline is firm B2 with almost no gaps, and the lobe
    tops carry white (lawn 7) over a lawn 5 row, sometimes a lawn 4 under that.
  - Review: `art-source/build/review/bare-hedge-v2.png` (first and rerun versions, a run of
    five pieces, 4x) and `bare-hedge-v2-game.png` (east edge hedge, first version and rerun) (git-ignored).
- Package 18, wider pond ice (2026-12-03): W5 of the winter pass.
  - Built: `src/core/pondice.ts` (`pondIce`, pure, unit tested in `tests/pondice.test.ts`) turns
    a pond's smoothed outline mask (`PondShape.inside`) into a wide ice shelf; `paintPondIce` in
    `art-terrain.ts` bakes it over the water after the edge pieces, in winter only. `distance`
    in `pondshape.ts` is now exported (uncapped use).
  - Shelf: from 8 px inside the outline (past the edge piece's own ice rows) to about 17 px
    (a tile from the bank), the inner edge wavy by two value noises (swing 7 px), rim of water
    7 on the open side, body water 6 with pale flecks and 2 px water 5 cracks. Colours are read
    from the edge piece's ice rows, so the shelf joins the band in the piece.
  - Small ponds freeze over; a pond whose deepest point is 22 px or more from the bank keeps an
    open core of 3 px. Glints are not drawn on water tiles that touch land in winter. Fish and
    gameplay are unchanged.
  - Review: `art-source/build/review/pond-ice-v2-game.png` (before left, after right; the big
    farm pond above, the small pond below) (git-ignored).
- Package 19, artwide camera and popup (2026-12-03): `scripts/playtest/artwide.mjs` now centres
  the camera on `AT=x,y` and on every `SPOTS=` tile (it stops following the player first).
  The Orders Board notice is marked read before the scene restarts, so it no longer covers
  winter day 1 shots; `NOTICE=1` leaves it to open. No change under `src/`.
- Package 20, pine bark and yew snow (2026-12-03): W6 and W7 in `objects/conifer-winter-seed.py`.
  - W6 cause: no ramp or palette fault. The pine's limbs are on `roof` and `bark`, which
    `home-winter` does not override, and the winter sheet's trunk and limb pixels are
    identical in colour to spring (checked in `art/trees/trees-parts-*` and in game: 189,
    136, 106). The only change was the old limb snow pass, 4 lilac dabs on the limbs, which
    read as grey. Fix: that pass is removed, so the pine's bark is pure orange in winter.
  - W7: the yew's inner pads, found as a light needle under a darker one (6 or more columns),
    take a 1 px cap, 2 px mid-run on the longest edges; 20 percent of edges skipped, none
    short, no flecks. Mass map unchanged (the caps sit on existing pixels). Spring to fall
    sheets are unchanged; the winter tree sheets were re-exported.
  - Review: `art-source/build/review/pine-yew-w6w7.png` (git-ignored).
- Package 21, cottage rose and wall top snow (2026-12-03): W8, both parts, in
  `objects/snow-caps-winter-seed.py`.
  - Rose: the leaf and cloth pixels in the rose's box (x 38 to 56, y 43 to 64) take the wall
    behind them; the drawn bark stems stay, a thin bark stem follows the rose's centre line,
    a few twigs branch off, two dark hips. `cottage-lit.png` is a separate 4 by 8 lamp sprite,
    so it is unaffected.
  - Walls: the cap is 0 to 3 px from seeded smooth noise per piece, with bare stretches; edge
    columns stay 1 px so pieces tile; steep columns are at most 1 px. The side pieces are
    unchanged. Spring to fall sheets unchanged.
  - Review: `art-source/build/review/w8-rose-walls.png` (git-ignored).
- Package 22, spikier winter tall grass (2026-12-03): the winter clumps read as an open hand
  (clump c worst: a few thick splayed fingers; a and b a fan of blobs).
  - `tallgrass-seed.py` has a separate winter drawing: 14 to 17 one pixel blades from a tight base
    (about 3 px), heights varied 5 to 15, straight leans with noise, and a pixel that would touch
    a neighbour sideways above the base is skipped, so blades stay thin and tips are single pixels.
    Same straw and tawny leaf steps, lone lawn snow pixel on tips, snow at the base. Seeds kept.
  - Spring to fall clumps unchanged (no such flaw); only `objects-winter.png` changed in `art/`.
  - Review: `art-source/build/review/tallgrass-winter-v2.png` (git-ignored).

- Package 23, snow on stumps and boulders (2026-12-03): winter caps on the stumps and rocks (ruling 9).
  - Pictures: winter siblings of `stump`, `stump-large`, the four `stump-felled*`, `log-hollow`,
    `boulder`, `boulder-big-a`, `-b`, `rock`, `standing-stone` and `stone-a..d`, written by
    `objects/snow-caps-winter-seed.py` (`rock_cap`). The top envelope (and a stump's cut face)
    gets 1 to 3 rows of lawn 7, 5, 3 under the kept outline, thickest mid top, 1 px at the ends
    and steep edges, ragged, one step darker on the right third.
  - Judgement calls: pebbles get a 1 px fleck on the top centre (barely visible); branches
    untouched; no object here has a lit or gust layer. Only `objects-winter.png` changed in `art/`.
  - Review: `art-source/build/review/snow-stumps-rocks.png` and `-game.png` (git-ignored).
- Package 24, haws and rosehips (2026-12-03): the fall hedgerow berries (note 117, life saturated).
  - Pictures: `art-source/objects/hedgerow-fall.png`, `hedgerow-v2-fall.png`,
    `hedgerow-end-l-fall.png` and `hedgerow-end-r-fall.png` (16 by 32), seeded by
    `objects/hedgerow-fall-seed.py` from the leafy pieces. Haws: dark red clusters of 1 to 3 px
    (cloth 2, a cloth 3 top on some); rosehips: 2 px orange red ovals (cloth 4, cloth 5
    highlight, cloth 2 base on some). Cloth is the saturated red ramp, not overridden by `home-fall`.
  - About 14 berry px a piece (a tenth to a fifth of the spring blossom), more toward the outer
    edges, never on the outline; same periodic 32 column strip seam rule as package 10.
    `export_glimpse.py` `source()` already picks `-fall` siblings. Only `art/objects/boundary-fall.png` changed.
  - Review: `art-source/build/review/haws-rosehips.png` (git-ignored).
- Package 31, snow colour and flat base, snow covers all (2026-12-04): rulings 1 and 4 of the snow redo.
  - Colour (`make_palette.py`, `home-winter`, HSV): lawn 3, the base, 188/8/96 (a pale cyan white,
    rgb 225 242 245, lighter than the limewash walls); lawn 2 192/10/94 (the tone zones' shade, a
    breath bluer, so the zones stay near flat); lawn 1 200/16/90 (the pale sky blue dots); lawn 0
    214/22/76 (soft shadow); lawn 4 to 7 toward white. Meadow the same snow, its floor tone
    (meadow 2) a hair lighter; earth, track and grain the base snow; dirt (pond bank) soft blue steps.
  - Flat base: a winter sibling `terrain/grass-spring-winter.png` (seeded by
    `terrain/grass-winter-seed.py`): every turf pixel the base step, about one pixel in 150 a
    lawn 1 dot (single or a pair), off the piece borders. Chosen over flattening the ramp alone,
    so the ramp keeps real steps for the snow caps on trees, roofs and rocks.
  - Snow covers all: `snowCoversGround` (`src/core/artseason.ts`); in winter `art-terrain.ts`
    lays the snow pieces over path and field earth too and skips the path edging, so no path,
    rim or lip shows. Tilled soil unchanged. Spring to fall sheets and code paths unchanged.
  - Review: `art-source/build/review/snow-base.png` (git-ignored; before left, after right).
- Package 32, snow drift fields (2026-12-04): ruling 2 of the snow redo (reworked once after review).
  - Placement: `src/core/drifts.ts` `snowDrifts`, winter only, seeded by the map id. Two octaves of
    value noise (64 px lobes, 10 px wobble) thresholded at the quantile giving 38 percent of the
    open ground (`DRIFTS.cover`), kept 3 px from any non snow tile (water) so a field closes with a
    rim on open ground, then two 3x3 majority passes for a smooth coastline. A field may run up to
    an object (wall, trunk) without a rim. Drawn on grass, path and earth tiles off the objects
    layer (`paintDrifts` in `art-terrain.ts`, after the litter, before trees and objects). The soil
    layer is no longer excluded (it is the whole farmable area; tilled beds are live and draw over).
  - Colours (HSV): outer rim 1 px mid blue 198/35/82 (outside the field), second rim px lighter blue
    200/18/90 (the field's edge pixel), 1 px white band lawn 7, field lawn 6. No palette change.
  - Package 32b: the straight edges came from the tile shaped dilation. Fields now stay 2 px off any
    non drawn cell (objects included) and the noise is pulled down softly by a 16 px box blur of those
    cells, so the edge near walls and water is a noise contour with its rim. Review: `snow-drifts.png`.
  - Since 2026-12-29 (note 147 R7) the blue rim is gone: a pale broken shade at the foot instead, and rounder sides. Numbers: `DRIFTS`.
- Package 33, winter shadows (2026-12-04): ruling 3 of the snow redo.
  - Colour: opaque lilac grey rgb 158 158 194 (`WINTER_SHADOW`, `src/core/shadow.ts`), a 2 px checker band
    at the rim. Spring to fall keep the old near black shadows; only winter takes the new path.
  - Shape (pure, tested in `tests/winterShadow.test.ts`): trees and young trees get an oval 70 percent of
    the crown's width and a third as high (`crownShadowSize`), drawn by `footShadowKey`; the cottage,
    water butt, woodpile, bin, mailbox, stumps, boulders and logs get a base oval, foot width plus 8 px,
    at most 10 px high (`baseShadowSize`, `footShadow`). Both draw through `ensureWinterOval`.
  - Woods floor multiply winter `rgb(172, 180, 212)` to `rgb(205, 212, 235)`: shaded snow, no grey band.
  - Review: `art-source/build/review/snow-shadows.png` (git-ignored). Hedges not found as a separate
    drawn object in the shadow call sites, so not separately handled.
- Package 34, winter grass teal with frost (2026-12-04): ruling 6 of the snow redo.
  - Tall grass: `tallgrass-a..c-winter.png` redrawn by `objects/tallgrass-seed.py` (`draw_winter`): a
    full rounded clump of packed one pixel blades, body dark to mid teal (`needle` 1 to 5, base
    rows 1 and 2), the upper third frosted lilac (`lawn` 1 and 0, a lawn 3 tip pixel here and
    there). Replaces the straw blades of packages 14 and 23. Spring, summer and fall untouched.
  - Meadow tufts: new winter siblings `stamps/tuft-a..d-winter.png` (`stamps/tuft-winter-seed.py`),
    same size and shape as the spring tufts, same teal and frost scheme, found by `source()`.
  - No new colours: the needle and lawn ramps carry it. `ground-meadow-winter.png` and
    `objects-winter.png` re-exported. Review sheet `art-source/build/review/winter-grass.png`.
- Package 35, bare oak and birch redraw (2026-12-04): ruling 7 of the snow redo.
  - Method: a shared module `objects/bare_tree.py` replaces the space colonisation and twig
    haze of packages 4, 5, 15 and 16. Each branch walks from its start in half pixel steps,
    bending a little (at most 16 degrees off its start), forks a share of the way to the crown
    edge into two children turned towards the sky, and the last level runs on to the leafy
    tree's crown outline, so the bare tree keeps its size. No fork closer than 3 px to the edge
    (no stars of stubs); stair corners and 2 by 2 blobs in one pixel branches are tidied.
  - Oak (`objects/oak-winter-seed.py`): the drawn trunk and limbs of `oak-wood.png` stay; six
    hand set starts at the limb ends fork twice, 3 or 2 px tapering to 1 px tips. Three dead
    leaves hang on. Birch (`objects/birch-winter-seed.py`): the white trunk and limbs stay;
    16 hand set one pixel branches at the limb ends and along the stems (limb ends fork once),
    the leafy crown's gaps filled row by row so the branches reach its outline; tips droop a
    little. Canvas sizes, anchors and the gust split are unchanged: the mass map is the last
    level of branches and their snow (and the oak's leaves), the wood layer the rest.
  - Bark: the `paint` ramp, in `home-winter` a warm pink brown (paint 2 to 5, rgb 102 54 51 to
    178 146 125), nearer the ruling than the grey brown bark ramp. The oak's drawn wood moves
    onto it step for step; a limb is lit on the left (3 px: paint 4, 3, 2; 2 px: paint 4, 2), a
    one pixel branch paint 2. No palette change.
  - Snow: on every branch pixel more than 28 degrees off upright with sky above, lawn 7 on the
    bark and a lawn 0 cap above it over limbs and flat runs (a diagonal one pixel branch takes
    the white only, or it reads three pixels thick). The oak's flat limb tops take it too.
  - `art/`: only `trees/trees-winter.png` and `trees/trees-parts-winter.png` changed.
  - Judgement calls: two fixes after review. The first growth (more levels, forks at set
    lengths) bunched into dark stars at the crown edge; forks now come a share of the way to
    the edge, with one level fewer. The birch's generated side branches read as scattered
    dashes and curled at the tips (the droop turned left branches upward), so its branches are
    placed by hand and the droop turns each side down. The cap stays lawn 0: lawn 1 vanished
    like lawn 7. Stumps, logs and young trees keep the bark ramp, so a felled bare oak's stump
    is a greyer brown than its trunk.
  - Review: `art-source/build/review/bare-trees-v3.png` (per row: old, new, wood, mass, three
    overlapping, 4x on snow) and `bare-trees-v3-game.png` (two farm views before and after)
    (git-ignored).
  - Follow-ups: the young oak and birch winter pictures (package 13) in the same bold style;
    stumps and logs on the paint ramp in winter, if the mismatch shows.
- Package 35b, bare oak and birch shape pass (2026-12-04): the owner's look at package 35
  ("better on the trees; a few branches still quite thin").
  - What changed: the crown branches of `objects/oak-winter.png` and `birch-winter.png`
    are redrawn as hand set lines over the kept drawn trunk and limbs, each line drawn row
    by row (upright) or column by column (lying) at its own width, so a 2 px branch stays
    2 px and no stamps pile into blobs. Oak: every branch is 2 px (paint 4 lit on the left
    or top, paint 2) out to its last fork, tips 1 px and about 3 px long; the crowded left
    side (eleven tips) is cut to five reaching up; the lower right branch is turned off the
    right limb so the two no longer run side by side. Birch: the main side branches are 2 px
    for their first half from the stem, tips 1 px; the branch that filled the crotch by the
    trunk starts on the left limb instead, one that crossed the right stem is gone, and the
    right stem's top stays a 1 px twig. Three dead leaves hang under oak tips.
  - Branch snow: lawn 7 on the top of every branch step that is not upright, with the lawn 0
    cap over limbs and flat runs as in package 35. On steep 2 px branches (less than 45
    degrees off upright) the unlit bark pixel under the white turns white too and takes no
    cap, so the snow sits on brown and reads at 1x instead of vanishing on the snow ground.
  - Gust layers: wood plus mass still compose to the main pictures with nothing doubled
    (checked pixel by pixel). The mass map is now the 1 px tips, their snow and the oak's
    leaves; the 2 px parts sway with the wood.
  - Freeze: the PNGs are now the source. `objects/oak-winter-seed.py` and
    `birch-winter-seed.py` refuse to write over them (as the cottage seed does) and take an
    output folder; given one they still make package 35's pictures. `bare_tree.py`'s
    `write` takes that folder.
  - `art/`: only `trees/trees-winter.png` and `trees/trees-parts-winter.png` changed.
  - Judgement calls: re-stamping package 35's own branch walks at 2 px made dark knots where
    forks start close, so the lines are set by hand along the same layout, with fewer tips.
    `px check-all` shows outline counts for these pictures (oak 483, birch 475, against 476
    and 446 before): the bare trees carry no dark outline by design. The young trees,
    conifers, stumps and logs are untouched.
  - Review: `art-source/build/review/bare-trees-v4.png` (per row: package 35, this pass,
    wood, mass, three overlapping, 4x on snow) and `bare-trees-v4-game.png` (two winter farm
    woods views, package 35 left, this pass right) (git-ignored).
  - Follow-ups: the young oak and birch (package 13) in the same style; the owner's look at
    1x on the tablets for the snow on steep branches.
- Package 33b, winter shadow edge (2026-12-04): the owner's look at package 33 ("shadows still look a
  bit coarse under the cottage and the trees"). The owner chose to match Stardew, then ruled one shadow
  approach for all seasons (2026-12-04), as in Stardew from the screenshots.
  - Observed (study only, nothing copied): Stardew's shadow is a translucent darkening of the ground
    below, never a separate colour: blue grey on snow (about three quarters of the snow's brightness,
    the snow's dots show through), dark green on grass, dark orange in fall. The edge is solid, one
    tone, no dither. Under a tree it is a broad flat oval with a ragged, spiky rim, wider than the
    trunk and lower than the crown. Under a building it is a strip along the wall, darkest at the wall,
    fading out over about ten pixels, straight sides and rounded lower corners.
  - Now: `GROUND_SHADOW` in `src/core/shadow.ts`, rgb 60 50 95 at alpha 0.38 (about rgb 148 176 193 over
    pale snow, a darker green over grass), drawn the same in all four seasons. Trees and stumps:
    `ovalShadowMask`, the package 33 oval with a deterministic ragged rim (16 spikes, 14 percent deep).
    Buildings and objects: `stripShadowMask`, full to the foot line, then fading in eighths to nothing,
    rounded lower corners; `baseShadowSize` is now foot plus 8 wide, 40 percent as high, 6 to 18 px.
    The checker band and the lilac `rgb(158, 158, 194)` are gone. Spring to fall now use this too: the
    old two band near black shadow is no longer drawn (`shadowShape` stays only for the sizing tests),
    and the cottage shadow, winter only in package 33, draws in every season.
  - Tests (`tests/winterShadow.test.ts`): colour over snow and over grass, oval is flat with a ragged
    rim and repeats exactly, strip fades monotonically and has rounded corners.
  - Review: `art-source/build/review/snow-shadows-v2.png` (git-ignored): cottage and a tree group, spring
    and winter, before left, after right, 3x.
  - Judgement calls: kept the ragged rim (Stardew's, solid, not dither); the grass shadow strength is a
    first guess and wants the owner's eye in spring to fall.
  - Follow-ups: hedges and the chest still have no shadow (no single call site, left alone); the
    strip's ends are square-ish on very wide foot widths.
