// The travel charms and the Homeward pin (note 156): used from the toolbar, they put the player at a place.
// Free of Phaser and the DOM.
import { maps } from "../content/maps";
import { resolveMapId } from "./farmtypes";
import { inPlaceOn } from "./festivalclock";
import { festivalShutLine, festivalStepShut, isFestivalMap } from "./festivals";
import { hallRestored } from "./bundles";
import { homeDoor, ownHomeMap } from "./homes";
import {
  HOME_CHARM,
  HOMEWARD_PIN,
  MOUNTAIN_CHARM,
  WARP_TOTEM_BEACH,
} from "./items";
import type { PlayerId } from "./players";
import type { GameState } from "./save";

type Place = "beach" | "mountain" | "home";

const ITEMS: Readonly<Record<string, { to: Place; kept?: true }>> = {
  [WARP_TOTEM_BEACH]: { to: "beach" },
  [MOUNTAIN_CHARM]: { to: "mountain" },
  [HOME_CHARM]: { to: "home" },
  [HOMEWARD_PIN]: { to: "home", kept: true },
};

export const isTravelItem = (id: string): boolean => Object.hasOwn(ITEMS, id);

/** The sand east of the delta's footbridge: anywhere on it counts as being at the Beach. */
export const BEACH = {
  map: "delta",
  at: { x: 72, y: 40 },
  zone: { x: 66, y: 20, w: 34, h: 32 },
};
/** Just below the mine's mouth. A tile and not the `from_mine` entry, which waits for the mines to open. */
export const MINE_SIDE = { map: "mountain", at: { x: 68, y: 13 } };
/** This close (in tiles) to where a charm would put you, and you are there already. */
const NEAR_HOME = 3;
const NEAR_MINE = 4;

export const ALREADY_THERE = "You are already there.";
export const NOT_AT_FESTIVAL = "Not during a festival.";

/** Where a charm is used: the map and the tile the player stands on. */
export interface TravelFrom {
  map: string;
  x: number;
  y: number;
}

/** Where `FarmScene.travel` is to go. */
export interface Trip {
  map: string;
  entry: string;
  at?: { x: number; y: number };
}

export type TripPlan = { trip: Trip } | { problem: string };

const near = (a: { x: number; y: number }, b: { x: number; y: number }) =>
  Math.max(Math.abs(a.x - b.x), Math.abs(a.y - b.y));

/** The trip and whether the player is there already. */
function destination(
  g: GameState,
  to: Place,
  from: TravelFrom,
  who: PlayerId,
): { trip: Required<Trip>; there: boolean } {
  if (to === "beach") {
    const z = BEACH.zone;
    return {
      trip: { map: BEACH.map, entry: "from_hearthwell", at: BEACH.at },
      there:
        from.map === BEACH.map &&
        from.x >= z.x &&
        from.x < z.x + z.w &&
        from.y >= z.y &&
        from.y < z.y + z.h,
    };
  }
  if (to === "mountain")
    return {
      trip: { map: MINE_SIDE.map, entry: "from_hearthwell", at: MINE_SIDE.at },
      there:
        from.map === MINE_SIDE.map && near(from, MINE_SIDE.at) <= NEAR_MINE,
    };
  // The farmhouse door, or a guest's own cabin door.
  const door = homeDoor(g, who);
  const map = resolveMapId(door.map, g.farmType);
  const at = door.at ?? maps.get(map).entry(door.entry)!;
  return {
    trip: { map, entry: door.entry, at: { x: at.x, y: at.y } },
    there:
      from.map === ownHomeMap(g, who) ||
      (from.map === map && near(from, at) <= NEAR_HOME),
  };
}

/** Where the held item would take player `who`, or why not. Changes nothing. */
export function planTrip(
  g: GameState,
  item: string,
  from: TravelFrom,
  who: PlayerId,
): TripPlan {
  const def = isTravelItem(item) ? ITEMS[item]! : undefined;
  if (!def || g.inventory.count(item) < 1)
    return { problem: "You do not have that." };
  if (g.day.over) return { problem: "It is too late for that today." };
  const hall = hallRestored(g.hall);
  if (isFestivalMap(from.map) || inPlaceOn(g, from.map, hall))
    return { problem: NOT_AT_FESTIVAL };
  const { trip, there } = destination(g, def.to, from, who);
  if (there) return { problem: ALREADY_THERE };
  // A place being set up for a festival is shut, as it is on foot (note 82 decision 12).
  const { day, minutes } = g.day.clock;
  if (festivalStepShut(day, minutes, from, { map: trip.map, ...trip.at }, hall))
    return { problem: festivalShutLine(day) };
  return { trip };
}

/** Plan the trip and, when it can be made, use one charm up. The pin is never used up. */
export function useTravel(
  g: GameState,
  item: string,
  from: TravelFrom,
  who: PlayerId,
): TripPlan {
  const plan = planTrip(g, item, from, who);
  if ("trip" in plan && !ITEMS[item]!.kept) g.inventory.remove(item, 1);
  return plan;
}
