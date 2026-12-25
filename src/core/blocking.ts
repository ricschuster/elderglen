import { barnBlocks, coopBlocks, siloBlocks, stableBlocks } from "./animals";
import { HALL_ART_MAP, hallRegionStates, hallTileBlocked } from "./hall-art";
import { doorstopAt } from "./storyscenes";
import { isNoteStone } from "./ending";
import { LEVER_KIND } from "./danger";
import { furnitureById } from "./furniture";
import { potAt } from "./gardenpot";
import { gateOpen, parseGate } from "./gates";
import { horseBlocks } from "./horse";
import { logCleared } from "./logs";
import { isAreaMap } from "./areas";
import { isFarmMap } from "./farmtypes";
import { lightMapKey } from "./lights";
import { mineFloorOf } from "./mines";
import type { FarmMap } from "./map";
import { storeOf } from "./mapstore";
import { pondBlocks } from "./pond";
import type { Rocks } from "./rocks";
import type { GameState } from "./save";
import { rodAt } from "./lightning";

/** What the blocking rules read: the state, the map and two scene-held facts. */
export interface BlockWorld {
  state: GameState;
  map: FarmMap;
  mapId: string;
  /** The rocks on this map: the farm's, or this mine floor's. */
  rocks: Rocks | undefined;
  /** True when this tile is shut by a festival setting up. */
  festivalShut: (x: number, y: number) => boolean;
}

/** True on a map with the farm's soil: its trees, weeds, forage and machines live here. */
export function outdoorSoil(map: FarmMap): boolean {
  return map.hasSoil && !map.indoors;
}

/** Outdoor maps with no soil and no `wild` property: the village outdoors and the festival hedge (note 129, N3). */
const OPEN_AIR_MAPS: ReadonlySet<string> = new Set([
  "green",
  "hedge",
  "hedge-even",
  "hearthwell",
  "outpost",
]);

/**
 * True when the map is open to the sky, so the outdoor night, the rain and the dusk lamps apply.
 * Tiled maps only mark `indoors` on the greenhouse and `wild` on the areas, so interiors have no
 * marker; the test is positive: a farm soil map, a `wild` area, or a listed village or festival
 * outdoor map. A mine floor is never open air.
 */
export function isOutdoorMap(map: FarmMap, mapId: string): boolean {
  if (map.indoors || mineFloorOf(mapId) !== undefined) return false;
  return map.hasSoil || map.wild || OPEN_AIR_MAPS.has(mapId);
}

/** True outdoors on the farm or an area map: the map whose trees, rocks and forage are the state's. */
export function outdoorWorld(map: FarmMap, mapId: string): boolean {
  return !map.indoors && (map.hasSoil || isAreaMap(mapId));
}

/** True on a gated bedroom door the player has not earned the hearts for yet. */
export function gateShut(
  state: GameState,
  map: FarmMap,
  mapId: string,
  x: number,
  y: number,
): boolean {
  const g = map.gateAt(x, y);
  if (!g) return false;
  const rule = parseGate(g.rule);
  if (!rule) return false;
  return !gateOpen(mapId, rule, (id) => state.friendship.hearts(id));
}

/** True on the furnace tile once the smith has given it. */
function furnaceAt(state: GameState, map: FarmMap, x: number, y: number) {
  return state.furnace.gifted && map.serviceAt(x, y)?.kind === "furnace";
}

/** A placed piece blocks movement, except a bed, which is walked into (note 134 ruling 2). */
function furnitureBlocks(
  state: BlockWorld["state"],
  mapId: string,
  x: number,
  y: number,
): boolean {
  const piece = state.furniture.pieceAt(mapId, x, y);
  return !!piece && furnitureById(piece.id)?.kind !== "bed";
}

/** True on a hall tile held by a piece of the room's current state (restored furniture, ruined wreckage). */
function hallBlocks(state: GameState, mapId: string, x: number, y: number) {
  // The note's stone in the Secret Woods is a stone (note 113).
  if (isNoteStone(mapId, x, y)) return true;
  if (mapId !== HALL_ART_MAP) return false;
  if (doorstopAt(state, mapId, x, y)) return true;
  const done = new Set(state.hall.completedRooms.map((r) => r.id));
  return hallTileBlocked(hallRegionStates(done), x, y);
}

/**
 * True if the farmer cannot stand on the tile: a wall, tree, rock, machine or
 * a horse left standing there (never one that is ridden or at the stable).
 */
export function tileBlocked(w: BlockWorld, x: number, y: number): boolean {
  return tileBlockedNoHorse(w, x, y) || horseBlocks(w.state, w.mapId, x, y);
}

export function tileBlockedNoHorse(
  w: BlockWorld,
  x: number,
  y: number,
): boolean {
  const { state, map, mapId } = w;
  const store = storeOf(state, map.indoors);
  const log = map.logAt(x, y);
  return (
    map.isBlocked(x, y) ||
    gateShut(state, map, mapId, x, y) ||
    w.festivalShut(x, y) ||
    (log !== undefined && !logCleared(state, log)) ||
    (outdoorWorld(map, mapId) && state.trees.blocks(x, y)) ||
    !!store.fruitTrees.at(x, y) ||
    !!store.teaBushes.at(x, y) ||
    !!w.rocks?.at(x, y) ||
    // Wood on the ground is in the way like stones; weeds are walked through (note 146 G20).
    (outdoorWorld(map, mapId) && state.twigs.at(x, y)) ||
    furnaceAt(state, map, x, y) ||
    coopBlocks(state, mapId, x, y) ||
    barnBlocks(state, mapId, x, y) ||
    siloBlocks(state, mapId, x, y) ||
    stableBlocks(state, mapId, x, y) ||
    pondBlocks(state, mapId, x, y) ||
    furnitureBlocks(state, mapId, x, y) ||
    hallBlocks(state, mapId, x, y) ||
    !!state.casks.at(x, y, mapId) ||
    !!state.chests.at(mapId, x, y) ||
    !!state.placed.covering(lightMapKey(mapId), x, y) ||
    (isFarmMap(mapId) && !!rodAt(state, x, y)) ||
    map.serviceAt(x, y)?.kind === "camp-chest" ||
    map.serviceAt(x, y)?.kind === LEVER_KIND ||
    !!store.sprinklers.at(x, y) ||
    !!potAt(state, map, x, y) ||
    (outdoorSoil(map) && !!state.machines.at(x, y)) ||
    !!state.indoorMachines.get(x, y, mapId)
  );
}
