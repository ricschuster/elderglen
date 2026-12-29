/**
 * The woods floor at the map edge (note 125 K6, step 4), look only: how deep the shade lies
 * on each pixel of the ground under and beside the edge woods. Grass shades into a pool
 * under each tree (centred on its trunk base, about the crown wide, joining where trees
 * stand close), lighter between them, with a dappled fringe 1 to 3 tiles wide into the
 * field whose outer edge wanders (no straight boundary, no flat dark fill). Stable per seed.
 * Pure, no Phaser; `src/scenes/art-terrain.ts` lays the tint (`SHADOW_TINTS`) by it.
 */

import { atOnce, drop, type Work } from "./work";

export const WOODS_FLOOR = {
  /** The fringe's reach into the field, in pixels, before the dapple: 1 to 3 tiles. */
  fringeMin: 28,
  fringeMax: 48,
  /** Lattice of the noise that sets the fringe's reach along the boundary, in pixels. */
  reachCell: 40,
  /** Lattice of the dapple and of the lighter gaps between the pools, in pixels. */
  dappleCell: 7,
  lightCell: 14,
  /** Darkness of the woods ground, of a pool on top of it, and of a light gap taken off. */
  base: 0.62,
  pool: 0.3,
  lift: 0.3,
  /** The darkest the floor goes; the strength is darkness over this. */
  max: 0.8,
  /** Steps of the strength, as a hand ramp; between two steps a seeded blotchy edge. */
  steps: 6,
  /** A pool's half width as a share of the crown, its height as a share of that. */
  poolShare: 0.5,
  poolFlat: 0.45,
  /** A field clump's pool (step 6 T3): darkness at its deepest, and a lone tree's share. */
  clumpDark: 0.66,
  loneShare: 0.7,
} as const;

/** The tint's strength at full floor strength, by the ground it falls on (K8 tints). */
export const FLOOR_ALPHA = { grass: 0.85, dirt: 0.45, snow: 0.45 } as const;

/** A tree over the floor: its trunk base in pixels and its crown width. */
export interface FloorTree {
  x: number;
  y: number;
  crown: number;
}

/** A stable number from 0 to 1 for a lattice point. */
function lattice(x: number, y: number, seed: number): number {
  let h = (Math.imul(x, 374761393) + Math.imul(y, 668265263) + seed) >>> 0;
  h = Math.imul((h ^ (h >>> 13)) >>> 0, 1274126177) >>> 0;
  h = (h ^ (h >>> 16)) >>> 0;
  return h / 0xffffffff;
}

/** Smooth value noise from 0 to 1 at pixel (x, y) on a `cell` pixel lattice. */
export function floorNoise(
  x: number,
  y: number,
  cell: number,
  seed: number,
): number {
  const gx = x / cell;
  const gy = y / cell;
  const x0 = Math.floor(gx);
  const y0 = Math.floor(gy);
  const s = (t: number) => t * t * (3 - 2 * t);
  const fx = s(gx - x0);
  const fy = s(gy - y0);
  const top = lattice(x0, y0, seed) * (1 - fx) + lattice(x0 + 1, y0, seed) * fx;
  const bot =
    lattice(x0, y0 + 1, seed) * (1 - fx) + lattice(x0 + 1, y0 + 1, seed) * fx;
  return top * (1 - fy) + bot * fy;
}

/**
 * `floorNoise` a pixel row at a time, `w` wide, for a whole field: `row(y)` readies `top`,
 * `bot` and `fy`, and the noise at x is `top[x] * (1 - fy) + bot[x] * fy`, the very same
 * number. The hashes are made once for each lattice row, not four times a pixel.
 */
class NoiseRows {
  top: Float64Array;
  bot: Float64Array;
  fy = 0;
  private at = NaN;
  private readonly fx: Float64Array;
  private readonly ix: Int32Array;

