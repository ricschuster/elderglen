/**
 * The loose stamps on bare ground (note 147 E4): ripples, pebbles and shells on sand, slabs
 * and rubble on a stone floor. Sparse, by a stable hash, so a map looks the same on every
 * visit. Pure: no Phaser, no DOM.
 */
import { stringSalt, variantHash } from "./dualgrid";

/** A stamp's name after its sheet's prefix, and how often it is picked. */
export type StampWeights = readonly (readonly [string, number])[];

export const SAND_STAMPS: StampWeights = [
  ["ripple-a", 5],
  ["ripple-b", 6],
  ["ripple-c", 4],
  ["pebbles-a", 2],
  ["pebbles-b", 3],
  ["pebbles-c", 2],
  ["crumbs-a", 4],
  ["crumbs-b", 4],
];
/** Shells lie only on a sea beach. */
export const BEACH_STAMPS: StampWeights = [
  ...SAND_STAMPS,
  ["shell-a", 2],
  ["shell-b", 2],
];
/** Tufts of dune grass, near the lawn. */
export const DUNE_STAMPS: StampWeights = [
  ["dune-a", 2],
  ["dune-b", 3],
  ["dune-c", 3],
];
export const WEED_STAMPS: StampWeights = [
  ["weed-a", 2],
  ["weed-b", 3],
  ["weed-c", 3],
];
export const STONE_STAMPS: StampWeights = [
  ["slab-a", 6],
  ["slab-b", 7],
  ["slab-c", 5],
  ["rubble-a", 3],
  ["rubble-b", 4],
  ["picks-a", 1],
  ["picks-b", 1],
];
export const SNOW_STAMPS: StampWeights = [
  ["a", 2],
  ["b", 3],
  ["c", 3],
];
export const SWELL_STAMPS: StampWeights = [
  ["swell-a", 2],
  ["swell-b", 3],
  ["swell-c", 3],
];

export interface PlacedStamp {
  name: string;
  x: number;
  y: number;
}

/** The stamp a hash picks by weight. */
export function pickStamp(stamps: StampWeights, hash: number): string {
  const sum = stamps.reduce((n, [, w]) => n + w, 0);
  let r = ((hash >>> 8) & 0xffff) % sum;
  for (const [name, w] of stamps) {
    if (r < w) return name;
    r -= w;
  }
  return stamps[0]![0];
}

/**
 * At most one stamp a square of `spacing` pixels over a box, kept with `chance` and only
 * where `fits` says the whole of it may lie. `size` gives a stamp's size in pixels.
 */
export function scatter(
  box: { x0: number; y0: number; w: number; h: number },
  spacing: readonly [number, number],
  chance: number,
  seed: string,
  stamps: StampWeights,
  size: (name: string) => { width: number; height: number },
  fits: (x: number, y: number, w: number, h: number) => boolean,
): PlacedStamp[] {
  const salt = stringSalt(seed);
  const [sx, sy] = spacing;
  const out: PlacedStamp[] = [];
  const x1 = box.x0 + box.w;
  const y1 = box.y0 + box.h;
  for (let gy = Math.floor(box.y0 / sy); gy * sy < y1; gy++)
    for (let gx = Math.floor(box.x0 / sx); gx * sx < x1; gx++) {
      if (variantHash(gx, gy, salt) / 0xffffffff >= chance) continue;
      const name = pickStamp(stamps, variantHash(gx, gy, salt + 1));
      const { width, height } = size(name);
      const at = variantHash(gx, gy, salt + 2);
      const x = gx * sx + ((at & 0xffff) % sx);
      const y = gy * sy + ((at >>> 16) % sy);
      if (x < box.x0 || y < box.y0 || x + width > x1 || y + height > y1)
        continue;
      if (fits(x, y, width, height)) out.push({ name, x, y });
    }
  return out;
}

/** The fewest path cells together that count as trodden sand. */
const MIN_TRODDEN = 4;

/**
 * The path cells of a sandy map that are only trodden sand (note 147 E4): more open sand
 * than grass lies within two cells. They get a soft worn track, not the path's own pieces.
 */
export function troddenCells(
  width: number,
  height: number,
  isPath: (x: number, y: number) => boolean,
  isSand: (x: number, y: number) => boolean,
  isGrass: (x: number, y: number) => boolean,
): Uint8Array {
  const out = new Uint8Array(width * height);
  for (let y = 0; y < height; y++)
    for (let x = 0; x < width; x++) {
      if (!isPath(x, y)) continue;
      let sand = 0;
      let grass = 0;
      for (let dy = -2; dy <= 2; dy++)
        for (let dx = -2; dx <= 2; dx++) {
          if (isSand(x + dx, y + dy)) sand++;
          else if (isGrass(x + dx, y + dy)) grass++;
        }
      if (sand > grass) out[y * width + x] = 1;
    }
  // A cell or two at the end of a path that lies on grass stays part of that path.
  const seen = new Uint8Array(out.length);
  for (let i = 0; i < out.length; i++) {
    if (!out[i] || seen[i]) continue;
    seen[i] = 1;
    const group = [i];
    for (const j of group) {
      const x = j % width;
      for (const [k, ok] of [
        [j - 1, x > 0],
        [j + 1, x < width - 1],
        [j - width, j >= width],
        [j + width, j + width < out.length],
      ] as const)
        if (ok && out[k] && !seen[k]) {
          seen[k] = 1;
          group.push(k);
        }
    }
    if (group.length < MIN_TRODDEN) for (const j of group) out[j] = 0;
  }
  return out;
}

/**
 * Whether a path cell is a deck over the sea, a pier with water on two sides across it:
 * no beach lies along it.
 */
export function isDeck(
  x: number,
  y: number,
  isPath: (x: number, y: number) => boolean,
  isSea: (x: number, y: number) => boolean,
): boolean {
  if (!isPath(x, y)) return false;
  const meets = (dx: number, dy: number) => {
    for (let k = 1; k <= 4; k++) {
      if (isSea(x + dx * k, y + dy * k)) return true;
      if (!isPath(x + dx * k, y + dy * k)) return false;
    }
    return false;
  };
  return (meets(-1, 0) && meets(1, 0)) || (meets(0, -1) && meets(0, 1));
}
