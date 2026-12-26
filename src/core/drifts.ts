/**
 * Winter snow drifts (note 120 ruling 2, package 32): raised fields of clean white snow
 * lying on the flat pale cyan base, with a wavy blue rim and a lighter inner band, like a
 * coastline of lobes and bays. Which pixels are drift comes from a seeded smooth noise
 * field (two octaves of value noise) thresholded at the level that covers `DRIFTS.cover`
 * of the open ground, so the shapes are big and organic and the share is steady.
 *
 * Look only. Free of Phaser and the DOM; the same inputs give the same drifts every run.
 */
import type { Season } from "./calendar";
import { atOnce, type Work } from "./work";
import { stringSalt, variantHash } from "./dualgrid";
import type { HasCell } from "./grasstones";
import { snowCoversGround } from "./artseason";

/** Pixels to a tile edge. */
const CELL = 16;

/** Placeholder numbers: the share of open snow under drift, and the noise scales in px. */
export const DRIFTS = {
  cover: 0.38,
  /** Lobe size: the big octave's lattice spacing. */
  big: 64,
  /** Bay wobble on the rim: the fine octave's spacing and weight. */
  small: 10,
  smallWeight: 0.16,
  /** Pixels a field keeps from water and other non snow tiles, so it closes with a rim. */
  shrink: 2,
  /** Soft pull of the noise down near them: radius px and weight, so the edge is wavy. */
  pullRadius: 16,
  pull: 0.5,
} as const;

/** What a drift pixel is (0 none). */
export const DRIFT_FIELD = 1;
export const DRIFT_INNER = 2;
export const DRIFT_RIM = 3;
/** The rim's lighter second pixel: the field's own edge pixel. */
export const DRIFT_RIM2 = 4;

/**
 * The `home-winter` lawn ramp's steps as HSV (art-source/palette/make_palette.py): the
 * field is lawn 6, the inner band lawn 7, the rim a mid blue line outside the field and a lighter blue step just inside it.
 */
export const DRIFT_HSV: Record<number, readonly [number, number, number]> = {
  [DRIFT_FIELD]: [182, 2, 99],
  [DRIFT_INNER]: [180, 1, 100],
  [DRIFT_RIM]: [198, 35, 82],
  [DRIFT_RIM2]: [200, 18, 90],
};

export function hsvToRgb(
  h: number,
  s: number,
  v: number,
): [number, number, number] {
  const sat = s / 100;
  const val = v / 100;
  const f = (n: number) => {
    const k = (n + h / 60) % 6;
    return val - val * sat * Math.max(0, Math.min(k, 4 - k, 1));
  };
  return [f(5), f(3), f(1)].map((c) => Math.round(c * 255)) as [
    number,
    number,
    number,
  ];
}

const smooth = (t: number) => t * t * (3 - 2 * t);

/** Value noise 0..1 at pixel (x, y), lattice spacing `step`. */
function valueNoise(x: number, y: number, step: number, salt: number): number {
  const fx = x / step;
  const fy = y / step;
  const ix = Math.floor(fx);
  const iy = Math.floor(fy);
  const tx = smooth(fx - ix);
  const ty = smooth(fy - iy);
  const at = (i: number, j: number) =>
    (variantHash(i + 1000, j + 1000, salt) & 0xffff) / 65535;
  const top = at(ix, iy) * (1 - tx) + at(ix + 1, iy) * tx;
  const bot = at(ix, iy + 1) * (1 - tx) + at(ix + 1, iy + 1) * tx;
  return top * (1 - ty) + bot * ty;
}

/**
 * The drift pixels of a `width` by `height` tile map in `season`, row by row, one code
 * per pixel (`DRIFT_*`), none but in winter. Drift is only drawn on `ground` cells (snow
 * covered grass, path and earth, off buildings and objects). A field may run up to an
 * object without a rim, but is kept `DRIFTS.shrink` px from any tile that is not `snow`
 * (water and the like), so it closes with its wavy rim on open ground.
 */
