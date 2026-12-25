/**
 * The roads of the wild maps (note 147 E4): a map's `path` cells there are the same field
 * earth as Hearthwell's cart road, a little paler and more worn than the `earth` side trails
 * they meet, and in winter trodden snow. Pure colour and shape rules; `art-terrain.ts` paints
 * by them. No cell changes what it is to the rules.
 */
import { variantHash } from "./dualgrid";
import { shoreNoise } from "./shore";

type Rgb = readonly [number, number, number];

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

/** The pale dust a road's earth leans to, and how far. */
const DUST: Rgb = [236, 200, 150];
const WORN = 0.38;

/** A field earth colour as it is on a road. */
export function roadTone(r: number, g: number, b: number): Rgb {
  const to = (v: number, d: number) => Math.round(v + (d - v) * WORN);
  return [to(r, DUST[0]), to(g, DUST[1]), to(b, DUST[2])];
}

/** Trodden snow: the body, a lighter and a darker fleck. Neutral beside the blue snow. */
const SNOW_ROAD: readonly Rgb[] = [
  [207, 208, 208],
  [217, 219, 219],
  [195, 195, 197],
];
/** A side trail under snow: the same, fainter. */
const SNOW_TRAIL: readonly Rgb[] = [
  [219, 224, 227],
  [229, 235, 237],
  [211, 215, 219],
];
/** The shaded rim under the snow at the side of a road. */
export const SNOW_RIM: Rgb = [178, 178, 190];

/** The winter colour of a road's or a trail's pixel: long flat flecks, as feet leave. */
export function snowRoad(x: number, y: number, road: boolean): Rgb {
  const tones = road ? SNOW_ROAD : SNOW_TRAIL;
  const fleck = variantHash((x + ((y >> 1) % 2) * 2) >> 2, y >> 1, 0x51d) % 11;
  return fleck === 0 ? tones[2]! : fleck < 3 ? tones[1]! : tones[0]!;
}
