import { BOXES } from "./boxes";
import { maps } from "../content/maps";
import { isFarmMap } from "./farmtypes";
import { canStand, furnitureById, glowTile, isHearth } from "./furniture";
import { isHouseMap } from "./house";
import { barnVisibleTier, coopVisibleTier } from "./animals";
import { farmLantern, farmPlan } from "./farm-interior";
import { lampBuiltins, roomsOf } from "./interior-rooms";
import { HALL_ART_MAP, hallLamps, hallRegionStates } from "./hall-art";
import type { Outcome } from "./actions";
import { isClear } from "./actions";
import type { FarmMap } from "./map";
import { mineFloorOf } from "./mines";
import { FARM_STORE } from "./mapstore";
import { mayPlaceOn, placeableById, placeTag } from "./placeables";
import type { PlacedItem } from "./placedstore";
import type { GameState } from "./save";

/**
 * Placed lights (`docs/design/89_placement_system.md`, "Light"): torches,
 * campfires and braziers. A light is a placeable with a radius, kept in the
 * generic placed store under its map, and a glow the scene draws. The worn ring
 * feeds the same layer but is carried, not placed. A light never burns fuel and
 * never moves. Pure rules.
 */
const fail = (reason: string): Outcome => ({ ok: false, reason });

/** The key a map's lights are kept under: every farm map is the farm. */
export const lightMapKey = (mapId: string): string =>
  isFarmMap(mapId) ? FARM_STORE : mapId;

/** True when the item is a placeable light. */
export function isLight(id: string | undefined): boolean {
  return placeableById(id)?.kind === "light";
}

/** The light standing on a tile, if any. */
export function lightAt(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
): PlacedItem | undefined {
  return g.placed.get(lightMapKey(mapId), x, y);
}

/**
 * Stand a torch, campfire or brazier from the backpack on the faced tile. The
 * map must allow it (the place table), and the tile must be clear ground on the
 * farm or open floor elsewhere, with nothing placed there. Free.
 * `occupied` lets a scene add what the core cannot see, such as the rocks of a
 * mine floor.
 */
export function placeLight(
  g: GameState,
  map: FarmMap,
  mapId: string,
  x: number,
  y: number,
  id: string,
  occupied: (x: number, y: number) => boolean = () => false,
): Outcome {
  if (!isLight(id)) return fail("not a light");
  if (g.inventory.count(id) < 1) return fail("no light");
  const tag = placeTag(map, mapId);
  const free =
    tag === "farm" ? isClear(g, map, x, y) : canStand(g, map, mapId, x, y);
  if (
    !mayPlaceOn(id, tag) ||
    !free ||
    occupied(x, y) ||
    g.placed.covering(lightMapKey(mapId), x, y)
  )
    return fail("cannot place here");
  g.inventory.remove(id);
  g.placed.add(lightMapKey(mapId), { x, y, id });
  return { ok: true };
}

/** Fires the player lights and puts out by hand (note 129, ruling 6). The torch is always lit. */
const HAND_LIT = new Set(["campfire", "wood-brazier", "stone-brazier"]);

/** True for a campfire or brazier, which is placed unlit and lit by hand. */
export const isHandLit = (id: string | undefined): boolean =>
  id !== undefined && HAND_LIT.has(id);

/**
 * Whether a placed light burns now (note 129, rulings 5 and 6). A campfire or brazier burns when
 * its `lit` state is set. A lamp (`onlyAtNight`) burns once it is dusk outdoors, and always on a
 * mine floor. Anything else, the torch, is always lit. `darkOutdoors` is true from dusk, and
 * indoors, where there is no day to tell.
 */
export function isLitNow(
  g: GameState,
  placed: PlacedItem,
  mapId: string,
  darkOutdoors: boolean,
): boolean {
  void g;
  const light = placeableById(placed.id)?.light;
  if (!light) return false;
  if (isHandLit(placed.id)) return placed.state?.lit === true;
  if (!light.onlyAtNight) return true;
  return mineFloorOf(mapId) !== undefined || darkOutdoors;
}

/** What Action says when it has lit a fire, or put it out. */
export const fireLine = (id: string, lit: boolean): string =>
  `You ${lit ? "light" : "put out"} the ${id.replace(/-/g, " ")}.`;

/** Set a campfire or brazier lit or unlit. Setting what it already is changes nothing. */
export function setFire(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
  lit: boolean,
): Outcome {
  const fire = lightAt(g, mapId, x, y);
  if (!fire || !isHandLit(fire.id)) return fail("nothing to light");
  if (lit) fire.state = { ...fire.state, lit: true };
  else delete fire.state?.lit;
  if (fire.state && Object.keys(fire.state).length === 0) delete fire.state;
  return { ok: true, item: fire.id };
}

/** Light a campfire or brazier, or put it out. The torch and lamps have no switch. */
export function toggleFire(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
): Outcome {
  const lit = lightAt(g, mapId, x, y)?.state?.lit === true;
  return setFire(g, mapId, x, y, !lit);
}

