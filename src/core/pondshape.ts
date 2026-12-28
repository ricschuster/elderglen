/**
 * The pond's outline as pixels (note 119 step 12.3). The dual grid draws a pond's edge in
 * whole tile steps with a few 45 degree runs, which at zoom 1 reads as a staircase. This
 * smooths the tile mask instead: each pond's tiles are blown up to pixels, blurred with a
 * wide box filter and cut at a level a little under a half, so straight edges stay on the
 * tile edge and every corner of the stair rounds into a curve. It also gives, for each
 * pixel, how deep it lies inside the outline and how far outside, so a painter can lay
 * the bank, ink line, foam and shelf by distance. Pure: no Phaser, no DOM.
 */
import { cellsKey, copyBytes, mapMemo } from "./mapcache";
import { atOnce, drop, type Work } from "./work";

/** Is the map cell (x, y) water. Asked about map cells only. */
export type IsWater = (x: number, y: number) => boolean;

/** Blur radius in pixels (a box 2 * RADIUS + 1 wide), applied `PASSES` times. */
export const BLUR_RADIUS = 14;
export const BLUR_PASSES = 2;
/** The cut level: a little under a half so the smaller lobes shrink less. */
export const LEVEL = 0.46;
/** Depths stop at this many pixels inside (the painter's bank to shelf rows). */
export const DEPTH_CAP = 9;
/** Outside distances stop at this many pixels. */
export const OUTER_CAP = 4;
/** Pixels of room kept round a pond's tiles. */
const MARGIN = 24;

/** One pond's outline over a box of map pixels. */
export interface PondShape {
  /** The box's top left in map pixels, and its size. */
  x0: number;
  y0: number;
  w: number;
  h: number;
  /** Per pixel of the box: 1 inside the outline. */
  inside: Uint8Array;
  /** Inside pixels: 1 at the outline up to `DEPTH_CAP`; 0 outside. */
  depth: Uint8Array;
  /** Outside pixels: 1 next to the outline up to `OUTER_CAP`; 0 inside or farther. */
  outer: Uint8Array;
  /** Whether a map cell is one of this pond's own water tiles (not another pond's). */
  owns: (tx: number, ty: number) => boolean;
}

/** The water's 4-connected groups, each a list of its tiles. */
function groups(
  width: number,
  height: number,
  isWater: IsWater,
): [number, number][][] {
  const seen = new Uint8Array(width * height);
  const out: [number, number][][] = [];
  const water = (x: number, y: number) =>
    x >= 0 && y >= 0 && x < width && y < height && isWater(x, y);
  for (let y = 0; y < height; y++)
    for (let x = 0; x < width; x++) {
      if (seen[y * width + x] || !water(x, y)) continue;
      const group: [number, number][] = [];
      const stack: [number, number][] = [[x, y]];
      seen[y * width + x] = 1;
      while (stack.length) {
        const [cx, cy] = stack.pop()!;
        group.push([cx, cy]);
        for (const [nx, ny] of [
          [cx + 1, cy],
          [cx - 1, cy],
          [cx, cy + 1],
          [cx, cy - 1],
        ] as const)
          if (water(nx, ny) && !seen[ny * width + nx]) {
            seen[ny * width + nx] = 1;
            stack.push([nx, ny]);
          }
      }
      out.push(group);
    }
  return out;
}

/** One separable box blur pass of radius `r` over a w by h field, edges replicated. */
export function* boxBlurWork(
  a: Float32Array,
  w: number,
  h: number,
  r: number,
): Work<Float32Array> {
  const k = 2 * r + 1;
  const tmp = new Float32Array(w * h);
  const out = new Float32Array(w * h);
  for (let y = 0; y < h; y++) {
    if ((y & 15) === 0) yield;
    let sum = 0;
    for (let i = -r; i <= r; i++)
      sum += a[y * w + Math.min(w - 1, Math.max(0, i))]!;
    for (let x = 0; x < w; x++) {
      tmp[y * w + x] = sum / k;
      sum +=
        a[y * w + Math.min(w - 1, x + r + 1)]! - a[y * w + Math.max(0, x - r)]!;
    }
  }
  // Down the columns, a whole row at a time, so the memory is read in order.
  const sums = new Float64Array(w);
  for (let i = -r; i <= r; i++) {
    const from = Math.min(h - 1, Math.max(0, i)) * w;
    for (let x = 0; x < w; x++) sums[x]! += tmp[from + x]!;
  }
  for (let y = 0; y < h; y++) {
    if ((y & 15) === 0) yield;
    const add = Math.min(h - 1, y + r + 1) * w;
    const gone = Math.max(0, y - r) * w;
    for (let x = 0; x < w; x++) {
      out[y * w + x] = sums[x]! / k;
      sums[x]! += tmp[add + x]! - tmp[gone + x]!;
    }
  }
  drop(tmp);
  return out;
}

export const boxBlur = atOnce(boxBlurWork);

