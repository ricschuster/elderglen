import type { PieceKind } from "./clothes";

/** A slot round the farmer: ring 0, ring 1, the boots, and the three wardrobe pieces. */
export type WornKey = number | "boots" | "hat" | PieceKind;

/** Each slot with its column (0 left, 1 right) and its row on the pack page. */
export const WORN_PLACES: readonly [WornKey, number, number][] = [
  [0, 0, 0],
  [1, 0, 1],
  ["boots", 0, 2],
  ["hat", 1, 0],
  ["shirt", 1, 1],
  ["pants", 1, 2],
];

/** The slot an arrow key reaches; undefined when it goes up, back to the pack. */
export function wornStep(
  key: WornKey,
  dx: number,
  dy: number,
): WornKey | undefined {
  const [, side, row] = WORN_PLACES.find(([k]) => k === key)!;
  if (row + dy < 0) return undefined;
  const to = WORN_PLACES.find(([, s, r]) => s === side + dx && r === row + dy);
  return to ? to[0] : key;
}
