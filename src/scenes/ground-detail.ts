import { variantHash } from "../core/dualgrid";
import {
  BEACH_STAMPS,
  DUNE_STAMPS,
  pickStamp,
  SAND_STAMPS,
  scatter,
  SNOW_STAMPS,
  STONE_STAMPS,
  WEED_STAMPS,
  type StampWeights,
} from "../core/grounddetail";
import { type Work } from "../core/work";
import { boxBlurWork } from "../core/pondshape";
import { type Shore, shoreNoise } from "../core/shore";

/** Asks about a map cell. */
type Cell = (x: number, y: number) => boolean;

/** A map's bare ground, for the loose things that lie on it (note 147 E4). */
export interface BareGround {
  width: number;
  height: number;
  ts: number;
  mapId: string;
  winter: boolean;
  /** The bare cells with nothing on them, and the lawn's. */
  open: Cell;
  grass: Cell;
  shores: readonly Shore[];
}

/** A stamp's picture by its name after the sheet's prefix, or undefined when it is missing. */
export type StampPicture = (name: string) => HTMLCanvasElement | undefined;

/** Stamps lie this far in from the sea, past the reach of the surf and its wet sand. */
const DRY = 16;

function stampAll(
  ctx: CanvasRenderingContext2D,
  g: BareGround,
  what: string,
  spacing: readonly [number, number],
  chance: number,
  stamps: StampWeights,
  picture: StampPicture,
  also: (x: number, y: number, w: number, h: number) => boolean = () => true,
): void {
  const have = stamps.filter(([n]) => picture(n));
  if (have.length === 0) return;
  const box = { x0: 0, y0: 0, w: g.width * g.ts, h: g.height * g.ts };
  const open = (x: number, y: number) =>
    g.open(Math.floor(x / g.ts), Math.floor(y / g.ts));
  const placed = scatter(
    box,
    spacing,
    chance,
    `${g.mapId}:${what}`,
    have,
    (n) => picture(n)!,
    (x, y, w, h) => {
      for (let py = y; ; py = Math.min(py + g.ts, y + h - 1)) {
        for (let px = x; ; px = Math.min(px + g.ts, x + w - 1)) {
          if (!open(px, py) || shoreDist(g, px, py) > -DRY) return false;
          if (px === x + w - 1) break;
        }
        if (py === y + h - 1) break;
      }
      return also(x, y, w, h);
    },
  );
  for (const p of placed) ctx.drawImage(picture(p.name)!, p.x, p.y);
}

/** Pixels from a map pixel to the sea's outline, below zero on land. */
function shoreDist(g: BareGround, x: number, y: number): number {
  let best = -127;
  for (const s of g.shores) {
    const [bx, by] = [x - s.x0, y - s.y0];
    if (bx < 0 || by < 0 || bx >= s.w || by >= s.h) continue;
    best = Math.max(best, s.dist[by * s.w + bx]!);
  }
  return best;
}

/** Ripples, pebbles, crumbs and shells on open sand, tufts by the lawn, weed on the tide line. */
export function paintSandDetail(
  ctx: CanvasRenderingContext2D,
  g: BareGround,
  picture: StampPicture,
): void {
  const { ts } = g;
  const beach = g.shores.length > 0;
  stampAll(
    ctx,
    g,
    "sand",
    [44, 40],
    0.42,
    beach ? BEACH_STAMPS : SAND_STAMPS,
    picture,
  );
  stampAll(
    ctx,
    g,
    "dune",
    [36, 30],
    0.4,
    DUNE_STAMPS,
    picture,
    (x, y, w, h) => {
      const cx = Math.floor((x + w / 2) / ts);
      const cy = Math.floor((y + h - 1) / ts);
      for (let dy = -2; dy <= 2; dy++)
        for (let dx = -2; dx <= 2; dx++)
          if (g.grass(cx + dx, cy + dy)) return true;
      return false;
    },
  );
  // One length of shore in three has weed, a little up from the highest wave.
  const LENGTH = 72;
  for (const [n, s] of g.shores.entries()) {
    const seen = new Set<number>();
    for (let i = 0; i < s.dist.length; i++) {
      if (s.dist[i] !== -11 || s.sea[i] !== 255) continue;
      const part = Math.floor(s.along[i]! / LENGTH);
      if (s.along[i]! % LENGTH !== 36 || seen.has(part)) continue;
      seen.add(part);
      const hash = variantHash(part, n, 0x3eed);
      if (hash % 3 !== 0) continue;
      const pic = picture(pickStamp(WEED_STAMPS, hash));
      if (!pic) continue;
      const x = s.x0 + (i % s.w) - (pic.width >> 1);
      const y = s.y0 + Math.floor(i / s.w) - (pic.height >> 1);
      const dry = [x, x + (pic.width >> 1), x + pic.width].every(
        (px) =>
          g.open(Math.floor(px / ts), Math.floor(y / ts)) &&
          shoreDist(g, px, y) < -7 &&
          shoreDist(g, px, y + pic.height) < -5,
      );
      if (dry) ctx.drawImage(pic, x, y);
    }
  }
}

