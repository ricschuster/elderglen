/**
 * The wooden post and rail fence on maps other than the standard farm (note 138 O6 P3):
 * which placeholder wall tiles draw as fence, and which picture stands where. Look only
 * and pure: no Phaser here, and nothing here blocks (the tiles stay walls in the map).
 */
import type { BoundaryArt } from "./boundaries";

/** A box of tiles, inclusive. */
export interface FenceBox {
  x0: number;
  y0: number;
  x1: number;
  y1: number;
}

/**
 * Per map, the boxes whose wall tiles are fence rather than stone wall. A wall tile outside
 * these boxes keeps its stone look. Forest: the farmstead's yard, its north-east and west
 * paddocks and the one tile beside the house (note 138, "Farmstead yard").
 */
export const FENCE_BOXES: Readonly<Record<string, readonly FenceBox[]>> = {
  forest: [
    { x0: 94, y0: 23, x1: 108, y1: 29 },
    { x0: 103, y0: 16, x1: 108, y1: 22 },
    { x0: 102, y0: 22, x1: 102, y1: 22 },
    { x0: 85, y0: 26, x1: 90, y1: 32 },
  ],
};

/** Whether (x, y) lies in one of the map's fence boxes. */
export function inFenceBox(mapId: string, x: number, y: number): boolean {
  return (FENCE_BOXES[mapId] ?? []).some(
    (b) => x >= b.x0 && x <= b.x1 && y >= b.y0 && y <= b.y1,
  );
}

/** One picture of the fence: `cx` is its centre across in tiles, `row` the row it stands on. */
export interface FencePiece {
  art: BoundaryArt;
  cx: number;
  row: number;
}

/**
 * The pieces for a set of fence cells: a post on every cell (post-a or post-b by `rand`,
 * under 0.6 for a), and a rail between two cells side by side. A run going north to south
 * is posts only: the rail picture is a side view and would not read down the screen.
 */
export function fencePieces(
  isFence: (x: number, y: number) => boolean,
  cells: readonly { x: number; y: number }[],
  rand: (x: number, y: number) => number,
): FencePiece[] {
  const out: FencePiece[] = [];
  for (const { x, y } of cells) {
    if (isFence(x + 1, y)) out.push({ art: "rail", cx: x + 1, row: y });
    out.push({
      art: rand(x, y) < 0.6 ? "post-a" : "post-b",
      cx: x + 0.5,
      row: y,
    });
  }
  return out;
}

/** A hand picked yard picture: a standing hay bale or a flat grass tuft, at a tile. */
export interface YardDress {
  kind: "hay" | "tuft-a" | "tuft-b" | "tuft-c" | "tuft-d";
  x: number;
  y: number;
}

/**
 * The farmstead's yard dressing (inside x 95 to 107, y 23 to 28): hay by the fence, grass
 * tufts toward the corners. Hoof marks have no picture yet.
 */
export const YARD_DRESSING: Readonly<Record<string, readonly YardDress[]>> = {
  forest: [
    { kind: "hay", x: 106, y: 24 },
    { kind: "hay", x: 95, y: 28 },
    { kind: "tuft-a", x: 95.3, y: 23.6 },
    { kind: "tuft-b", x: 107.3, y: 27.7 },
    { kind: "tuft-c", x: 98.2, y: 28.5 },
    { kind: "tuft-d", x: 104.4, y: 28.4 },
    { kind: "tuft-a", x: 107.2, y: 23.4 },
    { kind: "tuft-c", x: 100.6, y: 23.3 },
    { kind: "tuft-b", x: 95.4, y: 25.9 },
  ],
};