  constructor(
    w: number,
    private readonly cell: number,
    private readonly seed: number,
  ) {
    this.top = new Float64Array(w);
    this.bot = new Float64Array(w);
    this.fx = new Float64Array(w);
    this.ix = new Int32Array(w);
    for (let x = 0; x < w; x++) {
      const gx = x / cell;
      const t = gx - Math.floor(gx);
      this.ix[x] = Math.floor(gx);
      this.fx[x] = t * t * (3 - 2 * t);
    }
  }

  row(y: number): void {
    const gy = y / this.cell;
    const y0 = Math.floor(gy);
    const t = gy - y0;
    this.fy = t * t * (3 - 2 * t);
    if (y0 === this.at) return;
    if (y0 === this.at + 1) [this.top, this.bot] = [this.bot, this.top];
    else this.fill(this.top, y0);
    this.fill(this.bot, y0 + 1);
    this.at = y0;
  }

  private fill(to: Float64Array, b: number): void {
    const { fx, ix, seed } = this;
    const span = ix[ix.length - 1]! + 2;
    const line = new Float64Array(span);
    for (let a = 0; a < span; a++) line[a] = lattice(a, b, seed);
    for (let x = 0; x < to.length; x++)
      to[x] = line[ix[x]!]! * (1 - fx[x]!) + line[ix[x]! + 1]! * fx[x]!;
  }
}

/** The wood tile mask blown up to `ts` pixels a cell: 1 on wood pixels. */
export function woodPixels(
  width: number,
  height: number,
  ts: number,
  isWood: (x: number, y: number) => boolean,
): Uint8Array {
  const w = width * ts;
  const out = new Uint8Array(w * height * ts);
  for (let y = 0; y < height; y++)
    for (let x = 0; x < width; x++) {
      if (!isWood(x, y)) continue;
      for (let py = 0; py < ts; py++)
        out.fill(
          1,
          (y * ts + py) * w + x * ts,
          (y * ts + py) * w + x * ts + ts,
        );
    }
  return out;
}

/** Distance in pixels (chamfer 1 and 1.4) of each pixel to the nearest wood pixel, capped. */
function* woodDistanceWork(
  wood: Uint8Array,
  w: number,
  h: number,
  cap: number,
): Work<Float32Array> {
  const d = new Float32Array(w * h);
  for (let i = 0; i < w * h; i++) {
    if ((i & 0xfffff) === 0) yield;
    d[i] = wood[i] ? 0 : cap;
  }
  // Down and right, then up and left: `s` is the step back to the pixels already done.
  for (const s of [1, -1]) {
    const x0 = s > 0 ? 0 : w - 1;
    const x1 = w - 1 - x0;
    for (let k = 0; k < h; k++) {
      if ((k & 15) === 0) yield;
      const y = s > 0 ? k : h - 1 - k;
      const back = k > 0;
      for (let x = x0, i = y * w + x0; ; x += s, i += s) {
        let v = d[i]!;
        if (v !== 0) {
          let n: number;
          if (x !== x0 && (n = d[i - s]! + 1) < v) v = n;
          if (back) {
            const r = i - s * w;
            if ((n = d[r]! + 1) < v) v = n;
            if (x !== x0 && (n = d[r - s]! + 1.4) < v) v = n;
            if (x !== x1 && (n = d[r + s]! + 1.4) < v) v = n;
          }
          d[i] = v;
        }
        if (x === x1) break;
      }
    }
  }
  return d;
}

