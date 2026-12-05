import { variantHash } from "../core/dualgrid";
import { groundShape, type GroundKind } from "../core/groundshape";

/** Draws a ground layer's pieces onto a map sized scratch canvas. */
export type DrawFull = (ctx: CanvasRenderingContext2D) => void;

/**
 * Lays the field earth's wandering outline over the ground canvas (note 125 step 2, K2
 * and S5), after the grass. On the band tiles (where grass meets earth and nothing else
 * is near) every pixel is painted again: outside the outline the grass layer, inside it
 * the earth, with note 99 rule 5's edge: grass blade tips hanging 1 to 3 pixels over the
 * earth (longer where the grass lies to the north), and under them a lip one step down,
 * from the pre-coloured `earthLip` layer (one broken row, two to three rows under grass
 * to the north). Every layer is drawn as if it ran on unbroken, so the textures stay
 * continuous; the pieces' own tile stepped edge is not
 * seen on the band. `kind` asks about map cells.
 */
export function paintEarthEdges(
  ctx: CanvasRenderingContext2D,
  width: number,
  height: number,
  ts: number,
  kind: (x: number, y: number) => GroundKind,
  seed: number,
  layers: { earth: DrawFull; earthLip: DrawFull; grass: DrawFull },
): void {
  const shape = groundShape(width, height, ts, kind, seed);
  if (!shape.band.some((b) => b === 1)) return;
  const { w, h, inside, depth } = shape;
  const pixels = (draw: DrawFull) => {
    const c = document.createElement("canvas");
    c.width = w;
    c.height = h;
    const cx = c.getContext("2d")!;
    cx.imageSmoothingEnabled = false;
    draw(cx);
    return cx.getImageData(0, 0, w, h).data;
  };
  const earth = pixels(layers.earth);
  const lip = pixels(layers.earthLip);
  const grass = pixels(layers.grass);
  const out = ctx.getImageData(0, 0, w, h);
  const px = out.data;
  const outside = (x: number, y: number) =>
    y >= 0 && x >= 0 && x < w && y < h && inside[y * w + x] === 0;
  for (let ty = 0; ty < height; ty++)
    for (let tx = 0; tx < width; tx++) {
      if (!shape.band[ty * width + tx]) continue;
      for (let y = ty * ts; y < (ty + 1) * ts; y++)
        for (let x = tx * ts; x < (tx + 1) * ts; x++) {
          const i = y * w + x;
          let from = grass;
          if (inside[i]) {
            const d = depth[i]!;
            // Grass just to the north: its tips hang a little longer over the earth.
            const north = outside(x, y - 2) || outside(x, y - 3);
            const hash = variantHash(x, y, 0x5e11) % 12;
            const tip =
              (d === 1 && hash < 5) ||
              (d === 2 && (hash < 1 || (north && hash < 4))) ||
              (d === 3 && north && hash < 1);
            // The lip: one row, broken in places, where the earth lies north of the grass
            // (in the sun); two to three rows under grass to the north (in its shade).
            const shaded = north ? d <= 3 : d === 1 && hash < 9;
            if (tip) from = grass;
            else if (shaded) from = lip[i * 4 + 3] ? lip : earth;
            else from = earth;
          }
          if (from[i * 4 + 3] === 0) continue;
          px[i * 4] = from[i * 4]!;
          px[i * 4 + 1] = from[i * 4 + 1]!;
          px[i * 4 + 2] = from[i * 4 + 2]!;
          px[i * 4 + 3] = 255;
        }
    }
  ctx.putImageData(out, 0, 0);
}
