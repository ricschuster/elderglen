import type { PondShape } from "../core/pondshape";
import { DEPTH_CAP } from "../core/pondshape";
import { drop, type Work } from "../core/work";
import { dropCanvas, flushed } from "./canvas-work";
import { variantHash } from "../core/dualgrid";

/** Draws a ground layer's pieces onto a scratch canvas whose top left is map pixel (x0, y0). */
export type DrawLayer = (
  ctx: CanvasRenderingContext2D,
  x0: number,
  y0: number,
  /** The map cells that are read, when not all of them are. */
  seen?: (tx: number, ty: number) => boolean,
) => Work<void>;

/** Where the sea lies on a wild map (note 147 E1), and where the canvas starts. */
export interface Coast {
  /** The canvas pixel of map pixel (0, 0). */
  ox: number;
  oy: number;
  /** Whether a map cell is sea or touches it: no bank, no ice, the surf instead. */
  sea: (tx: number, ty: number) => boolean;
}

/** The part of a pond's box that lies on a canvas: its pixels, and where they start in both. */
export interface BoxPart {
  /** The part's top left in the shape's box. */
  x: number;
  y: number;
  /** The same corner on the canvas. */
  left: number;
  top: number;
  out: ImageData;
}

/** The part of `shape`'s box on the canvas of `ctx`, or undefined when none of it is. */
export function partOn(
  ctx: CanvasRenderingContext2D,
  shape: PondShape,
  coast?: Coast,
): BoxPart | undefined {
  const bx = shape.x0 + (coast?.ox ?? 0);
  const by = shape.y0 + (coast?.oy ?? 0);
  const left = Math.max(0, bx);
  const top = Math.max(0, by);
  const w = Math.min(ctx.canvas.width, bx + shape.w) - left;
  const h = Math.min(ctx.canvas.height, by + shape.h) - top;
  if (w <= 0 || h <= 0) return undefined;
  const out = ctx.getImageData(left, top, w, h);
  return { x: left - bx, y: top - by, left, top, out };
}

/** More cells than any map is wide, for one number a cell. */
const CELL_ROW = 4096;

/** The map cells of a part that are water or hold a pixel in or beside the outline. */
function touched(
  shape: PondShape,
  part: BoxPart,
  ts: number,
  isWater: (x: number, y: number) => boolean,
): Set<number> {
  const out = new Set<number>();
  const x1 = part.x + part.out.width;
  const y1 = part.y + part.out.height;
  for (
    let ty = Math.floor((shape.y0 + part.y) / ts);
    ty * ts < shape.y0 + y1;
    ty++
  )
    for (
      let tx = Math.floor((shape.x0 + part.x) / ts);
      tx * ts < shape.x0 + x1;
      tx++
    ) {
      let any = isWater(tx, ty);
      const bx = Math.max(part.x, tx * ts - shape.x0);
      const ex = Math.min(x1, (tx + 1) * ts - shape.x0);
      const by = Math.max(part.y, ty * ts - shape.y0);
      const ey = Math.min(y1, (ty + 1) * ts - shape.y0);
      for (let y = by; y < ey && !any; y++)
        for (let i = y * shape.w + bx; i < y * shape.w + ex && !any; i++)
          any = shape.inside[i]! > 0 || shape.outer[i]! > 0;
      if (any) out.add(ty * CELL_ROW + tx);
    }
  return out;
}

/** The bank's outer rows break up: grass hangs over some pixels of the first two rows. */
function raggedBank(x: number, y: number, depth: number): boolean {
  const h = variantHash(x, y, 0x9d12) % 12;
  return depth === 1 ? h < 3 : depth === 2 && h === 0;
}

