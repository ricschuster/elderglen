/**
 * The winter track (note 127 G9): in winter the earth roads, the village square and the
 * farm's paths draw as a smooth pale blue trodden snow track with a soft darker rim, as
 * Stardew's dirt paths in winter. Pure palette and rim rules; the painter in
 * `art-terrain.ts` recolours the earth and path pieces with `trackPixel` and rims the
 * finished ground with `trackRim`. The colours are used by nothing else in the ground,
 * so the track can be found again by colour.
 */

import { atOnce, type Work } from "./work";

/** Track fill: the body, then two rare tints for a few specks. RGB. */
export const TRACK_FILL: readonly (readonly [number, number, number])[] = [
  [176, 218, 244],
  [192, 230, 248],
  [164, 208, 240],
];

/** Rim tones: the ring against the snow (1 px), then the softer ring inside it. RGB. */
export const TRACK_RIM: readonly (readonly [number, number, number])[] = [
  [112, 172, 224],
  [142, 192, 232],
];

/** The pale blue a track piece pixel becomes: mostly the body, about 1 in 24 a speck. */
export function trackPixel(
  x: number,
  y: number,
): readonly [number, number, number] {
  const h = Math.imul((x * 73856093) ^ (y * 19349663), 0x9e3779b1) >>> 0;
  const v = (h >>> 8) % 24;
  if (v === 0) return TRACK_FILL[1]!;
  if (v === 1) return TRACK_FILL[2]!;
  return TRACK_FILL[0]!;
}

const KEYS = new Set<number>();
for (const c of [...TRACK_FILL, ...TRACK_RIM])
  KEYS.add((c[0] << 16) | (c[1] << 8) | c[2]);

/** Whether an opaque RGBA pixel is one of the track's colours. */
export function isTrackColour(r: number, g: number, b: number): boolean {
  return KEYS.has((r << 16) | (g << 8) | b);
}

/**
 * The track mask of an RGBA image: 1 where an opaque pixel has a track colour.
 */
export function* trackMaskWork(
  data: Uint8ClampedArray,
  w: number,
  h: number,
): Work<Uint8Array> {
  const m = new Uint8Array(w * h);
  for (let i = 0; i < m.length; i++) {
    if ((i & 0x7ffff) === 0) yield;
    if (
      data[i * 4 + 3] === 255 &&
      isTrackColour(data[i * 4]!, data[i * 4 + 1]!, data[i * 4 + 2]!)
    )
      m[i] = 1;
  }
  return m;
}

export const trackMask = atOnce(trackMaskWork);

/**
 * Rims the track in place: a track pixel next to the snow (within 1 px, 8 neighbours)
 * takes the rim tone, and one 2 px in takes the softer tone on a checker of every other
 * pixel, so the edge is soft rather than a hard line. The image border counts as track.
 * Returns the depth of every track pixel: 0 off the track, 1 and 2 at its rim, 3 inside.
 */
export function* trackRimWork(
  data: Uint8ClampedArray,
  w: number,
  h: number,
): Work<Uint8Array> {
  const mask = yield* trackMaskWork(data, w, h);
  const depth = new Uint8Array(w * h);
  // The nearest snow within 2 px across, then down.
  const across = new Uint8Array(w * h).fill(3);
  for (let y = 0; y < h; y++) {
    if ((y & 15) === 0) yield;
    for (let x = 0, i = y * w; x < w; x++, i++) {
      if (mask[i]) continue;
      across[i] = 0;
      for (let d = 1; d <= 2; d++) {
        if (x >= d && across[i - d]! > d) across[i - d] = d;
        if (x + d < w && across[i + d]! > d && mask[i + d]) across[i + d] = d;
      }
    }
  }
  const paint = (i: number, c: readonly number[]) => {
    data[i * 4] = c[0]!;
    data[i * 4 + 1] = c[1]!;
    data[i * 4 + 2] = c[2]!;
  };
  for (let y = 0; y < h; y++) {
    if ((y & 15) === 0) yield;
    for (let x = 0, i = y * w; x < w; x++, i++) {
      if (!mask[i]) continue;
      let near = across[i]!;
      for (let d = 1; d <= 2; d++) {
        if (y >= d) near = Math.min(near, Math.max(d, across[i - d * w]!));
        if (y + d < h) near = Math.min(near, Math.max(d, across[i + d * w]!));
      }
      depth[i] = near;
      if (near === 1) paint(i, TRACK_RIM[0]!);
      else if (near === 2 && (x + y) % 2 === 0) paint(i, TRACK_RIM[1]!);
    }
  }
  return depth;
}

export const trackRim = atOnce(trackRimWork);

/** A boot's print, and the crumb of snow thrown up beside it. RGB. */
export const TRACK_MARK = {
  pressed: [128, 178, 218],
  crumb: [226, 244, 252],
} as const;

