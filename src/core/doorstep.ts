import { unbuiltDoor } from "./actions";
import { isOutdoorMap, outdoorWorld } from "./blocking";
import { resolveMapId } from "./farmtypes";
import { festivalGateHolds } from "./festivals";
import type { Exit, FarmMap } from "./map";
import type { GameState } from "./save";
import { shopDoorOpen } from "./shophours";
import { maps } from "../content/maps";

/**
 * Doors under the player's feet (note 146 G24): which exits are walked onto, and which
 * stop the farmer on the step in front so nobody vanishes behind the building picture.
 */

/** True for an exit on the map's edge. */
const onEdge = (map: FarmMap, e: Exit): boolean =>
  e.x === 0 || e.y === 0 || e.x + e.w >= map.width || e.y + e.h >= map.height;

/** True for a gap in the map's edge that leads outdoors, however narrow: a trail, not a door. */
const isTrail = (map: FarmMap, e: Exit): boolean =>
  onEdge(map, e) && isOutdoorMap(maps.get(e.map), e.map);

/**
 * True for an exit you walk onto: one on the map edge that leads to open land, however
 * narrow (note 147 W3), or any edge exit inside a building, or its door (leaving).
 * Going into a building still needs the door opened (click or Action), except an open shop door (note 139).
 * The gate to a festival map is walked through on its day (note 82 decision 11).
 */
export function isWalkThrough(
  g: GameState,
  map: FarmMap,
  mapId: string,
  e: Exit,
): boolean {
  const outside = outdoorWorld(map, mapId);
  // Rebuilt interiors keep their door a tile inside the walls, so the way out is the exit named "door".
  // The farm house's cellar doorway is walked through the same way (owner, 2026-12-13).
  if (!outside && (e.id === "door" || e.id === "cellar")) return true;
  // An open shop door is walked through, no click (note 139 ruling 2); a shut one still needs the click.
  if (outside && shopDoorOpen(g, mapId, e.id)) return true;
  if (e.requires && festivalGateHolds(g.day.clock.day).includes(e.requires))
    return true;
  return onEdge(map, e) && (!outside || isTrail(map, e));
}

/**
 * True on the tile of a door that must be opened by hand: the farmer stops in front of it.
 * The site of a coop or barn not built yet is plain ground. Only the player's own walking and
 * tap routes read this; villagers and animals keep their own rules.
 */
export function doorStops(
  g: GameState,
  map: FarmMap,
  mapId: string,
  x: number,
  y: number,
): boolean {
  const e = map.exitAt(x, y);
  return (
    !!e &&
    !unbuiltDoor(g, e) &&
    !isTrail(map, e) &&
    !isWalkThrough(g, map, mapId, e)
  );
}

/**
 * Where an exit comes out on its built map. Undefined for a mine floor, which is made from the
 * day and the floor and is not in the map list (the ladder up from floor 2 and deeper).
 */
export function exitLanding(e: Exit, farmType: string) {
  const id = resolveMapId(e.map, farmType);
  return maps.ids.includes(id) ? maps.get(id).entry(e.entry) : undefined;
}
