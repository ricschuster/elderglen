import { DAYS_PER_SEASON } from "./calendar";
import { seeded } from "./rng";

/**
 * The day's luck (note 146 G25, note 135): one of five steps a day, the same for every player and
 * after a reload, since it comes from the day number alone. Each season draws from a shuffled bag
 * that balances to zero, so the rolls it feeds average out unchanged. The weather glass tells it.
 * All the numbers are here (note 07, "Day luck").
 */
export type LuckStep = -2 | -1 | 0 | 1 | 2;

/** Days of each step in one season of 28, very poor to very good. */
export const LUCK_BAG: readonly [LuckStep, number][] = [
  [-2, 3],
  [-1, 6],
  [0, 10],
  [1, 6],
  [2, 3],
];

/** The change to a chance for each step of luck: 0.1 makes a very good day 20% better. */
export const LUCK_PER_STEP = {
  /** The weight of a rare fish bite. */
  rareFish: 0.1,
  /** The chance that a broken rock or a beaten creature shows the ladder. */
  ladder: 0.08,
  /** The chance of each creature drop. */
  drop: 0.08,
} as const;

export function dayLuck(day: number): LuckStep {
  const season = Math.floor((day - 1) / DAYS_PER_SEASON);
  const random = seeded(season * 5147 + 977);
  const bag = LUCK_BAG.flatMap(([step, n]) => Array<LuckStep>(n).fill(step));
  for (let i = bag.length - 1; i > 0; i--) {
    const j = Math.floor(random() * (i + 1));
    [bag[i], bag[j]] = [bag[j]!, bag[i]!];
  }
  return bag[(day - 1) % DAYS_PER_SEASON]!;
}

/**
 * Today's multiplier for one of the rolls luck touches. `bonus` is the player's own steps on top of
 * the day's, from food and drink (`meals.ts`); it counts even on a very good day.
 */
export function luckFactor(
  kind: keyof typeof LUCK_PER_STEP,
  day: number,
  bonus = 0,
): number {
  return 1 + LUCK_PER_STEP[kind] * (dayLuck(day) + bonus);
}

/**
 * A chance with the day's luck on it. A chance so high that a very good day would pass 1 is left
 * alone, so sure things stay sure and the average holds.
 */
export function luckyChance(
  chance: number,
  kind: keyof typeof LUCK_PER_STEP,
  day: number,
  bonus = 0,
): number {
  if (chance * (1 + 2 * LUCK_PER_STEP[kind]) > 1) return chance;
  return chance * luckFactor(kind, day, bonus);
}
