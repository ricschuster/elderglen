// Where the sown fairy ring stands (note 113), and the ground it keeps. Apart from the quest in `stew.ts`,
// so that the placing and tilling rules can ask without loading it. Free of Phaser and the DOM.
import { farmTypeById } from "./farmtypes";
import type { GameState } from "./save";
import { hasFlag } from "./worldflags";

export const BEACH_RING = "beach-ring";

/** The middle of the ring on each farm map (3 by 3 open ground). */
export const RING_TILES: Record<string, { x: number; y: number }> = {
  farm: { x: 69, y: 14 },
  "farm-woodland": { x: 8, y: 11 },
};
/** The same spots in words, for the refusal to sell it while something stands there. */
export const RING_SPOTS: Record<string, string> = {
  farm: "a few steps east of your house door",
  "farm-woodland": "a few steps south of your house door",
};

/** The ring's middle tile on this farm, or undefined when the map is not the farm or no ring grows. */
export function ringTile(
  g: GameState,
  mapId: string,
): { x: number; y: number } | undefined {
  const farm = farmTypeById(g.farmType).map;
  if (!hasFlag(g, BEACH_RING) || (mapId !== "farm" && mapId !== farm))
    return undefined;
  return RING_TILES[farm];
}

/** True when this tile is the middle of the ring. */
export const ringAt = (
  g: GameState,
  mapId: string,
  x: number,
  y: number,
): boolean => {
  const t = ringTile(g, mapId);
  return !!t && t.x === x && t.y === y;
};

/** True where the sown ring keeps the farm's ground bare: nothing is tilled, stood or built there. */
export const ringKeeps = (g: GameState, x: number, y: number): boolean =>
  // Away from the farm the same tile is another map's ground.
  g.away === undefined && ringAt(g, "farm", x, y);
