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
 * - **The hedge gaps (step 12.8):** `HEDGE_GAPS`, a few stretches of the west and east edge
 *   woods where no tree stands (`inHedgeGap`) and a hedgerow runs down the inner column
 *   instead, an end piece at each end. The tiles stay wood and still block.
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

/**
 * The open gaps in the standard farm's edge woods (note 119 step 12.8, owner ruling
 * 2026-12-03): a side and an inclusive range of rows, 4 to 6 rows each. Kept as data here
 * (not map markers) because they only choose which picture stands on wood tiles that
 * already block: the map, its collision and its rules are untouched. They sit away from
 * the exits (Forest and delta at x 44 to 48, Hearthwell east at rows 12 to 16), the
 * cave and the cliff, and on the sides the yard faces.
 */
export interface HedgeGap {
  side: "west" | "east";
  y0: number;
  y1: number;
}
export const HEDGE_GAPS: readonly HedgeGap[] = [
  { side: "west", y0: 20, y1: 25 },
  { side: "west", y0: 46, y1: 50 },
  { side: "east", y0: 25, y1: 29 },
  { side: "east", y0: 40, y1: 44 },
];

/** Columns of the edge woods on each side of the standard farm (2 wide). */
const WOOD_COLS = 2;

/**
 * Whether a cell, in map coordinates, is in a gap or the margin woods drawn straight
 * behind it (`WOOD_COLS` past the map's edge): no tree sprite stands there, so ground
 * shows behind the hedge.
 */
export function inHedgeGap(
  x: number,
  y: number,
  width: number,
  gaps: readonly HedgeGap[] = HEDGE_GAPS,
): boolean {
  return gaps.some((g) => {
    if (y < g.y0 || y > g.y1) return false;
    return g.side === "west"
      ? x >= -WOOD_COLS && x < WOOD_COLS
      : x >= width - WOOD_COLS && x < width + WOOD_COLS;
  });
}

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
  pieces.push(...gapHedges(width, isWood, rand));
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

/**
 * A hedgerow down the inner column of each gap (west x 1, east x width - 2), top to bottom,
 * an end piece at each end, only on wood cells. The pictures run east to west, so on a
 * side they stack as a column of rounded lengths, each one a row, depth sorted.
 */
function gapHedges(
  width: number,
  isWood: (x: number, y: number) => boolean,
  rand: CellRand,
): PlacedBoundary[] {
  const out: PlacedBoundary[] = [];
  for (const g of HEDGE_GAPS) {
    const col = g.side === "west" ? WOOD_COLS - 1 : width - WOOD_COLS;
    for (let y = g.y0; y <= g.y1; y++) {
      if (!isWood(col, y)) continue;
      let art: BoundaryArt;
      if (y === g.y0) art = "hedge-end-l";
      else if (y === g.y1) art = "hedge-end-r";
      else art = rand(col, y, SALT.hedge) < 0.5 ? "hedge-a" : "hedge-b";
      out.push({ art, cx: col + 0.5, row: y, sorted: true });
    }
  }
  return out;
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
