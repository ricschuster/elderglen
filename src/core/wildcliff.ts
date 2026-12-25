/**
 * The wild maps' cliffs (note 147, package A1): the names, sizes and sheet keys of the pictures
 * that turn a mass of wall cells into raised ground. Look only and pure: no Phaser here, and no
 * rule reads it. `wildCliffMass` finds the masses and `wildCliffs` places the pieces by the rules
 * below; `scenes/art-wildcliff.ts` draws them (package E2).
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
 * | `tall`  | 84 px high | 5 rows and 4 px  | 6 rows or more; has a ledge       |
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

type CellTest = (x: number, y: number) => boolean;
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
  const seen = new Set<string>();
  const inside = (x: number, y: number) =>
    x >= 0 && y >= 0 && x < width && y < height;
  for (let sy = 0; sy < height; sy++)
    for (let sx = 0; sx < width; sx++) {
      if (seen.has(cellKey(sx, sy)) || !wall(sx, sy)) continue;
      const group: [number, number][] = [[sx, sy]];
      seen.add(cellKey(sx, sy));
      let built = false;
      const box = { x0: sx, y0: sy, x1: sx, y1: sy };
      for (let i = 0; i < group.length; i++) {
        const [x, y] = group[i]!;
        box.x0 = Math.min(box.x0, x);
        box.x1 = Math.max(box.x1, x);
        box.y1 = Math.max(box.y1, y);
        for (const [dx, dy] of [
          [1, 0],
          [-1, 0],
          [0, 1],
          [0, -1],
        ] as const) {
          const [nx, ny] = [x + dx, y + dy];
          if (!inside(nx, ny)) continue;
          if (shell(nx, ny)) built = true;
          if (seen.has(cellKey(nx, ny)) || !wall(nx, ny)) continue;
          seen.add(cellKey(nx, ny));
          group.push([nx, ny]);
        }
      }
      const w = box.x1 - box.x0 + 1;
      const h = box.y1 - box.y0 + 1;
      if (built || w < 2 || (h < 2 && w < 5)) continue;
      for (const [x, y] of group) {
        out.add(cellKey(x, y));
        for (let q = y + 1; q < height && claimed(x, q); q++)
          out.add(cellKey(x, q));
      }
    }
  return out;
}

/** One picture of a cliff, in draw order. */
export interface CliffDraw {
  /** A `face` stands with its bottom centre on the foot of cell `y`; a `tile` lies on its cell. */
  kind: "face" | "tile";
  piece: string;
  rock: WildCliffRock;
  /** The cell, or a face's westmost column and foot row. */
  x: number;
  y: number;
  /** The columns a face covers. */
  span: 1 | 2;
  /** The part of the cell a tile keeps, in pixels: left, top, right, bottom. */
  clip?: readonly [number, number, number, number];
  /** Only this half of a face: a column that is a corner on both sides is made of two. */
  half?: "l" | "r";
  /** Mirrored: a `blend` that turns from grey on the left to brown. */
  flip?: boolean;
}

/** Faces on one foot row that reach `px` pixels over open ground behind the mass. */
export interface CliffOver {
  x: number;
  w: number;
  /** The foot row, and the mass's top row in these columns. */
  foot: number;
  top: number;
  px: number;
}

export interface CliffPlan {
  draws: CliffDraw[];
  /** The parts that must hide a figure standing north of the mass. */
  over: CliffOver[];
}

/** A run's height, from the rows its thinnest column has. */
export function wildCliffHeight(rows: number): WildCliffHeight {
  return rows >= 6 ? "tall" : rows >= 4 ? "short" : "low";
}

/** The dressed and plain columns by weight; `crack` is rare. */
const COLUMN_WEIGHTS: readonly (readonly [string, number])[] = [
  ...WILD_CLIFF_PLAIN.map((f) => [f, 8] as const),
  ["foot", 3],
  ["moss", 3],
  ["crack", 1],
];
const WIDE_B = 0.09;
const WIDE_A = 0.03;
const MARKS = 0.08;

function pickColumn(r: number, last: string | undefined): string {
  const pool = COLUMN_WEIGHTS.filter(([f]) => f !== last);
  let at = r * pool.reduce((sum, [, w]) => sum + w, 0);
  for (const [f, w] of pool) if ((at -= w) < 0) return f;
  return pool[0]![0];
}

/**
 * Place the pieces over a mass, by the rules at the top of this file. `rockAt` is asked at a
 * column's foot, `rand` is a stable 0 to 1 by cell and salt. Past the map's edge the mass is
 * taken to run on, so a border shows no side and no foot there.
 */
