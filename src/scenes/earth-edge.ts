import { variantHash } from "../core/dualgrid";
import {
  groundShapeWork,
  type GroundKind,
  type GroundShape,
} from "../core/groundshape";
import { type Work } from "../core/work";

/** A box of map cells, its last ones included. */
export interface TileBox {
  x0: number;
  y0: number;
  x1: number;
  y1: number;
}

/** Draws a ground layer's pieces in map pixels; only the cells `seen` names, all in `box`, are read. */
export type DrawFull = (
  ctx: CanvasRenderingContext2D,
  seen: (x: number, y: number) => boolean,
  box: TileBox,
) => void;

/**
 * Lays the field earth's wandering outline over the ground canvas (note 125 step 2, K2
 * and S5), after the grass. On the band tiles (where grass meets earth and nothing else
 * is near) every pixel is painted again: outside the outline the grass layer, inside it
 * the earth, with note 99 rule 5's edge: grass blade tips hanging 1 to 3 pixels over the
 * earth (longer where the grass lies to the north), and under them a lip one step down,
 * from the pre-coloured `earthLip` layer (one broken row, two to three rows under grass
 * to the north). Every layer is drawn as if it ran on unbroken, so the textures stay
 * continuous; the pieces' own tile stepped edge is not
 * seen on the band. `kind` asks about map cells. `at` is the canvas pixel of map pixel (0, 0).
 * `block` paints the band in squares of so many cells and skips the empty ones: quicker on a
 * big map whose layers can find a box's pieces without looking at them all.
 */
export function* paintEarthEdgesWork(
  ctx: CanvasRenderingContext2D,
  width: number,
  height: number,
  ts: number,
  kind: (x: number, y: number) => GroundKind,
  seed: number,
  layers: { earth: DrawFull; earthLip: DrawFull; grass: DrawFull },
  tuft?: TuftOn,
  at: { ox: number; oy: number } = { ox: 0, oy: 0 },
  block = Math.max(width, height),
): Work<void> {
  const shape = yield* groundShapeWork(width, height, ts, kind, seed);
  // Only the boxes round the band are read and painted, one a block.
  const boxes = new Map<number, TileBox>();
  const across = Math.ceil(width / block);
  shape.band.forEach((b, i) => {
    if (b !== 1) return;
    const x = i % width;
    const y = (i - x) / width;
    const n = Math.floor(y / block) * across + Math.floor(x / block);
    let box = boxes.get(n);
    if (!box) boxes.set(n, (box = { x0: x, y0: y, x1: x, y1: y }));
    box.x0 = Math.min(box.x0, x);
    box.x1 = Math.max(box.x1, x);
    box.y0 = Math.min(box.y0, y);
    box.y1 = Math.max(box.y1, y);
  });
  for (const box of boxes.values()) {
    yield;
    paintBox(ctx, shape, width, ts, layers, at, box);
  }
  if (tuft && boxes.size > 0) plantTufts(shape, width, ts, tuft);
}

/** One box of the band, as far as it lies on the canvas. */
function paintBox(
  ctx: CanvasRenderingContext2D,
  shape: GroundShape,
  width: number,
  ts: number,
  layers: { earth: DrawFull; earthLip: DrawFull; grass: DrawFull },
  at: { ox: number; oy: number },
  box: TileBox,
): void {
  box.x0 = Math.max(box.x0, Math.floor(-at.ox / ts));
  box.y0 = Math.max(box.y0, Math.floor(-at.oy / ts));
  box.x1 = Math.min(box.x1, Math.ceil((ctx.canvas.width - at.ox) / ts) - 1);
  box.y1 = Math.min(box.y1, Math.ceil((ctx.canvas.height - at.oy) / ts) - 1);
  if (box.x1 < box.x0 || box.y1 < box.y0) return;
  const { w, h, inside, depth } = shape;
  const left = box.x0 * ts;
  const top = box.y0 * ts;
  const bw = (box.x1 + 1) * ts - left;
  const bh = (box.y1 + 1) * ts - top;
  const seen = (x: number, y: number) =>
    x >= box.x0 &&
    y >= box.y0 &&
    x <= box.x1 &&
    y <= box.y1 &&
    shape.band[y * width + x] === 1;
  const pixels = (draw: DrawFull) => {
    const c = document.createElement("canvas");
    c.width = bw;
    c.height = bh;
    const cx = c.getContext("2d", { willReadFrequently: true })!;
    cx.imageSmoothingEnabled = false;
    cx.translate(-left, -top);
    draw(cx, seen, box);
    return cx.getImageData(0, 0, bw, bh).data;
  };
  const earth = pixels(layers.earth);
  const lip = pixels(layers.earthLip);
  const grass = pixels(layers.grass);
  const out = ctx.getImageData(left + at.ox, top + at.oy, bw, bh);
  const px = out.data;
  const outside = (x: number, y: number) =>
    y >= 0 && x >= 0 && x < w && y < h && inside[y * w + x] === 0;
  for (let ty = box.y0; ty <= box.y1; ty++)
    for (let tx = box.x0; tx <= box.x1; tx++) {
      if (!shape.band[ty * width + tx]) continue;
      for (let y = ty * ts; y < (ty + 1) * ts; y++)
        for (let x = tx * ts; x < (tx + 1) * ts; x++) {
          const i = y * w + x;
          const j = ((y - top) * bw + x - left) * 4;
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
            else if (shaded) from = lip[j + 3] ? lip : earth;
            else from = earth;
          }
          if (from[j + 3] === 0) continue;
          px[j] = from[j]!;
          px[j + 1] = from[j + 1]!;
          px[j + 2] = from[j + 2]!;
          px[j + 3] = 255;
        }
    }
  ctx.putImageData(out, left + at.ox, top + at.oy);
}

/** Draws an edge piece's tufts with the piece's top left at a map pixel. */
export type TuftOn = (
  side: "top" | "bottom" | "left" | "right",
  x: number,
  y: number,
  tx: number,
  ty: number,
) => void;

/**
 * Dune grass on the wandering outline (note 147 E4): each band cell whose middle column or
 * row crosses it gets the edge piece of that side, moved so that the piece's own edge (its
 * middle) lies on the outline.
 */
function plantTufts(
  shape: GroundShape,
  width: number,
  ts: number,
  tuft: TuftOn,
): void {
  const { w, inside } = shape;
  const half = ts / 2;
  shape.band.forEach((b, i) => {
    if (b !== 1) return;
    const tx = i % width;
    const ty = (i - tx) / width;
    const [x0, y0] = [tx * ts, ty * ts];
    for (let k = 1; k < ts; k++) {
      const at = (y0 + k) * w + x0 + half;
      if (inside[at] === inside[at - w]) continue;
      tuft(inside[at] ? "bottom" : "top", x0, y0 + k - half, tx, ty);
      return;
    }
    for (let k = 1; k < ts; k++) {
      const at = (y0 + half) * w + x0 + k;
      if (inside[at] === inside[at - 1]) continue;
      tuft(inside[at] ? "right" : "left", x0 + k - half, y0, tx, ty);
      return;
    }
  });
}
