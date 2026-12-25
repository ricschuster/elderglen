/**
 * The dual grid ground picker (notes 115 and 116, note 119 step 6): which piece of a
 * ground sheet goes on each map cell corner. A port of `px dualgrid`'s choice
 * (`art-source/tools/px.py`: corner_mask, choose_piece, strip_names, pick_variant), read
 * from the one rules table both sides share, `art-source/terrain/dualgrid-rules.json`.
 * Free of Phaser and the DOM.
 *
 * A spot (x, y), 0 <= x <= width and 0 <= y <= height, sits half a tile up and left of
 * cell (x, y); its corners are cells (x-1, y-1) tl, (x, y-1) tr, (x-1, y) bl, (x, y) br.
 * Cells off the map copy the nearest map cell.
 */
import {
  corner_bits as BITS,
  diagonal as DIAGONAL,
  pieces as PIECES,
  variants as VARIANTS,
} from "../../art-source/terrain/dualgrid-rules.json";

/** Whether a map cell has the ground. Called with cells on the map only. */
export type HasGround = (x: number, y: number) => boolean;

/** A piece placed on a spot: draw its cell with its top left at (x * 16 - 8, y * 16 - 8). */
export interface PlacedPiece {
  name: string;
  x: number;
  y: number;
}

interface DiagonalPiece {
  name: string;
  along: number[];
  across?: string[];
}

const diagonalPieces = DIAGONAL.pieces as Record<string, DiagonalPiece>;
const pieceNames = PIECES as Record<string, string>;

/** The corner mask of spot (x, y): tl 8, tr 4, bl 2, br 1 (rules `corner_bits`). */
export function cornerMask(has: HasGround, x: number, y: number): number {
  return (
    (has(x - 1, y - 1) ? BITS.tl : 0) |
    (has(x, y - 1) ? BITS.tr : 0) |
    (has(x - 1, y) ? BITS.bl : 0) |
    (has(x, y) ? BITS.br : 0)
  );
}

/** The pieces chosen for a spot: `names` to draw, `plain` the fallback for a missing diagonal. */
export interface PieceChoice {
  names: string[];
  plain: string;
}

/**
 * The piece names for spot (x, y), or null for the empty piece. A diagonal cell (or a
 * join's across pair) when the note 115 rule asks for it: the same mask repeats along
 * its 45 degree line in a run of `min_run` or more, and no corner guard holds.
 */
export function choosePiece(
  has: HasGround,
  x: number,
  y: number,
): PieceChoice | null {
  const maskAt = (sx: number, sy: number) => cornerMask(has, sx, sy);
  const b = maskAt(x, y);
  if (!b) return null;
  const plain = pieceNames[b]!;
  const d = diagonalPieces[b];
  if (!d) return { names: [plain], plain };
  const run = (dx: number, dy: number): number => {
    let n = 1;
    for (const sgn of [1, -1]) {
      let k = 1;
      while (maskAt(x + sgn * k * dx, y + sgn * k * dy) === b) {
        n++;
        k++;
      }
    }
    return n;
  };
  const [dx, dy] = d.along as [number, number];
  if (run(dx, dy) < DIAGONAL.min_run) {
    if (d.across && run(dx, -dy) >= DIAGONAL.min_run)
      return { names: [...d.across], plain };
    return { names: [plain], plain };
  }
  const g = DIAGONAL.guard;
  if (g.corners.includes(b)) {
    for (const [ax, ay] of [
      [1, 0],
      [-1, 0],
      [0, 1],
      [0, -1],
    ] as const) {
      const s = maskAt(x + ax, y + ay);
      if (!g.straight.includes(s)) continue;
      let straight = true;
      for (let k = 2; k <= g.min_straight_run; k++)
        if (maskAt(x + ax * k, y + ay * k) !== s) straight = false;
      if (straight) return { names: [plain], plain };
    }
  }
  return { names: [d.name], plain };
}

