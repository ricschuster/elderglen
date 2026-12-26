import { glimpseKey, hasGlimpseArt } from "../core/artseason";
import {
  COTTAGE_ART,
  COTTAGE_DETAILS,
  cottageBaseKey,
  cottageDraws,
  cottageKey,
  cottageOverlayKey,
  cottageOverlays,
  cottageSmokeSpots,
  cottageWindowSpots,
  houseOf,
  placeCottage,
} from "../core/cottage";
import {
  addPerchPicture,
  cornerOrigin,
  footOrigin,
  setCottageDetails,
} from "./ambient";
import { paintBoundaries } from "./art-boundaries";
import { paintCliff } from "./art-cliff";
import { paintFences } from "./art-fence";
import { paintVillage } from "./art-village";
import { paintWildCliffs } from "./art-wildcliff";
import {
  FADE_ALONE_DATA,
  FADE_FOLLOW_DATA,
  WOOD_CANOPY_DATA,
} from "./art-terrain";
import { sortDepth, tileDepth } from "./depth";
import { footShadow, propShadow } from "./shadows";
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
 * shipping bin as its drawn picture on the spring farm (step 11.4). The wall masses of the
 * wild maps draw as cliffs (note 147 E2); what is left over keeps the one picture tiles.
 */
export const structuresPass: MapArtPass = {
  paint(env) {
    if (!env.outdoors) return;
    const skip = paintCottage(env);
    const cliff = paintCliff(env);
    for (const cell of cliff) skip.add(cell);
    for (const cell of paintBin(env)) skip.add(cell);
    for (const cell of paintVillage(env)) skip.add(cell);
    for (const cell of paintFences(env)) skip.add(cell);
    for (const cell of paintWildCliffs(env, skip)) skip.add(cell);
    for (const cell of sceneryCells(env)) skip.add(cell);
    if (skip.size === 0) stampPlaceholder(env, TILES_KEY, IDS);
    else stampRest(env, skip);
    paintBoundaries(env, cliff.size > 0);
  },
};

/** The cells a scenery piece stands on: its picture takes the placeholder tile's place (the festival sign). */
const sceneryCells = (env: MapArtEnv): string[] =>
  env.json.layers
    .flatMap((l) => l.objects ?? [])
    .filter((o) => (o.class ?? o.type) === "scenery")
    .map((o) => `${Math.floor(o.x / env.ts)},${Math.floor(o.y / env.ts)}`);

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
  // The tall cottage's key is the one the map and the collision ask for; the base drawn
  // is the low or the tall picture by house tier (note 125 step 6 A4).
  const sheetKey = cottageKey(env.season);
  const key = cottageBaseKey(env.season, env.houseTier);
  const hasSheet =
    env.scene.textures.exists(sheetKey) && env.scene.textures.exists(key);
  if (!cottageDraws({ mapId: env.mapId, houseTier: env.houseTier, hasSheet }))
    return none;
  const house = houseOf(env.json);
  if (!house) return none;
  // Placed in the picture's own pixels: the sheet cell is padded around it (the cells
  // grew to 288 by 224 for the village buildings), so the cell's anchor is not a picture row.
  const at = placeCottage(house.door, env.ts, COTTAGE_ART);
  // The cottage casts a shadow along its base in every season (note 120 package 33b),
  // as wide as the house picture, not its sheet cell (padded to 288 for the village).
  env.add(footShadow(env.scene, at.x, at.y - 1, COTTAGE_ART.width * 0.9));
  // The sheet anchor is the door column on the bottom row: stand it there.
  const base = footOrigin(
    env.scene.add.image(at.left + COTTAGE_ART.doorX, at.y, key),
    key,
  )
    .setDepth(sortDepth(at.depthY))
    // The player behind the cottage sees through it, as behind a big tree.
    .setData(WOOD_CANOPY_DATA, at.fadeRow)
    // It fades on its own, as before, not in one picture with the trees.
    .setData(FADE_ALONE_DATA, true);
  env.add(base);
  // The tier's overlays (second chimney, window box, hatch, plinth) over the base, fading
  // with it (they take the base's alpha), a hair deeper so they sort just above it.
  const followers: Phaser.GameObjects.Image[] = [];
  for (const o of cottageOverlays(env.houseTier)) {
    const okey = cottageOverlayKey(o.name, env.season);
    if (!env.scene.textures.exists(okey)) continue;
    const image = cornerOrigin(
      env.scene.add.image(at.left + o.x, at.top + o.y, okey),
      okey,
    ).setDepth(sortDepth(at.depthY) + 0.001);
    env.add(image);
    followers.push(image);
  }
  base.setData(FADE_FOLLOW_DATA, followers);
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
    env.add(propShadow(env.scene, at.left + spot.x + spot.w / 2, feet, foot));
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
  const windows = cottageWindowSpots(env.houseTier);
  setCottageDetails(env.scene, {
    smokes: cottageSmokeSpots(env.houseTier).map((s) => ({
      x: at.left + s.x,
      y: at.top + s.y,
    })),
    windows: windows.map((w) => ({ x: at.left + w.x, y: at.top + w.y })),
    // The warm spill falls on the ground under the two ground windows only.
    spill: d.windows.map((w) => ({
      x: at.left + w.x + 7,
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
        env.add(propShadow(env.scene, (x + 0.5) * ts, (y + 1) * ts - 1, foot));
      cells.push(`${x},${y}`);
    }
  return cells;
}
