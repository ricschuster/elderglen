# 161 Falling rain

Status: built 2026-12-31, waiting on the owner's look.

## Why

On a rainy day the game only tints the view (note 129, rulings 8 and 9). The owner looked at it on 2026-12-31: the
colour is fine, but nothing falls, so a player can be confused about what the tint means. "We should show actual rain."

## Design

1. **The colours stay** as they are, by day and by night.
2. **Streaks:** short, slightly slanted pixel streaks fall over the whole outdoor view, all at the same slant. A few pixels long, pale
   blue grey, partly see-through, and moving quickly, so they read as rain at a glance and never hide the farm.
3. **Splashes:** where a drop lands, a tiny splash of two or three frames on the ground, and a small ring on water. Splashes
   lie on the ground, under people and buildings.
4. **They belong to the world:** when the player walks, the rain does not slide along with the camera. Whole pixels only.
5. **Where:** every map open to the sky (`isOutdoorMap`) while `isRaining`. Never indoors or in the mines. Also in
   heart events that play outdoors on a rainy day.
6. **Storms** are the same rain, heavier: more drops, faster and more slanted. Lightning is not part of this note.
7. **At night** the rain stays visible but dim: it lies under the night layer, so lamps light it.
8. **Cost:** a fixed pool of drops made once, sized to the view, nothing created per frame. It must hold on the tablets.
9. **Look only:** the rules, the saved game and the weather odds do not change. Every player sees their own drops.

Stardew also shows falling streaks and small ground splashes (from memory, not checked against a screenshot). The drawing is ours.

Falling snow on snowy days is note 162 (`162_falling_snow.md`).

## Built

Built 2026-12-31.

- `src/core/rainfall.ts` holds the maths and the numbers (`RAIN`, listed in `07_tuning_numbers.md`). Drops are fixed in the
  world and wrapped round a region a little larger than the view. A drop takes a new seeded spot each time it falls.
- `src/scenes/rainfall.ts` draws them: one streak and one splash sprite per drop, textures made in code. The pool grows only
  if the view does. Nothing lands on water as a splash (a ring shows instead) or off the built map.
- Depths (`src/scenes/depth.ts`): streaks at 999.5, over the rain cast (998, 999) and under the night layer (1000), so they
  keep their contrast by day and lamps light them at night. Splashes and rings at 8, over ground marks and under anything
  that stands.
- The farm scene updates it with the rain cast, so the carpenter's placement view has rain too. Outdoor heart events have
  it as well.
- `node scripts/playtest/rain-look.mjs <dir>` takes the pictures and checks the sprite counts.

Outdoor heart events also have the rainy day colours of the farm (`src/scenes/rain-cast.ts`, shared by both). Only the
songs and tales played live darken for the night there, so other events at night show the rainy day colours.

Left: the cost on the tablets is not measured (about 370 drops at rain and 620 in a storm in a 1280 by 720 window at 100% zoom).
