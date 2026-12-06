/**
 * Detail bunched (note 125 step 5a, K3 and S4): weeds, twigs and small stones leave the
 * open grass and gather in small mixed clumps along edges: path and field earth edges,
 * the wall foot and other built or blocked edges, the water rim, the foot of trees and
 * the wood edge. Open grass far from any edge rests. Pure: no Phaser, no DOM.
 */

import type { FarmMap } from "./map";
import { seeded } from "./rng";
import { treeTiles } from "./trees";

/** What the placer knows about a map, one byte per tile in reading order. */
export interface LitterGrid {
  width: number;
  height: number;
  /** 1 where a tile makes an edge: path, field earth, water, walls, buildings, trees. */
  feature: Uint8Array;
  /** 1 where litter may never lie: blocked, water, path, service, exit, entry, trees. */
  forbidden: Uint8Array;
  /**
   * Optional: 1 on reserved ground (building sites, stage spots, zones, a deliberate
   * stone field). Pieces there stay where they are, and no piece moves in.
   */
  keep?: Uint8Array;
}

/** One piece of litter: a tile and its kind (twig, weed, stone). */
export interface LitterItem {
  x: number;
  y: number;
  kind: string;
}

/** A clump holds this many pieces at least and at most (one may stay alone if nothing joins). */
export const CLUMP_MIN = 2;
export const CLUMP_MAX = 5;
/** Pieces of a clump lie within this many tiles of its first piece. */
export const CLUMP_RADIUS = 1;
/** Clumps start at least this many tiles apart, so the edges keep calm stretches too. */
export const CLUMP_GAP = 5;
/** Moved pieces swap kinds within blocks this many tiles wide, so clumps mix. */
export const MIX_BLOCK = 12;
/** A tile at this distance from a feature is an edge tile. */
export const EDGE = 1;
const FAR = 255;

/**
 * Distance in tiles (eight ways) from each tile to the nearest feature: 0 on a feature,
 * 1 on the tiles touching one (the edge tiles), capped at 255.
 */
export function edgeDistance(grid: LitterGrid): Uint8Array {
  const { width: w, height: h, feature } = grid;
  const dist = new Uint8Array(w * h).fill(FAR);
  const queue: number[] = [];
  feature.forEach((f, i) => {
    if (f) {
      dist[i] = 0;
      queue.push(i);
    }
  });
  for (let q = 0; q < queue.length; q++) {
    const i = queue[q] as number;
    const x = i % w;
    const y = (i - x) / w;
    const d = (dist[i] as number) + 1;
    if (d >= FAR) continue;
    for (let dy = -1; dy <= 1; dy++)
      for (let dx = -1; dx <= 1; dx++) {
        const nx = x + dx;
        const ny = y + dy;
        if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
        const j = ny * w + nx;
        if ((dist[j] as number) > d) {
          dist[j] = d;
          queue.push(j);
        }
      }
  }
  return dist;
}

interface Clump {
  x: number;
  y: number;
  size: number;
  target: number;
}

/**
 * Move litter into clumps at edges. A piece already on an edge tile stays when it can join
 * a clump beside it or start one clear of the others; the rest go, nearest first, into a
 * clump near where they lay (its edge tiles first, then one tile further out), or start a
 * new one at the nearest free edge tile at least `CLUMP_GAP` from other clumps.
 * Every piece is kept, so the counts of each kind stay the same; when the edge tiles run
 * out, the rest go to the next nearest tiles (distance 2, then 3), still in clumps.
 * Returns new items in the same order; the same seed gives the same result.
 */
