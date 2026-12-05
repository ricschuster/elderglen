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

Nothing yet.