/** Pixels each way between two places a walker may set out from. */
const MARK_STEP = 64;
/** How far a walker looks to each side for the middle of the track, in pixels. */
const REACH = 44;
/** Pixels between two prints. */
const STRIDE = 8;

/**
 * Footprints along the track (note 147 W3), so that it reads as a way people take and not as
 * a frozen stream. (Cart ruts were tried and read as cracks in ice.) From places chosen by a
 * stable hash a walker goes the way the track runs, keeping off its rims, for 4 to 11 tiles.
 * Marks lie only well inside the rim (`depth` from `trackRim`).
 */
export function trackMarks(
  data: Uint8ClampedArray,
  depth: Uint8Array,
  w: number,
  h: number,
  seed: number,
): void {
  const free = (x: number, y: number) =>
    x >= 0 && y >= 0 && x < w && y < h && depth[y * w + x] === 3;
  const put = (x: number, y: number, c: readonly number[]) => {
    if (!free(x, y)) return;
    data.set(c, (y * w + x) * 4);
  };
  const rand = (x: number, y: number, salt: number) => {
    let n =
      Math.imul(x + salt * 131, 374761393) ^ Math.imul(y + seed, 668265263);
    n = Math.imul(n ^ (n >>> 13), 1274126177);
    return ((n ^ (n >>> 16)) >>> 0) / 0x100000000;
  };
  /** Free pixels from (x, y) one way, up to `REACH`. */
  const run = (x: number, y: number, dx: number, dy: number) => {
    let n = 0;
    while (n < REACH && free(x + dx * (n + 1), y + dy * (n + 1))) n++;
    return n;
  };
  for (let gy = 0; gy * MARK_STEP < h; gy++)
    for (let gx = 0; gx * MARK_STEP < w; gx++) {
      let x = Math.floor((gx + rand(gx, gy, 1)) * MARK_STEP);
      let y = Math.floor((gy + rand(gx, gy, 2)) * MARK_STEP);
      // The first track pixel to the right of the place, or below it.
      for (let k = 0; k < MARK_STEP && !free(x, y); k++)
        if (free(x + k, y)) x += k;
        else if (free(x, y + k)) y += k;
      if (!free(x, y)) continue;
      const wide = run(x, y, 1, 0) + run(x, y, -1, 0);
      const tall = run(x, y, 0, 1) + run(x, y, 0, -1);
      const down = tall >= wide;
      const length = 64 + Math.floor(rand(gx, gy, 4) * 112);
      const lean = Math.round((rand(gx, gy, 5) - 0.5) * 18);
      const mark = (along: number, side: number, c: readonly number[]) =>
        down ? put(x + side, y + along, c) : put(x + along, y + side, c);
      for (let k = 0; k < length; k++) {
        if (!free(x, y)) break;
        if (k % 3 === 0) {
          const a = down ? run(x, y, -1, 0) : run(x, y, 0, -1);
          const b = down ? run(x, y, 1, 0) : run(x, y, 0, 1);
          // In the open (the square, a crossing) it goes straight on.
          if (a < REACH && b < REACH) {
            const off = Math.sign(Math.trunc((b - a) / 2) + lean);
            if (down) x += off;
            else y += off;
          }
        }
        if (k % STRIDE === 0) {
          const side = Math.floor(k / STRIDE) % 2 ? 1 : -3;
          for (let i = 0; i < 3; i++)
            for (let j = 0; j < 2; j++) mark(i, side + j, TRACK_MARK.pressed);
          mark(3, side, TRACK_MARK.crumb);
          mark(3, side + 1, TRACK_MARK.crumb);
        }
        if (down) y++;
        else x++;
      }
    }
}

/**
 * The road cells of a farm (note 147 W3): every `path` cell, and the `earth` cells that lead
 * on from one, side by side.
 */
export function roadCells(
  width: number,
  height: number,
  path: (x: number, y: number) => boolean,
  earth: (x: number, y: number) => boolean,
): Uint8Array {
  const out = new Uint8Array(width * height);
  const open: number[] = [];
  const add = (x: number, y: number) => {
    if (x < 0 || y < 0 || x >= width || y >= height) return;
    const i = y * width + x;
    if (out[i] || !(path(x, y) || earth(x, y))) return;
    out[i] = 1;
    open.push(i);
  };
  for (let y = 0; y < height; y++)
    for (let x = 0; x < width; x++) if (path(x, y)) add(x, y);
  // The list grows while it is walked: a flood fill.
  for (const i of open) {
    const x = i % width;
    const y = (i - x) / width;
    add(x - 1, y);
    add(x + 1, y);
    add(x, y - 1);
    add(x, y + 1);
  }
  return out;
}
