/**
 * The roads of the farms and the wild maps (note 147 E4 and W3): a map's `path` cells there are
 * the same field earth as Hearthwell's cart road, and in winter its packed snow track
 * (`wintertrack.ts`). This says where a road ends and other bare ground begins; `art-terrain.ts`
 * paints by it. No cell changes what it is to the rules.
 */
import { variantHash } from "./dualgrid";
import { shoreNoise } from "./shore";

/** What a map cell is to the road painter. */
export const NO_ROAD = 0;
export const ROAD = 1;
/** Bare ground that is no road: a side trail, sand, a stone floor. */
export const BARE = 2;
export type RoadCell = typeof NO_ROAD | typeof ROAD | typeof BARE;

/** Pixels over which a road and a trail lean into each other. */
const SEAM = 14;

/**
 * Whether the bare pixel (x, y) shows the road and not the other ground: by which of the two
 * lies nearer, with a wandering, broken seam. Beside a lawn the road runs on under the grass.
 */
export function onRoad(
  x: number,
  y: number,
  ts: number,
  cell: (tx: number, ty: number) => RoadCell,
  salt: number,
): boolean {
  const cx = Math.floor(x / ts);
  const cy = Math.floor(y / ts);
  let road = 0;
  let bare = 0;
  for (let ty = cy - 1; ty <= cy + 1; ty++)
    for (let tx = cx - 1; tx <= cx + 1; tx++) {
      const kind = cell(tx, ty);
      if (kind === NO_ROAD) continue;
      const dx = Math.max(tx * ts - x, 0, x - (tx * ts + ts - 1));
      const dy = Math.max(ty * ts - y, 0, y - (ty * ts + ts - 1));
      const near = 1 - Math.hypot(dx, dy) / SEAM;
      if (kind === ROAD) road = Math.max(road, near);
      else bare = Math.max(bare, near);
    }
  if (road <= 0 || bare <= 0) return road > 0;
  const lean = road / (road + bare) + 0.5 * (shoreNoise(x, y, 8, salt) - 0.5);
  if (Math.abs(lean - 0.5) > 0.06) return lean > 0.5;
  return variantHash(x, y, salt + 1) % 100 < (lean - 0.44) * 833;
}
