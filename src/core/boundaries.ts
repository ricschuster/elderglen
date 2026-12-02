import type { CellRand } from "./edgewoods";

/**
 * The farm's walls, fence and hedgerows (note 119 step 11.3): which picture stands
 * where. Look only and pure: no Phaser here, no rule reads it, and nothing here blocks.
 *
 * - **The yard wall:** a drystone wall round the house yard, from the house's footprint:
 *   `YARD_WEST` columns west of it, `YARD_EAST` east of it, its south side on the row under
 *   the door, the north side the cliff. The south side has a gate `GATE_HALF` columns
 *   either side of the door's path; each side ends in an end piece there and at the
 *   corners, where the side runs (seen from above) come down behind them.
 * - **The north fence:** posts and rails on the band's foot row (the cliff), across the
 *   yard, the rails running on to the two side walls: tiles that already block.
 * - **The hedgerows:** on the woods' inner row on each side of a gap in the bottom edge
 *   (an exit), up to `HEDGE_RUN` cells, only where the cell is wood and the cell north of
 *   it is not: tiles that already block.
 */

export type BoundaryArt =
  | "wall-a"
  | "wall-b"
  | "wall-end-l"
  | "wall-end-r"
  | "wall-side-a"
  | "wall-side-b"
  | "post-a"
  | "post-b"
  | "rail"
  | "hedge-a"
  | "hedge-b"
  | "hedge-end-l"
  | "hedge-end-r";

export const BOUNDARY_ART: readonly BoundaryArt[] = [
  "wall-a",
  "wall-b",
  "wall-end-l",
  "wall-end-r",
  "wall-side-a",
  "wall-side-b",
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

/** Columns between the house's footprint and the yard's side walls. */
export const YARD_WEST = 2;
export const YARD_EAST = 3;
/** Columns either side of the door's column the gate leaves open. */
export const GATE_HALF = 1;
/** The most cells a hedgerow runs from an exit's side. */
export const HEDGE_RUN = 4;

/** Salts for the separate draws. */
const SALT = { wall: 81, side: 82, post: 83, hedge: 84 } as const;

export interface PlacedBoundary {
  art: BoundaryArt;
  /** The picture's centre across, in tiles (a rail stands between two posts). */
  cx: number;
  /** The row whose bottom edge the picture stands on. */
  row: number;
  /** A standing, depth sorted picture (on tiles a figure can stand north of), or drawn flat on the ground canvas. */
  sorted: boolean;
}

export interface YardRect {
  west: number;
  east: number;
  north: number;
  south: number;
  gate: readonly [number, number];
}

export interface Boundaries {
  yard: YardRect | undefined;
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
  const yard = house ? yardOf(width, height, house, isBand) : undefined;
  if (yard) {
    const { west, east, north, south, gate } = yard;
    // The side runs, behind the south row's ends.
    for (const x of [west, east])
      for (let y = north; y < south; y++)
        pieces.push({
          art: rand(x, y, SALT.side) < 0.5 ? "wall-side-a" : "wall-side-b",
          cx: x + 0.5,
          row: y,
          sorted: true,
        });
    for (let x = west; x <= east; x++) {
      if (x >= gate[0] && x <= gate[1]) continue;
      let art: BoundaryArt;
      if (x === west || x === gate[1] + 1) art = "wall-end-l";
      else if (x === east || x === gate[0] - 1) art = "wall-end-r";
      else art = rand(x, south, SALT.wall) < 2 / 3 ? "wall-a" : "wall-b";
      pieces.push({ art, cx: x + 0.5, row: south, sorted: true });
    }
    // The fence on the band's foot row, between the side walls.
    const row = north - 1;
    const posts: number[] = [];
    for (let x = west + 1; x < east; x++) if (isBand(x, row)) posts.push(x);
    // Rails from post to post, and from the end posts on to the side walls' tops.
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
  return { yard, pieces };
}

function yardOf(
  width: number,
  height: number,
  house: HouseCells,
  isBand: (x: number, y: number) => boolean,
): YardRect | undefined {
  let minX = Infinity;
  let maxX = -Infinity;
  for (const cell of house.cells) {
    const x = Number(cell.split(",")[0]);
    minX = Math.min(minX, x);
    maxX = Math.max(maxX, x);
  }
  if (!Number.isFinite(minX)) return undefined;
  const west = minX - YARD_WEST;
  const east = maxX + YARD_EAST;
  const south = house.door.y + 1;
  if (west < 0 || east >= width || south >= height) return undefined;
  // The yard runs north to the band's foot (the cliff); no band, no yard.
  let north = 0;
  for (let x = west; x <= east; x++) {
    let d = 0;
    while (d < height && isBand(x, d)) d++;
    north = Math.max(north, d);
  }
  if (north === 0 || north >= south) return undefined;
  const gate: [number, number] = [
    house.door.x - GATE_HALF,
    house.door.x + GATE_HALF,
  ];
  return { west, east, north, south, gate };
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
