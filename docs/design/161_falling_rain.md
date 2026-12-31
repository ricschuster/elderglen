# 161 Falling rain

Status: being built 2026-12-31.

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

Not included: falling snow on snowy days. That is a question for the owner.

## Built
