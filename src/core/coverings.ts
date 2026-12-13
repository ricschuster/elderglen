import { TS } from "./interior-shell";

/**
 * Where a wallpaper or flooring picture is cut for one map cell (note 135 ruling 3). Pure
 * rules; the scene draws. A wallpaper is a 16 by 48 face strip, three cells tall: a cell
 * draws the third its face row names. A floor is a 48 by 48 block cut in ninths, the cell's
 * place in its 3 by 3 group of map cells picking the ninth (as the flags do, `flagBlock`).
 */

/** The texture key of a covering's picture, from its decor id. */
export const coveringKey = (id: string): string => `int-${id}`;

/** The top left pixel of the wallpaper strip's cell for a face row (0 top to 2 bottom). */
export function wallSource(row: number): [number, number] {
  return [0, Math.max(0, Math.min(2, row)) * TS];
}

/** The ninth of a floor block a map cell shows, 0 to 8 along the rows. */
export function floorNinth(x: number, y: number): number {
  const mod = (n: number) => ((n % 3) + 3) % 3;
  return mod(y) * 3 + mod(x);
}

/** The top left pixel of the floor block's ninth for a map cell. */
export function floorSource(x: number, y: number): [number, number] {
  const i = floorNinth(x, y);
  return [(i % 3) * TS, Math.floor(i / 3) * TS];
}