export function bunchLitter(
  grid: LitterGrid,
  items: readonly LitterItem[],
  seed: number,
): LitterItem[] {
  const { width: w, height: h, forbidden } = grid;
  const dist = edgeDistance(grid);
  const random = seeded(seed);
  const target = () =>
    CLUMP_MIN + Math.floor(random() * (CLUMP_MAX - CLUMP_MIN + 1));
  const keep = grid.keep;
  const open = (i: number) =>
    !forbidden[i] && !keep?.[i] && (dist[i] as number) > 0;
  const taken = new Uint8Array(w * h);
  // Tiles within CLUMP_GAP - 1 of a clump's start: no new clump starts there.
  const crowded = new Uint8Array(w * h);
  const clumps: Clump[] = [];
  const start = (x: number, y: number): Clump => {
    const c = { x, y, size: 0, target: target() };
    clumps.push(c);
    const r = CLUMP_GAP - 1;
    for (let yy = Math.max(0, y - r); yy <= Math.min(h - 1, y + r); yy++)
      for (let xx = Math.max(0, x - r); xx <= Math.min(w - 1, x + r); xx++)
        crowded[yy * w + xx] = 1;
    return c;
  };
  const out = items.map((t) => ({ ...t }));
  const shuffle = (list: number[]) => {
    for (let k = list.length - 1; k > 0; k--) {
      const j = Math.floor(random() * (k + 1));
      [list[k], list[j]] = [list[j] as number, list[k] as number];
    }
    return list;
  };
  const sitting: number[] = [];
  const moving: number[] = [];
  out.forEach((t, n) => {
    const inside = t.x >= 0 && t.y >= 0 && t.x < w && t.y < h;
    const i = t.y * w + t.x;
    if (inside && keep?.[i]) taken[i] = 1;
    else (inside && open(i) && dist[i] === EDGE ? sitting : moving).push(n);
  });
  // A piece already on an edge stays if it joins a clump near it, or starts one where no
  // clump is near; else it moves like the rest, so the edges keep calm stretches.
  for (const n of shuffle(sitting)) {
    const t = out[n] as LitterItem;
    const i = t.y * w + t.x;
    const near = taken[i]
      ? undefined
      : clumps.find(
          (c) =>
            c.size < c.target &&
            Math.max(Math.abs(c.x - t.x), Math.abs(c.y - t.y)) <= CLUMP_RADIUS,
        );
    if (near) near.size++;
    else if (!taken[i] && !crowded[i]) start(t.x, t.y).size++;
    else {
      moving.push(n);
      continue;
    }
    taken[i] = 1;
  }
  shuffle(moving);
  /** The free tile within the clump's reach nearest its start, edge tiles first. */
  const spotIn = (c: Clump, level: number): number | undefined => {
    // A clump keeps to its level: every piece touches an edge while edge tiles last
    // (K3a; before, a clump of three or more grew one tile out into the open).
    const deepest = level;
    let best: number | undefined;
    let bestScore = Infinity;
    for (let dy = -CLUMP_RADIUS; dy <= CLUMP_RADIUS; dy++)
      for (let dx = -CLUMP_RADIUS; dx <= CLUMP_RADIUS; dx++) {
        const x = c.x + dx;
        const y = c.y + dy;
        if (x < 0 || y < 0 || x >= w || y >= h) continue;
        const i = y * w + x;
        const d = dist[i] as number;
        if (!open(i) || taken[i] || d > deepest) continue;
        const score = d * 10 + Math.abs(dx) + Math.abs(dy) + random();
        if (score < bestScore) {
          bestScore = score;
          best = i;
        }
      }
    return best;
  };
  const sq = (ax: number, ay: number, bx: number, by: number) =>
    (ax - bx) ** 2 + (ay - by) ** 2;
  /** The open, free tile nearest the piece that `ok` allows. */
  const nearestTile = (
    t: LitterItem,
    ok: (i: number) => boolean,
  ): number | undefined => {
    let best: number | undefined;
    let bestD = Infinity;
    for (let i = 0; i < w * h; i++) {
      if (!open(i) || taken[i] || !ok(i)) continue;
      const d = sq(i % w, Math.floor(i / w), t.x, t.y) + random() * 0.5;
      if (d < bestD) {
        bestD = d;
        best = i;
      }
    }
    return best;
  };
  /** Join the nearest clump that has room (up to `cap`) and a free tile within `level`. */
  const join = (
    t: LitterItem,
    level: number,
    cap: (c: Clump) => number,
  ): number | undefined => {
    const e = nearestTile(t, (i) => dist[i] === level);
    if (e === undefined) return undefined;
    const ex = e % w;
    const ey = Math.floor(e / w);
    const reach = (CLUMP_GAP + 1) ** 2;
    const near = clumps
      .filter((c) => c.size < cap(c) && sq(c.x, c.y, ex, ey) <= reach)
      .sort((a, b) => sq(a.x, a.y, t.x, t.y) - sq(b.x, b.y, t.x, t.y));
    for (const c of near) {
      const i = spotIn(c, level);
      if (i === undefined) continue;
      c.size++;
      return i;
    }
    return undefined;
  };
  for (const n of moving) {
    const t = out[n] as LitterItem;
    let at: number | undefined;
    // Edge tiles first (level 1), then one tile further out, and so on: join a clump
    // that has room, else start one clear of the others, else let a clump grow to its
    // most, else take the nearest free tile at that level (filling gaps between clumps
    // only when the edges are that full, so the counts stay the same).
    for (let level = EDGE; level < FAR && at === undefined; level++) {
      at = join(t, level, (c) => c.target);
      if (at !== undefined) break;
      const fresh = nearestTile(t, (i) => dist[i] === level && !crowded[i]);
      if (fresh !== undefined) {
        start(fresh % w, Math.floor(fresh / w)).size++;
        at = fresh;
        break;
      }
      at =
        join(t, level, () => CLUMP_MAX) ??
        nearestTile(t, (i) => dist[i] === level);
    }
    if (at === undefined) continue;
    taken[at] = 1;
    t.x = at % w;
    t.y = Math.floor(at / w);
  }
  // A patch of one kind would come out as a rim of one kind: deal the moved pieces' kinds
  // out afresh within each block of the map, so clumps mix (counts stay the same).
  const blocks = new Map<number, number[]>();
  for (const n of moving) {
    const t = out[n] as LitterItem;
    const k = Math.floor(t.y / MIX_BLOCK) * w + Math.floor(t.x / MIX_BLOCK);
    blocks.set(k, [...(blocks.get(k) ?? []), n]);
  }
  for (const list of blocks.values()) {
    const kinds = shuffle(list.map((_, k) => k)).map(
      (k) => (out[list[k] as number] as LitterItem).kind,
    );
    list.forEach((n, k) => ((out[n] as LitterItem).kind = kinds[k] as string));
  }
  return out;
}

