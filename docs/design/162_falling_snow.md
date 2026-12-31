# 162 Falling snow

Status: settled 2026-12-31 (owner: "yes, drifting flakes"). Built after falling rain (note 161), on the same code.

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
