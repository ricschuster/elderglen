import guidePlaces from "../content/guide-places.json";
import valley from "../content/valley-areas.json";
import { mineFloorOf } from "./mines";

/**
 * The Map tab's areas (note 56): where each lies on the drawn map, which game
 * maps belong to it, and when it is shown. Free of Phaser and the DOM.
 */
export interface ValleyArea {
  id: string;
  name: string;
  line: string;
  /** Where it lies on the drawing, in art pixels of `MAP_SIZE`. */
  x: number;
  y: number;
  maps: string[];
  /** The world condition that lets the player in; faint until it holds. */
  opens?: string;
  /** The flag that reveals it; not on the map at all until then, or until visited. */
  secretUntil?: string;
  /** Part of another area's map: from this tile column on. */
  within?: string;
  fromTileX?: number;
}

export type Sight = "open" | "faint" | "hidden";

interface Row extends Partial<Omit<ValleyArea, "x" | "y">> {
  id: string;
  place?: string;
  at: number[];
  maps: string[];
}

export const MAP_SIZE = { w: valley.size[0]!, h: valley.size[1]! };
export const VALLEY_ROADS = valley.roads as [string, string][];

export const VALLEY_AREAS: ValleyArea[] = (valley.areas as Row[]).map(
  ({ place, at, ...row }) => {
    const text = guidePlaces.find((p) => p.id === place);
    return {
      ...row,
      name: row.name ?? text?.name ?? row.id,
      line: row.line ?? text?.line ?? "",
      x: at[0]!,
      y: at[1]!,
    };
  },
);

/**
 * The area the player stands in. An interior counts as the area its house
 * stands in, a mine floor as the mines. An unknown id is a home on the farm
 * (a guest's cabin).
 */
export function areaOf(mapId: string, tileX = 0): string {
  if (mineFloorOf(mapId) !== undefined) return "mines";
  const part = VALLEY_AREAS.find(
    (a) => a.within === mapId && tileX >= (a.fromTileX ?? 0),
  );
  if (part) return part.id;
  return VALLEY_AREAS.find((a) => a.maps.includes(mapId))?.id ?? "farm";
}

export function sightOf(
  area: ValleyArea,
  holds: ReadonlySet<string>,
  visited: (mapId: string) => boolean,
): Sight {
  const been = area.maps.some(visited);
  if (area.secretUntil && !been && !holds.has(area.secretUntil))
    return "hidden";
  return area.opens && !holds.has(area.opens) ? "faint" : "open";
}

/**
 * The area an arrow key goes to: the nearest one that way, favouring the ones
 * straight ahead. Stays put when nothing lies that way.
 */
export function stepArea(
  areas: readonly ValleyArea[],
  from: string,
  dx: number,
  dy: number,
): string {
  const at = areas.find((a) => a.id === from);
  if (!at) return areas[0]?.id ?? from;
  let best = from;
  let score = Infinity;
  for (const a of areas) {
    const along = (a.x - at.x) * dx + (a.y - at.y) * dy;
    if (a.id === from || along <= 0) continue;
    const across = Math.abs((a.x - at.x) * dy) + Math.abs((a.y - at.y) * dx);
    // Within a wide cone, or it is not "that way" at all.
    if (across > along * 2.5) continue;
    const s = along + across * 2;
    if (s < score) {
      score = s;
      best = a.id;
    }
  }
  return best;
}
