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

/** The painter's chance of a cell (`MapArtEnv.rand`), the same on every map. */
export const cellRand = (x: number, y: number, salt = 0): number => {
  let h = (x * 374761393 + y * 668265263 + salt * 2147483647) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 0x100000000;
};

/** The most pixels a trunk stands off its cell's middle. */
export const WOOD_JITTER = 4;

/** How a wood tree stands on its cell: mirrored or not, and nudged by pixels. */
export function woodLook(
  x: number,
  y: number,
  rand: CellRand = cellRand,
  jitter = WOOD_JITTER,
): { flip: boolean; dx: number; dy: number } {
  return {
    flip: rand(x, y, SALT.flip) < 0.5,
    dx: Math.round((rand(x, y, SALT.dx) * 2 - 1) * jitter),
    dy: -Math.round(rand(x, y, SALT.dy) * jitter),
  };
}

/** The kind for a cell, by `weights` (the usual woods, unless a map has its own mix). */
export function woodKind(
  x: number,
  y: number,
  rand: CellRand,
  weights = WOOD_KIND_WEIGHTS,
): TreeArt {
  const total = weights.reduce((s, [, w]) => s + w, 0);
  let r = rand(x, y, SALT.kind) * total;
  for (const [kind, w] of weights) {
    if (r < w) return kind;
    r -= w;
  }
  return weights[0]![0];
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
  weights = WOOD_KIND_WEIGHTS,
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
  // The kept trees by cell, so a cell asks only the few cells its spacing covers.
  const taken = new Uint8Array(width * height);
  const keep = (
    cells: readonly [number, number][],
    reach: number,
    near: (dx: number, dy: number) => boolean,
  ) => {
    const offsets: [number, number][] = [];
    for (let dy = -reach; dy <= reach; dy++)
      for (let dx = -reach; dx <= reach; dx++)
        if (near(dx, dy)) offsets.push([dx, dy]);
    for (const [x, y] of cells) {
      const clash = offsets.some(([dx, dy]) => {
        const kx = x + dx;
        const ky = y + dy;
        return (
          kx >= 0 &&
          ky >= 0 &&
          kx < width &&
          ky < height &&
          taken[ky * width + kx] === 1
        );
      });
      if (clash) continue;
      taken[y * width + x] = 1;
      kept.push([x, y]);
    }
  };
  keep(
    edge,
    EDGE_SPACING,
    (dx, dy) => dx * dx + dy * dy < EDGE_SPACING * EDGE_SPACING,
  );
  keep(
    inner,
    Math.max(rx, ry),
    (dx, dy) => (dx / rx) ** 2 + (dy / ry) ** 2 < 1,
  );
  kept.sort((a, b) => a[1] - b[1] || a[0] - b[0]);
  return kept.map(([x, y]) => ({
    x,
    y,
    kind: woodKind(x, y, rand, weights),
    ...woodLook(x, y, rand, jitter),
  }));
}

/**
 * The drawn woods past the farm's map edge (note 119 step 11.8b), in cells: look only, so
 * the side woods read as more than a two cell strip when the camera is let past the map.
 * The player cannot walk there; the camera shows the margin (`padRect`, `view.ts`).
 */
export interface Margin {
  left: number;
  right: number;
  top: number;
  bottom: number;
}

/**
 * The farm's drawn margin: deep at the sides, a few rows over the cliff, and deep under
 * the south woods so the room the camera leaves under the toolbar is woods, not black.
 */
export const WOOD_MARGIN: Margin = { left: 3, right: 3, top: 3, bottom: 12 };

/** Rows of the south margin the camera shows above the toolbar's room. */
export const SOUTH_VIEW_ROWS = 1;

/** The map cell a margin cell continues: the nearest cell on the map's border. */
export function marginSource(
  x: number,
  y: number,
  width: number,
  height: number,
): { x: number; y: number } {
  return {
    x: Math.min(width - 1, Math.max(0, x)),
    y: Math.min(height - 1, Math.max(0, y)),
  };
}

/** Whether a cell is off the map but inside the margin round it. */
export function inMargin(
  x: number,
  y: number,
  width: number,
  height: number,
  m: Margin,
): boolean {
  const onMap = x >= 0 && y >= 0 && x < width && y < height;
  return (
    !onMap &&
    x >= -m.left &&
    y >= -m.top &&
    x < width + m.right &&
    y < height + m.bottom
  );
}

/** Rows at the outer edge of the margin where a path has ended and the woods close in. */
export const PATH_END_ROWS = 2;

