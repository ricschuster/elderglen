/**
 * The wild maps' cliffs (note 147, package A1): the names, sizes and sheet keys of the pictures
 * that turn a mass of wall cells into raised ground. Look only and pure: no Phaser here, and no
 * rule reads it. `wildCliffMass` finds the masses, `wildCliffs` in `core/cliffshape.ts` lays the pieces
 * along bent lines (E5), and `scenes/art-wildcliff.ts` draws them (package E2).
 *
 * Two families, the same pieces in both: `brown` (keys `wildcliff-<season>-<piece>`), the farm
 * cliff's rock with a grass lip, and `grey` (`wildcliff-grey-<season>-<piece>`), the mine side's
 * bare rock with a broken stone lip. The sources are `art-source/cliffs/`. Every picture's anchor
 * is its bottom centre: draw it with that pixel on the bottom row of its foot cell, centred on
 * the columns it covers (`rows * TILE - 1 - ay`, as `paintCliff` does for the farm's cliff).
 *
 * FACES stand on the foot of a mass, the last wall cell of a column. Name: `<height>-<face>`.
 *
 * | Height  | Picture    | Covers           | Use where the mass is             |
 * | ------- | ---------- | ---------------- | --------------------------------- |
 * | `low`   | 36 px high | 2 rows and 4 px  | 2 or 3 rows deep                  |
 * | `short` | 52 px high | 3 rows and 4 px  | 4 rows or more (the farm's height) |
 * | `tall`  | 84 px high | 5 rows and 4 px  | 6 rows or more                    |
 *
 * The 4 px are the lip hanging over the row above. Leave a row of top over the face where you
 * can. One run of columns with the same foot row takes one height: what its thinnest column
 * allows. A mass one row deep takes the low face, which then reaches a row up over the open
 * ground behind it; the maps should not have one.
 *
 * | Face               | Wide | Place                                                       |
 * | ------------------ | ---- | ----------------------------------------------------------- |
 * | `a` `b` `c` `d`    | 16   | any column, in any order, never the same twice running      |
 * | `foot`             | 16   | the same, with fallen rock at the foot                      |
 * | `moss`             | 16   | the same, with ivy (brown) or moss (grey)                   |
 * | `crack`            | 16   | the same, seldom: a split down the whole face               |
 * | `end-l` `end-r`    | 16   | the mass's west and east end: an outer corner               |
 * | `in-l` `in-r`      | 22   | a wall comes forward on the left or right: an inner corner; |
 * |                    |      | 3 px reach under the neighbour's rough edge on that side    |
 * | `wide-a` `wide-b`  | 32   | two plain columns at once: a rib of rock, a broken ledge;   |
 * |                    |      | not in `low`                                                |
 * | `blend` (grey)     | 32   | two columns at once: brown on the left turning to grey      |
 *
 * TILES are 16 by 16 and lie on one cell of the mass, over its top.
 *
 * | Tile                        | Place                                                        |
 * | --------------------------- | ------------------------------------------------------------ |
 * | `west-a` to `-c`, `east-..` | a cell above the face whose west or east neighbour is open   |
 * | `back-a` to `-c`            | a cell whose north neighbour is open                         |
 * | `back-l` `back-r`           | open to the north and the west, or the north and the east    |
 * | `nook-l` `nook-r`           | only the north west, or north east, neighbour is open        |
 * | `turn-l` `turn-r`           | beside a neighbour's face, on the row of that face's top (see below) |
 * | `top-1` to `top-16`         | a bare rock top: `topPiece(x, y)`, one big 4 by 4 pattern    |
 * | `fringe-l` `-r` `-u` `-d`   | a bare top whose left, right, upper or lower neighbour has grass |
 * | `mark-a` to `mark-d`        | loose bits on a bare top, seldom: chips, a rock, moss, a crack |
 * | `ledge-a` to `-d`, `-l` `-r` | a ledge on a face, in any order, and its thin west and east end |
 * | `scree-a` to `-c`           | fallen stones at a foot, bottom row on the ground            |
 *
 * A step of one to three rows is no corner: the face bends over it. The corner pieces are for larger
 * steps and for a mass's ends.
 *
 * Where a mass runs further south beside a face (an inner corner), the longer column shows its
 * side: from the row of the neighbour face's foot up to the face's top row it takes `west-*`
 * (the face lies to its west) or `east-*`, and on the top row itself `turn-r` or `turn-l`.
 *
 * The rims and ends are rough, so a bare top must not reach the cell's open sides: clip its tile
 * 4 px in from each open side, and under a face draw only the upper 4 px of the face's top row.
 *
 * Draw order: tops, fringes and marks; back and side rims; then the columns by foot row from
 * north to south, each one's rims beside its neighbours just before its own face.
 */
