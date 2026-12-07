import { glimpseKey } from "../core/artseason";
import { footOrigin } from "./ambient";
import { WOOD_CANOPY_DATA, FADE_ALONE_DATA } from "./art-terrain";
import { DEPTH, sortDepth } from "./depth";
import { footShadow } from "./shadows";
import { TILE, type MapArtEnv } from "./mapart";

/** The maps that draw the village building pictures. */
const VILLAGE_MAPS: readonly string[] = ["hearthwell"];

/** Lot region id to the spring picture key (note 127 C7); the hall is its own case. */
const LOT_KEYS: Readonly<Record<string, string>> = {
  library: "library-spring",
  "burrow-young": "burrow-young-spring",
  smithy: "smithy-spring",
  hatter: "hatter-spring",
  "general-store": "store-spring",
  "burrow-gardener": "burrow-gardener-spring",
  inn: "inn-spring",
  "burrow-retired": "burrow-retired-spring",
  outpost: "outpost-spring",
  healer: "healer-spring",
  sawmill: "sawmill-spring",
};

/** The shell tile ids a drawn picture replaces. */
const SHELL = [TILE.wall, TILE.roof, TILE.door];

interface Box {
  x: number;
  y: number;
  w: number;
  h: number;
}

/** The map's regions named `name`, in tiles. */
function regionOf(env: MapArtEnv, name: string): Box | undefined {
  for (const layer of env.json.layers) {
    if (layer.type !== "objectgroup") continue;
    for (const o of layer.objects ?? []) {
      if (o.name !== name) continue;
      const ts = env.ts;
      return {
        x: Math.round(o.x / ts),
        y: Math.round(o.y / ts),
        w: Math.round((o.width ?? 0) / ts),
        h: Math.round((o.height ?? 0) / ts),
      };
    }
  }
  return undefined;
}

/**
 * Draw the village buildings of Hearthwell as depth sorted pictures (note 127 C1 to C7):
 * each lot's picture stands with its anchor on the door's foot, and the lot's shell tiles
 * are returned so they are not stamped. A lot whose picture is missing keeps its shell.
 * The hall is the ruined or the restored set (hall, wing, forecourt).
 */
export function paintVillage(env: MapArtEnv): Set<string> {
  const skip = new Set<string>();
  // Once, on the layer that holds the shell tiles (the passes run on every layer).
  if (!VILLAGE_MAPS.includes(env.mapId) || env.layer.name !== "objects")
    return skip;
  const have = (key: string): boolean => env.scene.textures.exists(key);
  const season = (key: string): string => glimpseKey(key, env.season);

  const stand = (key: string, lot: Box): boolean => {
    if (!have(key)) return false;
    const { ts } = env;
    const doorY = lot.y + lot.h - 1;
    let doorX = lot.x + Math.floor(lot.w / 2);
    for (let x = lot.x; x < lot.x + lot.w; x++)
      if (env.tile(x, doorY) === TILE.door) {
        doorX = x;
        break;
      }
    const x = (doorX + 0.5) * ts;
    const y = (doorY + 1) * ts;
    const image = footOrigin(env.scene.add.image(x, y, key), key)
      .setDepth(sortDepth(y))
      .setData(WOOD_CANOPY_DATA, 0)
      .setData(FADE_ALONE_DATA, true);
    image.setData(WOOD_CANOPY_DATA, image.originY * image.height);
    env.add(image);
    env.add(footShadow(env.scene, x, y - 1, lot.w * ts * 0.8));
    return true;
  };

  const drawn = (lot: Box): void => {
    for (let y = lot.y; y < lot.y + lot.h; y++)
      for (let x = lot.x; x < lot.x + lot.w; x++)
        if (SHELL.includes(env.tile(x, y) as (typeof SHELL)[number]))
          skip.add(`${x},${y}`);
  };

  for (const [id, spring] of Object.entries(LOT_KEYS)) {
    const lot = regionOf(env, `lot-${id}`);
    if (lot && stand(season(spring), lot)) drawn(lot);
  }

  const hall = regionOf(env, "lot-hall");
  if (hall) paintHall(env, hall, stand, drawn, season);
  return skip;
}

function paintHall(
  env: MapArtEnv,
  hall: Box,
  stand: (key: string, lot: Box) => boolean,
  drawn: (lot: Box) => void,
  season: (key: string) => string,
): void {
  const state = env.hallRestored ? "restored" : "ruined";
  const hallKey = season(`long-table-${state}-spring`);
  if (!env.scene.textures.exists(hallKey)) return;
  const { ts } = env;
  stand(hallKey, hall);
  drawn(hall);
  const doorY = hall.y + hall.h - 1;
  let doorX = hall.x + Math.floor(hall.w / 2);
  for (let x = hall.x; x < hall.x + hall.w; x++)
    if (env.tile(x, doorY) === TILE.door) {
      doorX = x;
      break;
    }
  const cx = (doorX + 0.5) * ts;
  const footY = (doorY + 1) * ts;
  const hallWidth = env.scene.textures.get(hallKey).getSourceImage().width;
  // The wing's bottom right stands 22 px inside the hall picture's left edge, a hair behind it.
  const wingKey = season(`long-table-wing-${state}-spring`);
  if (env.scene.textures.exists(wingKey))
    env.add(
      footOrigin(
        env.scene.add.image(cx - hallWidth / 2 + 22, footY, wingKey),
        wingKey,
      ).setDepth(sortDepth(footY) - 0.001),
    );
  // The forecourt lies flat on the ground, under the figures.
  const court = regionOf(env, "forecourt");
  const courtKey = season(`long-table-forecourt-${state}-spring`);
  if (court && env.scene.textures.exists(courtKey))
    env.add(
      footOrigin(
        env.scene.add.image(cx, (court.y + court.h) * ts, courtKey),
        courtKey,
      ).setDepth(DEPTH.decal),
    );
}