/** The pools under the trees: 1 at a trunk base, falling to 0 at the oval's rim. */
function* poolFieldWork(
  w: number,
  h: number,
  trees: readonly FloorTree[],
): Work<Float32Array> {
  const pools = new Float32Array(w * h);
  let n = 0;
  for (const t of trees) {
    if ((++n & 15) === 0) yield;
    const rx = Math.max(t.crown * WOODS_FLOOR.poolShare, 6);
    const ry = rx * WOODS_FLOOR.poolFlat;
    const cy = t.y + 1;
    for (
      let y = Math.max(0, Math.floor(cy - ry));
      y <= Math.min(h - 1, Math.ceil(cy + ry));
      y++
    )
      for (
        let x = Math.max(0, Math.floor(t.x - rx));
        x <= Math.min(w - 1, Math.ceil(t.x + rx));
        x++
      ) {
        const dx = (x + 0.5 - t.x) / rx;
        const dy = (y + 0.5 - cy) / ry;
        const p = 1 - dx * dx - dy * dy;
        const i = y * w + x;
        if (p > pools[i]!) pools[i] = p;
      }
  }
  return pools;
}

/**
 * The pool under one field clump (note 125 step 6 T3): the union of its trees' ovals, joined
 * along a spanning tree of the trunks so the clump stands on one patch, not separate ovals.
 * 1 at a trunk base (or along a joining line), falling to 0 at the rim; 0 outside. A lone
 * tree gets a smaller oval.
 */
export function clumpPool(
  w: number,
  h: number,
  members: readonly FloorTree[],
  into: Float32Array = new Float32Array(w * h),
): Float32Array {
  const share = members.length === 1 ? WOODS_FLOOR.loneShare : 1;
  const ov = members.map((t) => {
    const rx = Math.max(t.crown * WOODS_FLOOR.poolShare * share, 6);
    return { x: t.x, y: t.y + 1, rx, ry: rx * WOODS_FLOOR.poolFlat };
  });
  // Prim's spanning tree over the trunks: every member is joined to the clump.
  const links: [number, number][] = [];
  const inTree = new Set([0]);
  while (inTree.size < ov.length) {
    let best: [number, number] | undefined;
    let bd = Infinity;
    for (const a of inTree)
      for (let b = 0; b < ov.length; b++) {
        if (inTree.has(b)) continue;
        const d = Math.hypot(ov[a]!.x - ov[b]!.x, ov[a]!.y - ov[b]!.y);
        if (d < bd) {
          bd = d;
          best = [a, b];
        }
      }
    links.push(best!);
    inTree.add(best![1]);
  }
  const rim = (o: { x: number; y: number; rx: number; ry: number }, a = 0) =>
    [o.x - o.rx - a, o.y - o.ry - a, o.x + o.rx + a, o.y + o.ry + a] as const;
  const stamp = (
    x0: number,
    y0: number,
    x1: number,
    y1: number,
    at: (x: number, y: number) => number,
  ) => {
    for (
      let y = Math.max(0, Math.floor(y0));
      y <= Math.min(h - 1, Math.ceil(y1));
      y++
    )
      for (
        let x = Math.max(0, Math.floor(x0));
        x <= Math.min(w - 1, Math.ceil(x1));
        x++
      ) {
        const p = at(x + 0.5, y + 0.5);
        if (p > into[y * w + x]!) into[y * w + x] = p;
      }
  };
  for (const o of ov) {
    const [x0, y0, x1, y1] = rim(o);
    stamp(x0, y0, x1, y1, (x, y) => {
      const dx = (x - o.x) / o.rx;
      const dy = (y - o.y) / o.ry;
      return 1 - dx * dx - dy * dy;
    });
  }
  for (const [a, b] of links) {
    const A = ov[a]!;
    const B = ov[b]!;
    const [ax0, ay0, ax1, ay1] = rim(A);
    const [bx0, by0, bx1, by1] = rim(B);
    const sx = B.x - A.x;
    const sy = B.y - A.y;
    const len2 = sx * sx + sy * sy || 1;
    stamp(
      Math.min(ax0, bx0),
      Math.min(ay0, by0),
      Math.max(ax1, bx1),
      Math.max(ay1, by1),
      (x, y) => {
        const t = Math.min(
          Math.max(((x - A.x) * sx + (y - A.y) * sy) / len2, 0),
          1,
        );
        const rx = A.rx + (B.rx - A.rx) * t;
        const ry = A.ry + (B.ry - A.ry) * t;
        const dx = (x - (A.x + sx * t)) / rx;
        const dy = (y - (A.y + sy * t)) / ry;
        return 1 - dx * dx - dy * dy;
      },
    );
  }
  return into;
}

