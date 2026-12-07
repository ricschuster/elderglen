import type { PondShape } from "../core/pondshape";
import { DEPTH_CAP } from "../core/pondshape";
import { variantHash } from "../core/dualgrid";

/** Draws a ground layer's pieces onto a scratch canvas whose top left is map pixel (x0, y0). */
export type DrawLayer = (
  ctx: CanvasRenderingContext2D,
  x0: number,
  y0: number,
) => void;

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
 * `edge` holds the 16 by 16 edge piece's pixels. `isWater` asks about map cells.
 */
export function paintPondEdges(
  ctx: CanvasRenderingContext2D,
  ts: number,
  shapes: readonly PondShape[],
  isWater: (x: number, y: number) => boolean,
  edge: ImageData,
  drawWater: DrawLayer,
  drawGrass: DrawLayer,
): void {
  const scratch = (shape: PondShape, draw: DrawLayer) => {
    const c = document.createElement("canvas");
    c.width = shape.w;
    c.height = shape.h;
    const cx = c.getContext("2d")!;
    cx.imageSmoothingEnabled = false;
    draw(cx, shape.x0, shape.y0);
    return cx.getImageData(0, 0, shape.w, shape.h).data;
  };
  for (const shape of shapes) {
    const { x0, y0, w, h } = shape;
    const water = scratch(shape, drawWater);
    const grass = scratch(shape, drawGrass);
    const out = ctx.getImageData(x0, y0, w, h);
    const px = out.data;
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        const i = y * w + x;
        let from: Uint8ClampedArray | undefined;
        let at = i * 4;
        if (shape.inside[i]) {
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
        px[i * 4] = from[at]!;
        px[i * 4 + 1] = from[at + 1]!;
        px[i * 4 + 2] = from[at + 2]!;
        px[i * 4 + 3] = 255;
      }
    ctx.putImageData(out, x0, y0);
  }
}
