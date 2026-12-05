import type { FarmMap } from "../../src/core/map";

/**
 * The map's tillable tiles with no starting weed, twig or rock on them, in reading
 * order. Tests that place things on "the first tillable tiles" use these, so where the
 * starting litter lies (note 125 step 5a moved it to the edges) does not matter.
 */
export function clearTiles(map: FarmMap): { x: number; y: number }[] {
  const litter = new Set(
    [...map.litter.weeds, ...map.litter.twigs, ...map.rocks].map(
      (s) => `${s.x},${s.y}`,
    ),
  );
  return map.tillableTiles().filter((t) => !litter.has(`${t.x},${t.y}`));
}
