import {
  COTTAGE_ART,
  cottageDraws,
  cottageKey,
  houseOf,
  placeCottage,
} from "../core/cottage";
import { addPerchPicture } from "./ambient";
import { paintBoundaries } from "./art-boundaries";
import { paintCliff } from "./art-cliff";
import { artAnchor } from "./art-sheets";
import { FADE_ALONE_DATA, WOOD_CANOPY_DATA } from "./art-terrain";
import { sortDepth, tileDepth } from "./depth";
import { isFarmMap } from "../core/farmtypes";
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
 * For now it stamps the old one picture tiles, except the farmhouse when `cottageDraws`
 * (note 119 step 7) and the farm's north edge band as a rock cliff (step 11.2). Then
 * the yard wall, the north fence and the hedgerows over it all (step 11.3), and the
 * shipping bin as its drawn picture on the spring farm (step 11.4).
 */
export const structuresPass: MapArtPass = {
  paint(env) {
    if (!env.outdoors) return;
    const skip = paintCottage(env);
    const cliff = paintCliff(env);
    for (const cell of cliff) skip.add(cell);
    for (const cell of paintBin(env)) skip.add(cell);
    if (skip.size === 0) stampPlaceholder(env, TILES_KEY, IDS);
    else stampRest(env, skip);
    paintBoundaries(env, cliff.size > 0);
  },
};

/** Stamp the old one picture tiles everywhere but the cells in `skip`. */
function stampRest(env: MapArtEnv, skip: Set<string>): void {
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
}

/**
 * Draw the cottage as one depth sorted sprite over the house footprint, and return the
 * footprint's cells so they are not stamped. Empty when the placeholder stays.
 */
function paintCottage(env: MapArtEnv): Set<string> {
  const none = new Set<string>();
  const key = cottageKey(env.season);
  const hasSheet = env.scene.textures.exists(key);
  if (!cottageDraws({ mapId: env.mapId, houseTier: env.houseTier, hasSheet }))
    return none;
  const house = houseOf(env.json);
  if (!house) return none;
  const at = placeCottage(house.door, env.ts, COTTAGE_ART, artAnchor(key));
  env.add(
    env.scene.add
      .image(at.x, at.y, key)
      .setOrigin(0.5, 1)
      .setDepth(sortDepth(at.depthY))
      // The player behind the cottage sees through it, as behind a big tree.
      .setData(WOOD_CANOPY_DATA, at.fadeRow)
      // It fades on its own, as before, not in one picture with the trees.
      .setData(FADE_ALONE_DATA, true),
  );
  // A bird may perch on the roof ridge and chimney (note 119 step 12.18).
  addPerchPicture(env.scene, key, {
    kind: "roof",
    footX: at.x,
    footY: at.y,
    sortY: at.depthY,
  });
  return house.cells;
}

/**
 * The shipping bin's drawn picture (note 119 step 11.4) on a farm map in spring, when
 * the crops sheet gave it: a depth sorted picture standing on each bin tile, whose
 * cells are returned so they are not stamped. Look only: the tile blocks as before.
 */
function paintBin(env: MapArtEnv): string[] {
  const key = `bin-${env.season}`;
  if (!isFarmMap(env.mapId) || env.season !== "spring") return [];
  if (!env.scene.textures.exists(key)) return [];
  const cells: string[] = [];
  const { ts } = env;
  for (let y = 0; y < env.height; y++)
    for (let x = 0; x < env.width; x++) {
      if (env.tile(x, y) !== TILE.bin) continue;
      env.add(
        env.scene.add
          .image((x + 0.5) * ts, (y + 1) * ts, key)
          .setOrigin(0.5, 1)
          .setDepth(tileDepth(y, ts)),
      );
      cells.push(`${x},${y}`);
    }
  return cells;
}
