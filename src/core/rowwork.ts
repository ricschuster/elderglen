/**
 * Holding Use with the can or a seed packet while walking along a row (note 148). Which beds it reaches is worked
 * out here, apart from the scene, so it can be tested.
 */
import type { Vec } from "./movement";

export interface RowStep {
  /** The tile the farmer stands on. */
  here: Vec;
  /** The aimed tile. */
  ahead: Vec;
  /** True when the row runs left to right. */
  flat: boolean;
  /** How far into its own tile the farmer is across the row, from 0 to 1: picks the nearer row beside. */
  foot: number;
  /**
   * False until the farmer has moved since Use went down. A still press does its own work only: reaching beside it
   * would dig into the seeds for a bed nobody aimed at.
   */
  stepped: boolean;
}

/**
 * The beds reached: the one underfoot and the one ahead, in the row walked along, else in the row beside it. The row
 * once begun is kept till the key comes up. A step too high or too low watered nothing at all (note 148, player n2).
 * Not for the hoe, which would dig up the ground beside.
 */
export function rowBeds(
  step: RowStep,
  needs: (v: Vec) => boolean,
  kept: number | undefined,
): { tiles: Vec[]; line?: number } {
  const { here, ahead, flat } = step;
  const held = kept === undefined ? {} : { line: kept };
  if (!step.stepped) return { tiles: [], ...held };
  const own = flat ? here.y : here.x;
  const both = (line: number): Vec[] =>
    flat
      ? [
          { x: here.x, y: line },
          { x: ahead.x, y: line },
        ]
      : [
          { x: line, y: here.y },
          { x: line, y: ahead.y },
        ];
  const near = step.foot < 0.5 ? -1 : 1;
  const lines =
    kept === undefined ? [own, own + near, own - near] : [own, kept];
  const line = lines.find((l) => both(l).some(needs));
  if (line === undefined) return { tiles: [], ...held };
  return { tiles: both(line), line };
}