import type { Season } from "./calendar";

export type WildCliffRock = "brown" | "grey";
export type WildCliffHeight = "low" | "short" | "tall";

/** Each height's picture height in pixels, and the whole rows it covers above its foot. */
export const WILD_CLIFF_HEIGHTS: Readonly<
  Record<WildCliffHeight, { px: number; rows: number }>
> = {
  low: { px: 36, rows: 2 },
  short: { px: 52, rows: 3 },
  tall: { px: 84, rows: 5 },
};

/** The plain columns, which may stand in any order. */
export const WILD_CLIFF_PLAIN = ["a", "b", "c", "d"] as const;
/** The dressed columns, which may stand wherever a plain one may. */
export const WILD_CLIFF_DRESSED = ["foot", "moss", "crack"] as const;
/** The corners. */
export const WILD_CLIFF_CORNERS = ["end-l", "end-r", "in-l", "in-r"] as const;
/** Two columns wide; `low` has neither. */
export const WILD_CLIFF_WIDE = ["wide-a", "wide-b"] as const;
/** Two columns wide, grey family only: brown rock on the left turning to grey. */
export const WILD_CLIFF_BLEND = "blend";

export type WildCliffFace =
  | (typeof WILD_CLIFF_PLAIN)[number]
  | (typeof WILD_CLIFF_DRESSED)[number]
  | (typeof WILD_CLIFF_CORNERS)[number]
  | (typeof WILD_CLIFF_WIDE)[number]
  | typeof WILD_CLIFF_BLEND;

/** The 16 by 16 pieces other than the bare tops. */
export const WILD_CLIFF_TILES = [
  "west-a",
  "west-b",
  "west-c",
  "east-a",
  "east-b",
  "east-c",
  "back-a",
  "back-b",
  "back-c",
  "back-l",
  "back-r",
  "nook-l",
  "nook-r",
  "turn-l",
  "turn-r",
  "fringe-l",
  "fringe-r",
  "fringe-u",
  "fringe-d",
  "mark-a",
  "mark-b",
  "mark-c",
  "mark-d",
  "ledge-a",
  "ledge-b",
  "ledge-c",
  "ledge-d",
  "ledge-l",
  "ledge-r",
  "scree-a",
  "scree-b",
  "scree-c",
] as const;

/** The bare top's pattern is this many tiles wide and high. */
export const WILD_CLIFF_TOP_PERIOD = 4;

/** How many columns a face covers. */
export function wildCliffSpan(face: WildCliffFace): 1 | 2 {
  return face === "wide-a" || face === "wide-b" || face === "blend" ? 2 : 1;
}

/** The bare top tile of a cell: the pattern's place is fixed by the cell. */
export function topPiece(x: number, y: number): string {
  const n = WILD_CLIFF_TOP_PERIOD;
  const mod = (v: number) => ((v % n) + n) % n;
  return `top-${mod(y) * n + mod(x) + 1}`;
}

/** The sheet key of a piece (`tall-a`, `west-b`, `top-3`) in a season. */
export function wildCliffKey(
  piece: string,
  season: Season,
  rock: WildCliffRock = "brown",
): string {
  return `wildcliff-${rock === "grey" ? "grey-" : ""}${season}-${piece}`;
}

