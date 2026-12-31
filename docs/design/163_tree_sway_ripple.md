# 163 Tree sway: a ripple through the crown

Status: the ripple was turned down by the owner (2026-12-31); replaced by the rustle in the last section, approved 2026-12-31 (movement and how often). Replaces how a crown leans in note 146 G9 (#1183).

## Why

Owner, in play, 2026-12-31: "sway looks better than before but still a bit choppy." The top 40 percent of the crown shifts one
pixel at once, holds for 3 to 5 seconds and jumps back (`CROWN` and `leanAt` in `src/core/ambient.ts`), with nothing in between.

## Design

1. **Ripple (owner's choice).** A lean starts at the top row and runs down through the crown, a few rows at a time, over about a
   second. It goes back the same way. Each row still moves by one whole pixel, so the art stays crisp.
2. **The edge of the ripple is uneven:** it moves down in clumps of 1 to 4 rows with small differences in time, not as a straight line
   sweeping over the tree.
3. **It never tears:** rows next to each other differ by at most one pixel. The lowest part of the crown and the trunk stand still.
4. **The strength runs out:** some leans stop part of the way down, as today's `mid` share does, so not every lean looks the same.
5. **A tree is seldom frozen while leaning:** the hold at the end is short, about half a second to a second and a half.
6. **Fruit goes with its row,** and so do snow and blossom. Faded trees (you are behind them) move the same way.
7. **Kept:** each tree in its own time, a gust crossing the map, more movement in rain and storm, bare winter crowns still, the shake
   from chopping, and grass and flowers as they are.
8. **Cost:** only trees on screen that are leaning cost anything. It must hold on the tablets.

Considered: smooth bending between pixels (blurs or shimmers beside the pixel art), and no sway from wind (Stardew, from memory,
not checked).

## Built

- `rippleSteps` in `src/core/ambient.ts` works out a lean's pictures once, from the crown's rows and a seed from the tree and
  the lean: clumps of 1 to 4 rows (smaller on a short crown), 0.9 s down, a hold of 0.5 to 1.5 s, and the top goes back first,
  so the return runs down too. Full leans reach 70 percent of the bending rows, part way ones 40 percent. Numbers in `CROWN`.
- Only neighbouring clumps go out of order, so a tree is at most 5 sprites (mostly 2 or 3). Spare band sprites are reused.
- When a lean starts is unchanged; it now ends sooner than the 3 to 4.8 s it has to itself.
- Young and fruit trees ripple too (before, only their top band moved).
- Sway is only on farm maps (as before): the trees of the Forest map stand still.
- Look and cost: `node scripts/playtest/sway-look.mjs` (`PERF=1` for the cost). Home farm in a storm, headless desktop: the
  sway's own time a frame 0.38 ms before, 0.44 ms after; frame time unchanged. Not measured on the tablets.

## The wild areas sway too (owner, 2026-12-31)

Built 2026-12-31, waits on the owner's look. Built after note 165, so the speed is measured with all its trees.

1. The trees of the Forest, Mountain, delta, cove and Quarry rustle with the same movement, gusts and rates as the farm's.
2. The solid outer woods sway as the farm's edge woods do, so the band does not stand out by being still.
3. They shake when chopped, as on the farm, and so do the bushes and weeds that already do so there.
4. Only trees on screen cost anything. Measure the Forest's thickest part in a storm, before and after.

## The rustle replaces the ripple (owner, 2026-12-31)

Owner, in play: "you just move parts of the crown around in bands", finer than before "but still clearly look like bands/rows of tree
pixels moved one band at a time". And: "moving behind a tree does move the crown too. We should probably ditch that, but that
movement looks better than your current sway."

1. **The wind uses the movement the owner likes:** the whole crown bends at once over a still trunk, swings back past the
   middle and dies away, as when a tree is chopped. No rows run down the tree any more.
2. **About three times slower than a chop:** 1.2 swings a second for 1.6 to 2.4 s (a chop: 4 for 0.5 s; the first try, 3 a second,
   was too fast for the owner). Most are 1 px in calm weather;
   gusts, and all in a storm, 2 px (`CROWN`, `crownOffset` in `src/core/ambient.ts`).
3. **Walking behind a tree no longer moves it.** Chopping still does, and weeds, tall grass and bushes still rustle.
4. **How often** (owner: the movement "looks great now", but a farm full of trees was "a bit busy" on normal days): on a dry day each tree now moves about
   every 80 seconds, gusts included, so of 40 trees about one is moving at any time. In rain it is every 11 seconds (7 of 40), in
   a storm every 5 seconds (16 of 40).

### Built

- `touchOf` in `src/scenes/farm-draw.ts` now covers the wild areas (the Secret Woods too), so their trees, weeds and
  young trees sway, rustle and shake as on the farm. The solid outer woods already swayed there: it was the inner
  trees that stood still.
- The lone bushes and saplings of the Forest, Mountain and the rest (look only, not choppable) move as the farm's young
  trees.
- The wind visits only the sprites near the screen (`SpotGrid` in `src/core/touchmotion.ts`), not all 700 trees.
- The movement, gusts and rates are untouched. Share of trees moving, the farm and every wild area alike: about 2% on a
  dry day, 17.5% in rain, 39% in a storm.
- Forest, thickest part, storm, headless desktop, four runs each way in turn: the sway's own time a frame 0.23 to 0.29 ms
  before (only the outer woods), 0.39 to 0.52 ms after; 95th percentile 0.4 to 0.5 ms before, 0.6 to 0.7 ms after. Whole
  frames (software drawing, in steps of 17 ms): median 50 to 67 ms and 95th percentile 67 ms both ways, so no change
  that can be told. Not measured on the tablets.

