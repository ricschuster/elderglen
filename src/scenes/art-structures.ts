import {
  COTTAGE_ART,
  COTTAGE_MAPS,
  cottageKey,
  houseFootprint,
  placeCottage,
} from "../core/cottage";
import { artAnchor } from "./art-sheets";
import { WOOD_CANOPY_DATA } from "./art-terrain";
import { sortDepth } from "./depth";
import {
  TILE,
  stampPlaceholder,
  type MapArtEnv,
  type MapArtPass,
} from "./mapart";
import { TILES_KEY } from "./placeholder-textures";

const IDS = [TILE.wall, TILE.roof, TILE.door, TILE.bed, TILE.scroll, TILE.bin];

/**
 * What is built under the sky: house fronts, roofs, doors, stone walls, cliffs, bridges
 * and the bin (note 99). It paints only outdoor maps; `art-interiors.ts` paints the rest.
 * For now it stamps the old one picture tiles, except the farmhouse on the Standard farm
 * at the first house tier, when a sheet gave the season's cottage (note 119 step 7).
 */
export const structuresPass: MapArtPass = {
  paint(env) {
    if (!env.outdoors) return;
    const skip = paintCottage(env);
    if (skip.size === 0) {
      stampPlaceholder(env, TILES_KEY, IDS);
      return;
    }
    const tiles = env.scene.textures.get(TILES_KEY).getSourceImage() as
      HTMLCanvasElement | HTMLImageElement;
    const { ts } = env;
    for (let y = 0; y < env.height; y++)
      for (let x = 0; x < env.width; x++) {
        const id = env.tile(x, y);
        if (!IDS.includes(id as (typeof IDS)[number])) continue;
        if (skip.has(`${x},${y}`)) continue;
        env.ctx.drawImage(
          tiles,
          (id - 1) * ts,
          0,
          ts,
          ts,
          x * ts,
          y * ts,
          ts,
          ts,
        );
      }
  },
};

/** The house door cell: the map's `house` exit. */
function houseDoor(env: MapArtEnv): { x: number; y: number } | undefined {
  for (const layer of env.json.layers)
    for (const o of layer.objects ?? [])
      if (o.name === "house")
        return { x: Math.floor(o.x / env.ts), y: Math.floor(o.y / env.ts) };
  return undefined;
}

/**
 * Draw the cottage as one depth sorted sprite over the house footprint, and return the
 * footprint's cells so they are not stamped. Empty when the placeholder stays.
 */
function paintCottage(env: MapArtEnv): Set<string> {
  const none = new Set<string>();
  if (!COTTAGE_MAPS.includes(env.mapId) || (env.houseTier ?? 0) > 0)
    return none;
  const key = cottageKey(env.season);
  if (!env.scene.textures.exists(key)) return none;
  const door = houseDoor(env);
  if (!door) return none;
  const cells = houseFootprint((x, y) => env.tile(x, y), door, [
    TILE.wall,
    TILE.roof,
    TILE.door,
  ]);
  if (cells.size === 0) return none;
  const at = placeCottage(door, env.ts, COTTAGE_ART, artAnchor(key));
  env.add(
    env.scene.add
      .image(at.x, at.y, key)
      .setOrigin(0.5, 1)
      .setDepth(sortDepth(at.depthY))
      // The player behind the cottage sees through it, as behind a big tree.
      .setData(WOOD_CANOPY_DATA, at.fadeRow),
  );
  return cells;
}
