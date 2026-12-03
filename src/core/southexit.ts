// The first ground past the farm's south exit (note 119 step 12.12): the delta map's
// arrival, drawn in the new ground art for a few rows around the `from_farm` entry and
// faded into the placeholder ground beyond. Look only: no rule, collision or marker.

/** The map the farm's south exit leads to. */
export const SOUTH_EXIT_MAP = "delta";
/** The entry marker the player arrives at. */
export const SOUTH_EXIT_ENTRY = "from_farm";

/** Tiles each way from the arrival to the edge of the fade, across and down. */
export const REACH_X = 9;
export const REACH_Y = 8;
/** The solid part of the patch, as a share of the reach; the fade is the rest. */
export const SOLID = 0.7;

/** The cells (inclusive box) the new ground is drawn over, fade included. */
export function exitBox(
  ax: number,
  ay: number,
  width: number,
  height: number,
): { x0: number; y0: number; x1: number; y1: number } {
  return {
    x0: Math.max(0, ax - REACH_X - 1),
    y0: Math.max(0, ay - REACH_Y - 1),
    x1: Math.min(width - 1, ax + REACH_X + 1),
    y1: Math.min(height - 1, ay + REACH_Y + 1),
  };
}

/** A stable 0..1 for a 2 by 2 pixel block. */
function dither(bx: number, by: number): number {
  let h = (bx * 374761393 + by * 668265263) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}

/**
 * Whether the new ground shows at a map pixel: solid within `SOLID` of the reach (an
 * ellipse about the arrival tile), then a dithered fade in 2 by 2 pixel blocks to
 * nothing at the reach, so the patch ends in a soft edge and not a square line.
 */
export function exitKeeps(
  ax: number,
  ay: number,
  px: number,
  py: number,
  ts: number,
): boolean {
  const dx = (px + 0.5) / ts - (ax + 0.5);
  const dy = (py + 0.5) / ts - (ay + 0.5);
  const r = Math.hypot(dx / REACH_X, dy / REACH_Y);
  if (r <= SOLID) return true;
  if (r >= 1) return false;
  return dither(px >> 1, py >> 1) < (1 - r) / (1 - SOLID);
}
