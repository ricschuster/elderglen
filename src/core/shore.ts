/**
 * Where the sea's surf lies (note 147 E4): for every pixel near a smoothed shore outline how
 * far it is from it and how far along it, so a painter can lay the shore strips (64 px along
 * the shore, a row for each pixel across it) round any bend. Pure: no Phaser, no DOM.
 */
import { variantHash } from "./dualgrid";
import { atOnce, type Work } from "./work";
import type { PondShape } from "./pondshape";

/** Rows of a shore strip that lie on the land, and all of its rows. */
export const SHORE_LAND_ROWS = 8;
export const SHORE_ROWS = 40;
/** Pixels past which `dist` is not worked out. */
export const SHORE_REACH = 48;
const FAR = SHORE_REACH + 1;

/** Which map cells are sea, and which are other water that runs into it. */
export interface ShoreCells {
  sea: (tx: number, ty: number) => boolean;
  river: (tx: number, ty: number) => boolean;
}

export interface Shore {
  /** The box in map pixels. */
  x0: number;
  y0: number;
  w: number;
  h: number;
  /** Pixels to the outline: 1 is the first sea pixel, 0 the last land pixel, less inland. */
  dist: Int8Array;
  /** Whole pixels along the shore of the nearest outline pixel. */
  along: Uint16Array;
  /** How much sea it is, 0 to 255: it fades to nothing where a river runs in. */
  sea: Uint8Array;
}

/** Smooth noise from 0 to 1 on a lattice of `cell` pixels. */
export function shoreNoise(
  x: number,
  y: number,
  cell: number,
  salt: number,
): number {
  const gx = x / cell;
  const gy = y / cell;
  const ix = Math.floor(gx);
  const iy = Math.floor(gy);
  const s = (t: number) => t * t * (3 - 2 * t);
  const fx = s(gx - ix);
  const fy = s(gy - iy);
  const at = (a: number, b: number) => variantHash(a, b, salt) / 0xffffffff;
  const top = at(ix, iy) * (1 - fx) + at(ix + 1, iy) * fx;
  const bot = at(ix, iy + 1) * (1 - fx) + at(ix + 1, iy + 1) * fx;
  return top * (1 - fy) + bot * fy;
}

/** Pixels from a river's cells over which the sea and its surf come up. */
export const MOUTH_PX = 72;

/**
 * The shore of the sea cells of one outline, or undefined when it has none. `ts` is the
 * tile size; the cells are asked by map cell and may lie off the map.
 */
export function* shoreOfWork(
  shape: PondShape,
  ts: number,
  cells: ShoreCells,
): Work<Shore | undefined> {
  let [tx0, ty0, tx1, ty1] = [Infinity, Infinity, -Infinity, -Infinity];
  const cx0 = Math.floor(shape.x0 / ts);
  const cy0 = Math.floor(shape.y0 / ts);
  const cx1 = Math.ceil((shape.x0 + shape.w) / ts);
  const cy1 = Math.ceil((shape.y0 + shape.h) / ts);
  for (let ty = cy0; ty < cy1; ty++) {
    yield;
    for (let tx = cx0; tx < cx1; tx++) {
      if (!cells.sea(tx, ty) || !shape.owns(tx, ty)) continue;
      tx0 = Math.min(tx0, tx);
      ty0 = Math.min(ty0, ty);
      tx1 = Math.max(tx1, tx);
      ty1 = Math.max(ty1, ty);
    }
  }
  if (tx1 < tx0) return undefined;
  const room = SHORE_REACH;
  const x0 = Math.max(shape.x0, tx0 * ts - room);
  const y0 = Math.max(shape.y0, ty0 * ts - room);
  const w = Math.min(shape.x0 + shape.w, (tx1 + 1) * ts + room) - x0;
  const h = Math.min(shape.y0 + shape.h, (ty1 + 1) * ts + room) - y0;
  const inside = new Uint8Array(w * h);
  for (let y = 0; y < h; y++) {
    if ((y & 15) === 0) yield;
    const from = (y + y0 - shape.y0) * shape.w + x0 - shape.x0;
    inside.set(shape.inside.subarray(from, from + w), y * w);
  }
  const line = shoreLine(inside, w, h);
  const near = yield* nearestWork(line, w, h);

  // Pixels to the nearest river cell, asked of the few cells round a mouth.
  const reach = Math.ceil(MOUTH_PX / ts);
  const mouths = new Map<number, [number, number][]>();
  const riversBy = (tx: number, ty: number) => {
    const key = (ty - cy0 + 8) * 65536 + tx - cx0 + 8;
    let list = mouths.get(key);
    if (!list) {
      list = [];
      for (let y = ty - reach; y <= ty + reach; y++)
        for (let x = tx - reach; x <= tx + reach; x++)
          if (cells.river(x, y)) list.push([x * ts, y * ts]);
      mouths.set(key, list);
    }
    return list;
  };
  const toRiver = (px: number, py: number) => {
    let best = Infinity;
    for (const [rx, ry] of riversBy(Math.floor(px / ts), Math.floor(py / ts))) {
      const dx = Math.max(rx - px, 0, px - (rx + ts - 1));
      const dy = Math.max(ry - py, 0, py - (ry + ts - 1));
      best = Math.min(best, Math.hypot(dx, dy));
    }
    return best;
  };
  const isSea = (px: number, py: number) =>
    [-12, 0, 12].some((dy) =>
      [-12, 0, 12].some((dx) =>
        cells.sea(Math.floor((px + dx) / ts), Math.floor((py + dy) / ts)),
      ),
    );
  const dist = new Int8Array(w * h);
  const along = new Uint16Array(w * h);
  const sea = new Uint8Array(w * h);
  for (let y = 0; y < h; y++) {
    if ((y & 15) === 0) yield;
    for (let x = 0; x < w; x++) {
      const i = y * w + x;
      const k = near[i]!;
      let d = FAR;
      if (k >= 0) {
        const s = line[k]!;
        d = Math.min(FAR, Math.round(Math.hypot(s.x - x, s.y - y)));
        along[i] = Math.floor(s.at) & 0xffff;
      }
      dist[i] = inside[i] ? Math.min(FAR, d + 1) : Math.max(-FAR, 1 - d);
      if (!inside[i] && d > SHORE_REACH) continue;
      if (!isSea(x + x0, y + y0)) continue;
      const river = toRiver(x + x0, y + y0);
      sea[i] = Math.round(
        255 * Math.min(1, Math.max(0, (river - 2) / (MOUTH_PX - 2))),
      );
    }
  }
  return { x0, y0, w, h, dist, along, sea };
}

