import type { TreeArt } from "./treeart";

/**
 * The farm's edge woods as big tree sprites (note 119 decision 2, step 4): which wood
 * cells get a tree, which kind, and whether it is mirrored. Pure: no Phaser here.
 *
 * The rule, in two greedy passes over the wood cells in a stable shuffled order (the
 * shuffle is `rand` of the cell, so it is the same on every run and in every season):
 *
 * 1. Edge cells first (a wood cell beside a cell on the map that is not wood), each
 *    kept unless a kept tree is within `EDGE_SPACING` cells, so the side the player
 *    sees is lined with trees about two cells apart and no bare floor shows there.
 * 2. Then inner cells, each kept unless a kept tree lies inside the `INNER_SPACING`
 *    ellipse (2 wide by 3 tall), about one tree per 2 by 3 cells.
 *
 * The shuffled order is what staggers them: no rows or columns line up.
 */

/** Cells between edge trees: kept only if no other tree is closer than this. */
export const EDGE_SPACING = 2;

/** Half sizes, in cells, of the ellipse no other inner tree may stand in. */
export const INNER_SPACING: readonly [number, number] = [2, 3];

/** Weights of the kinds in the woods: mostly oak and birch, some pine and yew. */
export const WOOD_KIND_WEIGHTS: readonly (readonly [TreeArt, number])[] = [
  ["oak", 4],
  ["birch", 3],
  ["pine", 2],
  ["yew", 1],
];

/** Salts for the separate random draws of one cell. */
const SALT = { order: 61, kind: 62, flip: 63, dx: 64, dy: 65 } as const;

/** A stable number from 0 to 1 for a cell and a salt (`MapArtEnv.rand`). */
export type CellRand = (x: number, y: number, salt?: number) => number;

export interface WoodTree {
  /** The cell the trunk stands on (always a wood cell). */
  x: number;
  y: number;
  kind: TreeArt;
  flip: boolean;
  /** Pixel nudge of the trunk base inside its cell: across, and up (0 or less). */
  dx: number;
  dy: number;
}

/** The kind for a cell, by `WOOD_KIND_WEIGHTS`. */
export function woodKind(x: number, y: number, rand: CellRand): TreeArt {
  const total = WOOD_KIND_WEIGHTS.reduce((s, [, w]) => s + w, 0);
  let r = rand(x, y, SALT.kind) * total;
  for (const [kind, w] of WOOD_KIND_WEIGHTS) {
    if (r < w) return kind;
    r -= w;
  }
  return WOOD_KIND_WEIGHTS[0]![0];
}

/**
 * The trees for a map's wood cells. `isWood(x, y)` says whether a cell is wood;
 * off the map counts as wood, so the map's own border is not an edge. `jitter` is
 * the most pixels a trunk moves across its cell either way (it moves up by up to
 * the same, never down, so it stays in its cell's row). Returned in draw order:
 * top to bottom, then left to right.
 */
export function pickWoodTrees(
  width: number,
  height: number,
  isWood: (x: number, y: number) => boolean,
  rand: CellRand,
  jitter = 4,
): WoodTree[] {
  const wood = (x: number, y: number) =>
    x < 0 || y < 0 || x >= width || y >= height || isWood(x, y);
  const edge: [number, number][] = [];
  const inner: [number, number][] = [];
  for (let y = 0; y < height; y++)
    for (let x = 0; x < width; x++) {
      if (!isWood(x, y)) continue;
      const open =
        !wood(x - 1, y) ||
        !wood(x + 1, y) ||
        !wood(x, y - 1) ||
        !wood(x, y + 1);
      (open ? edge : inner).push([x, y]);
    }
  const byRand = (a: [number, number], b: [number, number]) =>
    rand(a[0], a[1], SALT.order) - rand(b[0], b[1], SALT.order);
  edge.sort(byRand);
  inner.sort(byRand);
  const kept: [number, number][] = [];
  const [rx, ry] = INNER_SPACING;
  const free = (
    x: number,
    y: number,
    near: (dx: number, dy: number) => boolean,
  ) => kept.every(([kx, ky]) => !near(kx - x, ky - y));
  for (const [x, y] of edge)
    if (free(x, y, (dx, dy) => dx * dx + dy * dy < EDGE_SPACING * EDGE_SPACING))
      kept.push([x, y]);
  for (const [x, y] of inner)
    if (free(x, y, (dx, dy) => (dx / rx) ** 2 + (dy / ry) ** 2 < 1))
      kept.push([x, y]);
  kept.sort((a, b) => a[1] - b[1] || a[0] - b[0]);
  return kept.map(([x, y]) => ({
    x,
    y,
    kind: woodKind(x, y, rand),
    flip: rand(x, y, SALT.flip) < 0.5,
    dx: Math.round((rand(x, y, SALT.dx) * 2 - 1) * jitter),
    dy: -Math.round(rand(x, y, SALT.dy) * jitter),
  }));
}
