# 162 Falling snow

Status: built and approved by the owner 2026-12-31 ("snow looks great now!"). Settled 2026-12-31 (owner: "yes, drifting flakes"). Built after falling rain (note 161), on the same code.

## Why

Snowy days have the gap that rainy days had: the weather is snow, but none falls.

## Design

1. **Flakes** of one to three pixels drift down slowly over the whole outdoor view, swaying a little from side to side. Sizes and
   speeds are mixed, so they do not move as one sheet.
2. **Easy to tell from rain:** slow, round and soft, never streaks. No splashes: a flake fades out where it lands.
3. **Readable on snow:** the ground is already pale in winter, so flakes need enough contrast to show on it (a cool, faint
   shade under or beside the white), without looking like dirt.
4. **Where:** every map open to the sky while the weather is `snowy`. Never indoors or in the mines. Outdoor heart events follow
   whatever note 161 did for rain.
5. **The rest as rain:** belongs to the world and not the camera, whole pixels, under the night layer, a fixed pool of sprites.
6. **Look only:** the snow chance, the forecast, the ground and footprints (note 159) do not change. No new colour cast.

Stardew also shows falling snow on snowy days (from memory, not checked). The drawing is ours.

## Built

Built 2026-12-31. The owner liked it and asked for 25 to 50 percent more flakes: 21 per 100 by 100 px, from 15 (40 percent more).

- `src/core/snowfall.ts` holds the maths and the numbers (`SNOW`, listed in `07_tuning_numbers.md`). The landing region,
  the pool count and the wrap are shared with the rain (`src/core/rainfall.ts`).
- `src/scenes/snowfall.ts` draws one sprite per flake, textures made in code: white with a cool blue shade under and
  beside it, which is what makes it show on pale ground. A flake sways as it falls, comes into sight at the top and fades
  where it lands, on every surface.
- Same depth as the rain streaks: under the night layer. The farm scene and outdoor heart events update it.
- `node scripts/playtest/snow-look.mjs <dir>` takes the pictures and checks the sprite counts.

Left: the cost on the tablets is not measured (about 650 flakes in a 1280 by 720 window at 100% zoom).