/**
 * Lays the ponds' smoothed outlines over the ground canvas (note 119 step 12.3). Inside an
 * outline the bank, ink line, foam and shelf come from the rows of the water sheet's
 * straight bottom edge piece, one row for each pixel of depth (row 8 at the outline to row
 * 15), the column picked by a diagonal so the dither does not run in lines; deeper
 * pixels take the open water layer, and outside the outline (and over any pond tile) the
 * grass layer, both drawn as if the grass and the water ran on unbroken. Some pixels of
 * the bank's first two rows take the grass too, a ragged outer bank. The pieces' own tile
 * stepped edge is never drawn for the pond.
 *
 * `edge` holds the 16 by 16 edge piece's pixels. `isWater` asks about map cells. With a
 * `coast`, the water by the sea is open to its outline and the ground beside it is left
 * as it is painted (sand), for `paintShore`.
 */
export function* paintPondEdgesWork(
  ctx: CanvasRenderingContext2D,
  ts: number,
  shapes: readonly PondShape[],
  isWater: (x: number, y: number) => boolean,
  edge: ImageData,
  drawWater: DrawLayer,
  drawGrass: DrawLayer,
  coast?: Coast,
): Work<void> {
  const scratch = function* (
    shape: PondShape,
    part: BoxPart,
    draw: DrawLayer,
  ): Work<Uint8ClampedArray> {
    const c = document.createElement("canvas");
    c.width = part.out.width;
    c.height = part.out.height;
    const cx = c.getContext("2d", { willReadFrequently: true })!;
    cx.imageSmoothingEnabled = false;
    yield* flushed(cx, draw(cx, shape.x0 + part.x, shape.y0 + part.y));
    const { data } = cx.getImageData(0, 0, c.width, c.height);
    dropCanvas(c);
    return data;
  };
  for (const shape of shapes) {
    const { x0, y0, w } = shape;
    const part = partOn(ctx, shape, coast);
    if (!part) continue;
    const { left, top, out } = part;
    // Most of a long river's box is open ground: only the cells its outline or the water
    // touch are looked at (note 147 E4).
    yield;
    const cells = touched(shape, part, ts, isWater);
    yield;
    const seen = (tx: number, ty: number) => cells.has(ty * CELL_ROW + tx);
    const water = yield* scratch(shape, part, (c, x, y) =>
      drawWater(c, x, y, seen),
    );
    const grass = yield* scratch(shape, part, (c, x, y) =>
      drawGrass(c, x, y, seen),
    );
    const px = out.data;
    for (let y = part.y; y < part.y + out.height; y++) {
      if ((y & 15) === 0) yield;
      for (let x = part.x; x < part.x + out.width; x++) {
        const run = ts - ((((x0 + x) % ts) + ts) % ts);
        if (
          (run === ts || x === part.x) &&
          !seen(Math.floor((x0 + x) / ts), Math.floor((y0 + y) / ts))
        ) {
          x += run - 1;
          continue;
        }
        const i = y * w + x;
        const j = ((y - part.y) * out.width + x - part.x) * 4;
        let from: Uint8ClampedArray | undefined;
        let at = j;
        if (coast?.sea(Math.floor((x0 + x) / ts), Math.floor((y0 + y) / ts))) {
          if (shape.inside[i]) from = water;
        } else if (shape.inside[i]) {
          const d = shape.depth[i]!;
          if (d >= DEPTH_CAP) from = water;
          else if (raggedBank(x0 + x, y0 + y, d)) from = grass;
          else {
            from = edge.data;
            at = ((7 + d) * edge.width + ((x0 + x + y0 + y) & 15)) * 4;
          }
        } else {
          // Another pond's water in this box (a long river's box spans its neighbour) is
          // left to that pond's own pass.
          const tx = Math.floor((x0 + x) / ts);
          const ty = Math.floor((y0 + y) / ts);
          if (isWater(tx, ty) && !shape.owns(tx, ty)) continue;
          if (shape.outer[i] || isWater(tx, ty)) from = grass;
        }
        if (!from || from[at + 3] === 0) continue;
        px[j] = from[at]!;
        px[j + 1] = from[at + 1]!;
        px[j + 2] = from[at + 2]!;
        px[j + 3] = 255;
      }
    }
    ctx.putImageData(out, left, top);
    drop(water, grass, px);
  }
}
