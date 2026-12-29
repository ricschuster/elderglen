// Furniture and decor in any house (note 110, owner 2026-11-25): any player may stand a piece or paper a room in
// the farmhouse or any cabin they are standing in, not only their own, and whoever lifts a piece gets it in their
// own pack (a placed piece keeps no owner). The rules are the host's own (`placeFurniture`, `applyDecor`,
// `pickUpFurniture`), run as the sender on the home the intent names. Free of Phaser and the DOM.
import { maps } from "../content/maps";
import type { Outcome } from "./actions";
import { asPlayer } from "./asplayer";
import { chestById, pickUpChest, placeChest } from "./chests";
import { CASK, handOnCask, placeCask } from "./cask";
import { handOnMachine, placeMachine } from "./machines";
import { machineById } from "./processing";
import { applyDecor, decorById } from "./decor";
import {
  anchorFromFaced,
  canStand,
  footprintSize,
  footprintTiles,
  furnitureById,
  pickUpFurniture,
  placeFurniture,
} from "./furniture";
import type { Facing } from "./movement";
import {
  HOUSE_MAP,
  houseHolds,
  houseSpouse,
  houseVisibleTier,
  isHouseMap,
} from "./house";
import { isLight, lightAt, pickUpLight, placeLight } from "./lights";
import type { FarmMap } from "./map";
import type { Intent } from "./protocol";
import { bedOwnerProblem, homeData } from "./homes";
import { LOCAL_PLAYER, type PlayerId } from "./players";
import type { GameState } from "./save";

/** The intent kinds this file serves. */
export const HOME_PLACE_KINDS = new Set(["home-place", "home-pickup"]);

const isTile = (v: unknown): v is number =>
  typeof v === "number" && Number.isInteger(v) && v >= 0 && v < 4096;

/** The walkable map of a home as its owner has it built (their tier and renovations), or undefined if there is no such home. */
export function homeMapOf(g: GameState, mapId: string): FarmMap | undefined {
  const d = homeData(g, mapId);
  if (!d) return undefined;
  const holds = new Set(
    houseHolds(d.tier, d.owner === LOCAL_PLAYER && houseSpouse(g), d.renos),
  );
  return maps.getWith(HOUSE_MAP, holds, houseVisibleTier(d.tier));
}

/** The pieces note 154 made bigger or hung on the wall: an older save's may no longer fit where it stands. */
const RESIZED_154: ReadonlySet<string> = new Set([
  "harvest-bench",
  "sleigh-bench",
  "warm-rug",
  "frost-shelf",
  "market-fireplace",
  "winter-wreath",
  "pine-garland",
  "lantern-string",
]);

/**
 * After a load: a resized piece that no longer fits where it stands (a wall, a door, a chest or a light under
 * its new footprint, or a wall piece on the floor) goes to the stash (note 130, F1). Overlaps between pieces
 * are the store's own check.
 */
export function stashMisfits(g: GameState): void {
  for (const id of RESIZED_154)
    for (const p of g.furniture.all(id)) {
      const map = homeMapOf(g, p.map);
      if (!map) continue;
      const def = furnitureById(p.id);
      const rot = p.rot ?? 0;
      g.furniture.removeRecord(p);
      const covered =
        !def?.wall &&
        !def?.rug &&
        footprintTiles(p.x, p.y, def, rot).some(
          (t) => g.chests.at(p.map, t.x, t.y) || lightAt(g, p.map, t.x, t.y),
        );
      if (!covered && canStand(g, map, p.map, p.x, p.y, p.id, rot)) {
        g.furniture.add(p.map, p.x, p.y, p.id, rot);
        if (p.lit) g.furniture.recordAt(p.map, p.x, p.y)!.lit = true;
      } else g.furniture.stash.push(p.id);
    }
}

const outcome = (o: Outcome): string | undefined =>
  o.ok ? undefined : o.reason;

/**
 * Apply `home-place {map, x, y, item}` (a furniture piece, chest, light, machine, cask, or a wallpaper or flooring from the sender's pack) or
 * `home-pickup {map, x, y}` (a piece into the sender's pack). `null` when the kind is not one of these.
 */
export function applyHomePlace(
  g: GameState,
  by: PlayerId,
  intent: Intent,
): string | undefined | null {
  if (!HOME_PLACE_KINDS.has(intent.kind)) return null;
  const { map: mapId, x, y, item } = intent;
  if (typeof mapId !== "string" || mapId.length > 80 || !isHouseMap(mapId))
    return "There is no home here.";
  if (!isTile(x) || !isTile(y)) return `bad ${intent.kind}`;
  const map = homeMapOf(g, mapId);
  if (!map) return "There is no home here.";
  if (intent.kind === "home-pickup") {
    // Only the one who lives here moves their bed (note 134 ruling 3).
    const notYours = bedOwnerProblem(g, by, mapId, x, y);
    if (notYours !== undefined) return notYours;
    return asPlayer(g, by, () => {
      // A light, then a chest (the host's rule: empty only), then a furniture piece.
      if (isLight(lightAt(g, mapId, x, y)?.id))
        return outcome(pickUpLight(g, mapId, x, y));
      if (g.chests.at(mapId, x, y)) return outcome(pickUpChest(g, mapId, x, y));
      // A machine (its batch is collected if done, else it is lifted with its input) or a cask (a good out, else the cask up).
      if (g.indoorMachines.get(x, y, mapId))
        return outcome(handOnMachine(g, x, y, mapId));
      if (g.casks.at(x, y, mapId)) return outcome(handOnCask(g, x, y, mapId));
      return outcome(pickUpFurniture(g, mapId, x, y));
    });
  }
  if (typeof item !== "string") return "bad home-place";
  return asPlayer(g, by, () => {
    if (decorById(item)) return outcome(applyDecor(g, mapId, x, y, item));
    if (isLight(item)) return outcome(placeLight(g, map, mapId, x, y, item));
    if (chestById(item)) return outcome(placeChest(g, map, mapId, x, y, item));
    if (item === CASK) return outcome(placeCask(g, map, x, y, mapId));
    if (machineById(item))
      return outcome(placeMachine(g, map, x, y, item, mapId));
    if (furnitureById(item)) {
      // The faced tile is sent; the facing (optional, default down) puts the footprint away from the player.
      const f = intent.facing;
      const facing: Facing =
        f === "up" || f === "left" || f === "right" ? f : "down";
      const rot = typeof intent.rot === "number" ? intent.rot : 0;
      const [w, d] = footprintSize(furnitureById(item), rot);
      const a = anchorFromFaced({ x, y }, facing, w, d);
      return outcome(placeFurniture(g, map, mapId, a.x, a.y, item, rot));
    }
    return "That cannot be placed.";
  });
}
