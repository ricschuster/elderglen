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