/** Slabs, a little rubble and a few pick marks on a stone floor, and in winter its snow. */
export function paintStoneDetail(
  ctx: CanvasRenderingContext2D,
  g: BareGround,
  picture: StampPicture,
  snow: StampPicture,
): void {
  stampAll(ctx, g, "stone", [58, 44], 0.62, STONE_STAMPS, picture);
  if (g.winter) stampAll(ctx, g, "snow", [54, 34], 0.55, SNOW_STAMPS, snow);
}

/**
 * Trodden sand (note 147 E4): a path over a beach is the same sand a tone down, with a
 * ragged edge that wanders off the tiles and thins into the sand. `tones` are the sand's
 * own colours, light to dark.
 */
export function* paintTroddenWork(
  ctx: CanvasRenderingContext2D,
  width: number,
  height: number,
  ts: number,
  trodden: Uint8Array,
  sand: Cell,
  tones: readonly (readonly [number, number, number])[],
  salt: number,
): Work<void> {
  let [x0, y0, x1, y1] = [width, height, -1, -1];
  trodden.forEach((t, i) => {
    if (!t) return;
    const x = i % width;
    const y = Math.floor(i / width);
    x0 = Math.min(x0, x);
    x1 = Math.max(x1, x);
    y0 = Math.min(y0, y);
    y1 = Math.max(y1, y);
  });
  if (x1 < 0 || tones.length < 2) return;
  x0 = Math.max(0, x0 - 1);
  y0 = Math.max(0, y0 - 1);
  x1 = Math.min(width - 1, x1 + 1);
  y1 = Math.min(height - 1, y1 + 1);
  const w = (x1 - x0 + 1) * ts;
  const h = (y1 - y0 + 1) * ts;
  let field: Float32Array = new Float32Array(w * h);
  for (let y = 0; y < h; y++) {
    if ((y & 15) === 0) yield;
    for (let x = 0; x < w; x++)
      field[y * w + x] =
        trodden[(y0 + Math.floor(y / ts)) * width + x0 + Math.floor(x / ts)]!;
  }
  field = yield* boxBlurWork(yield* boxBlurWork(field, w, h, 7), w, h, 7);
  const img = ctx.getImageData(x0 * ts, y0 * ts, w, h);
  const [light, mid, dark] = [tones[0]!, tones[1]!, tones[2] ?? tones[1]!];
  for (let y = 0; y < h; y++) {
    if ((y & 15) === 0) yield;
    for (let x = 0; x < w; x++) {
      const f = field[y * w + x]!;
      if (f < 0.2) continue;
      const cx = x0 + Math.floor(x / ts);
      const cy = y0 + Math.floor(y / ts);
      if (!trodden[cy * width + cx] && !sand(cx, cy)) continue;
      const mx = x0 * ts + x;
      const my = y0 * ts + y;
      const worn = f + 0.34 * (shoreNoise(mx, my * 1.6, 9, salt) - 0.5);
      const grain = variantHash(mx >> 1, my, salt + 1) % 100;
      // Solid in the middle, broken over the last few pixels.
      if (worn < 0.36 || (worn < 0.5 && grain > (worn - 0.36) * 700)) continue;
      const scuff =
        worn > 0.62 && variantHash(mx >> 2, my >> 1, salt + 2) % 23 === 0;
      const lit = !scuff && variantHash(mx >> 2, my >> 1, salt + 3) % 13 === 0;
      const rgb = scuff ? dark : lit ? light : mid;
      const i = (y * w + x) * 4;
      if (img.data[i + 3] !== 255) continue;
      for (let n = 0; n < 3; n++) img.data[i + n] = rgb[n]!;
    }
  }
  ctx.putImageData(img, x0 * ts, y0 * ts);
}
