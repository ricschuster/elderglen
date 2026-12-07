/**
 * Grass tone zones and wildflower decor (note 116, note 119 step 10.2): which pixels of
 * a map's grass go a step darker or lighter, and where the wildflower clumps go. A port
 * of `px dualgrid`'s `zone_noise`, `zone_masks`, `mix_mask`, `_depth` and `decor_paint`
 * (`art-source/tools/px.py`), read from the rules table both sides share,
 * `art-source/terrain/dualgrid-rules.json`, so the game draws the same pixels as px for
 * the same map id. Free of Phaser and the DOM.
 *
 * All in world pixels: pixel (px, py) is at (px + 0.5) / 16 tiles. Seeded by the map id,
 * so a map paints the same on every run.
 */
import {
  decor as DECOR,
  zones as ZONES,
} from "../../art-source/terrain/dualgrid-rules.json";
import { stringSalt, variantHash } from "./dualgrid";
import { cellsKey, copyBytes, hashBytes, mapMemo } from "./mapcache";

/** Pixels to a tile edge, the dual grid cell. */
const CELL = 16;

/** Whether a map cell has the ground. Called with cells on the map only. */
export type HasCell = (x: number, y: number) => boolean;

/**
 * Smooth value noise at every pixel of a width by height cell map (px `zone_noise` at
 * res 16): per octave [size in tiles, weight] a lattice of hashed values (the variants
 * hash, salt + 977 * octave), smoothstep blended, weighted and summed. Row major.
 */
export function zoneNoise(
  width: number,
  height: number,
  mapId: string,
  octaves: readonly (readonly number[])[],
): Float64Array {
  const w = width * CELL;
  const h = height * CELL;
  const out = new Float64Array(w * h);
  const salt = stringSalt(mapId);
  octaves.forEach(([size, weight], k) => {
    const s = (salt + k * 977) >>> 0;
    const ix = new Int32Array(w);
    const tx = new Float64Array(w);
    for (let x = 0; x < w; x++) {
      const u = (x + 0.5) / CELL / size!;
      ix[x] = Math.floor(u);
      const t = u - ix[x]!;
      tx[x] = t * t * (3 - 2 * t);
    }
    // The lattice values of the two lattice rows around a pixel row (the variants hash
    // of each lattice point, made once per lattice row, not four times per pixel).
    const a0 = ix[0]!;
    const span = ix[w - 1]! + 2 - a0;
    let row0 = new Float64Array(span);
    let row1 = new Float64Array(span);
    const fill = (row: Float64Array, b: number) => {
      for (let a = 0; a < span; a++)
        row[a] = variantHash(a + a0, b, s) / 0xffffffff;
    };
    let at = NaN;
    for (let y = 0; y < h; y++) {
      const v = (y + 0.5) / CELL / size!;
      const iy = Math.floor(v);
      let ty = v - iy;
      ty = ty * ty * (3 - 2 * ty);
      if (iy !== at) {
        if (iy === at + 1) [row0, row1] = [row1, row0];
        else fill(row0, iy);
        fill(row1, iy + 1);
        at = iy;
      }
      const o = y * w;
      for (let x = 0; x < w; x++) {
        const a = ix[x]! - a0;
        const t = tx[x]!;
        const top = row0[a]! * (1 - t) + row0[a + 1]! * t;
        const bot = row1[a]! * (1 - t) + row1[a + 1]! * t;
        out[o + x]! += weight! * (top * (1 - ty) + bot * ty);
      }
    }
  });
  return out;
}

/** numpy's default (linear) quantile of values already sorted ascending. */
export function quantileSorted(sorted: ArrayLike<number>, q: number): number {
  const pos = q * (sorted.length - 1);
  const lo = Math.floor(pos);
  const hi = Math.min(sorted.length - 1, lo + 1);
  return sorted[lo]! + (sorted[hi]! - sorted[lo]!) * (pos - lo);
}