/** The plain piece for spot (x, y), never a diagonal, or null for the empty piece. */
export function plainPiece(
  has: HasGround,
  x: number,
  y: number,
): PieceChoice | null {
  const b = cornerMask(has, x, y);
  if (!b) return null;
  const plain = pieceNames[b]!;
  return { names: [plain], plain };
}

/** The cells of a ground that a diagonal outer corner or join covers, by its plain kind. */
const STRIP_CELLS: Record<string, readonly (readonly [number, number])[]> = {
  "corner-tl": [[-1, -1]],
  "corner-tr": [[0, -1]],
  "corner-bl": [[-1, 0]],
  "corner-br": [[0, 0]],
  "join-tlbr": [
    [-1, -1],
    [0, 0],
  ],
  "join-trbl": [
    [0, -1],
    [-1, 0],
  ],
};

const stripOffsets = DIAGONAL.strip.offset as Record<string, number>;

/**
 * Rules `diagonal.strip`: a diagonal outer corner or join whose cells of this ground are
 * all strip cells (no cell of the ground beside it, one diagonally) takes the strip cell
 * (name plus suffix), cut wider, so a one tile diagonal strip is not a sliver.
 */
export function stripNames(
  names: readonly string[],
  has: HasGround,
  x: number,
  y: number,
  ground: string,
): string[] {
  if (!(ground in stripOffsets)) return [...names];
  const side = (cx: number, cy: number) =>
    has(cx + 1, cy) || has(cx - 1, cy) || has(cx, cy + 1) || has(cx, cy - 1);
  const corner = (cx: number, cy: number) =>
    has(cx + 1, cy + 1) ||
    has(cx + 1, cy - 1) ||
    has(cx - 1, cy + 1) ||
    has(cx - 1, cy - 1);
  const strip = (cx: number, cy: number) => !side(cx, cy) && corner(cx, cy);
  return names.map((n) => {
    const cells = n.startsWith("diag-")
      ? STRIP_CELLS[n.slice("diag-".length)]
      : undefined;
    return cells && cells.every(([dx, dy]) => strip(x + dx, y + dy))
      ? n + DIAGONAL.strip.suffix
      : n;
  });
}

/** The rules' variant hash (unsigned 32 bit), the same numbers as px `variant_hash`. */
export function variantHash(x: number, y: number, salt: number): number {
  let h = (Math.imul(x, 374761393) + Math.imul(y, 668265263) + salt) >>> 0;
  h = Math.imul((h ^ (h >>> 13)) >>> 0, 1274126177) >>> 0;
  return (h ^ (h >>> 16)) >>> 0;
}

/** The Java string hash of a ground type, unsigned 32 bit (px `string_salt`). */
export function stringSalt(s: string): number {
  let h = 0;
  for (let i = 0; i < s.length; i++)
    h = (Math.imul(h, 31) + s.charCodeAt(i)) >>> 0;
  return h;
}

/** The variants of `name` the sheet holds, for the even spots and the odd ones. */
function variantSides(cells: ReadonlySet<string>, name: string): string[][] {
  const opts = VARIANTS.suffixes
    .map((s) => name + s)
    .filter((n) => cells.has(n));
  return opts.length >= VARIANTS.checker_from
    ? [0, 1].map((side) => opts.filter((_, i) => i % 2 === side))
    : [opts, opts];
}

/**
 * Pick `name` or one of its variants (`-v2` to `-v8`) that the sheet holds, by the
 * spot's hash; with `checker_from` or more options, spots side by side never match.
 * Null when the sheet holds none of them.
 */
export function pickVariant(
  cells: ReadonlySet<string>,
  name: string,
  x: number,
  y: number,
  ground: string,
): string | null {
  const opts = variantSides(cells, name)[(x + y) % 2] ?? [];
  if (!opts.length) return null;
  return opts[variantHash(x, y, stringSalt(ground)) % opts.length]!;
}

/**
 * Every piece of one ground over a map, spot by spot in rows: the dual grid choice, the
 * strip rule, a variant by hash, falling back to the plain piece when a diagonal cell is
 * missing; spots the sheet has no cell for are left out. `has` is asked about map cells
 * only (cells off the map copy the nearest). `cells` are the sheet's piece names
 * without the sheet prefix.
 */
