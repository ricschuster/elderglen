/**
 * The winter track (note 127 G9): in winter the earth roads, the village square and the
 * farm's paths draw as a pale blue trodden snow track. So that it does not read as a frozen
 * stream (note 147 W3b) it is only a little bluer and darker than the snow, with no line of
 * blue at its rim: the edge is broken snow with bare earth here and there. The night
 * multiplies red and green almost away, so the track must be darker than the snow in blue
 * too, or it is lost between the lamps (note 147 R7). Pure palette and rim rules; the painter in
 * `art-terrain.ts` recolours the earth and path pieces with `trackPixel` and rims the
 * finished ground with `trackRim`. The colours are used by nothing else in the ground,
 * so the track can be found again by colour.
 */

import { atOnce, type Work } from "./work";

/** Track fill: the body, then two rare tints for a few specks. RGB. */
export const TRACK_FILL: readonly (readonly [number, number, number])[] = [
  [193, 210, 223],
  [205, 221, 232],
  [182, 201, 215],
];

/** The edge's shade against the snow, and its softer step inside. RGB. */
export const TRACK_RIM: readonly (readonly [number, number, number])[] = [
  [156, 177, 196],
  [175, 194, 210],
];

/** Snow left lying on the track and broken off its edge, and earth trodden bare. RGB. */
export const TRACK_SNOW = [225, 239, 244] as const;
export const TRACK_EARTH: readonly (readonly [number, number, number])[] = [
  [167, 148, 131],
  [186, 172, 158],
];

/** Smooth noise from 0 to 1 at a pixel, on a lattice of `cell` pixels. */
function noise(x: number, y: number, cell: number, salt: number): number {
  const at = (i: number, j: number) => {
    let n = Math.imul(i + salt * 131, 374761393) ^ Math.imul(j, 668265263);
    n = Math.imul(n ^ (n >>> 13), 1274126177);
    return ((n ^ (n >>> 16)) >>> 0) / 0x100000000;
  };
  const i = Math.floor(x / cell);
  const j = Math.floor(y / cell);
  const u = x / cell - i;
  const v = y / cell - j;
  const [tx, ty] = [u * u * (3 - 2 * u), v * v * (3 - 2 * v)];
  const top = at(i, j) * (1 - tx) + at(i + 1, j) * tx;
  return (
    top * (1 - ty) + (at(i, j + 1) * (1 - tx) + at(i + 1, j + 1) * tx) * ty
  );
}

/** The colour a track pixel takes `depth` pixels in from the snow, if not its own. */
export function trodden(
  x: number,
  y: number,
  depth: number,
): readonly [number, number, number] | undefined {
  const grain = noise(x, y, 1, 3);
  if (depth >= 3) {
    // Thin snow still lying in ragged patches.
    // Two lattices, askew, so that no patch follows the rows of the map.
    const lying =
      0.62 * noise(x * 0.8 + y * 0.6, y * 0.8 - x * 0.6, 17, 5) +
      0.38 * noise(x * 0.6 - y * 0.8, y * 0.6 + x * 0.8, 8, 6) +
      (grain - 0.5) * 0.08;
    if (lying > 0.69) return TRACK_SNOW;
    return lying > 0.64 && grain > 0.5 ? TRACK_FILL[1] : undefined;
  }
  // Now and then a stretch of the edge is worn down to the earth.
  if (noise(x, y, 26, 7) > 0.7 && noise(x, y, 4, 9) > 0.35) {
    if (depth === 1) return TRACK_EARTH[grain > 0.4 ? 0 : 1];
    return grain > 0.62 ? TRACK_EARTH[1] : undefined;
  }
  const crumbs = noise(x, y, 5, 11);
  if (depth === 1) return crumbs > 0.55 ? TRACK_SNOW : TRACK_RIM[0];
  if (crumbs > 0.72) return TRACK_SNOW;
  return grain > 0.6 ? TRACK_RIM[1] : undefined;
}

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

/**
 * Treads the track in place: its edge against the snow (2 px, 8 neighbours) is broken up and
 * snow lies on it in patches (`trodden`). The image border counts as track.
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
      const c = trodden(x, y, near);
      if (c) paint(i, c);
    }
  }
  return depth;
}

export const trackRim = atOnce(trackRimWork);

/** A boot's print, and the crumb of snow thrown up beside it. RGB. */
export const TRACK_MARK = {
  pressed: [150, 172, 192],
  crumb: [233, 244, 248],
} as const;

/** Pixels each way between two places a walker may set out from. */
const MARK_STEP = 72;
/** How far a walker looks to each side for the middle of the track, in pixels. */
const REACH = 44;
/** Pixels between two prints. */
const STRIDE = 11;
/** A boot seen from above, toe first: the sole, the gap before the heel, the heel. */
const BOOT = [[0, 1, 2], [0, 1, 2], [0, 1, 2], [], [0, 1, 2], [0, 1]] as const;

/**
 * Footprints along the track (note 147 W3), so that it reads as a way people take and not as
 * a frozen stream. (Cart ruts were tried and read as cracks in ice.) From places chosen by a
 * stable hash a walker goes the way the track runs, keeping off its rims, for 2 to 6 tiles.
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
      const length = 40 + Math.floor(rand(gx, gy, 4) * 64);
      const lean = Math.round((rand(gx, gy, 5) - 0.5) * 18);
      const mark = (along: number, side: number, c: readonly number[]) =>
        down ? put(x + side, y + along, c) : put(x + along, y + side, c);
      for (let k = 0; k < length; k++) {
        if (!free(x, y)) break;
        if (k % 3 === 0) {
          const a = down ? run(x, y, -1, 0) : run(x, y, 0, -1);
          const b = down ? run(x, y, 1, 0) : run(x, y, 0, 1);
          // In the open (the square, a crossing) it goes on aslant.
          const open = a >= REACH || b >= REACH;
          if (!open || k % (12 - Math.abs(lean)) < 3) {
            const off = Math.sign(open ? lean : Math.trunc((b - a) / 2) + lean);
            if (down) x += off;
            else y += off;
          }
        }
        if (k % STRIDE === 0) {
          const side = Math.floor(k / STRIDE) % 2 ? 2 : -4;
          const back = rand(gx, gy, 6) < 0.5;
          BOOT.forEach((row, i) => {
            for (const j of row)
              mark(back ? i : 5 - i, side + j, TRACK_MARK.pressed);
          });
          // The snow the toe pushed up.
          mark(back ? -1 : 6, side + 1, TRACK_MARK.crumb);
          mark(back ? -1 : 6, side + 2, TRACK_MARK.crumb);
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