/**
 * `quantileSorted` of the values of `a` at the pixels where `on` is set, for each of
 * `qs`, without sorting them all: the two values each quantile reads are found by
 * selection (note 128, MC3), so the results are exactly those of a full sort.
 */
export function quantilesOn(
  a: Float64Array,
  on: Uint8Array,
  qs: readonly number[],
): number[] {
  let n = 0;
  for (let i = 0; i < on.length; i++) n += on[i]!;
  const vals = new Float64Array(n);
  let j = 0;
  for (let i = 0; i < on.length; i++) if (on[i]) vals[j++] = a[i]!;
  if (!n) return qs.map((q) => quantileSorted(vals, q));
  return qs.map((q) => {
    const pos = q * (n - 1);
    const lo = Math.floor(pos);
    const hi = Math.min(n - 1, lo + 1);
    selectK(vals, lo, 0, n - 1);
    const vlo = vals[lo]!;
    let vhi = vlo;
    if (hi !== lo) {
      // After the selection every value past `lo` is at least `vals[lo]`: the next in
      // order is their least.
      vhi = vals[lo + 1]!;
      for (let k = lo + 2; k < n; k++) if (vals[k]! < vhi) vhi = vals[k]!;
    }
    return vlo + (vhi - vlo) * (pos - lo);
  });
}

/**
 * Floyd and Rivest's selection: reorders `arr[left..right]` so that `arr[k]` is the value
 * a full ascending sort would put there, the values before it no greater and after it no
 * less.
 */
function selectK(
  arr: Float64Array,
  k: number,
  left: number,
  right: number,
): void {
  while (right > left) {
    if (right - left > 600) {
      const n = right - left + 1;
      const m = k - left + 1;
      const z = Math.log(n);
      const s = 0.5 * Math.exp((2 * z) / 3);
      const sd =
        0.5 * Math.sqrt((z * s * (n - s)) / n) * (m - n / 2 < 0 ? -1 : 1);
      const newLeft = Math.max(left, Math.floor(k - (m * s) / n + sd));
      const newRight = Math.min(right, Math.floor(k + ((n - m) * s) / n + sd));
      selectK(arr, k, newLeft, newRight);
    }
    const t = arr[k]!;
    let i = left;
    let j = right;
    swap(arr, left, k);
    if (arr[right]! > t) swap(arr, left, right);
    while (i < j) {
      swap(arr, i, j);
      i++;
      j--;
      while (arr[i]! < t) i++;
      while (arr[j]! > t) j--;
    }
    if (arr[left] === t) swap(arr, left, j);
    else {
      j++;
      swap(arr, j, right);
    }
    if (j <= k) left = j + 1;
    if (k <= j) right = j - 1;
  }
}

function swap(arr: Float64Array, i: number, j: number): void {
  const t = arr[i]!;
  arr[i] = arr[j]!;
  arr[j] = t;
}

/** A per pixel mask of the map's cells that have the ground (1) or not (0). */
export function cellPixels(
  width: number,
  height: number,
  has: HasCell,
): Uint8Array {
  const w = width * CELL;
  const out = new Uint8Array(w * height * CELL);
  for (let cy = 0; cy < height; cy++)
    for (let cx = 0; cx < width; cx++) {
      if (!has(cx, cy)) continue;
      for (let dy = 0; dy < CELL; dy++)
        out.fill(
          1,
          (cy * CELL + dy) * w + cx * CELL,
          (cy * CELL + dy) * w + (cx + 1) * CELL,
        );
    }
  return out;
}

const BAYER4 = [
  [0, 8, 2, 10],
  [12, 4, 14, 6],
  [3, 11, 1, 9],
  [15, 7, 13, 5],
];

/** A zone code per pixel: none, shade (a step down) or sunlit (a step up). */
export const ZONE_NONE = 0;
export const ZONE_SHADE = 1;
export const ZONE_SUNLIT = 2;