/**
 * The placer's grid from a map's rules: walls, water, paths, trees, logs and boulders
 * make edges; those and services, exits, entries and forage spots are no place for
 * litter. A map's field earth is not in its rules; a caller that knows it (the farm
 * script reads the ground layer) adds it to `feature`.
 */
export function litterGridOf(map: FarmMap): LitterGrid {
  const { width: w, height: h } = map;
  const feature = new Uint8Array(w * h);
  const forbidden = new Uint8Array(w * h);
  const mark = (x: number, y: number, edge: boolean) => {
    if (x < 0 || y < 0 || x >= w || y >= h) return;
    forbidden[y * w + x] = 1;
    if (edge) feature[y * w + x] = 1;
  };
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      if (map.isBlocked(x, y) || map.isWater(x, y) || map.isPath(x, y))
        mark(x, y, true);
      else if (map.exitAt(x, y) || map.serviceAt(x, y)) mark(x, y, false);
    }
  for (const e of map.entries) mark(e.x, e.y, false);
  for (const s of map.forageSpots) mark(s.x, s.y, false);
  for (const t of map.trees) for (const p of treeTiles(t)) mark(p.x, p.y, true);
  const big = [...map.logs, ...map.rocks.filter((r) => r.boulder)];
  for (const b of big)
    for (const [dx, dy] of [
      [0, 0],
      [1, 0],
      [0, 1],
      [1, 1],
    ] as const)
      mark(b.x + dx, b.y + dy, true);
  return { width: w, height: h, feature, forbidden };
}

const edgeCache = new WeakMap<FarmMap, Uint8Array>();

/**
 * Whether a tile is an edge tile for returning debris: next to a wall, water, path or
 * tree, or a tile where the map's starting litter lay (placed at edges by
 * `scripts/art/bunch_litter.mjs`, so the field earth's edges count too).
 */
export function litterEdge(map: FarmMap): (x: number, y: number) => boolean {
  let edge = edgeCache.get(map);
  if (!edge) {
    const grid = litterGridOf(map);
    const dist = edgeDistance(grid);
    const e = new Uint8Array(map.width * map.height);
    dist.forEach((d, i) => {
      if (d === EDGE && !grid.forbidden[i]) e[i] = 1;
    });
    const starts = [
      ...map.litter.weeds,
      ...map.litter.twigs,
      ...map.rocks.filter((r) => !r.boulder),
    ];
    for (const s of starts)
      if (s.x >= 0 && s.y >= 0 && s.x < map.width && s.y < map.height)
        e[s.y * map.width + s.x] = 1;
    edge = e;
    edgeCache.set(map, e);
  }
  const e = edge;
  return (x, y) =>
    x >= 0 &&
    y >= 0 &&
    x < map.width &&
    y < map.height &&
    e[y * map.width + x] === 1;
}
