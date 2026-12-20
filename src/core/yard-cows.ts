import { ANIMALS_HOME_MINUTE, grazeProblem, type Animal } from "./animals";
import type { GameState } from "./save";

// The keeper's two cows in the forest farmstead's yard (note 140 A5, ruling 7). They are made up here,
// never in `state.animals`, never saved and never sold: the herd in `src/scenes/farm-animals.ts` only
// draws them, from this pure function of the state.

/** The map with the yard. */
export const YARD_MAP = "forest";
/** The byre's open left stall: tiles x 95 and 96 on row 22. The cows pass at the middle of the two. */
export const YARD_STALL = { x: 95, y: 22, w: 2 } as const;
/** The tile in front of the stall, where a cow steps out and in (the yard's top row). */
export const YARD_BELOW = { x: 96, y: 23 } as const;
/** The yard, in tiles (inclusive). Closed on every side by fence and byre. */
export const YARD_BOX = { x0: 95, y0: 23, x1: 107, y1: 28 } as const;

/** A yard cow's id: below the pet's -1, so never a farm animal's. */
export const isYardCow = (id: number): boolean => id <= -101;

const cow = (id: number, name: string, coat: number): Animal => ({
  id,
  species: "cow",
  name,
  age: 1000,
  friendship: 0,
  mood: 0,
  fed: true,
  petted: false,
  outside: true,
  coat,
  fresh: false,
  lay: 0,
  grazed: true,
});

/** The two cows: white (coat 0) and brown (coat 1). */
export const YARD_COWS: readonly Animal[] = [
  cow(-101, "Daisy", 0),
  cow(-102, "Clover", 1),
];

/** The game minute each cow turns out (inclusive) and goes in (exclusive). */
const SHIFTS: readonly (readonly [number, number])[] = [
  [6 * 60 + 10, ANIMALS_HOME_MINUTE],
  [6 * 60 + 30, ANIMALS_HOME_MINUTE + 10],
];

/** The cows that are out in the yard now: a fair day (as for the farm's animals), between their hours. */
export function yardCowsOut(g: GameState): Animal[] {
  if (grazeProblem(g) !== undefined) return [];
  const m = g.day.clock.minutes;
  return YARD_COWS.filter((_, i) => m >= SHIFTS[i]![0] && m < SHIFTS[i]![1]);
}