/**
 * The tone zone of every pixel (px `zone_masks`): the noise against the shade (`below`)
 * and sunlit (`above`) quantiles of the noise over the grass pixels, an ordered 4 by 4
 * dither over `dither` of the range around each cut, and the shade's `mix` share kept by
 * the clumped mix pattern. Every pixel gets a code, but a painter recolours only the
 * grass ramp, so the zones show on grass alone. All none when the map has no grass.
 */
export function grassZones(
  width: number,
  height: number,
  grass: HasCell,
  mapId: string,
): Uint8Array {
  // Slow and pure: remembered under the map id and every grass cell (note 128, MC2).
  return zonesMemo.get(`${mapId}|${cellsKey(width, height, grass)}`, () =>
    computeGrassZones(width, height, grass, mapId),
  );
}

const zonesMemo = mapMemo<Uint8Array>(4, copyBytes);

function computeGrassZones(
  width: number,
  height: number,
  grass: HasCell,
  mapId: string,
): Uint8Array {
  const w = width * CELL;
  const h = height * CELL;
  const out = new Uint8Array(w * h);
  const on = cellPixels(width, height, grass);
  const n = zoneNoise(width, height, mapId, ZONES.octaves);
  if (!on.includes(1)) return out;
  const band = ZONES.dither / 2;
  const shade = ZONES.types.shade;
  const sunlit = ZONES.types.sunlit;
  const [slo, shi, ulo, uhi] = quantilesOn(n, on, [
    Math.max(0, shade.below - band),
    Math.min(1, shade.below + band),
    Math.max(0, sunlit.above - band),
    Math.min(1, sunlit.above + band),
  ]);
  const mix = mixMask(width, height, mapId, on, shade.mix);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const i = y * w + x;
      const t = (BAYER4[y % 4]![x % 4]! + 0.5) / 16;
      if (n[i]! > ulo! + (1 - t) * (uhi! - ulo!)) out[i] = ZONE_SUNLIT;
      else if (n[i]! < slo! + t * (shi! - slo!) && mix[i]) out[i] = ZONE_SHADE;
    }
  return out;
}

/**
 * The pixels a zone's `mix` keeps (px `mix_mask` with `zones.mix_pattern`): small value
 * noise (seeded by map id + ':mix', normalised by its weights) plus a per pixel hash
 * jitter, kept under its `share` quantile over the grass pixels, so they clump.
 */
export function mixMask(
  width: number,
  height: number,
  mapId: string,
  on: Uint8Array,
  share: number,
): Uint8Array {
  const pat = ZONES.mix_pattern;
  const w = width * CELL;
  const p = zoneNoise(width, height, `${mapId}:mix`, pat.octaves);
  const total = pat.octaves.reduce((s, [, wt]) => s + wt!, 0);
  const salt = (stringSalt(`${mapId}:mix`) + 13) >>> 0;
  const h = p.length / w;
  for (let y = 0; y < h; y++)
    for (let x = 0, i = y * w; x < w; x++, i++)
      p[i] =
        p[i]! / total +
        pat.jitter * (variantHash(x, y, salt) / 0xffffffff - 0.5);
  const [q] = quantilesOn(p, on, [share]);
  const out = new Uint8Array(p.length);
  for (let i = 0; i < p.length; i++) out[i] = p[i]! < q! ? 1 : 0;
  return out;
}

/**
 * The pixels at least `min` steps inside a mask (px `_depth(m) >= min`): octagonal, the 4
 * and 8 neighbour erosions in turn, pixels off the image copying the edge pixel.
 */
export function deepPixels(
  mask: Uint8Array,
  w: number,
  h: number,
  min: number,
): Uint8Array {
  if (min <= 1) return mask;
  // Pure in the mask: remembered under its content (note 128, MC2).
  return deepMemo.get(`${w}x${h}:${min}:${hashBytes(mask)}`, () =>
    computeDeepPixels(mask, w, h, min),
  );
}