/**
 * The floor's strength on a `w` by `h` pixel box, 0 (none) to 1 in `WOODS_FLOOR.steps`
 * steps: deep under the woods (`wood`, 1 on wood pixels), deeper in the tree pools,
 * lighter in the gaps, fading over the fringe. Nothing past `fringeMax` from the woods,
 * except under a field clump (`clumps`, step 6 T3): one shared deep pool each, with the same
 * dapple and blotch.
 */
export function* woodsFloorWork(
  w: number,
  h: number,
  wood: Uint8Array,
  trees: readonly FloorTree[],
  seed: number,
  clumps: readonly (readonly FloorTree[])[] = [],
): Work<Float32Array> {
  const F = WOODS_FLOOR;
  const dist = yield* woodDistanceWork(wood, w, h, F.fringeMax + 1);
  const pools = yield* poolFieldWork(w, h, trees);
  const clump = new Float32Array(w * h);
  for (const c of clumps) {
    yield;
    if (c.length > 0) clumpPool(w, h, c, clump);
  }
  const out = new Float32Array(w * h);
  const reachRows = new NoiseRows(w, F.reachCell, seed);
  const dappleRows = new NoiseRows(w, F.dappleCell, seed + 1);
  const lightRows = new NoiseRows(w, F.lightCell, seed + 2);
  const blotchRows = new NoiseRows(w, 3, seed + 3);
  const rows = [reachRows, dappleRows, lightRows, blotchRows];
  const at = (n: NoiseRows, x: number) =>
    n.top[x]! * (1 - n.fy) + n.bot[x]! * n.fy;
  for (let y = 0; y < h; y++) {
    if ((y & 15) === 0) yield;
    for (const n of rows) n.row(y);
    for (let x = 0; x < w; x++) {
      const i = y * w + x;
      const d = dist[i]!;
      const cl = clump[i]!;
      const cp = cl > 0 ? Math.min(cl * 2, 1) ** 0.9 : 0;
      if (d >= F.fringeMax && cp <= 0) continue;
      const dapple = 0.72 + 0.4 * at(dappleRows, x);
      const lightNoise = Math.min(
        Math.max(at(lightRows, x) - 0.35, 0) * 1.5,
        1,
      );
      let dark = 0;
      if (d < F.fringeMax) {
        let base = 1;
        if (d > 0) {
          const reach =
            F.fringeMin + (F.fringeMax - F.fringeMin) * at(reachRows, x);
          base = d >= reach ? 0 : Math.pow(1 - d / reach, 1.4);
        }
        const shade = Math.min(base * dapple, 1);
        if (shade > 0) {
          const pool = shade > 0.15 ? Math.max(pools[i]!, 0) : 0;
          dark = Math.min(
            Math.max(
              F.base * shade +
                F.pool * pool -
                F.lift * lightNoise * (1 - pool) * shade,
              0,
            ),
            F.max,
          );
        }
      }
      if (cp > 0)
        dark = Math.max(
          dark,
          Math.min(
            Math.max(
              F.clumpDark * cp * dapple - F.lift * lightNoise * cp * 0.5,
              0,
            ),
            F.max,
          ),
        );
      if (dark <= 0) continue;
      const k = (dark / F.max) * F.steps;
      const step = Math.floor(k);
      const frac = k - step;
      // Between two steps a seeded blotch (3 px lattice) picks the step, so the edge
      // between them wanders and never forms a regular checker.
      const up = frac > 0.5 + 0.8 * (at(blotchRows, x) - 0.5);
      out[i] = Math.min(step + (up ? 1 : 0), F.steps) / F.steps;
    }
  }
  drop(dist, pools, clump);
  return out;
}

export const woodsFloor = atOnce(woodsFloorWork);
