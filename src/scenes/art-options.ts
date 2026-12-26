import type Phaser from "phaser";
import { mapFiles, maps } from "../content/maps";
import {
  BARN_MAP,
  barnVisibleTier,
  COOP_MAP,
  coopVisibleTier,
} from "../core/animals";
import { bridgeState } from "../core/bridge";
import { hallRestored } from "../core/bundles";
import { dateOf } from "../core/calendar";
import { resolveMapId } from "../core/farmtypes";
import { festivalHolds } from "../core/festivalroutes";
import { homeHoldsOf, homeVisibleTier } from "../core/homes";
import { houseHolds, houseSpouse, isHouseMap, resumeAt } from "../core/house";
import { layersAtTier, type FarmMap, type TiledMapJson } from "../core/map";
import { START, baseMapId } from "../core/maps";
import { mineFloorOf } from "../core/mines";
import { marketHolds } from "../core/nightmarket";
import type { GameState } from "../core/save";
import { holdsOf } from "../core/worldflags";
import type { WayOut } from "../core/ways";
import { BakeAhead } from "./bake-ahead";
import type { MapArtOptions } from "./mapart";

/** What the map painter is told, from the game's state alone (note 147 W3). */

export function buildingTier(state: GameState, id: string): number {
  if (isHouseMap(id)) return homeVisibleTier(state, id);
  if (id === COOP_MAP) return coopVisibleTier(state.animals.tier);
  if (id === BARN_MAP) return barnVisibleTier(state.animals.barnTier);
  return 0;
}

/**
 * The house conditions on a map: the farmhouse's own, or for a guest's cabin its owner's tier
 * and renovations (note 110). On any other map the farmhouse's (they only matter on a house map).
 */
export function houseHoldsHere(state: GameState, id: string): string[] {
  if (id.startsWith("house@"))
    return homeHoldsOf(state, id, houseSpouse(state));
  return houseHolds(state.houseTier, houseSpouse(state), state.houseRenos);
}

/** The holds a map is drawn and walked by on the day it is entered. */
export function drawnHolds(state: GameState, id: string): Set<string> {
  const day = state.day.clock.day;
  const holds = holdsOf(state);
  // The house's spouse, renovation and corner stair layers bake into the map
  // (collision too), so its holds must be here and not only in `refreshHolds`.
  // A renovation is ordered at the carpenter's, so the house is rebuilt on entry.
  for (const h of houseHoldsHere(state, id)) holds.add(h);
  // A festival day shows its layout on the map (note 82).
  for (const h of festivalHolds(day, hallRestored(state.hall))) holds.add(h);
  // The Winter Night Market's stalls stand all three days (note 14).
  for (const h of marketHolds(day)) holds.add(h);
  return holds;
}

/** What the map painter is told of a map as it is now. */
export function artOptions(
  state: GameState,
  id: string,
  json: TiledMapJson,
  holds: ReadonlySet<string>,
): MapArtOptions {
  return {
    mapId: id,
    json,
    layers: layersAtTier(json, buildingTier(state, id), holds).filter(
      (layer) => layer.type === "tilelayer" && layer.visible !== false,
    ),
    // Every map under the sky has an `objects` layer; interiors and caves do not.
    outdoors: json.layers.some((layer) => layer.name === "objects"),
    floor: mineFloorOf(id),
    season: dateOf(state.day.clock.day).season,
    houseTier: state.houseTier,
    hallRestored: hallRestored(state.hall),
    bridge: bridgeState(state),
  };
}

/** `artOptions` of a map to paint ahead: undefined for one that is not outdoors. */
export function aheadOptions(
  state: GameState,
  id: string,
): MapArtOptions | undefined {
  const json = mapFiles[baseMapId(id)];
  const options = json && artOptions(state, id, json, drawnHolds(state, id));
  return options?.outdoors ? options : undefined;
}

/** Past the ways out of a house: those of the map it stands on count as this much farther. */
const NEXT_DOOR = 1000;

const indoors = (id: string): boolean =>
  !mapFiles[id]?.layers.some((layer) => layer.name === "objects");

/** The ways out of a map from a tile, and from indoors those of the map outside as well. */
export function waysOut(
  map: FarmMap,
  here: string,
  farmType: string,
  at: { x: number; y: number },
): WayOut[] {
  const from = (m: FarmMap, x: number, y: number, plus: number): WayOut[] =>
    m.exits.map((e) => {
      const dx = Math.max(e.x - x, 0) + Math.min(e.x + e.w - 1 - x, 0);
      const dy = Math.max(e.y - y, 0) + Math.min(e.y + e.h - 1 - y, 0);
      return { map: resolveMapId(e.map, farmType), dx: dx + plus, dy };
    });
  const out = from(map, at.x, at.y, 0);
  if (!indoors(baseMapId(here))) return out;
  for (const e of map.exits) {
    const id = resolveMapId(e.map, farmType);
    if (indoors(id)) continue;
    const outside = maps.get(id);
    const entry = outside.entries.find((n) => n.name === e.entry);
    if (entry) out.push(...from(outside, entry.x, entry.y, NEXT_DOOR));
  }
  return out;
}

/** Paints ahead from the title: the map a game goes on at, then those next to it. */
export function warmUp(scene: Phaser.Scene, state: GameState): BakeAhead {
  const at: { map: string; entry: string; x?: number; y?: number } =
    resumeAt(state) ?? START;
  const start = resolveMapId(at.map, state.farmType);
  const ways: WayOut[] = [{ map: start, dx: 0, dy: 0 }];
  if (mapFiles[start]) {
    const map = maps.get(start);
    const entry = map.entries.find((e) => e.name === at.entry);
    const from = { x: at.x ?? entry?.x ?? 0, y: at.y ?? entry?.y ?? 0 };
    ways.push(...waysOut(map, start, state.farmType, from));
  }
  return new BakeAhead(
    scene,
    () => ways,
    (id) => aheadOptions(state, id),
  );
}
