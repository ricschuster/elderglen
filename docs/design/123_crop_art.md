# 123. Crop art

Status: settled 2026-12-05 (rulings 1 to 3 by the owner; 4 to 10 Claude's, art and code
calls). FOCUS NOW item 3 (`docs/handoffs/PRIORITIES.md`): own growth stages, harvest icons
and seed icons for the 27 crops in `src/content/crops.json`. It replaces the generic leaf,
root, corn and grain sets (note 119 steps 11.4 and 12.2, ruled 2026-12-02 as "own art per
crop later") and the painted placeholders (`art/crops/crops-stages`, note 115). No rule,
number or map changes.

## Rulings (owner, 2026-12-05)

1. **Own count of growth stages per crop (Stardew).** Each crop has a sown picture, its own
   number of growth stages (3 to 5) and a ripe picture. Stardew ties the count to the crop
   (saved wiki Crops page: seeds, stages 1 to 3, 4 or 5, harvest). Ours follows grow days,
   rule 5.
2. **Harvest icons are the produce (Stardew).** A crop's item icon is the harvested thing
   (a parsnip, a tomato, a tulip bloom), its own 16 by 16 picture, not the ripe plant.
3. **Seed icons are packets.** One shared paper packet shape; on its front a small picture
   of the crop's produce and a colour band in the crop's colour. Only the 27 crop seeds; the
   saplings, tree seeds, pine cone and mixed seed keep their icons.

## Art and code calls (Claude, 2026-12-05)

- **4. Pictures.** Cells 16 by 32, each picture bottom centre, its anchor the bottom centre
  pixel (tall crops such as corn, sunflower and hops use the height; low crops leave it
  empty). The sown picture is shared by every crop (`crop-sown`, `crop-sown-wet`, from
  today's `crop-0` and `crop-0-wet` sources). Regrowing crops (tomato, green bean, hot
  pepper, corn, eggplant, cranberry, hops) show their last growth stage after picking: it
  is the grown plant without produce, so no extra picture.
- **5. Stage count by grow days:** up to 4 days, 3 stages; 5 to 8 days, 4 stages; 9 days or
  more, 5 stages. Kept as `stages` in `crops.json` (data, not code), so a crop can differ
  later. On day `d` after sowing (1 or more, not ripe) the growth stage is
  `min(stages, 1 + floor(d * stages / growDays))`; day 0 shows the sown picture.

  | Stages | Crops |
  | --- | --- |
  | 3 | parsnip, garlic, wheat |
  | 4 | potato, radish, kale, hot pepper, eggplant, beet, cranberry, artichoke, tulip, cornflower, poppy, zinnia, sunflower |
  | 5 | cauliflower, melon, tomato, green bean, corn, red cabbage, pumpkin, sweet potato, ember berry, hops, dahlia |

  116 growth pictures and 27 ripe pictures, plus 27 harvest icons and 27 packets.
- **6. Colours that stay all year.** The `leaf`, `grain` and other land ramps change with the
  season variants (`make_palette.py` `VARIANTS`), which would turn fall crops autumn
  coloured. Crop foliage uses the `crop` ramp and core ramps only; produce colours come from
  new core ramps appended to the palette (about five ramps of five steps; 44 indices are
  free), added once in the first art package so every later one shares them. Crops then
  export once, on the base palette, with no season keys.
- **7. Keys and sheets.** Growth stages `crop-<id>-g<k>` (k from 1), ripe `crop-<id>-ripe`,
  in `art/crops/stages-<group>.png`; harvest icons `icon-<id>` in `art/items/items-crops.png`;
  packets keep the `icon-<id>-seed` keys in `art/items/items-seeds.png`. Sources in
  `art-source/crops/`, exported by `npm run art:export`. A crop whose sheet has not landed
  keeps the placeholders until it does.
- **8. Groups and packages.** Four groups, each one art package then its shape pass
  (`docs/agent-workflow.md`): spring vegetables (parsnip, potato, cauliflower, green bean,
  kale, garlic), summer (melon, tomato, radish, hot pepper, corn, red cabbage, wheat, hops),
  fall (pumpkin, eggplant, sweet potato, beet, cranberry, artichoke, ember berry) and
  flowers (tulip, cornflower, poppy, zinnia, sunflower, dahlia). Each art package also draws
  its crops' harvest icons and a mini of the produce (about 7 by 7) for the packets. The code
  package follows the first group; the packets package and the clean up (generic sets and
  placeholder painters retired) come last.
- **9. Everywhere.** The new pictures draw on every map and in the greenhouse, in every season,
  not only on the farm in spring as the generic sets did.
- **10. Trellis crops** (green bean, hops) get a stake in the picture. They stay walkable: a
   rule change would need its own note.

## Built

- **C1, the spring vegetables, structure pass (2026-12-05).** Six core produce ramps
  appended to the palette (entries 212 to 241, five steps each, step 0 the outline, no
  variant): `fruit` (`r`, red), `amber` (`a`, orange), `gold` (`g`, yellow), `cream` (`m`,
  pale roots and tubers, the bean stake), `sage` (`k`, the second crop green, glaucous blue
  green) and `azure` (`b`, blue flowers). Purple produce stays on `root`, white and pink
  flowers on `linen` and `cloth`; 14 entries are left. Material groups pair `crop` (and
  `sage`) with each produce ramp. Sources in `art-source/crops/`: `<id>-g<k>.png`,
  `<id>-ripe.png` (16 by 32, foot on row 29 as the sown picture), `icon-<id>.png` (16 by
  16) and `mini-<id>.png` (7 by 7) for parsnip, potato, cauliflower, green bean, kale and
  garlic, written by `crops-seed.py` (refuses to overwrite without `--force`; frozen after
  the shape pass, C1b); `crops-review.py` renders the review images. `npm run art:export`
  writes `art/crops/stages-spring.png` (keys `crop-<id>-g<k>`, `crop-<id>-ripe`,
  `crop-sown`, `crop-sown-wet`; cell 16 by 32, anchors bottom centre) and
  `art/items/items-crops.png` (`icon-<id>`), from a `CROP_GROUPS` table in
  `scripts/art/export_glimpse.py` that the later groups extend. No game code reads the
  keys yet (the code package). Judgement calls: the sheets are written on the `home`
  palette, not the bare base one, because `crop`, `root`, `soil` and `wet` have `home`
  colours that every season variant keeps, so this is still one export for all seasons;
  kale is dark curly `crop` with light midribs, the cauliflower `sage`, so the two leaf
  crops part; the bean stake is on `cream` (core) rather than `timber`; the parsnip shows a
  hint of its shoulder from its last growth stage; the potato flowers on its last stage
  are `linen` with a `bloom` heart; ripe potatoes show their tubers at the foot.
- **C1b, the spring vegetables, shape pass (2026-12-05).** Judged crop by crop at 8x, shape
  level only. Every crop's stage 1 is now a clear seedling (two or three distinct leaves on a
  short stem), a little bigger than the sown sprouts. Cauliflower: broad `sage` leaves
  splaying from the centre with light midribs and visible tips, the inner and front leaves
  on `crop` so the plant reads greener; stage 5 shows a pale green heart, the ripe curd sits
  nested in the leaves with bumpy floret edges on top. Parsnip: low feathery fronds rising
  in a fan, the cream shoulder at the soil on the last stage and ripe. Kale: open upright
  curly leaves on stalks with light midribs and gaps between them, lighter overall. Potato:
  a lower, lighter mound of rounder leaflets, flowers on the last stage, tubers at the foot
  of the ripe. Green bean: heart shaped leaves with pointed tips, six slim light pods hanging
  on the ripe plant. Garlic: shapes kept (stage 1 redrawn as three blades). Icons: parsnip
  with a clean tip and root hairs, green bean as three slim curved pods, kale as three curly
  leaves, cauliflower with green leaves, garlic with a clean outline; minis redrawn for kale,
  cauliflower and green bean. Outline warnings are down to the deliberate ones (potato and
  bean flowers against the leaves, garlic's yellowed tips). The PNGs are the source now:
  `crops-seed.py` refuses to write the six crops, even with `--force`.
- **C2, the code (2026-12-05).** `stages` (3, 4 or 5, ruling 5) is in `crops.json` and typed in
  `src/core/crops.ts`; `src/core/cropstage.ts` has `stagesFor` and `growthPicture(def,
  daysGrown, ripe, regrown)` (tests in `tests/cropstage.test.ts`). `art.ts` gains `hasCropArt`
  (the crop's `crop-<id>-ripe` came from a sheet) and `cropArtKey`; `farm-draw.ts` draws beds
  and garden pots with them on every map, indoors and in every season (pots use `crop-sown`),
  and a crop without its sheet keeps the old path (generic sets on the spring farm, else
  placeholders). `iconKey` returns `icon-<id>` when a sheet gave it, else the placeholder, so
  every icon call site and quality star is unchanged. `scripts/wiki/shots.mjs` builds the
  growth strip from sown, stages and ripe for crops with the new keys (16 by 32 cells). The
  regrow answer: a planted crop already counts its `harvests`, so `regrown` is
  `harvests > 0` (beds, and pots through `potLook`); ruling 4 shows with no save change,
  and the eggplant (grow 5, regrow 5) shows its last stage after picking, not the sown one.
- **C3, the summer crops, structure pass (2026-12-05).** Melon, tomato, radish, hot pepper,
  corn, red cabbage, wheat and hops in `art-source/crops/` (stages, ripe, `icon-<id>`,
  `mini-<id>`), written by `crops-seed.py` (new primitives: `curve`, a tapering Bezier blade
  for the corn, `pole` for the tomato stake and the hop pole, and `seedling` for the stage 1
  pair of leaves; with no `--only` it writes the crops that are not frozen). `CROP_GROUPS`
  gains `summer`: `art/crops/stages-summer.png` (44 keys, no sown pictures) and eight more
  icons in `art/items/items-crops.png`; `hasCropArt` picks them up with no code change (the
  sheets glob). `crops-review.py --tag c3` writes `crops-c3-4x.png` and `crops-c3-1x2x.png`
  (the bed is now 4 by 2). No new ramp. Judgement calls: the melon rind is `sage` with `crop`
  stripes, so it parts from the leaves; the young melon shows on stage 5 (melon does not
  regrow); tomato and melon flowers are `gold`, pepper flowers `linen`; the corn husks are
  `sage` with the gold kernels at the open end and `cream` silk; wheat stems are one pixel
  lines (a light line with a dark one on the shaded side, no outline) so the clump keeps its
  gaps, green on `crop`, ripe on `gold`, the green seed heads already on stage 3; the hop
  pole has a short crossbar (the string's wire), its cones `crop` 4 and 5 with a `gold`
  fleck, on leaves kept a step darker; the red cabbage turns purple from the inside (inner
  leaves `root` from stage 4, a small head on stage 5). Left for the shape pass (C3b): the
  melon leaves still sit close as a low wall, the pepper and tomato fruit could hang more
  clearly, the outline warnings are the one pixel stems, runners, silk and flowers.
- **C3b, the summer crops, shape pass (2026-12-05).** Judged crop by crop at 8x, shape level
  only. Every stage 1 is a three leaf seedling (two side leaves and a small top leaf on a short
  stem; the red cabbage on `sage`, the hop seedling in front of its pole); corn and wheat keep
  their blades. Melon: rounded heart shaped leaves on short stalks at three heights with gaps
  between them and a runner at the soil, no longer a band across the cell; the ripe melon and
  the icon are round, light `crop` with darker stripes running pole to pole and a small stem
  (no `sage` rind, no ribs), the ripe plant's leaves a step darker behind it; the young melon
  on stage 5 is the same in small. Wheat: the icon is a sheaf, five grain heads fanning out,
  stalks tied with a `cream` twine and cut ends below; the ripe clump keeps gaps between the
  stems down to the foot. Radish: the ripe red shoulder is a large round root at the soil.
  Tomato: the ripe fruit are outlined round tomatoes with a green calyx hanging at the edges of
  the foliage; the stake shows between the leaves on stages 4, 5 and ripe. Hot pepper: the
  ripe plant is the stage 4 bush with three long peppers hanging clear of it. Hops: the ripe
  cones are paired pale cone shapes, no speckle. Corn and red cabbage: outline clean up only.
  Stray light pixels on the outline went to step 1; the warnings left are deliberate (wheat
  stems and the sheaf twine, corn silk and tassels, the melon, tomato and pepper flowers). The
  PNGs are the source now: `crops-seed.py` refuses to write the eight summer crops too.
- **C4, the fall crops, structure pass (2026-12-05).** Pumpkin, eggplant, sweet potato, beet,
  cranberry, artichoke and ember berry in `art-source/crops/` (stages, ripe, `icon-<id>`,
  `mini-<id>`), written by `crops-seed.py` (new helpers: `seedling3`, the three leaf stage 1
  of C3b, `berry`, a 2 by 2 outlined berry, `trumpet`, the pumpkin flower, and `scaly`, the
  artichoke bud). `CROP_GROUPS` gains `fall`: `art/crops/stages-fall.png` (38 keys) and seven
  more icons in `art/items/items-crops.png`. `crops-review.py --tag c4` writes
  `crops-c4-4x.png` and `crops-c4-1x2x.png`. No new ramp. Judgement calls: the beet root and
  its stalks and veins are on `cloth` (a deep crimson that no variant changes), so the beet
  parts from the radish on `fruit`; the sweet potato tubers are `fruit` with an `amber`
  outline and highlight (rosy orange), on purple `root` runners; the eggplant stems and
  flowers are `root`, its flowers on the last stage (it regrows, so they show after picking);
  the pumpkin is three outlined `amber` lobes so the ribs show, its vine has `gold` trumpet
  flowers on stage 5; cranberry twigs are `cream` 1 under small dark leaves; the artichoke
  leaves are `sage` with a light midrib, a small green bud on stage 4 and the full scaly bud
  (green bracts, `root` tips) when ripe; the ember berry is a slender shrub on dark `root`
  stems, its ripe berries `amber` with `gold` hearts and a `fruit` outline, three `gold`
  spark pixels around them. Left for the shape pass (C4b): the pumpkin leaves read as spades
  on visible stalks and still cover the cell on stages 4 and 5 (want rounder, lobed, lower
  leaves); the sweet potato leaves are small domes; the artichoke leaves on stages 3 and 4
  form a wall; the outline warnings are the one pixel stems, veins and runners, the tuber's
  `amber` outline and the ember berries' `gold` hearts.
- **C4b, the fall crops, shape pass (2026-12-05).** Judged crop by crop at 8x, shape level
  only. The stage 1 seedlings of C4 already had three leaves and stay; stray light pixels on
  the outline went to step 1 on every fall picture (the seedling stems, the old pumpkin and
  eggplant stalks, the ember berry leaves at the cell edge). Pumpkin: stages 3 to ripe are
  rounded two lobed leaves on short stalks at three heights, with gaps between them and a
  runner at the soil, no longer a band across the cell; stage 5 has two `gold` trumpet
  flowers; the ripe plant's leaves are a step darker behind a smaller pumpkin (three
  outlined lobes, a light upper left on each) with a short stem. Sweet potato: stages 2 to
  ripe are a low mound of small rounded heart leaves on a purple runner, more leaves each
  stage; the ripe tubers at the soil are larger; the icon is a tapered tuber on a diagonal
  with a root tail at both ends, the mini the same in small. Artichoke: stages 2 to ripe are
  an open rosette of arching pointed `sage` blades (darker, a step lighter on the lit side)
  with gaps between the tips, no pale wall; the stage 4 bud and the ripe head sit low on the
  rosette as scaly egg shaped heads (rows of bracts, the ripe one with `root` tips), no
  lollipop on a long stem; the icon is tiers of pointed bracts with `root` tips on a short
  stem, the mini a small pointed head. Cranberry: the icon is three separate round glossy
  berries and a leaf on a `cream` twig. Ember berry: stage 2 is a small shrub, three leaves
  and a small one on the dark stem. Eggplant and beet: outline clean up only. The warnings
  left are deliberate: the one pixel stems and runners (`root`, `cloth`), the beet's
  `cloth` stalks and veins against the leaves, the sweet potato tubers' `amber` outline,
  the pumpkin's `gold` flowers and the ember berries' `gold` hearts. `crops-review.py --tag
  c4b` writes the review images. The PNGs are the source now: `crops-seed.py` refuses to
  write the seven fall crops too.
- **C5, the flowers, structure pass (2026-12-05).** Tulip, cornflower, poppy, zinnia,
  sunflower and dahlia in `art-source/crops/` (stages, ripe, `icon-<id>`, `mini-<id>`),
  written by `crops-seed.py` (new helpers: `head`, a flower head whose edge is scalloped
  into petals, and `cup`, the tulip's three outlined petals). `CROP_GROUPS` gains
  `flowers`: `art/crops/stages-flowers.png` (31 keys) and six more icons in
  `art/items/items-crops.png` (27 now); `hasCropArt` picks them up with no code change (the
  sheets glob over `/art/`). `crops-review.py --tag c5` writes `crops-c5-4x.png` and
  `crops-c5-1x2x.png`. No new ramp. Colours, one ramp each so the six part: tulip pale pink
  on `linen` (steps 1 to 3), cornflower `azure`, poppy `fruit` with a dark `root` heart,
  zinnia `amber` with a `gold` centre, sunflower `gold` petals round a brown `cream` disc,
  dahlia `root` magenta. Every stage 1 is the three leaf seedling (`seedling3`). Judgement
  calls: the tulip and cornflower foliage is `sage` (glaucous), the others `crop`, the
  dahlia a step darker on bronze `root` stems; the last growth stage is the grown plant
  with closed green buds, a pixel of the bloom colour at the tip (the tulip bud, the
  poppy's nodding bud, the sunflower's closed head with a yellow rim); the sunflower uses
  the cell height, a two pixel stalk with alternating heart leaves to a head on rows 1 to
  10; the poppy keeps one nodding bud beside its two open cups when ripe; the icons are the
  bloom face on (poppy, zinnia, sunflower, dahlia), the tulip cup on its stem with a leaf,
  and two cornflower heads on stems. Left for the shape pass (C5b): the tulip cup reads as
  a pale ball, it wants three pointed petal tips and a narrower waist (icon and mini too);
  the zinnia's leaf pairs stack into a column, want fewer pairs and gaps; the dahlia's
  stages 3 to 5 are a dense mound, want gaps between the leaves and a toothed edge; the
  cornflower heads want a fringed rim and the stage 2 blades more spread; the sunflower
  stage 4 bud is a flat cap; the minis (sunflower a ring, tulip a blob) want a clearer
  bloom; the outline check (`crops-review.py` warnings) was not run in this pass.
- **C5b, the flowers, shape pass (2026-12-05).** Judged crop by crop at 8x, shape level
  only. Tulip: the ripe cup, the icon and the mini are a cup with three pointed petal tips
  and a narrow base on the stem, pink and warm (`root` step 5 on the lit side, `cloth` steps
  5 and 4 in the shade, a `cloth` step 1 outline), apart from the `fruit` poppy and no
  longer a pale ball; the stage 4 bud is pointed with the same pink at its tip. Poppy: the
  icon is a round bloom of five slightly ruffled petals round the dark heart, the mini a
  round bloom with a dark centre. Cornflower: the heads are fringed (outline notches between
  floret tips over a `sage` cup), the stage 2 blades fan out, the icon is two fringed heads
  with a blade, the mini a round fringed bloom. Zinnia: stages 3 to ripe are two opposite
  pairs of pointed leaves (one at stage 3, with a small top tuft) with gaps between them, a
  bushy open plant; the side blooms and buds sit on branches. Sunflower: the stage 4 bud is
  a round closed green head with yellow petal tips showing; the mini is a brown disc with
  yellow petal rays. Dahlia: stages 3 to ripe are separate leaves with serrated edges and
  gaps between them (made with the seed's `leaf` helper, ruffled, then frozen); the ripe
  blooms are larger, round and light (`root` steps 5 and 4, a step 2 centre), the mini the
  same bloom. Stray light outline pixels went to step 1 (the tulip foot, the poppy feet, the
  cornflower leaf edges, the dahlia stage 2 leaves, the zinnia and sunflower petal tips at
  the edge, the zinnia mini tips). The warnings
  left are deliberate: the one pixel stems (`crop`, `root`), the poppy bud's colour tip and
  the sunflower mini's petal rays. `crops-review.py --tag c5b` writes the review images.
  The PNGs are the source now: `crops-seed.py` refuses to write the six flowers too.
- **C6, the seed packets (2026-12-05).** `art-source/crops/packet.png`, one shared 16 by 16
  paper packet on the `cream` core ramp (outlined, a crimped top edge with a fold line, a
  shade down the right side and along the foot), written by `packet-seed.py` (structure
  only, refuses to overwrite without `--force`; frozen after C6b). `npm run art:export` runs
  `seed_packets()` in `scripts/art/export_glimpse.py` after the crops: for each of the 27
  crops in `crops.json` it takes the packet, paints a two row band (steps 3 and 2 of the
  band ramp) across rows 4 and 5, pastes the crop's `mini-<id>.png` into the 7 by 7 window
  at x 4, y 7, and writes the cell `icon-<id>-seed` into `art/items/items-seeds.png` in
  place on the `home` palette; every other key's pixels, and `items-seeds.json`, are left
  alone. A crop without its `icon-<id>-seed` key stops the export with the missing keys
  listed. Band colours: the mini's dominant ramp (outline step 0 not counted), core ramps
  only, no new ramp: crop green (melon, green bean, kale, artichoke, hops), sage
  (cauliflower, set in `PACKET_BAND`), cream (parsnip, potato, garlic: a tan band that reads
  as paper stock), fruit (tomato, radish, hot pepper, sweet potato, cranberry, poppy, ember
  berry), amber (pumpkin, zinnia), gold (corn, wheat, sunflower), root (red cabbage,
  eggplant, dahlia), cloth (beet, tulip) and azure (cornflower). C6b shape passes the packet
  shape only, not the 27 composites, which are regenerated from it. Review images:
  `art-source/build/review/seeds-c6-1x.png` and `seeds-c6-4x.png`.
- **C6b, the packet shape pass (2026-12-05).** Judged at 8x with `px`, shape level only.
  `packet.png` now has a pinking-shear crimp (three paper teeth on rows 0 to 2, notches
  between them, no row of dots, which read as a notepad's spiral), a lit crimp strip and a
  fold shade, and rounded lower corners; the band rows (4, 5) and the mini window (x 4,
  y 7) did not move. `packet-seed.py` is FROZEN and refuses to write even with `--force`.
  Bands: parsnip and potato `amber`, garlic `cloth` (`PACKET_BAND`; `linen` came out as pale
  as the tan). `mini-zinnia.png` is now a round bloom with a gold centre, and `icon-dahlia.png`
  is lightened to the C5b ripe bloom (mostly `root` steps 5 and 4). Review images:
  `art-source/build/review/seeds-c6b-1x.png` and `seeds-c6b-4x.png`.
- **IR10 (2026-12-08):** the packet was redrawn by the icon drawing rules as
  `art-source/crops/packet-ir10.png` (band rows 4 and 5, mini window at x 3, y 7); see note 115,
  "Package IR10". `packet.png` above is no longer read.
- **C7, the clean up (2026-12-05).** Retired: the generic crop sets (`src/core/croplook.ts`,
  `src/scenes/art-cropstages.ts`, `tests/croplook.test.ts`, the `crop-spring-<set>-*` keys and
  their tint masks and the export code for both), the placeholder `art/crops/crops-stages.png`
  and `.json` (read only through `cropKey`), `cropKey`, `stageOf` and `CROP_STAGES` in `art.ts`,
  and the generic and placeholder fallbacks in `farm-draw.ts` and `iconKey`. `hasCropArt` went
  too: every crop has a sheet, so beds and pots always draw `cropArtKey` (a crop id with no
  art would now show a missing texture, which is the right loud failure). The source PNGs of
  the generic sets (`crop-1` to `crop-3`, `root-*`, `corn-*`, `grain-*`, their 4x reviews) were
  deleted from `art-source/objects/`. Stayed: `crop-0.png` and `crop-0-wet.png` (the shared
  sown picture's source, read by the C1 export), `root-0-wet.png` (still loaded by the old
  `style-target` scripts), `legacy/*-seed.py`, and the `crops-<season>` sheets, which now
  hold only `bin-spring` and its season variants (renaming the sheet would touch the bin's
  loading for no gain). The season-key test in `artseason.test.ts` uses a lily key instead of
  a crop key. `scripts/wiki/shots.mjs` draws only the new growth strip.
