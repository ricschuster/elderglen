import { woodKind, type CellRand } from "./edgewoods";
import type { TreeArt } from "./treeart";

/**
 * The farm's north edge as a rock cliff (note 119 step 11.2, note 55's raised cliff
 * line): which picture each column of the band draws, and the edge woods above it. Look
 * only and pure: no Phaser here, no rule reads it.
 *
 * The band is the run of wall (and door) tiles down from the top row in each column. Each
 * band column draws one face piece standing on the band's bottom edge: an end piece where
 * the band stops beside a column without one (the Forest gap), the foot piece where side
 * woods start under it, the cave's mouth over a run of door tiles at the band's foot, and
 * otherwise a face variant by the column's hash. The woods above stand behind the face,
 * about one tree every two columns, kept clear of the band's ends, so only their canopies
 * show over the lip.
 */

/** The face pieces: plain, crack, ledge, roots, foot, the two ends and the cave mouth. */
export type CliffPiece =
  "a" | "b" | "c" | "d" | "foot" | "end-l" | "end-r" | "cave";

export const CLIFF_PIECES: readonly CliffPiece[] = [
  "a",
  "b",
  "c",
  "d",
  "foot",
  "end-l",
  "end-r",
  "cave",
];

/** The sheet key of a face piece in a season. */
export function cliffKey(piece: CliffPiece, season: string): string {
  return `cliff-${season}-${piece}`;
}

/** Weights of the face variants on a plain stretch. */
const VARIANT_WEIGHTS: readonly (readonly [CliffPiece, number])[] = [
  ["a", 9],
  ["b", 4],
  ["c", 3],
  ["d", 4],
];

/** Salts for the separate draws of one column. */
const SALT = { variant: 71, tree: 72, dx: 73, dy: 74, flip: 75 } as const;

/**
 * Pixels over the band's foot the woods' trunks stand, at the least: behind the rock face,
 * so the canopies hang down to the lip and the trunks are hidden (look only).
 */
export const TREE_RISE = 22;

export interface PlacedCliff {
  piece: CliffPiece;
  /** The leftmost column the picture covers, and how many it covers (2 for the cave). */
  x: number;
  span: number;
  /** The band's depth there in tiles: the picture stands on row `rows`' top edge. */
  rows: number;
}

export interface LipTree {
  /** The column, the foot's offset across in pixels, and its height over the band's foot. */
  x: number;
  dx: number;
  /** Pixels above the band's foot the trunk stands, behind the face. */
  rise: number;
  kind: TreeArt;
  flip: boolean;
}

export interface NorthCliff {
  /** Each band column's depth in tiles (0 where the column has no band). */
  depth: number[];
  pieces: PlacedCliff[];
  trees: LipTree[];
}

/**
 * The cliff for a map `width` columns wide. `isBand` says whether a tile is a wall or
 * door tile, `isDoor` whether it is the cave's door, `isWood` whether it is edge woods.
 */
export function northCliff(
  width: number,
  isBand: (x: number, y: number) => boolean,
  isDoor: (x: number, y: number) => boolean,
  isWood: (x: number, y: number) => boolean,
  rand: CellRand,
): NorthCliff {
  const depth: number[] = [];
  for (let x = 0; x < width; x++) {
    let d = 0;
    while (isBand(x, d)) d++;
    depth.push(d);
  }
  // Off the map's sides the band runs on, so the face runs out of the view there.
  const has = (x: number) => x < 0 || x >= width || depth[x]! > 0;
  const doorAt = (x: number) =>
    x >= 0 && x < width && depth[x]! > 0 && isDoor(x, depth[x]! - 1);
  const pieces: PlacedCliff[] = [];
  for (let x = 0; x < width; x++) {
    const rows = depth[x]!;
    if (rows === 0) continue;
    if (doorAt(x)) {
      let span = 1;
      while (doorAt(x + span) && depth[x + span] === rows) span++;
      pieces.push({ piece: "cave", x, span, rows });
      x += span - 1;
      continue;
    }
    let piece: CliffPiece;
    if (!has(x - 1)) piece = "end-l";
    else if (!has(x + 1)) piece = "end-r";
    else if (isWood(x, rows)) piece = "foot";
    else piece = pick(rand(x, 0, SALT.variant));
    pieces.push({ piece, x, span: 1, rows });
  }
  const trees: LipTree[] = [];
  for (let x = 0; x < width; x++) {
    // Clear of the band's ends by two columns, so no canopy hangs over the gap.
    let clear = true;
    for (let k = -2; k <= 2; k++) if (!has(x + k)) clear = false;
    if (!clear || depth[x]! < 3) continue;
    const last = trees[trees.length - 1];
    if (last && x - last.x < 2) continue;
    if (last && x - last.x < 3 && rand(x, 0, SALT.tree) < 0.5) continue;
    trees.push({
      x,
      dx: Math.floor(rand(x, 0, SALT.dx) * 9) - 4,
      rise: TREE_RISE + Math.floor(rand(x, 0, SALT.dy) * 8),
      kind: woodKind(x, 0, rand),
      flip: rand(x, 0, SALT.flip) < 0.5,
    });
  }
  return { depth, pieces, trees };
}

function pick(r: number): CliffPiece {
  const total = VARIANT_WEIGHTS.reduce((s, [, w]) => s + w, 0);
  let t = r * total;
  for (const [piece, w] of VARIANT_WEIGHTS) {
    if (t < w) return piece;
    t -= w;
  }
  return "a";
}
