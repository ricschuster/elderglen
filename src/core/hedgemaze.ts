import type { Margin, WoodTree } from "./edgewoods";
import { hedgeMazeKey } from "./scenery";
import type { TreeArt } from "./treeart";

/**
 * How the Hollow Eve mazes are drawn (note 147 M7): the hedge as one row of pictures a map row, so
 * a figure sorts between two rows, and what stands round it. Pure: no Phaser here.
 */

/** Maps whose tree cells are clipped hedge walls, not woods. */
const HEDGE_MAPS: ReadonlySet<string> = new Set(["hedge", "hedge-even"]);

export const isHedgeMap = (mapId: string): boolean => HEDGE_MAPS.has(mapId);

/** Cells of hedge drawn past each edge of the map. The row past the south edge shows its front. */
export const HEDGE_RIM: Margin = { left: 2, right: 2, top: 1, bottom: 1 };

/** Everything drawn past the map's edge, in cells: the rim, then a dark wood. */
export const HEDGE_MARGIN: Margin = { left: 5, right: 5, top: 3, bottom: 12 };

/** Pixels of shade on the ground below a hedge's front. */
export const HEDGE_SHADE_PX = 3;

/** The dark the maze keeps at full night, lighter than elsewhere so that its paths can be read. */
export const HEDGE_NIGHT: readonly [number, number, number] = [
  0.27, 0.25, 0.44,
];

export interface HedgeRow {
  y: number;
  cells: { x: number; key: string }[];
}

/**
 * The hedge of a map with its rim, row by row from the north. A cell inside the map is hedge as
 * the map says; one in the rim is hedge always, and past the rim it is open ground.
 */
export function hedgeRows(
  width: number,
  height: number,
  isHedge: (x: number, y: number) => boolean,
): HedgeRow[] {
  const { left, right, top, bottom } = HEDGE_RIM;
  const hedge = (x: number, y: number): boolean => {
    if (x < -left || y < -top || x >= width + right || y >= height + bottom)
      return false;
    if (x < 0 || y < 0 || x >= width || y >= height) return true;
    return isHedge(x, y);
  };
  const rows: HedgeRow[] = [];
  for (let y = -top; y < height + bottom; y++) {
    const cells: HedgeRow["cells"] = [];
    for (let x = -left; x < width + right; x++)
      if (hedge(x, y)) cells.push({ x, key: hedgeMazeKey(hedge, x, y) });
    if (cells.length) rows.push({ y, cells });
  }
  return rows;
}

const KINDS: readonly TreeArt[] = ["oak", "yew", "birch", "oak", "pine", "yew"];

/** How far a grown tree's crown reaches from its foot, in cells: to a side, and up. */
export const HEDGE_TREE = { side: 1.5, up: 5 } as const;

/**
 * The trees round the maze, their feet outside the rim. None reaches over an open cell: they
 * stand behind the north hedge, beside the side ones, and low enough in the south.
 */
export function hedgeWood(
  width: number,
  height: number,
  rand: (x: number, y: number, salt?: number) => number,
): WoodTree[] {
  const out: WoodTree[] = [];
  const add = (x: number, y: number) =>
    out.push({
      x,
      y,
      kind: KINDS[Math.floor(rand(x, y, 91) * KINDS.length)]!,
      flip: rand(x, y, 92) < 0.5,
      dx: Math.round(rand(x, y, 93) * 6 - 3),
      dy: -Math.round(rand(x, y, 94) * 6),
    });
  const { left, right, bottom } = HEDGE_RIM;
  for (let x = -4; x < width + 4; x += 2) add(x, x % 4 === 0 ? -2 : -3);
  for (let y = 1; y < height + bottom + 4; y += 2) {
    const out = y % 4 === 1 ? 1 : 0;
    add(-left - 2 - out, y);
    add(width + right + 1 + out, y + 1);
  }
  for (let x = -2; x < width + 3; x += 2)
    add(x, height + bottom + (x % 4 === 0 ? 4 : 5));
  return out.sort((a, b) => a.y - b.y || a.x - b.x);
}