/** Take a light up into the backpack. It stays if the pack is full. */
export function pickUpLight(
  g: GameState,
  mapId: string,
  x: number,
  y: number,
): Outcome {
  const light = lightAt(g, mapId, x, y);
  if (!light || !isLight(light.id)) return fail("nothing to act on");
  if (g.inventory.room(light.id) < 1) return fail("backpack full");
  g.placed.remove(lightMapKey(mapId), x, y);
  g.inventory.add(light.id);
  return { ok: true, item: light.id };
}

/** One glow in the light layer: a centre tile and a radius in tiles. */
export interface Glow {
  x: number;
  y: number;
  radius: number;
  /** True for a light that shows only after dusk. */
  onlyAtNight: boolean;
  /** True for a pool that keeps its falloff at dusk (`softPoolAlpha`): the wild maps' scenery. */
  soft?: boolean;
  /** What the middle of a soft pool lifts the light to, where it is not the usual warm cream. */
  colour?: readonly [number, number, number];
  /** How much of a soft pool's light comes through, 0 to 1; all of it if left out. */
  strength?: number;
  /** True for the worn ring, which moves with the player. */
  worn?: boolean;
}

/** The hall's lamp is the kingdom set's `lamp` (`interior-rooms.json` lamps), 16 by 24. */
const HALL_LAMP_FURNITURE = "dwarf-wall-lamp";
const HALL_LAMP_RADIUS = 2;
const HALL_LAMP_HEIGHT = 24;

/**
 * The light layer of a map: every placed light on it, plus the glow of the
 * worn ring around the player at `at`. Only lights that burn now are in it. The scene draws these.
 */
export function lightLayer(
  g: GameState,
  mapId: string,
  at?: { x: number; y: number },
  darkOutdoors = true,
): Glow[] {
  const out: Glow[] = [];
  for (const p of g.placed.each(lightMapKey(mapId))) {
    const light = placeableById(p.id)?.light;
    if (light && isLitNow(g, p, mapId, darkOutdoors))
      out.push({ x: p.x, y: p.y, ...light });
  }
  if (isHouseMap(mapId))
    for (const p of g.furniture.each(mapId)) {
      const radius = furnitureById(p.id)?.light;
      if (!radius) continue;
      const hearth = isHearth(p.id);
      if (hearth ? p.lit === true : darkOutdoors)
        out.push({ ...glowTile(p), radius, onlyAtNight: !hearth });
    }
  // The game boxes in the inn throw their own light after dark (notes 157, 171).
  if (darkOutdoors && maps.ids.includes(mapId))
    for (const { id } of BOXES) {
      const box = maps.get(mapId).services.find((s) => s.kind === id);
      if (box)
        out.push({
          x: box.x + 1,
          y: box.y,
          radius: furnitureById(id)!.light!,
          onlyAtNight: true,
        });
    }
  const rooms = darkOutdoors ? roomsOf(mapId) : undefined;
  if (rooms)
    // Built-in lamps light themselves at dusk, centred where a wall piece hangs (note 136 V5).
    for (const l of lampBuiltins(
      rooms.plan,
      rooms.set,
      (id) => furnitureById(id)?.light,
    ))
      out.push({
        ...l.light,
        radius: l.radius,
        onlyAtNight: true,
      });
  const farm = darkOutdoors ? farmPlan(mapId) : undefined;
  if (farm) {
    // The barn's and the coop's one lantern (note 142 N7a).
    const tier =
      farm.building === "coop"
        ? coopVisibleTier(g.animals.tier)
        : barnVisibleTier(g.animals.barnTier);
    const { x, y, radius } = farmLantern(farm, tier);
    out.push({ x, y, radius, onlyAtNight: true });
  }
  if (darkOutdoors && mapId === HALL_ART_MAP) {
    // The hall's built-in lamps (the kingdom set's wall lamp) burn in restored regions only (note 136 V6s1).
    const states = hallRegionStates(
      new Set(g.hall.completedRooms.map((r) => r.id)),
    );
    const radius =
      furnitureById(HALL_LAMP_FURNITURE)?.light ?? HALL_LAMP_RADIUS;
    for (const l of hallLamps(states))
      out.push({
        x: l.x / 16,
        y: (l.y + HALL_LAMP_HEIGHT) / 16 - 1,
        radius,
        onlyAtNight: true,
      });
  }
  const ring = g.equipment.lightRadius();
  if (at && ring > 0)
    out.push({
      x: at.x,
      y: at.y,
      radius: ring,
      onlyAtNight: false,
      worn: true,
    });
  return out;
}

/** True when a tile is inside the glow of any light in the layer. Tile distance, as bombs use. */
export function isLit(glows: readonly Glow[], x: number, y: number): boolean {
  return glows.some((l) => Math.hypot(l.x - x, l.y - y) <= l.radius);
}

/**
 * Lights set down on a mine floor go with the floor, which is rebuilt each
 * day, so the night clears them. The farm's and the wilds' stay.
 */
export function clearMineLights(g: GameState): void {
  for (const id of g.placed.mapIds())
    if (mineFloorOf(id) !== undefined)
      for (const p of [...g.placed.each(id)]) g.placed.remove(id, p.x, p.y);
}
