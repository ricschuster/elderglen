import type { TiledMapJson } from "./map";

/**
 * The farmhouse as the thatched cottage (note 119 decision 3 and step 7): one building
 * sprite over the house footprint, sorted with the figures, so the player walks behind
 * its roof and in front of its base. Pure placement maths; the scene draws it.
 */

/** The maps whose house collision is fitted to the cottage (the Standard farm). */
export const COTTAGE_MAPS: readonly string[] = ["farm"];

/** The cottage sheet key for a season (`art/buildings/buildings-<season>.png`). */
export const cottageKey = (season: string): string =>
  `building-cottage-${season}`;

/** The placeholder tile ids a house is stamped from: wall, roof and door. */
export const HOUSE_TILE_IDS: readonly number[] = [7, 8, 9];

/**
 * Where things are in the cottage picture (118 by 70, `art/buildings`), in its pixels:
 * the door's centre column (the doorstep runs 60 to 82), the bottom row of the walls,
 * the line a figure must be below to stand in front, and the solid part, the lower
 * roof, the walls and the step, whose tiles stay blocked. The upper roof is walked behind.
 */
export const COTTAGE_ART: CottageArt = {
  width: 118,
  height: 70,
  doorX: 71,
  baseRow: 65,
  solid: { x: 2, y: 22, w: 114, h: 48 },
};

/**
 * What stands on or by the cottage picture (note 119 step 12.15), in its pixels: the
 * chimney pot's top middle (where the smoke starts, one row above the pot's top), the top
 * left of each window's lit panes (8 by 4), and the water butt and the woodpile, each by
 * its left edge, its size, and `feetY`, the picture row just under its feet. Both stand
 * against the walls on tiles the cottage's solid part already blocks (a test checks), so
 * no tile changes: they are look only.
 */
export const COTTAGE_DETAILS = {
  smoke: { x: 82, y: 1 },
  windows: [
    { x: 23, y: 50 },
    { x: 93, y: 50 },
  ],
  butt: { x: 3, feetY: 68, w: 15, h: 19 },
  woodpile: { x: 104, feetY: 68, w: 18, h: 12 },
} as const;

export interface CottageArt {
  width: number;
  height: number;
  doorX: number;
  baseRow: number;
  solid: { x: number; y: number; w: number; h: number };
}

/**
 * Whether the cottage sprite draws instead of the placeholder house: on a cottage map,
 * at the first house tier, when a sheet gave the season's cottage. The map art and the
 * collision both ask this, so what blocks matches what is drawn.
 */
export function cottageDraws(o: {
  mapId: string;
  houseTier: number | undefined;
  hasSheet: boolean;
}): boolean {
  return (
    COTTAGE_MAPS.includes(o.mapId) && (o.houseTier ?? 0) === 0 && o.hasSheet
  );
}

/** Where the cottage goes, for an image drawn with origin (0.5, 1). */
export interface CottagePlacement {
  /** World x of the picture's bottom centre. */
  x: number;
  /** World y of the picture's bottom edge. */
  y: number;
  /** World y it sorts by: the bottom edge of the walls. Feet below it draw in front. */
  depthY: number;
  /** The picture row the fade area ends at (for the canopy fade): the same line. */
  fadeRow: number;
  /** The picture's left and top edges in world pixels. */
  left: number;
  top: number;
}

/**
 * Place the cottage so its door stands on the house door tile: the door's centre column
 * over the tile's centre, the doorstep's bottom row on the tile's bottom row.
 * `anchor` is the sheet's anchor (the doorstep's bottom row) when the name file gives one.
 */
export function placeCottage(
  door: { x: number; y: number },
  tileSize: number,
  art: CottageArt = COTTAGE_ART,
  anchor?: readonly [number, number],
): CottagePlacement {
  const ay = anchor?.[1] ?? art.height - 1;
  const left = door.x * tileSize + Math.floor(tileSize / 2) - art.doorX;
  // The anchor row sits on the door tile's last pixel row.
  const top = (door.y + 1) * tileSize - 1 - ay;
  return {
    x: left + art.width / 2,
    y: top + art.height,
    depthY: top + art.baseRow + 1,
    fadeRow: art.baseRow + 1,
    left,
    top,
  };
}

/**
 * The house's placeholder cells: the wall, roof and door tiles joined (4 ways) to the
 * house door cell. `tileAt` reads the objects layer; `ids` are the wall, roof and door ids.
 */
export function houseFootprint(
  tileAt: (x: number, y: number) => number,
  door: { x: number; y: number },
  ids: readonly number[],
): Set<string> {
  const seen = new Set<string>();
  if (!ids.includes(tileAt(door.x, door.y))) return seen;
  const queue = [door];
  seen.add(`${door.x},${door.y}`);
  while (queue.length > 0) {
    const c = queue.pop()!;
    for (const [dx, dy] of [
      [1, 0],
      [-1, 0],
      [0, 1],
      [0, -1],
    ] as const) {
      const x = c.x + dx;
      const y = c.y + dy;
      const k = `${x},${y}`;
      if (seen.has(k) || !ids.includes(tileAt(x, y))) continue;
      seen.add(k);
      queue.push({ x, y });
    }
  }
  return seen;
}

/** The house door (the map's `house` exit) and the placeholder cells joined to it. */
export function houseOf(
  json: TiledMapJson,
): { door: { x: number; y: number }; cells: Set<string> } | undefined {
  const ts = json.tilewidth;
  const exit = json.layers
    .flatMap((l) => l.objects ?? [])
    .find((o) => o.name === "house");
  const objects = json.layers.find((l) => l.name === "objects")?.data;
  if (!exit || !objects) return undefined;
  const door = { x: Math.floor(exit.x / ts), y: Math.floor(exit.y / ts) };
  const tileAt = (x: number, y: number) =>
    x < 0 || y < 0 || x >= json.width || y >= json.height
      ? 0
      : (objects[y * json.width + x] ?? 0);
  const cells = houseFootprint(tileAt, door, HOUSE_TILE_IDS);
  return cells.size > 0 ? { door, cells } : undefined;
}

/**
 * The tiles of the house footprint the cottage leaves open: those its solid part does
 * not touch (the upper roof's rows, and a column it does not reach). The map's
 * collision keeps the placeholder's whole block; the scene opens these only when the
 * cottage draws.
 */
export function cottageOpenTiles(
  json: TiledMapJson,
  art: CottageArt = COTTAGE_ART,
  anchor?: readonly [number, number],
): { x: number; y: number }[] {
  const house = houseOf(json);
  if (!house) return [];
  const ts = json.tilewidth;
  const at = placeCottage(house.door, ts, art, anchor);
  const sx0 = at.left + art.solid.x;
  const sy0 = at.top + art.solid.y;
  const sx1 = sx0 + art.solid.w;
  const sy1 = sy0 + art.solid.h;
  const out: { x: number; y: number }[] = [];
  for (const key of house.cells) {
    const [x, y] = key.split(",").map(Number) as [number, number];
    const touches =
      x * ts < sx1 && (x + 1) * ts > sx0 && y * ts < sy1 && (y + 1) * ts > sy0;
    if (!touches) out.push({ x, y });
  }
  return out.sort((a, b) => a.y - b.y || a.x - b.x);
}
