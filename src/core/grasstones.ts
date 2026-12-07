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
    const lat = (a: number, b: number) => variantHash(a, b, s) / 0xffffffff;
    const ix = new Int32Array(w);
    const tx = new Float64Array(w);
    for (let x = 0; x < w; x++) {
      const u = (x + 0.5) / CELL / size!;
      ix[x] = Math.floor(u);
      const t = u - ix[x]!;
      tx[x] = t * t * (3 - 2 * t);
    }
    for (let y = 0; y < h; y++) {
      const v = (y + 0.5) / CELL / size!;
      const iy = Math.floor(v);
      let ty = v - iy;
      ty = ty * ty * (3 - 2 * ty);
      for (let x = 0; x < w; x++) {
        const a = ix[x]!;
        const t = tx[x]!;
        const top = lat(a, iy) * (1 - t) + lat(a + 1, iy) * t;
        const bot = lat(a, iy + 1) * (1 - t) + lat(a + 1, iy + 1) * t;
        out[y * w + x]! += weight! * (top * (1 - ty) + bot * ty);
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

/** The values of `a` at the pixels where `on` is set, sorted ascending. */
function sortedOn(a: Float64Array, on: Uint8Array): Float64Array {
  let n = 0;
  for (let i = 0; i < on.length; i++) n += on[i]!;
  const out = new Float64Array(n);
  let j = 0;
  for (let i = 0; i < on.length; i++) if (on[i]) out[j++] = a[i]!;
  return out.sort();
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
  const vals = sortedOn(n, on);
  if (!vals.length) return out;
  const band = ZONES.dither / 2;
  const cut = (q: number) => [
    quantileSorted(vals, Math.max(0, q - band)),
    quantileSorted(vals, Math.min(1, q + band)),
  ];
  const shade = ZONES.types.shade;
  const sunlit = ZONES.types.sunlit;
  const [slo, shi] = cut(shade.below);
  const [ulo, uhi] = cut(sunlit.above);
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
  for (let i = 0; i < p.length; i++) {
    const x = i % w;
    const y = (i - x) / w;
    p[i] =
      p[i]! / total + pat.jitter * (variantHash(x, y, salt) / 0xffffffff - 0.5);
  }
  const q = quantileSorted(sortedOn(p, on), share);
  const out = new Uint8Array(p.length);
  for (let i = 0; i < p.length; i++) out[i] = p[i]! < q ? 1 : 0;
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
    const at = (x: number, y: number) =>
      cur[
        Math.min(h - 1, Math.max(0, y)) * w + Math.min(w - 1, Math.max(0, x))
      ]!;
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        if (!cur[y * w + x]) continue;
        let keep = at(x, y - 1) && at(x, y + 1) && at(x - 1, y) && at(x + 1, y);
        if (keep && k % 2 === 0)
          keep =
            at(x - 1, y - 1) &&
            at(x + 1, y - 1) &&
            at(x - 1, y + 1) &&
            at(x + 1, y + 1);
        nxt[y * w + x] = keep ? 1 : 0;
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
