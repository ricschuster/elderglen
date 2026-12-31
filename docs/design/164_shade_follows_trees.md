# 164 Tree shade goes when the tree goes

Status: built 2026-12-31, waits on the owner's look. Changes the clump pools of note 125 (step 4 and step 6 T3), on every map that paints them.

## Why

Owner, in play, 2026-12-31: "the tree shade stays after the tree is chopped down." The deep pool of shade under free standing trees is
painted into the ground picture from the map's first trees (`fieldClumps` in `src/scenes/art-terrain.ts`), and that picture is kept between
visits. It never looks at which trees stand now. It shows in the wild areas since all their trees can be felled, and on the farm.

## Design

1. **The pool follows the crown.** When a tree falls and only the stump is left, its pool goes. The stump keeps its own small foot shadow.
2. **It goes as the tree lands,** in play, without leaving the map and without a hitch.
3. **A clump shares one pool:** when one tree of a group falls, the pool shrinks to the trees still standing and keeps its look.
4. **The ground under it is right:** the same grass, flowers, dirt or snow as around it, with no edge or stain.
5. **Coming back:** the pool is right on the next visit, after a load, in every season, and after a new day. A tree that grows back to
   full size at a spot where the map placed one gets its pool again. Trees the player plants keep only their foot shadow, as now.
6. **Kept:** the dense edge woods, which cannot be felled, and their floor stay exactly as they are. A map with all its trees looks the same as before, pixel for pixel.
7. **Cost:** nothing per frame. Only the ground around the changed tree is painted again.

## No mark where a tree stood

The owner wondered whether a spot should show that it had a tree. Recommended: no. The stump is the mark until it is dug out, and after
that a felled tree of a wild area comes back by itself: each night the empty spot has a 20 percent chance of a young tree, so about
5 nights on average (note 36). On the farm the player wants the ground clear. Waits on the owner's word; the design above does not depend on it.

## Built

`src/core/treeshade.ts` (which pools lie, and their boxes) and `src/scenes/tree-shade.ts` (laying them on the painted canvases).
The kept picture of the ground is as before. The painter also keeps the unshaded pixels round every tree spot the map places. When
the living trees differ from the ones the map is painted with, only the boxes of the changed groups are repainted and sent to the
GPU: about 2 to 5 ms for a tree on the farm or in winter, about 10 to 25 ms in the densest part of the Forest.

- A tree casts a pool when it stands, is no stump, was not planted by the player (the plant action now marks it on the farm too)
  and is full grown. The farm map places some trees young, which were already painted with a pool: those keep it while they stand.
- A wild map's seedlings and saplings gain a pool when they are full grown.
- A spread seed or a tree planted before this change at a spot the map placed a tree counts as the map's.
- New game: the farm, the Forest and the mountain, spring and winter, are pixel for pixel as before
  (`node scripts/playtest/shade-look.mjs hashes` against the build before).
