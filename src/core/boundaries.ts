import type { CellRand } from "./edgewoods";

/**
 * The farm's fence and hedgerows (note 119 step 11.3): which picture stands where. Look
 * only and pure: no Phaser here, no rule reads it, and nothing here blocks.
 *
 * - **The north fence:** posts and rails on the band's foot row (the cliff) behind the
 *   house, from `FENCE_WEST` columns west of the house's footprint to `FENCE_EAST` east of
 *   it, ending in a post at each end: tiles that already block.
 * - **The hedgerows:** on the woods' inner row on each side of a gap in the bottom edge
 *   (an exit), up to `HEDGE_RUN` cells, only where the cell is wood and the cell north of
 *   it is not: tiles that already block.
 *
 * Step 11.3's drystone wall round the house yard was removed at step 11.8a (owner,
 * 2026-12-02: the farm is not blocked by things); its pictures stay in the sheet.
 */

export type BoundaryArt =
  | "post-a"
  | "post-b"
  | "rail"
  | "hedge-a"
  | "hedge-b"
  | "hedge-end-l"
  | "hedge-end-r";

export const BOUNDARY_ART: readonly BoundaryArt[] = [
  "post-a",
  "post-b",
  "rail",
  "hedge-a",
  "hedge-b",
  "hedge-end-l",
  "hedge-end-r",
];

/** The sheet key of a picture in a season. */
export function boundaryKey(art: BoundaryArt, season: string): string {
  return `boundary-${season}-${art}`;
}

/** Columns between the house's footprint and the fence's end posts. */
export const FENCE_WEST = 1;
export const FENCE_EAST = 2;
/** The most cells a hedgerow runs from an exit's side. */
export const HEDGE_RUN = 4;

/** Salts for the separate draws. */
const SALT = { post: 83, hedge: 84 } as const;

export interface PlacedBoundary {
  art: BoundaryArt;
  /** The picture's centre across, in tiles (a rail stands between two posts). */
  cx: number;
  /** The row whose bottom edge the picture stands on. */
  row: number;
  /** A standing, depth sorted picture (on tiles a figure can stand north of), or drawn flat on the ground canvas. */
  sorted: boolean;
}

/** The fence's end posts' columns and its row. */
export interface FenceSpan {
  west: number;
  east: number;
  row: number;
}

export interface Boundaries {
  fence: FenceSpan | undefined;
  pieces: PlacedBoundary[];
}

export interface HouseCells {
  door: { x: number; y: number };
  cells: ReadonlySet<string>;
}

/**
 * The boundaries of a map `width` by `height` with the house `house`. `isBand` says
 * whether a tile is the north band (wall or door tiles down from the top row), `isWood`
 * whether it is edge woods.
 */
export function farmBoundaries(
  width: number,
  height: number,
  house: HouseCells | undefined,
  isBand: (x: number, y: number) => boolean,
  isWood: (x: number, y: number) => boolean,
  rand: CellRand,
): Boundaries {
  const pieces: PlacedBoundary[] = [];
  const fence = house ? fenceOf(width, height, house, isBand) : undefined;
  if (fence) {
    const { west, east, row } = fence;
    const posts: number[] = [];
    for (let x = west; x <= east; x++) if (isBand(x, row)) posts.push(x);
    // Rails from post to post.
    for (let x = west; x < east; x++)
      if (isBand(x, row) && isBand(x + 1, row))
        pieces.push({ art: "rail", cx: x + 1, row, sorted: false });
    for (const x of posts)
      pieces.push({
        art: rand(x, row, SALT.post) < 0.6 ? "post-a" : "post-b",
        cx: x + 0.5,
        row,
        sorted: false,
      });
  }
  pieces.push(...hedgerows(width, height, isWood, rand));
  return { fence, pieces };
}

/** The fence behind the house: on the band's foot row over the house's columns. */
function fenceOf(
  width: number,
  height: number,
  house: HouseCells,
  isBand: (x: number, y: number) => boolean,
): FenceSpan | undefined {
  let minX = Infinity;
  let maxX = -Infinity;
  for (const cell of house.cells) {
    const x = Number(cell.split(",")[0]);
    minX = Math.min(minX, x);
    maxX = Math.max(maxX, x);
  }
  if (!Number.isFinite(minX)) return undefined;
  const west = minX - FENCE_WEST;
  const east = maxX + FENCE_EAST;
  if (west < 0 || east >= width) return undefined;
  // The band's foot: the lowest band row over the span; no band, no fence.
  let north = 0;
  for (let x = west; x <= east; x++) {
    let d = 0;
    while (d < height && isBand(x, d)) d++;
    north = Math.max(north, d);
  }
  if (north === 0 || north > house.door.y) return undefined;
  return { west, east, row: north - 1 };
}

/** Hedgerows on the woods' inner row each side of every gap in the bottom edge. */
function hedgerows(
  width: number,
  height: number,
  isWood: (x: number, y: number) => boolean,
  rand: CellRand,
): PlacedBoundary[] {
  const out: PlacedBoundary[] = [];
  const bottom = height - 1;
  if (bottom < 1) return out;
  for (let x = 0; x < width; x++) {
    if (isWood(x, bottom)) continue;
    const g0 = x;
    while (x + 1 < width && !isWood(x + 1, bottom)) x++;
    const g1 = x;
    for (const [from, step] of [
      [g0 - 1, -1],
      [g1 + 1, 1],
    ] as const) {
      if (from < 0 || from >= width) continue;
      let row = bottom;
      while (row > 0 && isWood(from, row - 1)) row--;
      const cells: number[] = [];
      for (let k = 0; k < HEDGE_RUN; k++) {
        const c = from + k * step;
        if (c < 0 || c >= width) break;
        if (!isWood(c, row) || (row > 0 && isWood(c, row - 1))) break;
        cells.push(c);
      }
      if (cells.length === 0) continue;
      const lo = Math.min(...cells);
      const hi = Math.max(...cells);
      for (const c of cells) {
        let art: BoundaryArt;
        if (c === lo) art = "hedge-end-l";
        else if (c === hi) art = "hedge-end-r";
        else art = rand(c, row, SALT.hedge) < 0.5 ? "hedge-a" : "hedge-b";
        out.push({ art, cx: c + 0.5, row, sorted: true });
      }
    }
  }
  return out;
}