export function placeGround(
  width: number,
  height: number,
  has: HasGround,
  ground: string,
  cells: ReadonlySet<string>,
): PlacedPiece[] {
  const spots: Spot[] = [];
  for (let y = 0; y <= height; y++)
    for (let x = 0; x <= width; x++) spots.push({ x, y });
  return placeGroundAt(width, height, has, ground, cells, spots);
}

/** A spot of the dual grid (a map cell corner), 0 <= x <= width, 0 <= y <= height. */
export interface Spot {
  x: number;
  y: number;
}

/**
 * The pieces of one ground on the given spots only, in their order: the same choice as
 * `placeGround` makes for those spots, so a live layer can redraw just the spots around
 * a change (`spotsNear`). With `straight`, no diagonal pieces: every spot takes its plain
 * piece, so the edge keeps to the tile grid (the soil beds, where a diagonal would lay
 * grass over half of a hoed tile and soil over half of an unhoed one).
 */
export function placeGroundAt(
  width: number,
  height: number,
  has: HasGround,
  ground: string,
  cells: ReadonlySet<string>,
  spots: Iterable<Spot>,
  straight = false,
): PlacedPiece[] {
  const clamp = (v: number, n: number) => Math.min(n - 1, Math.max(0, v));
  const hasAt: HasGround = (x, y) => has(clamp(x, width), clamp(y, height));
  const suffix = DIAGONAL.strip.suffix;
  const out: PlacedPiece[] = [];
  // `pickVariant`, with the sheet's options for a name looked up once a call.
  const salt = stringSalt(ground);
  const known = new Map<string, string[][]>();
  const pick = (name: string, x: number, y: number): string | null => {
    let sides = known.get(name);
    if (!sides) known.set(name, (sides = variantSides(cells, name)));
    const opts = sides[(x + y) & 1]!;
    if (!opts.length) return null;
    return opts[variantHash(x, y, salt) % opts.length]!;
  };
  for (const { x, y } of spots) {
    const got = straight ? plainPiece(hasAt, x, y) : choosePiece(hasAt, x, y);
    if (!got) continue;
    let names: (string | null)[] = stripNames(
      got.names,
      hasAt,
      x,
      y,
      ground,
    ).map(
      (n) =>
        pick(n, x, y) ??
        (n.endsWith(suffix) ? pick(n.slice(0, -suffix.length), x, y) : null),
    );
    if (
      names.includes(null) &&
      !(got.names.length === 1 && got.names[0] === got.plain)
    )
      names = [pick(got.plain, x, y)];
    if (names.includes(null)) continue;
    for (const name of names as string[]) out.push({ name, x, y });
  }
  return out;
}

/**
 * How far, in spots, a spot's choice looks at other spots' corner masks: the 45 degree
 * run needs `min_run - 1` spots each way, the corner guard `min_straight_run` along an
 * axis, and the strip rule the cells next to its corners (1).
 */
export const SPOT_REACH = Math.max(
  DIAGONAL.min_run - 1,
  DIAGONAL.guard.min_straight_run,
  1,
);

/**
 * The spots whose pieces can change when the given map cells change, each once, in rows:
 * every spot within `SPOT_REACH` of the four spots around a changed cell, kept on the map
 * (0 to width, 0 to height). A cell's own spots are (x, y) to (x + 1, y + 1).
 */
export function spotsNear(
  changed: Iterable<Spot>,
  width: number,
  height: number,
): Spot[] {
  const seen = new Set<number>();
  const row = width + 1;
  for (const c of changed)
    for (
      let y = Math.max(0, c.y - SPOT_REACH);
      y <= Math.min(height, c.y + 1 + SPOT_REACH);
      y++
    )
      for (
        let x = Math.max(0, c.x - SPOT_REACH);
        x <= Math.min(width, c.x + 1 + SPOT_REACH);
        x++
      )
        seen.add(y * row + x);
  return [...seen]
    .sort((a, b) => a - b)
    .map((i) => ({ x: i % row, y: Math.floor(i / row) }));
}