export function wildCliffs(
  width: number,
  height: number,
  mass: CellTest,
  rockAt: (x: number, y: number) => WildCliffRock,
  rand: (x: number, y: number, salt: number) => number,
): CliffPlan {
  const solid: CellTest = (x, y) =>
    mass(
      Math.min(width - 1, Math.max(0, x)),
      Math.min(height - 1, Math.max(0, y)),
    );
  interface Column {
    x: number;
    y: number;
    depth: number;
    h: WildCliffHeight;
    rock: WildCliffRock;
  }
  const feet = new Map<string, Column>();
  const rockOf = new Map<string, WildCliffRock>();
  const footOf = new Map<string, Column>();
  const runs: Column[][] = [];
  for (let y = 0; y < height; y++) {
    let run: Column[] = [];
    for (let x = 0; x < width; x++) {
      if (!mass(x, y) || solid(x, y + 1)) {
        run = [];
        continue;
      }
      let depth = 1;
      while (y - depth >= 0 && mass(x, y - depth)) depth++;
      const c: Column = { x, y, depth, h: "low", rock: rockAt(x, y) };
      if (run.length === 0) runs.push(run);
      run.push(c);
      feet.set(cellKey(x, y), c);
    }
  }
  const plain = (c: Column | undefined): boolean =>
    c !== undefined &&
    solid(c.x - 1, c.y) &&
    solid(c.x + 1, c.y) &&
    !solid(c.x - 1, c.y + 1) &&
    !solid(c.x + 1, c.y + 1);
  /** The west column of each blend, true when it is mirrored. */
  const blends = new Map<string, boolean>();
  for (const run of runs) {
    const h = wildCliffHeight(Math.min(...run.map((c) => c.depth)));
    for (const c of run) c.h = h;
    for (let i = 1; i < run.length; i++) {
      const [west, east] = [run[i - 1]!.rock, run[i]!.rock];
      if (west === east) continue;
      // The two columns astride the change, or the nearest pair with no corner in it.
      const at = [0, -1, 1, -2, 2, -3, 3]
        .map((d) => i + d)
        .find((k) => k > 0 && plain(run[k - 1]) && plain(run[k]));
      if (at === undefined) continue;
      for (let k = at; k < i; k++) run[k]!.rock = east;
      for (let k = i; k < at; k++) run[k]!.rock = west;
      blends.set(cellKey(run[at - 1]!.x, run[at - 1]!.y), west === "grey");
      i = Math.max(i, at);
    }
    for (const c of run)
      for (let k = 0; k < c.depth; k++) {
        rockOf.set(cellKey(c.x, c.y - k), c.rock);
        footOf.set(cellKey(c.x, c.y - k), c);
      }
  }
  const rock = (x: number, y: number): WildCliffRock =>
    rockOf.get(cellKey(x, y)) ?? rockAt(x, y);
  const covered: CellTest = (x, y) => {
    const c = footOf.get(cellKey(x, y));
    return c !== undefined && c.y - y < WILD_CLIFF_HEIGHTS[c.h].rows;
  };

  const draws: CliffDraw[] = [];
  const tile = (
    piece: string,
    x: number,
    y: number,
    clip?: CliffDraw["clip"],
  ): void => {
    draws.push({
      kind: "tile",
      piece,
      rock: rock(x, y),
      x,
      y,
      span: 1,
      ...(clip ? { clip } : {}),
    });
  };
  const abc = (x: number, y: number) =>
    "abc"[Math.floor(rand(x, y, 151) * 3)] ?? "a";
  const cells: [number, number][] = [];
  for (let y = 0; y < height; y++)
    for (let x = 0; x < width; x++) if (mass(x, y)) cells.push([x, y]);

  // The bare tops of the grey rock; brown keeps the ground's own grass.
  for (const [x, y] of cells) {
    if (rock(x, y) !== "grey") continue;
    const under = covered(x, y);
    if (under && (covered(x, y - 1) || !solid(x, y - 1))) continue;
    const clip = [
      solid(x - 1, y) ? 0 : 4,
      solid(x, y - 1) ? 0 : 4,
      solid(x + 1, y) ? 16 : 12,
      under ? 4 : 16,
    ] as const;
    tile(topPiece(x, y), x, y, clip);
    if (under) continue;
    for (const [n, dx, dy] of [
      ["l", -1, 0],
      ["r", 1, 0],
      ["u", 0, -1],
      ["d", 0, 1],
    ] as const)
      if (mass(x + dx, y + dy) && rock(x + dx, y + dy) === "brown")
        tile(`fringe-${n}`, x, y);
    const inner =
      solid(x - 1, y) &&
      solid(x + 1, y) &&
      solid(x, y - 1) &&
      !covered(x, y + 1);
    if (inner && rand(x, y, 152) < MARKS)
      tile(`mark-${"abcd"[Math.floor(rand(x, y, 153) * 4)] ?? "a"}`, x, y);
  }

  // The rims over the tops: back edge, sides and their corners.
  for (const [x, y] of cells) {
    if (covered(x, y)) continue;
    const n = !solid(x, y - 1);
    const w = !solid(x - 1, y);
    const e = !solid(x + 1, y);
    if (n && w && e) {
      tile("back-l", x, y, [0, 0, 8, 16]);
      tile("back-r", x, y, [8, 0, 16, 16]);
    } else if (n && w) tile("back-l", x, y);
    else if (n && e) tile("back-r", x, y);
    else {
      if (n) tile(`back-${abc(x, y)}`, x, y);
      if (w) tile(`west-${abc(x, y)}`, x, y);
      if (e) tile(`east-${abc(x, y)}`, x, y);
    }
    if (!n && !w && !solid(x - 1, y - 1)) tile("nook-l", x, y);
    if (!n && !e && !solid(x + 1, y - 1)) tile("nook-r", x, y);
  }

  // The faces, back to front, each column's rims beside its neighbours' faces before its own.
  const beside = (c: Column): void => {
    for (let y = c.y; y > c.y - c.depth; y--) {
      if (covered(c.x, y)) continue;
      for (const side of [-1, 1] as const) {
        const f = footOf.get(cellKey(c.x + side, y));
        if (!f || f.y >= c.y || !covered(f.x, y)) continue;
        const top = f.y - y === WILD_CLIFF_HEIGHTS[f.h].rows - 1;
        if (top) tile(side < 0 ? "turn-r" : "turn-l", c.x, y);
        else tile(`${side < 0 ? "west" : "east"}-${abc(c.x, y)}`, c.x, y);
      }
    }
  };
  for (const run of runs) {
    let last: string | undefined;
    const face = (
      c: Column,
      name: string,
      more: Partial<CliffDraw> = {},
    ): void => {
      draws.push({
        kind: "face",
        piece: `${c.h}-${name}`,
        rock: c.rock,
        x: c.x,
        y: c.y,
        span: 1,
        ...more,
      });
    };
    for (const c of run) beside(c);
    for (let i = 0; i < run.length; i++) {
      const c = run[i]!;
      const next = run[i + 1];
      const flip = blends.get(cellKey(c.x, c.y));
      if (flip !== undefined) {
        // Only the grey family has the piece.
        face(c, WILD_CLIFF_BLEND, {
          span: 2,
          rock: "grey",
          ...(flip ? { flip } : {}),
        });
        last = undefined;
        i++;
        continue;
      }
      const left = !solid(c.x - 1, c.y)
        ? "end-l"
        : solid(c.x - 1, c.y + 1)
          ? "in-l"
          : undefined;
      const right = !solid(c.x + 1, c.y)
        ? "end-r"
        : solid(c.x + 1, c.y + 1)
          ? "in-r"
          : undefined;
      if (left && right) {
        face(c, left, { half: "l" });
        face(c, right, { half: "r" });
        continue;
      }
      if (left ?? right) {
        face(c, (left ?? right)!);
        continue;
      }
      const r = rand(c.x, c.y, 154);
      if (
        c.h !== "low" &&
        r < WIDE_A + WIDE_B &&
        plain(next) &&
        next!.rock === c.rock &&
        !blends.has(cellKey(next!.x, next!.y))
      ) {
        const name = r < WIDE_A ? "wide-a" : "wide-b";
        if (name !== last) {
          face(c, name, { span: 2 });
          last = name;
          i++;
          continue;
        }
      }
      last = pickColumn(rand(c.x, c.y, 155), last);
      face(c, last);
    }
  }

  const over: CliffOver[] = [];
  for (const run of runs)
    for (const c of run) {
      const px = WILD_CLIFF_HEIGHTS[c.h].px - c.depth * 16;
      if (px <= 0) continue;
      const prev = over[over.length - 1];
      if (
        prev &&
        prev.foot === c.y &&
        prev.px === px &&
        prev.x + prev.w === c.x
      )
        prev.w++;
      else over.push({ x: c.x, w: 1, foot: c.y, top: c.y - c.depth + 1, px });
    }
  return { draws, over };
}