export const shoreOf = atOnce(shoreOfWork);

/** An outline pixel, and how far along its line it is. */
export interface LinePixel {
  x: number;
  y: number;
  at: number;
}

/**
 * The inside pixels that touch the outside, each line of them walked end to end with the
 * length so far. The box's own sides are no shore.
 */
export function shoreLine(
  inside: Uint8Array,
  w: number,
  h: number,
): LinePixel[] {
  const edge = new Uint8Array(w * h);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const i = y * w + x;
      if (!inside[i]) continue;
      if (
        (x > 0 && !inside[i - 1]) ||
        (x < w - 1 && !inside[i + 1]) ||
        (y > 0 && !inside[i - w]) ||
        (y < h - 1 && !inside[i + w])
      )
        edge[i] = 1;
    }
  // Sideways steps first: the walk keeps to the line and leaves no corner behind.
  const steps = [
    [1, 0],
    [0, 1],
    [-1, 0],
    [0, -1],
    [1, 1],
    [-1, 1],
    [-1, -1],
    [1, -1],
  ] as const;
  const next = (x: number, y: number): [number, number] | undefined => {
    for (const [dx, dy] of steps) {
      const nx = x + dx;
      const ny = y + dy;
      if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
      if (edge[ny * w + nx]) return [nx, ny];
    }
    return undefined;
  };
  const out: LinePixel[] = [];
  const walk = (sx: number, sy: number) => {
    let [x, y] = [sx, sy];
    let at = 0;
    const from = out.length;
    for (;;) {
      edge[y * w + x] = 0;
      out.push({ x, y, at });
      const to = next(x, y);
      if (!to) break;
      at += to[0] !== x && to[1] !== y ? Math.SQRT2 : 1;
      [x, y] = to;
    }
    // A stub left beside a line that was walked already says nothing of its own.
    if (from > 0 && out.length - from < 6) out.length = from;
  };
  // Lines that run off the box start at its side, closed ones anywhere.
  for (let x = 0; x < w; x++)
    for (const y of [0, h - 1]) if (edge[y * w + x]) walk(x, y);
  for (let y = 0; y < h; y++)
    for (const x of [0, w - 1]) if (edge[y * w + x]) walk(x, y);
  for (let i = 0; i < edge.length; i++)
    if (edge[i]) walk(i % w, Math.floor(i / w));
  return out;
}

/** For each pixel the index of the nearest line pixel (within a hair), or -1 for no line. */
function* nearestWork(
  line: readonly LinePixel[],
  w: number,
  h: number,
): Work<Int32Array> {
  const near = new Int32Array(w * h).fill(-1);
  line.forEach((p, k) => (near[p.y * w + p.x] = k));
  const d2 = (k: number, x: number, y: number) => {
    const p = line[k]!;
    return (p.x - x) ** 2 + (p.y - y) ** 2;
  };
  const take = (x: number, y: number, dx: number, dy: number) => {
    const nx = x + dx;
    const ny = y + dy;
    if (nx < 0 || ny < 0 || nx >= w || ny >= h) return;
    const k = near[ny * w + nx]!;
    if (k < 0) return;
    const i = y * w + x;
    const have = near[i]!;
    if (have < 0 || d2(k, x, y) < d2(have, x, y)) near[i] = k;
  };
  // The usual two sweeps, each row there and back.
  for (const s of [1, -1]) {
    for (let r = 0; r < h; r++) {
      if ((r & 15) === 0) yield;
      const y = s > 0 ? r : h - 1 - r;
      for (let x = 0; x < w; x++) {
        take(x, y, 0, -s);
        take(x, y, -1, -s);
        take(x, y, 1, -s);
        take(x, y, -1, 0);
      }
      for (let x = w - 1; x >= 0; x--) take(x, y, 1, 0);
    }
  }
  return near;
}