/** Every piece a family has, faces first. */
export function wildCliffPieces(rock: WildCliffRock): string[] {
  const faces = [
    ...WILD_CLIFF_PLAIN,
    ...WILD_CLIFF_DRESSED,
    ...WILD_CLIFF_CORNERS,
  ];
  const out: string[] = [];
  for (const height of ["short", "tall", "low"] as const) {
    out.push(...faces.map((f) => `${height}-${f}`));
    if (height !== "low")
      out.push(...WILD_CLIFF_WIDE.map((f) => `${height}-${f}`));
    if (rock === "grey") out.push(`${height}-${WILD_CLIFF_BLEND}`);
  }
  out.push(...WILD_CLIFF_TILES);
  for (let i = 1; i <= WILD_CLIFF_TOP_PERIOD ** 2; i++) out.push(`top-${i}`);
  return out;
}

/** A rectangle of cells, both ends included. */
export interface CliffBox {
  x0: number;
  y0: number;
  x1: number;
  y1: number;
}

/**
 * Where a map's cliffs are grey: a column of a mass is grey when its foot lies in one of these
 * boxes, else brown. A reshaped map changes its boxes here.
 */
export const WILD_CLIFF_GREY: Readonly<Record<string, readonly CliffBox[]>> = {
  quarry: [{ x0: 0, y0: 0, x1: 999, y1: 999 }],
  mountain: [
    { x0: 44, y0: 0, x1: 999, y1: 30 },
    { x0: 66, y0: 0, x1: 999, y1: 999 },
  ],
};

/** The rock of a column whose foot is at a cell of a map. */
export function wildCliffRock(
  mapId: string,
  x: number,
  y: number,
): WildCliffRock {
  return (WILD_CLIFF_GREY[mapId] ?? []).some(
    (b) => x >= b.x0 && x <= b.x1 && y >= b.y0 && y <= b.y1,
  )
    ? "grey"
    : "brown";
}

export type CellTest = (x: number, y: number) => boolean;
const cellKey = (x: number, y: number): string => `${x},${y}`;

/**
 * The cells of one tile layer that draw as cliff. `wall` is a wall cell no picture has claimed,
 * `claimed` a cell a building picture draws, `shell` a roof or door still drawn as a placeholder.
 * A wall group that touches a `shell` cell is a building, and one that is a single column, or a
 * single row under 5 cells, is a prop (a post, a bench): both keep the placeholder. Where a claimed
 * picture stands right under a mass (a mine mouth), the mass runs on behind it to its foot.
 */
export function wildCliffMass(
  width: number,
  height: number,
  wall: CellTest,
  claimed: CellTest = () => false,
  shell: CellTest = () => false,
): Set<string> {
  const out = new Set<string>();
  // Every cell once: 1 for a wall, 0 when it is none or already in a group.
  const left = new Uint8Array(width * height);
  for (let y = 0; y < height; y++)
    for (let x = 0; x < width; x++) if (wall(x, y)) left[y * width + x] = 1;
  for (let start = 0; start < left.length; start++) {
    if (!left[start]) continue;
    left[start] = 0;
    const group = [start];
    let built = false;
    const box = { x0: width, x1: 0, y1: 0 };
    const y0 = Math.floor(start / width);
    for (let i = 0; i < group.length; i++) {
      const at = group[i]!;
      const x = at % width;
      const y = (at - x) / width;
      box.x0 = Math.min(box.x0, x);
      box.x1 = Math.max(box.x1, x);
      box.y1 = Math.max(box.y1, y);
      for (let side = 0; side < 4; side++) {
        const nx = x + (side === 0 ? 1 : side === 1 ? -1 : 0);
        const ny = y + (side === 2 ? 1 : side === 3 ? -1 : 0);
        if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
        const next = ny * width + nx;
        if (left[next]) {
          left[next] = 0;
          group.push(next);
        } else if (!built && shell(nx, ny)) built = true;
      }
    }
    const w = box.x1 - box.x0 + 1;
    const h = box.y1 - y0 + 1;
    if (built || w < 2 || (h < 2 && w < 5)) continue;
    for (const at of group) {
      const x = at % width;
      const y = (at - x) / width;
      out.add(cellKey(x, y));
      for (let q = y + 1; q < height && claimed(x, q); q++)
        out.add(cellKey(x, q));
    }
  }
  return out;
}

/** A run's height, from the rows its thinnest column has. */
export function wildCliffHeight(rows: number): WildCliffHeight {
  return rows >= 6 ? "tall" : rows >= 4 ? "short" : "low";
}