/**
 * Whether a margin cell lies in the last `rows` cells of the margin on its side: a path
 * leaving the map stops short of the drawn edge, so it ends in the dual grid's rounded
 * pieces against woods instead of running square off the picture (step 12.21).
 */
export function pastPathEnd(
  x: number,
  y: number,
  width: number,
  height: number,
  m: Margin,
  rows = PATH_END_ROWS,
): boolean {
  return (
    (x < 0 && -x > m.left - rows) ||
    (x >= width && x - width + 1 > m.right - rows) ||
    (y < 0 && -y > m.top - rows) ||
    (y >= height && y - height + 1 > m.bottom - rows)
  );
}

/**
 * The border cells of a map's ways out (note 147 R4): every open run along an edge that holds
 * a road, its verges included, as `x,y`. Such a run goes on through the margin to its end, so
 * a road leaves the view instead of stopping at a row of trees.
 */
export function roadExits(
  width: number,
  height: number,
  solid: (x: number, y: number) => boolean,
  road: (x: number, y: number) => boolean,
): Set<string> {
  const out = new Set<string>();
  const edge = (n: number, cell: (i: number) => [number, number]) => {
    for (let i = 0; i < n; i++) {
      if (solid(...cell(i))) continue;
      const run: [number, number][] = [];
      for (; i < n && !solid(...cell(i)); i++) run.push(cell(i));
      if (run.some(([x, y]) => road(x, y)))
        for (const [x, y] of run) out.add(`${x},${y}`);
    }
  };
  edge(width, (i) => [i, 0]);
  edge(width, (i) => [i, height - 1]);
  edge(height, (i) => [0, i]);
  edge(height, (i) => [width - 1, i]);
  return out;
}

/**
 * The margin cells, in map coordinates (negative or past the size), each either wood (it
 * continues a border cell that `solid` says is wood, wall or cliff) or open (it continues
 * the ground of an open border cell, such as a path leaving the map). Top to bottom, then
 * left to right. With `pathRows` above 0 the last rows of the margin are wood everywhere
 * (`pastPathEnd`), so an open cell there is a path's dead end in the woods, unless
 * `runsOn` says the border cell it continues runs on to the end (water, a wild map's road).
 */
export function marginCells(
  width: number,
  height: number,
  m: Margin,
  solid: (x: number, y: number) => boolean,
  pathRows = 0,
  runsOn: (x: number, y: number) => boolean = () => false,
): { x: number; y: number; wood: boolean }[] {
  const out: { x: number; y: number; wood: boolean }[] = [];
  for (let y = -m.top; y < height + m.bottom; y++)
    for (let x = -m.left; x < width + m.right; x++) {
      if (!inMargin(x, y, width, height, m)) continue;
      const s = marginSource(x, y, width, height);
      out.push({
        x,
        y,
        wood:
          solid(s.x, s.y) ||
          (pathRows > 0 &&
            pastPathEnd(x, y, width, height, m, pathRows) &&
            !runsOn(s.x, s.y)),
      });
    }
  return out;
}

/**
 * The trees for the margin's wood cells, in map coordinates, by `pickWoodTrees` run on
 * the map grown by the margin. Solid cells on the map count as wood there, so the margin
 * beside the map's own woods or cliff is inner wood (no second edge line at the seam),
 * and only margin cells beside an open border cell (a path leaving) are lined. The trees
 * the run would put on the map are dropped: the map keeps its own.
 */
export function marginWoodTrees(
  width: number,
  height: number,
  m: Margin,
  solid: (x: number, y: number) => boolean,
  rand: CellRand,
  jitter = 4,
  pathRows = 0,
  runsOn: (x: number, y: number) => boolean = () => false,
  weights = WOOD_KIND_WEIGHTS,
): WoodTree[] {
  const w = width + m.left + m.right;
  const h = height + m.top + m.bottom;
  const isWood = (ex: number, ey: number) => {
    const x = ex - m.left;
    const y = ey - m.top;
    if (x >= 0 && y >= 0 && x < width && y < height) return solid(x, y);
    const s = marginSource(x, y, width, height);
    return (
      solid(s.x, s.y) ||
      (pathRows > 0 &&
        pastPathEnd(x, y, width, height, m, pathRows) &&
        !runsOn(s.x, s.y))
    );
  };
  const shifted: CellRand = (ex, ey, salt) =>
    rand(ex - m.left, ey - m.top, salt);
  return pickWoodTrees(w, h, isWood, shifted, jitter, weights)
    .map((t) => ({ ...t, x: t.x - m.left, y: t.y - m.top }))
    .filter((t) => inMargin(t.x, t.y, width, height, m));
}
