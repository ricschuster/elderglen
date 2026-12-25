import { MATURE_STAGE, type Trees } from "./trees";
import { tileKey } from "./tilekey";

/**
 * Seasonal debris (`docs/design/65_special_orders_and_debris.md`, SC-29): a
 * small capped share of rocks, twigs and the odd stump returns to the farm on
 * day 1 of spring, summer and fall, and nothing returns in winter. Pure rules.
 */

/** Most rocks that appear on one of those mornings. Ours, a placeholder. */
export const DEBRIS_ROCKS = 8;
/** Most twigs that appear on one of those mornings. Ours, a placeholder. */
export const DEBRIS_TWIGS = 8;
/** Standing cap on rocks (or on twigs) on the farm. Ours, a placeholder. */
export const DEBRIS_CAP = 25;
/** Chance a season brings one stump. Ours, a placeholder. */
export const DEBRIS_STUMP_CHANCE = 0.1;
/** The wood a twig gives. */
export const TWIG_WOOD = 1;

export interface Twig {
  x: number;
  y: number;
}

/** The farm's twigs: flat bits of branch that any tool clears for wood. */
export class Twigs {
  private twigs = new Map<string, Twig>();

  save(): Twig[] {
    return [...this.twigs.values()].map((t) => ({ ...t }));
  }

  load(saved: Twig[]): void {
    this.twigs = new Map(saved.map((t) => [tileKey(t.x, t.y), { ...t }]));
  }

  *each(): Generator<Twig> {
    yield* this.twigs.values();
  }

  at(x: number, y: number): boolean {
    return this.twigs.has(tileKey(x, y));
  }

  get count(): number {
    return this.twigs.size;
  }

  /** Put a twig on a tile. Returns false if one is already there. */
  add(x: number, y: number): boolean {
    if (this.at(x, y)) return false;
    this.twigs.set(tileKey(x, y), { x, y });
    return true;
  }

  remove(x: number, y: number): boolean {
    return this.twigs.delete(tileKey(x, y));
  }
}

/** Anything that holds rocks: the farm's `Rocks`. */
interface RockField {
  count: number;
  add(x: number, y: number, kind: "stone"): boolean;
}

/**
 * Scatter debris for a new day. Only day 1 of spring, summer and fall does
 * anything. `free` says whether a tile can take debris (the caller keeps it off
 * soil, crops, objects and the 3 by 3 round a fruit tree), `tiles` lists the
 * candidates, and `random` is a 0 to 1 roll. With `edge` (note 125 step 5a,
 * `litterEdge`), debris lands in small clumps on edge tiles while any are free,
 * and on open ground only after. `keeps` is asked as each piece lands, and a piece that
 * would close a way is left out.
 */
export function returnDebris(
  season: string,
  dayOfSeason: number,
  rocks: RockField,
  twigs: Twigs,
  trees: Trees,
  random: () => number,
  free: (x: number, y: number) => boolean,
  tiles: () => Twig[],
  edge?: (x: number, y: number) => boolean,
  keeps: (x: number, y: number) => boolean = () => true,
): void {
  if (season === "winter" || dayOfSeason !== 1) return;
  const spots = tiles().filter((t) => free(t.x, t.y));
  const edges = edge ? spots.filter((t) => edge(t.x, t.y)) : [];
  const rest = edge ? spots.filter((t) => !edge(t.x, t.y)) : spots;
  const pick = (list: Twig[], i: number): Twig => list.splice(i, 1)[0] as Twig;
  // The clump being filled: its first tile and how many more it takes.
  let anchor: Twig | undefined;
  let room = 0;
  const take = (): Twig | undefined => {
    if (edges.length > 0) {
      if (anchor && room > 0) {
        const a = anchor;
        const near = edges.flatMap((t, i) =>
          Math.max(Math.abs(t.x - a.x), Math.abs(t.y - a.y)) <= 1 ? [i] : [],
        );
        if (near.length > 0) {
          room--;
          return pick(
            edges,
            near[Math.floor(random() * near.length)] as number,
          );
        }
      }
      anchor = pick(edges, Math.floor(random() * edges.length));
      room = 1 + Math.floor(random() * 3);
      return anchor;
    }
    if (rest.length === 0) return undefined;
    return pick(rest, Math.floor(random() * rest.length));
  };
  const rockN = Math.min(DEBRIS_ROCKS, Math.max(0, DEBRIS_CAP - rocks.count));
  const twigN = Math.min(DEBRIS_TWIGS, Math.max(0, DEBRIS_CAP - twigs.count));
  // Rocks and twigs take turns, so each clump mixes the two.
  for (let n = 0; n < Math.max(rockN, twigN); n++) {
    if (n < rockN) {
      const t = take();
      if (t && keeps(t.x, t.y)) rocks.add(t.x, t.y, "stone");
    }
    if (n < twigN) {
      const t = take();
      if (t && keeps(t.x, t.y)) twigs.add(t.x, t.y);
    }
  }
  if (random() < DEBRIS_STUMP_CHANCE) {
    const t = take();
    if (t && keeps(t.x, t.y) && trees.add(t.x, t.y, MATURE_STAGE)) {
      const stump = trees.at(t.x, t.y);
      if (stump) stump.stump = true;
    }
  }
}
