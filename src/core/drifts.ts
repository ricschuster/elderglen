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
  /** Bay and lobe wobble on the rim: the small octave's spacing and weight. */
  small: 18,
  smallWeight: 0.22,
} as const;

/** What a drift pixel is (0 none). */
export const DRIFT_FIELD = 1;
export const DRIFT_INNER = 2;
export const DRIFT_RIM = 3;
/** The rim's second pixel, on the up and left sides of a field. */
export const DRIFT_RIM2 = 4;

/**
 * The `home-winter` lawn ramp's steps as HSV (art-source/palette/make_palette.py): the
 * field is lawn 6, the inner band lawn 7, the rim water 6 (a darker blue step) and its second pixel lawn 1.
 */
export const DRIFT_HSV: Record<number, readonly [number, number, number]> = {
  [DRIFT_FIELD]: [182, 2, 99],
  [DRIFT_INNER]: [180, 1, 100],
  [DRIFT_RIM]: [200, 14, 74],
  [DRIFT_RIM2]: [200, 16, 90],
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
 * per pixel (`DRIFT_*`), none but in winter. Drift is only drawn on `ground` cells (the
 * snow covered grass, path and earth, off buildings, soil and water); the field itself
 * runs on under them, so a rim is cut off where the ground ends rather than outlining it.
 */
export function snowDrifts(
  map: { width: number; height: number; ground: HasCell },
  season: Season,
  seed: string,
): Uint8Array {
  const w = map.width * CELL;
  const h = map.height * CELL;
  const out = new Uint8Array(w * h);
  if (!snowCoversGround(season)) return out;
  const salt = stringSalt(`${seed}:drifts`);
  const salt2 = stringSalt(`${seed}:drifts2`);
  const norm = 1 + DRIFTS.smallWeight;
  const value = new Float32Array(w * h);
  const bins = new Uint32Array(1024);
  let open = 0;
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const v =
        (valueNoise(x, y, DRIFTS.big, salt) +
          DRIFTS.smallWeight * valueNoise(x, y, DRIFTS.small, salt2)) /
        norm;
      value[y * w + x] = v;
      if (map.ground(Math.floor(x / CELL), Math.floor(y / CELL))) {
        bins[Math.min(1023, Math.floor(v * 1024))]!++;
        open++;
      }
    }
  if (open === 0) return out;
  // The threshold below which the noise leaves `1 - cover` of the open ground.
  let acc = 0;
  let cut = 0;
  const want = open * (1 - DRIFTS.cover);
  while (cut < 1023 && acc + bins[cut]! < want) acc += bins[cut++]!;
  const thr = (cut + 1) / 1024;
  const inF = (x: number, y: number) =>
    x >= 0 && y >= 0 && x < w && y < h && value[y * w + x]! >= thr;
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      if (!map.ground(Math.floor(x / CELL), Math.floor(y / CELL))) continue;
      const i = y * w + x;
      if (inF(x, y)) {
        const edge =
          !inF(x - 1, y) || !inF(x + 1, y) || !inF(x, y - 1) || !inF(x, y + 1);
        out[i] = edge ? DRIFT_INNER : DRIFT_FIELD;
      } else if (
        inF(x - 1, y) ||
        inF(x + 1, y) ||
        inF(x, y - 1) ||
        inF(x, y + 1)
      ) {
        out[i] = DRIFT_RIM;
      } else if (inF(x + 2, y) || inF(x, y + 2)) {
        out[i] = DRIFT_RIM2;
      }
    }
  return out;
}
