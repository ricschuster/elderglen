import { cabinBlockers } from "./cabinmove";
import { cabinDoorTile, cabinMailboxTile, cabinRect } from "./cabins";
import type { FarmMap } from "./map";
import {
  doorAt,
  footprintAt,
  keepsFront,
  placedFootprint,
  placementBlockers,
  type Blocker,
  type Placeable,
} from "./placement";
import { POND_FOOTPRINT, pondBlockers, pondOrderProblem } from "./pond";
import type { GameState } from "./save";
import type { Rect } from "./view";

/**
 * Placing a building on the real farm (`docs/design/160_building_placing_view.md`): where the spot starts, how
 * the view moves, what a click means and what the sign says. Pure: nothing here changes the game's state.
 */

/** What the player places: a building, the fish pond (note 93), or a guest's cabin to move (note 110). */
export type Thing = Placeable | "pond" | "cabin";

interface Tile {
  x: number;
  y: number;
}

/** The tiles a thing covers with its top left on a tile. */
export function thingRect(thing: Thing, x: number, y: number): Rect {
  if (thing === "pond") return { x, y, ...POND_FOOTPRINT };
  if (thing === "cabin") return cabinRect({ x, y });
  return footprintAt(thing, x, y);
}

/** Where the thing being moved stands now, if it does. */
export function standingRect(
  g: GameState,
  mapId: string,
  thing: Thing,
  cabin?: number,
): Rect | undefined {
  if (thing === "pond") return undefined;
  if (thing !== "cabin") return placedFootprint(g, thing, mapId);
  const c = g.cabins?.cabins.find((c) => c.id === cabin);
  return c && cabinRect(c);
}

/** One square of the spot. */
export interface Square extends Tile {
  free: boolean;
}

/** The spot as the player sees it: its squares, if all of it is free, and the words for it. */
export interface Spot {
  squares: Square[];
  free: boolean;
  line: string;
}

/** What is in the way, in words. */
function wayLine(blockers: readonly Blocker[]): string {
  const { why } = blockers[0]!;
  const more = blockers.length - 1;
  const rest =
    more > 0
      ? ` ${more} more ${more > 1 ? "squares are" : "square is"} red.`
      : "";
  const place = /^(it would|too close|that is|the ground|the edge)/.test(why);
  return `${place ? "Not here" : "In the way"}: ${why}.${rest}`;
}

/** Judge a spot by the rules of note 60: the footprint, and the tiles that must stay free beside it. */
export function judgeSpot(
  g: GameState,
  map: FarmMap,
  mapId: string,
  thing: Thing,
  x: number,
  y: number,
  cabin = 0,
): Spot {
  const r = thingRect(thing, x, y);
  const tiles: Tile[] = [];
  for (let ty = r.y; ty < r.y + r.h; ty++)
    for (let tx = r.x; tx < r.x + r.w; tx++) tiles.push({ x: tx, y: ty });
  let blockers: readonly Blocker[];
  let refused: string | undefined;
  if (thing === "pond") {
    blockers = pondBlockers(g, map, mapId, x, y);
    // A pond also needs its price in hand.
    refused = pondOrderProblem(g);
  } else if (thing === "cabin") {
    blockers = cabinBlockers(g, map, mapId, cabin, x, y);
    const door = cabinDoorTile({ x, y });
    tiles.push({ x: door.x, y: door.y + 1 }, cabinMailboxTile({ x, y }));
  } else {
    blockers = placementBlockers(g, map, mapId, thing, x, y);
    const door = doorAt(thing, x, y);
    if (keepsFront(thing)) tiles.push({ x: door.x, y: door.y + 1 });
  }
  const free = blockers.length === 0 && refused === undefined;
  // A spot that would shut a way in, or that cannot be paid, is no good as a whole.
  const none = !free && !blockers.some((b) => !b.why.startsWith("it would"));
  const bad = new Set(blockers.map((b) => `${b.x},${b.y}`));
  return {
    squares: tiles.map((t) => ({
      ...t,
      free: !none && !bad.has(`${t.x},${t.y}`),
    })),
    free,
    line: free
      ? "This spot is free."
      : blockers.length > 0
        ? wayLine(blockers)
        : refused!,
  };
}

/** The nearest spot that is whole on the farm, with a row left in front. */
export function clampSpot(
  spot: Tile,
  size: { w: number; h: number },
  map: { width: number; height: number },
): Tile {
  const fit = (v: number, most: number) => Math.max(0, Math.min(v, most));
  return {
    x: fit(spot.x, map.width - size.w),
    y: fit(spot.y, map.height - size.h - 1),
  };
}

/** The spot whose middle lies under a tile, for the mouse. */
export const spotUnder = (
  tile: Tile,
  size: { w: number; h: number },
): Tile => ({
  x: tile.x - Math.floor(size.w / 2),
  y: tile.y - Math.floor(size.h / 2),
});

/** Rows kept between the house door and a new building's first spot, its roof's room. */
const YARD = 3;

/** The spot the view opens on: where the thing stands, else in front of the farm house (or the farm's middle). */
export function firstSpot(
  stands: Tile | undefined,
  door: Tile | undefined,
  size: { w: number; h: number },
  map: { width: number; height: number },
): Tile {
  if (stands) return clampSpot(stands, size, map);
  const from = door
    ? { x: door.x - Math.floor(size.w / 2), y: door.y + YARD }
    : {
        x: Math.floor((map.width - size.w) / 2),
        y: Math.floor((map.height - size.h) / 2),
      };
  return clampSpot(from, size, map);
}

/** What a press on the farm does. */
export type Press = "build" | "refuse" | "move" | "drag" | "pan";

/**
 * A mouse builds where it points, or says why not; a click away from the shown spot (after the arrow keys) only
 * brings the spot there. A finger never builds: it drags the spot, or the view when it starts away from it.
 */
export function pressMeans(p: {
  touch: boolean;
  onSpot: boolean;
  free: boolean;
}): Press {
  if (p.touch) return p.onSpot ? "drag" : "pan";
  if (!p.onSpot) return "move";
  return p.free ? "build" : "refuse";
}

/** The way the view moves for a pointer at (x, y) in a window: -1, 0 or 1 each way, within `rim` of an edge. */
export function edgePush(
  x: number,
  y: number,
  w: number,
  h: number,
  rim: number,
): Tile {
  const way = (v: number, size: number) =>
    v < rim ? -1 : v >= size - rim ? 1 : 0;
  return { x: way(x, w), y: way(y, h) };
}

/** The view kept inside `bounds`, or centred on them when they are smaller. */
export function clampView(view: Rect, bounds: Rect): Rect {
  const fit = (v: number, size: number, from: number, room: number) =>
    room <= size
      ? from + (room - size) / 2
      : Math.max(from, Math.min(v, from + room - size));
  return {
    ...view,
    x: fit(view.x, view.w, bounds.x, bounds.w),
    y: fit(view.y, view.h, bounds.y, bounds.h),
  };
}

/** The view moved as little as it takes to show `r` with `room` round it (its middle, if it is too big). */
export function viewShowing(
  view: Rect,
  r: Rect,
  room: { x: number; top: number; bottom: number },
): Rect {
  const fit = (v: number, size: number, from: number, to: number) =>
    to - from > size
      ? (from + to - size) / 2
      : Math.max(to - size, Math.min(v, from));
  return {
    ...view,
    x: fit(view.x, view.w, r.x - room.x, r.x + r.w + room.x),
    y: fit(view.y, view.h, r.y - room.top, r.y + r.h + room.bottom),
  };
}
