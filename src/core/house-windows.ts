import { houseVisibleTier, isHouseMap } from "./house";
import type { PlacedFurniture } from "./furniture";

/**
 * A window built into the farm house wall (note 135, built-in windows): x and the bottom face
 * row of its wall, in the current house frame, shown from tier `from` to tier `to`.
 */
export interface HouseWindow {
  name: string;
  x: number;
  y: number;
  from: number;
  to: number;
  /** Pixels right of the tile, to centre the window on a two tile wall (the lintel moves with it). */
  dx?: number;
}

/** The picture a built-in window shows when no bought window is hung over it. */
export const BUILT_IN_WINDOW = "cottage-window";

export const HOUSE_WINDOWS: readonly HouseWindow[] = [
  // The hall window; from tier 2 column 34 is the stair gap, so it moves left of the stairs,
  // centred on the two tile wall there (30 and 31).
  { name: "A", x: 34, y: 29, from: 0, to: 1 },
  { name: "A", x: 30, y: 29, from: 2, to: 9, dx: 8 },
  // The kitchen: in the gap between the stove and the second counter (owner 2026-12-17); the
  // window takes the post's place on that wall.
  { name: "K", x: 26, y: 27, from: 1, to: 9 },
  { name: "B", x: 45, y: 27, from: 1, to: 9 },
  { name: "U1", x: 24, y: 15, from: 2, to: 9 },
  { name: "U2", x: 31, y: 15, from: 2, to: 9 },
  { name: "U3", x: 44, y: 15, from: 2, to: 9 },
  { name: "U4", x: 49, y: 15, from: 2, to: 9 },
];

/** The built-in windows of a house map at a house tier (none on other maps). */
export function houseWindows(mapId: string, tier: number): HouseWindow[] {
  if (!isHouseMap(mapId)) return [];
  const t = houseVisibleTier(tier);
  return HOUSE_WINDOWS.filter((w) => t >= w.from && t <= w.to);
}

/** The built-in window at a wall tile, if any. */
export function houseWindowAt(
  mapId: string,
  tier: number,
  x: number,
  y: number,
): HouseWindow | undefined {
  return houseWindows(mapId, tier).find((w) => w.x === x && w.y === y);
}

/**
 * Whether a face cell (x, y) takes the window lintel strip: its column, its three face rows. A
 * window moved off the tile grid (`dx`) keeps plain cells; the painter draws its lintel moved.
 */
export function houseWindowFace(
  windows: readonly HouseWindow[],
  x: number,
  y: number,
): boolean {
  return windows.some((w) => !w.dx && w.x === x && y <= w.y && y >= w.y - 2);
}

/**
 * The built-in windows to draw as pictures: those with no wall piece hung over them (a bought
 * window hung on the spot is its swapped style).
 */
export function shownHouseWindows(
  mapId: string,
  tier: number,
  wallAt: (x: number, y: number) => unknown,
): PlacedFurniture[] {
  return houseWindows(mapId, tier)
    .filter((w) => !wallAt(w.x, w.y))
    .map((w) => ({ map: mapId, x: w.x, y: w.y, id: BUILT_IN_WINDOW }));
}
