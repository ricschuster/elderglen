// Oriel's trunk of odd seeds (note 09, note 148): it stands in the farmhouse from the first day. Opened once, it
// gives the seeds; after that it is a piece of furniture like any other. Free of Phaser and the DOM.
import { maps } from "../content/maps";
import { canStand, ORIEL_TRUNK, trunkSpots } from "./furniture";
import { HOUSE_MAP } from "./house";
import { homeHoldsOf } from "./homes";
import type { GameState } from "./save";
import { MIXED_SEED } from "./weeds";
import { hasFlag, setFlag } from "./worldflags";

/** How many odd seeds are in it. */
export const TRUNK_SEEDS = 10;

const GIVEN = "oriel-trunk-given";
const OPENED = "oriel-trunk-opened";

/** The words on opening it, and with no room for the seeds. */
export const TRUNK_LINE =
  "Paper packets, right up to the lid. Hardly any of them say what is inside. You take ten.";
export const TRUNK_FULL =
  "Oriel's old trunk, full of seed packets. Make room in your backpack to take ten of them.";

export const trunkClosed = (g: Pick<GameState, "flags">): boolean =>
  !hasFlag(g, OPENED);

/** A new farm's trunk comes with the start furniture. */
export const markTrunkGiven = (g: GameState): void => setFlag(g, GIVEN);

/** Take the seeds out, once. False when they do not fit, and the trunk stays shut. */
export function openTrunk(g: GameState): boolean {
  if (!trunkClosed(g) || g.inventory.room(MIXED_SEED) < TRUNK_SEEDS)
    return false;
  g.inventory.add(MIXED_SEED, TRUNK_SEEDS);
  setFlag(g, OPENED);
  return true;
}

/** A save from before the trunk: it goes to its own spot when that is free, else to the furniture stash. */
export function giveTrunk(g: GameState): void {
  if (hasFlag(g, GIVEN)) return;
  markTrunkGiven(g);
  if (g.furniture.has(ORIEL_TRUNK)) return;
  const map = maps.getWith(
    HOUSE_MAP,
    new Set(homeHoldsOf(g, HOUSE_MAP, false)),
    g.houseTier,
  );
  const spot = trunkSpots().find(
    ([x, y]) =>
      canStand(g, map, HOUSE_MAP, x, y, ORIEL_TRUNK) &&
      ![x, x + 1].some((tx) => g.chests.get(HOUSE_MAP, tx, y)),
  );
  if (spot) g.furniture.add(HOUSE_MAP, spot[0], spot[1], ORIEL_TRUNK, 0);
  else g.furniture.stash.push(ORIEL_TRUNK);
}
