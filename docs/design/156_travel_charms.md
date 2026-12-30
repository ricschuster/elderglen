# Travel charms and the Homeward pin

The owner approved this on 2026-12-30. Stardew's warp totems are the model: an item
that is used up and puts the player somewhere. The names and pictures are ours.

## Items

| Item (id) | Takes the player to | Used up | Learned or got |
| --- | --- | --- | --- |
| Beach charm (`warp-totem-beach`) | the Beach, on the sand past the footbridge | yes | Foraging 6: 1 hardwood, 3 cockleshells, 10 fiber. The Sea Fish bundle still gives 5 |
| Mountain charm (`mountain-charm`) | the Mountain, below the mine | yes | Foraging 7: 1 hardwood, 1 iron bar, 20 stone |
| Home charm (`home-charm`) | the front door of the player's home on the farm | yes | Foraging 8: 1 hardwood, 1 honey, 10 fiber |
| Homeward pin (`homeward-pin`) | the same door | no | Thalwen's stall (note 09) |

The Beach charm was the "Beach warp totem". Its id stays, for saves. The three are pictured as pendants on one loop of cord:
a cockleshell, a snowy peak and a red roofed house (owner, 2026-12-30).

## Use

- Select it on the toolbar and use it (Use or Action; on a tablet also a tap beside the
  farmer or on the farmer). It works from inside the mine.
- A click or a tap some way off walks there and spends nothing.
- The charm stays in the pack, with a short line, when:
  - the place is being set up for a festival (the Beach before the Lamplight Evening);
  - the player is at a festival;
  - the player is there already (on the Beach, beside the mine, at or inside their home);
  - the player is riding.
- Arriving at an open festival joins it, as walking in does.
- The charms stack, cannot be sold and are hated as gifts.
- In a shared game a guest's charm is taken by the host (`travel-use`), and a guest's
  Home charm and pin go to their own cabin door.

## Built

`src/core/travel.ts` (the rules), `src/scenes/farm-travel.ts` (the scene), recipes in
`src/content/recipes.json`, tests in `tests/travel.test.ts`, playtest
`scripts/playtest/travel-charms.mjs`.

Still not built: the warp rings of note 09, which only go out from the farm. The farm's
beach ring (note 113) is unchanged.
