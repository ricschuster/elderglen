import { iceEdgeRow, iceStamps } from "../core/lakeice";
import type { PondShape } from "../core/pondshape";
import { type Work } from "../core/work";
import { shoreOfWork } from "../core/shore";

/** The ice's pictures: the repeating field, the edge strip and the marks by name. */
export interface IcePictures {
  fill: ImageData;
  edge: ImageData;
  mark: (name: string) => HTMLCanvasElement;
}

/** A frozen lake's picture and the map pixel of its top left. */
export interface LakeIce {
  canvas: HTMLCanvasElement;
  x: number;
  y: number;
}

/**
 * The ice of one lake (note 147 W1), clear outside it but for the snow rim on the land: the
 * field, the marks, then the edge strip. `holes` are cells the marks keep off.
 */
export function* paintLakeIceWork(
  shape: PondShape,
  ts: number,
  frozen: (x: number, y: number) => boolean,
  holes: (x: number, y: number) => boolean,
  pictures: IcePictures,
  seed: string,
): Work<LakeIce | undefined> {
  const shore = yield* shoreOfWork(shape, ts, {
    sea: frozen,
    river: () => false,
  });
  if (!shore) return undefined;
  const { x0, y0, w, h, dist, along } = shore;
  const { fill, edge, mark } = pictures;
  const canvas = document.createElement("canvas");
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext("2d", { willReadFrequently: true })!;
  const mod = (a: number, n: number) => ((a % n) + n) % n;
  const field = new ImageData(w, h);
  const to = new Uint32Array(field.data.buffer);
  const from = new Uint32Array(fill.data.buffer);
  for (let y = 0, i = 0; y < h; y++) {
    if ((y & 15) === 0) yield;
    for (let x = 0; x < w; x++, i++)
      if (dist[i]! > 0)
        to[i] =
          from[
            mod(y + y0, fill.height) * fill.width + mod(x + x0, fill.width)
          ]!;
  }
  ctx.putImageData(field, 0, 0);
  yield;
  for (const p of iceStamps(shore, ts, seed, mark, holes))
    ctx.drawImage(mark(p.name), p.x - x0, p.y - y0);
  yield;
  const done = ctx.getImageData(0, 0, w, h);
  const out = new Uint32Array(done.data.buffer);
  const strip = new Uint32Array(edge.data.buffer);
  for (let i = 0; i < out.length; i++) {
    const row = iceEdgeRow(dist[i]!);
    if (row === undefined) continue;
    const at = row * edge.width + (along[i]! % edge.width);
    if (edge.data[at * 4 + 3]! > 0) out[i] = strip[at]!;
  }
  ctx.putImageData(done, 0, 0);
  return { canvas, x: x0, y: y0 };
}