/**
 * Chamfer (3, 4) distance, in pixels, of each `want` pixel to the nearest pixel that is
 * not `want`, capped at `cap` when `want` is 1 (0 past it when `want` is 0); 0 for the others. Box edges count as `want`'s far side.
 */
export function* distanceWork(
  inside: Uint8Array,
  w: number,
  h: number,
  want: 0 | 1,
  cap: number,
): Work<Uint8Array> {
  const big = 1 << 20;
  const d = new Int32Array(w * h);
  for (let i = 0; i < w * h; i++) {
    if ((i & 0x7ffff) === 0) yield;
    d[i] = inside[i] === want ? big : 0;
  }
  const at = (x: number, y: number) =>
    x < 0 || y < 0 || x >= w || y >= h ? big : d[y * w + x]!;
  for (let y = 0; y < h; y++) {
    if ((y & 15) === 0) yield;
    for (let x = 0; x < w; x++) {
      const i = y * w + x;
      if (d[i] === 0) continue;
      d[i] = Math.min(
        d[i]!,
        at(x - 1, y) + 3,
        at(x, y - 1) + 3,
        at(x - 1, y - 1) + 4,
        at(x + 1, y - 1) + 4,
      );
    }
  }
  for (let y = h - 1; y >= 0; y--) {
    if ((y & 15) === 0) yield;
    for (let x = w - 1; x >= 0; x--) {
      const i = y * w + x;
      if (d[i] === 0) continue;
      d[i] = Math.min(
        d[i]!,
        at(x + 1, y) + 3,
        at(x, y + 1) + 3,
        at(x + 1, y + 1) + 4,
        at(x - 1, y + 1) + 4,
      );
    }
  }
  yield;
  const out = new Uint8Array(w * h);
  for (let i = 0; i < w * h; i++) {
    if ((i & 0x3ffff) === 0) yield;
    if (d[i] === 0) continue;
    const px = Math.max(1, Math.round(d[i]! / 3));
    // Inside, deep pixels stay at the cap; outside, pixels farther than it are 0.
    out[i] = px <= cap ? px : want === 1 ? cap : 0;
  }
  return out;
}

export const distance = atOnce(distanceWork);

/**
 * The smoothed outline of each pond (each 4-connected group of water cells) on a map of
 * `width` by `height` cells of `ts` pixels. A pond's box takes `MARGIN` pixels of room
 * round its tiles, clipped to the map.
 */
export function* pondShapesWork(
  width: number,
  height: number,
  ts: number,
  isWater: IsWater,
): Work<PondShape[]> {
  // Slow and pure: remembered under the size and every water cell (note 128, MC3b).
  return yield* pondMemo.work(`${ts}|${cellsKey(width, height, isWater)}`, () =>
    computePondShapes(width, height, ts, isWater),
  );
}

export const pondShapes = atOnce(pondShapesWork);

const copyPonds = (shapes: PondShape[]): PondShape[] =>
  shapes.map((s) => ({
    ...s,
    inside: copyBytes(s.inside),
    depth: copyBytes(s.depth),
    outer: copyBytes(s.outer),
  }));

const pondMemo = mapMemo<PondShape[]>(2, copyPonds);

function* computePondShapes(
  width: number,
  height: number,
  ts: number,
  isWater: IsWater,
): Work<PondShape[]> {
  const out: PondShape[] = [];
  for (const tiles of groups(width, height, isWater)) {
    const own = new Set(tiles.map(([x, y]) => y * width + x));
    const xs = tiles.map(([x]) => x);
    const ys = tiles.map(([, y]) => y);
    const x0 = Math.max(0, Math.min(...xs) * ts - MARGIN);
    const y0 = Math.max(0, Math.min(...ys) * ts - MARGIN);
    const x1 = Math.min(width * ts, (Math.max(...xs) + 1) * ts + MARGIN);
    const y1 = Math.min(height * ts, (Math.max(...ys) + 1) * ts + MARGIN);
    const w = x1 - x0;
    const h = y1 - y0;
    let field: Float32Array = new Float32Array(w * h);
    for (const [tx, ty] of tiles)
      for (let y = ty * ts; y < (ty + 1) * ts; y++)
        field.fill(
          1,
          (y - y0) * w + tx * ts - x0,
          (y - y0) * w + (tx + 1) * ts - x0,
        );
    for (let i = 0; i < BLUR_PASSES; i++) {
      const last = field;
      field = yield* boxBlurWork(last, w, h, BLUR_RADIUS);
      drop(last);
    }
    const inside = new Uint8Array(w * h);
    yield;
    for (let i = 0; i < w * h; i++) inside[i] = field[i]! >= LEVEL ? 1 : 0;
    drop(field);
    yield;
    out.push({
      x0,
      y0,
      w,
      h,
      inside,
      depth: yield* distanceWork(inside, w, h, 1, DEPTH_CAP),
      outer: yield* distanceWork(inside, w, h, 0, OUTER_CAP),
      owns: (tx, ty) => own.has(ty * width + tx),
    });
  }
  return out;
}
