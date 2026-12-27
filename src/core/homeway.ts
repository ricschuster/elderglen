import type { Exit } from "./map";
import type { Vec } from "./movement";
import { compassOf } from "./tracker";

/**
 * Which way home is (note 148, player 13): a new player stood lost among their own farm's trees at bedtime, with a goal
 * that said to go to bed and a map that said only "the farm". Pure rules.
 */

/** The open exits of a map. */
type ExitsOf = (mapId: string) => readonly Exit[];

const HOUSE = "house";
/** Nearer than this the house is on screen: no word needed. */
const NEAR = 6;

const middle = (e: Exit): Vec => ({
  x: e.x + (e.w - 1) / 2,
  y: e.y + (e.h - 1) / 2,
});

/** The exit that begins the shortest way from a map to the one the house stands on: the house door itself there. */
export function exitHome(mapId: string, exitsOf: ExitsOf): Vec | undefined {
  const seen = new Set([mapId]);
  let row = exitsOf(mapId).map((e) => ({ first: e, to: e.map }));
  while (row.length > 0) {
    const home = row.find((r) => r.to === HOUSE);
    if (home) return middle(home.first);
    const next: typeof row = [];
    for (const r of row) {
      if (seen.has(r.to)) continue;
      seen.add(r.to);
      next.push(...exitsOf(r.to).map((e) => ({ first: r.first, to: e.map })));
    }
    row = next;
  }
  return undefined;
}

/** "south-east": the way home from a tile, or undefined when it is close by or there is none. */
export function homeWay(
  mapId: string,
  at: Vec,
  exitsOf: ExitsOf,
): string | undefined {
  const to = exitHome(mapId, exitsOf);
  if (!to) return undefined;
  const dx = to.x - at.x;
  const dy = to.y - at.y;
  return Math.hypot(dx, dy) < NEAR ? undefined : compassOf(Math.atan2(dy, dx));
}
