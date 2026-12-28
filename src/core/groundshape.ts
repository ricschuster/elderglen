/**
 * The field earth's outline as pixels (note 125 step 2, K2 and S5). The dual grid draws
 * where grass meets field earth in whole tile steps, so an earth area reads as a block
 * of rectangles. This follows the ponds' outline (`pondshape.ts`): the earth tile mask
 * is blown up to pixels, blurred, pushed in and out by a smooth noise seeded per map and
 * cut at a half, so the edge wanders off the tile grid and no edge runs straight for
 * long. Only tiles where grass and earth meet (and nothing else is near: a path, water,
 * a wall) are reshaped; the outline stays within a tile of the tile mask, so what the
 * player sees and what the rules see agree. Pure: no Phaser, no DOM.
 */

import { cellsKey, copyBytes, mapMemo } from "./mapcache";
import { atOnce, drop, type Work } from "./work";
import { boxBlurWork, distanceWork } from "./pondshape";

/** What a map cell is to the outline. */
export const GRASS = 0;
export const EARTH = 1;
/** Anything else (path, water, walls, off the map): its tile edges are kept. */
export const OTHER = 2;
export type GroundKind = typeof GRASS | typeof EARTH | typeof OTHER;

/** Blur radius in pixels (a box 2 * BLUR + 1 wide), applied twice. */
export const BLUR = 8;
/** The noise lattice in pixels, and how far it pushes the blurred field. */
export const NOISE_CELL = 22;
export const NOISE_AMP = 0.3;
/** Depths inside the outline stop here (the painter's fringe and lip rows). */
export const EDGE_DEPTH = 4;

/** The field earth's outline over the whole map. */
export interface GroundShape {
  /** Map size in pixels. */
  w: number;
  h: number;
  /** Per tile: 1 where the outline is drawn (grass and earth meet, nothing else near). */
  band: Uint8Array;
  /** Per pixel: 1 inside the earth outline. Only meaningful on band tiles. */
  inside: Uint8Array;
  /** Inside pixels: 1 at the outline up to `EDGE_DEPTH`; 0 outside. */
  depth: Uint8Array;
}

/** A stable number from -1 to 1 for a lattice point. */
function lattice(x: number, y: number, seed: number): number {
  let h = (Math.imul(x, 374761393) + Math.imul(y, 668265263) + seed) >>> 0;
  h = Math.imul((h ^ (h >>> 13)) >>> 0, 1274126177) >>> 0;
  h = (h ^ (h >>> 16)) >>> 0;
  return (h / 0xffffffff) * 2 - 1;
}

/** Smooth value noise from -1 to 1 at pixel (x, y). */
export function groundNoise(x: number, y: number, seed: number): number {
  const gx = x / NOISE_CELL;
  const gy = y / NOISE_CELL;
  const x0 = Math.floor(gx);
  const y0 = Math.floor(gy);
  const s = (t: number) => t * t * (3 - 2 * t);
  const fx = s(gx - x0);
  const fy = s(gy - y0);
  const top = lattice(x0, y0, seed) * (1 - fx) + lattice(x0 + 1, y0, seed) * fx;
  const bot =
    lattice(x0, y0 + 1, seed) * (1 - fx) + lattice(x0 + 1, y0 + 1, seed) * fx;
  return top * (1 - fy) + bot * fy;
}

/**
 * The wandering earth outline of a map of `width` by `height` cells of `ts` pixels.
 * `kind` asks about map cells only; `seed` makes it stable per map.
 */
export function* groundShapeWork(
  width: number,
  height: number,
  ts: number,
  kind: (x: number, y: number) => GroundKind,
  seed: number,
): Work<GroundShape> {
  // Slow and pure: remembered under the size, seed and every cell's kind (note 128, MC3b).
  return yield* shapeMemo.work(
    `${ts}|${seed}|${cellsKey(
      width,
      height,
      (x, y) => kind(x, y) === GRASS,
      (x, y) => kind(x, y) === EARTH,
    )}`,
    () => computeGroundShape(width, height, ts, kind, seed),
  );
}

export const groundShape = atOnce(groundShapeWork);

const shapeMemo = mapMemo<GroundShape>(2, (s) => ({
  ...s,
  band: copyBytes(s.band),
  inside: copyBytes(s.inside),
  depth: copyBytes(s.depth),
}));

function* computeGroundShape(
  width: number,
  height: number,
  ts: number,
  kind: (x: number, y: number) => GroundKind,
  seed: number,
): Work<GroundShape> {
  const w = width * ts;
  const h = height * ts;
  const k = (x: number, y: number): GroundKind =>
    x < 0 || y < 0 || x >= width || y >= height ? OTHER : kind(x, y);
  const band = new Uint8Array(width * height);
  for (let y = 0; y < height; y++) {
    if ((y & 15) === 0) yield;
    for (let x = 0; x < width; x++) {
      const self = k(x, y);
      if (self === OTHER) continue;
      let grass = false;
      let earth = false;
      let other = false;
      for (let dy = -1; dy <= 1; dy++)
        for (let dx = -1; dx <= 1; dx++) {
          const n = k(x + dx, y + dy);
          if (n === GRASS) grass = true;
          else if (n === EARTH) earth = true;
          else other = true;
        }
      if (grass && earth && !other) band[y * width + x] = 1;
    }
  }
  let field: Float32Array = new Float32Array(w * h);
  for (let ty = 0; ty < height; ty++) {
    yield;
    for (let tx = 0; tx < width; tx++)
      if (k(tx, ty) === EARTH)
        for (let y = ty * ts; y < (ty + 1) * ts; y++)
          field.fill(1, y * w + tx * ts, y * w + (tx + 1) * ts);
  }
  for (let i = 0; i < 2; i++) {
    const last = field;
    field = yield* boxBlurWork(last, w, h, BLUR);
    drop(last);
  }
  const inside = new Uint8Array(w * h);
  for (let ty = 0; ty < height; ty++) {
    yield;
    for (let tx = 0; tx < width; tx++) {
      const self = k(tx, ty);
      if (!band[ty * width + tx]) {
        // Off the band the tile mask stands as it is.
        if (self === EARTH)
          for (let y = ty * ts; y < (ty + 1) * ts; y++)
            inside.fill(1, y * w + tx * ts, y * w + (tx + 1) * ts);
        continue;
      }
      for (let y = ty * ts; y < (ty + 1) * ts; y++)
        for (let x = tx * ts; x < (tx + 1) * ts; x++) {
          const i = y * w + x;
          inside[i] =
            field[i]! + NOISE_AMP * groundNoise(x, y, seed) >= 0.5 ? 1 : 0;
        }
    }
  }
  drop(field);
  const depth = yield* distanceWork(inside, w, h, 1, EDGE_DEPTH);
  return { w, h, band, inside, depth };
}
