// Choices for the backpack grid on the shop and hall pages (note 150). Pure.
import { gridStep } from "./gridcursor";

/**
 * How many of a stack one press sells. A stack the hall still wants gives only one the first
 * time (`warned` is false), so a single slip never sells it all.
 */
export function sellCount(
  count: number,
  all: boolean,
  wanted: boolean,
  warned: boolean,
): number {
  if (!all || (wanted && !warned && count > 1)) return 1;
  return count;
}

/**
 * The keyboard cursor in the backpack grid. A step up from the top row, or left of the first
 * slot, leaves the grid ("out").
 */
export function packStep(
  at: number,
  dx: number,
  dy: number,
  cols: number,
  total: number,
): number | "out" {
  if ((dy < 0 && at < cols) || (dx < 0 && at === 0)) return "out";
  return gridStep(at, dx, dy, cols, total);
}
