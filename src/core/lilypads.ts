/**
 * Where the pond's lily pads float (note 119 step 11.5). Step 10.4 drew a lily as one
 * of the water's six open water variants, so about one tile in six had a pad and the
 * pond read as dotted. Now pads come in small clusters on open water, a few to a pond:
 * a cluster sits on a deep tile (water on all eight sides, so its pads stay clear of the
 * bank), no nearer than `SPACING` tiles to another cluster, and holds two to four pads
 * at small offsets round it, each one of the drawn pictures, bigger pads first. All by
 * the dual grid's variant hash, so the same map always gives the same pads. Pure: no
 * Phaser, no DOM.
 */
import { variantHash } from "./dualgrid";

/** Is the map cell (x, y) water. Asked about map cells only. */
export type IsWater = (x: number, y: number) => boolean;

/** One pad: its middle in map pixels and which picture (0 to `pictures` - 1). */
export interface LilyPad {
  x: number;
  y: number;
  picture: number;
}

/** Pads float in every season but winter: the pond is frozen then (note 120 package 9). */
export const padsFloat = (season: string): boolean => season !== "winter";

/** About one cluster in this many deep tiles, before the spacing thins them. */
export const CLUSTER_ODDS = 7;
/** Clusters keep at least this many tiles apart (both ways). */
export const SPACING = 4;
/** The same two on the wild maps' lakes (note 147 E1), which are many times a pond's size. */
export const LAKE_ODDS = 24;
export const LAKE_SPACING = 7;
/** Pad offsets round a cluster's tile middle, in pixels, the first ones used first. */
const OFFSETS: readonly (readonly [number, number])[] = [
  [-4, -2],
  [8, 4],
  [-1, 10],
  [10, -7],
];
/** The same offsets mirrored, tried after them when one fell off the deep water. */
const MIRRORED = OFFSETS.map(([x, y]) => [-x, -y] as const);
const SALT = 0x11a5;

/** The water's 4-connected groups (the ponds), each a list of its tiles. */
function waterGroups(
  width: number,
  height: number,
  isWater: IsWater,
): [number, number][][] {
  const seen = new Uint8Array(width * height);
  const out: [number, number][][] = [];
  for (let y = 0; y < height; y++)
    for (let x = 0; x < width; x++) {
      if (seen[y * width + x] || !isWater(x, y)) continue;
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
          if (isWater(nx, ny) && !seen[ny * width + nx]) {
            seen[ny * width + nx] = 1;
            stack.push([nx, ny]);
          }
      }
      out.push(group);
    }
  return out;
}

/** A tile with water on it and on all eight sides. */
export function deepWater(isWater: IsWater, x: number, y: number): boolean {
  for (let dy = -1; dy <= 1; dy++)
    for (let dx = -1; dx <= 1; dx++) if (!isWater(x + dx, y + dy)) return false;
  return true;
}

/**
 * The pads over a map of `width` by `height` cells of `ts` pixels, sorted top to bottom
 * (the draw order). `pictures` is how many pad pictures there are; the last two are
 * the flowering ones and come at most once per cluster. `odds` and `spacing` thin the
 * clusters on a big lake.
 */
export function lilyPads(
  width: number,
  height: number,
  ts: number,
  isWater: IsWater,
  pictures: number,
  odds = CLUSTER_ODDS,
  spacing = SPACING,
): LilyPad[] {
  if (pictures < 1) return [];
  const inMap = (x: number, y: number) =>
    x >= 0 && y >= 0 && x < width && y < height && isWater(x, y);
  const centres: [number, number][] = [];
  for (let y = 1; y < height - 1; y++)
    for (let x = 1; x < width - 1; x++) {
      if (!deepWater(inMap, x, y)) continue;
      if (variantHash(x, y, SALT) % odds !== 0) continue;
      if (
        centres.some(
          ([cx, cy]) =>
            Math.abs(cx - x) < spacing && Math.abs(cy - y) < spacing,
        )
      )
        continue;
      centres.push([x, y]);
    }
  // A pond the hash gave no cluster (a small one) gets one on its deep tile nearest its
  // middle, so a pond with open water has a few pads (a cluster that finds fewer than
  // two spots is dropped below).
  for (const pond of waterGroups(width, height, inMap)) {
    const deep = pond.filter(([x, y]) => deepWater(inMap, x, y));
    if (!deep.length) continue;
    if (deep.some(([x, y]) => centres.some(([cx, cy]) => cx === x && cy === y)))
      continue;
    const mx = pond.reduce((a, [x]) => a + x, 0) / pond.length;
    const my = pond.reduce((a, [, y]) => a + y, 0) / pond.length;
    const near = (t: readonly [number, number]) =>
      Math.hypot(t[0] - mx, t[1] - my);
    centres.push(deep.reduce((a, b) => (near(b) < near(a) ? b : a)));
  }
  const pads: LilyPad[] = [];
  const plain = Math.max(1, pictures - 2);
  for (const [x, y] of centres) {
    const h = variantHash(x, y, SALT + 1);
    const n = 2 + (h % 3);
    const flowerAt =
      pictures > plain && (h >>> 4) % 2 === 0 ? (h >>> 5) % n : -1;
    let last = -1;
    // A cluster takes the first offsets that land on deep water, mirrored ones after
    // the plain ones, up to `n`; fewer than two and the cluster is left out, so a pond
    // never shows a lone pad (step 12.3).
    const cluster: LilyPad[] = [];
    for (const [ox, oy] of [...OFFSETS, ...MIRRORED]) {
      const k = cluster.length;
      if (k >= n) break;
      // A pad off its tile must land on deep water too, so it never touches the bank.
      const tx = x + Math.floor((ts / 2 + ox) / ts);
      const ty = y + Math.floor((ts / 2 + oy) / ts);
      if (!deepWater(inMap, tx, ty)) continue;
      const hk = variantHash(x * 7 + k, y * 13 + k, SALT + 2);
      let picture =
        k === flowerAt
          ? plain + (hk % (pictures - plain))
          : // The first pad of a cluster is never the smallest, the rest any size.
            k === 0
            ? hk % Math.max(1, plain - 1)
            : hk % plain;
      // Two pads side by side never share a picture.
      if (picture === last && k !== flowerAt) picture = (picture + 1) % plain;
      last = picture;
      cluster.push({
        x: x * ts + ts / 2 + ox,
        y: y * ts + ts / 2 + oy,
        picture,
      });
    }
    if (cluster.length >= 2) pads.push(...cluster);
  }
  return pads.sort((a, b) => a.y - b.y || a.x - b.x);
}
