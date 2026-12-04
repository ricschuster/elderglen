import { glimpseKey, hasGlimpseArt } from "../core/artseason";
import {
  COTTAGE_ART,
  COTTAGE_DETAILS,
  cottageDraws,
  cottageKey,
  houseOf,
  placeCottage,
} from "../core/cottage";
import { addPerchPicture, footOrigin, setCottageDetails } from "./ambient";
import { paintBoundaries } from "./art-boundaries";
import { paintCliff } from "./art-cliff";
import { artAnchor } from "./art-sheets";
import { FADE_ALONE_DATA, WOOD_CANOPY_DATA } from "./art-terrain";
import { sortDepth, tileDepth } from "./depth";
import { footShadow } from "./shadows";
import { isFarmMap } from "../core/farmtypes";
import { objectShadowWidth } from "../core/shadow";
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
  // In winter the cottage casts a lilac shadow along its base (note 120 package 33).
  if (env.season === "winter") {
    const w = env.scene.textures.get(key).getSourceImage().width;
    env.add(footShadow(env.scene, at.x, at.y - 1, w * 0.9, env.season));
  }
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
  paintCottageDetails(env, at);
  return house.cells;
}

/**
 * The cottage's details (note 119 step 12.15), on the spring farm when the objects sheet
 * gave them: a water butt under a downpipe at the left corner and a woodpile at the right
 * end, each with a soft shadow, and the chimney and window spots the ambient movement
 * smokes and lights (`Ambient`). Look only: both stand against the walls on tiles the
 * cottage's solid part already blocks, so no tile changes.
 */
function paintCottageDetails(
  env: MapArtEnv,
  at: ReturnType<typeof placeCottage>,
): void {
  const d = COTTAGE_DETAILS;
  const stand = (
    key: string,
    spot: { x: number; feetY: number; w: number },
    foot: number,
  ) => {
    if (!env.scene.textures.exists(key)) return;
    const feet = at.top + spot.feetY;
    env.add(
      footShadow(
        env.scene,
        at.left + spot.x + spot.w / 2,
        feet,
        foot,
        env.season,
      ),
    );
    // The sheet's foot point is the picture's bottom middle pixel; stand it on a whole pixel.
    const image = env.scene.add.image(
      at.left + spot.x + Math.floor(spot.w / 2),
      feet,
      key,
    );
    env.add(footOrigin(image, key).setDepth(sortDepth(feet)));
  };
  stand(glimpseKey("water-butt-spring", env.season), d.butt, 13);
  stand(glimpseKey("woodpile-spring", env.season), d.woodpile, 18);
  setCottageDetails(env.scene, {
    smoke: { x: at.left + d.smoke.x, y: at.top + d.smoke.y },
    windows: d.windows.map((w) => ({ x: at.left + w.x, y: at.top + w.y })),
    spill: d.windows.map((w) => ({
      x: at.left + w.x + 4,
      y: at.top + COTTAGE_ART.baseRow + 4,
    })),
  });
}

/**
 * The shipping bin's drawn picture (note 119 step 11.4) on a farm map in spring, when
 * the crops sheet gave it: a depth sorted picture standing on each bin tile, whose
 * cells are returned so they are not stamped. Look only: the tile blocks as before.
 */
function paintBin(env: MapArtEnv): string[] {
  const key = `bin-${env.season}`;
  if (!isFarmMap(env.mapId) || !hasGlimpseArt(env.season)) return [];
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
      const foot = objectShadowWidth(key);
      if (foot !== undefined)
        env.add(
          footShadow(
            env.scene,
            (x + 0.5) * ts,
            (y + 1) * ts - 1,
            foot,
            env.season,
          ),
        );
      cells.push(`${x},${y}`);
    }
  return cells;
}
