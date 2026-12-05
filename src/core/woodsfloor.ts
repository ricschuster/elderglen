/**
 * The woods floor at the map edge (note 125 K6, step 4), look only: how deep the shade lies
 * on each pixel of the ground under and beside the edge woods. Grass shades into a pool
 * under each tree (centred on its trunk base, about the crown wide, joining where trees
 * stand close), lighter between them, with a dappled fringe 1 to 3 tiles wide into the
 * field whose outer edge wanders (no straight boundary, no flat dark fill). Stable per seed.
 * Pure, no Phaser; `src/scenes/art-terrain.ts` lays the tint (`SHADOW_TINTS`) by it.
 */

export const WOODS_FLOOR = {
  /** The fringe's reach into the field, in pixels, before the dapple: 1 to 3 tiles. */
  fringeMin: 24,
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
function woodDistance(
  wood: Uint8Array,
  w: number,
  h: number,
  cap: number,
): Float32Array {
  const d = new Float32Array(w * h);
  for (let i = 0; i < w * h; i++) d[i] = wood[i] ? 0 : cap;
  const pass = (y: number, x: number, sx: number, sy: number) => {
    const i = y * w + x;
    let v = d[i]!;
    if (v === 0) return;
    const px = x - sx;
    const py = y - sy;
    if (px >= 0 && px < w) v = Math.min(v, d[i - sx]! + 1);
    if (py >= 0 && py < h) {
      const r = py * w;
      v = Math.min(v, d[r + x]! + 1);
      if (px >= 0 && px < w) v = Math.min(v, d[r + px]! + 1.4);
      const qx = x + sx;
      if (qx >= 0 && qx < w) v = Math.min(v, d[r + qx]! + 1.4);
    }
    d[i] = v;
  };
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) pass(y, x, 1, 1);
  for (let y = h - 1; y >= 0; y--)
    for (let x = w - 1; x >= 0; x--) pass(y, x, -1, -1);
  return d;
}

/** The pools under the trees: 1 at a trunk base, falling to 0 at the oval's rim. */
function poolField(
  w: number,
  h: number,
  trees: readonly FloorTree[],
): Float32Array {
  const pools = new Float32Array(w * h);
  for (const t of trees) {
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
 * The floor's strength on a `w` by `h` pixel box, 0 (none) to 1 in `WOODS_FLOOR.steps`
 * steps: deep under the woods (`wood`, 1 on wood pixels), deeper in the tree pools,
 * lighter in the gaps, fading over the fringe. Nothing past `fringeMax` from the woods.
 */
export function woodsFloor(
  w: number,
  h: number,
  wood: Uint8Array,
  trees: readonly FloorTree[],
  seed: number,
): Float32Array {
  const F = WOODS_FLOOR;
  const dist = woodDistance(wood, w, h, F.fringeMax + 1);
  const pools = poolField(w, h, trees);
  const out = new Float32Array(w * h);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const i = y * w + x;
      const d = dist[i]!;
      if (d >= F.fringeMax) continue;
      let base = 1;
      if (d > 0) {
        const reach =
          F.fringeMin +
          (F.fringeMax - F.fringeMin) * floorNoise(x, y, F.reachCell, seed);
        if (d >= reach) continue;
        base = Math.pow(1 - d / reach, 1.4);
      }
      const dapple = 0.72 + 0.4 * floorNoise(x, y, F.dappleCell, seed + 1);
      const shade = Math.min(base * dapple, 1);
      const pool = shade > 0.15 ? Math.max(pools[i]!, 0) : 0;
      const light =
        Math.min(
          Math.max(floorNoise(x, y, F.lightCell, seed + 2) - 0.35, 0) * 1.5,
          1,
        ) *
        (1 - pool);
      const dark = Math.min(
        Math.max(F.base * shade + F.pool * pool - F.lift * light * shade, 0),
        F.max,
      );
      const k = (dark / F.max) * F.steps;
      const step = Math.floor(k);
      const frac = k - step;
      // Between two steps a seeded blotch (3 px lattice) picks the step, so the edge
      // between them wanders and never forms a regular checker.
      const up = frac > 0.5 + 0.8 * (floorNoise(x, y, 3, seed + 3) - 0.5);
      out[i] = Math.min(step + (up ? 1 : 0), F.steps) / F.steps;
    }
  return out;
}