const deepMemo = mapMemo<Uint8Array>(4, copyBytes);

function computeDeepPixels(
  mask: Uint8Array,
  w: number,
  h: number,
  min: number,
): Uint8Array {
  let cur = mask;
  for (let k = 1; k < min; k++) {
    const nxt = new Uint8Array(cur.length);
    // Neighbours off the image copy the edge pixel (the rows and columns clamped).
    for (let y = 0; y < h; y++) {
      const r = y * w;
      const ru = (y > 0 ? y - 1 : 0) * w;
      const rd = (y < h - 1 ? y + 1 : h - 1) * w;
      for (let x = 0; x < w; x++) {
        if (!cur[r + x]) continue;
        const xl = x > 0 ? x - 1 : 0;
        const xr = x < w - 1 ? x + 1 : w - 1;
        let keep = cur[ru + x] && cur[rd + x] && cur[r + xl] && cur[r + xr];
        if (keep && k % 2 === 0)
          keep = cur[ru + xl] && cur[ru + xr] && cur[rd + xl] && cur[rd + xr];
        nxt[r + x] = keep ? 1 : 0;
      }
    }
    cur = nxt;
  }
  return cur;
}

/** One placed clump: the stamp's index in the rules' list, its top left, mirrored. */
export interface PlacedDecor {
  stamp: number;
  x: number;
  y: number;
  flip: boolean;
}

/** The grass decor stamps' file names, in the rules' order (their weights' order). */
export const GRASS_DECOR_STAMPS: readonly string[] = Object.keys(
  DECOR.grass.stamps,
);

/**
 * Where the wildflower clumps go (px `decor_paint` for the grass): world pixels cut into
 * `spacing` squares, each kept with `chance` by its hash (salt: map id + ':grass:decor'),
 * the stamp picked by weight, mirrored by bit 31 when `flip`, placed by the hash in the
 * square, and dropped when it runs off the map or any pixel of it lies under `min_depth`
 * inside the grass cells. `sizes` are the stamps' sizes in `GRASS_DECOR_STAMPS` order.
 */
export function grassDecor(
  width: number,
  height: number,
  grass: HasCell,
  mapId: string,
  sizes: readonly { width: number; height: number }[],
): PlacedDecor[] {
  const spec = DECOR.grass;
  const w = width * CELL;
  const h = height * CELL;
  const deep = deepPixels(
    cellPixels(width, height, grass),
    w,
    h,
    spec.min_depth,
  );
  const salt = stringSalt(`${mapId}:grass:decor`);
  const weights = Object.values(spec.stamps);
  const sum = weights.reduce((a, b) => a + b, 0);
  let acc = 0;
  const cum = weights.map((wt) => (acc += wt) / sum);
  const sp = spec.spacing;
  const out: PlacedDecor[] = [];
  for (let gy = 0; gy <= Math.floor(h / sp); gy++)
    for (let gx = 0; gx <= Math.floor(w / sp); gx++) {
      const hv = variantHash(gx, gy, salt);
      if ((hv & 0xff) / 255 > spec.chance) continue;
      const r = ((hv >>> 8) & 0xff) / 256;
      let stamp = cum.findIndex((c) => c > r);
      if (stamp < 0) stamp = cum.length - 1;
      const size = sizes[stamp]!;
      const x0 = gx * sp + Math.floor((((hv >>> 16) & 0xff) * sp) / 256);
      const y0 = gy * sp + Math.floor((((hv >>> 24) & 0x7f) * sp) / 128);
      if (x0 + size.width > w || y0 + size.height > h) continue;
      let ok = true;
      for (let y = y0; y < y0 + size.height && ok; y++)
        for (let x = x0; x < x0 + size.width && ok; x++)
          ok = deep[y * w + x] === 1;
      if (!ok) continue;
      out.push({ stamp, x: x0, y: y0, flip: spec.flip && hv >>> 31 === 1 });
    }
  return out;
}
