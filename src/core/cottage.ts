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

/**
 * Where things are in the cottage picture (118 by 70, `art/buildings`), in its pixels:
 * the door's centre column (the doorstep runs 60 to 82) and the bottom row of the walls,
 * the line a figure must be below to stand in front.
 */
export const COTTAGE_ART = {
  width: 118,
  height: 70,
  doorX: 71,
  baseRow: 65,
} as const;

export interface CottageArt {
  width: number;
  height: number;
  doorX: number;
  baseRow: number;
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
