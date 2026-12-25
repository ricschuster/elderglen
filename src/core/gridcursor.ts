/**
 * The cursor of a grid of cells filled left to right, `cols` wide, with `total`
 * cells. Left and right run on into the next row, up and down stay in their
 * column, and a step past the last cell of a short row lands on it. Pure.
 */
export function gridStep(
  at: number,
  dx: number,
  dy: number,
  cols: number,
  total: number,
): number {
  if (total <= 0) return 0;
  const last = total - 1;
  if (dx !== 0) return Math.max(0, Math.min(last, at + dx));
  const row = Math.floor(at / cols) + dy;
  if (row < 0 || row > Math.floor(last / cols)) return at;
  return Math.min(last, row * cols + (at % cols));
}
