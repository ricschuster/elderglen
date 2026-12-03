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
