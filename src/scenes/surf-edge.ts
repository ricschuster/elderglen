import { variantHash } from "../core/dualgrid";
import type { PondShape } from "../core/pondshape";
import { type Coast, partOn } from "./pond-edge";

/** The edge piece's foam row, which the stand-in surf line takes its colours from. */
const FOAM_ROW = 12;

/**
 * The sea's edge (note 147 E1): the one place where the surf is drawn, over open water that
 * runs to its outline with no bank. For now a thin broken foam line in the pond's foam
 * colours; the `surf-<season>-*` sheets go here. `shape.depth` counts pixels in from the
 * outline and `coast.sea` says which cells are the sea's.
 */
export function paintSurfEdge(
  ctx: CanvasRenderingContext2D,
  ts: number,
  shapes: readonly PondShape[],
  edge: ImageData,
  coast: Coast,
): void {
  for (const shape of shapes) {
    const part = partOn(ctx, shape, coast);
    if (!part) continue;
    const { left, top, out } = part;
    for (let k = 0; k < out.width * out.height; k++) {
      const bx = (k % out.width) + part.x;
      const by = Math.floor(k / out.width) + part.y;
      const i = by * shape.w + bx;
      if (!shape.inside[i] || shape.depth[i]! > 2) continue;
      const x = shape.x0 + bx;
      const y = shape.y0 + by;
      if (!coast.sea(Math.floor(x / ts), Math.floor(y / ts))) continue;
      const broken = variantHash(x >> 1, y >> 1, 0x5ea) % 4;
      if (shape.depth[i] === 1 ? broken === 0 : broken !== 1) continue;
      const at = (FOAM_ROW * edge.width + ((x + y) & 15)) * 4;
      for (let n = 0; n < 3; n++) out.data[k * 4 + n] = edge.data[at + n]!;
      out.data[k * 4 + 3] = 255;
    }
    ctx.putImageData(out, left, top);
  }
}
