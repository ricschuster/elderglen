/** Talking across a counter (note 148): who stands behind it. */
import { COUNTER_LINES } from "./labels";
import { FACING_STEP, type Facing, type Vec } from "./movement";

/** Counters with no shop or screen of their own, so their keeper answers. */
export const talksAcross = (kind: string): boolean =>
  kind !== "counter-library" && kind in COUNTER_LINES;

/**
 * The person behind the counter on `at`, seen by a player facing `facing`: one or two tiles
 * on, straight behind first, else a tile to either side.
 */
export function keeperBehind<T extends Vec>(
  people: readonly T[],
  at: Vec,
  facing: Facing,
): T | undefined {
  const { x: fx, y: fy } = FACING_STEP[facing];
  for (const side of [0, -1, 1])
    for (const depth of [1, 2]) {
      const x = at.x + fx * depth + fy * side;
      const y = at.y + fy * depth + fx * side;
      const found = people.find((p) => p.x === x && p.y === y);
      if (found) return found;
    }
  return undefined;
}

/** How far over the head of a keeper at a counter, in pixels, a tap still means them: about a tile. */
export const KEEPER_REACH = 16;

/**
 * The keeper a tap in the air or on the shelf just over their head means, in world pixels: `x` is the middle of the
 * figure and `top` the top of the head. The caller passes only keepers behind a counter, and asks only when the tap
 * is on nothing else. Of two within reach, the nearer side to side.
 */
export function keeperUnder<T extends { x: number; top: number }>(
  keepers: readonly T[],
  tap: Vec,
): T | undefined {
  return keepers
    .filter(
      (k) =>
        Math.abs(tap.x - k.x) <= 8 &&
        tap.y < k.top &&
        tap.y >= k.top - KEEPER_REACH,
    )
    .sort((a, b) => Math.abs(tap.x - a.x) - Math.abs(tap.x - b.x))[0];
}
