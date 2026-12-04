/**
 * Fall leaf litter (note 120 ruling 9, package 12): where the fallen leaf stamps lie in
 * fall. Dense under each broadleaf tree (oak and birch; never under the pine or the yew),
 * densest by the trunk and thinning out to about 1.5 tiles from it, and sparse along the
 * paths. Even on every side: the wind (`ambient.ts`) blows both ways, so there is no
 * downwind side.
 *
 * Look only. Free of Phaser and the DOM; the same inputs give the same litter every run.
 */
import type { Season } from "./calendar";
import { stringSalt, variantHash } from "./dualgrid";
import type { HasCell, PlacedDecor } from "./grasstones";
import type { TreeArt } from "./treeart";

/** Pixels to a tile edge. */
const CELL = 16;

/** The litter stamps (art-source/stamps/), in the order of the sizes `leafLitter` takes. */
export const LITTER_STAMPS: readonly string[] = [
  "litter-a",
  "litter-b",
  "litter-c",
  "litter-d",
  "litter-e",
  "litter-f",
];
/** The birch's own stamps (gold leaves): the last two. */
const GOLD = [4, 5];

/**
 * Placeholder numbers. One try per `spacing` square, kept with `tree` times the density
 * under a broadleaf crown (1 at the trunk falling to 0 at `reach` tiles, raised to
 * `falloff`), or with `path` on a path tile away from the trees. Stamps overlap by at most
 * `overlap` pixels.
 */
export const LITTER = {
  spacing: 5,
  reach: 1.5,
  falloff: 1.2,
  tree: 1,
  path: 0.025,
  overlap: 2,
} as const;

/** What the litter is seeded from. */
export interface LitterMap {
  width: number;
  height: number;
  /** Cells litter may lie on (grass, path and bare earth; not water or objects). */
  ground: HasCell;
  path: HasCell;
  /** Grown trees' trunk tiles, with the drawn tree they are. */
  trees: readonly { x: number; y: number; art: TreeArt }[];
}

const BROADLEAF: ReadonlySet<TreeArt> = new Set(["oak", "birch"]);

/** A trunk's foot in pixels: the middle of its tile, low down. */
const foot = (t: { x: number; y: number }) => ({
  x: (t.x + 0.5) * CELL,
  y: (t.y + 0.8) * CELL,
});

/**
 * The leaf litter stamps in `season` (none but in fall), top to bottom. `sizes` are the
 * stamps' of `LITTER_STAMPS`. Under a birch the gold stamps are picked, else the russet.
 */
export function leafLitter(
  map: LitterMap,
  season: Season,
  seed: string,
  sizes: readonly { width: number; height: number }[],
): PlacedDecor[] {
  if (season !== "fall" || sizes.length === 0) return [];
  const { width, height } = map;
  const feet = map.trees
    .filter((t) => BROADLEAF.has(t.art))
    .map((t) => ({ ...foot(t), birch: t.art === "birch" }));
  const reach = LITTER.reach * CELL;
  const w = width * CELL;
  const h = height * CELL;
  const salt = stringSalt(`${seed}:litter`);
  const sp = LITTER.spacing;
  const russet = [...sizes.keys()].filter((i) => !GOLD.includes(i));
  const gold = GOLD.filter((i) => i < sizes.length);
  const placed: PlacedDecor[] = [];
  const touches = (
    x: number,
    y: number,
    s: { width: number; height: number },
  ) =>
    placed.some((o) => {
      const os = sizes[o.stamp]!;
      return (
        x + LITTER.overlap < o.x + os.width &&
        o.x + LITTER.overlap < x + s.width &&
        y + LITTER.overlap < o.y + os.height &&
        o.y + LITTER.overlap < y + s.height
      );
    });
  for (let gy = 0; gy < Math.ceil(h / sp); gy++)
    for (let gx = 0; gx < Math.ceil(w / sp); gx++) {
      const hv = variantHash(gx, gy, salt);
      const cx = gx * sp + Math.floor((((hv >>> 16) & 0xff) * sp) / 256);
      const cy = gy * sp + Math.floor((((hv >>> 24) & 0x7f) * sp) / 128);
      // The nearest broadleaf trunk's pull, 0..1.
      let d = 0;
      let birch = false;
      for (const f of feet) {
        const t = Math.hypot(f.x - cx, f.y - cy) / reach;
        if (t < 1) {
          const v = Math.pow(1 - t, LITTER.falloff);
          if (v > d) [d, birch] = [v, f.birch];
        }
      }
      const tx = Math.floor(cx / CELL);
      const ty = Math.floor(cy / CELL);
      const chance = d ? LITTER.tree * d : map.path(tx, ty) ? LITTER.path : 0;
      if ((hv & 0xff) / 256 >= chance) continue;
      const pool = birch && gold.length ? gold : russet;
      const stamp = pool[((hv >>> 8) & 0xff) % pool.length]!;
      const size = sizes[stamp]!;
      const x0 = cx - Math.floor(size.width / 2);
      const y0 = cy - Math.floor(size.height / 2);
      if (x0 < 0 || y0 < 0 || x0 + size.width > w || y0 + size.height > h)
        continue;
      const corners = [
        [x0, y0],
        [x0 + size.width - 1, y0],
        [x0, y0 + size.height - 1],
        [x0 + size.width - 1, y0 + size.height - 1],
      ];
      if (
        !corners.every(([x, y]) =>
          map.ground(Math.floor(x! / CELL), Math.floor(y! / CELL)),
        )
      )
        continue;
      if (touches(x0, y0, size)) continue;
      placed.push({ stamp, x: x0, y: y0, flip: hv >>> 31 === 1 });
    }
  return placed.sort((a, b) => a.y - b.y || a.x - b.x);
}