export function* snowDriftsWork(
  map: {
    width: number;
    height: number;
    ground: HasCell;
    snow: HasCell;
  },
  season: Season,
  seed: string,
): Work<Uint8Array> {
  const w = map.width * CELL;
  const h = map.height * CELL;
  const out = new Uint8Array(w * h);
  if (!snowCoversGround(season)) return out;
  const salt = stringSalt(`${seed}:drifts`);
  const salt2 = stringSalt(`${seed}:drifts2`);
  const norm = 1 + DRIFTS.smallWeight;
  const value = new Float32Array(w * h);
  const bins = new Uint32Array(1024);
  const cellAt = (x: number, y: number) =>
    [Math.floor(x / CELL), Math.floor(y / CELL)] as const;
  let open = 0;
  for (let y = 0; y < h; y++) {
    if ((y & 15) === 0) yield;
    for (let x = 0; x < w; x++) {
      const v =
        (valueNoise(x, y, DRIFTS.big, salt) +
          DRIFTS.smallWeight * valueNoise(x, y, DRIFTS.small, salt2)) /
        norm;
      value[y * w + x] = v;
      if (map.ground(...cellAt(x, y))) {
        bins[Math.min(1023, Math.floor(v * 1024))]!++;
        open++;
      }
    }
  }
  if (open === 0) return out;
  // The threshold below which the noise leaves `1 - cover` of the open ground.
  let acc = 0;
  let cut = 0;
  const want = open * (1 - DRIFTS.cover);
  while (cut < 1023 && acc + bins[cut]! < want) acc += bins[cut++]!;
  const thr = (cut + 1) / 1024;
  // Pixels within `shrink` of a non snow tile, found by a separable box dilation.
  const near = new Uint8Array(w * h);
  const bad = new Uint8Array(w * h);
  for (let y = 0; y < h; y++) {
    if ((y & 15) === 0) yield;
    for (let x = 0; x < w; x++)
      if (!map.snow(...cellAt(x, y)) || !map.ground(...cellAt(x, y)))
        bad[y * w + x] = 1;
  }
  const k = DRIFTS.shrink;
  const tmp = new Uint8Array(w * h);
  for (let y = 0; y < h; y++) {
    if ((y & 15) === 0) yield;
    for (let x = 0; x < w; x++)
      for (let d = -k; d <= k; d++)
        if (x + d >= 0 && x + d < w && bad[y * w + x + d]) {
          tmp[y * w + x] = 1;
          break;
        }
  }
  for (let y = 0; y < h; y++) {
    if ((y & 15) === 0) yield;
    for (let x = 0; x < w; x++)
      for (let d = -k; d <= k; d++)
        if (y + d >= 0 && y + d < h && tmp[(y + d) * w + x]) {
          near[y * w + x] = 1;
          break;
        }
  }
  // A box blurred share of non snow pixels, pulling the noise down so the field's edge
  // near them is a noise contour, not the straight edge of the tiles.
  const R = DRIFTS.pullRadius;
  const rowSum = new Float32Array(w * h);
  const frac = new Float32Array(w * h);
  for (let y = 0; y < h; y++) {
    if ((y & 15) === 0) yield;
    // A sliding sum, the window held at the map's sides.
    let n = 0;
    for (let d = -R; d <= R; d++)
      n += bad[y * w + Math.min(w - 1, Math.max(0, d))]!;
    for (let x = 0; x < w; x++) {
      rowSum[y * w + x] = n / (2 * R + 1);
      n +=
        bad[y * w + Math.min(w - 1, x + R + 1)]! -
        bad[y * w + Math.max(0, x - R)]!;
    }
  }
  // Down the columns, a row at a time; the sums of these values are exact.
  const sums = new Float64Array(w);
  for (let d = -R; d <= R; d++) {
    const from = Math.min(h - 1, Math.max(0, d)) * w;
    for (let x = 0; x < w; x++) sums[x]! += rowSum[from + x]!;
  }
  for (let y = 0; y < h; y++) {
    if ((y & 15) === 0) yield;
    const add = Math.min(h - 1, y + R + 1) * w;
    const drop = Math.max(0, y - R) * w;
    for (let x = 0; x < w; x++) {
      frac[y * w + x] = sums[x]! / (2 * R + 1);
      sums[x]! += rowSum[add + x]! - rowSum[drop + x]!;
    }
  }
  let f = new Uint8Array(w * h);
  for (let i = 0; i < w * h; i++)
    f[i] = value[i]! - DRIFTS.pull * frac[i]! >= thr && !near[i] ? 1 : 0;
  // 3x3 majority passes: no single pixel stair steps or spurs. Off the map counts as snow
  // of the same state as the edge pixel.
  for (let pass = 0; pass < 2; pass++) {
    const g = new Uint8Array(w * h);
    for (let y = 0; y < h; y++) {
      if ((y & 15) === 0) yield;
      for (let x = 0; x < w; x++) {
        let n = 0;
        for (let dy = -1; dy <= 1; dy++)
          for (let dx = -1; dx <= 1; dx++) {
            const xx = Math.min(w - 1, Math.max(0, x + dx));
            const yy = Math.min(h - 1, Math.max(0, y + dy));
            n += f[yy * w + xx]!;
          }
        g[y * w + x] = n >= 5 ? 1 : 0;
      }
    }
    f = g;
  }
  const inF = (x: number, y: number) =>
    x >= 0 && y >= 0 && x < w && y < h && f[y * w + x] === 1;
  const edge = (x: number, y: number) =>
    !inF(x - 1, y) || !inF(x + 1, y) || !inF(x, y - 1) || !inF(x, y + 1);
  for (let y = 0; y < h; y++) {
    if ((y & 15) === 0) yield;
    for (let x = 0; x < w; x++) {
      if (!map.ground(...cellAt(x, y))) continue;
      const i = y * w + x;
      if (inF(x, y)) {
        if (edge(x, y)) out[i] = DRIFT_RIM2;
        else if (
          !inF(x - 1, y - 1) ||
          !inF(x + 1, y - 1) ||
          !inF(x - 1, y + 1) ||
          !inF(x + 1, y + 1) ||
          edge(x - 1, y) ||
          edge(x + 1, y) ||
          edge(x, y - 1) ||
          edge(x, y + 1)
        )
          out[i] = DRIFT_INNER;
        else out[i] = DRIFT_FIELD;
      } else if (
        inF(x - 1, y) ||
        inF(x + 1, y) ||
        inF(x, y - 1) ||
        inF(x, y + 1)
      ) {
        out[i] = DRIFT_RIM;
      }
    }
  }
  return out;
}

export const snowDrifts = atOnce(snowDriftsWork);
